# Rotorscope · S9 — ¿Cuántos datos sanos necesita una máquina nueva?

Protocolo: `PROTOCOL.md` §S9 (PROTOCOL_v7), commit `6042956cdae3c27b319bed9e108933e502831b9b`. API tal cual (línea base con los PRIMEROS datos sanos, mitad ajusta y mitad calibra; decisión = p de Rüger < α = 5 %). FPR = decisiones sanas con alarma, media por unidad, IC 95 % por bootstrap de unidades (2000 réplicas, semilla 20261124). Regla 10: cumple solo sin violación, con valor puntual ≤ 10 % y ≥ 10 unidades. **Descriptivo, sin GO/NO-GO.**

## Resultado principal: cantidad mínima con la que se cumple la regla 10

| banco | combinado (por defecto) | RMS | envolvente (SK) | Mahalanobis |
|---|---|---|---|---|
| IMS | potencia insuficiente | potencia insuficiente | potencia insuficiente | potencia insuficiente |
| Ottawa-I | no alcanzable | **8 s** | **8 s** | **8 s** |
| Paderborn-C | potencia insuficiente | potencia insuficiente | potencia insuficiente | potencia insuficiente |

## Falsas alarmas por cantidad de datos sanos

### IMS (unidad de la rejilla: h)

| detector | aprendizaje | ventanas de calibración | unidades | FPR por decisión [IC] | FPR por ventana [IC] | veredicto |
|---|---|---|---|---|---|---|
| combinado (por defecto) | 1 h | 30–65 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| combinado (por defecto) | 2 h | 125 | 2 | 33,4 % [0,1; 66,7] | 42,4 % [11,1; 73,8] | potencia insuficiente |
| combinado (por defecto) | 4 h | 120–230 | 8 | 7,0 % [0,0; 21,1] | 10,4 % [1,2; 25,7] | potencia insuficiente |
| combinado (por defecto) | 8 h | 240–355 | 8 | 4,7 % [0,0; 14,2] | 8,6 % [1,1; 20,9] | potencia insuficiente |
| combinado (por defecto) | 16 h | 480–595 | 8 | 0,6 % [0,0; 1,8] | 5,2 % [1,6; 11,0] | potencia insuficiente |
| RMS | 1 h | 65 | 2 | 50,1 % [7,5; 92,6] | 57,9 % [30,9; 84,9] | violación |
| RMS | 2 h | 60–125 | 8 | 11,4 % [0,0; 34,1] | 12,9 % [0,9; 33,3] | potencia insuficiente |
| RMS | 4 h | 120–230 | 8 | 9,5 % [0,0; 28,4] | 12,3 % [0,5; 32,0] | potencia insuficiente |
| RMS | 8 h | 240–355 | 8 | 8,7 % [0,0; 25,9] | 11,5 % [0,4; 29,0] | potencia insuficiente |
| RMS | 16 h | 480–595 | 8 | 2,6 % [0,0; 7,9] | 7,3 % [0,9; 17,4] | potencia insuficiente |
| envolvente (SK) | 1 h | 65 | 2 | 0,0 % [0,0; 0,0] | 1,3 % [0,2; 2,4] | potencia insuficiente |
| envolvente (SK) | 2 h | 60–125 | 8 | 0,0 % [0,0; 0,0] | 2,0 % [0,6; 3,6] | potencia insuficiente |
| envolvente (SK) | 4 h | 120–230 | 8 | 0,0 % [0,0; 0,0] | 1,7 % [0,3; 3,6] | potencia insuficiente |
| envolvente (SK) | 8 h | 240–355 | 8 | 0,0 % [0,0; 0,0] | 2,1 % [0,8; 3,6] | potencia insuficiente |
| envolvente (SK) | 16 h | 480–595 | 8 | 0,0 % [0,0; 0,0] | 2,5 % [0,8; 4,5] | potencia insuficiente |
| Mahalanobis | 1 h | 65 | 2 | 0,0 % [0,0; 0,0] | 1,2 % [0,0; 2,4] | potencia insuficiente |
| Mahalanobis | 2 h | 60–125 | 8 | 12,4 % [0,0; 36,3] | 16,9 % [3,4; 39,3] | potencia insuficiente |
| Mahalanobis | 4 h | 120–230 | 8 | 0,0 % [0,0; 0,0] | 7,4 % [2,8; 13,6] | potencia insuficiente |
| Mahalanobis | 8 h | 240–355 | 8 | 0,1 % [0,0; 0,3] | 9,4 % [2,2; 22,4] | potencia insuficiente |
| Mahalanobis | 16 h | 480–595 | 8 | 0,6 % [0,0; 1,5] | 14,0 % [4,4; 26,8] | potencia insuficiente |

