"""S9 (datos sanos para una máquina nueva) y PROTOCOL_v7 a) con datos sintéticos."""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from test_api import FS, RPM, faulty, healthy

from rotorscope import Baseline, diagnose
from rotorscope.api import _stats
from rotorscope.bench import s5, s9
from rotorscope.features import raw_window_stats, subset
from rotorscope.io import ottawa


def test_ottawa_doubtful_reference_excluded_only_from_speed_metrics(tmp_path: Path) -> None:
    """PROTOCOL_v7 a): los 18 ficheros quedan fuera de lo que usa la velocidad registrada, no de la detección."""
    assert len(ottawa.DOUBTFUL_SPEED_REFERENCE) == 18
    assert not ottawa.speed_reference_ok("O_7_2.mat") and not ottawa.speed_reference_ok("B-15-2.mat")
    assert ottawa.speed_reference_ok("H_1_0.mat") and ottawa.speed_reference_ok("C_20_2.mat")
    import scipy.io as sio

    data = np.zeros((420000, 5))
    data[0, 2], data[0, 3] = 2190.0, 400.0
    sio.savemat(tmp_path / "O_7_2.mat", {"O_7_2": data})
    rec = ottawa.load(tmp_path / "O_7_2.mat")
    assert rec.meta["speed_reference_ok"] is False and len(rec.signal) == 420000  # se carga igual (detección)
    assert (7, 2) in ottawa.find_files(tmp_path)


def test_from_stats_and_detection_match_diagnose() -> None:
    """S9 evalúa exactamente lo mismo que la API: misma línea base y mismo p de la medición."""
    xs = [healthy(15, 1), healthy(15, 2)]
    bl = Baseline.fit(xs, FS, rpm=RPM)
    parts = [_stats(x, FS, RPM / 60, 0.1) for x in xs]
    bl2 = Baseline.from_stats(parts, FS, rpms=(RPM, RPM))
    assert bl2.n_cal == bl.n_cal and np.allclose(bl2.cal_scores["mahalanobis"], bl.cal_scores["mahalanobis"])
    x = faulty(2, 9)
    for det in ("combo", "rms"):
        d = diagnose(x, FS, bl, rpm=RPM, detector=det)
        p, wp = s9.decide(bl2, _stats(x, FS, RPM / 60, 0.1), det)
        assert p == pytest.approx(d.p_value) and np.allclose(wp, d.window_p)


def test_grid_reachability_ottawa_like() -> None:
    """10 s de señal sana: el combinado nunca llega al mínimo de la API; un detector solo, a 8 s (40 calibraciones)."""
    st = raw_window_stats(healthy(10, 3), FS, RPM / 60, 0.1)
    tests = {"healthy": subset(st, slice(90, 100)), "faulty": raw_window_stats(faulty(1, 4), FS, RPM / 60, 0.1),
             "developing": raw_window_stats(healthy(1, 5), FS, RPM / 60, 0.1)}
    u = s9.OttawaUnit(1, st, RPM, tests)
    rows, wins, status = s9.eval_ottawa([u])
    stt = pd.DataFrame(status)
    ok = stt[stt.reachable]
    assert set(ok.detector) <= {"rms", "env_sk", "mahalanobis"} and set(ok.grid) == {8.0}
    assert not stt[(stt.detector == "combo")].reachable.any()
    dec = pd.DataFrame(rows)
    assert set(dec.grid) == {8.0} and (dec[(dec["item"] == "faulty") & (dec.detector == "rms")].alarm).all()
    assert len(wins) == 10 * len(rows)


def test_rules() -> None:
    assert s9.verdict(0.0, 0.0, 15, 0.05) == "cumple"
    assert s9.verdict(0.0, 0.0, 8, 0.05) == "potencia insuficiente"
    assert s9.verdict(0.12, 0.02, 15, 0.05) == "potencia insuficiente"
    assert s9.verdict(0.3, 0.1, 15, 0.05) == "violación"
    assert s9.maintained_lead([10.0, 50.0, 60.0, 80.0], 90.0, 24.0) == pytest.approx(40.0)
    assert s9.maintained_lead([10.0], 90.0, 24.0) == 0.0 and s9.maintained_lead([], 90.0, 24.0) == 0.0
    op = s9.operating_cum(np.array([0.0, 0.1, 0.2, 5.0, 5.1]), 0.5)
    assert np.allclose(op, [0, 0.1, 0.2, 0.2, 0.3])
    fa = {"B": {"combo": {"1.0": {"verdict": "no alcanzable", "n_units": 0},
                          "2.0": {"verdict": "potencia insuficiente", "n_units": 8}},
                "rms": {"1.0": {"verdict": "potencia insuficiente", "n_units": 12},
                        "2.0": {"verdict": "cumple", "n_units": 12}}}}
    s9.BANK_UNIT["B"] = "s"
    m = s9.main_result(fa)["B"]
    del s9.BANK_UNIT["B"]
    assert m["combo"]["status"] == "potencia insuficiente" and m["rms"] == {"status": "cumple", "min_grid": 2.0,
                                                                            "unit": "s"}


def test_ims_like_and_report(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Un 'ensayo' sintético de 400 snapshots de 1 s cada 10 min; uno falla al final."""
    t0 = datetime(2004, 1, 1)
    times = [t0 + timedelta(minutes=10 * i) for i in range(400)]
    rng = np.random.default_rng(0)
    good = [raw_window_stats(rng.normal(0, 1, 20000), 20000.0, 2000 / 60, 0.1) for _ in range(400)]
    bad = good[:350] + [raw_window_stats(rng.normal(0, 5, 20000), 20000.0, 2000 / 60, 0.1) for _ in range(50)]
    from rotorscope.io import ims

    monkeypatch.setitem(s9.CONFIG["ims"], "grid_h", [2, 4])
    monkeypatch.setitem(ims.FAILED, "synthetic", {2: "outer"})
    runs = [s5.BearingRun("synthetic", 1, times, good), s5.BearingRun("synthetic", 2, times, bad)]
    rows, status, br = s9.eval_ims(runs)
    st = pd.DataFrame(status)
    assert not st[(st.grid == 2.0) & (st.detector == "combo")].reachable.any()  # 60 de calibración < 120
    assert st[(st.grid == 4.0) & (st.detector == "combo")].reachable.all()
    b = pd.DataFrame(br)
    lead = b[(b.failed == "outer") & (b.detector == "combo")].lead_maintained_h.iloc[0]
    assert lead > 0
    res = s9.summarize(pd.DataFrame(rows), st, b)
    assert res["false_alarms"]["IMS"]["combo"]["2.0"]["verdict"] == "no alcanzable"
    assert res["main"]["IMS"]["combo"]["status"] == "potencia insuficiente"  # 1 unidad sana
    rep = s9.report(res, "abc", [])
    assert "Resultado principal" in rep and "IMS" in rep
    s9.figures(res, tmp_path)
    assert (tmp_path / "fig_false_alarms.png").exists() and (tmp_path / "fig_detection.png").exists()
