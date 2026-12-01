# Benchmark

A visual summary. **Every number is generated from `results/`** by `scripts/make_benchmark.py`; none is written by
hand. The short version is the [benchmark card](benchmark_card.md). The full tables, verdict by verdict with their
protocol, are in [BENCHMARK.md](https://github.com/juliuspani/rotorscope/blob/main/BENCHMARK.md), kept in Spanish as
the scientific record together with `PROTOCOL.md` and `DECISIONS.md`. A from-scratch run reproduced every number
([REPRO.md](https://github.com/juliuspani/rotorscope/blob/main/REPRO.md)).

![How much healthy data does a new machine need?](assets/figures/s9_healthy_data-en.png)

*Step 9: real false alarms on healthy machines against the healthy data used to learn, per rig. The dashed line marks
the promise (α = 5%).*

![Does it warn before the failure? IMS](assets/figures/ims_run_to_failure-en.png)

*Step 5 (IMS): similarity to the healthy machine over time until the end of the test, 4 bearings that fail.*

![Does saying “I don't know” reduce mistakes? Ottawa](assets/figures/risk_coverage-en.png)

*Step 2 (Ottawa): Rotorscope's rule against always answering.*

## Calibration on another rig (Step 4, Paderborn)

The calibration holds on the same bearing and condition (scenario C, no significant violations, but only 6 healthy bearings: insufficient power) and fails across bearings or
conditions (scenario A: 98% false alarms on new healthy bearings; scenario B: all 12 condition pairs violate). That is
why the cross-machine mode is not recommended. Figures: `results/s4/fig_validity_ABC.png` and
`results/s4/report.md` in the repository.

## Main numbers

| question | result |
|---|---|
| False alarms, same bearing (Ottawa-I, 15) | per window at α = 5%: 2.7% [0.0; 29.2] Mahalanobis — "compatible with the promise" (CI of PROTOCOL_v9; "meets" with the earlier bootstrap CI) |
| False alarms, new bearing (Ottawa-II, 15) | combined, per recording: 1/15 [0.00; 0.32] — "compatible with the promise" |
| False alarms over time (IMS, 8 that do not fail) | 0.22 per 100 h [0.05; 0.64] |
| Warning before failure (IMS, 4 that fail) | 3 of 4; 74.7 h before the end on test 2, bearing 1 |
| Cross-machine (Paderborn-A) | 98% false alarms [93; 100]: violation |
| Identification (Ottawa, Paderborn, known speed) | coverage 0.30 and 0.09; conditional precision 0.67 and 1.00, wide CIs |
| Minimum healthy data (S9) | combined ≥ 24 s; single detector 8 s on Ottawa (0/15, CI up to 21.8%: "compatible with the promise") |
