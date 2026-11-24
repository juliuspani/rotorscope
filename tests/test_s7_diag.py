"""Adenda POST-HOC de PROTOCOL_v6: regla del 10 % exterior sobre filas de S7 y diagnóstico de Ottawa."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from rotorscope.bench import s7_diag


def test_posthoc_flags_and_arm() -> None:
    speed = pd.DataFrame([
        {"source": "Ottawa", "unit": "u1", "id": "a", "f_hat": 30.0 * 1.048, "f_nominal": 30.0, "large": True},
        {"source": "Ottawa", "unit": "u1", "id": "b", "f_hat": 30.0 * 1.01, "f_nominal": 30.0, "large": False},
        {"source": "Ottawa", "unit": "u2", "id": "c", "f_hat": 30.0 * 0.952, "f_nominal": 30.0, "large": False}])
    ids = pd.DataFrame([{"source": "Ottawa", "unit": u, "id": i, "arm": arm, "truth": "outer", "pred": "outer",
                         "reasons": json.dumps([])} for u, i in (("u1", "a"), ("u1", "b"), ("u2", "c"))
                        for arm in ("real", "estimated", "estimated_no_rule")])
    sp, rows = s7_diag.posthoc_rows(speed, ids)
    assert [r["outer_flag"] for r in sp] == [True, False, True]
    new = {r["id"]: r for r in rows if r["arm"] == s7_diag.ARM}
    assert new["a"]["pred"] == "ABSTAIN" and "rpm_uncertain" in new["a"]["reasons"] and new["b"]["pred"] == "outer"
    res = s7_diag.posthoc_summary(sp, rows)["Ottawa"]
    counts = (res["n_flagged"], res["n_flagged_large"], res["n_flagged_not_large"], res["n_large_captured"])
    assert counts == (2, 1, 1, 1)
    cov = {a: res["identification"][a]["coverage"]["point"] for a in ("estimated", s7_diag.ARM)}
    assert cov[s7_diag.ARM] < cov["estimated"]
    assert "sin veredicto" in s7_diag.posthoc_report(s7_diag.posthoc_summary(sp, rows), "abc")


def test_diag_row_supports_true_speed() -> None:
    """Señal con armónicos en 29,7 Hz y velocidad 'registrada' falsa de 2190 rpm → referencia dudosa."""
    fs, f0 = 42000.0, 29.7
    t = np.arange(int(10 * fs)) / fs
    x = sum(a * np.sin(2 * np.pi * k * f0 * t) for k, a in ((1, 1.0), (2, 0.6), (3, 0.4)))
    x = x + np.random.default_rng(0).normal(0, 3.0, len(t))
    r = s7_diag.diag_row({"file": "O_7_2.mat", "bearing": 7, "state": "faulty", "rpm_source": "speed_channel",
                          "rpm": 2190.0}, np.asarray(x), fs)
    assert abs(r["f_estimated"] - f0) < 0.02 and r["support_est"] and not r["support_reg"]
    assert r["class"] == "referencia dudosa" and r["four_pole_60hz_est"] and not r["four_pole_60hz_reg"]
    assert r["two_est_separable_from_60hz"]


def test_diag_report_and_report_only(tmp_path: Path) -> None:
    fs, f0 = 42000.0, 29.7
    t = np.arange(int(10 * fs)) / fs
    x = np.sin(2 * np.pi * f0 * t) + 0.6 * np.sin(4 * np.pi * f0 * t) + np.random.default_rng(1).normal(0, 1, len(t))
    meta = {"file": "O_7_2.mat", "bearing": 7, "state": "faulty", "rpm_source": "speed_channel", "rpm": 2190.0}
    df = pd.DataFrame([s7_diag.diag_row(meta, x, fs)])
    s7dir, out = tmp_path / "s7", tmp_path / "diag"
    s7dir.mkdir()
    out.mkdir()
    pd.DataFrame([{"source": "Ottawa", "id": "O_7_2.mat", "f_hat": float(df.f_estimated[0])}]).to_parquet(
        s7dir / "speed_rows.parquet")
    df.to_csv(out / "ottawa_speed_diag.csv", index=False)
    (out / "git_hash.txt").write_text("abc\n")
    s7_diag.report_only(s7dir, out)
    rep = (out / "report.md").read_text(encoding="utf-8")
    assert "| O_7_2.mat | 2190 |" in rep and "referencia dudosa" in rep and "4 polos" in rep
