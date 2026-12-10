<h1 align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-dark.svg"><img src="assets/brand/banner-light.svg" alt="Rotorscope — Diagnóstico de maquinaria rotativa que conoce sus límites: alarmas calibradas con la historia sana de la propia máquina, evidencia física y abstención explícita." width="100%"></picture></h1>

<p align="center"><a href="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml"><img src="https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml/badge.svg" alt="CI"></a> <a href="../LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="Licencia: MIT"></a> <a href="../pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg" alt="Python 3.11 | 3.12"></a></p>

<p align="center"><a href="index.md">Docs</a> · <a href="../BENCHMARK.md">Benchmark</a> · <a href="../MODEL_CARD.md">Model card</a> · <a href="#sobre-el-autor">Sobre el autor</a> · <a href="../README.md">English</a></p>

<p align="center"><a href="assets/figures/hoja-ensayo-es.svg"><img src="assets/figures/hoja-ensayo-es.png" alt="Hoja de ensayo con cuatro vistas: A, el informe HTML (alarma sí, pieza: no lo sé); B, IMS hasta el fallo, el parecido a la máquina sana cae por debajo del límite de alarma antes del final; C, espectro de envolvente de CWRU OR021 con los picos de la pista exterior (BPFO); D, falsas alarmas prometidas frente a reales en 15 rodamientos sanos de Ottawa" width="100%"></a></p>

<sub>**Notas.** (1) Las puntuaciones no son probabilidades; el p-valor conformal solo vale bajo intercambiabilidad (misma máquina, misma condición de funcionamiento, mismo sensor). (2) La garantía de falsas alarmas es marginal, por ventana: no por máquina ni por hora. (3) Todas las cifras de la hoja se leen de `results/` (ver [BENCHMARK.md](../BENCHMARK.md)); los IC son por unidad (rodamiento). La vista C usa datos de desarrollo, no de test.</sub>

## De un vistazo

- **Qué es**: un paquete de Python con línea de comandos que da alarmas de vibración con una **tasa de falsas alarmas
  declarada** (p-valores conformales frente a la historia sana de la propia máquina), muestra la **evidencia física**
  (espectro de envolvente, frecuencias de defecto del rodamiento) y dice **"no lo sé"** cuando esa evidencia es débil.
- **Cómo se ha probado**: nueve pasos de evaluación en cuatro bancos públicos de rodamientos (CWRU, Ottawa, Paderborn,
  IMS). Cada protocolo se guardó en git *antes* de cargar los datos de test, los intervalos de confianza son por
  máquina (nunca por ventana) y el benchmark entero se repitió desde un clon limpio con todas las cifras iguales
  ([REPRO.md](../REPRO.md)).
- **Resultado principal**: en 15 rodamientos sanos de Ottawa, 2,7 % de falsas alarmas [0,0; 29,2] con α = 5 %
  (compatible con lo prometido) y el estado de fallo detectado en 15/15. **También se publican los fallos**:
  calibrado con *otras* máquinas (Paderborn), los rodamientos sanos dieron alarma en el 98,3 % de las mediciones, así
  que ese modo no se recomienda.
- **Ingeniería**: Python tipado (`mypy --strict`), más de 130 tests, CI con dos versiones de Python, release con wheel,
  web de documentación y fichas del modelo y del benchmark.

## El problema

- Las herramientas de vibración dan puntuaciones y umbrales, pero casi nunca dicen **cuántas falsas alarmas esperar**
  en una máquina sana.
- Los modelos entrenados con otras máquinas suelen fallar en la tuya: otra máquina, carga o sensor cambia lo "normal".
- Las etiquetas de avería ("pista exterior") se dan a menudo **sin la evidencia física** que las respalda, o sin que
  la haya.
- Un equipo de mantenimiento necesita una alarma con su tasa de error declarada, la evidencia y un "no lo sé" honesto.

## Cómo funciona

