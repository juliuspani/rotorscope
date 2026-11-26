<h1 align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-dark.svg"><img src="assets/brand/banner-light.svg" alt="Rotorscope — Diagnóstico de maquinaria rotativa que conoce sus límites: alarmas calibradas con la historia sana de la propia máquina, evidencia física y abstención explícita." width="100%"></picture></h1>

[![CI](https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml/badge.svg)](https://github.com/juliuspani/rotorscope/actions/workflows/ci.yml)
[![Licencia: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](../LICENSE)
[![Python 3.11 | 3.12](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](../pyproject.toml)
[![Docs](https://github.com/juliuspani/rotorscope/actions/workflows/docs.yml/badge.svg)](index.md)

[English](../README.md) · [Documentación](index.md) · [Benchmark](../BENCHMARK.md) ·
[Ficha del modelo](../MODEL_CARD.md) · [Ficha del benchmark](../BENCHMARK_CARD.md)

<table>
<tr>
<td width="50%" align="center"><a href="assets/candidates/report_es.png"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/figures/grid/report-dark-es.png"><img src="assets/figures/grid/report-light-es.png" alt="Un informe HTML real: alarma SÍ y un «no lo sé» honesto sobre la pieza" width="100%"></picture></a><br><sub><b>¿Qué obtienes?</b></sub></td>
<td width="50%" align="center"><a href="assets/figures/ims_run_to_failure.png"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/figures/grid/ims-dark-es.png"><img src="assets/figures/grid/ims-light-es.png" alt="IMS hasta el fallo: el parecido a la máquina sana cae por debajo del límite 74,7 h antes del final" width="100%"></picture></a><br><sub><b>¿Avisa a tiempo?</b></sub></td>
</tr>
<tr>
<td width="50%" align="center"><a href="assets/figures/envelope_bpfo.png"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/figures/grid/envelope-dark-es.png"><img src="assets/figures/grid/envelope-light-es.png" alt="Espectro de envolvente de CWRU OR021 con los picos de la pista exterior (BPFO) marcados" width="100%"></picture></a><br><sub><b>¿Qué pieza falla?</b></sub></td>
<td width="50%" align="center"><a href="assets/figures/validity_fpr_vs_alpha.png"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/figures/grid/false_alarms-dark-es.png"><img src="assets/figures/grid/false_alarms-light-es.png" alt="Falsas alarmas prometidas frente a reales en 15 rodamientos sanos de Ottawa" width="100%"></picture></a><br><sub><b>¿Te puedes fiar de las alarmas?</b></sub></td>
</tr>
</table>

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
| **Calibración** | p-valor conformal por ventana frente a las ventanas sanas de la propia máquina: falsas alarmas ≤ α | la garantía es **marginal** (en promedio sobre ventanas, no por máquina ni por hora) y solo vale si las ventanas sanas de calibración y las nuevas son **intercambiables**: misma máquina, condición y sensor |
| **Evidencia** | solo nombra la avería si sus líneas (1×–3×) destacan en el espectro de la envolvente, con una geometría con fuente | nunca inventa geometrías: sin fuente, la identificación se abstiene |
| **Abstención** | "no lo sé" con el motivo (`shaft_harmonic_overlap`, `weak_evidence`, `rpm_missing`…) | fuera de los datos de desarrollo contesta pocas veces |
| **Historia propia** | no se entrena con otras máquinas | **necesita datos sanos de la misma máquina**: ≥ 24 s con el detector por defecto |

Las puntuaciones no son probabilidades, y el p-valor tampoco: mide cuánto se parece la medición a la máquina sana,
bajo las hipótesis de arriba.

## Quickstart (3 comandos)

```bash
git clone https://github.com/juliuspani/rotorscope.git && cd rotorscope && uv sync
uv run rotorscope fit-baseline examples/data/ottawa_H_1_0.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o base
uv run rotorscope diagnose examples/data/ottawa_I_1_2_2s.npy -b base --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json --html informe.html --lang es
```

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
independiente es el rodamiento (nunca la ventana); IC 95 % por unidad. **Los veredictos usan la regla vigente**
(cinco niveles: cumple / compatible con lo prometido / no cumple (sin significación) / violación / potencia
insuficiente; "cumple" exige ≥ 10 unidades sanas y límite superior del IC ≤ 2α). BENCHMARK.md conserva cada
veredicto original con su protocolo.

**Falsas alarmas en máquinas sanas (α = 5 % salvo que se indique)**

| banco y modo | unidades sanas | qué se cuenta | tasa de falsas alarmas [IC 95 %] | veredicto (regla vigente) |
|---|---|---|---|---|
| Ottawa, mismo rodamiento (Mahalanobis) | 15 | ventanas | 0,03 [0,01; 0,05] | cumple |
| Ottawa, rodamiento nuevo calibrado con los demás (combinado) | 15 | ventanas | 0,05 [0,00; 0,10] | cumple |
| Ottawa, rodamiento nuevo (combinado, por grabación, α = 10 %) | 15 | rodamientos | 0,07 [0,00; 0,32] | compatible con lo prometido |
| Ottawa, máquina nueva con 8 s sanos (un detector) | 15 | grabaciones | 0/15, IC [0,0; 21,8] % | compatible con lo prometido |
| Paderborn, mismo rodamiento y condición (combinado) | 6 | ventanas | 0,05–0,09 según condición | potencia insuficiente |
| IMS hasta el fallo, fase sana (combinado) | 8 | ventanas | 0,03 [0,03; 0,04] | potencia insuficiente |
| Paderborn, calibrado con *otros* rodamientos (combinado) | 3 | mediciones | 0,80–0,98 | **violación** |

**Detección e identificación**

| banco | resultado |
|---|---|
| Ottawa, mismo rodamiento | detecta el estado "fallo" en 15/15 rodamientos (Mahalanobis y RMS) |
| IMS, hasta el fallo | el combinado avisa en 3 de 4 rodamientos que fallan (79,0 h y 74,7 h antes del final en los dos claros; el tercero, 608,0 h antes, es ambiguo) y no avisa en el del ensayo 3 |
| Paderborn | el mejor detector fue la envolvente (banda por SK): AUROC 0,94 [0,80; 1,00] en daño real, con 0,00 falsas alarmas por medición |
| Identificación (Ottawa) | contesta en 0,33 [0,13; 0,53] de las averías y acierta en 0,60 [0,00; 0,91] de esas |

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/figures/risk_coverage.png"><img src="assets/figures/risk_coverage-light.png" alt="Riesgo-cobertura: decir «no lo sé» reduce las respuestas equivocadas (Ottawa, 15 rodamientos)" width="480"></picture></p>

*El espectro de envolvente usa CWRU, el conjunto de desarrollo; las figuras de la cuadrícula enlazan a su versión completa.*

## ¿Cuántos datos sanos necesita una máquina nueva?

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/figures/s9_healthy_data.png"><img src="assets/figures/s9_healthy_data-light.png" alt="Falsas alarmas frente a datos sanos de aprendizaje, Ottawa, Paderborn e IMS" width="900"></picture></p>

- **Detector por defecto (combinado)**: al menos **24 s** de señal sana de esa máquina y condición, solo para
  *poder* alarmar con α = 5 %. Ningún banco con ≥ 10 máquinas tenía tanto, así que aún no sabemos cuánto necesita
  para que sus falsas alarmas cumplan. En IMS (8 máquinas): 7,0 % [0,0; 21,1] con 4 h de aprendizaje y 0,6 %
  [0,0; 1,8] con 16 h, potencia insuficiente.
- **Un detector solo (`--detector rms`)**: al menos **8 s**. En Ottawa, 0 falsas alarmas en 15 máquinas: solo
  **compatible con lo prometido** (el IC exacto llega al 21,8 %). En IMS, RMS con 1 h de aprendizaje dio un 50,1 % de
  falsas alarmas (violación).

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

## Limitaciones y niveles de validación

- **Demostrados el nivel 1 (mismo banco) y el 2 (bancos distintos: Ottawa, Paderborn, IMS). El nivel 3 (equipos
  industriales reales) no.** Los bancos tienen fallos sembrados o acelerados y pocas máquinas (6–15 sanas por banco).
- **No se recomienda usarlo entre máquinas**: calibrado con otros rodamientos, Paderborn dio falsas alarmas en 0,98
  [0,93; 1,00] de las mediciones sanas. La API avisa si la línea base es de otra máquina o condición.
- **`--rpm-nominal` es experimental**: estimar la velocidad a partir de la de placa funcionó en CWRU pero falló a
  menudo en otros bancos (Ottawa: 44 de 60 grabaciones con error mayor del 1 %). Sin velocidad hay alarma, pero no
  identificación.
- Ottawa: en 18 de 60 ficheros la velocidad registrada es dudosa; desde PROTOCOL_v7 se excluyen de las métricas que
  usan la velocidad.
- Detalle: [MODEL_CARD.md](../MODEL_CARD.md) y las [preguntas frecuentes](faq.md).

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

## Contribuir, licencia, cita y documentación

- Contribuir: [CONTRIBUTING.md](../CONTRIBUTING.md) y [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md). Lo más valioso son
  los datos.
- Licencia: código [MIT](../LICENSE). Los datos no se redistribuyen, salvo un recorte de 2 ficheros de Ottawa
  (CC BY 4.0). Paderborn es CC BY-NC 4.0: sus resultados no pueden apoyar un uso comercial sin permiso de sus autores
  ([DATA.md](../DATA.md)).
- Cita: [CITATION.cff](../CITATION.cff).
- Documentación (mkdocs-material): [docs/](index.md) — `uv sync --group docs && uv run mkdocs serve`.
