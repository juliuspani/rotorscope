# Concept

## The idea in one sentence

A healthy machine vibrates "in its own way". Rotorscope learns that way from healthy recordings of **that** machine
and, for each new measurement, measures how far it departs from it. If it departs more than the machine's own healthy
data do, it raises an alarm; and only then does it look for the part that leaves a fingerprint.

## 1. Healthy baseline

- Healthy recordings of one machine, in one operating condition (speed and load), in time order.
- They are cut into **0.1 s windows**. The first half of the windows **fits** the detectors; the second half
  **calibrates** them: it tells how unusual, on this machine, the scores of healthy windows the detector never saw are.
- `fit-baseline` saves the baseline in two files (`.npz` with the numbers and `.json` with the configuration, the
  version and a hash of the data).

## 2. Detectors

Each detector gives a **score** per window (high = unusual). It is not a probability.

| detector | what it looks at |
|---|---|
| `rms` | the vibration level |
| `mahalanobis` | 6 features at once (level, peaks, kurtosis, shaft harmonics, envelope energy) |
| `env_sk` | the envelope energy in the band where impacts stand out the most (spectral kurtosis) |
| `combo` (default) | the three above, combined with Bonferroni |

None won on every rig ([Benchmark](benchmark.md)).

## 3. From the score to the conformal p-value

For a new window, the **conformal p-value** is, in essence, the fraction of healthy calibration windows that scored as
high or higher. If the new window scores higher than almost every healthy one, the p-value is small.

A measurement has K windows. Its p-value is **2 × the median of its windows' p-values** (Rüger's combination, valid
even if the windows depend on each other). **Alarm if p < α.**

Practical consequence: the smallest possible p-value depends on how many calibration windows there are. With the
combined detector (3 detectors) and α = 5%, **120 calibration windows (24 s of healthy signal)** are needed for an
alarm to be possible at all; with a single detector, 40 (8 s). If there are not enough, `diagnose` refuses and explains
why.

![Can you trust the alarms? Ottawa, same bearing](assets/figures/vista-d-en.png)

*Ottawa (15 bearings, same bearing): real false alarms on healthy machines against the promised maximum. Below the
"Real = promised" line, the promise is kept.*

## 4. Which part is failing?

Only if there is an alarm:

1. The shaft speed is estimated near the one you give (`--rpm`; or `--rpm-nominal`, experimental).
2. With the bearing geometry (`--bearing`, with a cited source), the frequencies at which each part would strike are
   computed: outer race (BPFO), inner race (BPFI), ball (BSF; a ball defect strikes both races, so its strongest line is usually 2×BSF, which the 1×–3× score includes) and cage (FTF).
3. In the envelope spectrum, the height of the peaks at 1×, 2× and 3× of each frequency is measured against the
   surrounding noise (evidence score, z).
4. A part is named only if its evidence is strong **and** clear against the second one. Otherwise, **ABSTAIN** with
   the reason ([Reading the result](interpretacion.md#abstain-i-dont-know)).

![Which part is failing? Envelope spectrum, CWRU OR021](assets/figures/vista-c-en.png)

*CWRU OR021 (development data, verified geometry): the peaks fall on the outer-race lines (BPFO 1–3×).*

## 5. Validity and warnings

`diagnose` checks whether the baseline is from the **same machine** (`asset_id`) and the **same condition** (speed
and load ± 5%). If not, it warns: "cross-machine mode: not validated". With a different sampling rate, it refuses.
