# Rotorscope · S4 — Paderborn (banco independiente, daños reales y artificiales, cambio de condiciones)

Protocolo: `PROTOCOL.md` v4 (§S4), commit `1f2eadd0c9b73b0a428f3e01cfd58c42999098aa`. Datos: KAt Bearing DataCenter (Universität Paderborn, CC BY-NC 4.0), 32 rodamientos 6203 (6 sanos, 12 con daño artificial, 14 con daño real), 4 condiciones, 20 mediciones de ≈ 4 s por rodamiento y condición; vibración a 64 kHz. Unidad independiente = rodamiento. IC 95 %: bootstrap jerárquico (rodamientos y, dentro, mediciones; 2000 réplicas, semilla 20261118) o Clopper-Pearson. Línea base ['K001'], calibración conformal ['K002', 'K003'], sanos de test ['K004', 'K005', 'K006'].

## Veredicto de detección: **REVISAR**

- C (mismo rodamiento, sanos): violaciones del combinado = ninguna
- A (N15_M07_F10): detección por medición de daños reales, combinado = 0.846 [0.664, 0.989]
- A: violaciones del combinado = ['N15_M07_F10 FPR por medición', 'N09_M07_F10 ventana α=0.1', 'N09_M07_F10 FPR por medición', 'N15_M01_F10 FPR por medición', 'N15_M07_F04 ventana α=0.1', 'N15_M07_F04 FPR por medición']
- A (N15_M07_F10): detección daños reales, RMS = 0.436 [0.200, 0.686]
- A (N15_M07_F10): ΔAUROC p (combinado − RMS), daños reales = -0.258 [-0.586, 0.176]
- ΔAUROC: el límite inferior queda por debajo de −0,05

## Veredicto de identificación: **REVISAR**

- cobertura = 0.059 [0.000, 0.177] (mínimo 0,30)
- precisión condicionada = 1.000 [1.000, 1.000]
- 'siempre diagnosticar' = 0.541 [0.268, 0.809]
- diferencia pareada = 0.459 [0.184, 0.730]
- cobertura operativa < 0,30: la política no es válida

## Detección

Alarma por medición: p-valor conformal de la medición (mediana del score de sus 40 ventanas) frente a las 40 mediciones sanas de calibración < 0,05. El combinado (Bonferroni) tiene p mínima 2/41 = 0,049: alcanzable. Validez por ventana: FPR de las ventanas de los sanos de test (3 rodamientos: IC muy anchos).

### A — misma condición (calibración y test en c)

#### A · N15_M07_F10 (condición principal)

| método | p mín. ventana / medición | FPR ventana α=0,05 | FPR por medición (α=0,05) | detección artificial | detección real | AUROC p artificial | AUROC p real | AUROC score real |
|---|---|---|---|---|---|---|---|---|
| Mahalanobis S1 | 0.0006 / 0.0244 | 0.217 [0.000, 0.615] | 0.667 [0.000, 1.000] | 0.163 [0.000, 0.396] | 0.539 [0.286, 0.786] | 0.367 [0.000, 1.000] | 0.500 [0.152, 1.000] | 0.511 [0.119, 1.000] |
| RMS relativo | 0.0006 / 0.0244 | 0.147 [0.000, 0.433] | 0.317 [0.000, 0.933] | 0.167 [0.000, 0.417] | 0.436 [0.200, 0.686] | 0.669 [0.133, 1.000] | 0.688 [0.262, 0.984] | 0.772 [0.412, 1.000] |
| Bonferroni (RMS + Mahalanobis) | 0.0012 / 0.0488 | 0.116 [0.005, 0.312] | 0.983 [0.933, 1.000] **VIOLACIÓN** | 0.267 [0.037, 0.521] | 0.846 [0.664, 0.989] | 0.137 [0.028, 0.263] | 0.431 [0.334, 0.501] | — |
| curtosis | 0.0006 / 0.0244 | 0.003 [0.000, 0.009] | 0.000 [0.000, 0.000] | 0.021 [0.000, 0.071] | 0.000 [0.000, 0.000] | 0.464 [0.167, 0.706] | 0.335 [0.000, 0.505] | 0.376 [0.000, 0.740] |
| envolvente (banda por SK) | 0.0006 / 0.0244 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.075 [0.004, 0.196] | 0.614 [0.379, 0.854] | 0.956 [0.849, 1.000] | 0.937 [0.798, 1.000] | 0.915 [0.754, 1.000] |
| envolvente (banda fija) | 0.0006 / 0.0244 | 0.013 [0.000, 0.037] | 0.000 [0.000, 0.000] | 0.333 [0.083, 0.667] | 0.371 [0.143, 0.625] | 0.814 [0.496, 1.000] | 0.829 [0.519, 1.000] | 0.812 [0.470, 1.000] |
| XGBoost source-only | 0.0006 / 0.0244 | 0.315 [0.075, 0.564] **VIOLACIÓN** | 0.667 [0.000, 1.000] | 0.225 [0.038, 0.450] | 0.214 [0.000, 0.429] | 0.282 [0.025, 0.627] | 0.149 [0.017, 0.363] | 0.127 [0.000, 0.339] |

