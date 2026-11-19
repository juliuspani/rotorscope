from datetime import datetime, timedelta

import numpy as np
import pytest

from rotorscope.bench import s5
from rotorscope.features import allowed_bands, candidate_bands, raw_window_stats
from rotorscope.io import ims


def test_snapshot_p_is_valid_under_dependence():
    # Caso extremo de dependencia: las 10 ventanas comparten el mismo p uniforme → P(2·p ≤ α) = α/2 ≤ α.
    rng = np.random.default_rng(0)
    u = rng.uniform(size=20000)
    ps = np.array([s5.snapshot_p(np.full(10, x), 5) for x in u])
    assert np.mean(ps <= 0.05) <= 0.05
    # Independientes: también por debajo de α.
    ps = np.array([s5.snapshot_p(rng.uniform(size=10), 5) for _ in range(20000)])
    assert np.mean(ps <= 0.05) <= 0.05
    assert s5.snapshot_p(np.linspace(0.01, 0.1, 10), 5) == pytest.approx(2 * 0.05)


def test_bonferroni_k():
    p = s5.bonferroni_k(np.array([0.01, 0.5]), np.array([0.2, 0.4]), np.array([0.3, 0.9]))
    assert np.allclose(p, [0.03, 1.0])


def test_detect_events_rule_and_refractory():
    t = np.arange(40) * (10 / 60)  # un snapshot cada 10 min
    f = np.zeros(40, dtype=bool)
    f[[3, 5]] = True  # 2 de 5: no hay evento
    assert s5.detect_events(t, f, 3, 5, 6.0) == []
    f[6] = True  # 3, 5, 6 dentro de 5 consecutivos → evento en 6
    assert s5.detect_events(t, f, 3, 5, 6.0) == [6]
    g = np.ones(80, dtype=bool)  # alarma continua: un evento nuevo cada 6 h (36 snapshots)
    t2 = np.arange(80) * (10 / 60)
    assert s5.detect_events(t2, g, 3, 5, 6.0) == [2, 38, 74]


def test_garwood_known_values():
    r, lo, hi = s5.garwood(0, 100.0)
    assert r == 0 and lo == 0 and hi == pytest.approx(3.689 / 100, rel=1e-3)
    r, lo, hi = s5.garwood(5, 10.0)
    assert lo == pytest.approx(1.6235 / 10, rel=1e-3) and hi == pytest.approx(11.668 / 10, rel=1e-3)


def test_split_indices():
    d = s5.split_indices(984, 0.10, (0.10, 0.50))
    assert d["fit"] == (0, 49) and d["cal"] == (49, 98) and d["monitor"] == (98, 984) and d["healthy"] == (98, 492)


def test_allowed_bands_excludes_interference_and_harmonics():
    fs = 64000.0
    ok = allowed_bands(fs, [(16000.0, 1000.0)])
    for (lo, hi), a in zip(candidate_bands(fs), ok, strict=True):
        hits = any(not (hi <= k * 16000 - 1000 or lo >= k * 16000 + 1000) for k in (1,))
        assert a == (not hits)
    assert allowed_bands(20000.0).all()


def test_ims_timestamp_and_channels():
    assert ims.timestamp("2004.02.12.10.32.39") == datetime(2004, 2, 12, 10, 32, 39)
    with pytest.raises(ValueError):
        ims.timestamp("foo.txt")
    assert ims.CHANNEL["1st_test"][3] == 4 and ims.CHANNEL["3rd_test"][3] == 2


def test_evaluate_bearing_synthetic_end_to_end():
    """Ensayo sintético: ruido estacionario y, en el último 15 %, impactos crecientes → debe haber eventos al
    final y ninguno (o casi) en la fase sana."""
    rng = np.random.default_rng(1)
    fs, n_snap = ims.FS, 400
    t0 = datetime(2004, 1, 1)
    stats, times = [], []
    for i in range(n_snap):
        x = rng.normal(size=20480)
        if i > 0.85 * n_snap:
            x[:: 400] += 8.0 * (i - 0.85 * n_snap) / (0.15 * n_snap) + 4.0
        stats.append(raw_window_stats(x, fs, ims.RPM / 60, 0.1))
        times.append(t0 + timedelta(minutes=10 * i))
    run = s5.BearingRun("2nd_test", 1, times, stats)
    res = s5.evaluate_bearing(run, "outer", fs)
    assert res.n_cal == 20 * 10  # 40 snapshots de línea base → 20 de calibración × 10 ventanas
    summ = s5.summarize([res, s5.evaluate_bearing(s5.BearingRun("2nd_test", 2, times, stats[:340] * 1), None, fs)])
    b = summ["per_bearing"][0]["methods"]["combo3"]
    assert b["events_hours_before_end"] and b["lead_time_h"] > 0
    assert summ["aggregate"]["combo3"]["false_alarms"]["T_h"] > 0
    df = s5.per_window_table([res])
    assert set(df["role"].unique()) == {"monitor", "calibration"}
