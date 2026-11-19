"""Auditoría de ESTRUCTURA de IMS (antes de evaluar): ficheros, fechas de los nombres, intervalos, paradas y forma
(filas × columnas) de cada snapshot. Nunca mira los valores de la vibración (solo cuenta líneas y tabuladores).

Uso:  uv run python scripts/audit_ims.py   → data/ims/audit.json (y resumen por pantalla)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rotorscope.io import ims  # noqa: E402


def shape(path: Path) -> tuple[int, int]:
    with path.open("rb") as f:
        first = f.readline()
        n = 1 + sum(1 for _ in f)
    return n, first.count(b"\t") + 1


def main() -> None:
    root = ROOT / "data" / "ims"
    files = ims.find_files(root)
    out: dict[str, object] = {}
    for t in ims.TESTS:
        fs = files[t]
        ts = [ims.timestamp(p.name) for p in fs]
        gaps_min = np.array([(b - a).total_seconds() / 60 for a, b in zip(ts[:-1], ts[1:], strict=True)])
        shapes: dict[str, int] = {}
        for p in fs:
            k = "x".join(map(str, shape(p)))
            shapes[k] = shapes.get(k, 0) + 1
        stops = [(ts[i].isoformat(sep=" "), round(float(g) / 60, 2)) for i, g in enumerate(gaps_min) if g > 30]
        n = ims.README_N_FILES[t]  # recuento del Readme (rango documentado; ver DATA.md §5)
        n_base = int(np.floor(0.10 * n))
        out[t] = {"folder": str(fs[0].parent.relative_to(root)) if fs else None, "n_files": len(fs),
                  "readme_n_files": n, "readme_end_matches": fs[n - 1].name == ims.README_END[t],
                  "first": ts[0].isoformat(sep=" "), "last": ts[-1].isoformat(sep=" "),
                  "calendar_h": (ts[-1] - ts[0]).total_seconds() / 3600,
                  "interval_min": {"median": float(np.median(gaps_min)), "min": float(gaps_min.min()),
                                   "max": float(gaps_min.max())},
                  "n_intervals_5min": int(np.sum(np.abs(gaps_min - 5) < 1)),
                  "stops_gt_30min": {"n": len(stops), "hours_total": round(sum(s[1] for s in stops), 2),
                                     "list": stops},
                  "operating_h_gaps_le_30min": float(gaps_min[gaps_min <= 30].sum() / 60),
                  "shapes_rows_x_cols": shapes,
                  "baseline": {"n_base": n_base, "fit": n_base // 2, "cal": n_base - n_base // 2,
                               "cal_windows": (n_base - n_base // 2) * 10,
                               "baseline_end": ts[n_base].isoformat(sep=" ") if n else None,
                               "healthy_phase_end": ts[int(np.floor(0.5 * n))].isoformat(sep=" ") if n else None}}
        o = out[t]
        assert isinstance(o, dict)
        print(t, {k: v for k, v in o.items() if k != "stops_gt_30min"}, "paradas:", o["stops_gt_30min"]["n"],
              o["stops_gt_30min"]["hours_total"], "h")
    (root / "audit.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
