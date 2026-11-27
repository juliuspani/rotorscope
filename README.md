<h1 align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/brand/banner-dark.svg"><img src="docs/assets/brand/banner-light.svg" alt="Rotorscope — Rotating-machinery diagnostics that know their limits: alarms calibrated against the machine's own healthy history, physical evidence, explicit abstention." width="100%"></picture></h1>

<p align="center"><a href="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml"><img src="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml/badge.svg" alt="CI"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a> <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg" alt="Python 3.11 | 3.12"></a></p>

<p align="center"><a href="docs/index.md">Docs</a> · <a href="BENCHMARK.md">Benchmark</a> · <a href="MODEL_CARD.md">Model card</a> · <a href="docs/README.es.md">Español</a></p>

<p align="center"><a href="docs/assets/figures/hoja-ensayo-en.svg"><img src="docs/assets/figures/hoja-ensayo-en.png" alt="Test sheet with four views: A, the HTML report (alarm yes, part: I don't know); B, IMS run to failure, similarity to the healthy machine drops below the alarm limit before the end; C, CWRU OR021 envelope spectrum with the outer-race (BPFO) peaks; D, promised versus real false alarms on 15 healthy Ottawa bearings" width="100%"></a></p>

<sub>**Notes.** (1) Scores are not probabilities; the conformal p-value holds only under exchangeability (same machine, same operating condition, same sensor). (2) The false-alarm guarantee is marginal, per window: not per machine or per hour. (3) Every number on the sheet is read from `results/` (see [BENCHMARK.md](BENCHMARK.md)); confidence intervals are per unit (bearing). View C uses development data, not a test.</sub>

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
| **Calibration** | a conformal p-value per window, against the machine's own healthy windows: false alarms ≤ α | the guarantee is **marginal** (on average over windows, not per machine or per hour) and holds only if healthy calibration and new windows are **exchangeable**: same machine, same condition, same sensor |
| **Evidence** | the fault is named only if its lines (1×–3×) stand out in the envelope spectrum, with a bearing geometry that has a cited source | geometries are never invented: without a source the identification abstains |
| **Abstention** | "I don't know" with a reason (`shaft_harmonic_overlap`, `weak_evidence`, `rpm_missing`…) | coverage is low outside the development data |
| **Own history** | no training on other machines | it **needs healthy data from the same machine**: ≥ 24 s for the default detector |

Scores are not probabilities, and neither is the p-value: it measures how much a measurement looks like the healthy
machine, under the hypotheses above.

## Quickstart (3 commands)

```bash
git clone https://github.com/juliuspani/rotorscope.git && cd rotorscope && uv sync
uv run rotorscope fit-baseline examples/data/ottawa_H_1_0.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o base
uv run rotorscope diagnose examples/data/ottawa_I_1_2_2s.npy -b base --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json --html report.html
```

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
independent unit is the bearing (never the window); 95 % CIs are per unit. **Verdicts use the current rule** (five
levels: meets / compatible with the promise / does not meet (not significant) / violation / insufficient power;
"meets" requires ≥ 10 healthy units and the CI upper bound ≤ 2α). BENCHMARK.md keeps each original verdict with its
protocol.

**False alarms on healthy machines (α = 5 % unless stated)**

| rig and mode | healthy units | what is counted | false-alarm rate [95 % CI] | verdict (current rule) |
|---|---|---|---|---|
| Ottawa, same bearing (Mahalanobis) | 15 | windows | 0.03 [0.01; 0.05] | meets |
| Ottawa, new bearing calibrated on the others (combined) | 15 | windows | 0.05 [0.00; 0.10] | meets |
| Ottawa, new bearing (combined, per recording, α = 10 %) | 15 | bearings | 0.07 [0.00; 0.32] | compatible with the promise |
| Ottawa, new machine with 8 s of healthy data (single detector) | 15 | recordings | 0/15, CI [0.0; 21.8] % | compatible with the promise |
| Paderborn, same bearing and condition (combined) | 6 | windows | 0.05–0.09 per condition | insufficient power |
| IMS run-to-failure, healthy phase (combined) | 8 | windows | 0.03 [0.03; 0.04] | insufficient power |
| Paderborn, calibrated on *other* bearings (combined) | 3 | measurements | 0.80–0.98 | **violation** |

