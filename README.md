<h1 align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/brand/banner-dark.svg"><img src="docs/assets/brand/banner-light.svg" alt="Rotorscope — Rotating-machinery diagnostics that know their limits: alarms calibrated against the machine's own healthy history, physical evidence, explicit abstention." width="100%"></picture></h1>

<p align="center"><a href="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml"><img src="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml/badge.svg" alt="CI"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a> <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg" alt="Python 3.11 | 3.12"></a></p>

<p align="center"><a href="docs/index.md">Docs</a> · <a href="BENCHMARK.md">Benchmark</a> · <a href="MODEL_CARD.md">Model card</a> · <a href="#about-the-author">About the author</a> · <a href="docs/README.es.md">Español</a></p>

<p align="center"><a href="docs/assets/figures/hoja-ensayo-en.svg"><img src="docs/assets/figures/hoja-ensayo-en.png" alt="Test sheet with four views: A, the HTML report (alarm yes, part: I don't know); B, IMS run to failure, similarity to the healthy machine drops below the alarm limit before the end; C, CWRU OR021 envelope spectrum with the outer-race (BPFO) peaks; D, promised versus real false alarms on 15 healthy Ottawa bearings" width="100%"></a></p>

<sub>**Notes.** (1) Scores are not probabilities; the conformal p-value holds only under exchangeability (same machine, same operating condition, same sensor). (2) The false-alarm guarantee is marginal, per window: not per machine or per hour. (3) Every number on the sheet is read from `results/` (see [BENCHMARK.md](BENCHMARK.md)); confidence intervals are per unit (bearing). View C uses development data, not a test.</sub>

## At a glance

- **What it is**: a Python package and CLI that raises vibration alarms with a **stated false-alarm rate**
  (conformal p-values against the machine's own healthy history), shows the **physical evidence** (envelope spectrum,
  bearing defect frequencies) and says **"I don't know"** when that evidence is weak.
- **How it was tested**: nine evaluation steps on four public bearing datasets (CWRU, Ottawa, Paderborn, IMS). Each
  protocol was committed to git *before* the test data were loaded, confidence intervals are per machine (never per
  window), and the whole benchmark was re-run from a clean clone with every number reproduced ([REPRO.md](REPRO.md)).
- **Headline result**: on 15 healthy Ottawa bearings, 2.7 % false alarms [0.0; 29.2] at α = 5 % (compatible with
  the promise), and the faulty state detected in 15/15. **Failures are published too**: calibrated on *other*
  machines (Paderborn), healthy bearings raised alarms on 98.3 % of measurements, so that mode is not recommended.
- **Engineering**: typed Python (`mypy --strict`), more than 130 tests, CI on two Python versions, a wheel release,
  a documentation site, and model and benchmark cards.

## The problem

- Vibration monitoring tools give scores and thresholds, but rarely say **how many false alarms to expect** on a
  healthy machine.
- Models trained on other machines often break on yours: a new machine, load or sensor changes what "normal" means.
- Fault labels ("outer race") are often given **without the physical evidence** behind them, or when there is none.
- What a maintenance team needs is an alarm with a stated error rate, the evidence, and an honest "I don't know".

## How it works

```mermaid
flowchart LR
    S[Sensor<br/>vibration] --> D[DSP<br/>0.1 s windows,<br/>envelope]
    D --> F[Features<br/>RMS, Mahalanobis,<br/>envelope energy]
    F --> B[Baseline from the<br/>machine's OWN<br/>healthy history]
    B --> C[Conformal<br/>calibration]
    C --> A{Alarm?<br/>p &lt; α}
    A -- no --> R[HTML report]
    A -- yes --> E[Physical evidence<br/>BPFO / BPFI / BSF / FTF<br/>in the envelope spectrum]
    E --> I{Clear and<br/>strong?}
    I -- yes --> P[Part identified]
    I -- no --> X[ABSTAIN<br/>with the reason]
    P --> R
    X --> R
```

## What makes it different — and its caveats

