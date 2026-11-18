"""Auditoría de Paderborn ANTES de evaluar: estructura, metadatos y hojas de datos. No mira la vibración (solo su
longitud), así que no da información sobre el resultado.

Uso:  uv run --with pypdf python scripts/audit_paderborn.py   → data/paderborn/audit.json (fuera del repo) y resumen

Comprueba: 32 códigos × 4 condiciones × 20 mediciones; nombre de variable = nombre de fichero; canales presentes;
longitud de la vibración; velocidad, par y fuerza registrados frente a la condición nominal; y, de cada hoja de datos
({código}.pdf), designación, fabricante, nº y diámetro de bolas, diámetro primitivo y ángulo.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from rotorscope.io import paderborn

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "paderborn"
FIELDS = {"designation": r"bore code\)\s*-\s*(\S+)", "pitch_mm": r"Pitch circle diameter\s*mm\s*([\d.]+)",
          "n_balls": r"Number of rolling elements\s*pc\.\s*(\d+)",
          "ball_mm": r"Rolling element diameter\s*mm\s*([\d.]+)", "angle_deg": r"Nominal pressure angle\s*\S*\s*(\d+)",
          "manufacturer": r"Manufacturer\s*-\s*(\S+)"}


def fact_sheet(code: str) -> dict[str, str | None]:
    import pypdf

    pdfs = [p for p in (DATA / code).rglob(f"{code}.pdf")]
    if not pdfs:
        return {"file": None}
    text = "\n".join((pg.extract_text() or "") for pg in pypdf.PdfReader(pdfs[0]).pages)
    out: dict[str, str | None] = {"file": pdfs[0].relative_to(DATA).as_posix()}
    for k, rx in FIELDS.items():
        m = re.search(rx, text)
        out[k] = m.group(1) if m else None
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    files = paderborn.find_files(DATA)
    audit: dict[str, object] = {"n_files": len(files)}
    missing = [(c, k, n) for c in paderborn.ALL_CODES for k in paderborn.CONDITIONS for n in range(1, 21)
               if (c, k, n) not in files]
    extra = sorted({c for c, _, _ in files} - set(paderborn.ALL_CODES))
    audit["missing"], audit["unknown_codes"] = missing, extra
    per_cond: dict[str, dict[str, list[float]]] = {k: {"rpm": [], "torque": [], "force": [], "len": []}
                                                   for k in paderborn.CONDITIONS}
    problems = []
    for (_code, cond, _n), p in sorted(files.items()):
        try:
            r = paderborn.load(p)
        except Exception as e:  # noqa: BLE001 — se registra cualquier fichero ilegible
            problems.append(f"{p.name}: ilegible ({type(e).__name__}: {e})")
            continue
        if r.meta["variable"] != p.stem:
            problems.append(f"{p.name}: variable {r.meta['variable']}")
        if r.meta["rpm_source"] != "speed_channel":
            problems.append(f"{p.name}: velocidad registrada {r.meta['rpm_registered']:.0f} fuera de ±5 % → nominal")
        d = per_cond[cond]
        d["rpm"].append(float(r.meta["rpm_registered"]))  # type: ignore[arg-type]
        d["torque"].append(float(r.meta["torque_Nm"]))  # type: ignore[arg-type]
        d["force"].append(float(r.meta["force_N"]))  # type: ignore[arg-type]
        d["len"].append(float(r.meta["n_samples"]))  # type: ignore[arg-type]
        del r
    audit["problems"] = problems
    audit["conditions"] = {k: {q: {"min": float(np.min(v)), "median": float(np.median(v)), "max": float(np.max(v))}
                               for q, v in d.items() if v} for k, d in per_cond.items()}
    sheets = {c: fact_sheet(c) for c in paderborn.ALL_CODES}
    audit["fact_sheets"] = sheets
    geo = Counter((s.get("designation"), s.get("n_balls"), s.get("ball_mm"), s.get("pitch_mm"), s.get("angle_deg"))
                  for s in sheets.values())
    audit["geometry_counts"] = {str(k): v for k, v in geo.items()}
    audit["manufacturers"] = dict(Counter(str(s.get("manufacturer")) for s in sheets.values()))
    (DATA / "audit.json").write_text(json.dumps(audit, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"ficheros: {len(files)} (esperados 2560); faltan {len(missing)}; códigos desconocidos {extra}")
    print(f"problemas ({len(problems)}):", *problems[:20], sep="\n  ")
    for k, d in audit["conditions"].items():  # type: ignore[attr-defined]
        print(k, {q: (round(v["min"], 2), round(v["median"], 2), round(v["max"], 2)) for q, v in d.items()})
    print("geometría (designación, bolas, Ø bola, Ø primitivo, ángulo):", audit["geometry_counts"])
    print("fabricantes:", audit["manufacturers"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
