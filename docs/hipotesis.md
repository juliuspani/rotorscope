# Statistical assumptions

Rotorscope's promise is concrete: **the proportion of healthy windows with an alarm does not exceed α**. That promise
holds only under assumptions. Here they are, with what happens when they fail.

## What the conformal p-value guarantees

If the healthy calibration windows and the new healthy windows are **exchangeable** (you could shuffle them without
noticing), then P(p ≤ α) ≤ α.

This guarantee is:

- **marginal**: on average over many windows, not for each one;
- **per window**: not per machine, nor per recording, nor per hour;
- **conditional on exchangeability**: if the machine or its conditions change, it stops holding.

"No significant violation" on a rig **does not prove** that the guarantee holds: only that there is no evidence
against it with that data.

## 1. Exchangeability

It is plausible when the baseline and the measurement come from the **same machine, same condition, same sensor and
little time apart** (the "main mode"). On Ottawa (same bearing, test from the end of the same 10 s recording) and on Paderborn-C (same bearing and
condition) there were no significant violations, which is **not** a proof that the guarantee holds. With the API as
shipped, learning from the first healthy data of a new Paderborn bearing (S9), the per-window false alarms went
significantly above α at some baseline lengths: drift makes later healthy data non-exchangeable with the first.

Across different machines there is no reason for it to hold: on Paderborn, calibrating with other healthy bearings
raised an alarm on 98% of the measurements of new healthy bearings
([FAQ](faq.md#does-it-work-across-different-machines)).

## 2. Temporal dependence

The windows of a recording are not independent: they resemble their neighbours.

- The per-window p-value stays valid marginally.
- The measurement p-value uses Rüger's combination (2 × median), valid under **any** dependence between windows, at
  the cost of being conservative.
- Confidence intervals are computed **per independent unit** (bearing, recording or flight), never per window.
  Counting windows as if they were independent would give falsely narrow intervals.
- In continuous monitoring (IMS), false alarms per hour also have dependence between snapshots: the Poisson CI is
  optimistic if events cluster.

## 3. Change of conditions

Speed, load, temperature, sensor mounting or normal wear change the vibration without any fault. The measurement then
stops being exchangeable with the baseline and the guarantee does not hold.

- The API compares speed and load with the baseline's (± 5%) and warns if they are outside.
- On Paderborn, changing condition (e.g. from 1500 to 900 rpm) made **all 12 condition pairs** violate validity, also
  when recalibrating in the new condition.
- Practical fix: **one baseline per operating condition**.

## When we say "meets" (current validity rule, PROTOCOL_v8 and its addendum)

To claim that false alarms keep the promise on a rig we require, with a 95% CI per unit (applied in this order):

| verdict | condition |
|---|---|
| **violation** | the lower bound of the CI exceeds α |
| **insufficient power** | fewer than 10 healthy units |
| **does not meet (not significant)** | ≥ 10 units and point value > 2α, without a significant violation |
| **meets** | point value ≤ 2α, ≥ 10 units and upper bound ≤ 2α |
| **compatible with the promise** | point value ≤ 2α and ≥ 10 units, but upper bound > 2α |

If each unit contributes a single decision, or if the bootstrap is degenerate ([0; 0]), the CI is exact
(Clopper-Pearson) over units. Real example: 0 false alarms on 15 machines looks perfect, but the CI reaches 21.8%:
"compatible with the promise", not "meets".
