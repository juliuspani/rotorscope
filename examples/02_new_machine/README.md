# 02 · A new machine with your own data (CSV)

```bash
uv run python examples/02_new_machine/run.py         # outputs in examples/02_new_machine/out/
```

The script creates, with a fixed seed, the vibration of a "pump" (`pump-7`, 1500 rpm, 20 kHz): three healthy files of
10 s, one healthy measurement and one with an outer-race fault. They are **synthetic**: they show the workflow, not
how well Rotorscope works (that is in [BENCHMARK.md](../../BENCHMARK.md)).

## With your data

- One CSV per recording, **one column** with the vibration (optional header) or several (choose with `--channel N`).
  `--fs` is required for CSV, NPY and MAT; WAV carries it.
- The healthy files go **in time order**: the first half of the windows fits the detectors and the second half
  calibrates them.
- **Same machine, same condition**: the same `--asset-id`, the speed (`--rpm`) and, if you know it, the load
  (`--load`). If you measure on another machine or at another speed, the alarm is no longer calibrated and the report
  says so.
- `--bearing`: a model from the catalogue (`rotorscope bearings`) or a JSON with `n_balls`, `d_ball`, `d_pitch` and
  `source`. Without a source the geometry stays `verified=false` and identification abstains.

## How much healthy data is needed? (Step 9, `results/s9/report.md`)

| detector | minimum to be **able** to alarm (α = 5%) | what is known about its false alarms |
|---|---|---|
| `combo` (default: RMS + Mahalanobis + envelope) | 120 calibration windows = **24 s** healthy | Ottawa (10 s per machine): not attainable. IMS (8 machines): 7.0% [0.0; 21.1] with 4 h and 0.6% [0.0; 1.8] with 16 h, without power to claim it. Paderborn (6): 0–4% with 24–56 s, without power |
| a single detector (`rms`, `env_sk`, `mahalanobis`) | 40 windows = **8 s** healthy | Ottawa (15 machines): 0 false alarms out of 15 with 8 s → under rule v8, **"compatible with the promise"**: the exact CI reaches 21.8%. IMS with RMS and 1 h: 50% (violation, 2 machines) |

An honest reading:
- The 24 s and the 8 s are **arithmetic minimums** for an alarm to be possible, not guarantees that it goes well.
- With more healthy data (on IMS, hours) false alarms go down; no rig has ≥ 10 machines with long recordings, so the
  "cold start" is not really measured (ROADMAP v0.2).

## When to use `--detector rms`?

Only if you **cannot** gather 24 s of healthy signal from the machine in the same condition. Rotorscope does not
switch detector on its own: if the baseline does not reach the combined detector, `fit-baseline` and `diagnose` say
so and suggest `--detector rms` (limited evidence: see BENCHMARK §S9). With `--detector rms` the report shows the
**reduced detector** warning. As soon as you have ≥ 24 s of healthy signal, fit the baseline again and use the
combined detector.

The script walks both paths:
- **A, 10 s healthy**: `fit-baseline` suggests RMS; `diagnose` with the combined detector refuses (exit code 2); with
  `--detector rms` it raises an alarm on the faulty measurement, with the warning.
- **B, 30 s healthy** (the three files): the combined detector can now alarm; the healthy measurement raises no alarm
  and the faulty one does (outer race).
