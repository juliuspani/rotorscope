# Rotorscope — vibration diagnostics that know their limits

**Open source (MIT) · v0.1.0 · research tool, validated on laboratory rigs only**

## The problem

Vibration monitoring tools give scores and thresholds, but rarely say how many false alarms to expect on a healthy
machine. Models trained on other machines often fail on yours, and fault labels are given without the evidence
behind them, or when there is none.

## The solution

1. **Calibrated alarm.** Each measurement is compared with the healthy history of *the same machine* and gets a
   conformal p-value. Under its assumptions (same machine, condition, sensor and mounting) the false-alarm rate is
   controlled on average: a stated error rate, not a guess.
2. **Physical evidence.** A part is named only if its defect frequencies (BPFO, BPFI, BSF, FTF) stand out in the
   envelope spectrum, with a bearing geometry that has a cited source.
3. **Explicit abstention.** Otherwise it says "I don't know" and why (`shaft_harmonic_overlap`, `weak_evidence`…).

## The evidence

- **Pre-registered protocols**: every evaluation protocol was committed to git, with its hash in `DECISIONS.md`,
  before the test data were loaded; the evaluation code refuses to run otherwise.
- **The unit is the machine, never the window**: all 95 % confidence intervals are per bearing.
- **Reproducible**: the whole benchmark was re-run from a clean clone and every number matched (`REPRO.md`).

## Results (from `BENCHMARK.md`)

| question | result |
|---|---|
| False alarms, same bearing (Ottawa, 15 bearings) | 2.7 % [0.0; 29.2] per window at α = 5 %: compatible with the promise |
| False alarms, new machine with 8 s of healthy data (Ottawa, 15) | 0/15, CI [0.0; 21.8] %: compatible with the promise |
| Detection, same bearing (Ottawa) | the "faulty" state in 15/15 bearings |
| Warning before failure (IMS run-to-failure) | 3 of 4 failing bearings; 79.0 h and 74.7 h before the end in the two clear cases |
| Calibrated on *other* machines (Paderborn) | 98.3 % false alarms, CI from 26.4 %: **violation** — not recommended |
| Naming the part (Ottawa) | answers in 0.33 [0.13; 0.53] of faults, correct in 0.60 [0.00; 0.91] of those |

## The limits

- Validated on laboratory rigs (level 1) and, only partly, on different rigs (level 2). **Not validated on
  industrial equipment.** Not for safety or other critical decisions without human supervision.
- With 6–15 healthy machines per public rig, "meets the promise" cannot be certified (it would take about 40): the
  best verdict is "compatible with the promise".
- It needs healthy data from the same machine (24 s for the default detector, 8 s for a single one).

## Roadmap

v0.2: a rig with ≥ 10 healthy machines and long recordings; shaft speed from motor current. Then industrial pilots
(level 3), drones (data wanted) and other domains.

## Contact

GitHub: [juliuspani/rotorscope](https://github.com/juliuspani/rotorscope) · issues and data contributions welcome.
