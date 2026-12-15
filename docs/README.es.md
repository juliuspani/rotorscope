<p align="right"><a href="../README.md">English</a> · <b>Español</b></p>

<h1 align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-dark.svg"><img src="assets/brand/banner-light.svg" alt="Rotorscope — Diagnóstico de maquinaria rotativa que conoce sus límites: alarmas calibradas con la historia sana de la propia máquina, evidencia física y abstención explícita." width="100%"></picture></h1>

<p align="center"><a href="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml"><img src="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml/badge.svg" alt="CI"></a> <a href="https://github.com/juliuspani/rotorscope/releases/tag/v0.1.1"><img src="https://img.shields.io/badge/release-v0.1.1-blue.svg" alt="Versión v0.1.1"></a> <a href="../LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="Licencia: MIT"></a></p>

<p align="center"><a href="https://juliuspani.github.io/rotorscope/">Docs</a> · <a href="../BENCHMARK.md">Benchmark</a> · <a href="#sobre-el-autor">Sobre el autor</a></p>

**¿Sigue sana esta máquina? Si no, ¿qué pieza falla y cuánto podemos fiarnos de la respuesta?**

Rotorscope escucha la vibración de una máquina y responde a esas preguntas **sin vender humo**. Da una alarma con una
tasa de falsas alarmas declarada y nombra la pieza del rodamiento que falla solo cuando la física lo respalda. Si no,
dice **«no lo sé»** y explica por qué.

<p align="center"><a href="assets/figures/hoja-ensayo-es.svg"><img src="assets/figures/hoja-ensayo-es.png" alt="Hoja de ensayo con cuatro vistas: A, el informe HTML (alarma sí, pieza: no lo sé); B, IMS hasta el fallo, el parecido a la máquina sana cae por debajo del límite de alarma antes del final; C, espectro de envolvente de CWRU OR021 con los picos de la pista exterior (BPFO); D, falsas alarmas prometidas frente a reales en 15 rodamientos sanos de Ottawa" width="100%"></a></p>

## En tres cifras

