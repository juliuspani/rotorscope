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

