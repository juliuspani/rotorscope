# Recursos visuales (candidatos para el README)

Solo figuras reales generadas por scripts del repositorio. Desde el 2026-11-18 todas llevan los rótulos en lenguaje
sencillo (norma "Figuras" de CLAUDE.md); se rehicieron con `python -m rotorscope.bench.final --replot`, que no
reevalúa (los datos del run_id no cambian).

| Archivo | Script que la genera | run_id | Notas |
|---|---|---|---|
| `candidates/s1_envelope_outer_b6.png` | `python -m rotorscope.bench.final` (fig1) | S1 · commit 942e73e | Ottawa, rodamiento 6, "fallo"; geometría no verificada → solo armónicos de f_eje |
| `candidates/s2_envelope_bpfo_hit_b6.png` | `python -m rotorscope.bench.final --step s2` (fig_hit) | S2 · commit 9b3123d | Ottawa, rodamiento 6, "en desarrollo": BPFO 1–3× marcado con las dos geometrías candidatas; diagnóstico correcto |
| `candidates/v9_ci_coverage.png` | `scripts/sim_ci_coverage.py` (--replot) | v9_sim · commit ddfd578 | cobertura real de los IC al 95 % (peor de 24 escenarios simulados) frente al nº de máquinas: bootstrap v8, intervalo t y v9 |
| `candidates/s2_risk_coverage.png` | `python -m rotorscope.bench.final --step s2` | S2 · commit 9b3123d | Curva riesgo-cobertura, análisis principal (n = 15 rodamientos) |
| `candidates/s1_fpr_vs_alpha.png` | `python -m rotorscope.bench.final` (fig3; `--replot` la rehace desde metrics.json) | S1 · commit 942e73e | Validez FPR frente a α, escenarios I y II |
| `candidates/s3_recording_alarm.png` | `python -m rotorscope.bench.final --step s3` (fig_recording_alarm; `--replot` la rehace desde metrics.json) | S3 · commit e7550a6 | Alarma por grabación calibrada (C3), escenario II, n = 15: falsas alarmas y detección por método |
| `candidates/s3_auroc.png` | `python -m rotorscope.bench.final --step s3` (fig_auroc) | S3 · commit e7550a6 | AUROC 'fallo' sobre p-valores por método, escenarios I y II |
| `candidates/s4_validity_ABC.png` | `python -m rotorscope.bench.final --step s4` (fig_validity_ABC; `--replot` la rehace desde metrics.json) | S4 · commit 1f2eadd | Paderborn: falsas alarmas por ventana del combinado en A, B y C; muestra que la calibración vale en el mismo rodamiento (C) y falla entre rodamientos/condiciones |
| `candidates/s4_detection_A.png` | `python -m rotorscope.bench.final --step s4` (fig_detection_A) | S4 · commit 1f2eadd | Paderborn A, 1500 rpm: detección por medición, daño artificial y real. Leer junto al FPR: el combinado alarma también en ~98 % de las mediciones sanas |
| `candidates/s5_timeline.png` | `python -m rotorscope.bench.final --step s5` (fig_timeline; `--replot` la rehace desde metrics.json y per_snapshot.parquet) | S5 · commit 4dbe1e1 | IMS: score y p-valor del combinado v5 en el tiempo hasta el final del ensayo, 4 rodamientos que fallan, con eventos de alarma (recurso "score en el tiempo hasta el fallo" del plan) |
| `candidates/s5_lead_time.png` | `python -m rotorscope.bench.final --step s5` (fig_lead_time) | S5 · commit 4dbe1e1 | IMS: antelación del primer evento por método; leer con todos los eventos de `results/s5/report.md` |
| `candidates/report.png` | `rotorscope report diagnosis.json -o report.html` (pasos de `examples/quickstart.md`) + captura con Edge sin interfaz (`msedge --headless=new --window-size=1000,3080 --screenshot`) | Paso 6 · quickstart en entorno limpio, 2026-11-19 | Informe HTML real (inglés): Ottawa rodamiento 1, línea base `H_1_0`, medición `I_1_2`, detector RMS → alarma SÍ, "no lo sé" (líneas de defecto sobre armónicos del eje) |
| `candidates/report_es.png` | igual, con `--lang es` | Paso 6 · quickstart en entorno limpio, 2026-11-19 | El mismo informe en español |
| `candidates/s7_speed_error.png` | `python -m rotorscope.bench.final --step s7` (fig_speed_error; `--step s7 --replot` la rehace desde speed_rows.parquet) | S7 · commit e9a1708 | Error de la velocidad estimada a partir de la nominal (±5 %) frente a la conocida, por banco: bien en CWRU (desarrollo), mal en Ottawa y regular en Paderborn |
| `candidates/s9_false_alarms.png` | `python -m rotorscope.bench.final --step s9` (fig_false_alarms; `--step s9 --replot` la rehace desde metrics.json) | S9 · commit 6042956 | ¿Cuántos datos sanos necesita una máquina nueva? Falsas alarmas reales frente a datos sanos de aprendizaje, por banco, con lo prometido (α = 5 %) y los puntos no alcanzables |
| `candidates/s9_detection.png` | igual (fig_detection) | S9 · commit 6042956 | Detección con 8 s sanos en Ottawa y antelación del aviso mantenido en IMS frente a horas de aprendizaje |

