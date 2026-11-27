## What changes

<!-- One sentence. Link the issue if there is one. -->

## How it was tested

- [ ] `uv run ruff check .`
- [ ] `uv run mypy src`
- [ ] `uv run pytest`
- [ ] Examples (`examples/*/run.py`) and `uv run mkdocs build --strict`, if it touches the API, the CLI or the documentation

## Project rules

- [ ] It does not change protocols, thresholds or tests after seeing a test result (if needed, it is a new `PROTOCOL_vN` with its hash in `DECISIONS.md`).
- [ ] Every new number comes from a re-runnable script with a seed; nothing written by hand in BENCHMARK.md.
- [ ] It adds no data with a non-commercial licence or without a licence (Paderborn, PADRE), and no secrets.
- [ ] New figures follow the "test sheet" style (`rotorscope.sheet`) and the "Figures" rules of `CLAUDE.md`.
