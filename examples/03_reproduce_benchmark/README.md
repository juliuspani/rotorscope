# 03 · Reproduce the benchmark

## Without downloading anything (what CI runs)

```bash
uv sync --extra bench
uv run python examples/03_reproduce_benchmark/run.py
```

1. Regenerates [BENCHMARK.md](../../BENCHMARK.md) from `results/` (`scripts/make_benchmark.py --check`) and checks that
   it matches the repository's: no benchmark number is written by hand.
2. Recomputes one number from the stored decisions: the "Ottawa-I, RMS, 8 s" row of Step 9
   (`results/s9/per_decision.parquet`). It is 0 false alarms on 15 machines, one decision per machine. The protocol's
   verdict (v7) was "meets" (*cumple*); under rule v8 (Clopper-Pearson over machines, upper bound 21.8% > 10%) it
   would be **"compatible with the promise"** (*compatible con lo prometido*). The original verdict does not change
   (rule 3: nothing changes after seeing the test). The benchmark's records are kept in Spanish.

## From the raw data (hours and tens of GB; not run in CI)

The full sequence, with requirements, manual steps and real times, is in [REPRO.md](../../REPRO.md): a from-scratch
run on 2026-11-27 reproduced every number. Each result in `results/<step>/` keeps its `config.yaml` (with the seed)
and `git_hash.txt` (the evaluated commit). `rotorscope.bench.final` refuses to run if `PROTOCOL.md` has uncommitted
changes or if `results/<step>/` already exists: to repeat a step, do it in a separate clone.