### Ottawa-I (unidad de la rejilla: s)

| detector | aprendizaje | ventanas de calibración | unidades | FPR por decisión [IC] | FPR por ventana [IC] | veredicto |
|---|---|---|---|---|---|---|
| combinado (por defecto) | 1 s | 0 | — | — | — | no alcanzable (baseline_too_short) |
| combinado (por defecto) | 2 s | 0 | — | — | — | no alcanzable (baseline_too_short) |
| combinado (por defecto) | 4 s | 20 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| combinado (por defecto) | 6 s | 30 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| combinado (por defecto) | 8 s | 40 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| RMS | 1 s | 0 | — | — | — | no alcanzable (baseline_too_short) |
| RMS | 2 s | 0 | — | — | — | no alcanzable (baseline_too_short) |
| RMS | 4 s | 20 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| RMS | 6 s | 30 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| RMS | 8 s | 40 | 15 | 0,0 % [0,0; 0,0] | 0,7 % [0,0; 2,0] | cumple |
| envolvente (SK) | 1 s | 0 | — | — | — | no alcanzable (baseline_too_short) |
| envolvente (SK) | 2 s | 0 | — | — | — | no alcanzable (baseline_too_short) |
| envolvente (SK) | 4 s | 20 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| envolvente (SK) | 6 s | 30 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| envolvente (SK) | 8 s | 40 | 15 | 0,0 % [0,0; 0,0] | 6,0 % [2,0; 10,7] | cumple |
| Mahalanobis | 1 s | 0 | — | — | — | no alcanzable (baseline_too_short) |
| Mahalanobis | 2 s | 0 | — | — | — | no alcanzable (baseline_too_short) |
| Mahalanobis | 4 s | 20 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| Mahalanobis | 6 s | 30 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| Mahalanobis | 8 s | 40 | 15 | 0,0 % [0,0; 0,0] | 3,3 % [0,0; 8,0] | cumple |

### Paderborn-C (unidad de la rejilla: s)