```mermaid
flowchart LR
    S[Sensor<br/>vibración] --> D[DSP<br/>ventanas de 0,1 s,<br/>envolvente]
    D --> F[Features<br/>RMS, Mahalanobis,<br/>energía de la envolvente]
    F --> B[Línea base de la<br/>PROPIA máquina sana]
    B --> C[Calibración<br/>conformal]
    C --> A{¿Alarma?<br/>p &lt; α}
    A -- no --> R[Informe HTML]
    A -- sí --> E[Evidencia física<br/>BPFO / BPFI / BSF / FTF<br/>en la envolvente]
    E --> I{¿Clara y<br/>fuerte?}
    I -- sí --> P[Pieza identificada]
    I -- no --> X[ABSTAIN<br/>con el motivo]
    P --> R
    X --> R
```

## Qué lo diferencia, y sus matices

| | qué hace Rotorscope | el matiz |
|---|---|---|
| **Calibración** | p-valor conformal por ventana frente a las ventanas sanas de la propia máquina: falsas alarmas ≤ α en promedio | la garantía es **marginal** (en promedio sobre ventanas *y* sobre el conjunto de calibración: una línea base concreta puede quedar por encima de α; no por máquina ni por hora) y solo vale si las ventanas sanas de calibración y las nuevas son **intercambiables**: misma máquina, condición, sensor y montaje. El veredicto "cumple" de abajo tolera hasta 2α en los datos |
| **Evidencia** | solo nombra la avería si sus líneas (1×–3×) destacan en el espectro de la envolvente, con una geometría con fuente | nunca inventa geometrías: sin fuente, la identificación se abstiene |
| **Abstención** | "no lo sé" con el motivo (`shaft_harmonic_overlap`, `weak_evidence`, `rpm_missing`…) | fuera de los datos de desarrollo contesta pocas veces |
| **Historia propia** | no se entrena con otras máquinas | **necesita datos sanos de la misma máquina**: ≥ 24 s con el detector por defecto |

Las puntuaciones no son probabilidades. El p-valor no es la probabilidad de que la máquina esté sana: mide cuánto se
parece la medición a la máquina sana, y solo bajo las hipótesis de arriba controla la tasa de falsas alarmas.

## Quickstart (3 comandos)