#### A · N09_M07_F10

| método | p mín. ventana / medición | FPR ventana α=0,05 | FPR por medición (α=0,05) | detección artificial | detección real | AUROC p artificial | AUROC p real | AUROC score real |
|---|---|---|---|---|---|---|---|---|
| Mahalanobis S1 | 0.0006 / 0.0244 | 0.596 [0.000, 0.996] | 0.650 [0.000, 1.000] | 0.242 [0.000, 0.492] | 0.582 [0.311, 0.811] | 0.402 [0.042, 0.958] | 0.526 [0.212, 0.975] | 0.608 [0.225, 1.000] |
| RMS relativo | 0.0006 / 0.0244 | 0.197 [0.000, 0.575] | 0.317 [0.000, 0.933] | 0.083 [0.000, 0.250] | 0.075 [0.000, 0.222] | 0.510 [0.086, 0.833] | 0.491 [0.044, 0.821] | 0.599 [0.072, 0.977] |
| Bonferroni (RMS + Mahalanobis) | 0.0013 / 0.0488 | 0.276 [0.020, 0.476] | 0.967 [0.900, 1.000] **VIOLACIÓN** | 0.312 [0.083, 0.571] | 0.657 [0.389, 0.871] | 0.162 [0.042, 0.297] | 0.340 [0.208, 0.464] | — |
| curtosis | 0.0006 / 0.0244 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.079 [0.000, 0.242] | 0.000 [0.000, 0.000] | 0.811 [0.645, 0.953] | 0.465 [0.342, 0.568] | 0.203 [0.034, 0.415] |
| envolvente (banda por SK) | 0.0006 / 0.0244 | 0.000 [0.000, 0.002] | 0.000 [0.000, 0.000] | 0.254 [0.067, 0.475] | 0.664 [0.439, 0.879] | 0.944 [0.839, 1.000] | 0.942 [0.836, 1.000] | 0.911 [0.757, 1.000] |
| envolvente (banda fija) | 0.0006 / 0.0244 | 0.003 [0.000, 0.010] | 0.100 [0.000, 0.283] | 0.104 [0.000, 0.283] | 0.000 [0.000, 0.000] | 0.475 [0.248, 0.667] | 0.375 [0.142, 0.500] | 0.410 [0.000, 0.853] |
| XGBoost source-only | 0.0006 / 0.0244 | 0.032 [0.000, 0.093] | 0.083 [0.000, 0.267] | 0.167 [0.000, 0.417] | 0.071 [0.000, 0.214] | 0.688 [0.315, 0.969] | 0.582 [0.206, 0.893] | 0.422 [0.124, 0.786] |

#### A · N15_M01_F10