| detector | aprendizaje | ventanas de calibración | unidades | FPR por decisión [IC] | FPR por ventana [IC] | veredicto |
|---|---|---|---|---|---|---|
| combinado (por defecto) | 4 s | 20–21 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| combinado (por defecto) | 8 s | 40–41 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| combinado (por defecto) | 12 s | 60–61 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| combinado (por defecto) | 16 s | 80–81 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| combinado (por defecto) | 24 s | 120–121 | 6 | 4,2 % [0,0; 12,5] | 10,5 % [5,3; 19,1] | potencia insuficiente |
| combinado (por defecto) | 32 s | 160–161 | 6 | 4,2 % [0,0; 12,5] | 7,8 % [3,4; 15,9] | potencia insuficiente |
| combinado (por defecto) | 40 s | 200–203 | 6 | 4,2 % [0,0; 12,5] | 8,1 % [3,5; 15,9] | potencia insuficiente |
| combinado (por defecto) | 48 s | 240–243 | 6 | 0,8 % [0,0; 2,5] | 5,9 % [4,2; 8,5] | potencia insuficiente |
| combinado (por defecto) | 56 s | 280–283 | 6 | 0,0 % [0,0; 0,0] | 5,9 % [4,0; 8,3] | potencia insuficiente |
| RMS | 4 s | 20–21 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| RMS | 8 s | 40–41 | 6 | 3,3 % [0,0; 10,0] | 11,2 % [4,9; 21,3] | potencia insuficiente |
| RMS | 12 s | 60–61 | 6 | 5,0 % [0,0; 15,0] | 8,7 % [3,7; 18,1] | potencia insuficiente |
| RMS | 16 s | 80–81 | 6 | 4,2 % [0,0; 12,5] | 9,8 % [4,2; 19,1] | potencia insuficiente |
| RMS | 24 s | 120–121 | 6 | 4,2 % [0,0; 12,5] | 9,7 % [4,3; 18,7] | potencia insuficiente |
| RMS | 32 s | 160–161 | 6 | 5,0 % [0,0; 15,0] | 9,5 % [3,9; 19,0] | potencia insuficiente |
| RMS | 40 s | 200–203 | 6 | 5,0 % [0,0; 15,0] | 9,6 % [4,0; 19,2] | potencia insuficiente |
| RMS | 48 s | 240–243 | 6 | 2,5 % [0,0; 7,5] | 6,5 % [3,8; 10,9] | potencia insuficiente |
| RMS | 56 s | 280–283 | 6 | 2,5 % [0,0; 7,5] | 6,7 % [4,2; 10,5] | potencia insuficiente |
| envolvente (SK) | 4 s | 20–21 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| envolvente (SK) | 8 s | 40–41 | 6 | 0,0 % [0,0; 0,0] | 4,7 % [3,7; 5,8] | potencia insuficiente |
| envolvente (SK) | 12 s | 60–61 | 6 | 0,0 % [0,0; 0,0] | 6,4 % [5,4; 7,2] | potencia insuficiente |
| envolvente (SK) | 16 s | 80–81 | 6 | 0,0 % [0,0; 0,0] | 5,9 % [4,2; 7,2] | potencia insuficiente |
| envolvente (SK) | 24 s | 120–121 | 6 | 0,0 % [0,0; 0,0] | 6,0 % [4,9; 7,5] | potencia insuficiente |
| envolvente (SK) | 32 s | 160–161 | 6 | 0,0 % [0,0; 0,0] | 5,0 % [4,3; 6,0] | potencia insuficiente |
| envolvente (SK) | 40 s | 200–203 | 6 | 0,0 % [0,0; 0,0] | 4,9 % [4,0; 6,0] | potencia insuficiente |
| envolvente (SK) | 48 s | 240–243 | 6 | 0,0 % [0,0; 0,0] | 5,3 % [4,1; 6,7] | potencia insuficiente |
| envolvente (SK) | 56 s | 280–283 | 6 | 0,0 % [0,0; 0,0] | 5,6 % [4,0; 7,4] | potencia insuficiente |
| Mahalanobis | 4 s | 20–21 | — | — | — | no alcanzable (n_cal_below_api_minimum) |
| Mahalanobis | 8 s | 40–41 | 6 | 1,7 % [0,0; 5,0] | 11,3 % [6,0; 19,7] | potencia insuficiente |
| Mahalanobis | 12 s | 60–61 | 6 | 0,8 % [0,0; 2,5] | 9,9 % [5,6; 17,3] | potencia insuficiente |
| Mahalanobis | 16 s | 80–81 | 6 | 3,3 % [0,0; 10,0] | 10,3 % [4,9; 20,0] | potencia insuficiente |
| Mahalanobis | 24 s | 120–121 | 6 | 4,2 % [0,0; 12,5] | 9,9 % [4,4; 19,5] | potencia insuficiente |
| Mahalanobis | 32 s | 160–161 | 6 | 3,3 % [0,0; 10,0] | 8,8 % [4,3; 17,0] | potencia insuficiente |
| Mahalanobis | 40 s | 200–203 | 6 | 2,5 % [0,0; 7,5] | 9,0 % [4,7; 16,9] | potencia insuficiente |
| Mahalanobis | 48 s | 240–243 | 6 | 1,7 % [0,0; 5,0] | 7,6 % [4,6; 12,7] | potencia insuficiente |
| Mahalanobis | 56 s | 280–283 | 6 | 2,5 % [0,0; 7,5] | 7,1 % [4,3; 11,7] | potencia insuficiente |

## Detección

### Ottawa-I: rodamientos con alarma (tramo 9–10 s)

| detector | aprendizaje | 'en desarrollo' | 'fallo' | 'fallo' frente al máximo de la rejilla [IC] |
|---|---|---|---|---|
| envolvente (SK) | 8 s | 9/15 | 6/15 | 0,0 % [0,0; 0,0] |
| Mahalanobis | 8 s | 14/15 | 14/15 | 0,0 % [0,0; 0,0] |
| RMS | 8 s | 15/15 | 15/15 | 0,0 % [0,0; 0,0] |

### IMS: antelación del aviso mantenido (4 rodamientos que fallan) y falsas alarmas por 100 h