| | what Rotorscope does | the caveat |
|---|---|---|
| **Calibration** | a conformal p-value per window, against the machine's own healthy windows: false alarms ≤ α on average | the guarantee is **marginal** (on average over windows *and* over the calibration set: one fitted baseline can sit above α; not per machine or per hour) and holds only if healthy calibration and new windows are **exchangeable**: same machine, same condition, same sensor, same mounting. The "meets" verdict below tolerates up to 2α in the data |
| **Evidence** | the fault is named only if its lines (1×–3×) stand out in the envelope spectrum, with a bearing geometry that has a cited source | geometries are never invented: without a source the identification abstains |
| **Abstention** | "I don't know" with a reason (`shaft_harmonic_overlap`, `weak_evidence`, `rpm_missing`…) | coverage is low outside the development data |
| **Own history** | no training on other machines | it **needs healthy data from the same machine**: ≥ 24 s for the default detector |

Scores are not probabilities. The p-value is not the probability that the machine is healthy: it measures how much a
measurement looks like the healthy machine, and only under the hypotheses above does it control the false-alarm rate.

## Quickstart (3 commands)

Python 3.11 or 3.12; installing takes about 4 minutes and about 440 MB. Rotorscope is not on PyPI: install the wheel
attached to the [v0.1.0 release](https://github.com/juliuspani/rotorscope/releases/tag/v0.1.0), ideally in a fresh
virtual environment, and download the two example files (a small excerpt of the Ottawa dataset; they are not inside
the package):

```bash
pip install https://github.com/juliuspani/rotorscope/releases/download/v0.1.0/rotorscope-0.1.0-py3-none-any.whl
curl -LO https://raw.githubusercontent.com/juliuspani/rotorscope/v0.1.0/examples/data/ottawa_H_1_0.npy -LO https://raw.githubusercontent.com/juliuspani/rotorscope/v0.1.0/examples/data/ottawa_I_1_2_2s.npy
```

Then the three commands (on Windows PowerShell they work as written, one per line):

```bash
rotorscope fit-baseline ottawa_H_1_0.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o base
rotorscope diagnose ottawa_I_1_2_2s.npy -b base --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json --html report.html
```

From a clone instead: `git clone https://github.com/juliuspani/rotorscope.git && cd rotorscope && uv sync`, then the
same two commands with `uv run` in front and the paths `examples/data/…`.

<p align="center"><img src="docs/assets/demo/demo.gif" width="760"
alt="Terminal recording: fit-baseline suggests --detector rms; diagnose raises an alarm and abstains on the part"></p>

The data is a small excerpt of the Ottawa dataset included in the repository (CC BY 4.0,
[attribution](examples/data/ATTRIBUTION.md)). With only 10 s of healthy signal the default detector cannot alarm, so
the CLI **suggests** `--detector rms` — it never switches by itself — and the report carries a "reduced detector"
warning. With your own files: CSV, WAV, MAT or NPY.

## Examples

| example | what it shows |
|---|---|
| [01_quickstart](examples/01_quickstart/README.md) | from an Ottawa file to an HTML report, with abstention |
| [02_new_machine](examples/02_new_machine/README.md) | a baseline from your own CSV files; how much healthy data; when to use `--detector rms` |
| [03_reproduce_benchmark](examples/03_reproduce_benchmark/README.md) | regenerate BENCHMARK.md from `results/` and recompute a number |

All three run in CI.

## Results

Every number comes from [BENCHMARK.md](BENCHMARK.md), generated from `results/` by a script with a fixed seed. The
independent unit is the bearing (never the window). **95 % CIs and verdicts use the current rule**: per-unit
Chernoff–Hoeffding intervals (PROTOCOL_v9), valid with few units whatever the spread between machines, and five
levels (meets / compatible with the promise / does not meet (not significant) / violation / insufficient power;
"meets" requires ≥ 10 healthy units and the CI upper bound ≤ 2α). BENCHMARK.md keeps each original verdict with its
protocol. A coverage simulation (`results/v9_sim/`) showed why the interval changed: with 3–20 units the previous
bootstrap interval contained the real rate in as few as 27.6 % of cases in the worst scenario (a few bad machines),
against 100.0 % for the current one. The price is honesty: **with the 6–15 healthy machines per rig available, no
false-alarm condition "meets"**; the best is "compatible with the promise".

Read these numbers with three cautions. (1) Many scenarios, detectors and α values were evaluated (S1–S9) without a
multiple-comparison correction; each verdict is one test among many, and the RMS + Mahalanobis combination was
chosen after seeing S1 on the same 15 Ottawa bearings it was then evaluated on. (2) The intervals are wide on
purpose: they do not assume that machines look alike. (3) "Combined" is RMS + Mahalanobis in the Ottawa and Paderborn rows (S3/S4) and RMS + Mahalanobis +
envelope-SK, the CLI default, in the IMS rows and the healthy-data section (S5/S9); the default detector has no
verdict with ≥ 10 units.

**False alarms on healthy machines (α = 5 % unless stated)**

| rig and mode | healthy units | what is counted | false-alarm rate [95 % CI] | verdict (current rule) |
|---|---|---|---|---|
| Ottawa, same bearing (Mahalanobis) ¹ | 15 | windows | 2.7 % [0.0; 29.2] | compatible with the promise |
| Ottawa, new bearing calibrated on the others (RMS + Mahalanobis) ² | 15 | windows | 4.7 % [0.0; 33.1] | compatible with the promise |
| Ottawa, new bearing (RMS + Mahalanobis, per recording, α = 10 %) ² | 15 | bearings | 6.7 % [0.2; 31.9] | compatible with the promise |
| Ottawa, new machine with 8 s of healthy data (single detector) ¹ | 15 | recordings | 0/15, CI [0.0; 21.8] % | compatible with the promise |
| Paderborn, same bearing and condition (RMS + Mahalanobis) | 6 | windows | 4.8–9.1 % per condition (upper bounds 55.9–61.8 %) | insufficient power |
| Paderborn, new machine, API as shipped (default detector, 24 s of healthy data) | 6 | windows | **10.5 % [0.0; 63.5]** | insufficient power (point estimate twice α: see below) |
| IMS run-to-failure, healthy phase (default detector) ³ | 8 | windows | 3.3 % [0.0; 45.2] | insufficient power |
| Paderborn, calibrated on *other* bearings (RMS + Mahalanobis) ² | 3 | measurements | 80.0–98.3 % (lower bounds 11.9–26.4 %) | **violation** |

¹ The healthy test windows are seconds 7–10 (S9: 9–10) of the **same 10 s recording** as the baseline: this is the
most favourable case for exchangeability, not "minutes or days later". ² Cross-machine mode, not recommended.
³ The 8 bearings come from 3 tests on one rig; the CI treats them as independent.

**Paderborn, new machine (S9, the API as shipped).** With the baseline learnt from the first healthy data of each of
the 6 bearings, the per-window false-alarm rate was above α = 5 % in several settings: default detector with 24 s,
10.5 %; Mahalanobis with 8 s, 11.3 %; envelope-SK with 12 s, 6.4 %. The per-measurement rate (what the CLI decides)
stayed at 0–5 %. With 6 units the current interval can neither confirm nor rule out a violation (insufficient
power), but twice α is a warning sign: the healthy data later in a recording may not be exchangeable with the first
ones (drift), the failure mode that matters most for a new machine.

**Detection and identification**

| rig | result |
|---|---|
| Ottawa, same bearing | detects the "faulty" state in 15/15 bearings (Mahalanobis and RMS); faulty recordings are separate files, the healthy test is the end of the baseline recording ¹ |
| IMS, run to failure | the default detector warns on 3 of 4 failing bearings (79.0 h and 74.7 h before the end in the two clear cases; the third, 608.0 h before, is ambiguous) and misses the bearing of test 3 (n = 4) |
| Paderborn (cross-machine) | the envelope (SK band), chosen afterwards as the best of 7 detectors: AUROC 0.94 [0.80; 1.00] on real damage; 0 of 3 healthy bearings with a false alarm, exact CI up to 71 %: insufficient power |
| Identification (Ottawa) | with the S2 abstention policy: answers in 0.33 [0.13; 0.53] of faults, correct in 0.60 [0.00; 0.91] of those (15 bearings; the precision CI is not reliable at this size) |

<p align="center"><img src="docs/assets/figures/risk_coverage-en.png" alt="Risk-coverage: saying “I don't know” reduces wrong answers (Ottawa, 15 bearings)" width="640"></p>

*Everything public (API, CLI, report, documentation and these figures) is in English; the scientific records (protocols, benchmark tables, data audits and `results/`) are kept in Spanish, the language they were written in before each evaluation. The envelope spectrum (view C) uses CWRU, the development dataset.*

## How much healthy data does a new machine need?

<p align="center"><img src="docs/assets/figures/s9_healthy_data-en.png" alt="False alarms vs healthy data used to learn, Ottawa, Paderborn and IMS" width="900"></p>

- **Default detector (combined)**: at least **24 s** of healthy signal from that machine and condition, just to be
  *able* to alarm at α = 5 %. No rig with ≥ 10 machines had that much, so we cannot yet say how much it needs for
  its false alarms to meet the promise. On IMS (8 machines): 7.0 % [0.0; 51.3] with 4 h of learning, 0.6 %
  [0.0; 39.1] with 16 h — insufficient power.
- **Single detector (`--detector rms`)**: at least **8 s**. On Ottawa: 0 false alarms in 15 machines, which is only
  **compatible with the promise** (the exact CI reaches 21.8 %). On IMS, RMS with 1 h of learning gave 50.1 % false
  alarms on 2 machines, CI [0.6; 99.4]: insufficient power (it was a violation with the previous interval).

## Architecture

```mermaid
flowchart TB
    subgraph input[Input]
        io[rotorscope.io<br/>files · cwru · ottawa · paderborn · ims · drones]
    end
    subgraph core[Core]
        dsp[dsp<br/>envelope, spectral kurtosis] --> feat[features<br/>window statistics]
        feat --> base[baseline<br/>robust Mahalanobis]
        base --> conf[conformal<br/>p-values]
        phys[physics<br/>defect frequencies] --> ident[identify<br/>evidence + abstention]
        speed[speed<br/>shaft-frequency estimate] --> ident
    end
    api[api<br/>Baseline · diagnose · Diagnosis]
    io --> api
    conf --> api
    ident --> api
    api --> cli[cli<br/>rotorscope …] & report[report<br/>HTML es/en]
    subgraph bench[Evaluation]
        dev[bench.dev<br/>CWRU] & final[bench.final<br/>test data, once per protocol] --> res[(results/)]
        res --> mb[scripts/make_benchmark.py] --> bm[BENCHMARK.md]
    end
    api --> final
    stats[stats<br/>per-unit CIs, verdicts] --> final
```

Protocols are committed **before** any test data is loaded (`PROTOCOL.md`, hashes in `DECISIONS.md`);
`bench.final` refuses to run otherwise.

## Assumptions and limits

- **Same machine, same condition, same sensor.** The p-value controls false alarms only if the healthy baseline and
  the new measurements are exchangeable: same machine, operating condition, sensor and mounting. The guarantee is
  marginal (on average over windows and over the calibration set), not per machine or per hour.
- **Healthy data from that machine are needed**: at least 24 s for the default detector, 8 s for a single detector
  (`--detector rms`), and more makes the alarm more sensitive.
- **Cross-machine use is not recommended**: calibrated on other bearings, Paderborn gave false alarms on 98.3 % of
  the healthy measurements (lower bound of the CI 26.4 %: a violation). The API warns when the baseline is from
  another machine or condition.
- **Validated range**: rolling-element bearing faults only (no shaft, gear or electrical faults); fixed speed between
  about 900 and 2200 rpm; fs from 12 to 64 kHz; accelerometers mounted the same way for baseline and measurement.
  Re-mounting the sensor (walk-around data collectors), changing units or sensitivity, or variable-speed drives break
  the "same machine, same condition" assumption and have not been tested. Saturation blocks the part identification
  but not the alarm. The speed given with `--rpm` is refined from the vibration within ±5 %; on 2-pole motors it can
  lock onto the 50/60 Hz line frequency. On very fast shafts the part is not named (`envelope_range`).
- **`--rpm-nominal` is experimental**: estimating the speed from the nameplate worked on CWRU but often failed
  elsewhere (Ottawa: 44 of 60 recordings with an error above 1 %). Without any speed, there is an alarm but no
  identification.
- Ottawa: in 18 of 60 files the recorded speed is doubtful; they are excluded from speed-dependent metrics since
  PROTOCOL_v7.
- **It is a research tool.** It is not suitable for safety or other critical decisions without human supervision,
  and it has not been validated on industrial equipment.
- Details: [MODEL_CARD.md](MODEL_CARD.md), [BENCHMARK_CARD.md](BENCHMARK_CARD.md) and the [FAQ](docs/faq.md).

## Validation levels

| level | what it means | status |
|---|---|---|
| 1 · laboratory, same rig | calibration and test on the same lab rig | **yes** (Ottawa; best verdict "compatible with the promise") |
| 2 · different rigs | the same method on other rigs (Paderborn, IMS) | **only partly**: too few healthy machines for a verdict (insufficient power); cross-machine calibration fails |
| 3 · industrial equipment | real machines in a plant | **pending pilots**: not demonstrated |

**With the public rigs available today, "meets" cannot be certified**: with the per-unit intervals of PROTOCOL_v9 it
would take of the order of 40 healthy machines, and the largest rig has 15. The result is "compatible with the
promise": what was observed fits the promised false-alarm rate, but the interval cannot rule out more.

## Drones: data wanted

Drones are **audit only** ([DATA_DRONES.md](DATA_DRONES.md)): none of the public datasets reviewed (UAV-FD, PADRE,
DronePropB) is enough to evaluate calibrated alarms. To pick it up again we need:
- **≥ 10 healthy flights per vehicle** (and per condition);
- the **measured speed of each motor**;
- vibration sampled at **≥ 1 kHz**.

The loaders (`rotorscope.io.drones`) and the protocol ([PROTOCOL_DRONES.md](PROTOCOL_DRONES.md)) already exist. Use the
"Aportar datos" (contribute data) issue template.

## Roadmap

- **v0.2**: shaft speed from the motor current; a rig with ≥ 10 healthy machines and long recordings to measure the
  cold start properly; propeller pack for drones if suitable data appears.
- **Then, in order**: industry (real equipment, level 3) → drones → electronics and telecommunications.

## About the author

Rotorscope is designed, run and maintained by **Julián Paniagua** ([@juliuspani](https://github.com/juliuspani)).
What the project shows, with the evidence in this repository:

- **Signal processing for machinery**: envelope analysis, spectral kurtosis, bearing kinematics (BPFO, BPFI, BSF,
  FTF), shaft-speed estimation ([`src/rotorscope/`](src/rotorscope)).
- **Statistics for decisions under uncertainty**: conformal prediction, per-unit confidence intervals, a coverage
  simulation that led to replacing an interval that was too optimistic ([PROTOCOL.md](PROTOCOL.md), `results/v9_sim/`).
- **Research software engineering**: pre-registered and reproducible evaluation, a typed and tested package, CI, a
  release and documentation ([REPRO.md](REPRO.md), [DECISIONS.md](DECISIONS.md)).
- **Scientific honesty**: negative results and failure modes are published, and claims stop where the data stop
  ([BENCHMARK.md](BENCHMARK.md), [ISSUES.md](ISSUES.md)).

Built with an AI coding assistant (Claude Code). Every protocol, threshold and decision was set or approved by the
author and is recorded, with its date, in [DECISIONS.md](DECISIONS.md).

**Open to roles and collaborations** in condition monitoring, signal processing and applied machine learning, and to
pilots on real equipment. Get in touch through [GitHub](https://github.com/juliuspani).

## Contributing, license, citation and docs

- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Data contributions
  are the most valuable.
- License: code under [MIT](LICENSE). Data are not redistributed except a 2-file Ottawa excerpt (CC BY 4.0).
  Paderborn is CC BY-NC 4.0: its results cannot support commercial use without its authors' permission
  ([DATA.md](DATA.md)).
- Citation: [CITATION.cff](CITATION.cff).
- Documentation (mkdocs-material): [docs/](docs/index.md) — `uv sync --group docs && uv run mkdocs serve`.
