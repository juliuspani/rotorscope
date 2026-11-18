# Rotorscope · S1 — Ottawa UORED-VAFCLS (test)

Protocolo: `PROTOCOL.md` (S1) congelado en el commit `942e73e38c574ce7b3a53bb4f08714f16eba1914`. Ventanas de 0.1 s; alarma de grabación = ≥ 3 ventanas con p < α en el tramo 7–10 s; IC 95 %: bootstrap de rodamientos (2000 réplicas, semilla 20261118) o Clopper-Pearson.

## Veredicto: **REVISAR**

- violaciones I: ninguna (α no alcanzables en I, ni cumplidos ni violados: ['0.01'])
- detección 'fallo' (I, α=0,05) = 1.000
- violaciones II: ninguna
- AUROC I rotorscope = 0.997 vs mejor referencia (rms) = 1.000; IC sup. de la diferencia = 0.000
- no supera a la mejor referencia → el valor está en la calibración y la abstención

Grupos del escenario II: 400N: 15 rodamientos; 0N_bola_11-15: 5 rodamientos

## Escenario I (intra-unidad) · n = 20 rodamientos · p_min = 0.0476

### Validez: FPR por ventana en test sano (media de FPR por rodamiento, IC bootstrap)

| método | α = 0.01 | α = 0.05 | α = 0.1 |
|---|---|---|---|
| rotorscope | no alcanzable (p mínimo 1/21) | 0.035 [0.012, 0.060] | 0.067 [0.035, 0.102] |
| rms | no alcanzable (p mínimo 1/21) | 0.030 [0.013, 0.050] | 0.068 [0.043, 0.095] |
| kurtosis | no alcanzable (p mínimo 1/21) | 0.027 [0.013, 0.042] | 0.093 [0.062, 0.127] |
| env_fixed | no alcanzable (p mínimo 1/21) | 0.023 [0.005, 0.043] | 0.087 [0.055, 0.123] |

### FPR por unidad (rodamientos sanos con alarma de grabación, Clopper-Pearson)

| método | α = 0.01 | α = 0.05 | α = 0.1 |
|---|---|---|---|
| rotorscope | 0/20 = 0.00 [0.00, 0.17] | 2/20 = 0.10 [0.01, 0.32] | 6/20 = 0.30 [0.12, 0.54] |
| rms | 0/20 = 0.00 [0.00, 0.17] | 2/20 = 0.10 [0.01, 0.32] | 7/20 = 0.35 [0.15, 0.59] |
| kurtosis | 0/20 = 0.00 [0.00, 0.17] | 1/20 = 0.05 [0.00, 0.25] | 8/20 = 0.40 [0.19, 0.64] |
| env_fixed | 0/20 = 0.00 [0.00, 0.17] | 3/20 = 0.15 [0.03, 0.38] | 7/20 = 0.35 [0.15, 0.59] |

### Detección por unidad con α = 0,05 (Clopper-Pearson) y AUROC por ventana (media por rodamiento, IC bootstrap)

| método | detección 'en desarrollo' | detección 'fallo' | AUROC sano vs 'en desarrollo' | AUROC sano vs 'fallo' |
|---|---|---|---|---|
| rotorscope | 20/20 = 1.00 [0.83, 1.00] | 20/20 = 1.00 [0.83, 1.00] | 0.998 [0.994, 1.000] | 0.997 [0.992, 1.000] |
| rms | 20/20 = 1.00 [0.83, 1.00] | 20/20 = 1.00 [0.83, 1.00] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| kurtosis | 16/20 = 0.80 [0.56, 0.94] | 15/20 = 0.75 [0.51, 0.91] | 0.841 [0.724, 0.946] | 0.819 [0.695, 0.931] |
| env_fixed | 12/20 = 0.60 [0.36, 0.81] | 13/20 = 0.65 [0.41, 0.85] | 0.674 [0.501, 0.830] | 0.738 [0.574, 0.885] |

### Comparación pareada (Rotorscope − referencia), por rodamiento

