# Model card — Rotorscope 0.1.0

Rotorscope is not a model trained once for every machine: it is a **procedure** fitted on each machine's own healthy
history. This card describes that procedure, where it was tested and its limits. The numbers come from `BENCHMARK.md`
(generated from `results/`; the scientific records are kept in Spanish).

## What it does

- **Input**: vibration from a rotating machine (accelerometer; CSV, WAV, MAT or NPY), fs ≥ 2 kHz. Optional: measured
  speed (`rpm`) or nominal speed (`rpm_nominal`, experimental), load, machine identifier and a bearing geometry with a
  source.
- **Output**: alarm yes/no with its **conformal p-value**; state `healthy` / `fault` / `unknown`; part (outer race,
  inner race, ball, cage) or **ABSTAIN** with reasons; validity warnings; HTML report.
- **Detectors**: `combo` (default; Bonferroni of RMS, Mahalanobis and envelope energy in the band of maximum spectral
  kurtosis), or a single one (`rms`, `mahalanobis`, `env_sk`). Windows of 0.1 s; measurement p = min(1, 2·median of
  the window p-values) (Rüger).
- **Identification**: evidence in the envelope spectrum at 1×–3× of each defect frequency; rules with thresholds fixed
  on CWRU (z ≥ 25, margin ≥ 5) and explicit abstention.

## Intended use

- Monitoring **one machine against its own healthy history, in the same operating condition** (main mode).
- Research and teaching on calibrated alarms and abstention.

## Out-of-scope / not recommended uses

- Calibrating with **other machines or conditions** (cross-machine mode): it failed on Paderborn (98% false alarms on
  new healthy bearings). The API warns.
- Reading the p-value or the score as a **probability of failure**.
- Safety decisions without human supervision: **not validated on real industrial equipment**.
- Drones: there is only a data audit (no public dataset is enough).

## Data it was tested on

| source | role | independent units | licence |
|---|---|---|---|
| CWRU | development (thresholds, speed estimator) | 38 recordings | no explicit licence |
| Ottawa UORED-VAFCLS | test (S1–S3, S7, S9) | 20 bearings; main analysis n = 15 | CC BY 4.0 |
| Paderborn KAt | independent test (S4, S9) | 32 bearings (6 healthy, 12 artificial damage, 14 real), 4 conditions | CC BY-NC 4.0 |
| IMS (NASA PCoE) | run-to-failure test (S5, S9) | 12 bearings in 3 tests (4 fail) | no explicit licence; citation requested |
| UAV-FD, PADRE, DronePropB | audit only (Step 8) | ≤ 9 healthy flights per vehicle | CC BY 4.0 / **no licence** / CC BY 4.0 |

The independent unit is the bearing, the recording or the flight; confidence intervals are computed per unit.

## Main results (main mode)

- **False alarms** (95% CIs per unit, current rule PROTOCOL_v9: Chernoff–Hoeffding, valid with few units): Ottawa-I
  (same bearing, 15): per-window FPR at α = 5% of 2.7% [0.0; 29.2] (Mahalanobis), "compatible with the promise";
  **no false-alarm condition reaches "meets"** with the 6–15 healthy machines per rig. Paderborn-C (6 healthy):
  4.8–9.1%, insufficient power (and with the API as shipped, S9, the per-window rate reached twice α at some baseline
  lengths, not significant with 6 units: see BENCHMARK.md); IMS (8 that do not fail): 0.22 false alarms
  per 100 h [0.05; 0.64] with the combined detector **and the S5 event rule** (3 of 5 consecutive snapshots,
  6 h refractory), which the CLI does not apply: per snapshot it is 0.3 % [0.0; 0.8]. In Ottawa-I the healthy test
  is the end of the same 10 s recording as the baseline (the most favourable case).
- **Detection**: Ottawa-I, 15/15 on "faulty" with Mahalanobis or RMS; IMS (S5), the combined detector warns on 3 of
  the 4 bearings that fail (79 h and 75 h before the end on the two clear ones; the third, ~600 h before, is ambiguous)
  and does not warn on the one in test 3; Paderborn-A (cross-machine mode, not the main mode), the best of 7 detectors chosen afterwards was `env_sk` (AUROC
  0.94 [0.80; 1.00]).
- **Identification**: with abstention; low coverage outside CWRU (Ottawa 0.30 and Paderborn 0.09 with known speed,
  S7) and conditional precision of 0.67 (Ottawa) and 1.00 (Paderborn); these intervals are not reliable at this size (the
  Paderborn one is degenerate, [1.00; 1.00]).
- **Minimum healthy data** (S9): `combo` needs ≥ 24 s to be able to alarm; a single detector, ≥ 8 s (Ottawa: 0/15
  false alarms, "compatible with the promise" under rule v8).

## Assumptions and limits

- The guarantee P(p ≤ α) ≤ α is **marginal, per window**, and holds only under **exchangeability** between the healthy
  calibration windows and the new ones. It implies nothing per machine, per recording, per hour or under a change of
  conditions.
- Validation at **levels 1 and 2** (lab, same rig and different rigs). **Level 3 (real industrial equipment) is not
  shown.**
- Few units per rig (6–15 healthy): wide intervals; on Paderborn and IMS the false-alarm verdict is "insufficient
  power".
- Geometries are never invented: without a source, `verified = false` and identification abstains.

## What is NOT validated

- Real industrial equipment (level 3) and natural faults outside IMS.
- Cross-machine or cross-condition mode (it failed on Paderborn).
- `--rpm-nominal`: validated only on CWRU; on Ottawa 44 of 60 recordings have an error > 1%.
- The post-hoc rule of the outer 10% of the speed window (declared after seeing S7).
- The combined detector's "cold start": no rig with ≥ 10 machines had ≥ 24 s of healthy signal per machine.
- **Ottawa, recorded speed**: in 18 of 60 files (bearings 6–8 and 11–15) the file's speed has no support in the
  spectrum ("doubtful reference"). Since PROTOCOL_v7 they are excluded from every metric that uses that speed
  (identification); they stay in detection. Results before v7 do not change.
- Severity: the p-value saturates and does not order "developing" against "faulty".
- Drones: nothing (audit only).

## Licences

- Code: MIT. Fonts packaged for figures and reports: osifont (LGPL-3 with the font exception) and IBM Plex Mono (OFL).
- Data: not redistributed, except an excerpt of two Ottawa files (CC BY 4.0, attribution in
  `examples/data/ATTRIBUTION.md`). **Paderborn is CC BY-NC 4.0**: its results cannot support a commercial use without
  its authors' permission. PADRE declares no licence: nothing is redistributed. CWRU: ask its source before a
  commercial use.

## Reproducibility

Every number has a re-runnable script with a seed (`results/<step>/config.yaml` and `git_hash.txt`). The protocols are
committed to git before evaluating (`PROTOCOL.md`, hashes in `DECISIONS.md`). From-scratch reproduction:
[REPRO.md](https://github.com/juliuspani/rotorscope/blob/main/REPRO.md).
