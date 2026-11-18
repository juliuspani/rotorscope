# Rotorscope · S3 — Referencias, score revisado, alarma calibrada, severidad y source-only (Ottawa)

Protocolo: `PROTOCOL.md` v3 (§S3), commit `e7550a648d18dcb7159a8ea2a1829cf030de1c52`. IC 95 %: bootstrap por rodamiento (2000 réplicas, semilla 20261118) o Clopper-Pearson para proporciones de rodamientos.

## Veredicto: **GO**

- C3: FPR por unidad = 1/15 [0.002, 0.319], p mínima alcanzable = 0.067 (α_rec = 0.1)
- ΔAUROC sobre p-valores (combinado − RMS), II, 'fallo' = -0.002 [-0.007, 0.000]
- C3: detección de 'fallo' combinado 15/15 frente a RMS 13/15

## Detección

### Análisis principal (rodamientos 1–10 y 16–20)

**Detección · intra-unidad (escenario I)** · n = 15 rodamientos · alarma de grabación: ≥ 3 de 30 ventanas con p < 0,05

| método | p mínima (ventana) | FPR ventana α=0,05 | FPR ventana α=0,10 | FPR por unidad | detección 'en desarrollo' | detección 'fallo' | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) | ΔAUROC p (combinado − método) | McNemar 'fallo' (b/c, p) |
|---|---|---|---|---|---|---|---|---|---|---|
| Mahalanobis S1 | 0.0476 | 0.027 [0.009, 0.047] | 0.051 [0.022, 0.080] | 1/15 = 0.07 [0.00, 0.32] | 15/15 = 1.00 [0.78, 1.00] | 15/15 = 1.00 [0.78, 1.00] | 0.986 [0.977, 0.995] | 0.999 [0.998, 1.000] | -0.016 [-0.029, -0.006] | 0/15, 0.000 |
| RMS relativo | 0.0476 | 0.033 [0.011, 0.058] | 0.060 [0.031, 0.096] | 2/15 = 0.13 [0.02, 0.40] | 15/15 = 1.00 [0.78, 1.00] | 15/15 = 1.00 [0.78, 1.00] | 0.983 [0.971, 0.994] | 1.000 [1.000, 1.000] | -0.013 [-0.023, -0.004] | 0/15, 0.000 |
| Bonferroni (RMS + Mahalanobis) | 0.0952 | no alcanzable | 0.060 [0.033, 0.087] | 0/15 = 0.00 [0.00, 0.22] | 0/15 = 0.00 [0.00, 0.22] | 0/15 = 0.00 [0.00, 0.22] | 0.970 [0.957, 0.983] | 0.970 [0.957, 0.983] | — | — |
| curtosis | 0.0476 | 0.027 [0.009, 0.044] | 0.100 [0.067, 0.131] | 1/15 = 0.07 [0.00, 0.32] | 12/15 = 0.80 [0.52, 0.96] | 12/15 = 0.80 [0.52, 0.96] | 0.889 [0.794, 0.969] | 0.897 [0.793, 0.980] | 0.081 [-0.005, 0.184] | 0/12, 0.000 |
| envolvente (banda por SK) | 0.0476 | 0.051 [0.031, 0.073] | 0.102 [0.078, 0.129] | 2/15 = 0.13 [0.02, 0.40] | 10/15 = 0.67 [0.38, 0.88] | 9/15 = 0.60 [0.32, 0.84] | 0.652 [0.460, 0.826] | 0.661 [0.462, 0.840] | 0.318 [0.145, 0.512] | 0/9, 0.004 |
| envolvente (banda fija) | 0.0476 | 0.024 [0.004, 0.047] | 0.073 [0.047, 0.102] | 2/15 = 0.13 [0.02, 0.40] | 8/15 = 0.53 [0.27, 0.79] | 9/15 = 0.60 [0.32, 0.84] | 0.738 [0.544, 0.909] | 0.744 [0.549, 0.919] | 0.232 [0.052, 0.435] | 0/9, 0.004 |
| XGBoost source-only | 0.0476 | 0.031 [0.011, 0.051] | 0.062 [0.033, 0.093] | 2/15 = 0.13 [0.02, 0.40] | 8/15 = 0.53 [0.27, 0.79] | 6/15 = 0.40 [0.16, 0.68] | 0.652 [0.477, 0.812] | 0.657 [0.484, 0.819] | 0.318 [0.156, 0.493] | 0/6, 0.031 |

