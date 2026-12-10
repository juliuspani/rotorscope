# ISSUES — Rotorscope

Auditoría del Paso 12 (2026-11-26): reproducción desde cero en un clon limpio (ver [REPRO.md](REPRO.md)) y revisión
del código. Orden de prioridad: **corrección científica > usabilidad > estilo**. Dentro de cada grupo, Alta / Media /
Baja. Congelación activa (CLAUDE.md): solo correcciones; las peticiones de función van a la hoja de ruta.

Estado: ABIERTO · CERRADO (con el commit o la sesión) · NO SE HACE (con el motivo).

Issues 23–63: **revisión interna del Paso 13 (2026-12-01)**, hecha con tres agentes de IA con un rol asignado (fiabilidad industrial, estadística/ML, usuario nuevo), **no por expertos externos**. Informes en `feedback/`; entre paréntesis, el id del hallazgo. Cada hallazgo se comprobó antes de clasificarlo.

## Corrección científica

| # | prioridad | issue | estado |
|---|---|---|---|
| 1 | Alta | **Cifras de BENCHMARK.md frente a la reproducción desde cero.** Ver la tabla de REPRO.md §4. Reproducción completa (dev, S1–S9) en un clon limpio: **todas las cifras coinciden**; BENCHMARK.md solo difiere en los hashes de commit (REPRO.md §4). | CERRADO (Paso 12: sin discrepancias) |
| 2 | Media | Los ficheros **extraídos** de IMS y Paderborn no tienen hash propio: solo se verifican los archivos comprimidos (`scripts/data_hashes.json`). La extracción con el `tar` de Windows es determinista en la práctica, pero no está comprobada fichero a fichero. Propuesta: registrar el SHA-256 de cada fichero extraído en el MANIFEST (no cambia resultados). | ABIERTO |
| 3 | Media | `results/s2/report.md` tiene una sección "Observación a posteriori" **escrita a mano** después de la evaluación; un `bench.final --step s2` nuevo no la genera. Está marcada como a posteriori y no cambia cifras, pero un lector puede creer que la produce el script. Propuesta: moverla a un fichero aparte (`results/s2/posthoc/README.md`) o anotar en el propio informe que se añadió a mano. | ABIERTO |
| 4 | Baja | Las claves de `abstentions_by_reason` de S2 y S3 en el repositorio no incluyen `rpm_uncertain` ni (S2) `shaft_harmonic_overlap`, motivos añadidos en pasos posteriores; una ejecución nueva las escribe con valor 0. Ninguna cifra cambia. | ABIERTO |
| 5 | Baja | `physics.DefectEvidence.sidebands` se calcula (BPFI ± f_eje, BSF ± FTF) pero **no se muestra en ningún sitio**, aunque el docstring dice "se reportan". O se muestran en el informe (función nueva: después de la congelación) o se corrige el docstring. | CERRADO (v0.1.1: docstring corregido; mostrarlas sería una función nueva) |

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
| 14 | Baja | El README del paquete (PyPI) usa rutas relativas a imágenes: en PyPI no se verían. Afecta a la publicación (Paso 14). | CERRADO (v0.1.1: README con enlaces absolutos; `check_readme.py` lo exige) |
| 15 | Baja | La CLI no tiene tests del comando `bench` (`cli.py` 216-221) ni de `python -m rotorscope` (`__main__.py`). | CERRADO (v0.1.1: test de `python -m rotorscope`; `bench` ya tenía tests) |

## Estilo y mantenimiento

