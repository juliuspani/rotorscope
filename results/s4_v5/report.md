# Rotorscope · Anexo S4_v5 — Paderborn con PROTOCOL_v5 (**NO independiente**)

Protocolo: `PROTOCOL.md` §S4_v5 (configuración PROTOCOL_v5), commit `e757e6fd952d95049bd53a651f8b575d3a3a95eb`. **No es una prueba independiente**: las reglas de v5 se motivaron al ver los resultados de S4 en estos mismos datos. Configuración: combinado de 3 detectores (RMS + Mahalanobis + envolvente SK), exclusión de 16 kHz ± 1 kHz en la banda de envolvente, velocidad medida en la identificación y variante leave-one-healthy-out (LOHO) de Paderborn-A: en cada pliegue, 1 sano de test, 2 de línea base y 3 de calibración (60 mediciones). Sigue siendo **modo entre máquinas**.

## LOHO (escenario A con un sano dejado fuera; 6 pliegues por condición)

#### N15_M07_F10 (1500 rpm · 0,7 Nm · 1000 N)

| método | p mín. ventana / medición | FPR ventana α=0,05 | FPR por medición (α=0,05) | detección artificial | detección real | AUROC p artificial | AUROC p real | AUROC score real |
|---|---|---|---|---|---|---|---|---|
| Rotorscope v5 (RMS + Mahalanobis + envolvente SK) | 0.0012 / 0.0492 | 0.182 [0.008, 0.419] | 0.317 [0.000, 0.667] | 0.853 [0.756, 0.937] | 0.985 [0.948, 1.000] | 0.794 [0.578, 0.978] | 0.838 [0.657, 1.000] | — |
| Bonferroni (RMS + Mahalanobis) | 0.0008 / 0.0328 | 0.189 [0.000, 0.443] | 0.317 [0.000, 0.667] | 0.313 [0.116, 0.540] | 0.573 [0.360, 0.776] | 0.503 [0.256, 0.748] | 0.652 [0.401, 0.882] | — |
| RMS relativo | 0.0004 / 0.0164 | 0.093 [0.000, 0.280] | 0.167 [0.000, 0.500] | 0.167 [0.000, 0.417] | 0.294 [0.079, 0.514] | 0.502 [0.250, 0.750] | 0.605 [0.340, 0.845] | 0.641 [0.359, 0.894] |
| Mahalanobis S1 | 0.0004 / 0.0164 | 0.137 [0.000, 0.411] | 0.167 [0.000, 0.500] | 0.303 [0.116, 0.519] | 0.602 [0.397, 0.792] | 0.574 [0.321, 0.802] | 0.753 [0.526, 0.932] | 0.778 [0.550, 0.955] |
| envolvente (banda por SK) | 0.0004 / 0.0164 | 0.106 [0.011, 0.272] | 0.183 [0.000, 0.517] | 0.744 [0.578, 0.878] | 0.843 [0.646, 0.985] | 0.840 [0.604, 0.986] | 0.829 [0.615, 0.998] | 0.881 [0.710, 1.000] |

FPR por medición del combinado en cada sano dejado fuera: K001 0.90, K002 1.00, K003 0.00, K004 0.00, K005 0.00, K006 0.00

#### N09_M07_F10 (900 rpm · 0,7 Nm · 1000 N)

