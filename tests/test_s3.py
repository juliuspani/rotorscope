"""Paso 3: regla C1, Bonferroni, alarma por grabación calibrada, persistencia por unidad y referencias."""

from __future__ import annotations

import json

import numpy as np
import pytest

from rotorscope.bench import s3
from rotorscope.bench.baselines import METHODS_S3, score_sets
from rotorscope.bench.evaluate import Unit, UnitResult, bonferroni
from rotorscope.features import WindowStats, time_features
from rotorscope.identify import ABSTAIN, Policy, identify
from rotorscope.physics import BearingGeometry, DefectEvidence, Peak, shaft_overlap
from rotorscope.source_only import abnormality, predict_recording, train

N_WIN = 100


def _stats(rng: np.random.Generator, shift: float = 0.0) -> WindowStats:
    n = N_WIN
    return WindowStats(rms=np.exp(rng.normal(shift, 0.1, n)), kurtosis=np.exp(rng.normal(1.1 + shift, 0.05, n)),
                       crest=np.exp(rng.normal(1.3 + shift, 0.05, n)), band_sk=rng.normal(3 + shift, 0.2, (n, 8)),
                       band_env=np.exp(rng.normal(shift, 0.1, (n, 8))), harmonic_fraction=rng.uniform(0.1, 0.2, n),
                       env_fixed=np.exp(rng.normal(shift, 0.1, n)), tf9=rng.normal(shift, 1, (n, 9)),
                       src_score=rng.uniform(0, 1, n) + shift)


def _units(n: int = 5, seed: int = 0) -> list[Unit]:
    rng = np.random.default_rng(seed)
    return [Unit(f"u{i}", "g", _stats(rng), {"developing": _stats(rng, 0.3), "faulty": _stats(rng, 1.0)})
            for i in range(n)]


def test_detection_persists_per_unit_results() -> None:
    det = s3.detection(_units(), METHODS_S3)
    blob = json.loads(json.dumps(s3._strip(det), default=float))  # serializable, como metrics.json
    for scen in ("I", "II"):
        for m in METHODS_S3:
            recs = blob[scen]["units"][m]
            assert [r["unit"] for r in recs] == blob[scen]["unit_ids"]
            for r in recs:
                assert set(r["labels"]) == {"healthy", "developing", "faulty"}
                lab = r["labels"]["faulty"]
                assert len(lab["p"]) == len(lab["score"]) == 30
                assert {"p_median", "n_below", "alarm_k3", "score_median"} <= set(lab)
                assert {"auroc", "auroc_p", "severity_ordered", "severity_ordered_p", "n_cal", "p_min"} <= set(r)
                if m == "combo":
                    assert r["p_min"] == pytest.approx(2 / (r["n_cal"] + 1))
                if scen == "II":
                    assert {"T_full", "p_rec", "alarm_rec"} <= set(r)
            if scen == "II":  # el resumen se puede reconstruir desde lo guardado por unidad
                c3 = blob[scen]["methods"][m]["recording_alarm_c3"]
                assert c3["detect_faulty"]["k"] == sum(r["alarm_rec"]["faulty"] for r in recs)


def test_detection_is_deterministic() -> None:
    a = json.dumps(s3._strip(s3.detection(_units(4), ["rotorscope", "combo"])), default=float)
    b = json.dumps(s3._strip(s3.detection(_units(4), ["rotorscope", "combo"])), default=float)
    assert a == b


def test_bonferroni_is_valid_under_dependence() -> None:
    rng = np.random.default_rng(1)
    u = rng.uniform(size=200_000)
    noisy = (np.argsort(np.argsort(u + rng.normal(0, 0.05, u.size))) + 1) / u.size  # uniforme, muy dependiente
    for p2 in (u, 1 - u, noisy):  # dependencia total, opuesta y fuerte (p2 siempre es un p-valor válido)
        pc = bonferroni(u, p2)
        for a in (0.01, 0.05, 0.1):
            assert np.mean(pc <= a) <= a + 0.003
    assert np.allclose(bonferroni(np.array([0.01, 0.6]), np.array([0.2, 0.9])), [0.02, 1.0])


