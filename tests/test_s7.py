"""S7 con señales sintéticas de velocidad conocida y nominal desviada un 3 %: filas, resumen, informe y salidas."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from test_api import FS, GEOM, RPM, faulty

from rotorscope.bench import s7


def _rows() -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    speed, ids = [], []
    for i, (src, dev) in enumerate([("CWRU", 0.03), ("CWRU", -0.03), ("Ottawa", 0.03), ("Ottawa", 0.0)]):
        x = faulty(4, 10 + i)
        row, est = s7._speed_row(src, f"{src}-{i % 2}", f"rec{i}", x, FS, RPM / 60, (1 + dev) * RPM / 60)
        speed.append(row)
        ids += s7._id_rows(src, f"{src}-{i % 2}", f"rec{i}", x, FS, "outer", {"g": GEOM}, RPM / 60, 0.0, est, None)
    return speed, ids


def test_speed_and_identification_rows() -> None:
    speed, ids = _rows()
    for r in speed:
        assert abs(float(r["f_hat"]) - RPM / 60) < 0.1 and not r["at_edge"] and not r["large"]  # type: ignore[arg-type]
    assert {r["arm"] for r in ids} == set(s7.CONFIG["arms"]) and len(ids) == 12
    real = [r for r in ids if r["arm"] == "real"]
    assert all(r["pred"] == "outer" for r in real)


def test_summary_report_and_outputs(tmp_path: Path) -> None:
    speed, ids = _rows()
    res = s7.run_final(speed, ids, tmp_path / "s7", "abc123", {})  # type: ignore[arg-type]
    assert set(res["speed"]) == {"CWRU", "Ottawa"} and set(res["identification"]) == {"CWRU", "Ottawa"}
    v = res["speed"]["CWRU"]
    assert v["n_recordings"] == 2 and v["n_large"] == 0 and np.isfinite(v["median_abs_err_hz"]["point"])
    for f in ("report.md", "metrics.json", "speed_rows.parquet", "identification_rows.parquet", "per_unit.parquet",
              "fig_speed_error.png"):
        assert (tmp_path / "s7" / f).exists()
    rep = (tmp_path / "s7" / "report.md").read_text(encoding="utf-8")
    assert "a partir de la nominal" in rep and "diferencia pareada" in rep
    assert json.loads((tmp_path / "s7" / "metrics.json").read_text(encoding="utf-8"))["speed"]["Ottawa"]["n_units"] == 2
