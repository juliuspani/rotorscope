# Recursos visuales (candidatos para el README)

Solo figuras reales generadas por scripts del repositorio. Desde el 2026-11-18 todas llevan los rótulos en lenguaje
sencillo (norma "Figuras" de CLAUDE.md); se rehicieron con `python -m rotorscope.bench.final --replot`, que no
reevalúa (los datos del run_id no cambian).

| Archivo | Script que la genera | run_id | Notas |
|---|---|---|---|
| `candidates/s1_envelope_outer_b6.png` | `python -m rotorscope.bench.final` (fig1) | S1 · commit 942e73e | Ottawa, rodamiento 6, "fallo"; geometría no verificada → solo armónicos de f_eje |
| `candidates/s2_envelope_bpfo_hit_b6.png` | `python -m rotorscope.bench.final --step s2` (fig_hit) | S2 · commit 9b3123d | Ottawa, rodamiento 6, "en desarrollo": BPFO 1–3× marcado con las dos geometrías candidatas; diagnóstico correcto |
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
