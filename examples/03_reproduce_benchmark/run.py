"""Example 03 — reproduce the benchmark without downloading data (see README.md in this folder).

Usage: uv sync --extra bench && uv run python examples/03_reproduce_benchmark/run.py
1. Regenerates BENCHMARK.md from results/ and checks that it matches the repository's (no number written by hand).
2. Recomputes from the stored decisions (results/s9/per_decision.parquet) the "Ottawa-I, RMS, 8 s" row of S9: per-
   decision FPR, its per-unit CI and the verdicts under rule v7 (the protocol's) and v8 (note only).
The verdict labels are those of the scientific records (Spanish); their English meaning is printed next to them.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

from rotorscope.stats import false_alarm_ci, false_alarm_verdict

ROOT = Path(__file__).resolve().parents[2]
EN = {"cumple": "meets", "compatible con lo prometido": "compatible with the promise", "violación": "violation",
      "potencia insuficiente": "insufficient power", "no cumple (sin significación)": "does not meet (not significant)"}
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
    v8 = false_alarm_verdict(ci.point, ci.lo, ci.hi, ci.n_units, 0.05)
    print(f"\nS9 · Ottawa-I · RMS · 8 s healthy: {int(d.alarm.sum())} false alarms in {len(d)} decisions "
          f"({ci.n_units} machines, {int(per_u['count'].max())} decision per machine)")
    print(f"  stored in metrics.json: FPR {stored['fpr']['point']:.3f} [{stored['fpr']['lo']:.3f}; "
          f"{stored['fpr']['hi']:.3f}] (bootstrap) → verdict v7: {stored['verdict']} "
          f"({EN.get(stored['verdict'], stored['verdict'])})")
    print(f"  recomputed: FPR {ci.point:.3f} [{ci.lo:.3f}; {ci.hi:.3f}] ({ci.method}) → rule v8: {v8} "
          f"({EN.get(v8, v8)})")
    assert ci.point == stored["fpr"]["point"] and ci.n_units == stored["n_units"]
    assert v8 == "compatible con lo prometido"


if __name__ == "__main__":
    main()
