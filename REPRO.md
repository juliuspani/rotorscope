# REPRO — reproducing Rotorscope from scratch

Step 12 (2026-11-26/27): a fresh `git clone` of commit `b1a151f`, `uv sync`, the data scripts, the examples and the
**whole benchmark** (`rotorscope bench dev` and `rotorscope bench final` for every step), then a number-by-number
comparison with the repository's `results/` and `BENCHMARK.md`.

**Result: every number matches.** `BENCHMARK.md` regenerated in the clone differs from the repository's only in the
evaluation commit hashes. All `metrics.json` values are identical (|Δ| = 0), and so are all per-window and
per-measurement tables (e.g. S4: 829,542 windows and 113,631 measurements, row by row). The differences found and their
causes are listed in §4; none changes a figure.

## 0. Release run (v0.1.0, 2026-12-01/02)

Before tagging v0.1.0, the whole benchmark was run once more in a fresh clone of the **exact code released**, commit
`2c0f0302f3f1a020577fc099ebeb2054ad5ab086` (same steps as §2, plus `scripts/sim_ci_coverage.py` for `results/v9_sim/`),
with the same comparison method (§5). The laptop was shut down during S4; the run resumed from S4 in the same clone and
at the same commit (each `bench final` step is independent and writes its own `results/<step>/`), so dev and S1–S3 ran
on 2026-12-01 and S4–S9, the drone audit and the simulation on 2026-12-02.

**Result: every number matches again**, including `results/v9_sim/` (worst-case coverage v8 27.6 %, t 43.0 %, v9
100 %). The only differences are those already listed in §4 (commit lines, zero-valued abstention keys — now also
`envelope_range` —, the hand-added S2 observation and the longer 203KD citation). `BENCHMARK.md` and the figures were
then regenerated from the repository's `results/`: `BENCHMARK.md` is unchanged and the figures differ only in the date
and commit of their title block. Plugged-in times for the long steps: S4 25 min, S4_v5 25 min, S5 7.5 min, S9 14 min.

## 1. Requirements

| | used in the run | notes |
|---|---|---|
| OS / Python | Windows 11, Python 3.12 (uv) | 3.11 also works for the package (tested with the wheel) |
| CPU | 12 logical cores | the benchmark uses at most 6 processes × 1 BLAS thread each |
| RAM | 16 GB | enough with the limit above; with 11 processes × 12 BLAS threads S4 once ran out of memory (DECISIONS). Peak memory was not measured |
| Disk, data | ≈ 40 GB | Paderborn 26 GB (archives + extracted), IMS 9.1 GB, Ottawa 3.3 GB, drones 1.8 GB, CWRU 0.13 GB |
| Disk, environment | ≈ 0.7 GB | `uv sync --all-groups --extra bench` |
| Network | ≈ 12 GB of downloads | 0.13 GB if the large archives are already present (see §3) |

## 2. Steps and real times

Commands from the repository root. Times are wall-clock from this run (12 cores, 16 GB, warm uv cache).

| # | command | time |
|---|---|---|
| 1 | `git clone https://github.com/juliuspani/rotorscope.git && cd rotorscope` | 11 s |
| 2 | `uv sync --all-groups --extra bench` | 35 s (warm cache) |
| 3 | `uv run python scripts/get_data.py` (CWRU download + Ottawa attempt) | 74 s |
| 4 | **manual**: Ottawa zip (§3), then `uv run python scripts/extract_ottawa.py` and `uv run python scripts/get_data.py --only ottawa` | 13 s + 4 s (+ download) |
| 5 | `uv run python scripts/get_paderborn.py` (32 archives, verify + extract) | 6 min 5 s (+ download) |
| 6 | `uv run python scripts/get_ims.py` (verify + extract) | 7 min 40 s (+ download) |
| 7 | `uv run python scripts/get_drone_data.py` | 9 s (+ download) |
| 8 | `uv run python scripts/audit_ims.py`; `uv run --with pypdf python scripts/audit_paderborn.py` | 4 min; 1 min 37 s |
| 9 | `uv run python examples/0{1,2,3}_*/run.py` | 32 s; 57 s; 14 s |
| 10 | move `results/` aside, then `rotorscope bench dev` and `--step s2`, `s3`, `s4`; `scripts/dev_s7_blind_speed.py` | 29 s; 21 s; 46 s; 57 s; 16 s |
| 11 | `uv run rotorscope bench final` (S1) and `scripts/s1_addendum.py` | 65 s; 1 s |
| 12 | `… bench final --step s2` and `scripts/s2_posthoc_shaft.py` | 65 s; 2 min 41 s |
| 13 | `… bench final --step s3` | 2 min |
| 14 | `… bench final --step s4` (Paderborn, 2559 measurements) | **56 min** |
| 15 | `… bench final --step s4_v5` | **39 min** |
| 16 | `… bench final --step s5` (IMS) | 14 min 26 s |
| 17 | `… bench final --step s7`, `s7_posthoc`, `s7_diag` | 9 min 35 s; 49 s; 1 min 11 s |
| 18 | `… bench final --step s9` | 10 min 49 s |
| 19 | `uv run python scripts/audit_drones.py`; `uv run python scripts/make_benchmark.py` | 33 s; 8 s |