AUROC (p-valor): score = −log10 p conformal, la MISMA calibración para todos (principal; se satura en la p mínima). AUROC (score): score bruto (secundario; el combinado no tiene score bruto). ΔAUROC p positivo: el combinado es mejor. McNemar: b = el combinado alarma y el otro no; c = al revés.

**Severidad ordinal · intra-unidad (escenario I)** (proporción de rodamientos con mediana sano < en desarrollo < fallo; NO es una severidad calibrada)

| método | sobre el p-valor (principal) | sobre el score |
|---|---|---|
| Mahalanobis S1 | 1/15 = 0.07 [0.00, 0.32] | 10/15 = 0.67 [0.38, 0.88] |
| RMS relativo | 0/15 = 0.00 [0.00, 0.22] | 8/15 = 0.53 [0.27, 0.79] |
| Bonferroni (RMS + Mahalanobis) | 0/15 = 0.00 [0.00, 0.22] | 0/15 = 0.00 [0.00, 0.22] |
| curtosis | 2/15 = 0.13 [0.02, 0.40] | 7/15 = 0.47 [0.21, 0.73] |
| envolvente (banda por SK) | 1/15 = 0.07 [0.00, 0.32] | 4/15 = 0.27 [0.08, 0.55] |
| envolvente (banda fija) | 1/15 = 0.07 [0.00, 0.32] | 3/15 = 0.20 [0.04, 0.48] |
| XGBoost source-only | 1/15 = 0.07 [0.00, 0.32] | 2/15 = 0.13 [0.02, 0.40] |

**Detección · entre unidades (escenario II)** · n = 15 rodamientos · alarma de grabación: calibrada por grabación (C3, α_rec = 0,10)

| método | p mínima (ventana) | FPR ventana α=0,05 | FPR ventana α=0,10 | FPR por unidad | detección 'en desarrollo' | detección 'fallo' | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) | ΔAUROC p (combinado − método) | McNemar 'fallo' (b/c, p) |
|---|---|---|---|---|---|---|---|---|---|---|
| Mahalanobis S1 | 0.0014 | 0.044 [0.000, 0.107] | 0.087 [0.018, 0.171] | 1/15 = 0.07 [0.00, 0.32] | 7/15 = 0.47 [0.21, 0.73] | 7/15 = 0.47 [0.21, 0.73] | 0.924 [0.835, 0.991] | 0.924 [0.834, 0.992] | 0.074 [0.009, 0.162] | 8/0, 0.008 |
| RMS relativo | 0.0014 | 0.062 [0.000, 0.182] | 0.076 [0.000, 0.209] | 1/15 = 0.07 [0.00, 0.32] | 13/15 = 0.87 [0.60, 0.98] | 13/15 = 0.87 [0.60, 0.98] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | -0.002 [-0.007, 0.000] | 2/0, 0.500 |
| Bonferroni (RMS + Mahalanobis) | 0.0029 | 0.047 [0.002, 0.096] | 0.107 [0.002, 0.244] | 1/15 = 0.07 [0.00, 0.32] | 13/15 = 0.87 [0.60, 0.98] | 15/15 = 1.00 [0.78, 1.00] | 0.998 [0.993, 1.000] | 0.998 [0.993, 1.000] | — | — |
| curtosis | 0.0014 | 0.053 [0.000, 0.153] | 0.071 [0.007, 0.187] | 1/15 = 0.07 [0.00, 0.32] | 8/15 = 0.53 [0.27, 0.79] | 6/15 = 0.40 [0.16, 0.68] | 0.897 [0.794, 0.980] | 0.897 [0.793, 0.980] | 0.101 [0.019, 0.201] | 9/0, 0.004 |
| envolvente (banda por SK) | 0.0014 | 0.033 [0.002, 0.069] | 0.073 [0.007, 0.167] | 0/15 = 0.00 [0.00, 0.22] | 7/15 = 0.47 [0.21, 0.73] | 5/15 = 0.33 [0.12, 0.62] | 0.761 [0.583, 0.916] | 0.761 [0.584, 0.916] | 0.237 [0.081, 0.416] | 10/0, 0.002 |
| envolvente (banda fija) | 0.0014 | 0.073 [0.004, 0.169] | 0.124 [0.013, 0.278] | 1/15 = 0.07 [0.00, 0.32] | 2/15 = 0.13 [0.02, 0.40] | 2/15 = 0.13 [0.02, 0.40] | 0.743 [0.549, 0.919] | 0.744 [0.549, 0.919] | 0.254 [0.080, 0.449] | 13/0, 0.000 |
| XGBoost source-only | 0.0014 | 0.067 [0.016, 0.129] | 0.113 [0.033, 0.222] | 1/15 = 0.07 [0.00, 0.32] | 4/15 = 0.27 [0.08, 0.55] | 5/15 = 0.33 [0.12, 0.62] | 0.655 [0.480, 0.818] | 0.657 [0.484, 0.819] | 0.343 [0.180, 0.517] | 10/0, 0.002 |

