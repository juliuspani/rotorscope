# Quickstart: from an Ottawa file to an HTML report in 3 commands

Runnable version (with a small Ottawa excerpt included in the repository, run in CI):
[`01_quickstart`](01_quickstart/README.md).

Tested on 2026-11-19 in a clean environment (`uv venv` + `uv pip install .`, Python 3.12, Windows 11).

## 0. Install and get two files

Just want to try it? The [README quickstart](../README.md#quickstart-3-commands) uses the two small `.npy` excerpts
already in `examples/data/` (they are in the repository, not in the wheel). This page uses the **full** Ottawa
recordings, so its outputs differ slightly from the excerpts (e.g. the `--rpm-nominal` estimate).

Installing takes about 4 minutes and about 440 MB (Python 3.11 or 3.12). The commands below call `rotorscope`
directly: first activate the environment (`.venv\Scripts\activate` on Windows, `source .venv/bin/activate` on
Linux/macOS) or prefix each command with `uv run`.

```bash
git clone https://github.com/juliuspani/rotorscope.git
cd rotorscope
uv venv
uv pip install .
```

Download the Ottawa bearing dataset (UORED-VAFCLS, Mendeley Data, DOI 10.17632/y2px5tg92h, **CC BY 4.0**) and take
two files of bearing 1:

- `H_1_0.mat`: healthy recording (10 s at 42 kHz). It will be the **baseline** of this machine.
- `I_1_2.mat`: the same bearing with an inner-race fault ("faulty" state).

Each file has 5 columns: vibration, microphone, speed (rpm), load (N) and temperature. The vibration is column 0. The
speed and the load are a single number in the first row: 1819 rpm and 400 N for both files.

## 1. Fit the healthy baseline

```bash
rotorscope fit-baseline H_1_0.mat --fs 42000 --channel 0 --rpm 1819 --load 400 --asset-id ottawa-01 -o baseline-ottawa-01
```

```
Baseline: 50 fit windows + 50 calibration windows of 0.1 s · envelope band 16600–18900 Hz · asset_id ottawa-01
  combo        α = 0.05: cannot alarm: needs ≥ 120 calibration windows
  rms          α = 0.05: OK
  mahalanobis  α = 0.05: OK
  env_sk       α = 0.05: OK
Note: the default detector 'combo' cannot alarm with this baseline; with this data you can use --detector rms (limited evidence: see BENCHMARK §S9). The detector is never switched automatically.
```

10 s of healthy signal give 100 windows: half fit the detectors, half calibrate them. The default detector (`combo`)
combines three detectors, so it needs at least 120 calibration windows (24 s of healthy signal) to be able to alarm at
α = 5 %. With this baseline, `diagnose` with the default detector stops with an error that gives you the minimum and
suggests `--detector rms`. Rotorscope never switches the detector by itself: the next command chooses it explicitly,
and the report then carries the **reduced detector** warning (8 s of healthy signal were enough only on one rig; see
BENCHMARK §S9).

## 2. Diagnose the faulty recording

```bash
rotorscope diagnose I_1_2.mat -b baseline-ottawa-01 --fs 42000 --channel 0 --rpm 1819 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json
```

```
Alarm: YES (conformal p-value 0.0392, α = 0.05, detector rms) · state: I don't know (shaft_harmonic_overlap, weak_evidence) · validity: verified
Reduced detector (rms): limited evidence — 8 s of healthy signal were enough only on one rig (Ottawa, 0 of 15 false alarms; does not rule out up to 22 %). See BENCHMARK §S9.
```

- **Two bearing models are given** (`--bearing` twice) because the documentation does not say which one is mounted. Both
  must agree before a part is named.
- **"I don't know"** is the expected answer on Ottawa. With these geometries most defect lines fall on the shaft
  harmonics, and no part has a strong enough mark.
- **Honesty note:** we ran this file with all three single detectors. RMS gives an alarm (p = 3.9 %). Mahalanobis gives
  p = 7.8 %, so **no alarm**, even though all its windows are below 5 %. The envelope-SK detector gives p = 35 %.
  With only 50 calibration windows the whole-measurement rule is strict: half of the windows must score above almost
  all the calibration windows. The report warns about this. RMS was chosen for this example because it is the
  simplest detector and it was as good as the best on Ottawa in BENCHMARK.md. Do not read the RMS result as "RMS is
  better".

### Shaft speed: `--rpm`, `--rpm-nominal` or neither

The part can only be identified if Rotorscope knows the shaft speed, at least roughly:

- `--rpm 1819`: the **measured** speed (tachometer, or the speed column of the Ottawa file). Rotorscope refines it
  from the vibration within ±5 %.
- `--rpm-nominal 1750` (**EXPERIMENTAL**): the **nameplate** speed, or the drive's set-point. Without `--rpm`, the
  real speed is estimated from the vibration within ±5 % of the nominal, with its uncertainty. The report shows it
  ("estimated speed X ± Y rpm, from the nominal Z") and uses that speed for the validity check. **Speed estimated
  from the nominal — validated only on CWRU; on other rigs it often failed (see BENCHMARK §S7).** If the estimate
  falls in the outer 10 % of the window (more than 4.5 % from the nominal), the part is not identified
  (`rpm_uncertain`; post-hoc rule, not validated).
- **Neither**: there is still an alarm decision, but the part is not identified (`rpm_missing`), and validity is
  "not verifiable".

With the same file and the nominal speed of the Ottawa rig:

```bash
rotorscope diagnose I_1_2.mat -b baseline-ottawa-01 --fs 42000 --channel 0 --rpm-nominal 1750 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json
```

```
Alarm: YES (conformal p-value 0.0392, α = 0.05, detector rms) · state: I don't know (rpm_uncertain, shaft_harmonic_overlap, weak_evidence) · validity: verified
Reduced detector (rms): limited evidence — 8 s of healthy signal were enough only on one rig (Ottawa, 0 of 15 false alarms; does not rule out up to 22 %). See BENCHMARK §S9.
Estimated speed: 1786.6 ± 2.0 rpm (from the nominal 1750 rpm)
EXPERIMENTAL: speed estimated from the nominal — validated only on CWRU; on other rigs it often failed (see BENCHMARK §S7).
```

- The estimate (1786.6 rpm) differs from the speed written in the file (1819 rpm). Step 4 had already found that, on
  some Ottawa bearings, the recorded speed and the one visible in the spectrum disagree.
- With this uncertainty, some lines of different parts overlap, so the answer is again "I don't know"
  (`rpm_uncertain`).
- Without either option, the state is "I don't know (rpm_missing)".

How good is the estimate on the three test rigs: see `results/s7/report.md` and BENCHMARK.md.

## 3. Render the report

```bash
rotorscope report diagnosis.json -o report.html
```

For Spanish, add `--lang es`. The report is a single HTML file with no external resources:

- a summary box (alarm, state, validity);
- the "Is there an alarm?" figure;
- the "Which part is failing?" figure (only when there is an alarm) and the evidence table;
- technical details;
- the "Assumptions and limits" box.

Screenshots: [`docs/assets/candidates/report.png`](../docs/assets/candidates/report.png) and
[`report_es.png`](../docs/assets/candidates/report_es.png).

## Python API

```python
from rotorscope import Baseline, diagnose
from rotorscope.io.files import read_signal

x0, fs = read_signal("H_1_0.mat", fs=42000, channel=0)
base = Baseline.fit(x0, fs, rpm=1819, load=400, asset_id="ottawa-01")
base.save("baseline-ottawa-01")  # .npz + .json (version, configuration, data hash)

x1, _ = read_signal("I_1_2.mat", fs=42000, channel=0)
d = diagnose(x1, fs, base, rpm=1819, load=400, asset_id="ottawa-01", detector="rms")
print(d.alarm, d.p_value, d.state, d.abstain_reasons, d.validity)
```
