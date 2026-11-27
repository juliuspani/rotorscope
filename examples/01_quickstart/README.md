# 01 · Quickstart: from an Ottawa file to a report

```bash
uv run python examples/01_quickstart/run.py          # outputs in examples/01_quickstart/out/
```

It uses an excerpt of Ottawa bearing 1 (CC BY 4.0, see [`../data/ATTRIBUTION.md`](../data/ATTRIBUTION.md)): 10 s of
healthy signal for the baseline and 2 s of the same bearing with an inner-race fault. It does three things, each with
the `rotorscope` CLI:

1. **`fit-baseline`** with the 10 healthy seconds. That gives 100 windows of 0.1 s: half fit and the other half (50)
   calibrate. The default detector (`combo`, three combined detectors) needs 120 calibration windows (24 s of healthy
   signal) to be able to alarm with α = 5%, so the CLI warns and **suggests** `--detector rms`.
2. **`diagnose`** with the default detector: it **refuses** (exit code 2) and explains the minimum. Rotorscope never
   switches detector on its own.
3. **`diagnose --detector rms --html report.html`**: alarm (conformal p-value ≈ 3.9%) and state "I don't know"
   (ABSTAIN). With the Ottawa geometries almost every defect frequency coincides with a shaft harmonic
   (`shaft_harmonic_overlap`) and no part leaves a strong fingerprint (`weak_evidence`). The report shows the detector
   used and the **reduced detector** warning: with a single detector, 8 s of healthy signal were enough on Ottawa,
   but it is a single rig and 0 false alarms on 15 machines do not rule out up to 22% (BENCHMARK §S9). Add
   `--lang es` for the report in Spanish.

How to read it:
- The p-value **is not a probability of failure**: it says how much the measurement looks like the healthy machine,
  and it is calibrated only if the baseline is from the same machine and the same condition (here it is:
  `validity: verified`).
- "I don't know" is the expected answer on Ottawa: abstaining is better than naming a part without evidence.

More detail on the shaft speed: [`../quickstart.md`](../quickstart.md).
