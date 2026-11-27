# Examples

Each example runs in CI with small data (synthetic or an excerpt of Ottawa, CC BY 4.0). Outputs go to
`examples/<example>/out/` (ignored by git) or to the folder given with `--out`.

| example | what it shows | data |
|---|---|---|
| [01_quickstart](01_quickstart/README.md) | from an Ottawa file to an HTML report, with abstention | Ottawa excerpt ([attribution](data/ATTRIBUTION.md)) |
| [02_new_machine](02_new_machine/README.md) | a baseline from your CSV files; how much healthy data is needed and when to use `--detector rms` | synthetic, seeded |
| [03_reproduce_benchmark](03_reproduce_benchmark/README.md) | regenerate BENCHMARK.md from `results/` and recompute one number | the repository's `results/` |

There is no drone example: Step 8 was a data audit only (`DATA_DRONES.md`).

```bash
uv sync
uv run python examples/01_quickstart/run.py
uv run python examples/02_new_machine/run.py
uv sync --extra bench          # example 03 reads parquet tables
uv run python examples/03_reproduce_benchmark/run.py
```
