# Changelog

All notable changes to this project are documented in this file. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). Issue numbers refer to [ISSUES.md](ISSUES.md).

## [Unreleased]

## [0.1.1] - 2026-12-10

Fixes only (feature freeze). No benchmark number changes.

### Fixed
- Links to the benchmark in the CLI messages, the reduced-detector hint and the HTML report footer are now absolute,
  so they work for people who installed the wheel (#62).
- README links and images are absolute, so they also render outside GitHub (e.g. on PyPI); `scripts/check_readme.py`
  enforces it and still checks that the targets exist (#14).
- `diagnosis.json` stores missing evidence values as `null` instead of `NaN` (which is not valid JSON), and the report
  shows "—" instead of "nan" (#44, in part).
- Bearing names in `--bearing` are case-insensitive; `-o`/`--html` say when they overwrite a file; a speed outside the
  baseline's range suggests checking `--rpm` (#45, in part).
- No more `RuntimeWarning: Mean of empty slice` from the identification reference (#20).
- Dead code removed and a misleading docstring fixed (#5, #16); test for `python -m rotorscope` (#15).

### Added
- `DATA_V02.md`: search for public datasets with many healthy units, for v0.2 (literature only, nothing evaluated).

### Changed
- README (English and Spanish) rewritten shorter (about a third of the length), with an "About the author" section;
  the full detail stays in BENCHMARK.md, MODEL_CARD.md and the documentation (#64).

## [0.1.0] - 2026-12-01

First public release. Feature freeze since 2026-11-26: only fixes after that date.

### Added
- Conformal anomaly detection against the machine's own healthy baseline (`Baseline.fit`, `diagnose`), with the
  detectors `combo` (default: RMS + Mahalanobis + envelope-SK, Bonferroni/Rüger), `rms`, `mahalanobis` and `env_sk`.
- Physical evidence (envelope spectrum, BPFO/BPFI/BSF/FTF with cited bearing geometries) and part identification
  with explicit abstention and its reason.
- `--rpm-nominal` (experimental): shaft speed estimated from the nameplate value.
- CLI `rotorscope fit-baseline | diagnose | report`, self-contained HTML report (English; Spanish with `--lang es`).
- Readers for CSV, WAV, MAT and NPY; loaders for CWRU, Ottawa, Paderborn, IMS and three drone datasets (audit only).
- Pre-registered benchmark (`rotorscope.bench`, extra `rotorscope[bench]`): protocols committed before test data are
  loaded, per-unit confidence intervals, five-level false-alarm verdict (PROTOCOL_v8). Results in `results/`,
  summary in `BENCHMARK.md`, full reproduction in `REPRO.md`.
- Documentation (mkdocs-material), model and benchmark cards, three runnable examples, CI.
- README sections "Assumptions and limits" and "Validation levels"; installation from the release wheel.
- `CITATION.cff` with the author; manual-only PyPI trusted-publishing workflow (`publish.yml`, not run).
- Presentation material in `docs/presentation/` (one-pager in Markdown and PDF, article, short post; English and
  Spanish), with every number checked against `BENCHMARK.md` by `scripts/check_readme.py`, which now also checks image
  sizes and alternative texts.
- Coverage simulation of the false-alarm confidence intervals (`scripts/sim_ci_coverage.py`, `results/v9_sim/`).

### Fixed
- A constant signal (dead, disconnected or stuck sensor) raised a machine alarm; it is now rejected as a channel
  fault (#23).
- A baseline on a very slow shaft (≲ 110 rpm) ended in a scikit-learn traceback; it is now a clear error (#24).
- A decimal-comma CSV was read as two columns without explanation; the error now says so (#25).
- `get_data.py` crash on an unexpected Mendeley API response; `s2_posthoc_shaft.py` on a fresh clone; licence missing
  from the wheel and sdist (#6–#8).
- `rotorscope bench` from an installed wheel now explains that it needs a clone (#10).
- Tracebacks replaced by actionable errors: negative or zero `--rpm` in `diagnose` (#58), semicolon / decimal-comma
  CSV (#59), degenerate windows such as the time column chosen by mistake (#60); pandas `DtypeWarning` silenced.
- "Few calibration windows" warning no longer reads as a contradiction (#40); `--lang` error in English (#41).
- README and quickstart: how to install without PyPI, where the example data are, install time and size, activating
  the environment (#48, #49). BENCHMARK.md no longer says the Ottawa-I healthy test is "minutes" after the baseline
  (#34).
- When the 3rd harmonic of a defect frequency is above the 1000 Hz envelope spectrum (fast shafts), identification
  abstains with the new reason `envelope_range` instead of scoring a defect as missing (#35).
- `fit-baseline` warns when no detector can raise an alarm with the requested α, and says how much healthy signal is
  missing (#42).
- The HTML report explains, in plain words, the smallest p-value the baseline can give (2·k/(n_cal + 1)): a p-value
  at that floor is the strongest possible signal, not a weak one (#42). The report's rule cell reads "v9 · ef83d82".

### Changed
- **Per-unit confidence intervals of the false-alarm rate (PROTOCOL_v9, #26, #28)**: Chernoff–Hoeffding (KL form)
  instead of the percentile bootstrap over units, which a coverage simulation (`results/v9_sim/`) showed to cover the
  real rate in as few as 27.6 % of cases with few units. Recomputed from the stored results without re-running the
  evaluation; BENCHMARK.md keeps the original verdicts. With the current rule no published false-alarm condition
  "meets" (the best is "compatible with the promise"); the Paderborn cross-machine results remain violations.
- Heavy benchmark-only dependencies moved to the `bench` extra (#11).
- All public text in English by default (#9).
- Public claims corrected after the internal review: level-2 validation is only partial; the Paderborn new-machine
  per-window false alarms (up to twice α, S9) are now published; caveats on multiple comparisons, small-sample confidence
  intervals, the meaning of "combined", the Ottawa test windows and the validated range (#26–#57).

### Removed
- `REVIEWER_PACKAGE.md`, replaced by "How to review / report issues" in `CONTRIBUTING.md`.

[Unreleased]: https://github.com/juliuspani/rotorscope/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/juliuspani/rotorscope/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/juliuspani/rotorscope/releases/tag/v0.1.0