| # | prioridad | issue | estado |
|---|---|---|---|
| 16 | Baja | Código muerto: `features.TIME_FEATURES`, `features.FEATURE_NAMES`, `identify.OVERLAP_RULES` e `io.cwru.NORMAL_FS` no se usan en ningún sitio. | CERRADO (v0.1.1: eliminados; los nombres de columnas quedan en los docstrings) |
| 17 | Baja | Sin segundo uso real (regla 9): `dsp.defect_multiples` duplica `physics.defect_frequencies` y solo la usan los tests; `io.drones.split_units` y `segment_partition` solo los usan los tests (preparados para PROTOCOL_DRONES, sin evaluación todavía). | ABIERTO |
| 18 | Baja | Duplicación: `sha256()`/`download()` copiadas en 4 scripts de datos; el bloque "1 hilo de BLAS + nº de procesos" repetido en 5 módulos de `bench/`; `bench/final.py` despacha los pasos con 10 `sys.argv.index("--step")` en lugar de argparse. | ABIERTO |
| 19 | Baja | `mypy scripts/` da 20 errores (19 `type: ignore` que ya no hacen falta y un `dict` sin parámetros en `migrate_s3_parquet.py`); `src/` está limpio con `--strict`. | ABIERTO |
| 20 | Baja | `identify.always_diagnose` emite `RuntimeWarning: Mean of empty slice` cuando todas las geometrías dan NaN para un defecto; el resultado es correcto (se trata como −∞), pero el aviso ensucia la salida de los tests. | CERRADO (v0.1.1: media sin NaN sin aviso; mismo resultado) |
| 21 | Baja | El informe HTML pesa ≈ 750 KB (antes ≈ 240 KB): lleva las dos fuentes incrustadas y cada gráfica dos veces (pantalla e impresión). Sigue siendo autocontenido. Si molesta, se puede subsetear las fuentes a los glifos usados. | ABIERTO |
| 22 | Baja | El informe incluye la fecha de generación: dos informes del mismo diagnóstico en días distintos ya no son idénticos byte a byte (el `diagnosis.json` sí lo es). | ABIERTO |

## Paso 13 · Corrección científica