**Total**: ≈ 2 h 20 min of benchmark compute plus ≈ 20 min of data verification and extraction (downloads not
included). `rotorscope.bench.final` refuses to run if `PROTOCOL.md` has uncommitted changes or if `results/<step>/`
already exists: to repeat a step, work in a separate clone, as here.

`rotorscope bench` is **not supported from the installed package** (wheel): it needs this repository, its data and
the `bench` extra; it says so with a clear message (ISSUES 10).

## 3. Manual steps

- **Ottawa (UORED-VAFCLS)**: the Mendeley Data API did not provide the file list (it answered HTTP 200 with
  `{"error": 400}` on 2026-11-26), so `get_data.py` prints the manual instructions: open
  <https://data.mendeley.com/datasets/y2px5tg92h> (latest version), press **"Download All"**, save the zip as
  `data/ottawa/<name>.zip` (≈ 3.2 GB), then run `scripts/extract_ottawa.py` and `scripts/get_data.py --only ottawa`
  (which records and checks the SHA-256 of the zip and of the 60 extracted `.mat` files).
- **Reusing data already downloaded** (as in this run): the large archives (Ottawa zip, 32 Paderborn `.rar`, the IMS
  zip) and the drone files were hard-linked into the clone instead of downloaded again. The data scripts **verify
  every archive against `scripts/data_hashes.json`** (0 mismatches) and extract them again inside the clone; only
  CWRU was downloaded anew. This is valid only with hash verification; never copy extracted folders.
- Paderborn is CC BY-NC 4.0 (non-commercial use only); the other licences are in `DATA.md`.

## 4. Differences found and their causes

| what | difference | cause | effect on numbers |
|---|---|---|---|
| `git_hash.txt`, commit lines of every `report.md`, `BENCHMARK.md` | commit `b1a151f` instead of the original evaluation commits | the clone evaluates at its own commit | none |
| `metrics.json` of S2, S3, S4, S4_v5 | new keys `abstentions_by_reason/rpm_uncertain` (and `shaft_harmonic_overlap` in S2), all with value 0 | abstention reasons added in later steps; the committed results predate them | none (ISSUES 4) |
| `results/s2/report.md` | 11 lines missing in the new run | the "a posteriori observation" was added by hand after S2 | none (ISSUES 3) |
| `results/s2/config.yaml` | longer source text for the FAFNIR 203KD geometry | the citation was extended after S2; same numbers | none |
| `results/s7/data_versions.json` | 40 CWRU entries missing | `get_data.py` crashed on the Mendeley error before writing `MANIFEST.json`, so the clone's manifest had no CWRU entries; the files themselves were the same (fixed, ISSUES 6) | none |
| `scripts/s2_posthoc_shaft.py` | failed in the fresh clone | wrote to `results/s2/posthoc/` without creating it (fixed, ISSUES 7) | none; after the fix, `shaft.json` is identical |

No number in `BENCHMARK.md` differs, so ISSUES.md has no reproduction discrepancy to report.

## 5. How the comparison was made

`results/` of the clone was moved to `results_ref/` before running the benchmark. A script compared every file:
JSON value by value (exact equality, NaN = NaN), parquet and CSV tables with `pandas.testing.assert_frame_equal`
(exact), and text files line by line. `BENCHMARK.md` was regenerated in the clone with `scripts/make_benchmark.py`
and compared with the repository's.
