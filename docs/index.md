# Rotorscope

Open-source engine to diagnose rotating machinery from vibration (validated on rolling-element bearing faults only). It does three things:

1. **Is there an alarm?** It compares each measurement with the healthy history of **the same machine** and gives a
   *conformal p-value*: how much it looks like the healthy machine. If it is below α (5% by default), there is an
   alarm. Under explicit assumptions, false alarms do not exceed α ([Assumptions](hipotesis.md)).
2. **Which part is failing?** If there is an alarm, it looks for each part's physical fingerprint (outer race, inner
   race, ball, cage) in the envelope spectrum, at its own repetition rate.
3. **If it is not clear, it says "I don't know"** (ABSTAIN) and explains why. It never invents geometries or
   probabilities.

!!! warning "What is shown and what is not"
    Rotorscope has been validated on **laboratory rigs** (level 1: same rig; level 2: different rigs — Ottawa,
    Paderborn and IMS). **It has not been validated on real industrial equipment** (level 3). Scores are not
    probabilities of failure. See the [FAQ](faq.md) and the [model card](model_card.md).

## Getting started

```bash
git clone https://github.com/juliuspani/rotorscope.git
cd rotorscope
uv sync
uv run python examples/01_quickstart/run.py    # Ottawa → HTML report, with the data included
```

![Terminal recording: fit-baseline and diagnose on the Ottawa excerpt](assets/demo/demo.gif)

With your own data:

```bash
rotorscope fit-baseline healthy_1.csv healthy_2.csv healthy_3.csv --fs 20000 --rpm 1500 --asset-id pump-7 -o base-pump-7
rotorscope diagnose measurement.csv -b base-pump-7 --fs 20000 --rpm 1500 --asset-id pump-7 \
    --bearing 6205-2RS-SKF -o diag.json --html report.html
```

- Inputs: CSV, WAV, MAT and NPY. A baseline belongs to **one machine in one operating condition** (speed and load).
- The default detector needs **at least 24 s of healthy signal**; if you do not have it, the CLI suggests
  `--detector rms` (limited evidence). See [Examples](ejemplos.md) and the question
  ["How much healthy data do I need?"](faq.md#how-much-healthy-data-do-i-need).
- The report is in English by default; `--lang es` gives it in Spanish.

## What you will find here

| page | what for |
|---|---|
| [Concept](concepto.md) | how it works, without formulas |
| [Statistical assumptions](hipotesis.md) | when the false-alarm guarantee holds and when it does not |
| [Reading the result](interpretacion.md) | conformal p-value, alarm, ABSTAIN and the report's warnings |
| [Benchmark](benchmark.md) | every result, generated from `results/` |
| [FAQ](faq.md) | honest answers: plants, healthy data, other machines, tachometer, drones |
| [API reference](api.md) | `Baseline`, `diagnose`, `Diagnosis` |