| referencia | estado | McNemar b/c (p exacto) | ΔAUROC [IC bootstrap pareado] |
|---|---|---|---|
| rms | developing | 0/0 (p = 1.000) | -0.002 [-0.006, 0.000] |
| rms | faulty | 0/0 (p = 1.000) | -0.003 [-0.008, 0.000] |
| kurtosis | developing | 4/0 (p = 0.125) | 0.157 [0.053, 0.271] |
| kurtosis | faulty | 5/0 (p = 0.062) | 0.178 [0.067, 0.302] |
| env_fixed | developing | 8/0 (p = 0.008) | 0.324 [0.167, 0.496] |
| env_fixed | faulty | 7/0 (p = 0.016) | 0.259 [0.111, 0.424] |

## Escenario II (entre unidades, leave-one-bearing-out) · n = 20 rodamientos · p_min = 0.0050

### Validez: FPR por ventana en test sano (media de FPR por rodamiento, IC bootstrap)

| método | α = 0.01 | α = 0.05 | α = 0.1 |
|---|---|---|---|
| rotorscope | 0.017 [0.000, 0.037] | 0.043 [0.005, 0.095] | 0.123 [0.037, 0.235] |
| rms | 0.052 [0.000, 0.153] | 0.097 [0.000, 0.237] | 0.107 [0.000, 0.257] |
| kurtosis | 0.023 [0.000, 0.068] | 0.055 [0.003, 0.140] | 0.082 [0.010, 0.187] |
| env_fixed | 0.022 [0.000, 0.055] | 0.097 [0.015, 0.198] | 0.145 [0.033, 0.285] |

### FPR por unidad (rodamientos sanos con alarma de grabación, Clopper-Pearson)

| método | α = 0.01 | α = 0.05 | α = 0.1 |
|---|---|---|---|
| rotorscope | 2/20 = 0.10 [0.01, 0.32] | 3/20 = 0.15 [0.03, 0.38] | 6/20 = 0.30 [0.12, 0.54] |
| rms | 1/20 = 0.05 [0.00, 0.25] | 2/20 = 0.10 [0.01, 0.32] | 3/20 = 0.15 [0.03, 0.38] |
| kurtosis | 1/20 = 0.05 [0.00, 0.25] | 2/20 = 0.10 [0.01, 0.32] | 3/20 = 0.15 [0.03, 0.38] |
| env_fixed | 2/20 = 0.10 [0.01, 0.32] | 4/20 = 0.20 [0.06, 0.44] | 5/20 = 0.25 [0.09, 0.49] |

### Detección por unidad con α = 0,05 (Clopper-Pearson) y AUROC por ventana (media por rodamiento, IC bootstrap)

| método | detección 'en desarrollo' | detección 'fallo' | AUROC sano vs 'en desarrollo' | AUROC sano vs 'fallo' |
|---|---|---|---|---|
| rotorscope | 9/20 = 0.45 [0.23, 0.68] | 12/20 = 0.60 [0.36, 0.81] | 0.786 [0.657, 0.896] | 0.830 [0.702, 0.939] |
| rms | 17/20 = 0.85 [0.62, 0.97] | 18/20 = 0.90 [0.68, 0.99] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| kurtosis | 15/20 = 0.75 [0.51, 0.91] | 12/20 = 0.60 [0.36, 0.81] | 0.841 [0.724, 0.946] | 0.819 [0.695, 0.931] |
| env_fixed | 7/20 = 0.35 [0.15, 0.59] | 9/20 = 0.45 [0.23, 0.68] | 0.674 [0.501, 0.830] | 0.738 [0.574, 0.885] |

### Comparación pareada (Rotorscope − referencia), por rodamiento