| método | p mín. ventana / medición | FPR ventana α=0,05 | FPR por medición (α=0,05) | detección artificial | detección real | AUROC p artificial | AUROC p real | AUROC score real |
|---|---|---|---|---|---|---|---|---|
| Rotorscope v5 (RMS + Mahalanobis + envolvente SK) | 0.0013 / 0.0492 | 0.218 [0.008, 0.540] | 0.250 [0.000, 0.600] | 0.842 [0.702, 0.941] | 0.898 [0.739, 0.994] | 0.791 [0.607, 0.950] | 0.825 [0.624, 0.989] | — |
| Bonferroni (RMS + Mahalanobis) | 0.0008 / 0.0328 | 0.217 [0.004, 0.546] | 0.233 [0.000, 0.575] | 0.260 [0.157, 0.411] | 0.290 [0.178, 0.432] | 0.463 [0.250, 0.667] | 0.506 [0.285, 0.720] | — |
| RMS relativo | 0.0004 / 0.0164 | 0.049 [0.000, 0.111] | 0.067 [0.000, 0.208] | 0.083 [0.000, 0.250] | 0.071 [0.000, 0.214] | 0.436 [0.180, 0.698] | 0.412 [0.167, 0.684] | 0.395 [0.088, 0.729] |
| Mahalanobis S1 | 0.0004 / 0.0164 | 0.224 [0.000, 0.561] | 0.233 [0.000, 0.575] | 0.265 [0.169, 0.389] | 0.317 [0.202, 0.448] | 0.512 [0.295, 0.721] | 0.595 [0.347, 0.815] | 0.627 [0.295, 0.912] |
| envolvente (banda por SK) | 0.0004 / 0.0164 | 0.131 [0.012, 0.342] | 0.183 [0.000, 0.517] | 0.770 [0.569, 0.917] | 0.825 [0.629, 0.976] | 0.837 [0.609, 0.988] | 0.815 [0.603, 0.982] | 0.881 [0.708, 0.989] |

FPR por medición del combinado en cada sano dejado fuera: K001 0.00, K002 1.00, K003 0.00, K004 0.00, K005 0.00, K006 0.50

#### N15_M01_F10 (1500 rpm · 0,1 Nm · 1000 N)

| método | p mín. ventana / medición | FPR ventana α=0,05 | FPR por medición (α=0,05) | detección artificial | detección real | AUROC p artificial | AUROC p real | AUROC score real |
|---|---|---|---|---|---|---|---|---|
| Rotorscope v5 (RMS + Mahalanobis + envolvente SK) | 0.0012 / 0.0492 | 0.159 [0.010, 0.402] | 0.217 [0.000, 0.558] | 0.881 [0.840, 0.923] | 0.952 [0.891, 0.993] | 0.833 [0.659, 0.957] | 0.875 [0.699, 0.994] | — |
| Bonferroni (RMS + Mahalanobis) | 0.0008 / 0.0328 | 0.151 [0.008, 0.380] | 0.217 [0.000, 0.558] | 0.256 [0.062, 0.493] | 0.484 [0.283, 0.692] | 0.481 [0.245, 0.705] | 0.660 [0.431, 0.868] | — |
| RMS relativo | 0.0004 / 0.0164 | 0.051 [0.000, 0.114] | 0.033 [0.000, 0.109] | 0.167 [0.000, 0.417] | 0.345 [0.130, 0.571] | 0.511 [0.271, 0.752] | 0.639 [0.388, 0.855] | 0.653 [0.380, 0.896] |
| Mahalanobis S1 | 0.0004 / 0.0164 | 0.161 [0.000, 0.424] | 0.217 [0.000, 0.558] | 0.264 [0.090, 0.481] | 0.581 [0.366, 0.784] | 0.534 [0.285, 0.772] | 0.722 [0.481, 0.925] | 0.772 [0.547, 0.947] |
| envolvente (banda por SK) | 0.0004 / 0.0164 | 0.137 [0.012, 0.365] | 0.183 [0.000, 0.517] | 0.715 [0.528, 0.847] | 0.808 [0.621, 0.946] | 0.837 [0.613, 0.982] | 0.860 [0.644, 0.993] | 0.898 [0.721, 1.000] |

FPR por medición del combinado en cada sano dejado fuera: K001 0.00, K002 1.00, K003 0.00, K004 0.00, K005 0.00, K006 0.30

#### N15_M07_F04 (1500 rpm · 0,7 Nm · 400 N)

