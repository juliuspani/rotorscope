"""Añade a results/s1/report.md un anexo (sin volver a evaluar): detección de 'en desarrollo' por escenario, leída de
results/s1/metrics.json, y la nota de la carga confundida en los rodamientos 11–15. Idempotente.

Uso:  uv run python scripts/s1_addendum.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S1 = ROOT / "results" / "s1"
MARK = "## Anexo (2026-11-18, sin reevaluar)"


def main() -> None:
    m = json.loads((S1 / "metrics.json").read_text())["results"]
    lines = [MARK, "",
             "Leído de `results/s1/metrics.json` (misma ejecución de `bench.final`; no se ha vuelto a evaluar).", "",
             "### Detección del estado 'en desarrollo' por escenario (α = 0,05, alarma ≥ 3 de 30 ventanas, "
             "Clopper-Pearson 95 %)", "",
             "| método | escenario I | escenario II |", "|---|---|---|"]
    for meth in m["I"]["methods"]:
        cells = []
        for scen in ("I", "II"):
            d = m[scen]["methods"][meth]["by_alpha"]["0.05"]["detect_developing"]
            cells.append(f"{d['k']}/{d['n']} = {d['rate']:.2f} [{d['lo']:.2f}, {d['hi']:.2f}]")
        lines.append(f"| {meth} | " + " | ".join(cells) + " |")
    lines += ["", "### Carga confundida en los rodamientos 11–15 (bola)", "",
              "Los sanos H_11_0…H_15_0 se grabaron a 400 N y sus estados 'en desarrollo' y 'fallo' a 0 N (DATA.md). En "
              "estos 5 rodamientos, la detección de S1 no distingue el fallo del cambio de carga. Las cifras de S1 los "
              "incluyen (n = 20). Desde PROTOCOL_v2 (Paso 2) se excluyen del análisis principal y se reportan aparte "
              "como \"confundidos\". metrics.json no guarda resultados por rodamiento, así que aquí no se recalcula S1 "
              "sin ellos.", ""]
    text = (S1 / "report.md").read_text(encoding="utf-8")
    text = text.split("\n" + MARK)[0].rstrip("\n") + "\n\n" + "\n".join(lines)
    (S1 / "report.md").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
