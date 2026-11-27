# ISSUES — Rotorscope

Auditoría del Paso 12 (2026-11-26): reproducción desde cero en un clon limpio (ver [REPRO.md](REPRO.md)) y revisión
del código. Orden de prioridad: **corrección científica > usabilidad > estilo**. Dentro de cada grupo, Alta / Media /
Baja. Congelación activa (CLAUDE.md): solo correcciones; las peticiones de función van a la hoja de ruta.

Estado: ABIERTO · CERRADO (con el commit o la sesión) · NO SE HACE (con el motivo).

## Corrección científica

| # | prioridad | issue | estado |
|---|---|---|---|
| 1 | Alta | **Cifras de BENCHMARK.md frente a la reproducción desde cero.** Ver la tabla de REPRO.md §4. Reproducción completa (dev, S1–S9) en un clon limpio: **todas las cifras coinciden**; BENCHMARK.md solo difiere en los hashes de commit (REPRO.md §4). | CERRADO (Paso 12: sin discrepancias) |
| 2 | Media | Los ficheros **extraídos** de IMS y Paderborn no tienen hash propio: solo se verifican los archivos comprimidos (`scripts/data_hashes.json`). La extracción con el `tar` de Windows es determinista en la práctica, pero no está comprobada fichero a fichero. Propuesta: registrar el SHA-256 de cada fichero extraído en el MANIFEST (no cambia resultados). | ABIERTO |
| 3 | Media | `results/s2/report.md` tiene una sección "Observación a posteriori" **escrita a mano** después de la evaluación; un `bench.final --step s2` nuevo no la genera. Está marcada como a posteriori y no cambia cifras, pero un lector puede creer que la produce el script. Propuesta: moverla a un fichero aparte (`results/s2/posthoc/README.md`) o anotar en el propio informe que se añadió a mano. | ABIERTO |
| 4 | Baja | Las claves de `abstentions_by_reason` de S2 y S3 en el repositorio no incluyen `rpm_uncertain` ni (S2) `shaft_harmonic_overlap`, motivos añadidos en pasos posteriores; una ejecución nueva las escribe con valor 0. Ninguna cifra cambia. | ABIERTO |
| 5 | Baja | `physics.DefectEvidence.sidebands` se calcula (BPFI ± f_eje, BSF ± FTF) pero **no se muestra en ningún sitio**, aunque el docstring dice "se reportan". O se muestran en el informe (función nueva: después de la congelación) o se corrige el docstring. | ABIERTO |

## Usabilidad

