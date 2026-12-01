# Rotorscope: building a vibration diagnostic that says how often it is wrong

*Rotorscope v0.1.0 is an open-source (MIT) engine to diagnose rotating machinery from vibration. This article
explains how it was built and evaluated, what worked, what did not, and what we learnt. Every number comes from
[`BENCHMARK.md`](../../BENCHMARK.md), which is generated from `results/` by scripts with fixed seeds.*

## Why another vibration tool

Condition monitoring of bearings is a mature field, yet three things are still hard to get from most tools. First,
a stated false-alarm rate: thresholds are tuned by hand, and nobody can say how often a healthy machine will raise an
alarm. Second, robustness to a new machine: models trained on one rig often break on another, because load, sensor
and mounting change what "normal" looks like. Third, honesty about the fault label: a tool that always names a part
will sometimes name the wrong one with full confidence.

Rotorscope is built around those three gaps. It does not try to be the most accurate classifier; it tries to be
explicit about what it knows.

## Method

**A baseline from the machine's own healthy history.** The signal is cut into 0.1 s windows. For each window we
compute simple features (RMS, a robust Mahalanobis distance on a few window statistics, and the energy of the
envelope in the band with the highest spectral kurtosis). Half of the healthy windows fit the detectors; the other
half calibrate them.

**Conformal p-values.** A new window gets a p-value: the share of calibration windows that look at least as unusual.
If the healthy calibration windows and the new ones are exchangeable (same machine, same operating condition, same
sensor and mounting), the probability of a p-value below α is at most α. That is the false-alarm guarantee, and it is
deliberately narrow: it is marginal (on average over windows and over the calibration set), not per machine or per
hour, and it says nothing when conditions change. Several detectors are combined with a Bonferroni-type rule, and a
measurement-level p-value is built from its windows.

**Physical evidence and abstention.** Only after an alarm does Rotorscope try to name the part. With the shaft speed
and a bearing geometry that has a cited source, it computes the defect frequencies (outer race, inner race, ball,
cage) and measures how much their first three harmonics stand out in the envelope spectrum. A part is named only if
its evidence is strong and clearly above the next candidate, and only if all the candidate geometries agree.
Otherwise the answer is "I don't know", with a reason: the defect lines coincide with shaft harmonics, the evidence is
weak, the speed is uncertain, the geometry has no source, the signal is clipped. Geometries and metadata are never
invented.

## Pre-registered protocols

The evaluation was organised in steps (S1 to S9), each with a written protocol. Every protocol was committed to git
before its test data were loaded; the commit hash is recorded in [`DECISIONS.md`](../../DECISIONS.md), and the
evaluation entry point (`rotorscope.bench.final`) refuses to run if the protocol has uncommitted changes. Changing a
threshold or a test after seeing the result was forbidden: changes became new protocol versions (PROTOCOL_v2 to
PROTOCOL_v9), applied without retroactive effect. The independent unit is the bearing, never the window, and all
confidence intervals are per unit.

Development used CWRU. The tests used three public rigs: Ottawa (20 bearings, 10 s recordings in healthy, developing
and faulty states), Paderborn (32 bearings, 4 operating conditions) and IMS (run-to-failure tests, 12 bearings). The
whole benchmark was later re-run from a clean clone; every number matched ([`REPRO.md`](../../REPRO.md)).

## Results

The headline results, with the current verdict rule:

- **False alarms on the same bearing** (Ottawa, 15 bearings): 2.7 % [0.0; 29.2] per window at α = 5 % with the
  Mahalanobis detector. Verdict: *compatible with the promise*.
- **A new machine with little healthy data** (Ottawa, 15): with 8 s of healthy signal and a single detector, 0 false
  alarms in 15 machines, CI [0.0; 21.8] %: again *compatible with the promise*. The default detector needs at least
  24 s just to be able to alarm.
- **Detection**: on Ottawa the "faulty" state was detected in 15/15 bearings. On IMS the default detector warned on
  3 of 4 failing bearings, 79.0 h and 74.7 h before the end in the two clear cases.
- **Naming the part** (Ottawa): Rotorscope answered in 0.33 [0.13; 0.53] of the faults and was correct in 0.60
  [0.00; 0.91] of those. Abstaining reduced the share of wrong answers compared with always answering, at the cost of
  coverage.