| método | p mín. ventana / medición | FPR ventana α=0,05 | FPR por medición (α=0,05) | detección artificial | detección real | AUROC p artificial | AUROC p real | AUROC score real |
|---|---|---|---|---|---|---|---|---|
| Rotorscope v5 (RMS + Mahalanobis + envolvente SK) | 0.0013 / 0.0492 | 0.170 [0.017, 0.384] | 0.175 [0.000, 0.508] | 0.831 [0.749, 0.907] | 0.952 [0.893, 0.995] | 0.841 [0.650, 0.963] | 0.898 [0.722, 0.997] | — |
| Bonferroni (RMS + Mahalanobis) | 0.0008 / 0.0328 | 0.178 [0.003, 0.409] | 0.175 [0.000, 0.508] | 0.330 [0.128, 0.565] | 0.592 [0.386, 0.791] | 0.529 [0.297, 0.745] | 0.722 [0.494, 0.911] | — |
| RMS relativo | 0.0004 / 0.0164 | 0.086 [0.000, 0.252] | 0.175 [0.000, 0.508] | 0.172 [0.000, 0.417] | 0.307 [0.090, 0.546] | 0.523 [0.276, 0.765] | 0.598 [0.347, 0.813] | 0.615 [0.307, 0.887] |
| Mahalanobis S1 | 0.0004 / 0.0164 | 0.141 [0.000, 0.403] | 0.175 [0.000, 0.508] | 0.332 [0.147, 0.553] | 0.668 [0.474, 0.843] | 0.581 [0.337, 0.802] | 0.788 [0.553, 0.951] | 0.827 [0.626, 0.970] |
| envolvente (banda por SK) | 0.0004 / 0.0164 | 0.120 [0.015, 0.305] | 0.183 [0.000, 0.517] | 0.691 [0.512, 0.829] | 0.792 [0.605, 0.942] | 0.832 [0.596, 0.978] | 0.817 [0.598, 0.986] | 0.857 [0.669, 0.995] |

FPR por medición del combinado en cada sano dejado fuera: K001 0.00, K002 1.00, K003 0.00, K004 0.00, K005 0.00, K006 0.05

## C con la configuración v5 (mismo rodamiento: validez por ventana)

| condición | método | FPR por ventana α=0,05 en sanos | violación |
|---|---|---|---|
| N15_M07_F10 | Rotorscope v5 (RMS + Mahalanobis + envolvente SK) | 0.044 [0.022, 0.070] | no |
| N15_M07_F10 | Bonferroni (RMS + Mahalanobis) | 0.048 [0.027, 0.075] | no |
| N15_M07_F10 | RMS relativo | 0.047 [0.022, 0.081] | no |
| N15_M07_F10 | Mahalanobis S1 | 0.052 [0.037, 0.068] | no |
| N15_M07_F10 | envolvente (banda por SK) | 0.040 [0.023, 0.061] | no |
| N09_M07_F10 | Rotorscope v5 (RMS + Mahalanobis + envolvente SK) | 0.049 [0.030, 0.069] | no |
| N09_M07_F10 | Bonferroni (RMS + Mahalanobis) | 0.058 [0.041, 0.080] | no |
| N09_M07_F10 | RMS relativo | 0.029 [0.007, 0.055] | no |
| N09_M07_F10 | Mahalanobis S1 | 0.067 [0.047, 0.091] | no |
| N09_M07_F10 | envolvente (banda por SK) | 0.057 [0.032, 0.088] | no |
| N15_M01_F10 | Rotorscope v5 (RMS + Mahalanobis + envolvente SK) | 0.089 [0.026, 0.173] | no |
| N15_M01_F10 | Bonferroni (RMS + Mahalanobis) | 0.060 [0.021, 0.135] | no |
| N15_M01_F10 | RMS relativo | 0.057 [0.012, 0.134] | no |
| N15_M01_F10 | Mahalanobis S1 | 0.072 [0.036, 0.142] | no |
| N15_M01_F10 | envolvente (banda por SK) | 0.107 [0.032, 0.241] | no |
| N15_M07_F04 | Rotorscope v5 (RMS + Mahalanobis + envolvente SK) | 0.085 [0.049, 0.133] | no |
| N15_M07_F04 | Bonferroni (RMS + Mahalanobis) | 0.091 [0.043, 0.153] | no |
| N15_M07_F04 | RMS relativo | 0.124 [0.044, 0.239] | no |
| N15_M07_F04 | Mahalanobis S1 | 0.098 [0.028, 0.236] | no |
| N15_M07_F04 | envolvente (banda por SK) | 0.093 [0.029, 0.212] | no |

