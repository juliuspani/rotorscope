## Qué cambia

<!-- Una frase. Enlaza el issue si lo hay. -->

## Cómo se ha probado

- [ ] `uv run ruff check .`
- [ ] `uv run mypy src`
- [ ] `uv run pytest`
- [ ] Ejemplos (`examples/*/run.py`) y `uv run mkdocs build --strict`, si toca la API, la CLI o la documentación

## Reglas del proyecto

- [ ] No cambia protocolos, umbrales ni tests después de ver un resultado de test (si hace falta, es un `PROTOCOL_vN` nuevo con su hash en `DECISIONS.md`).
- [ ] Cada número nuevo sale de un script reejecutable con semilla; nada escrito a mano en BENCHMARK.md.
- [ ] No añade datos con licencia no comercial o sin licencia (Paderborn, PADRE), ni secretos.
- [ ] Las figuras nuevas siguen la norma "Figuras" de `CLAUDE.md`.