Python 3.11 o 3.12; la instalación tarda unos 4 minutos y ocupa unos 440 MB. Rotorscope no está en PyPI: instala el
wheel de la [release v0.1.0](https://github.com/juliuspani/rotorscope/releases/tag/v0.1.0), mejor en un entorno
virtual nuevo, y descarga los dos ficheros de ejemplo (un recorte pequeño del dataset de Ottawa; no van dentro del
paquete):

```bash
pip install https://github.com/juliuspani/rotorscope/releases/download/v0.1.0/rotorscope-0.1.0-py3-none-any.whl
curl -LO https://raw.githubusercontent.com/juliuspani/rotorscope/v0.1.0/examples/data/ottawa_H_1_0.npy -LO https://raw.githubusercontent.com/juliuspani/rotorscope/v0.1.0/examples/data/ottawa_I_1_2_2s.npy
```

Después, los tres comandos (en PowerShell de Windows funcionan tal cual, uno por línea):

```bash
rotorscope fit-baseline ottawa_H_1_0.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o base
rotorscope diagnose ottawa_I_1_2_2s.npy -b base --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json --html informe.html --lang es
```

Desde un clon: `git clone https://github.com/juliuspani/rotorscope.git && cd rotorscope && uv sync` y los mismos dos
comandos con `uv run` delante y las rutas `examples/data/…`.

<p align="center"><img src="assets/demo/demo.gif" width="760"
alt="Grabación de terminal: fit-baseline sugiere --detector rms; diagnose da alarma y se abstiene sobre la pieza"></p>

Los datos son un recorte de Ottawa incluido en el repositorio (CC BY 4.0, [atribución](../examples/data/ATTRIBUTION.md)).
Con solo 10 s sanos el detector por defecto no puede alarmar: la CLI **sugiere** `--detector rms` (nunca cambia
sola) y el informe lleva el aviso de "detector reducido". Con tus ficheros: CSV, WAV, MAT o NPY.

## Ejemplos

| ejemplo | qué enseña |
|---|---|
| [01_quickstart](../examples/01_quickstart/README.md) | de un fichero de Ottawa a un informe HTML, con abstención |
| [02_new_machine](../examples/02_new_machine/README.md) | línea base con tus CSV; cuántos datos sanos; cuándo usar `--detector rms` |
| [03_reproduce_benchmark](../examples/03_reproduce_benchmark/README.md) | regenerar BENCHMARK.md desde `results/` y recalcular una cifra |

Los tres se ejecutan en la CI.

## Resultados

Cada número sale de [BENCHMARK.md](../BENCHMARK.md), generado desde `results/` por un script con semilla. La unidad
independiente es el rodamiento (nunca la ventana). **Los IC 95 % y los veredictos usan la regla vigente**: intervalos
de Chernoff–Hoeffding por unidad (PROTOCOL_v9), válidos con pocas unidades sea cual sea la dispersión entre máquinas,
y cinco niveles (cumple / compatible con lo prometido / no cumple (sin significación) / violación / potencia
insuficiente; "cumple" exige ≥ 10 unidades sanas y límite superior del IC ≤ 2α). BENCHMARK.md conserva cada
veredicto original con su protocolo. Una simulación de cobertura (`results/v9_sim/`) muestra por qué cambió el
intervalo: con 3–20 unidades, el bootstrap anterior contenía la tasa real solo en el 27,6 % de los casos en el peor
escenario (unas pocas máquinas malas), frente al 100,0 % del actual. El precio es la honestidad: **con las 6–15
máquinas sanas por banco disponibles, ninguna condición de falsas alarmas "cumple"**; lo mejor es "compatible con lo
prometido".

Lee estas cifras con tres cautelas. (1) Se evaluaron muchos escenarios, detectores y valores de α (S1–S9) sin
corrección por comparaciones múltiples; cada veredicto es una prueba entre muchas, y la combinación RMS + Mahalanobis se
eligió después de ver S1 en los mismos 15 rodamientos de Ottawa en los que luego se evaluó. (2) Los intervalos son
anchos a propósito: no suponen que las máquinas se parezcan entre sí. (3) "Combinado" es RMS + Mahalanobis en las filas de
Ottawa y Paderborn (S3/S4) y RMS + Mahalanobis + envolvente-SK, el detector por defecto de la CLI, en las de IMS y en
la sección de datos sanos (S5/S9); el detector por defecto no tiene veredicto con ≥ 10 unidades.

**Falsas alarmas en máquinas sanas (α = 5 % salvo que se indique)**

| banco y modo | unidades sanas | qué se cuenta | tasa de falsas alarmas [IC 95 %] | veredicto (regla vigente) |
|---|---|---|---|---|
| Ottawa, mismo rodamiento (Mahalanobis) ¹ | 15 | ventanas | 2,7 % [0,0; 29,2] | compatible con lo prometido |
| Ottawa, rodamiento nuevo calibrado con los demás (RMS + Mahalanobis) ² | 15 | ventanas | 4,7 % [0,0; 33,1] | compatible con lo prometido |
| Ottawa, rodamiento nuevo (RMS + Mahalanobis, por grabación, α = 10 %) ² | 15 | rodamientos | 6,7 % [0,2; 31,9] | compatible con lo prometido |
| Ottawa, máquina nueva con 8 s sanos (un detector) ¹ | 15 | grabaciones | 0/15, IC [0,0; 21,8] % | compatible con lo prometido |
| Paderborn, mismo rodamiento y condición (RMS + Mahalanobis) | 6 | ventanas | 4,8–9,1 % según condición (límites superiores 55,9–61,8 %) | potencia insuficiente |
| Paderborn, máquina nueva, API tal cual (detector por defecto, 24 s sanos) | 6 | ventanas | **10,5 % [0,0; 63,5]** | potencia insuficiente (el valor puntual duplica α: ver abajo) |
| IMS hasta el fallo, fase sana (detector por defecto) ³ | 8 | ventanas | 3,3 % [0,0; 45,2] | potencia insuficiente |
| Paderborn, calibrado con *otros* rodamientos (RMS + Mahalanobis) ² | 3 | mediciones | 80,0–98,3 % (límites inferiores 11,9–26,4 %) | **violación** |

¹ Las ventanas sanas de test son los segundos 7–10 (S9: 9–10) de la **misma grabación de 10 s** que la línea base:
es el caso más favorable para la intercambiabilidad, no "minutos o días después". ² Modo entre máquinas, no
recomendado. ³ Los 8 rodamientos salen de 3 ensayos en un mismo banco; el IC los trata como independientes.

**Paderborn, máquina nueva (S9, la API tal cual).** Con la línea base aprendida de los primeros datos sanos de cada
uno de los 6 rodamientos, las falsas alarmas por ventana superaron α = 5 % en varios puntos: detector por defecto
con 24 s, 10,5 %; Mahalanobis con 8 s, 11,3 %; envolvente-SK con 12 s, 6,4 %. Por medición (lo que decide la CLI) se
quedaron en el 0–5 %. Con 6 unidades el intervalo vigente no confirma ni descarta una violación (potencia
insuficiente), pero el doble de α es una señal de alerta: los datos sanos posteriores pueden no ser intercambiables
con los primeros (deriva), justo el fallo que más importa en una máquina nueva.

**Detección e identificación**

| banco | resultado |
|---|---|
| Ottawa, mismo rodamiento | detecta el estado "fallo" en 15/15 rodamientos (Mahalanobis y RMS); las grabaciones con fallo son ficheros aparte y el test sano es el final de la grabación de la línea base ¹ |
| IMS, hasta el fallo | el detector por defecto avisa en 3 de 4 rodamientos que fallan (79,0 h y 74,7 h antes del final en los dos claros; el tercero, 608,0 h antes, es ambiguo) y no avisa en el del ensayo 3 (n = 4) |
| Paderborn (entre máquinas) | la envolvente (banda por SK), elegida a posteriori como la mejor de 7: AUROC 0,94 [0,80; 1,00] en daño real; 0 de 3 rodamientos sanos con falsa alarma, IC exacto hasta el 71 %: potencia insuficiente |
| Identificación (Ottawa) | con la política de abstención de S2: contesta en 0,33 [0,13; 0,53] de las averías y acierta en 0,60 [0,00; 0,91] de esas (15 rodamientos; el IC de la precisión no es fiable con este tamaño) |

<p align="center"><img src="assets/figures/risk_coverage-es.png" alt="Riesgo-cobertura: decir «no lo sé» reduce las respuestas equivocadas (Ottawa, 15 rodamientos)" width="640"></p>

*El espectro de envolvente (vista C) usa CWRU, el conjunto de desarrollo. La documentación, la CLI y el informe están en inglés por defecto (el informe en español, con `--lang es`); los registros científicos (protocolos, tablas del benchmark y auditorías de datos) están en español.*

## ¿Cuántos datos sanos necesita una máquina nueva?

<p align="center"><img src="assets/figures/s9_healthy_data-es.png" alt="Falsas alarmas frente a datos sanos de aprendizaje, Ottawa, Paderborn e IMS" width="900"></p>

- **Detector por defecto (combinado)**: al menos **24 s** de señal sana de esa máquina y condición, solo para
  *poder* alarmar con α = 5 %. Ningún banco con ≥ 10 máquinas tenía tanto, así que aún no sabemos cuánto necesita
  para que sus falsas alarmas cumplan. En IMS (8 máquinas): 7,0 % [0,0; 51,3] con 4 h de aprendizaje y 0,6 %
  [0,0; 39,1] con 16 h, potencia insuficiente.
- **Un detector solo (`--detector rms`)**: al menos **8 s**. En Ottawa, 0 falsas alarmas en 15 máquinas: solo
  **compatible con lo prometido** (el IC exacto llega al 21,8 %). En IMS, RMS con 1 h de aprendizaje dio un 50,1 % de
  falsas alarmas en 2 máquinas, IC [0,6; 99,4]: potencia insuficiente (con el intervalo anterior era una violación).

## Arquitectura

```mermaid
flowchart TB
    subgraph entrada[Entrada]
        io[rotorscope.io<br/>files · cwru · ottawa · paderborn · ims · drones]
    end
    subgraph nucleo[Núcleo]
        dsp[dsp<br/>envolvente, curtosis espectral] --> feat[features<br/>estadísticos por ventana]
        feat --> base[baseline<br/>Mahalanobis robusto]
        base --> conf[conformal<br/>p-valores]
        phys[physics<br/>frecuencias de defecto] --> ident[identify<br/>evidencia + abstención]
        speed[speed<br/>frecuencia del eje] --> ident
    end
    api[api<br/>Baseline · diagnose · Diagnosis]
    io --> api
    conf --> api
    ident --> api
    api --> cli[cli<br/>rotorscope …] & report[report<br/>HTML es/en]
    subgraph bench[Evaluación]
        dev[bench.dev<br/>CWRU] & final[bench.final<br/>datos de test, una vez por protocolo] --> res[(results/)]
        res --> mb[scripts/make_benchmark.py] --> bm[BENCHMARK.md]
    end
    api --> final
    stats[stats<br/>IC por unidad, veredictos] --> final
```

Los protocolos se guardan en git **antes** de cargar datos de test (`PROTOCOL.md`, hashes en `DECISIONS.md`);
`bench.final` se niega a ejecutarse si no.

## Hipótesis y límites

- **Misma máquina, misma condición, mismo sensor.** El p-valor solo controla las falsas alarmas si la línea base sana
  y las mediciones nuevas son intercambiables: misma máquina, condición de funcionamiento, sensor y montaje. La
  garantía es marginal (en promedio sobre ventanas y sobre el conjunto de calibración), no por máquina ni por hora.
- **Hacen falta datos sanos de esa máquina**: al menos 24 s para el detector por defecto y 8 s para un detector solo
  (`--detector rms`); con más, la alarma es más sensible.
- **No se recomienda usarlo entre máquinas**: calibrado con otros rodamientos, Paderborn dio falsas alarmas en el
  98,3 % de las mediciones sanas (límite inferior del IC 26,4 %: violación). La API avisa si la línea base es de otra
  máquina o condición.
- **Rango validado**: solo defectos de rodamientos de elementos rodantes (ni ejes, ni engranajes, ni fallos
  eléctricos); velocidad fija entre unos 900 y 2200 rpm; fs de 12 a 64 kHz; acelerómetros montados igual en la línea
  base y en la medición. Recolocar el sensor (colectores portátiles), cambiar de unidad o de sensibilidad, o los
  variadores de velocidad rompen la hipótesis "misma máquina, misma condición" y no se han probado. La saturación
  bloquea la identificación de la pieza, pero no la alarma. La velocidad dada con `--rpm` se afina con la vibración
  dentro de ±5 %; en motores de 2 polos puede engancharse a la frecuencia de red (50/60 Hz). Con ejes muy rápidos no
  se nombra la pieza (`envelope_range`).
- **`--rpm-nominal` es experimental**: estimar la velocidad a partir de la placa funcionó en CWRU pero falló a menudo
  en otros bancos (Ottawa: 44 de 60 grabaciones con un error mayor del 1 %). Sin ninguna velocidad hay alarma, pero no
  identificación.
- Ottawa: en 18 de 60 ficheros la velocidad registrada es dudosa; se excluyen de las métricas que dependen de la
  velocidad desde PROTOCOL_v7.
- **Es una herramienta de investigación.** No es apta para decisiones de seguridad ni otras decisiones críticas sin
  supervisión humana, y no está validada en equipos industriales.
- Detalles: [MODEL_CARD.md](../MODEL_CARD.md), [BENCHMARK_CARD.md](../BENCHMARK_CARD.md) y las
  [preguntas frecuentes](faq.md).

## Niveles de validación

| nivel | qué significa | estado |
|---|---|---|
| 1 · laboratorio, mismo banco | calibración y test en el mismo banco de laboratorio | **sí** (Ottawa; mejor veredicto "compatible con lo prometido") |
| 2 · bancos distintos | el mismo método en otros bancos (Paderborn, IMS) | **solo en parte**: demasiadas pocas máquinas sanas para un veredicto (potencia insuficiente); calibrar entre máquinas falla |
| 3 · equipos industriales | máquinas reales en planta | **pendiente de pilotos**: no demostrado |

**Con los bancos públicos actuales no se puede certificar el "cumple"**: con los intervalos por unidad de PROTOCOL_v9
harían falta del orden de 40 máquinas sanas, y el banco más grande tiene 15. El resultado es "compatible con lo
prometido": lo observado encaja con la tasa de falsas alarmas prometida, pero el intervalo no descarta que sea mayor.

## Drones: datos buscados

Los drones están en **solo auditoría** ([DATA_DRONES.md](../DATA_DRONES.md)): ninguno de los conjuntos públicos
revisados (UAV-FD, PADRE, DronePropB) basta para evaluar alarmas calibradas. Para retomarlo hacen falta:
- **≥ 10 vuelos sanos por vehículo** (y por condición);
- la **velocidad medida de cada motor**;
- vibración muestreada a **≥ 1 kHz**.

Los cargadores (`rotorscope.io.drones`) y el protocolo ([PROTOCOL_DRONES.md](../PROTOCOL_DRONES.md)) ya existen. Usa la
plantilla de issue "Aportar datos".

## Hoja de ruta

- **v0.2**: velocidad a partir de la corriente del motor; un banco con ≥ 10 máquinas sanas y grabaciones largas para
  medir bien el arranque en frío; pack de hélices para drones si aparecen datos adecuados.
- **Después, en este orden**: industria (equipos reales, nivel 3) → drones → electrónica y telecomunicaciones.

## Sobre el autor

Rotorscope lo diseña, ejecuta y mantiene **Julián Paniagua** ([@juliuspani](https://github.com/juliuspani)). Lo que
demuestra el proyecto, con la evidencia en este repositorio:

- **Procesado de señal para maquinaria**: análisis de envolvente, curtosis espectral, cinemática de rodamientos (BPFO,
  BPFI, BSF, FTF) y estimación de la velocidad del eje ([`src/rotorscope/`](../src/rotorscope)).
- **Estadística para decidir con incertidumbre**: predicción conformal, intervalos de confianza por unidad y una
  simulación de cobertura que llevó a sustituir un intervalo demasiado optimista ([PROTOCOL.md](../PROTOCOL.md),
  `results/v9_sim/`).
- **Ingeniería de software de investigación**: evaluación pre-registrada y reproducible, paquete tipado y con tests,
  CI, release y documentación ([REPRO.md](../REPRO.md), [DECISIONS.md](../DECISIONS.md)).
- **Honestidad científica**: se publican los resultados negativos y los modos de fallo, y las afirmaciones llegan
  hasta donde llegan los datos ([BENCHMARK.md](../BENCHMARK.md), [ISSUES.md](../ISSUES.md)).

Desarrollado con un asistente de programación con IA (Claude Code). Cada protocolo, umbral y decisión lo fijó o aprobó
el autor y queda registrado, con su fecha, en [DECISIONS.md](../DECISIONS.md).

**Abierto a puestos y colaboraciones** en monitorización de condición, procesado de señal y aprendizaje automático
aplicado, y a pilotos con equipos reales. Contacto a través de [GitHub](https://github.com/juliuspani).

## Contribuir, licencia, cita y documentación

- Contribuir: [CONTRIBUTING.md](../CONTRIBUTING.md) y [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md). Lo más valioso son
  los datos.
- Licencia: código [MIT](../LICENSE). Los datos no se redistribuyen, salvo un recorte de 2 ficheros de Ottawa
  (CC BY 4.0). Paderborn es CC BY-NC 4.0: sus resultados no pueden apoyar un uso comercial sin permiso de sus autores
  ([DATA.md](../DATA.md)).
- Cita: [CITATION.cff](../CITATION.cff).
- Documentación (mkdocs-material, en inglés): [docs/](index.md) — `uv sync --group docs && uv run mkdocs serve`.