| # | prioridad | issue | estado |
|---|---|---|---|
| 23 | Alta | (REL-5) Una señal **constante** (sensor muerto, desconectado o bloqueado) daba alarma de máquina con `combo`. Ahora `Baseline.fit` y `diagnose` la rechazan como fallo de canal. Test: `test_flat_signal_is_a_channel_fault`. Un tramo plano *dentro* de una señal no se detecta (hoja de ruta). | CERRADO (Paso 13) |
| 24 | Media | (REL-14) Por debajo de ~110 rpm, `fit-baseline --rpm` acababa en un traceback de sklearn (features no finitas). Ahora es un `RotorscopeError` con el rango validado y la alternativa. Test: `test_very_slow_shaft_gives_clear_error`. | CERRADO (Paso 13) |
| 26 | Alta | (STAT-1) El IC **bootstrap percentil por unidades** es anticonservador y discontinuo con pocas unidades: en Paderborn-C, pasar de 0 a 1 unidad con alguna falsa alarma baja el límite superior de 45,9 % (CP) a 2,5 %; el "0,6 % [0,0; 1,8]" de IMS con 16 h sale de ahí. Cambiar el método del IC es un cambio de protocolo (PROTOCOL_v9) que cambia veredictos publicados: **decisión de Julián**. Mientras, README, README.es y BENCHMARK lo advierten. **Resuelto con PROTOCOL_v9**: IC de Chernoff–Hoeffding (KL) sobre las tasas por unidad, `stats.false_alarm_ci_v9` con tests; simulación de cobertura en `results/v9_sim/` (peor celda: v8 27,6 %, v9 100,0 %); recálculo desde `results/` en BENCHMARK (sección "Regla vigente"); README, MODEL_CARD y docs usan v9 (ya no hay ningún "cumple"). | CERRADO (Paso 13: PROTOCOL_v9, commit `ef83d82`) |
| 27 | Alta | (STAT-2) En S9 (Paderborn-C, la API tal cual) el **FPR por ventana** tuvo el límite inferior del IC por encima de α en varios puntos (combinado 24 s: 10,5 % [5,3; 19,1]; Mahalanobis 8 y 12 s; envolvente 12 s) y **no se publicaba**, mientras README y docs decían "sin violaciones". BENCHMARK.md lo genera ahora desde `results/s9` (sin reevaluar) y README, README.es, MODEL_CARD y `docs/hipotesis.md` lo dicen. El veredicto de S9 (por decisión) no cambia. Con el IC de PROTOCOL_v9 esos puntos ya no son significativos (potencia insuficiente); el valor puntual (hasta el doble de α) sigue publicado como señal de alerta. | CERRADO (Paso 13) |
| 28 | Media | (STAT-3) El recurso a Clopper-Pearson sobre unidades cuando el bootstrap es degenerado estima otra cantidad (unidades con ≥ 1 falsa alarma): con todas las unidades al mismo FPR > 0 daría una "violación" espuria. **Ningún resultado publicado está afectado** (los dos IC "CP" publicados son 0/n). Va con PROTOCOL_v9 (issue 26). v9 estima la media de las tasas (no la proporción de unidades con alarma). Test: `test_v9_equal_nonzero_rates_no_spurious_violation`. | CERRADO (Paso 13: PROTOCOL_v9) |
| 29 | Media | (STAT-4) El "cumple" de Ottawa-II (combinado) tiene el límite superior en 0,096 frente a 2α = 0,10 y es modo entre máquinas. No se cambia el veredicto (regla 3); el README muestra el límite. | CERRADO (Paso 13: documentado) |
| 30 | Media | (STAT-5) La combinación RMS + Mahalanobis de S3 se definió después de ver S1 en los mismos 15 rodamientos y no estaba declarada como no independiente. Ahora lo dicen README y README.es. | CERRADO (Paso 13: documentado) |
| 31 | Media | (STAT-11) En IMS, los 8 rodamientos salen de 3 ensayos del mismo banco; el IC los trata como independientes. Nota en el README. | CERRADO (Paso 13: documentado) |
| 32 | Baja | (STAT-12) El bootstrap con 2–3 unidades y el IC de la precisión 0,60 [0,00; 0,91] no tienen cobertura nominal. Nota en el README; el método va con el 26. | CERRADO (Paso 13: documentado) |
| 33 | Baja | (STAT-16, sospecha) La envolvente (filtfilt) y el remuestreo se calculan sobre toda la señal antes de enventanar, y la API no deja hueco entre ajuste y calibración. Efecto probablemente despreciable; sin comprobar. | ABIERTO |
| 34 | Alta | (REL-1, REL-9) En Ottawa-I el test sano son los segundos 7–10 (S9: 9–10) **de la misma grabación de 10 s** que la línea base, y BENCHMARK.md decía "minutos de diferencia". Corregido en `make_benchmark.py`, con nota en README, README.es y MODEL_CARD. | CERRADO (Paso 13) |
| 35 | Media | (REL-7) El espectro de envolvente llega hasta 1000 Hz: si 3×BPFI pasa de ~900 Hz, el score de pista interior es NaN y no se da motivo, con riesgo de nombrar la pieza equivocada. Arreglarlo cambia la identificación: hay que comprobarlo contra los resultados antes de tocarlo. **Arreglo**: si 3×BPFI (con f̂) pasa de 0,98 × 1000 Hz, la API se abstiene con el motivo nuevo `envelope_range` (informe, CLI y `docs/interpretacion.md`). Ningún resultado publicado cambia (el caso más rápido, IMS, da 3×BPFI ≈ 891 Hz). Test: `test_fast_shaft_abstains_with_envelope_range`. | CERRADO (Paso 13) |
| 36 | Media | (REL-8) La velocidad se afina con la vibración (±5 %) aunque venga de un tacómetro; en motores de 2 polos se engancha a 50 Hz. Documentado en el README; cambiarlo es una decisión de diseño (no se toca en la congelación). | CERRADO (Paso 13: documentado) |
| 37 | Media | (REL-19) La saturación bloquea la identificación pero no la alarma. Documentado; cambiar la alarma sería una función. | CERRADO (Paso 13: documentado) |
| 38 | Alta | (REL-6, REL-15) Recolocar el sensor (colector portátil) o cambiar de unidad o sensibilidad rompe la intercambiabilidad y da alarma sin aviso; ningún banco lo prueba. Documentado en el rango validado. | CERRADO (Paso 13: documentado) |
| 39 | Baja | (REL-20) El defecto de bola golpea sobre todo a 2×BSF; `docs/concepto.md` decía solo BSF. | CERRADO (Paso 13) |

## Paso 13 · Usabilidad