AUROC (p-valor): score = −log10 p conformal, la MISMA calibración para todos (principal; se satura en la p mínima). AUROC (score): score bruto (secundario; el combinado no tiene score bruto). ΔAUROC p positivo: el combinado es mejor. McNemar: b = el combinado alarma y el otro no; c = al revés.

C3: cada rodamiento se calibra con las grabaciones sanas completas de los otros 14 → p mínima alcanzable por grabación = 0.067.

**Severidad ordinal · entre unidades (escenario II)** (proporción de rodamientos con mediana sano < en desarrollo < fallo; NO es una severidad calibrada)

| método | sobre el p-valor (principal) | sobre el score |
|---|---|---|
| Mahalanobis S1 | 5/15 = 0.33 [0.12, 0.62] | 5/15 = 0.33 [0.12, 0.62] |
| RMS relativo | 1/15 = 0.07 [0.00, 0.32] | 8/15 = 0.53 [0.27, 0.79] |
| Bonferroni (RMS + Mahalanobis) | 2/15 = 0.13 [0.02, 0.40] | 2/15 = 0.13 [0.02, 0.40] |
| curtosis | 6/15 = 0.40 [0.16, 0.68] | 7/15 = 0.47 [0.21, 0.73] |
| envolvente (banda por SK) | 5/15 = 0.33 [0.12, 0.62] | 5/15 = 0.33 [0.12, 0.62] |
| envolvente (banda fija) | 3/15 = 0.20 [0.04, 0.48] | 3/15 = 0.20 [0.04, 0.48] |
| XGBoost source-only | 2/15 = 0.13 [0.02, 0.40] | 2/15 = 0.13 [0.02, 0.40] |

### Confundidos: bola 11–15 (sano a 400 N, fallo a 0 N), aparte

**Detección · intra-unidad (escenario I)** · n = 5 rodamientos · alarma de grabación: ≥ 3 de 30 ventanas con p < 0,05

