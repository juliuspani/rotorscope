# Ejemplos

Cada ejemplo se ejecuta en la CI con datos pequeños (sintéticos o un recorte de Ottawa, CC BY 4.0). Las salidas van a
`examples/<ejemplo>/out/` (ignorada por git) o a la carpeta que indiques con `--out`.

| ejemplo | qué enseña | datos |
|---|---|---|
| [01_quickstart](01_quickstart/README.md) | de un fichero de Ottawa a un informe HTML, con abstención | recorte de Ottawa ([atribución](data/ATTRIBUTION.md)) |
| [02_new_machine](02_new_machine/README.md) | línea base con tus CSV; cuántos datos sanos hacen falta y cuándo usar `--detector rms` | sintéticos, con semilla |
| [03_reproduce_benchmark](03_reproduce_benchmark/README.md) | regenerar BENCHMARK.md desde `results/` y recalcular una cifra | `results/` del repositorio |

No hay ejemplo de drones: el Paso 8 fue solo una auditoría de datos (`DATA_DRONES.md`).

```bash
uv sync
uv run python examples/01_quickstart/run.py
uv run python examples/02_new_machine/run.py
uv run python examples/03_reproduce_benchmark/run.py
```