## Identidad final (Paso 11, cerrada el 2026-11-26) y README v1

Elección de Julián: anillo b + acabado "ranura mecanizada" + Space Grotesk. Reglas, paleta y usos en `brand/BRAND.md`.

| Archivo | Script que la genera | run_id | Notas |
|---|---|---|---|
| `brand/symbol-{dark,light}.svg`, `brand/symbol-plain-{dark,light}.svg`, `brand/symbol-small-{dark,light}.svg` | `scripts/make_brand.py` | — | símbolo final con ranura (≥ 96 px), liso (48–95 px) y small (16–32 px) |
| `brand/wordmark-{dark,light}.svg`, `brand/logo-{dark,light}.svg`, `brand/logo-plain-{dark,light}.svg` | `scripts/make_brand.py` | — | wordmark con chaveta óptica; logo con las reglas de alineación, separación (2k) y margen (2k) |
| `brand/favicon.svg`, `brand/favicon-{16,32}.png`, `brand/favicon.ico`, `brand/apple-touch-icon.png` | `scripts/make_brand.py` | — | versión small; el .svg cambia de color con el tema |
| `brand/lockup-rules.svg` | `scripts/make_brand.py` | — | diagrama de las tres reglas del logo (BRAND.md) |
| `brand/banner-{dark,light}.svg`, `brand/social-preview.png` | `scripts/make_brand_art.py` | CWRU (desarrollo) + recorte de Ottawa | regenerados con el logo final |
| `brand/review/final-check.png` | `scripts/check_brand.py` | — | chaveta ×4, 512/128/48/32 px y logo a 24/32 px de altura x, oscuro y claro |

## Hoja de ensayo (Paso 12, estilo final aprobado por Julián el 2026-11-26)

Estilo de `src/rotorscope/sheet.py`: hoja grafito plana (la misma en los dos temas de GitHub), una sola rejilla muy
tenue, rotulación ISO 3098 (osifont, LGPL-3 con excepción de fuente) y datos en IBM Plex Mono (OFL), leyendas en una
línea sin caja, chaveta del logo a escala en las letras de vista y los títulos de sección del informe. Una sola
versión de cada figura (se borraron las `*-light.png` y la cuadrícula `figures/grid/`).

| Archivo | Script que la genera | run_id | Notas |
|---|---|---|---|
| `figures/hoja-ensayo-{en,es}.{svg,png}` | `scripts/make_sheet.py` (`uv run --group brand`) | ejemplo 01; S5 · 4dbe1e1; dev (CWRU OR021); S3 · e7550a6 | lámina del README: vistas A–D, una línea de datos por vista y cajetín con logo a trazados; el PNG se rasteriza del SVG |
| `figures/vista-{b,c,d}-{en,es}.{svg,png}` | `scripts/make_sheet.py` | S5 · 4dbe1e1; dev · CWRU OR021 0 HP; S3 · e7550a6 | las vistas B, C y D sueltas (láminas 1B–1D); C y D sustituyen a `envelope_bpfo` y `validity_fpr_vs_alpha` en la documentación |
| `figures/{risk_coverage,s9_healthy_data,ims_run_to_failure}-{en,es}.png` | `scripts/make_figures.py` (`uv run --group brand`) | S2 · 9b3123d; S9 · 6042956; S5 · 4dbe1e1 | láminas E, F y G: cada figura dentro de la hoja (marco, letra con chaveta, cajetín con logo), en inglés (README, documentación) y español (README.es) |
| `results/*/fig_*.png`, `candidates/*.png` | `bench.final --replot`, `--step s7 --replot`, `--step s9 --replot`, `bench.dev --replot` | los de cada paso | estilo de hoja; metrics.json y report.md sin cambios (comprobado por `--replot`) |
| `demo/report_en.png`, `candidates/report.png`, `candidates/report_es.png` | Edge sin interfaz sobre el informe del ejemplo 01 (`render_html`) | ejemplo 01 | informe con el estilo de hoja (pantalla) |
| `review/informe-pantalla.png`, `review/informe-impresion.png` | Edge sin interfaz (captura y `--print-to-pdf`) | ejemplo 01 | informe en pantalla (grafito) e impresión (blanco y negro, 4 páginas) |
| `review/readme{,-es}-{390,1012}-{dark,light}.png` | `gh api markdown` + CSS parecido al de GitHub + Edge sin interfaz | — | el README con la lámina a 390 px (2×) y 1012 px en los dos temas |

## Identidad visual (Paso 11, segunda versión: "keyphasor") y figuras finales