| método | p mínima (ventana) | FPR ventana α=0,05 | FPR ventana α=0,10 | FPR por unidad | detección 'en desarrollo' | detección 'fallo' | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) | ΔAUROC p (combinado − método) | McNemar 'fallo' (b/c, p) |
|---|---|---|---|---|---|---|---|---|---|---|
| Mahalanobis S1 | 0.0476 | 0.060 [0.000, 0.153] | 0.113 [0.033, 0.213] | 1/5 = 0.20 [0.01, 0.72] | 5/5 = 1.00 [0.48, 1.00] | 5/5 = 1.00 [0.48, 1.00] | 0.970 [0.923, 1.000] | 0.990 [0.971, 1.000] | -0.010 [-0.023, 0.000] | 0/5, 0.062 |
| RMS relativo | 0.0476 | 0.020 [0.000, 0.047] | 0.093 [0.060, 0.133] | 0/5 = 0.00 [0.00, 0.52] | 5/5 = 1.00 [0.48, 1.00] | 5/5 = 1.00 [0.48, 1.00] | 0.990 [0.977, 1.000] | 1.000 [1.000, 1.000] | -0.030 [-0.077, 0.000] | 0/5, 0.062 |
| Bonferroni (RMS + Mahalanobis) | 0.0952 | no alcanzable | 0.080 [0.013, 0.160] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0.960 [0.920, 0.993] | 0.960 [0.920, 0.993] | — | — |
| curtosis | 0.0476 | 0.027 [0.007, 0.047] | 0.073 [0.020, 0.153] | 0/5 = 0.00 [0.00, 0.52] | 4/5 = 0.80 [0.28, 0.99] | 3/5 = 0.60 [0.15, 0.95] | 0.587 [0.265, 0.910] | 0.585 [0.257, 0.913] | 0.373 [0.047, 0.699] | 0/3, 0.250 |
| envolvente (banda por SK) | 0.0476 | 0.053 [0.007, 0.127] | 0.100 [0.020, 0.200] | 1/5 = 0.20 [0.01, 0.72] | 2/5 = 0.40 [0.05, 0.85] | 2/5 = 0.40 [0.05, 0.85] | 0.443 [0.083, 0.794] | 0.439 [0.072, 0.794] | 0.517 [0.158, 0.880] | 0/2, 0.500 |
| envolvente (banda fija) | 0.0476 | 0.020 [0.000, 0.060] | 0.127 [0.027, 0.253] | 1/5 = 0.20 [0.01, 0.72] | 4/5 = 0.80 [0.28, 0.99] | 4/5 = 0.80 [0.28, 0.99] | 0.718 [0.399, 0.913] | 0.721 [0.390, 0.922] | 0.242 [0.031, 0.564] | 0/4, 0.125 |
| XGBoost source-only | 0.0476 | 0.013 [0.000, 0.027] | 0.013 [0.000, 0.027] | 0/5 = 0.00 [0.00, 0.52] | 2/5 = 0.40 [0.05, 0.85] | 2/5 = 0.40 [0.05, 0.85] | 0.602 [0.442, 0.763] | 0.598 [0.431, 0.766] | 0.358 [0.192, 0.514] | 0/2, 0.500 |

AUROC (p-valor): score = −log10 p conformal, la MISMA calibración para todos (principal; se satura en la p mínima). AUROC (score): score bruto (secundario; el combinado no tiene score bruto). ΔAUROC p positivo: el combinado es mejor. McNemar: b = el combinado alarma y el otro no; c = al revés.

**Severidad ordinal · intra-unidad (escenario I)** (proporción de rodamientos con mediana sano < en desarrollo < fallo; NO es una severidad calibrada)

| método | sobre el p-valor (principal) | sobre el score |
|---|---|---|
| Mahalanobis S1 | 1/5 = 0.20 [0.01, 0.72] | 3/5 = 0.60 [0.15, 0.95] |
| RMS relativo | 0/5 = 0.00 [0.00, 0.52] | 4/5 = 0.80 [0.28, 0.99] |
| Bonferroni (RMS + Mahalanobis) | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] |
| curtosis | 0/5 = 0.00 [0.00, 0.52] | 1/5 = 0.20 [0.01, 0.72] |
| envolvente (banda por SK) | 0/5 = 0.00 [0.00, 0.52] | 1/5 = 0.20 [0.01, 0.72] |
| envolvente (banda fija) | 2/5 = 0.40 [0.05, 0.85] | 3/5 = 0.60 [0.15, 0.95] |
| XGBoost source-only | 1/5 = 0.20 [0.01, 0.72] | 1/5 = 0.20 [0.01, 0.72] |

