<h1 align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-dark.svg"><img src="assets/brand/banner-light.svg" alt="Rotorscope — Diagnóstico de maquinaria rotativa que conoce sus límites: alarmas calibradas con la historia sana de la propia máquina, evidencia física y abstención explícita." width="100%"></picture></h1>

<p align="center"><a href="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml"><img src="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml/badge.svg" alt="CI"></a> <a href="../LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="Licencia: MIT"></a> <a href="../pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg" alt="Python 3.11 | 3.12"></a></p>

<p align="center"><a href="https://juliuspani.github.io/rotorscope/">Docs</a> · <a href="../BENCHMARK.md">Benchmark</a> · <a href="#sobre-el-autor">Sobre el autor</a> · <a href="../README.md">English</a></p>

**¿Sigue sana esta máquina? Si no, ¿qué pieza falla y cuánto podemos fiarnos de la respuesta?**

Rotorscope escucha la vibración de una máquina y responde a esas preguntas **sin vender humo**. Da una alarma con una
tasa de falsas alarmas declarada y nombra la pieza del rodamiento que falla solo cuando la física lo respalda. Si no,
dice **"no lo sé"** y explica por qué.

<p align="center"><a href="assets/figures/hoja-ensayo-es.svg"><img src="assets/figures/hoja-ensayo-es.png" alt="Hoja de ensayo con cuatro vistas: A, el informe HTML (alarma sí, pieza: no lo sé); B, IMS hasta el fallo, el parecido a la máquina sana cae por debajo del límite de alarma antes del final; C, espectro de envolvente de CWRU OR021 con los picos de la pista exterior (BPFO); D, falsas alarmas prometidas frente a reales en 15 rodamientos sanos de Ottawa" width="100%"></a></p>

## Qué lo hace distinto

- 🎯 **Alarmas calibradas.** Cada medición se compara con la historia sana de *la propia* máquina y recibe un p-valor
  conformal. Si se cumplen las hipótesis, las falsas alarmas se quedan en α de media.
- 🔬 **Evidencia, no corazonadas.** Solo nombra un fallo si sus frecuencias (BPFO, BPFI, BSF, FTF) destacan en el
  espectro de envolvente, y solo con una geometría de rodamiento que tenga una fuente citada.
- 🤷 **Abstención honesta.** Si la evidencia es débil, dice "no lo sé" y da el motivo.
- 🧪 **Probado como un estudio, no como una demo.** Cada protocolo se guardó en git *antes* de cargar los datos de
  test. Los intervalos de confianza son por máquina, y el benchmark entero se repitió desde un clon limpio con todas
  las cifras iguales ([REPRO.md](../REPRO.md)).

## Pruébalo en un minuto

```bash
pip install https://github.com/juliuspani/rotorscope/releases/download/v0.1.0/rotorscope-0.1.0-py3-none-any.whl
curl -LO https://raw.githubusercontent.com/juliuspani/rotorscope/v0.1.0/examples/data/ottawa_H_1_0.npy -LO https://raw.githubusercontent.com/juliuspani/rotorscope/v0.1.0/examples/data/ottawa_I_1_2_2s.npy

rotorscope fit-baseline ottawa_H_1_0.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o base
rotorscope diagnose ottawa_I_1_2_2s.npy -b base --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json --html report.html --lang es
```

<p align="center"><img src="assets/demo/demo.gif" width="760"
alt="Grabación de terminal: fit-baseline sugiere --detector rms; diagnose da alarma y se abstiene sobre la pieza"></p>

Necesitas Python 3.11 o 3.12, mejor en un entorno virtual nuevo. En PowerShell de Windows, escribe `curl.exe` en vez de
`curl`. La instalación tarda unos minutos. El ejemplo es un recorte del conjunto de Ottawa
(CC BY 4.0, [atribución](../examples/data/ATTRIBUTION.md)). Puedes usar tus propios ficheros en CSV, WAV, MAT o NPY, y
hay más ejemplos en [examples/](../examples).

## Resultados

Cada línea sale de [BENCHMARK.md](../BENCHMARK.md), que un script con semilla genera a partir de `results/`.

| pregunta | respuesta |
|---|---|
| Falsas alarmas en rodamientos sanos (Ottawa, 15 máquinas, α = 5 %) | **2,7 %** [0,0; 29,2], compatible con lo prometido |
| Una máquina nueva con solo 8 s de datos sanos (Ottawa) | **0/15** falsas alarmas, IC [0,0; 21,8] % |
| ¿Ve el fallo? (Ottawa) | el estado "fallo" en **15/15** rodamientos |
| Aviso anticipado (IMS, ensayos hasta el fallo) | 3 de 4 rodamientos que fallan, con **79,0 h** y **74,7 h** de antelación en los casos claros |
| Nombrar la pieza (Ottawa) | contesta en 0,33 [0,13; 0,53] de los fallos y acierta en 0,60 [0,00; 0,91] de esos |
| Calibrado con *otras* máquinas (Paderborn) | **falla**: 98,3 % de falsas alarmas, así que no se recomienda |

También se publican los fallos. Por ejemplo, en una máquina nueva de Paderborn con el detector por defecto, las falsas
alarmas llegaron al **10,5 %** [0,0; 63,5] por ventana, el doble de α (sin conclusión, con 6 máquinas). El benchmark
explica además los matices de las comparaciones múltiples y cómo una simulación de cobertura llevó a usar intervalos
más anchos y más honestos.

## Hipótesis y límites

- **Misma máquina, misma condición, mismo sensor.** La garantía solo vale si los datos nuevos se parecen a la línea
  base sana (intercambiabilidad). Es una media sobre ventanas, no una promesa por máquina ni por hora.
- **Necesita datos sanos de esa máquina**: 24 s con el detector por defecto, u 8 s con `--detector rms`.
- **Solo rodamientos y velocidad fija** (unas 900–2200 rpm). No cubre fallos de eje, engranajes ni eléctricos, ni
  variadores de velocidad.
- **Las puntuaciones no son probabilidades.** Es una herramienta de investigación: no sirve para decisiones de
  seguridad ni críticas sin supervisión humana. Más detalles en la [ficha del modelo](../MODEL_CARD.md).

## Niveles de validación

| nivel | estado |
|---|---|
| 1 · laboratorio, mismo banco | ✅ sí (Ottawa) |
| 2 · bancos distintos (Paderborn, IMS) | ⚠️ solo en parte: pocas máquinas sanas para un veredicto |
| 3 · equipos industriales reales | ⏳ pendiente de pilotos |

**Todavía no se puede certificar el "cumple".** Harían falta unas 40 máquinas sanas, y el mayor banco público tiene 15.
El veredicto honesto es "compatible con lo prometido".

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
son datos de máquinas sanas) · [Cita](../CITATION.cff) · licencia MIT. Los datos no se redistribuyen, salvo un recorte
de 2 ficheros de Ottawa; Paderborn es CC BY-NC 4.0 ([DATA.md](../DATA.md)).

**Lo siguiente (v0.2):** un banco con 10 o más máquinas sanas y la velocidad del eje a partir de la corriente del
motor. Después, pilotos industriales y drones (los conjuntos de datos de drones solo están [auditados por
ahora](../DATA_DRONES.md)).