| # | prioridad | issue | estado |
|---|---|---|---|
| 25 | Media | (REL-16) Un CSV con coma decimal se leía como dos columnas sin explicación; ahora el error lo dice. Test: `test_csv_decimal_comma_hint`. | CERRADO (Paso 13) |
| 58 | Media | (NU-4) `diagnose --rpm -1819` acababa en un traceback de numpy y `--rpm 0` se aceptaba. Test: `test_negative_rpm_in_diagnose`. | CERRADO (Paso 13) |
| 59 | Media | (NU-5) Un CSV europeo (`;` y coma decimal) daba un traceback de pandas o "non-numeric columns" sin pista. Test: `test_semicolon_csv_says_why`. | CERRADO (Paso 13) |
| 60 | Media | (NU-6) Elegir la columna de tiempo acababa en un traceback de sklearn; ahora es un error que sugiere revisar `--channel`. Test: `test_degenerate_windows_give_clear_error`. | CERRADO (Paso 13) |
| 40 | Baja | (NU-12) "Few calibration windows (50 for a minimum of 40)" sonaba contradictorio; el texto explica ahora los dos umbrales. | CERRADO (Paso 13) |
| 41 | Baja | (NU-13) Español en la interfaz inglesa: el error de `--lang` está corregido; el cajetín del informe dice ahora "v9 · ef83d82" (Paso 14); quedan las fuentes de `rotorscope bearings` y ATTRIBUTION.md. | ABIERTO (en parte) |
| 42 | Media | (NU-7, NU-8) `fit-baseline` con 3 s guarda, con exit 0, una línea base con la que ningún detector puede alarmar; y p = 0,0392 es el mínimo alcanzable sin que nada lo diga. **Arreglo**: `fit-baseline` avisa (stderr) cuando ningún detector puede alarmar con el α pedido y dice cuántas ventanas y segundos faltan (`api.baseline_cannot_alarm`). Tests: `test_fit_baseline_warns_when_no_detector_can_alarm`, `test_no_warning_when_some_detector_can_alarm`. En el Paso 14, el informe explica en lenguaje sencillo el p-valor mínimo alcanzable (2·k/(n_cal + 1), p. ej. 3,9 % con 50 ventanas) en una nota y en los detalles técnicos (`report.min_p_value`; test `test_report_explains_min_p`). | CERRADO (Pasos 13 y 14) |
| 43 | Baja | (REL-17) En un `.mat` se elige en silencio la matriz más grande. Elegir la variable sería una opción nueva (hoja de ruta); de momento queda pendiente de documentar. | ABIERTO |
| 44 | Baja | (NU-11, NU-14) `nan` en la tabla de evidencias del informe; `diagnosis.json` sin esquema documentado (`peaks` sin nombres, `unverifiable` frente a "not verifiable"). | ABIERTO (en parte: v0.1.1 escribe null en vez de NaN en `diagnosis.json` y "—" en el informe; falta el esquema documentado) |
| 45 | Baja | (NU-15, NU-18, NU-19, NU-20, NU-21) Una rpm mal tecleada da "cross-machine mode" sin sugerir revisar `--rpm`; `DtypeWarning` de pandas (corregido con `low_memory=False`); nombres de rodamiento sensibles a mayúsculas; error de combo con una nota para Python; `-o` sobrescribe sin avisar. | ABIERTO (en parte: v0.1.1 sin distinguir mayúsculas, aviso al sobrescribir y pista sobre `--rpm`; DtypeWarning CERRADO; queda la nota para Python del error de combo) |
| 46 | Baja | (REL-22) `diagnose` calcula las features de la referencia XGBoost sin usarlas. | ABIERTO |
| 47 | Baja | (NU-9, REL-21) `geometry_unverified` confunde cuando no se da rodamiento; el formato JSON de rodamiento no está documentado; `verified` es autodeclarado (basta un `source`). | ABIERTO |

## Paso 13 · Documentación