**Detección · entre unidades (escenario II)** · n = 5 rodamientos · alarma de grabación: calibrada por grabación (C3, α_rec = 0,10)

| método | p mínima (ventana) | FPR ventana α=0,05 | FPR ventana α=0,10 | FPR por unidad | detección 'en desarrollo' | detección 'fallo' | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) | ΔAUROC p (combinado − método) | McNemar 'fallo' (b/c, p) |
|---|---|---|---|---|---|---|---|---|---|---|
| Mahalanobis S1 | 0.0050 | 0.040 [0.007, 0.087] | 0.233 [0.027, 0.593] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0.541 [0.245, 0.794] | 0.549 [0.245, 0.804] | 0.172 [-0.217, 0.601] | 0/0, 1.000 |
| RMS relativo | 0.0050 | 0.200 [0.000, 0.600] | 0.200 [0.000, 0.600] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0.723 [0.523, 0.923] | 1.000 [1.000, 1.000] | -0.010 [-0.040, 0.010] | 0/0, 1.000 |
| Bonferroni (RMS + Mahalanobis) | 0.0100 | 0.227 [0.000, 0.627] | 0.233 [0.007, 0.627] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0.713 [0.500, 0.927] | 0.713 [0.500, 0.927] | — | — |
| curtosis | 0.0050 | 0.060 [0.000, 0.167] | 0.113 [0.000, 0.327] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0.586 [0.259, 0.913] | 0.585 [0.257, 0.913] | 0.127 [-0.173, 0.428] | 0/0, 1.000 |
| envolvente (banda por SK) | 0.0050 | 0.187 [0.000, 0.547] | 0.213 [0.000, 0.613] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0.548 [0.223, 0.873] | 0.548 [0.223, 0.873] | 0.165 [-0.082, 0.397] | 0/0, 1.000 |
| envolvente (banda fija) | 0.0050 | 0.167 [0.000, 0.460] | 0.207 [0.000, 0.540] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0.721 [0.390, 0.922] | 0.721 [0.390, 0.922] | -0.008 [-0.267, 0.252] | 0/0, 1.000 |
| XGBoost source-only | 0.0050 | 0.113 [0.000, 0.340] | 0.133 [0.000, 0.400] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0/5 = 0.00 [0.00, 0.52] | 0.600 [0.434, 0.769] | 0.598 [0.431, 0.766] | 0.113 [-0.092, 0.356] | 0/0, 1.000 |

AUROC (p-valor): score = −log10 p conformal, la MISMA calibración para todos (principal; se satura en la p mínima). AUROC (score): score bruto (secundario; el combinado no tiene score bruto). ΔAUROC p positivo: el combinado es mejor. McNemar: b = el combinado alarma y el otro no; c = al revés.

C3: cada rodamiento se calibra con las grabaciones sanas completas de los otros 4 → p mínima alcanzable por grabación = 0.200.

**Severidad ordinal · entre unidades (escenario II)** (proporción de rodamientos con mediana sano < en desarrollo < fallo; NO es una severidad calibrada)

| método | sobre el p-valor (principal) | sobre el score |
|---|---|---|
| Mahalanobis S1 | 1/5 = 0.20 [0.01, 0.72] | 1/5 = 0.20 [0.01, 0.72] |
| RMS relativo | 1/5 = 0.20 [0.01, 0.72] | 4/5 = 0.80 [0.28, 0.99] |
| Bonferroni (RMS + Mahalanobis) | 1/5 = 0.20 [0.01, 0.72] | 1/5 = 0.20 [0.01, 0.72] |
| curtosis | 1/5 = 0.20 [0.01, 0.72] | 1/5 = 0.20 [0.01, 0.72] |
| envolvente (banda por SK) | 0/5 = 0.00 [0.00, 0.52] | 1/5 = 0.20 [0.01, 0.72] |
| envolvente (banda fija) | 3/5 = 0.60 [0.15, 0.95] | 3/5 = 0.60 [0.15, 0.95] |
| XGBoost source-only | 1/5 = 0.20 [0.01, 0.72] | 1/5 = 0.20 [0.01, 0.72] |