| detector | aprendizaje | antelación mantenida por rodamiento (h) | con aviso mantenido | falsas alarmas por 100 h en la fase sana [IC Garwood] |
|---|---|---|---|---|
| combinado (por defecto) | 2 h | 1st_test/B3: 276,6, 1st_test/B4: 276,6 | 2/2 | 7,04 [4,3; 10,88] (20 en 283,9 h) |
| combinado (por defecto) | 4 h | 1st_test/B3: 276,6, 1st_test/B4: 276,6, 2nd_test/B1: 72,3, 3rd_test/B3: 0 | 3/4 | 1,32 [0,78; 2,08] (18 en 1368,3 h) |
| combinado (por defecto) | 8 h | 1st_test/B3: 276,6, 1st_test/B4: 276,6, 2nd_test/B1: 73,7, 3rd_test/B3: 0 | 3/4 | 1,17 [0,67; 1,9] (16 en 1368,3 h) |
| combinado (por defecto) | 16 h | 1st_test/B3: 276,6, 1st_test/B4: 276,6, 2nd_test/B1: 74,7, 3rd_test/B3: 0 | 3/4 | 0,22 [0,05; 0,64] (3 en 1368,3 h) |
| envolvente (SK) | 1 h | 1st_test/B3: 0, 1st_test/B4: 0 | 0/2 | 0 [0; 1,3] (0 en 283,9 h) |
| envolvente (SK) | 2 h | 1st_test/B3: 0,2, 1st_test/B4: 0, 2nd_test/B1: 0, 3rd_test/B3: 0 | 1/4 | 0 [0; 0,27] (0 en 1368,3 h) |
| envolvente (SK) | 4 h | 1st_test/B3: 0, 1st_test/B4: 0, 2nd_test/B1: 45,3, 3rd_test/B3: 0 | 1/4 | 0 [0; 0,27] (0 en 1368,3 h) |
| envolvente (SK) | 8 h | 1st_test/B3: 0, 1st_test/B4: 0, 2nd_test/B1: 46,3, 3rd_test/B3: 0 | 1/4 | 0 [0; 0,27] (0 en 1368,3 h) |
| envolvente (SK) | 16 h | 1st_test/B3: 0, 1st_test/B4: 0, 2nd_test/B1: 46,5, 3rd_test/B3: 0 | 1/4 | 0 [0; 0,27] (0 en 1368,3 h) |
| Mahalanobis | 1 h | 1st_test/B3: 77, 1st_test/B4: 12,5 | 2/2 | 0 [0; 1,3] (0 en 283,9 h) |
| Mahalanobis | 2 h | 1st_test/B3: 274,5, 1st_test/B4: 270,8, 2nd_test/B1: 46,5, 3rd_test/B3: 0 | 3/4 | 3,87 [2,9; 5,07] (53 en 1368,3 h) |
| Mahalanobis | 4 h | 1st_test/B3: 80,4, 1st_test/B4: 198,3, 2nd_test/B1: 62, 3rd_test/B3: 0 | 3/4 | 0 [0; 0,27] (0 en 1368,3 h) |
| Mahalanobis | 8 h | 1st_test/B3: 80,4, 1st_test/B4: 273, 2nd_test/B1: 63,5, 3rd_test/B3: 0 | 3/4 | 0,07 [0; 0,41] (1 en 1368,3 h) |
| Mahalanobis | 16 h | 1st_test/B3: 128,8, 1st_test/B4: 205,1, 2nd_test/B1: 67,2, 3rd_test/B3: 0 | 3/4 | 0,29 [0,08; 0,75] (4 en 1368,3 h) |
| RMS | 1 h | 1st_test/B3: 276,6, 1st_test/B4: 276,6 | 2/2 | 10,92 [7,42; 15,5] (31 en 283,9 h) |
| RMS | 2 h | 1st_test/B3: 276,6, 1st_test/B4: 276,6, 2nd_test/B1: 73,7, 3rd_test/B3: 0 | 3/4 | 1,97 [1,3; 2,87] (27 en 1368,3 h) |
| RMS | 4 h | 1st_test/B3: 276,6, 1st_test/B4: 276,6, 2nd_test/B1: 73,7, 3rd_test/B3: 0 | 3/4 | 1,68 [1,07; 2,52] (23 en 1368,3 h) |
| RMS | 8 h | 1st_test/B3: 276,6, 1st_test/B4: 276,6, 2nd_test/B1: 74,3, 3rd_test/B3: 0 | 3/4 | 1,53 [0,95; 2,35] (21 en 1368,3 h) |
| RMS | 16 h | 1st_test/B3: 276,6, 1st_test/B4: 276,6, 2nd_test/B1: 74,7, 3rd_test/B3: 0 | 3/4 | 0,73 [0,35; 1,34] (10 en 1368,3 h) |

## Límites

- Paderborn-C (6 sanos) e IMS (8 que no fallan) no pueden llegar a 'cumple' por la regla 10 (< 10 unidades): declarado antes de ejecutar.
- Ottawa: una sola grabación sana de 10 s por rodamiento; el combinado necesitaría 24 s (no alcanzable).
- Paderborn: se supone que la numeración de las mediciones es el orden temporal. Sin detección (los dañados no tienen historia sana).
- IMS: snapshots de 1 s cada 10 min; los 4 rodamientos de un ensayo no son independientes.
- Mediciones de Paderborn omitidas (ilegibles o ausentes): 0.

Por unidad: `per_unit.parquet`; por decisión: `per_decision.parquet`; por ventana: `per_window.parquet`; IMS por rodamiento: `ims_bearings.parquet`; estado de cada punto: `status.parquet`.
