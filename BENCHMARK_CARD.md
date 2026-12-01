# Benchmark card — Rotorscope

How Rotorscope is evaluated, in short. The details, with every number, are in `BENCHMARK.md` (generated from
`results/` by `scripts/make_benchmark.py`; the scientific records are kept in Spanish). The protocols are in
`PROTOCOL.md` (v1–v8; hashes in `DECISIONS.md`).

## Evaluation rules

- **Independent unit**: the bearing, the recording or the flight; never the window. 95% CIs per unit (bootstrap over
  units or Clopper-Pearson).
- **Protocol before the test**: each protocol is committed to git before the test data are loaded; test data are
  loaded only by `rotorscope.bench.final`, which requires the protocol without pending changes and records the commit.
  Nothing changes after seeing the test: changes are declared as a new version (PROTOCOL_vN), not retroactive.
- **False-alarm validity** (current rule: PROTOCOL_v8 and its addendum, with the per-unit Chernoff–Hoeffding CI of
  PROTOCOL_v9, validated by a coverage simulation in `results/v9_sim/`), five levels: violation / insufficient power
  (< 10 units) / does not meet (not significant) (≥ 10 units and point > 2α) / meets (point ≤ 2α, ≥ 10 units and upper
  bound ≤ 2α) / compatible with the promise (upper bound > 2α). Earlier verdicts do not change; `BENCHMARK.md` notes how
  they would read. This card uses the current rule.
- No number without a re-runnable script with a seed.

## Data, units and scenarios

| source | role | units | scenarios |
|---|---|---|---|
| CWRU | development: identification thresholds, speed estimator | 38 recordings | — |
| Ottawa UORED-VAFCLS (42 kHz, 10 s per recording) | test | 20 bearings × (healthy, developing, faulty); main analysis n = 15 (ball bearings 11–15 have the load confounded with the fault) | I: same bearing; II: new bearing, calibrated on the others |
| Paderborn KAt (64 kHz, 4 s measurements) | independent test | 32 bearings 6203 (6 healthy, 12 artificial damage, 14 real), 4 conditions, 20 measurements per bearing and condition | A: other bearings, same condition; B: other condition; C: same bearing and condition |
| IMS (NASA PCoE, 1 s snapshots every ~10 min) | run-to-failure test | 3 tests, 12 bearings (4 fail, 8 do not) | main mode: first 10% of each bearing as baseline |
| UAV-FD, PADRE, DronePropB | audit (Step 8), no evaluation | ≤ 9 healthy flights per vehicle | — |

## Evaluated steps

| step | question | result (summary) |
|---|---|---|
| S1–S3 (Ottawa) | calibrated alarm and detection? | I: Mahalanobis per window "compatible with the promise" (2.7% [0.0; 29.2], 15 bearings; "meets" under v8); II: combined per recording "compatible with the promise" (1/15, CI 0.00–0.32) (S3: GO under its protocol) |
| S2 (Ottawa) | identification with abstention? | REVIEW: the geometry makes defects coincide with shaft harmonics |
| S4 (Paderborn) | does it generalise to another rig? | C: insufficient power (6 healthy bearings); A and B violate (cross-machine mode not recommended); identification REVIEW |
| S5 (IMS) | lead time and false alarms over time? | warns on 3 of 4; 0.22 false alarms per 100 h [0.05; 0.64] |
| S7 (CWRU, Ottawa, Paderborn) | speed from the nominal value? | good on CWRU, poor on Ottawa, fair on Paderborn → EXPERIMENTAL |
| S9 (Ottawa, Paderborn, IMS) | how much healthy data does a new machine need? | combined ≥ 24 s (not attainable on Ottawa); a single detector, 8 s on Ottawa ("compatible with the promise" under v8) |

## Limits

- Validation levels 1 (same rig) and 2 (different rigs) only. **Level 3 (real industrial equipment): no.**
- Few units (6–15 healthy per rig): wide CIs; several conditions give "insufficient power".
- Seeded faults (Ottawa, artificial Paderborn) or accelerated ones (real Paderborn, IMS): not natural plant faults.
- IMS: discontinuous snapshots and temporal dependence; "end of the test" is not the exact moment of failure.
- Re-evaluations motivated by a result (S2 with rule C1, the S4_v5 annex, the S7 post-hoc addendum) **are not
  independent** and are marked as such.

## What is not validated (and why)

- **Ottawa, doubtful speed reference in 18 of 60 files** (bearings 6–8 and 11–15): the recorded speed has no support
  in the spectrum. Excluded from the metrics that use that speed since PROTOCOL_v7; earlier results (S1–S7) do not
  change and Ottawa identification in those steps must be read with this note.
- Cross-machine or cross-condition mode, `--rpm-nominal` outside CWRU, the combined detector's cold start and any
  result on drones.

## Licences per source

| source | licence | what it implies |
|---|---|---|
| Ottawa UORED-VAFCLS | CC BY 4.0 | commercial use allowed with attribution; the repository includes an excerpt of 2 files, with attribution |
| Paderborn KAt | CC BY-NC 4.0 | non-commercial use only; not redistributed |
| CWRU | no explicit licence | ask before a commercial use; not redistributed |
| IMS (NASA PCoE) | no explicit licence; citation requested | ask before a commercial use; not redistributed |
| UAV-FD, DronePropB | CC BY 4.0 | not redistributed |
| PADRE | **no licence declared** in the repository | nothing is redistributed; downloaded from the original |

## How to reproduce

`examples/03_reproduce_benchmark/` regenerates `BENCHMARK.md` from `results/` without downloading anything. From the
raw data: [REPRO.md](https://github.com/juliuspani/rotorscope/blob/main/REPRO.md) (full sequence, requirements and
real times; a from-scratch run on 2026-11-27 reproduced every number).