| método | p mín. ventana / medición | FPR ventana α=0,05 | FPR por medición (α=0,05) | detección artificial | detección real | AUROC p artificial | AUROC p real | AUROC score real |
|---|---|---|---|---|---|---|---|---|
| Mahalanobis S1 | 0.0006 / 0.0244 | 0.018 [0.000, 0.044] | 0.650 [0.000, 1.000] | 0.192 [0.013, 0.429] | 0.511 [0.236, 0.786] | 0.397 [0.016, 1.000] | 0.505 [0.152, 1.000] | 0.538 [0.151, 1.000] |
| RMS relativo | 0.0006 / 0.0244 | 0.220 [0.000, 0.642] | 0.333 [0.000, 1.000] | 0.167 [0.000, 0.417] | 0.429 [0.213, 0.714] | 0.640 [0.125, 1.000] | 0.668 [0.250, 0.964] | 0.770 [0.412, 1.000] |
| Bonferroni (RMS + Mahalanobis) | 0.0012 / 0.0488 | 0.200 [0.002, 0.567] | 0.983 [0.933, 1.000] **VIOLACIÓN** | 0.350 [0.104, 0.604] | 0.857 [0.643, 1.000] | 0.180 [0.051, 0.310] | 0.436 [0.321, 0.517] | — |
| curtosis | 0.0006 / 0.0244 | 0.003 [0.000, 0.010] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.497 [0.250, 0.709] | 0.375 [0.142, 0.500] | 0.400 [0.000, 0.772] |
| envolvente (banda por SK) | 0.0006 / 0.0244 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.033 [0.000, 0.096] | 0.414 [0.200, 0.643] | 0.960 [0.865, 1.000] | 0.973 [0.907, 1.000] | 0.978 [0.916, 1.000] |
| envolvente (banda fija) | 0.0006 / 0.0244 | 0.017 [0.000, 0.048] | 0.000 [0.000, 0.000] | 0.312 [0.083, 0.567] | 0.354 [0.136, 0.572] | 0.786 [0.448, 1.000] | 0.799 [0.465, 1.000] | 0.798 [0.438, 1.000] |
| XGBoost source-only | 0.0006 / 0.0244 | 0.313 [0.071, 0.556] **VIOLACIÓN** | 0.667 [0.000, 1.000] | 0.246 [0.059, 0.475] | 0.218 [0.004, 0.436] | 0.319 [0.055, 0.686] | 0.179 [0.036, 0.402] | 0.128 [0.004, 0.325] |

#### A · N15_M07_F04

| método | p mín. ventana / medición | FPR ventana α=0,05 | FPR por medición (α=0,05) | detección artificial | detección real | AUROC p artificial | AUROC p real | AUROC score real |
|---|---|---|---|---|---|---|---|---|
| Mahalanobis S1 | 0.0006 / 0.0244 | 0.373 [0.000, 0.908] | 0.617 [0.000, 1.000] | 0.246 [0.033, 0.483] | 0.600 [0.343, 0.857] | 0.417 [0.048, 1.000] | 0.549 [0.225, 1.000] | 0.533 [0.115, 1.000] |
| RMS relativo | 0.0006 / 0.0244 | 0.097 [0.000, 0.269] | 0.283 [0.000, 0.800] | 0.225 [0.017, 0.475] | 0.307 [0.078, 0.550] | 0.632 [0.238, 0.950] | 0.699 [0.285, 1.000] | 0.746 [0.357, 1.000] |
| Bonferroni (RMS + Mahalanobis) | 0.0012 / 0.0488 | 0.087 [0.005, 0.205] | 0.800 [0.550, 1.000] **VIOLACIÓN** | 0.387 [0.133, 0.654] | 0.743 [0.504, 0.936] | 0.247 [0.101, 0.416] | 0.451 [0.304, 0.612] | — |
| curtosis | 0.0006 / 0.0244 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.171 [0.000, 0.417] | 0.000 [0.000, 0.000] | 0.498 [0.305, 0.667] | 0.392 [0.200, 0.500] | 0.161 [0.000, 0.411] |
| envolvente (banda por SK) | 0.0006 / 0.0244 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.108 [0.013, 0.233] | 0.561 [0.300, 0.818] | 0.964 [0.870, 1.000] | 0.913 [0.757, 0.999] | 0.908 [0.747, 1.000] |
| envolvente (banda fija) | 0.0006 / 0.0244 | 0.010 [0.000, 0.028] | 0.000 [0.000, 0.000] | 0.250 [0.000, 0.500] | 0.168 [0.000, 0.354] | 0.763 [0.372, 1.000] | 0.787 [0.421, 1.000] | 0.744 [0.299, 1.000] |
| XGBoost source-only | 0.0006 / 0.0244 | 0.131 [0.045, 0.196] | 0.667 [0.000, 1.000] | 0.354 [0.117, 0.608] | 0.282 [0.071, 0.511] | 0.291 [0.046, 0.630] | 0.199 [0.037, 0.455] | 0.179 [0.017, 0.413] |

#### A · comparación pareada del combinado (condición principal)

