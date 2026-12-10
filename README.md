<h1 align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/juliuspani/rotorscope/main/docs/assets/brand/banner-dark.svg"><img src="https://raw.githubusercontent.com/juliuspani/rotorscope/main/docs/assets/brand/banner-light.svg" alt="Rotorscope — Rotating-machinery diagnostics that know their limits: alarms calibrated against the machine's own healthy history, physical evidence, explicit abstention." width="100%"></picture></h1>

<p align="center"><a href="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml"><img src="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml/badge.svg" alt="CI"></a> <a href="https://github.com/juliuspani/rotorscope/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a> <a href="https://github.com/juliuspani/rotorscope/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg" alt="Python 3.11 | 3.12"></a></p>

<p align="center"><a href="https://juliuspani.github.io/rotorscope/">Docs</a> · <a href="https://github.com/juliuspani/rotorscope/blob/main/BENCHMARK.md">Benchmark</a> · <a href="#about-the-author">About the author</a> · <a href="https://github.com/juliuspani/rotorscope/blob/main/docs/README.es.md">Español</a></p>

**Is this machine still healthy? If not, which part is failing, and how sure are we?**

Rotorscope listens to a machine's vibration and answers those questions **without overselling**. It raises an alarm
with a stated false-alarm rate, names the failing bearing part only when the physics backs it, and otherwise says
**"I don't know"** and why.

<p align="center"><a href="https://raw.githubusercontent.com/juliuspani/rotorscope/main/docs/assets/figures/hoja-ensayo-en.svg"><img src="https://raw.githubusercontent.com/juliuspani/rotorscope/main/docs/assets/figures/hoja-ensayo-en.png" alt="Test sheet with four views: A, the HTML report (alarm yes, part: I don't know); B, IMS run to failure, similarity to the healthy machine drops below the alarm limit before the end; C, CWRU OR021 envelope spectrum with the outer-race (BPFO) peaks; D, promised versus real false alarms on 15 healthy Ottawa bearings" width="100%"></a></p>

## Why it is different

- 🎯 **Calibrated alarms.** Each measurement is compared with the machine's *own* healthy history, giving a
  conformal p-value. With the right assumptions, false alarms stay at α on average.
- 🔬 **Evidence, not guesses.** A fault is named only if its frequencies (BPFO, BPFI, BSF, FTF) stand out in the
  envelope spectrum, and only with a bearing geometry that has a cited source.
