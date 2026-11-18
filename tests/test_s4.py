"""S4 con datos sintéticos: p-valores por medición, bootstrap jerárquico, escenarios A/B/C y determinismo."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pytest

from rotorscope.bench import s4
from rotorscope.features import WindowStats
from rotorscope.io import paderborn

COND = "N15_M07_F10"
COND2 = "N09_M07_F10"
NW = 10  # ventanas por medición


def _stats(rng: np.random.Generator, shift: float) -> WindowStats:
    n = NW
    return WindowStats(rms=np.exp(rng.normal(shift, 0.1, n)), kurtosis=3 + rng.random(n), crest=3 + rng.random(n),
                       band_sk=rng.random((n, 8)), band_env=rng.random((n, 8)) + shift, harmonic_fraction=rng.random(n),
                       env_fixed=rng.random(n) + shift, tf9=rng.random((n, 9)), src_score=rng.random(n) + shift)


def _meas(n_meas: int = 12, conds: tuple[str, ...] = (COND,)) -> dict[tuple[str, str, int], s4.Meas]:
    rng = np.random.default_rng(1)
    out = {}
    for code in paderborn.ALL_CODES:
        shift = 0.0 if code in paderborn.HEALTHY else 1.5
        for c in conds:
            for k in range(1, n_meas + 1):
                out[(code, c, k)] = s4.Meas(code, c, k, _stats(rng, shift + (0.3 if c == COND2 else 0.0)), {})
    return out


@pytest.fixture(autouse=True)
def _small(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(s4.CONFIG, "n_boot", 200)
    monkeypatch.setitem(s4.CONFIG, "conditions", [COND])
    monkeypatch.setitem(s4.CONFIG, "C_blocks", {"baseline": [1, 4], "calibration": [5, 8], "test": [9, 12]})
    s4._IDX_CACHE.clear()


def test_measurement_p_value_is_conformal_over_calibration_medians() -> None:
    meas = _meas()
    base = s4._sel(meas, ["K001"], COND)
    cal = s4._sel(meas, ["K002", "K003"], COND)
    tests = s4._sel(meas, ["K004", "KA04"], COND)
    r = s4.evaluate("rms", base, cal, tests)
    assert r.n_cal_win == 24 * NW and r.n_cal_meas == 24
    cal_med = np.array([np.median(m.stats.rms) for m in cal])
    for mr, m in zip(r.results, tests, strict=True):
        s = np.median(m.stats.rms)
        assert mr.s_meas == pytest.approx(s)
        assert mr.p_meas == pytest.approx((1 + np.sum(cal_med >= s)) / 25)
    combo = s4.evaluate("combo", base, cal, tests)
    assert min(x.p_meas for x in combo.results) >= 2 / 25 - 1e-12  # p mínima de Bonferroni
    assert np.isnan(combo.results[0].s_meas)


def test_nested_bootstrap_is_deterministic_and_mean_of_means() -> None:
    groups = [np.array([0.0, 1.0]), np.array([1.0, 1.0, 1.0, 1.0])]
    a, b = s4.mean_of_means(groups), s4.mean_of_means(groups)
    assert a == b and a["mean"] == pytest.approx(0.75)  # media de medias, no media agrupada (5/6)
    assert 0.0 <= a["lo"] <= a["mean"] <= a["hi"] <= 1.0


def test_scenarios_detect_shifted_damage_and_keep_validity() -> None:
    meas = _meas()
    A = s4._blocks(s4.scenario_A(meas, ["rms", "rotorscope", "combo"]), True, True)
    mm = A[COND]["methods"]["rms"]
    assert mm["detection"]["real"]["mean"] > 0.9 and mm["auroc_p"]["real"]["mean"] > 0.9
    assert not mm["validity"]["0.05"]["violation"]
    assert set(A[COND]["paired"]) == {"rms", "rotorscope"}
    assert set(A[COND]["severity"]) == {"rms", "rotorscope"}
    assert A[COND]["severity"]["rms"]["real"]["n_bearings"] == 3 + 14
    C = s4.scenario_C(meas, ["rms"])
    cm = s4.scenario_C_metrics(C[COND]["rms"])
    assert cm["healthy"]["validity"]["0.05"]["n_units"] == 6
    assert cm["damaged"]["validity"]["0.05"]["n_units"] == 26
    json.dumps(A, default=float)  # serializable como metrics.json


def test_scenario_B_detects_condition_shift(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(s4.CONFIG, "conditions", [COND, COND2])
    meas = _meas(conds=(COND, COND2))
    B = s4._blocks(s4.scenario_B(meas, ["rms"]), False, False)
    assert set(B) == {f"{COND}->{COND2}", f"{COND2}->{COND}"}
    shifted = B[f"{COND}->{COND2}"]["methods"]["rms"]  # en COND2 todo tiene más RMS: falsas alarmas en sanos
    assert shifted["measurement_fpr"]["mean"] > 0.5
    recal = s4._blocks(s4.scenario_B(meas, ["rms"], recal=True, pairs=[(COND, COND2)]), False, False)
    assert recal[f"{COND}->{COND2}"]["methods"]["rms"]["measurement_fpr"]["mean"] < 0.5


def test_verdict_detection_rules() -> None:
    def v(lo: float) -> dict[str, Any]:
        return {"mean": lo, "lo": lo, "hi": lo, "violation": lo > 0.05, "attainable": True}

    det = {"mean": 0.9, "lo": 0.8, "hi": 1.0}
    A = {COND: {"methods": {"combo": {"validity": {"0.05": v(0.01)}, "measurement_fpr": v(0.0),
                                      "detection": {"real": det}},
                            "rms": {"detection": {"real": {"mean": 0.8, "lo": 0.7, "hi": 0.9}}}},
                "paired": {"rms": {"real": {"auroc_diff_p": {"mean": 0.0, "lo": -0.01, "hi": 0.01}}}}}}
    C = {COND: {"combo": {"healthy": {"validity": {"0.05": v(0.02)}}}}}
    assert s4.verdict_detection(A, C)[0] == "GO"
    C[COND]["combo"]["healthy"]["validity"]["0.05"] = v(0.2)
    assert s4.verdict_detection(A, C)[0] == "NO-GO"


def test_identification_per_bearing_geometry() -> None:
    """Pico fuerte en BPFO 1–3×: KA01 (MTK) → pista exterior; KA04 (FAG, BSF ≈ 2·f_eje) → abstención por solape."""
    from rotorscope.physics import defect_frequencies
    from rotorscope.speed import SpeedEstimate

    freqs = np.arange(0, 1000, 0.249)
    meas, alarms = {}, {}
    for code in ("KA01", "KA04"):
        bpfo = defect_frequencies(paderborn.geometry(code), 25.0)["BPFO"]
        for n in (1, 2):
            a = np.random.default_rng(n).random(freqs.size)
            for k in (1, 2, 3):
                a[np.argmin(abs(freqs - k * bpfo))] += 100
            key = (code, COND, n)
            meas[key] = s4.Meas(code, COND, n, _stats(np.random.default_rng(0), 0), {},
                                SpeedEstimate(25.0, 0.01, 25.0, 4, False), (freqs, a, (1000.0, 2000.0)))
            alarms[key] = True
    rows = s4.identification(meas, alarms)["physical"]["rows"]
    pred = {(r["unit"], r["state"]): (r["pred"], r["reasons"]) for r in rows}
    assert pred[("KA01", f"{COND}#01")][0] == "outer"
    assert pred[("KA04", f"{COND}#01")] == ("ABSTAIN", ["shaft_harmonic_overlap"])