## Identificación (velocidad medida, banda sin 16 kHz, regla C1 física 'any', z_min 25, m_min 5)

Medición dañada en alarma si el combinado alarma en ≥ 4 de los 6 pliegues LOHO.

| condición | grupo | n rodamientos | cobertura | precisión condicionada | abstenciones por motivo |
|---|---|---|---|---|---|
| N15_M07_F10 | real_single | 11 | 0.095 [0.000, 0.277] | 1.000 [1.000, 1.000] | {"weak_evidence": 199, "shaft_harmonic_overlap": 80} |
| N15_M07_F10 | artificial | 12 | 0.158 [0.000, 0.392] | 1.000 [1.000, 1.000] | {"no_alarm": 16, "weak_evidence": 202} |
| N15_M07_F10 | multiple | 3 | 0.000 [0.000, 0.000] | — | {"weak_evidence": 60, "shaft_harmonic_overlap": 40} |
| N09_M07_F10 | real_single | 11 | 0.000 [0.000, 0.000] | — | {"no_alarm": 25, "weak_evidence": 220, "shaft_harmonic_overlap": 80} |
| N09_M07_F10 | artificial | 12 | 0.000 [0.000, 0.000] | — | {"no_alarm": 21, "weak_evidence": 220} |
| N09_M07_F10 | multiple | 3 | 0.000 [0.000, 0.000] | — | {"weak_evidence": 60, "shaft_harmonic_overlap": 40} |
| N15_M01_F10 | real_single | 11 | 0.068 [0.000, 0.205] | 1.000 [1.000, 1.000] | {"no_alarm": 7, "weak_evidence": 205, "shaft_harmonic_overlap": 80} |
| N15_M01_F10 | artificial | 12 | 0.159 [0.000, 0.393] | 1.000 [1.000, 1.000] | {"weak_evidence": 201} |
| N15_M01_F10 | multiple | 3 | 0.000 [0.000, 0.000] | — | {"weak_evidence": 60, "shaft_harmonic_overlap": 40} |
| N15_M07_F04 | real_single | 11 | 0.000 [0.000, 0.000] | — | {"no_alarm": 12, "weak_evidence": 220, "shaft_harmonic_overlap": 80} |
| N15_M07_F04 | artificial | 12 | 0.163 [0.000, 0.404] | 1.000 [1.000, 1.000] | {"no_alarm": 14, "weak_evidence": 201} |
| N15_M07_F04 | multiple | 3 | 0.000 [0.000, 0.000] | — | {"weak_evidence": 60, "shaft_harmonic_overlap": 40} |

## ¿Cambia la conclusión de que el modo entre máquinas no es recomendable?

Se cumplen las condiciones fijadas en §S4_v5 en las 4 condiciones. Como el anexo no es independiente, esto **no** convierte el modo entre máquinas en recomendable: solo justifica una prueba independiente de la variante LOHO.

Detalle por medición y pliegue: `per_measurement.parquet`; por ventana (detectores base): `per_window.parquet`; identificación: `identification_rows.parquet`. Primario: Rotorscope v5 (RMS + Mahalanobis + envolvente SK).
