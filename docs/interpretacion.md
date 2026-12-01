# Reading the result

`rotorscope diagnose` writes a JSON file and, with `--html`, a self-contained report (in English or, with `--lang es`,
in Spanish).

![Example HTML report (Ottawa, bearing 1)](assets/candidates/report.png)

## The conformal p-value

In reports and figures it is called **"Similarity to the healthy machine (conformal p-value)"**.

- **What it is**: the (adjusted) fraction of this machine's healthy behaviour that is at least as unusual as the
  measurement. High p = looks like the healthy machine; low p = departs from it.
- **What it is not**: it is not the probability that the machine fails, nor that it is healthy.
- **Alarm** if p < α. With α = 5%, on a healthy machine and in the baseline's conditions, at most ~5% of the windows
  would raise an alarm (marginal guarantee, see [Assumptions](hipotesis.md)).
- **Minimum p**: with few calibration windows the p-value cannot go very low. That is why `diagnose` requires a
  minimum (combined: 120 windows; single detector: 40) and warns with `low_calibration` when it is tight.

The "Is there an alarm?" chart shows one point per window; **below the red line = alarm**.

## State

| state | means |
|---|---|
| `healthy` | no alarm |
| `fault` | alarm and a part identified with strong and clear evidence |
| `unknown` | alarm, but **ABSTAIN**: it cannot say which part |

## ABSTAIN ("I don't know")

Abstaining is a legitimate answer: it is better than naming a part without evidence. Possible reasons:

| code | what it means |
|---|---|
| `no_alarm` | there is no alarm: the part is not searched for |
| `rpm_missing` | there is no speed (neither `--rpm` nor `--rpm-nominal`) |
| `rpm_uncertain` | the speed is too uncertain to separate the parts' frequencies |
| `geometry_unverified` | the bearing geometry is missing or has no source (it is never invented) |
| `geometry_ambiguous` | the possible bearing models (several `--bearing`) disagree |
| `fs_insufficient` | the sampling rate is not enough to see the parts' frequencies |
| `envelope_range` | the shaft is so fast that the 3rd harmonic of a defect frequency (usually 3×BPFI) is above the 1000 Hz of envelope spectrum analysed: the part is not named |
| `clipping` | the signal is saturated |
| `shaft_harmonic_overlap` | the parts' frequencies coincide with harmonics of the shaft rotation |
| `weak_evidence` | no part leaves a strong enough fingerprint |
| `ambiguous` | two parts leave similar fingerprints |

The report explains each reason in plain language.

## Warnings

| warning | what to do |
|---|---|
| cross-machine mode (`cross_machine`) | the baseline is from another machine or condition: the alarm is not calibrated. Fit a baseline for this machine and condition |
| validity not verifiable | `--asset-id` or the speed is missing: it cannot be checked |
| `single_detector` (reduced detector) | a single detector is used because there are not 24 s of healthy signal: limited evidence (BENCHMARK §S9) |
| `low_calibration` | few calibration windows: the alarm is not very sensitive. Lengthen the baseline |
| `rpm_nominal_experimental` | speed estimated from the nominal value: validated on CWRU only |

## Evidence for each part

The "Evidence for each part" table gives the **evidence score (z)**: the mean height of the part's peaks above its
surrounding noise. It is not a probability either. A part is named if its score is ≥ 25 and beats the second by ≥ 5
(thresholds fixed in development on CWRU).