## Identificación

La regla C1 (armónicos del eje) se motivó al ver los errores de S2 en Ottawa: su re-evaluación aquí **no es independiente**. La prueba independiente será Paderborn (Paso 4). El resultado original de S2 sigue publicado en `results/s2/`.

Consecuencia calculable solo con la geometría (declarada en PROTOCOL_v3 antes de evaluar): con tolerancia 2 % y k = 1..10, en Ottawa las líneas 1–3× de BPFO (3,05·f_eje) y de BSF (1,99·f_eje) caen todas sobre armónicos del eje, y de BPFI (4,95·f_eje) solo queda la 3×. Con la regla 'any' toda grabación de Ottawa se abstiene.

### Identificación (Ottawa, rodamientos 1–10 y 16–20; alarma S1)

| política | cobertura | precisión condicionada | 'siempre diagnosticar' | abstenciones por motivo |
|---|---|---|---|---|
| S2 original (PROTOCOL_v2, publicado) | 0.333 [0.133, 0.533] | 0.600 [0.000, 0.909] | 0.333 [0.133, 0.533] | weak_evidence = 16, ambiguous = 3, geometry_ambiguous = 1 |
| S2 + C1 'any' (principal) — **no independiente** | 0.000 [0.000, 0.000] | — (nada diagnosticado) | 0.467 [0.233, 0.700] | weak_evidence = 19, shaft_harmonic_overlap = 30 |
| S2 + C1 'exclude' (secundaria) — **no independiente** | 0.367 [0.167, 0.567] | 0.364 [0.091, 0.750] | 0.467 [0.233, 0.700] | weak_evidence = 19 |

**XGBoost source-only** (entrenado en CWRU; clases comunes normal / interna / externa; rodamientos 1–10, n = 10 rodamientos, 20 grabaciones):

- exactitud (sin abstención): 0.500 [0.200, 0.800]; predicciones: {'normal': 0, 'inner': 20, 'outer': 0}
- S2 'siempre diagnosticar' en las mismas grabaciones: 0.400 [0.150, 0.650]
- diferencia pareada (XGBoost − S2 siempre): 0.100 [-0.400, 0.550]
- S2 con abstención en las mismas grabaciones: cobertura 0.45, aciertos 6/9

## Referencia source-only

Entrenada en CWRU (12 kHz; ventanas de 2048 muestras; 1623 ventanas: {'normal': 206, 'inner': 709, 'outer': 708}); exactitud en el propio entrenamiento 1.000 (no es evidencia). En Ottawa se aplica sin adaptar, sobre la señal remuestreada a 12 kHz y en las mismas ventanas de 0,1 s (1200 muestras) que el resto: la diferencia de longitud de ventana y de unidades del sensor forma parte del cambio de dominio que esta referencia mide.

## Figuras

- `fig_auroc.png` — AUROC 'fallo' sobre p-valores por método, escenarios I y II (análisis principal)
- `fig_recording_alarm.png` — alarma por grabación calibrada (C3), escenario II: falsas alarmas y detección
- `fig_severity.png` — severidad ordinal sobre p-valores por método, escenarios I y II

## Qué NO demuestra este resultado

- n = 15 rodamientos en el análisis principal (5 por tipo de fallo); los IC son anchos.
- Validación de nivel 1–2 (bancos de laboratorio, fallos acelerados o sembrados), no industrial.
- La garantía conformal es marginal y por ventana (o por grabación en C3) bajo intercambiabilidad entre rodamientos sanos; no dice nada por máquina ni bajo cambio de condiciones.
- Los scores no son probabilidades; la severidad ordinal no es una severidad calibrada.
- La re-evaluación de S2 con C1 no es independiente.