| frente a | ΔAUROC p artificial | ΔAUROC p real | McNemar real (b/c, p) |
|---|---|---|---|
| Mahalanobis S1 | -0.229 [-0.807, 0.167] | -0.069 [-0.532, 0.268] | 4/0, 0.125 |
| RMS relativo | -0.532 [-0.917, 0.015] | -0.258 [-0.586, 0.176] | 6/0, 0.031 |
| curtosis | -0.326 [-0.567, -0.034] | 0.096 [-0.139, 0.409] | 12/0, 0.000 |
| envolvente (banda por SK) | -0.818 [-0.962, -0.624] | -0.506 [-0.609, -0.382] | 4/0, 0.125 |
| envolvente (banda fija) | -0.676 [-0.944, -0.333] | -0.399 [-0.633, -0.069] | 8/1, 0.039 |
| XGBoost source-only | -0.144 [-0.549, 0.131] | 0.281 [0.023, 0.452] | 10/1, 0.012 |

McNemar sobre la detección por mayoría (≥ 50 % de las mediciones) de cada rodamiento dañado.

### B — condición distinta (calibración en c, test en c')

FPR por ventana con α = 0,05 y FPR por medición de los sanos de test, y detección de daños reales, del combinado y del RMS:

| c → c' | combinado: FPR ventana | combinado: FPR medición | combinado: detección real | RMS: FPR ventana | RMS: FPR medición | RMS: detección real |
|---|---|---|---|---|---|---|
| N15_M07_F10->N09_M07_F10 | 0.712 [0.151, 1.000] **V** | 0.783 [0.367, 1.000] **V** | 0.829 [0.639, 0.968] | 0.062 [0.000, 0.182] | 0.117 [0.000, 0.350] | 0.071 [0.000, 0.214] |
| N15_M07_F10->N15_M01_F10 | 0.188 [0.004, 0.503] | 0.983 [0.933, 1.000] **V** | 0.857 [0.643, 1.000] | 0.206 [0.000, 0.595] | 0.333 [0.000, 1.000] | 0.429 [0.213, 0.714] |
| N15_M07_F10->N15_M07_F04 | 0.159 [0.007, 0.264] | 0.817 [0.583, 1.000] **V** | 0.736 [0.500, 0.929] | 0.095 [0.000, 0.264] | 0.250 [0.000, 0.700] | 0.307 [0.078, 0.550] |
| N09_M07_F10->N15_M07_F10 | 0.653 [0.505, 0.826] **V** | 1.000 [1.000, 1.000] **V** | 1.000 [1.000, 1.000] | 0.304 [0.000, 0.907] | 0.333 [0.000, 1.000] | 0.571 [0.286, 0.857] |
| N09_M07_F10->N15_M01_F10 | 0.681 [0.542, 0.870] **V** | 1.000 [1.000, 1.000] **V** | 1.000 [1.000, 1.000] | 0.313 [0.000, 0.932] | 0.333 [0.000, 1.000] | 0.543 [0.286, 0.786] |
| N09_M07_F10->N15_M07_F04 | 0.423 [0.249, 0.681] **V** | 1.000 [1.000, 1.000] **V** | 1.000 [1.000, 1.000] | 0.271 [0.000, 0.805] | 0.333 [0.000, 1.000] | 0.429 [0.204, 0.657] |
| N15_M01_F10->N15_M07_F10 | 0.134 [0.000, 0.393] | 0.983 [0.933, 1.000] **V** | 0.857 [0.671, 1.000] | 0.167 [0.000, 0.490] | 0.317 [0.000, 0.933] | 0.436 [0.200, 0.686] |
| N15_M01_F10->N09_M07_F10 | 0.702 [0.185, 1.000] **V** | 0.783 [0.367, 1.000] **V** | 0.771 [0.546, 0.946] | 0.073 [0.000, 0.213] | 0.117 [0.000, 0.350] | 0.071 [0.000, 0.214] |
| N15_M01_F10->N15_M07_F04 | 0.088 [0.003, 0.233] | 0.800 [0.583, 1.000] **V** | 0.736 [0.500, 0.929] | 0.114 [0.000, 0.320] | 0.250 [0.000, 0.700] | 0.307 [0.078, 0.550] |
| N15_M07_F04->N15_M07_F10 | 0.115 [0.004, 0.315] | 0.983 [0.933, 1.000] **V** | 0.864 [0.693, 1.000] | 0.149 [0.000, 0.436] | 0.317 [0.000, 0.933] | 0.436 [0.200, 0.686] |
| N15_M07_F04->N09_M07_F10 | 0.695 [0.151, 1.000] **V** | 0.767 [0.333, 1.000] **V** | 0.829 [0.625, 0.982] | 0.063 [0.000, 0.185] | 0.133 [0.000, 0.383] | 0.071 [0.000, 0.214] |
| N15_M07_F04->N15_M01_F10 | 0.185 [0.005, 0.508] | 0.967 [0.900, 1.000] **V** | 0.871 [0.675, 1.000] | 0.207 [0.000, 0.599] | 0.333 [0.000, 1.000] | 0.429 [0.213, 0.714] |

