# Examples

Three runnable examples, with small included or synthetic data. CI runs them on every change.

```bash
uv sync
uv run python examples/01_quickstart/run.py
uv run python examples/02_new_machine/run.py
uv sync --extra bench    # example 03 reads parquet tables from results/
uv run python examples/03_reproduce_benchmark/run.py
```

| example | what it shows | data |
|---|---|---|
| [01_quickstart](https://github.com/juliuspani/rotorscope/tree/main/examples/01_quickstart) | from an Ottawa file to an HTML report, with abstention | Ottawa excerpt (CC BY 4.0, with attribution) |
| [02_new_machine](https://github.com/juliuspani/rotorscope/tree/main/examples/02_new_machine) | a baseline from your CSV files; how much healthy data is needed; when to use `--detector rms` | synthetic, seeded |
| [03_reproduce_benchmark](https://github.com/juliuspani/rotorscope/tree/main/examples/03_reproduce_benchmark) | regenerate BENCHMARK.md from `results/` and recompute one number | the repository's `results/` |

There is no drone example: Step 8 was a data audit only.

## 01 · Quickstart

Baseline from 10 s of healthy signal of Ottawa bearing 1 → the default detector cannot alarm (it needs 24 s) and the
CLI suggests `--detector rms` → with RMS: alarm (conformal p-value ≈ 3.9%) and "I don't know"
(`shaft_harmonic_overlap`, `weak_evidence`), with the reduced-detector warning in the report.

## 02 · New machine

Two paths with a synthetic "pump": with 10 s of healthy signal (only `--detector rms`, with a warning) and with 30 s
(default detector: the healthy measurement raises no alarm and the faulty one does, outer race). It includes the table
of how much healthy data is needed according to Step 9 ([FAQ](faq.md#how-much-healthy-data-do-i-need)).

## 03 · Reproduce the benchmark

Checks that BENCHMARK.md matches what is generated from `results/` and recomputes the "Ottawa-I, RMS, 8 s" row of
Step 9: 0 false alarms on 15 machines → "compatible with the promise" under the current rule (the protocol of the
time, v7, said "meets"; BENCHMARK keeps that verdict). The full from-scratch reproduction is in
[REPRO.md](https://github.com/juliuspani/rotorscope/blob/main/REPRO.md).
