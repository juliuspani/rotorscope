# Ejemplos

Tres ejemplos ejecutables, con datos pequeños incluidos o sintéticos. La CI los ejecuta en cada cambio.

```bash
uv sync
uv run python examples/01_quickstart/run.py
uv run python examples/02_new_machine/run.py
uv run python examples/03_reproduce_benchmark/run.py
```

| ejemplo | qué enseña | datos |
|---|---|---|
| [01_quickstart](https://github.com/juliuspani/rotorscope/tree/main/examples/01_quickstart) | de un fichero de Ottawa a un informe HTML, con abstención | recorte de Ottawa (CC BY 4.0, con atribución) |
| [02_new_machine](https://github.com/juliuspani/rotorscope/tree/main/examples/02_new_machine) | línea base con tus CSV; cuántos datos sanos hacen falta; cuándo usar `--detector rms` | sintéticos, con semilla |
| [03_reproduce_benchmark](https://github.com/juliuspani/rotorscope/tree/main/examples/03_reproduce_benchmark) | regenerar BENCHMARK.md desde `results/` y recalcular una cifra | `results/` del repositorio |

No hay ejemplo de drones: el Paso 8 fue solo una auditoría de datos.

## 01 · Quickstart

Línea base con 10 s sanos del rodamiento 1 de Ottawa → el detector por defecto no puede alarmar (necesita 24 s) y
la CLI sugiere `--detector rms` → con RMS: alarma (p-valor conformal ≈ 3,9 %) y "no lo sé"
(`shaft_harmonic_overlap`, `weak_evidence`), con el aviso de detector reducido en el informe.

## 02 · Máquina nueva

Dos caminos con una "bomba" sintética: con 10 s sanos (solo `--detector rms`, con aviso) y con 30 s (detector por
defecto: la medición sana no da alarma y la de fallo sí, pista exterior). Incluye la tabla de cuántos datos sanos
hacen falta según el Paso 9 ([FAQ](faq.md#cuantos-datos-sanos-necesito)).

## 03 · Reproducir el benchmark

Comprueba que BENCHMARK.md coincide con lo que se genera desde `results/` y recalcula la fila "Ottawa-I, RMS, 8 s"
del Paso 9: 0 falsas alarmas en 15 máquinas → "compatible con lo prometido" con la regla vigente (el protocolo de
entonces, v7, decía "cumple"; BENCHMARK conserva ese veredicto).