**V** = violación (límite inferior del IC > α).

Pares c → c' con alguna violación del combinado: 12/12.

### Variante (adicional, no sustituye a B): calibración por condición conocida

Mismo modelo de línea base (c) y calibración conformal con los sanos de calibración en c'. Solo en los pares de B con violación del combinado.

| c → c' | combinado: FPR ventana | combinado: FPR medición | combinado: detección real | RMS: FPR medición | RMS: detección real |
|---|---|---|---|---|---|
| N15_M07_F10->N09_M07_F10 | 0.534 [0.185, 0.957] **V** | 0.967 [0.900, 1.000] **V** | 0.504 [0.221, 0.786] | 0.317 [0.000, 0.933] | 0.075 [0.000, 0.222] |
| N15_M07_F10->N15_M01_F10 | 0.200 [0.002, 0.567] | 0.983 [0.933, 1.000] **V** | 0.857 [0.643, 1.000] | 0.333 [0.000, 1.000] | 0.429 [0.213, 0.714] |
| N15_M07_F10->N15_M07_F04 | 0.084 [0.003, 0.205] | 0.700 [0.466, 1.000] **V** | 0.707 [0.486, 0.907] | 0.283 [0.000, 0.800] | 0.307 [0.078, 0.550] |
| N09_M07_F10->N15_M07_F10 | 0.155 [0.049, 0.314] | 0.983 [0.933, 1.000] **V** | 0.982 [0.936, 1.000] | 0.317 [0.000, 0.933] | 0.436 [0.200, 0.686] |
| N09_M07_F10->N15_M01_F10 | 0.216 [0.022, 0.571] | 1.000 [1.000, 1.000] **V** | 0.964 [0.882, 1.000] | 0.333 [0.000, 1.000] | 0.429 [0.213, 0.714] |
| N09_M07_F10->N15_M07_F04 | 0.089 [0.011, 0.207] | 0.800 [0.550, 1.000] **V** | 0.836 [0.636, 1.000] | 0.283 [0.000, 0.800] | 0.307 [0.078, 0.550] |
| N15_M01_F10->N15_M07_F10 | 0.113 [0.004, 0.312] | 0.983 [0.933, 1.000] **V** | 0.857 [0.671, 1.000] | 0.317 [0.000, 0.933] | 0.436 [0.200, 0.686] |
| N15_M01_F10->N09_M07_F10 | 0.387 [0.028, 0.657] | 0.967 [0.900, 1.000] **V** | 0.504 [0.221, 0.786] | 0.317 [0.000, 0.933] | 0.075 [0.000, 0.222] |
| N15_M01_F10->N15_M07_F04 | 0.078 [0.003, 0.205] | 0.700 [0.466, 1.000] **V** | 0.729 [0.500, 0.929] | 0.283 [0.000, 0.800] | 0.307 [0.078, 0.550] |
| N15_M07_F04->N15_M07_F10 | 0.124 [0.011, 0.312] | 0.983 [0.933, 1.000] **V** | 0.864 [0.693, 1.000] | 0.317 [0.000, 0.933] | 0.436 [0.200, 0.686] |
| N15_M07_F04->N09_M07_F10 | 0.435 [0.070, 0.762] **V** | 0.967 [0.900, 1.000] **V** | 0.643 [0.364, 0.857] | 0.317 [0.000, 0.933] | 0.075 [0.000, 0.222] |
| N15_M07_F04->N15_M01_F10 | 0.201 [0.003, 0.567] | 1.000 [1.000, 1.000] **V** | 0.875 [0.682, 1.000] | 0.333 [0.000, 1.000] | 0.429 [0.213, 0.714] |

### C — mismo rodamiento, bloques temporales de mediciones (1–10 línea base, 11–15 calibración, 16–20 test)

Solo validez por ventana (todas las mediciones de test se comparan con su propio rodamiento). Sanos = principal; dañados = estacionariedad (secundario).