def test_calibrated_recording_alarm_formula() -> None:
    ones = np.ones(10)
    res = [UnitResult(f"u{i}", {}, {}, 20, {"healthy": np.where(np.arange(10) < i, 0.01, 0.5) * ones,
                                            "faulty": np.full(10, 0.01)}) for i in range(5)]
    out = s3.calibrated_recording_alarm(res, 0.05, 0.25)
    assert out["n_cal_rec"] == 4 and out["p_min_rec"] == pytest.approx(0.2)
    u0 = out["_units"]["u0"]
    assert u0["T_full"] == {"healthy": 0, "faulty": 10}
    assert u0["p_rec"]["faulty"] == pytest.approx(1 / 5)  # nadie de calibración llega a T = 10
    assert u0["p_rec"]["healthy"] == pytest.approx(1.0)  # todos los demás tienen T ≥ 0
    assert out["detect_faulty"]["k"] == 5


def test_reference_scores_have_window_shape() -> None:
    u = _units(1)[0]
    for m in ("rotorscope", "rms", "kurtosis", "env_sk", "env_fixed", "xgb_source"):
        out = score_sets(m, u.healthy, [u.tests["faulty"], u.healthy], seed=3)
        assert [o.shape for o in out] == [(N_WIN,), (N_WIN,)]


def test_source_only_is_deterministic_with_seed() -> None:
    rng = np.random.default_rng(2)
    X = np.vstack([rng.normal(c, 1, (60, 9)) for c in range(3)])
    y = np.repeat(np.arange(3), 60)
    m1, m2 = train(X, y, seed=7), train(X, y, seed=7)
    assert np.array_equal(m1.predict_proba(X), m2.predict_proba(X))
    assert abnormality(m1, X).shape == (180,)
    assert predict_recording(m1, X[:60]) == "normal"
    assert time_features(rng.normal(size=(5, 2048))).shape == (5, 9)


def _ev(scores: dict[str, float], n_usable: dict[str, int]) -> dict[str, DefectEvidence]:
    return {d: DefectEvidence(d, s, [Peak("x", 1.0, 1.0, 1.0, s)], [], n_usable.get(d, 3)) for d, s in scores.items()}


GEOM = {"g": BearingGeometry("g", 8, 6.7, 28.5, 0.0, "test", True)}


def test_shaft_overlap_rule() -> None:
    assert shaft_overlap(1.994 * 30, 30.0, 0.02, 10)  # BSF ≈ 2·f_eje
    assert not shaft_overlap(3.585 * 30, 30.0, 0.02, 10)  # BPFO de CWRU, lejos de 3× y 4×
    assert not shaft_overlap(15 * 30.2, 30.0, 0.02, 10)  # k > 10 no cuenta
    scores = {"inner": 60.0, "outer": 2.0, "ball": float("nan"), "cage": 1.0}
    ev = {"g": _ev(scores, {"ball": 0})}
    kw = {"alarm": True, "rpm": 1800.0, "fs": 42000.0, "clipped": False}
    d_any = identify(ev, GEOM, Policy(25, 5, overlap_rule="any"), **kw)
    assert d_any.defect == ABSTAIN and "shaft_harmonic_overlap" in d_any.reasons
    d_exc = identify(ev, GEOM, Policy(25, 5, overlap_rule="exclude"), **kw)
    assert d_exc.defect == "inner" and all(d != "ball" for d, _ in d_exc.ranking["g"])
    all_gone = {"g": _ev(scores, {d: 0 for d in scores})}
    d_none = identify(all_gone, GEOM, Policy(25, 5, overlap_rule="exclude"), **kw)
    assert d_none.defect == ABSTAIN and d_none.reasons == ["shaft_harmonic_overlap"]