"Compatible with the promise" is not a polite way of saying "works". It means that the observed false-alarm rate is
in line with α, but the interval cannot rule out a rate above 2α. The next section explains why that is the best
verdict available today.

## What did not work

**Cross-machine calibration.** Calibrated on other bearings of the same rig and condition, Paderborn gave false
alarms on 98.3 % of the healthy measurements, with a CI starting at 26.4 %: a clear violation. Machines that look the
same on paper are not exchangeable. Rotorscope therefore needs a baseline from each machine, and the API warns when
the baseline comes from another machine or condition.

**Speed from the nameplate.** Estimating the shaft speed from a nominal value (`--rpm-nominal`) worked on CWRU but
often failed elsewhere: on Ottawa, 44 of 60 recordings had an error above 1 %. The option is marked experimental.

**Drones.** The plan included propeller and motor faults on drones. None of the public datasets reviewed had enough
healthy flights per vehicle, measured motor speed and a sufficient sampling rate to evaluate calibrated alarms. The
loaders and the protocol exist, but there is no result: data are wanted.

**The 10.5 % on Paderborn.** Using the API exactly as shipped, with the baseline learnt from the first healthy data of
each of 6 Paderborn bearings, the per-window false-alarm rate reached 10.5 % with the default detector and 24 s of
healthy data: twice α. With 6 machines the interval [0.0; 63.5] can neither confirm nor rule out a violation. This
result was not in the public summary until an internal review pointed it out. It is now, because it is exactly the
failure mode that matters for a new machine: healthy data later in a recording may not be exchangeable with the first
ones.

## The coverage finding

The same internal review questioned the confidence intervals. Until then the false-alarm rate per unit was given
with a percentile bootstrap over units, falling back to an exact Clopper-Pearson interval when the bootstrap was
degenerate. We tested that choice with a simulation before changing anything: synthetic data grouped by machine,
with a known false-alarm rate, temporal dependence between windows, and different spreads between machines,
including the case of a few bad machines among many good ones. With 3 machines, the bootstrap interval contained the
true rate in only 27.6 % of the replicates in the worst scenario, against the 95 % it promises.

The replacement, declared as PROTOCOL_v9 and committed before recomputing anything, is a Chernoff–Hoeffding interval
on the per-machine rates. It assumes only that machines are independent and that rates lie between 0 and 1. In the
simulation it covered the true rate in 100.0 % of the replicates in every scenario. It is conservative by design.

The price is visible: with the per-unit intervals of PROTOCOL_v9, no published false-alarm condition "meets" the
promise any more. Certifying that would take of the order of 40 healthy machines, and the largest public rig used has
15. The results were recomputed from the stored per-window data without re-running the evaluation, and
`BENCHMARK.md` keeps every original verdict next to the current one.

## Lessons

1. **Pre-registration is cheap and changes behaviour.** Committing the protocol before loading the test data
   removed the temptation to adjust a threshold "just this once". The protocol hashes make that checkable.
2. **Count machines, not windows.** Hundreds of thousands of windows from 6 machines are still 6 machines. Most of
   the honest verdicts in this project are "insufficient power".
3. **Check the interval, not only the estimate.** A confidence interval is a claim too, and it can be wrong. A short
   simulation with a known answer is the quickest way to find out.
4. **"I don't know" is a feature.** Abstaining with a reason is more useful to a maintenance team than a confident
   wrong label.
5. **Publish the secondary metric when it contradicts the main message.** The 10.5 % was a secondary number in a
   protocol judged on another metric; hiding it would have been easy and wrong.
6. **An internal review is not an external one.** The review that found these problems was run with AI agents given
   a role, not by independent experts. It was useful, but it is not a substitute for people who run real plants.

## What is next

Rotorscope v0.1.0 is a research tool validated on laboratory rigs (level 1) and only partly on different rigs (level
2). It has not been validated on industrial equipment and is not meant for safety or other critical decisions
without human supervision. The next steps are a rig with at least 10 healthy machines and long recordings, shaft
speed from motor current, and industrial pilots. Data contributions are the most valuable help:
[github.com/juliuspani/rotorscope](https://github.com/juliuspani/rotorscope).