| condición | método | sanos: FPR α=0,01 | sanos: FPR α=0,05 | sanos: FPR α=0,10 | dañados: FPR α=0,05 |
|---|---|---|---|---|---|
| N15_M07_F10 | Bonferroni (RMS + Mahalanobis) | no alcanzable | 0.048 [0.027, 0.075] | 0.091 [0.058, 0.134] | 0.068 [0.044, 0.109] |
| N15_M07_F10 | RMS relativo | 0.010 [0.001, 0.027] | 0.047 [0.022, 0.081] | 0.109 [0.073, 0.151] | 0.073 [0.042, 0.125] |
| N15_M07_F10 | Mahalanobis S1 | 0.007 [0.002, 0.014] | 0.046 [0.030, 0.063] | 0.089 [0.062, 0.115] | 0.053 [0.041, 0.066] |
| N09_M07_F10 | Bonferroni (RMS + Mahalanobis) | no alcanzable | 0.058 [0.041, 0.080] | 0.088 [0.062, 0.114] | 0.050 [0.039, 0.061] |
| N09_M07_F10 | RMS relativo | 0.003 [0.000, 0.007] | 0.029 [0.007, 0.055] | 0.057 [0.022, 0.096] | 0.041 [0.031, 0.053] |
| N09_M07_F10 | Mahalanobis S1 | 0.009 [0.002, 0.018] | 0.064 [0.042, 0.093] | 0.098 [0.074, 0.122] | 0.049 [0.036, 0.064] |
| N15_M01_F10 | Bonferroni (RMS + Mahalanobis) | no alcanzable | 0.060 [0.021, 0.135] | 0.102 [0.050, 0.193] | 0.048 [0.038, 0.058] |
| N15_M01_F10 | RMS relativo | 0.027 [0.003, 0.084] | 0.057 [0.012, 0.134] | 0.119 [0.039, 0.235] | 0.048 [0.037, 0.059] |
| N15_M01_F10 | Mahalanobis S1 | 0.011 [0.003, 0.022] | 0.068 [0.030, 0.150] | 0.122 [0.067, 0.217] | 0.045 [0.035, 0.057] |
| N15_M07_F04 | Bonferroni (RMS + Mahalanobis) | no alcanzable | 0.091 [0.043, 0.153] | 0.167 [0.081, 0.293] | 0.048 [0.037, 0.062] |
| N15_M07_F04 | RMS relativo | 0.031 [0.008, 0.069] | 0.124 [0.044, 0.239] | 0.187 [0.089, 0.306] | 0.050 [0.036, 0.069] |
| N15_M07_F04 | Mahalanobis S1 | 0.020 [0.001, 0.058] | 0.096 [0.028, 0.228] | 0.171 [0.083, 0.355] | 0.050 [0.040, 0.059] |

## Severidad (decisión 2: score continuo bruto, pre-registrada)

τ_b de Kendall entre el nivel de extensión del daño (0 = sano de test, 1–3 según la documentación) y la mediana del score de cada rodamiento, escenario A. **No es una severidad calibrada.**

| condición | método | artificial (n) | real (n) |
|---|---|---|---|
| N15_M07_F10 | RMS relativo | 0.184 [-0.334, 0.663] (15) | 0.578 [0.214, 0.832] (17) |
| N15_M07_F10 | Mahalanobis S1 | -0.115 [-0.595, 0.435] (15) | -0.080 [-0.530, 0.377] (17) |
| N09_M07_F10 | RMS relativo | 0.138 [-0.387, 0.608] (15) | 0.382 [-0.065, 0.723] (17) |
| N09_M07_F10 | Mahalanobis S1 | -0.092 [-0.584, 0.429] (15) | -0.151 [-0.523, 0.250] (17) |
| N15_M01_F10 | RMS relativo | 0.253 [-0.270, 0.722] (15) | 0.578 [0.222, 0.825] (17) |
| N15_M01_F10 | Mahalanobis S1 | -0.092 [-0.563, 0.450] (15) | -0.098 [-0.525, 0.338] (17) |
| N15_M07_F04 | RMS relativo | 0.230 [-0.282, 0.700] (15) | 0.542 [0.152, 0.825] (17) |
| N15_M07_F04 | Mahalanobis S1 | -0.138 [-0.613, 0.399] (15) | -0.098 [-0.478, 0.321] (17) |

## Identificación (Paso 2 con la regla C1 revisada; primera prueba independiente)