| # | prioridad | issue | estado |
|---|---|---|---|
| 48 | Alta | (NU-1, NU-17) El README solo instalaba con `git clone` (repo privado, sin PyPI) y no decía que los `.npy` de ejemplo no van en el wheel, ni el tiempo ni el espacio de instalación. | CERRADO (Paso 13) |
| 49 | Media | (NU-2, NU-3) El quickstart usaba los `.mat` completos sin avisar de que los recortes ya están en el repositorio, y llamaba a `rotorscope` sin activar el entorno. | CERRADO (Paso 13) |
| 50 | Alta | (STAT-6, REL-3) "Paderborn: envolvente con 0,00 falsas alarmas" era modo entre máquinas, con 3 sanos, IC degenerado [0; 0] (Clopper-Pearson: hasta el 71 %) y un detector elegido a posteriori entre 7. Corregido en README, README.es, MODEL_CARD y la ayuda de la CLI. | CERRADO (Paso 13) |
| 51 | Alta | (STAT-7, REL-2) "Nivel 2 demostrado" exageraba: Paderborn e IMS dan "potencia insuficiente". Ahora dice "solo en parte". | CERRADO (Paso 13) |
| 52 | Media | (STAT-8, REL-11) La garantía también es marginal sobre el conjunto de calibración; y "falsas alarmas ≤ α" chocaba con un "cumple" que admite hasta 2α. | CERRADO (Paso 13) |
| 53 | Media | (STAT-9) Las comparaciones múltiples no estaban corregidas ni declaradas. Ahora se declaran en README y README.es. | CERRADO (Paso 13) |
| 54 | Media | (STAT-10) "Combinado" significaba 2 o 3 detectores según la fila. Aclarado en las tablas. | CERRADO (Paso 13) |
| 55 | Media | (REL-4) "0,22 falsas alarmas por 100 h" depende de la regla de eventos de S5, que la CLI no aplica; por snapshot es 0,3 % [0,0; 0,8]. Corregido en MODEL_CARD y en la ayuda de la CLI. | CERRADO (Paso 13) |
| 56 | Media | (REL-10, REL-12, REL-13) La identificación es la de la política de S2 y el IC de Paderborn es degenerado; "rodamientos, ejes" (solo hay rodamientos); el rango validado (900–2200 rpm, 12–64 kHz) no estaba documentado. | CERRADO (Paso 13) |
| 57 | Baja | (STAT-14) "el p-valor tampoco [es una probabilidad]" era impreciso, y `docs/hipotesis.md` sonaba a garantía realizada. | CERRADO (Paso 13) |
| 61 | Baja | (STAT-15) El "p = 0,000" de McNemar del combinado en el escenario I es trivial (no puede alarmar por construcción). | ABIERTO |
| 62 | Baja | (NU-10) El quickstart y la ayuda remiten a "BENCHMARK §S9", `results/…` y "PROTOCOL_v6", que no tiene quien instala el wheel: harán falta enlaces absolutos al repositorio cuando sea público. | CERRADO (v0.1.1: enlaces absolutos a BENCHMARK.md en la CLI, el aviso de detector reducido y el pie del informe) |
| 63 | Baja | (STAT-13) La copia que vieron los agentes no tenía DECISIONS.md ni el historial; en el repositorio público sí estarán. | NO SE HACE (no aplica al repositorio público) |
| 64 | Baja | (Julián, 2026-12-10) El README no resumía en pocas líneas qué es el proyecto, cómo se ha probado y qué demuestra de su autor. Solución (documentación): secciones "At a glance" / "De un vistazo" y "About the author" / "Sobre el autor" en README.md y docs/README.es.md, con cifras de BENCHMARK.md; comprobadas con `scripts/check_readme.py`. Después (misma fecha), README reescrito más corto (≈ 2960 → ≈ 955 palabras): resultados en una tabla de preguntas, límites y niveles de validación resumidos; el detalle sigue en BENCHMARK.md, MODEL_CARD.md y la documentación. | CERRADO |

## Peticiones de función (hoja de ruta; no se implementan durante la congelación)

Del informe de fiabilidad (REL-23 a REL-32) y del de usuario nuevo:
- cadena de medida (unidad, sensibilidad, montaje, integración a velocidad);
- tacómetro o keyphasor como canal, seguimiento de órdenes, velocidad variable y líneas base por estado de operación;
- severidad ISO 20816 y niveles de envolvente (gE);
- gestión de alarmas (persistencia de S5 en la API, niveles, enclavamiento, estado de canal, tramos planos);
- tendencias e historial;
- integración (OPC UA, historiadores, UFF58, TDMS, MAT v7.3, CSV con tiempo, lotes);
- varios puntos de medida y direcciones;
- informe para el planificador y exportación al CMMS;
- catálogo de rodamientos con fuente (contacto angular, varias hileras) y otras familias de fallo;
- excluir la frecuencia de red y la del variador en el estimador de velocidad;
- `--version`, `--force`, elegir la variable de un `.mat`, `peaks` con nombres en el JSON.
