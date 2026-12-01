# Changelog

All notable changes to this project are documented in this file. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). Issue numbers refer to [ISSUES.md](ISSUES.md).

## [Unreleased]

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

### Changed
- Heavy benchmark-only dependencies moved to the `bench` extra (#11).
- All public text in English by default (#9).
- Public claims corrected after the internal review: level-2 validation is only partial; the Paderborn new-machine
  per-window false alarms above α (S9) are now published; caveats on multiple comparisons, small-sample confidence
  intervals, the meaning of "combined", the Ottawa test windows and the validated range (#26–#57).

### Removed
- `REVIEWER_PACKAGE.md`, replaced by "How to review / report issues" in `CONTRIBUTING.md`.

[Unreleased]: https://github.com/juliuspani/rotorscope/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/juliuspani/rotorscope/releases/tag/v0.1.0