Alarma de entrada = combinado, escenario A, por medición. f_eje = f̂ estimada del espectro; solape defecto–armónico del eje con tol_k = max(2·Δf_bin, 3·k·σ_f) ('physical', principal) y con el 2 % fijo ('fixed2pct', transparencia), ambas con la regla 'any'. Geometría: hojas de datos de Paderborn (6203). KB (daño en las dos pistas) aparte: no tiene una única verdad.

| regla | condición | grupo | n rod. | cobertura | precisión condicionada | 'siempre diagnosticar' | diferencia pareada | abstenciones por motivo |
|---|---|---|---|---|---|---|---|---|
| physical | N15_M07_F10 | real_single | 11 | 0.059 [0.000, 0.177] | 1.000 [1.000, 1.000] | 0.541 [0.268, 0.809] | 0.459 [0.184, 0.730] | no_alarm = 43, weak_evidence = 203, shaft_harmonic_overlap = 122 |
| physical | N15_M07_F10 | artificial | 12 | 0.033 [0.000, 0.083] | 1.000 [1.000, 1.000] | 0.425 [0.208, 0.667] | 0.575 [0.333, 0.792] | no_alarm = 176, weak_evidence = 221, shaft_harmonic_overlap = 167 |
| physical | N15_M07_F10 | multiple | 3 | 0.000 [0.000, 0.000] | — | 0.000 [0.000, 0.000] | — | weak_evidence = 60, shaft_harmonic_overlap = 42 |
| physical | N09_M07_F10 | real_single | 11 | 0.000 [0.000, 0.000] | — | 0.536 [0.268, 0.800] | — | no_alarm = 76, weak_evidence = 195, shaft_harmonic_overlap = 209 |
| physical | N09_M07_F10 | artificial | 12 | 0.000 [0.000, 0.000] | — | 0.417 [0.167, 0.671] | — | no_alarm = 165, weak_evidence = 206, shaft_harmonic_overlap = 221 |
| physical | N09_M07_F10 | multiple | 3 | 0.000 [0.000, 0.000] | — | 0.000 [0.000, 0.000] | — | no_alarm = 20, weak_evidence = 50, shaft_harmonic_overlap = 60 |
| physical | N15_M01_F10 | real_single | 11 | 0.009 [0.000, 0.027] | 1.000 [1.000, 1.000] | 0.509 [0.255, 0.764] | 0.491 [0.232, 0.734] | no_alarm = 40, weak_evidence = 214, shaft_harmonic_overlap = 118 |
| physical | N15_M01_F10 | artificial | 12 | 0.033 [0.000, 0.092] | 1.000 [1.000, 1.000] | 0.414 [0.209, 0.642] | 0.586 [0.358, 0.787] | no_alarm = 155, weak_evidence = 225, shaft_harmonic_overlap = 163 |
| physical | N15_M01_F10 | multiple | 3 | 0.017 [0.000, 0.050] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | weak_evidence = 59, shaft_harmonic_overlap = 42 |
| physical | N15_M07_F04 | real_single | 11 | 0.000 [0.000, 0.000] | — | 0.473 [0.227, 0.723] | — | no_alarm = 72, weak_evidence = 219, shaft_harmonic_overlap = 110 |
| physical | N15_M07_F04 | artificial | 12 | 0.113 [0.000, 0.300] | 1.000 [1.000, 1.000] | 0.512 [0.283, 0.738] | 0.488 [0.255, 0.696] | no_alarm = 147, weak_evidence = 210, shaft_harmonic_overlap = 127 |
| physical | N15_M07_F04 | multiple | 3 | 0.000 [0.000, 0.000] | — | 0.000 [0.000, 0.000] | — | weak_evidence = 60, shaft_harmonic_overlap = 40 |
| fixed2pct | N15_M07_F10 | real_single | 11 | 0.000 [0.000, 0.000] | — | 0.509 [0.245, 0.782] | — | no_alarm = 43, weak_evidence = 214, shaft_harmonic_overlap = 220 |
| fixed2pct | N15_M07_F10 | artificial | 12 | 0.000 [0.000, 0.000] | — | 0.508 [0.354, 0.671] | — | no_alarm = 176, weak_evidence = 223, shaft_harmonic_overlap = 240 |
| fixed2pct | N15_M07_F10 | multiple | 3 | 0.000 [0.000, 0.000] | — | 0.000 [0.000, 0.000] | — | weak_evidence = 60, shaft_harmonic_overlap = 60 |
| fixed2pct | N09_M07_F10 | real_single | 11 | 0.000 [0.000, 0.000] | — | 0.486 [0.309, 0.673] | — | no_alarm = 76, weak_evidence = 195, shaft_harmonic_overlap = 220 |
| fixed2pct | N09_M07_F10 | artificial | 12 | 0.000 [0.000, 0.000] | — | 0.475 [0.396, 0.554] | — | no_alarm = 165, weak_evidence = 195, shaft_harmonic_overlap = 240 |
| fixed2pct | N09_M07_F10 | multiple | 3 | 0.000 [0.000, 0.000] | — | 0.000 [0.000, 0.000] | — | no_alarm = 20, weak_evidence = 50, shaft_harmonic_overlap = 60 |
| fixed2pct | N15_M01_F10 | real_single | 11 | 0.000 [0.000, 0.000] | — | 0.473 [0.214, 0.732] | — | no_alarm = 40, weak_evidence = 220, shaft_harmonic_overlap = 220 |
| fixed2pct | N15_M01_F10 | artificial | 12 | 0.000 [0.000, 0.000] | — | 0.556 [0.396, 0.724] | — | no_alarm = 155, weak_evidence = 228, shaft_harmonic_overlap = 239 |
| fixed2pct | N15_M01_F10 | multiple | 3 | 0.000 [0.000, 0.000] | — | 0.000 [0.000, 0.000] | — | weak_evidence = 60, shaft_harmonic_overlap = 60 |
| fixed2pct | N15_M07_F04 | real_single | 11 | 0.000 [0.000, 0.000] | — | 0.459 [0.195, 0.723] | — | no_alarm = 72, weak_evidence = 220, shaft_harmonic_overlap = 220 |
| fixed2pct | N15_M07_F04 | artificial | 12 | 0.000 [0.000, 0.000] | — | 0.537 [0.342, 0.729] | — | no_alarm = 147, weak_evidence = 219, shaft_harmonic_overlap = 240 |
| fixed2pct | N15_M07_F04 | multiple | 3 | 0.000 [0.000, 0.000] | — | 0.000 [0.000, 0.000] | — | weak_evidence = 60, shaft_harmonic_overlap = 60 |

