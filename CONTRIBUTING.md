# Contributing to Rotorscope

Thank you! Rotorscope lives on two things: careful code and **real data** to test it on. Every contribution follows
the [code of conduct](CODE_OF_CONDUCT.md).

## Ways to help

- **Contribute data** (what is most missing): real industrial machines or drones. Open an issue with the "Contribute
  data" template. We are looking above all for ≥ 10 healthy machines (or flights) per type, with measured shaft speed
  and fs ≥ 1 kHz (drones) or ≥ 2 kHz (bearings). Always state the licence: without a clear licence we cannot use it.
- **Report bugs** ("Bug" template) with a minimal reproducible example.
- **Improve the documentation or the examples.**
- **Code**: first open an issue to discuss the change if it touches the API, the statistics or the protocols. The
  project is in a **feature freeze** until v0.1.0: only fixes are accepted; feature requests go to the roadmap.

## Setting up the environment

```bash
git clone https://github.com/juliuspani/rotorscope.git
cd rotorscope
uv sync --all-groups --all-extras
uv run ruff check .
uv run mypy src
uv run pytest
uv run mkdocs build --strict
```

The `bench` extra (`pyarrow`, `pyyaml`, `requests`, `rich`, `xgboost`) is only needed to reproduce the benchmark; see
[REPRO.md](REPRO.md).

## Project rules (non-negotiable)

They are those of `CLAUDE.md`, in short:

1. **The independent unit is the bearing, the recording or the flight, never the window.** CIs are computed per
   unit.
2. **Protocol before the test.** A new evaluation needs its section in `PROTOCOL.md` committed to git BEFORE the test
   data are loaded (with `rotorscope.bench.final`). Changing the protocol, the thresholds or the tests after seeing the
   result is forbidden: changes are declared as `PROTOCOL_vN`, with no retroactive effect.
3. **Scores are not probabilities.** Only "conformal p-value" (with its assumptions) and "score".
4. **Geometries and metadata are never invented**: each carries its source or stays `verified=false` (→ ABSTAIN).
5. **No number without a re-runnable script with a seed.** BENCHMARK.md is generated from `results/`.
6. **Minimal code**: no abstraction without a second real use. Typing (`mypy --strict`) and tests for everything in
   `src/`.
7. **Figures** in the "test sheet" style (`rotorscope.sheet`), with a question as the title and axes with the plain
   name first and the technical one in brackets.

## Languages

Everything public is in English by default (API, CLI, messages, report, documentation, cards and README figures);
Spanish only with `--lang es` and in `docs/README.es.md`. The scientific records (`PROTOCOL.md`, `BENCHMARK.md`,
`DECISIONS.md`, `DATA*.md`, `results/`) are kept in Spanish, as they were written before each evaluation.

## Data and licences

- **Do not commit data to the repository**, except small excerpts whose licence allows it, with attribution (like
  `examples/data/`, CC BY 4.0). Paderborn (CC BY-NC 4.0) and PADRE (no licence) **never**.
- Data are downloaded from their official source with the scripts in `scripts/` and checked against hashes.
- No secrets, keys or personal paths in the repository.

## How to review / report issues

Reviews of any size are welcome, from a typo to a flaw in the statistics.

1. **Try it** (10 minutes): install it and run the [quickstart](examples/quickstart.md); open `report.html`.
2. **Check the claims**: [BENCHMARK.md](BENCHMARK.md) (false-alarm verdicts with per-unit confidence intervals and
   what has *not* been shown), [MODEL_CARD.md](MODEL_CARD.md) and `docs/hipotesis.md` (assumptions: exchangeability,
   same machine, same operating condition). Validation is lab-only (same rig and different rigs), never on a plant.
   Every number should come from a script in `results/` or `scripts/`; if one does not, that is a bug.
3. **Report** with an issue: "Bug" for errors (including a number that does not hold), "Feature request" for new
   functionality (during the freeze it goes to the roadmap, not to the code), "Contribute data" for datasets. Say
   which file and line, what you expected and what you got.
4. **Classification**: each report is filed in [ISSUES.md](ISSUES.md) as scientific correction > usability >
   documentation > feature request, and closed with the commit that fixes it (see [CHANGELOG.md](CHANGELOG.md)).

The project's own pre-release review was an internal review run with AI agents given a role, not an external expert
review; its reports are in [`feedback/`](feedback/README.md).

## Pull requests

- One thing per PR, with tests. CI (ruff, mypy, pytest, examples and documentation) must pass.
- If you change results or protocols, explain in the PR which step it affects and link the `DECISIONS.md` entry.
- Fill in the PR template: it includes the box "does not change protocols or results after seeing the test".

## Licence

By contributing you agree that your code is published under the project's MIT licence.
