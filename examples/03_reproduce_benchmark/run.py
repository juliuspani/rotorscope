"""Ejemplo 03 — reproducir el benchmark sin descargar datos (ver README.md de esta carpeta).

Uso: uv run python examples/03_reproduce_benchmark/run.py
1. Regenera BENCHMARK.md desde results/ y comprueba que coincide con el del repositorio (ningún número a mano).
2. Recalcula desde las decisiones guardadas (results/s9/per_decision.parquet) la fila "Ottawa-I, RMS, 8 s" de S9:
   FPR por decisión, su IC por unidad y los veredictos con la regla v7 (la del protocolo) y la v8 (solo nota).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

from rotorscope.stats import false_alarm_ci, false_alarm_verdict

ROOT = Path(__file__).resolve().parents[2]
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    print("$ python scripts/make_benchmark.py --check", flush=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "make_benchmark.py"), "--check"], check=True)

    s9 = ROOT / "results" / "s9"
    stored = json.loads((s9 / "metrics.json").read_text(encoding="utf-8"))["false_alarms"]["Ottawa-I"]["rms"]["8.0"]
    dec = pd.read_parquet(s9 / "per_decision.parquet")
    d = dec[(dec.bank == "Ottawa-I") & (dec.detector == "rms") & (dec.grid == 8.0) & (dec.item == "healthy")]
    per_u = d.groupby("unit").alarm.agg(["mean", "count"])
    ci = false_alarm_ci(per_u["mean"].tolist(), per_u["count"].tolist(), n_boot=2000, seed=20261124)
    print(f"\nS9 · Ottawa-I · RMS · 8 s sanos: {int(d.alarm.sum())} falsas alarmas en {len(d)} decisiones "
          f"({ci.n_units} máquinas, {int(per_u['count'].max())} decisión por máquina)")
    print(f"  guardado en metrics.json: FPR {stored['fpr']['point']:.3f} [{stored['fpr']['lo']:.3f}; "
          f"{stored['fpr']['hi']:.3f}] (bootstrap) → veredicto v7: {stored['verdict']}")
    print(f"  recalculado: FPR {ci.point:.3f} [{ci.lo:.3f}; {ci.hi:.3f}] ({ci.method}) → regla v8: "
          f"{false_alarm_verdict(ci.point, ci.lo, ci.hi, ci.n_units, 0.05)}")
    assert ci.point == stored["fpr"]["point"] and ci.n_units == stored["n_units"]
    assert false_alarm_verdict(ci.point, ci.lo, ci.hi, ci.n_units, 0.05) == "compatible con lo prometido"


if __name__ == "__main__":
    main()