## Frecuencia del eje estimada (C1 revisada, a)

Pico máximo en ±5 % de la velocidad registrada, interpolación parabólica; σ_f por bootstrap de segmentos de 1 s. Validación SOLO en CWRU y Ottawa (velocidad conocida); en Paderborn, descriptivo.

| datos | n | error abs. mediana (Hz) | p90 | máx. | error relativo mediano | σ_f mediana (Hz) | |error| ≤ 3σ_f | máximo en el borde |
|---|---|---|---|---|---|---|---|---|
| CWRU (validación) | 40 | 0.0098 | 0.0385 | 0.1589 | 0.033 % | 0.0090 | 95 % | 0 |
| Ottawa (validación) | 60 | 0.6826 | 1.5021 | 1.6042 | 2.252 % | 0.0065 | 15 % | 11 |
| Paderborn (descriptivo, frente al canal de velocidad) | 2559 | 0.1673 | 0.7478 | 1.2498 | 0.750 % | 0.1989 | 90 % | 387 |

## Figuras

- `fig_validity_ABC.png` — falsas alarmas por ventana del combinado (α = 5 %) en A, B y C
- `fig_detection_A.png` — detección por medición de daños artificiales y reales, escenario A, N15_M07_F10
- `fig_envelope_real_outer.png` — espectro de envolvente de KA04 (daño real en pista exterior), N15_M07_F10, medición 1

## Qué NO demuestra este resultado

- Validación de nivel 2 (otro banco de laboratorio), no industrial. Daños artificiales sembrados y daños reales de ensayos de vida acelerados.
- Solo hay 6 rodamientos sanos: 1 para la línea base, 2 para la calibración y 3 para el test. La validez se mide con 3 rodamientos sanos: los IC son muy anchos y 'sin violación' no prueba la garantía.
- Los rodamientos con daño artificial no se rodaron antes de medir (hoja de datos) y los sanos sí: parte de la diferencia puede deberse al rodaje, no al daño.
- La garantía conformal es marginal (por ventana o por medición) y solo bajo intercambiabilidad; no dice nada por máquina ni bajo cambio de condiciones (escenario B).
- La regla C1 revisada se motivó con Ottawa (S2/S3); Paderborn es su primera prueba independiente, una sola.
- Los scores no son probabilidades; la severidad es ordinal y no calibrada.