- 🤷 **Honest abstention.** When the evidence is weak, it says "I don't know" and gives the reason.
- 🧪 **Tested like a study, not a demo.** Every protocol was committed to git *before* the test data were loaded.
  Confidence intervals are per machine, and the whole benchmark was re-run from a clean clone with every number
  reproduced ([REPRO.md](https://github.com/juliuspani/rotorscope/blob/main/REPRO.md)).

## Try it in one minute

```bash
pip install https://github.com/juliuspani/rotorscope/releases/download/v0.1.0/rotorscope-0.1.0-py3-none-any.whl
curl -LO https://raw.githubusercontent.com/juliuspani/rotorscope/v0.1.0/examples/data/ottawa_H_1_0.npy -LO https://raw.githubusercontent.com/juliuspani/rotorscope/v0.1.0/examples/data/ottawa_I_1_2_2s.npy

rotorscope fit-baseline ottawa_H_1_0.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o base
rotorscope diagnose ottawa_I_1_2_2s.npy -b base --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json --html report.html
```

<p align="center"><img src="https://raw.githubusercontent.com/juliuspani/rotorscope/main/docs/assets/demo/demo.gif" width="760"
alt="Terminal recording: fit-baseline suggests --detector rms; diagnose raises an alarm and abstains on the part"></p>

Python 3.11 or 3.12, ideally in a fresh virtual environment; in Windows PowerShell, type `curl.exe` instead of
`curl`. The install takes a few minutes. The example is a small excerpt of the Ottawa dataset
(CC BY 4.0, [attribution](https://github.com/juliuspani/rotorscope/blob/main/examples/data/ATTRIBUTION.md)). Your own files can be CSV, WAV, MAT or NPY, and
[examples/](https://github.com/juliuspani/rotorscope/tree/main/examples) has more examples.

## Results

Each line comes from [BENCHMARK.md](https://github.com/juliuspani/rotorscope/blob/main/BENCHMARK.md), which a seeded script generates from `results/`.

| question | answer |
|---|---|
| False alarms on healthy bearings (Ottawa, 15 machines, α = 5 %) | **2.7 %** [0.0; 29.2], compatible with the promise |
| A new machine with only 8 s of healthy data (Ottawa) | **0/15** false alarms, CI [0.0; 21.8] % |
| Does it see the fault? (Ottawa) | the "faulty" state in **15/15** bearings |
| Early warning (IMS run-to-failure tests) | 3 of 4 failing bearings, **79.0 h** and **74.7 h** ahead in the clear cases |
| Naming the part (Ottawa) | answers for 0.33 [0.13; 0.53] of faults, right in 0.60 [0.00; 0.91] of those |
| Calibrated on *other* machines (Paderborn) | **fails**: 98.3 % false alarms, so it is not recommended |

The failures are published too. One example is a new Paderborn machine with the default detector, where false alarms
reached **10.5 %** [0.0; 63.5] per window, twice α (inconclusive with 6 machines). The benchmark also covers the
multiple-comparison caveats and how a coverage simulation led to wider, honest intervals.

## Assumptions and limits

- **Same machine, same condition, same sensor.** The guarantee holds only if new data look like the healthy baseline
  (exchangeability). It is an average over windows, not a promise per machine or per hour.
- **It needs healthy data from that machine**: 24 s for the default detector, or 8 s with `--detector rms`.
- **Bearings only, fixed speed** (about 900–2200 rpm). Shaft, gear and electrical faults are not covered, and nor are
  variable-speed drives.
- **Scores are not probabilities**, and it is a research tool: not for safety or critical decisions without human
  supervision. More in the [model card](https://github.com/juliuspani/rotorscope/blob/main/MODEL_CARD.md).

## Validation levels

| level | status |
|---|---|
| 1 · laboratory, same rig | ✅ yes (Ottawa) |
| 2 · different rigs (Paderborn, IMS) | ⚠️ only partly: too few healthy machines for a verdict |
| 3 · real industrial equipment | ⏳ pending pilots |

**"Meets" cannot be certified yet.** That would take about 40 healthy machines, and the largest public rig has 15. The
honest verdict is "compatible with the promise".

## About the author

Built by **Julián Paniagua** ([@juliuspani](https://github.com/juliuspani)). The project brings together:

- **signal processing** for rotating machinery (envelope analysis, spectral kurtosis, bearing kinematics);
- **statistics for decisions under uncertainty** (conformal prediction, per-unit intervals, coverage simulation);
- **research software engineering**: pre-registered and reproducible evaluation, typed Python with more than 130
  tests, CI, a release and documentation;
- **honesty about failure**: negative results are published, and claims stop where the data stop.

Built with an AI coding assistant (Claude Code). Every protocol, threshold and decision is the author's, recorded in
[DECISIONS.md](https://github.com/juliuspani/rotorscope/blob/main/DECISIONS.md).

**Open to roles and collaborations** in condition monitoring, signal processing and applied ML, and to pilots on real
machines. Get in touch through [GitHub](https://github.com/juliuspani).

## More

[Documentation](https://juliuspani.github.io/rotorscope/) · [Benchmark](https://github.com/juliuspani/rotorscope/blob/main/BENCHMARK.md) · [Model card](https://github.com/juliuspani/rotorscope/blob/main/MODEL_CARD.md) ·
[Reproduce](https://github.com/juliuspani/rotorscope/blob/main/REPRO.md) · [Contributing](https://github.com/juliuspani/rotorscope/blob/main/CONTRIBUTING.md) (healthy-machine data is the most valuable contribution) ·
[Citation](https://github.com/juliuspani/rotorscope/blob/main/CITATION.cff) · MIT license. Data are not redistributed apart from a 2-file Ottawa excerpt; Paderborn is
CC BY-NC 4.0 ([DATA.md](https://github.com/juliuspani/rotorscope/blob/main/DATA.md)).

**Next (v0.2):** a rig with 10 or more healthy machines, shaft speed from the motor current, then industrial pilots
and drones (the drone datasets are [audit-only for now](https://github.com/juliuspani/rotorscope/blob/main/DATA_DRONES.md)).