Paleta de `src/rotorscope/palette.py`: grafito frío (#111418, #1B2026, #3A424C, #E8EBEF, #9AA3AD) y ámbar #F2A900 como
único color de marca; alarma #E5484D; "no lo sé" #9AA3AD. Versión clara con contraste AA comprobado
(`tests/test_palette.py`): ámbar #B07800, alarma #D13438, texto secundario #5B6470. Regla de color: ámbar =
marcadores de la marca y frecuencias de fallo; rojo = alarma; gris = abstención. La identidad cian anterior se borró.

| Archivo | Script que la genera | run_id | Notas |
|---|---|---|---|
| `brand/symbol-{a,b,c}-{dark,light}.svg`, `brand/symbol-small-{dark,light}.svg` | `scripts/make_brand.py` | — | anillo + muesca ámbar a la 1 en punto; 3 variantes (pendiente de elección) y versión small (rejilla de 16) |
| `brand/wordmark-{geist,inter-tight,space-grotesk}-{dark,light}.svg` | `scripts/make_brand.py` | — | peso 500, a trazados, "o" construidas, muesca en la última; fuentes OFL en `brand/fonts/` |
| `brand/banner-{dark,light}.svg`, `brand/social-preview.png` | `scripts/make_brand_art.py` | CWRU (desarrollo) + recorte de Ottawa de `examples/data` | espectros de envolvente reales; picos de avería en ámbar |
| `brand/preview.png` | `scripts/make_brand_art.py` | — | hoja para elegir variante y fuente, en fondo oscuro y claro |
| `brand/preview-acabados.png` | `scripts/make_brand_art.py --finishes` (geometría: `make_brand.finish_symbol`) | — | elección de Julián: variante b + Space Grotesk. 3 acabados del anillo b (ranura, chaflán, doble filo) a 512/128/48 px, anillo liso a 32 px, recorte ×4 de la muesca y wordmark; oscuro y claro |
| `figures/*.png` (oscuras) y `figures/*-light.png` (claras; borradas en el Paso 12) | `scripts/make_figures.py` | S2, S3, S5, S9 y dev (como abajo) | mismas figuras, paleta nueva |
| `candidates/*.png` | copias de `results/*/fig_*.png` tras `bench.final --replot`, `--step s7 --replot`, `--step s9 --replot` y `bench.dev --replot` | los de cada paso (abajo) | paleta nueva; metrics.json y report.md sin cambios (comprobado por el replot) |
| `candidates/report.png`, `candidates/report_es.png`, `demo/*` | `scripts/make_demo.py --report` / Edge sin interfaz sobre el ejemplo 01 | ejemplo 01 | informe y demo con la paleta nueva |

## Paso 11, primera versión (descartada; los ficheros de marca cian ya no existen)

Estilo oscuro, acento único `#22D3EE`. Las figuras finales solo dibujan datos de `results/` (no reevalúan); el
espectro de envolvente se calcula con la API sobre el fichero de desarrollo de CWRU que ya usa `results/dev`.

| Archivo | Script que la genera | run_id | Notas |
|---|---|---|---|
| `brand/logo-light.svg`, `brand/logo-dark.svg`, `brand/mark-light.svg`, `brand/mark-dark.svg` | `scripts/make_brand.py` | — | rotor de 3 palas + onda amortiguada; versiones para fondo claro y oscuro; `brand/preview.png` = vista previa (captura de Edge sin interfaz) |
| `figures/envelope_bpfo.png` | `scripts/make_figures.py` (envelope) | dev · CWRU OR021 0 HP (como `results/dev/dev_envelope_or021.png`) | espectro de envolvente con BPFO 1–3× y el pico encontrado en ±2 % |
| `figures/validity_fpr_vs_alpha.png` | `scripts/make_figures.py` (validity) | S3 · commit e7550a6 | Ottawa-I, n = 15: FPR por ventana frente a α (Mahalanobis y RMS) |
| `figures/risk_coverage.png` | `scripts/make_figures.py` (risk_coverage) | S2 · commit 9b3123d | curva riesgo-cobertura, regla de Rotorscope y contestar siempre |
| `figures/ims_run_to_failure.png` | `scripts/make_figures.py` (ims) | S5 · commit 4dbe1e1 | p-valor del combinado por snapshot, 4 rodamientos que fallan, con avisos |
| `figures/s9_healthy_data.png` | `scripts/make_figures.py` (s9) | S9 · commit 6042956 | FPR por decisión frente a datos sanos de aprendizaje, combinado y RMS |
| `demo/demo.gif`, `demo/demo.png`, `demo/demo.cast` | `scripts/make_demo.py` | ejemplo 01 (recorte de Ottawa) | salida real de `fit-baseline` y `diagnose` con sus tiempos (asciicast v2), dibujada con Pillow: no había asciinema/agg/VHS |
| `demo/report_en.png` | `scripts/make_demo.py --report <navegador>` | ejemplo 01 | captura del informe HTML real (Edge sin interfaz, 1000 × 1500) |
