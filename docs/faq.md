# FAQ

Short, honest answers. Every number comes from the [benchmark](benchmark.md) (generated from `results/`).

## Can I use it in a plant?

**As a support tool and with caution, yes; as a validated protection system, no.**

- There are three validation levels: (1) laboratory, same rig; (2) different rigs; (3) real industrial equipment.
  Rotorscope **has only shown levels 1 and 2** (Ottawa, Paderborn and IMS, with CWRU for development).
- **It has not been tested on any real industrial machine.** The rigs have seeded or accelerated faults, controlled
  conditions and few machines (6 to 15 healthy per rig).
- If you try it in a plant: one baseline per machine and condition, ≥ 24 s of healthy signal, and check its alarms
  against your maintenance programme for a while before trusting it. And tell us how it went ("Contribute data"
  template on GitHub).

## How much healthy data do I need?

It depends on the detector (Step 9, `results/s9/report.md`):

- **Default detector (`combo`)**: at least **24 s** of healthy signal from that machine in that condition, just for an
  alarm to be **possible** with α = 5%. No rig with ≥ 10 machines had that much: we do not know, with enough power, how
  much is needed for false alarms to keep the promise. Hints: on IMS (8 machines) false alarms were 7.0% [0.0; 21.1]
  with 4 h of learning and 0.6% [0.0; 1.8] with 16 h; on Paderborn (6), 0–4% with 24–56 s. In both cases,
  "insufficient power".
- **A single detector (`--detector rms`)**: **8 s** at least. On Ottawa (15 machines) it gave 0 false alarms out of
  15: under the current rule it is **"compatible with the promise"**, not "meets", because the exact CI reaches 21.8%.
  It is a single rig. On IMS, RMS with 1 h of learning gave 50% false alarms (violation, 2 machines).
- More healthy data = more reliable alarms. Measuring the "cold start" properly needs a rig with ≥ 10 healthy
  machines and long recordings (ROADMAP v0.2).

## Does it work across different machines?

**We do not recommend it.** Calibrating with other machines (or another condition) breaks the exchangeability
assumption:

| case | false alarms on new healthy machines | reading |
|---|---|---|
| Ottawa-II (calibrated with the other 14 bearings) | 1/15 recordings, CI 0–32% | compatible with the promise |
| Paderborn-A (calibrated with 2 other healthy bearings, same condition) | **98%** [93; 100] of the measurements | violation |
| Paderborn-B (another operating condition) | all 12 pairs violate, also when recalibrating | violation |
| Paderborn, "leave one out" variant (not independent) | 18–32% per measurement | insufficient power |

If you still use it, the report shows the warning "cross-machine mode: not validated".

## What if I have no tachometer?

- **The alarm works the same**: the speed is only needed to identify the part (and as a Mahalanobis feature; without
  it, `combo` and `mahalanobis` are not available and `rms` and `env_sk` remain).
- **`--rpm-nominal` (EXPERIMENTAL)**: you give the nameplate speed or the drive's set point and Rotorscope estimates
  the real one within ±5% of it. It worked on CWRU (median error 0.008 Hz), but **often failed on other rigs**: on
  Ottawa, 44 of 60 recordings with an error > 1% (median error 0.68 Hz); on Paderborn, 1088 of 2559. If the estimate
  falls near the edge of the window, identification abstains (`rpm_uncertain`).
- **With neither**: there is an alarm, but the part is not identified (`rpm_missing`). There is no blind estimate (it
  failed in development).

## What about drones?

**Audit only.** In Step 8 three public datasets were reviewed (UAV-FD, PADRE and DronePropB). None has ≥ 10 healthy
flights per vehicle (at most 9 per drone and 3 per speed), so the validity rule would always give "insufficient
power". Besides, none measures each motor's speed, and UAV-FD samples below 1 kHz.

We are looking for data with ≥ 10 healthy flights per vehicle, each motor's speed and sampling ≥ 1 kHz. If you have
it, use the "Contribute data" template on GitHub. The loaders (`rotorscope.io.drones`) and the protocol
(`PROTOCOL_DRONES.md`) already exist.

## Why does it sometimes say "I don't know"?

Because naming a part without evidence would be worse. On Ottawa it is the most frequent answer: with its geometry
almost every defect frequency coincides with a shaft harmonic. See
[Reading the result](interpretacion.md#abstain-i-dont-know).

## Is the p-value the probability of failure?

No. It measures how much the measurement looks like the healthy machine, under assumptions. See
[Assumptions](hipotesis.md).