| **2,7 %** | **15/15** | **79,0 h** |
|---|---|---|
| falsas alarmas en 15 rodamientos sanos, frente a un 5 % prometido ([comprobar](../BENCHMARK.md#regla-vigente-con-el-ic-de-protocol_v9-falsas-alarmas)) | rodamientos con fallo vistos en estado «fallo», banco de Ottawa ([comprobar](../BENCHMARK.md#intra-unidad-escenario-i-calibrado-con-el-mismo-rodamiento-sano)) | aviso antes del fallo en el ensayo hasta el fallo más claro, IMS ([comprobar](../BENCHMARK.md#ims-ensayos-hasta-el-fallo-paso-5)) |

## Pruébalo en 1 minuto

Necesitas Python 3.11 o 3.12, mejor en un entorno virtual nuevo. En PowerShell de Windows, escribe `curl.exe` en vez de
`curl`. La instalación tarda unos minutos; el ejemplo en sí, unos segundos.

```bash
pip install https://github.com/juliuspani/rotorscope/releases/download/v0.1.1/rotorscope-0.1.1-py3-none-any.whl
curl -LO https://raw.githubusercontent.com/juliuspani/rotorscope/v0.1.1/examples/data/ottawa_H_1_0.npy -LO https://raw.githubusercontent.com/juliuspani/rotorscope/v0.1.1/examples/data/ottawa_I_1_2_2s.npy

rotorscope fit-baseline ottawa_H_1_0.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o base
rotorscope diagnose ottawa_I_1_2_2s.npy -b base --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json --html report.html --lang es
```

<p align="center"><img src="assets/demo/demo.gif" width="760"
alt="Grabación de terminal: fit-baseline sugiere --detector rms; diagnose da alarma y se abstiene sobre la pieza"></p>

Lo que deberías ver: `fit-baseline` avisa de que el detector por defecto no puede dar alarma con tan pocos datos
sanos y sugiere `--detector rms`; después, `diagnose` da **alarma** y contesta **«no lo sé»** («I don't know») sobre la
pieza, con sus motivos. La terminal está en inglés; `--lang es` traduce el informe HTML:

```text
Alarm: YES (conformal p-value 0.0392, α = 0.05, detector rms) · state: I don't know (shaft_harmonic_overlap, weak_evidence) · validity: verified
```

La respuesta completa está en `diagnosis.json` y, para personas, en `report.html`.

El ejemplo es un recorte del conjunto de Ottawa
(CC BY 4.0, [atribución](../examples/data/ATTRIBUTION.md)). Puedes usar tus propios ficheros en CSV, WAV, MAT o NPY, y
hay más ejemplos en [examples/](../examples).

## Cómo funciona

- 🎯 **Alarmas calibradas.** Cada medición se compara con la historia sana de *la propia* máquina y recibe un p-valor
  conformal (cómo de rara es esta medición al lado de esa historia). Si se cumplen las hipótesis, las falsas alarmas
  se quedan en α (la tasa de falsas alarmas que eliges; los resultados usan un 5 %) de media.
- 🔬 **Evidencia, no corazonadas.** Solo nombra un fallo si sus frecuencias (BPFO, BPFI, BSF, FTF: los ritmos
  característicos de un defecto en la pista exterior, la pista interior, los elementos rodantes y la jaula) destacan
  en el espectro de envolvente (el espectro de los golpes, no de la vibración en bruto), y solo con una geometría de
  rodamiento que tenga una fuente citada.
- 🤷 **Abstención honesta.** Si la evidencia es débil, dice «no lo sé» y da el motivo.
- 🧪 **Probado como un estudio, no como una demo.** Cada protocolo se guardó en git *antes* de cargar los datos de
  test. Los intervalos de confianza son por máquina, y el benchmark entero se repitió desde un clon limpio con todas
  las cifras iguales ([REPRO.md](../REPRO.md)).

## Resultados

Cada línea sale de [BENCHMARK.md](../BENCHMARK.md), que un script con semilla genera a partir de `results/`. Los
corchetes son intervalos de confianza del 95 % calculados por máquina.

| pregunta | respuesta | comprobar |
|---|---|---|
| Falsas alarmas en rodamientos sanos (Ottawa, 15 máquinas, α = 5 %, detector Mahalanobis) | **2,7 %** [0,0; 29,2], compatible con lo prometido | [BENCHMARK](../BENCHMARK.md#regla-vigente-con-el-ic-de-protocol_v9-falsas-alarmas) |
| Una máquina nueva con solo 8 s de datos sanos (Ottawa) | **0/15** falsas alarmas, IC [0,0; 21,8] % | [BENCHMARK](../BENCHMARK.md#cuántos-datos-sanos-necesita-una-máquina-nueva-paso-9) |
| ¿Ve el fallo? (Ottawa, detector Mahalanobis) | el estado «fallo» en **15/15** rodamientos | [BENCHMARK](../BENCHMARK.md#intra-unidad-escenario-i-calibrado-con-el-mismo-rodamiento-sano) |
| Aviso anticipado (IMS, ensayos hasta el fallo, detector combinado RMS + Mahalanobis + envolvente) | 3 de 4 rodamientos que fallan, con **79,0 h** y **74,7 h** de antelación en los casos claros | [BENCHMARK](../BENCHMARK.md#ims-ensayos-hasta-el-fallo-paso-5) |
| Nombrar la pieza (Ottawa) | contesta en 0,33 [0,13; 0,53] de los fallos y acierta en 0,60 [0,00; 0,91] de esos | [BENCHMARK](../BENCHMARK.md#identificación-tipo-de-defecto) |
| Calibrado con *otras* máquinas (Paderborn) | **falla**: 98,3 % de falsas alarmas, así que no se recomienda | [BENCHMARK](../BENCHMARK.md#regla-vigente-con-el-ic-de-protocol_v9-falsas-alarmas) |

## Hipótesis, límites y fallos conocidos

- **Misma máquina, misma condición, mismo sensor.** La garantía solo vale si los datos nuevos se parecen a la línea
  base sana (intercambiabilidad). Es una media sobre ventanas, no una promesa por máquina ni por hora.
- **Necesita datos sanos de esa máquina**: 24 s con el detector por defecto, u 8 s con `--detector rms`.
- **Solo rodamientos y velocidad fija** (unas 900–2200 rpm). No cubre fallos de eje, engranajes ni eléctricos, ni
  variadores de velocidad.
- **Las puntuaciones no son probabilidades.** Es una herramienta de investigación: no sirve para decisiones de
  seguridad ni críticas sin supervisión humana. Más detalles en la [ficha del modelo](../MODEL_CARD.md).

También se publican los fallos. Por ejemplo, en una máquina nueva de Paderborn con el detector por defecto, las falsas
alarmas llegaron al **10,5 %** [0,0; 63,5] por ventana, el doble de α (sin conclusión, con 6 máquinas). El benchmark
explica además los matices de las comparaciones múltiples y cómo una simulación de cobertura llevó a usar intervalos
más anchos y más honestos.

## Reproducir

```bash
git clone https://github.com/juliuspani/rotorscope.git && cd rotorscope
uv sync --all-groups --extra bench
uv run pytest                             # los tests
uv run python scripts/check_readme.py     # cada número de este README está en BENCHMARK.md
uv run python scripts/get_data.py         # CWRU y Ottawa (Ottawa necesita una descarga manual, REPRO.md §3)
uv run rotorscope bench final             # paso S1; los demás pasos y los scripts de datos de Paderborn e IMS están en REPRO.md
```

El benchmark entero necesita unos 40 GB de datos y varias horas; la secuencia exacta, con el tiempo real de cada paso,
está en [REPRO.md](../REPRO.md) (en inglés).

## Estado

**v0.1.1**, la versión final de esta etapa, con las funciones congeladas: solo correcciones (de errores, mensajes,
documentación, empaquetado y tests).

| nivel de validación | estado |
|---|---|
| 1 · laboratorio, mismo banco | ✅ sí (Ottawa) |
| 2 · bancos distintos (Paderborn, IMS) | ⚠️ solo en parte: pocas máquinas sanas para un veredicto |
| 3 · equipos industriales reales | ⏳ pendiente de pilotos |

**Todavía no se puede certificar el «cumple».** Harían falta unas 40 máquinas sanas, y el mayor banco público tiene 15.
El veredicto honesto es «compatible con lo prometido».

**Lo siguiente (v0.2), aplazado hasta después de enero de 2027;** si se retoma, empieza solo con el conjunto
XJTU-SY ([DATA_V02.md](../DATA_V02.md)). El plan más amplio: un banco con 10 o más máquinas sanas y la velocidad del eje a partir de la corriente del
motor. Después, pilotos industriales y drones (los conjuntos de datos de drones solo están [auditados por
ahora](../DATA_DRONES.md)).

## Licencia y contacto

Licencia MIT ([LICENSE](../LICENSE)). Los datos no se redistribuyen, salvo un recorte de 2 ficheros de Ottawa;
Paderborn es CC BY-NC 4.0 ([DATA.md](../DATA.md)). Para citarlo: [CITATION.cff](../CITATION.cff). Contacto a través
de [GitHub](https://github.com/juliuspani).

## Sobre el autor

Lo ha construido **Julián Paniagua** ([@juliuspani](https://github.com/juliuspani)). El proyecto reúne:

- **procesado de señal** para maquinaria rotativa (envolvente, curtosis espectral, cinemática de rodamientos);
- **estadística para decidir con incertidumbre** (predicción conformal, intervalos por unidad, simulación de
  cobertura);
- **ingeniería de software de investigación**: evaluación pre-registrada y reproducible, Python tipado con más de 130
  tests, CI, release y documentación;
- **honestidad ante el fallo**: se publican los resultados negativos, y las afirmaciones llegan hasta donde llegan
  los datos.

Desarrollado con un asistente de programación con IA (Claude Code). Cada protocolo, umbral y decisión es del autor y
queda registrado en [DECISIONS.md](../DECISIONS.md).

**Abierto a puestos y colaboraciones** en monitorización de condición, procesado de señal y aprendizaje automático
aplicado, y a pilotos con máquinas reales. Contacto a través de [GitHub](https://github.com/juliuspani).

## Más

[Documentación](https://juliuspani.github.io/rotorscope/) · [Benchmark](../BENCHMARK.md) ·
[Ficha del modelo](../MODEL_CARD.md) · [Reproducir](../REPRO.md) · [Contribuir](../CONTRIBUTING.md) (lo más valioso
son datos de máquinas sanas) · [Cita](../CITATION.cff) · licencia MIT.