| # | prioridad | issue | estado |
|---|---|---|---|
| 6 | Alta | `scripts/get_data.py` **se caía** (TypeError) cuando la API de Mendeley responde 200 con `{"error": 400}` (así respondía el 2026-11-26): CWRU se descargaba pero no se escribía el MANIFEST ni se verificaban los hashes. Corregido: la respuesta inesperada se trata como "API no disponible" y se imprimen las instrucciones de descarga manual. | CERRADO (Paso 12) |
| 7 | Alta | `scripts/s2_posthoc_shaft.py` fallaba en un clon nuevo: escribía en `results/s2/posthoc/` sin crear la carpeta. Corregido (`mkdir`). | CERRADO (Paso 12) |
| 8 | Alta | El **wheel y el sdist no incluían la licencia** (MIT exige incluir el aviso en las copias). Corregido en `pyproject.toml` (`license = "MIT"`, `license-files`); comprobado en `uv build`. | CERRADO (Paso 12) |
| 9 | Media | **Idiomas mezclados.** La CLI, el README y el informe están en inglés por defecto, pero todos los mensajes de error (`RotorscopeError`) están en español, y la sugerencia del detector reducido sale en español dentro de un aviso en inglés ("Note: … con estos datos puedes usar --detector rms …"). Ese texto está citado literalmente en PROTOCOL_v8 b) y en los tests: traducirlo es solo presentación, pero hay que anotarlo en DECISIONS. | CERRADO (Paso 12, decisión de Julián: todo lo público en inglés por defecto — API, CLI, mensajes, informe, documentación, fichas y figuras del README; español solo con `--lang es` y en README.es. Los registros científicos —PROTOCOL, BENCHMARK, DECISIONS, DATA— y el benchmark interno siguen en español) |
| 10 | Media | `rotorscope bench` está en el wheel pero solo funciona desde un clon (rutas relativas a la raíz del repositorio: `parents[3]`). Instalado con pip, `rotorscope bench final --step s9` termina con un traceback de `ProtocolNotFrozen` ("PROTOCOL.md no está guardado en el repositorio"), comprobado en el entorno limpio. Propuesta: mensaje "bench solo funciona desde un clon del repositorio". | CERRADO (Paso 12: mensaje claro que remite a REPRO.md; tests en `tests/test_cli_bench.py`) |
| 11 | Media | Instalar el wheel tarda ~4,5 min y ocupa ~675 MB, sobre todo por `xgboost` y `pyarrow`, que solo usan el benchmark (referencia source-only y parquet de resultados). Propuesta: moverlos a un extra `[bench]`. Es empaquetado, no función nueva; cambia la instalación del benchmark. | CERRADO (Paso 12: extra `rotorscope[bench]` con xgboost, pyarrow, pyyaml, requests y rich; el wheel base instala ≈ 440 MB y el quickstart funciona sin ellas; `[bench]` las añade; comprobado en un entorno limpio) |
| 12 | Media | Los scripts de datos y de resultados (`scripts/`) **no tienen tests** y mypy no los comprueba en la CI; los fallos 6 y 7 lo demuestran. Propuesta: tests mínimos de `get_data` (respuesta de error simulada) y comprobar `scripts/` con mypy en la CI. | ABIERTO |
| 13 | Media | `examples/03_reproduce_benchmark/README.md` solo nombra S9 en la reproducción desde los datos; la secuencia completa (dev, S1–S9, scripts a posteriori, orden y tiempos) está ahora en REPRO.md. Propuesta: enlazarla desde allí. | CERRADO (Paso 12: REPRO.md tiene la secuencia completa con tiempos) |
| 14 | Baja | El README del paquete (PyPI) usa rutas relativas a imágenes: en PyPI no se verían. Afecta a la publicación (Paso 14). | ABIERTO |
| 15 | Baja | La CLI no tiene tests del comando `bench` (`cli.py` 216-221) ni de `python -m rotorscope` (`__main__.py`). | ABIERTO |

## Estilo y mantenimiento

| # | prioridad | issue | estado |
|---|---|---|---|
| 16 | Baja | Código muerto: `features.TIME_FEATURES`, `features.FEATURE_NAMES`, `identify.OVERLAP_RULES` e `io.cwru.NORMAL_FS` no se usan en ningún sitio. | ABIERTO |
| 17 | Baja | Sin segundo uso real (regla 9): `dsp.defect_multiples` duplica `physics.defect_frequencies` y solo la usan los tests; `io.drones.split_units` y `segment_partition` solo los usan los tests (preparados para PROTOCOL_DRONES, sin evaluación todavía). | ABIERTO |
| 18 | Baja | Duplicación: `sha256()`/`download()` copiadas en 4 scripts de datos; el bloque "1 hilo de BLAS + nº de procesos" repetido en 5 módulos de `bench/`; `bench/final.py` despacha los pasos con 10 `sys.argv.index("--step")` en lugar de argparse. | ABIERTO |
| 19 | Baja | `mypy scripts/` da 20 errores (19 `type: ignore` que ya no hacen falta y un `dict` sin parámetros en `migrate_s3_parquet.py`); `src/` está limpio con `--strict`. | ABIERTO |
| 20 | Baja | `identify.always_diagnose` emite `RuntimeWarning: Mean of empty slice` cuando todas las geometrías dan NaN para un defecto; el resultado es correcto (se trata como −∞), pero el aviso ensucia la salida de los tests. | ABIERTO |
| 21 | Baja | El informe HTML pesa ≈ 750 KB (antes ≈ 240 KB): lleva las dos fuentes incrustadas y cada gráfica dos veces (pantalla e impresión). Sigue siendo autocontenido. Si molesta, se puede subsetear las fuentes a los glifos usados. | ABIERTO |
| 22 | Baja | El informe incluye la fecha de generación: dos informes del mismo diagnóstico en días distintos ya no son idénticos byte a byte (el `diagnosis.json` sí lo es). | ABIERTO |
