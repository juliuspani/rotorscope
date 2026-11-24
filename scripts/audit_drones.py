"""Auditoría de ESTRUCTURA de los datos de drones (Paso 8): unidades por clase, duración, fs real, velocidad de motor.

Sin métricas de detección ni de identificación. Uso: uv run python scripts/audit_drones.py
→ results/drones_audit/audit.json y units.csv.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from rotorscope.io.drones import DroneRecording, dronepropb, padre, uavfd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "drones"
OUT = ROOT / "results" / "drones_audit"


def unit_row(r: DroneRecording) -> dict[str, Any]:
    row: dict[str, Any] = {"source": r.source, "vehicle": r.vehicle, "unit": r.unit, "healthy": r.healthy,
                           "fault": json.dumps(r.fault, ensure_ascii=False), "channels": len(r.signals)}
    for g, t in r.t.items():
        dt = np.diff(t)
        row[f"{g}_fs_hz"] = r.fs[g]
        row[f"{g}_duration_s"] = float(t[-1] - t[0])
        row[f"{g}_max_gap_ms"] = float(dt.max() * 1e3)
        row[f"{g}_n"] = len(t)
    if r.motor_rpm:
        rpm = np.concatenate([v for _, v in r.motor_rpm.values()])
        flying = rpm[rpm > 1000]  # muestras con el motor girando (descarta suelo / desarmado)
        row["motor_rpm_median"] = float(np.median(flying)) if len(flying) else float("nan")
        row["motor_rpm_p5"] = float(np.percentile(flying, 5)) if len(flying) else float("nan")
        row["motor_rpm_p95"] = float(np.percentile(flying, 95)) if len(flying) else float("nan")
        row["esc_rate_hz"] = float(np.median([len(t) / (t[-1] - t[0]) for t, _ in r.motor_rpm.values()]))
    if "speed_code" in r.meta:
        row["speed_code"] = r.meta["speed_code"]
    return row


def main() -> None:
    rows = []
    for mod, root in ((uavfd, DATA / "uavfd"), (padre, DATA / "padre"), (dronepropb, DATA / "dronepropb")):
        for p in mod.find_files(root):  # type: ignore[attr-defined]
            rows.append(unit_row(mod.load(p)))  # type: ignore[attr-defined]
            print(rows[-1]["source"], rows[-1]["unit"])
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "units.csv", index=False)
    summary = {}
    for (src, veh), g in df.groupby(["source", "vehicle"]):
        s: dict[str, Any] = {"units_healthy": int(g.healthy.sum()), "units_faulty": int((~g.healthy).sum())}
        if "speed_code" in g:
            s["healthy_by_speed_code"] = {str(k): int(v) for k, v in g[g.healthy].speed_code.value_counts().items()}
        fs_cols = [c for c in g.columns if c.endswith("_fs_hz") and g[c].notna().any()]
        s["fs_hz"] = {c[:-6]: [round(float(g[c].min()), 1), round(float(g[c].max()), 1)] for c in fs_cols}
        dur = [c for c in g.columns if c.endswith("_duration_s") and g[c].notna().any()]
        s["duration_s"] = {c[:-11]: [round(float(g[c].min()), 1), round(float(g[c].max()), 1)] for c in dur}
        gap = [c for c in g.columns if c.endswith("_max_gap_ms") and g[c].notna().any()]
        s["max_gap_ms"] = {c[:-11]: round(float(g[c].max()), 1) for c in gap}
        if "motor_rpm_median" in g and g.motor_rpm_median.notna().any():
            med = g.motor_rpm_median
            s["motor_rpm_median_range"] = [round(float(med.min())), round(float(med.max()))]
        summary[f"{src}/{veh}"] = s
    (OUT / "audit.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
