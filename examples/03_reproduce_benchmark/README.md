# 03 · Reproducir el benchmark

## Sin descargar nada (lo que ejecuta la CI)

```bash
uv run python examples/03_reproduce_benchmark/run.py
```

1. Regenera [BENCHMARK.md](../../BENCHMARK.md) a partir de `results/` (`scripts/make_benchmark.py --check`) y comprueba
   que coincide con el del repositorio: ninguna cifra del benchmark está escrita a mano.
2. Recalcula una cifra desde las decisiones guardadas: la fila "Ottawa-I, RMS, 8 s" del Paso 9
   (`results/s9/per_decision.parquet`). Son 0 falsas alarmas en 15 máquinas, una decisión por máquina. El veredicto
   del protocolo (v7) fue "cumple"; con la regla v8 (Clopper-Pearson sobre máquinas, límite superior 21,8 % > 10 %)
   sería **"compatible con lo prometido"**. El veredicto original no cambia (regla 3: nada se cambia después de ver el
   test).

## Desde los datos brutos (horas y varios GB; no se ejecuta en la CI)

Cada resultado de `results/<paso>/` guarda su `config.yaml` (con la semilla) y `git_hash.txt` (el commit evaluado).
`rotorscope.bench.final` se niega a ejecutarse si `PROTOCOL.md` tiene cambios sin guardar o si `results/<paso>/` ya
existe: para repetir un paso, hazlo en un clon aparte.

```bash
uv sync --all-groups
uv run python scripts/get_data.py               # CWRU (desarrollo) y comprobación de hashes
uv run python scripts/extract_ottawa.py         # tras descargar a mano el zip de Ottawa (≈ 3,2 GB) a data/ottawa/
uv run python scripts/get_paderborn.py          # Paderborn (≈ 5 GB, CC BY-NC 4.0: solo uso no comercial)
uv run python scripts/get_ims.py                # IMS (≈ 1,1 GB comprimido)
uv run python -m rotorscope.bench.final --step s9
uv run python scripts/make_benchmark.py
```

Los pasos y sus protocolos están en [PROTOCOL.md](../../PROTOCOL.md); las licencias de cada fuente, en
[DATA.md](../../DATA.md).