**Detection and identification**

| rig | result |
|---|---|
| Ottawa, same bearing | detects the "faulty" state in 15/15 bearings (Mahalanobis and RMS) |
| IMS, run to failure | the combined detector warns on 3 of 4 failing bearings (79.0 h and 74.7 h before the end in the two clear cases; the third, 608.0 h before, is ambiguous) and misses the bearing of test 3 |
| Paderborn | the best detector was the envelope (SK band): AUROC 0.94 [0.80; 1.00] on real damage, with 0.00 false alarms per measurement |
| Identification (Ottawa) | answers in 0.33 [0.13; 0.53] of faults, correct in 0.60 [0.00; 0.91] of those |

<p align="center"><img src="docs/assets/figures/risk_coverage-en.png" alt="Risk-coverage: saying “I don't know” reduces wrong answers (Ottawa, 15 bearings)" width="640"></p>

*Everything public (API, CLI, report, documentation and these figures) is in English; the scientific records (protocols, benchmark tables, data audits and `results/`) are kept in Spanish, the language they were written in before each evaluation. The envelope spectrum (view C) uses CWRU, the development dataset.*

## How much healthy data does a new machine need?

<p align="center"><img src="docs/assets/figures/s9_healthy_data-en.png" alt="False alarms vs healthy data used to learn, Ottawa, Paderborn and IMS" width="900"></p>

- **Default detector (combined)**: at least **24 s** of healthy signal from that machine and condition, just to be
  *able* to alarm at α = 5 %. No rig with ≥ 10 machines had that much, so we cannot yet say how much it needs for
  its false alarms to meet the promise. On IMS (8 machines): 7.0 % [0.0; 21.1] with 4 h of learning, 0.6 % [0.0; 1.8]
  with 16 h — insufficient power.
- **Single detector (`--detector rms`)**: at least **8 s**. On Ottawa: 0 false alarms in 15 machines, which is only
  **compatible with the promise** (the exact CI reaches 21.8 %). On IMS, RMS with 1 h of learning gave 50.1 % false
  alarms (violation).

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

## Limitations and validation levels

- **Level 1 (same lab rig) and level 2 (different rigs: Ottawa, Paderborn, IMS) are demonstrated. Level 3 (real
  industrial equipment) is not.** Rigs have seeded or accelerated faults and few machines (6–15 healthy per rig).
- **Cross-machine use is not recommended**: calibrated on other bearings, Paderborn gave false alarms on 0.98
  [0.93; 1.00] of the healthy measurements. The API warns when the baseline is from another machine or condition.
- **`--rpm-nominal` is experimental**: estimating the speed from the nameplate worked on CWRU but often failed
  elsewhere (Ottawa: 44 of 60 recordings with an error above 1 %). Without any speed, there is an alarm but no
  identification.
- Ottawa: in 18 of 60 files the recorded speed is doubtful; they are excluded from speed-dependent metrics since
  PROTOCOL_v7.
- Details: [MODEL_CARD.md](MODEL_CARD.md), [BENCHMARK_CARD.md](BENCHMARK_CARD.md) and the [FAQ](docs/faq.md).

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

## Contributing, license, citation and docs

- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Data contributions
  are the most valuable.
- License: code under [MIT](LICENSE). Data are not redistributed except a 2-file Ottawa excerpt (CC BY 4.0).
  Paderborn is CC BY-NC 4.0: its results cannot support commercial use without its authors' permission
  ([DATA.md](DATA.md)).
- Citation: [CITATION.cff](CITATION.cff).
- Documentation (mkdocs-material): [docs/](docs/index.md) — `uv sync --group docs && uv run mkdocs serve`.