| referencia | estado | McNemar b/c (p exacto) | ΔAUROC [IC bootstrap pareado] |
|---|---|---|---|
| rms | developing | 0/8 (p = 0.008) | -0.214 [-0.343, -0.104] |
| rms | faulty | 1/7 (p = 0.070) | -0.170 [-0.298, -0.061] |
| kurtosis | developing | 1/7 (p = 0.070) | -0.056 [-0.155, 0.044] |
| kurtosis | faulty | 3/3 (p = 1.000) | 0.011 [-0.104, 0.121] |
| env_fixed | developing | 4/2 (p = 0.688) | 0.111 [-0.040, 0.273] |
| env_fixed | faulty | 5/2 (p = 0.453) | 0.092 [-0.087, 0.271] |

b = rodamientos que solo detecta Rotorscope; c = rodamientos que solo detecta la referencia.

## Figuras

- `fig1_envelope_outer.png` — espectro de envolvente, rodamiento 6 (pista externa), 'fallo'.
- `fig2_pvalues_time.png` — p-valores conformales en el tiempo (escenario I, rodamiento 6).
- `fig3_fpr_vs_alpha.png` — FPR empírico frente a α por escenario (Rotorscope).

## Qué NO demuestra este resultado

- La garantía conformal es marginal y por ventana, y solo bajo intercambiabilidad entre los sanos de calibración y los de test. No dice nada por máquina, por grabación, por hora ni con condiciones distintas.
- "Sin violación significativa" no prueba la garantía: con n ≈ 20 rodamientos (o menos por grupo) los IC son anchos y el test tiene poca potencia.
- Las ventanas de una grabación están correlacionadas; la alarma de grabación (≥ 3 de 30 ventanas) tiene un FPR por unidad mayor que α incluso con p-valores válidos (≈ 0,19 a α = 0,05 si fueran independientes).
- Es validación de nivel 1 (laboratorio, mismo banco). No demuestra el nivel 2 (otros bancos) ni el 3 (equipos industriales reales).
- Los fallos de Ottawa se aceleraron (sin sellos, sin grasa) y el estado 'fallo' es severo: la detección aquí no indica la sensibilidad a defectos incipientes en planta.
- En los rodamientos de bola (11–15) el sano se grabó a 400 N y sus estados 'en desarrollo' y 'fallo' a 0 N (DATA.md): en ellos la detección mezcla el fallo con el cambio de carga. En los rodamientos 7, 16, 17 y 20 la velocidad del estado 'fallo' difiere de la del sano en 11–310 rpm.
- Los scores no son probabilidades de fallo. No hay identificación del tipo de defecto (Paso 2).
- El escenario II no agrupa por modelo de rodamiento si la asignación modelo↔rodamiento no está verificada (ver DATA.md); en ese caso se agrupa por la condición de carga documentada.

## Anexo (2026-11-18, sin reevaluar)

Leído de `results/s1/metrics.json` (misma ejecución de `bench.final`; no se ha vuelto a evaluar).

### Detección del estado 'en desarrollo' por escenario (α = 0,05, alarma ≥ 3 de 30 ventanas, Clopper-Pearson 95 %)

| método | escenario I | escenario II |
|---|---|---|
| rotorscope | 20/20 = 1.00 [0.83, 1.00] | 9/20 = 0.45 [0.23, 0.68] |
| rms | 20/20 = 1.00 [0.83, 1.00] | 17/20 = 0.85 [0.62, 0.97] |
| kurtosis | 16/20 = 0.80 [0.56, 0.94] | 15/20 = 0.75 [0.51, 0.91] |
| env_fixed | 12/20 = 0.60 [0.36, 0.81] | 7/20 = 0.35 [0.15, 0.59] |

### Carga confundida en los rodamientos 11–15 (bola)

Los sanos H_11_0…H_15_0 se grabaron a 400 N y sus estados 'en desarrollo' y 'fallo' a 0 N (DATA.md). En estos 5 rodamientos, la detección de S1 no distingue el fallo del cambio de carga. Las cifras de S1 los incluyen (n = 20). Desde PROTOCOL_v2 (Paso 2) se excluyen del análisis principal y se reportan aparte como "confundidos". metrics.json no guarda resultados por rodamiento, así que aquí no se recalcula S1 sin ellos.
