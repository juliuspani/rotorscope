# Cómo contribuir a Rotorscope

¡Gracias! Rotorscope vive de dos cosas: código cuidadoso y **datos reales** con los que probarlo. Toda contribución
sigue el [código de conducta](CODE_OF_CONDUCT.md).

## Formas de ayudar

- **Aportar datos** (lo que más falta): máquinas industriales reales o drones. Abre un issue con la plantilla
  "Aportar datos". Buscamos sobre todo ≥ 10 máquinas (o vuelos) sanas por tipo, con la velocidad de giro medida y
  fs ≥ 1 kHz (drones) o ≥ 2 kHz (rodamientos). Indica siempre la licencia: sin licencia clara no podemos usarlos.
- **Informar de errores** (plantilla "Error") con un ejemplo mínimo reproducible.
- **Mejorar la documentación o los ejemplos.**
- **Código**: abre antes un issue para hablar del cambio si toca la API, la estadística o los protocolos.

## Preparar el entorno

```bash
git clone https://github.com/juliuspani/rotorscope.git
cd rotorscope
uv sync --all-groups
uv run ruff check .
uv run mypy src
uv run pytest
uv run mkdocs build --strict
```

## Reglas del proyecto (no negociables)

Son las de `CLAUDE.md`, resumidas:

1. **La unidad independiente es el rodamiento, la grabación o el vuelo, nunca la ventana.** Los IC se calculan por
   unidad.
2. **Protocolo antes del test.** Una evaluación nueva necesita su sección en `PROTOCOL.md` guardada en git ANTES de
   cargar los datos de test (con `rotorscope.bench.final`). Prohibido cambiar el protocolo, los umbrales o los tests
   después de ver el resultado: los cambios se declaran como `PROTOCOL_vN`, sin efecto retroactivo.
3. **Las puntuaciones no son probabilidades.** Solo "p-valor conformal" (con sus hipótesis) y "score".
4. **Nunca se inventan geometrías ni metadatos**: cada uno lleva su fuente o queda `verified=false` (→ ABSTAIN).
5. **Ningún número sin un script reejecutable con semilla.** BENCHMARK.md se genera desde `results/`.
6. **Código mínimo**: nada de abstracciones sin un segundo uso real. Tipado (`mypy --strict`) y tests en todo lo que
   va en `src/`.
7. **Figuras** con título en forma de pregunta, ejes con el nombre claro primero y el técnico entre paréntesis, en
   porcentaje con coma decimal cuando aplique (ver la sección "Figuras" de `CLAUDE.md`).

## Datos y licencias

- **No subas datos al repositorio**, salvo recortes pequeños con licencia que lo permita y su atribución (como
  `examples/data/`, CC BY 4.0). Paderborn (CC BY-NC 4.0) y PADRE (sin licencia) **nunca**.
- Los datos se descargan de su fuente oficial con los scripts de `scripts/` y se comprueban con hashes.
- Nada de secretos, claves ni rutas personales en el repositorio.

## Pull requests

- Una cosa por PR, con tests. La CI (ruff, mypy, pytest, ejemplos y documentación) debe pasar.
- Si cambias resultados o protocolos, explica en el PR qué paso afecta y enlaza la entrada de `DECISIONS.md`.
- Rellena la plantilla del PR: incluye la casilla "no cambia protocolos ni resultados después de ver el test".

## Licencia

Al contribuir aceptas que tu código se publique bajo la licencia MIT del proyecto.
