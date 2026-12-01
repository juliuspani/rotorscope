# BENCHMARK v3 — Rotorscope

Generado por `scripts/make_benchmark.py` a partir de `results/` (ningún número escrito a mano). Commits de evaluación: S1 `942e73e`, S2 `9b3123d`, S3 `e7550a6`, S4 `1f2eadd`, S5 `4dbe1e1`. Protocolos: `PROTOCOL.md` v1–v5.

Datos de test: Ottawa (UORED-VAFCLS, CC BY 4.0), 20 rodamientos con grabaciones sano / en desarrollo / fallo de 10 s. **Análisis principal: rodamientos 1–10 y 16–20 (n = 15)**; los de bola 11–15 tienen la carga confundida con el fallo y se reportan aparte en `results/s3/report.md`. Desarrollo: CWRU. Unidad independiente: el rodamiento. IC 95 %: bootstrap por rodamiento (2000 réplicas, semilla 20261118) o Clopper-Pearson para proporciones de rodamientos.

**Veredictos de los protocolos:** S1 REVISAR · S2 REVISAR · S3 GO.

**Paderborn (S4):** detección REVISAR · identificación REVISAR (sección más abajo).

## Hipótesis

- Detección: los p-valores conformales son válidos (P(p ≤ α) ≤ α, marginal y por ventana) si las ventanas sanas de calibración y de test son intercambiables. En el escenario I (mismo rodamiento y misma grabación de 10 s: la calibración es [4, 6) s y el test sano [7, 10) s) es plausible; en el II (rodamiento nuevo) depende de que los rodamientos sanos sean intercambiables entre sí.
- La alarma por grabación calibrada (C3) es válida por grabación si los rodamientos sanos son intercambiables.
- Identificación: la velocidad registrada en el fichero es la real y la geometría es la de las fuentes citadas.
- Las puntuaciones no son probabilidades.

## Detección

### Intra-unidad (escenario I: calibrado con el mismo rodamiento sano)

| método | n | FPR por ventana, α = 0,05 | FPR por unidad (≥ 3 de 30) | detecta 'en desarrollo' | detecta 'fallo' | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) |
|---|---|---|---|---|---|---|---|
| Mahalanobis S1 | 15 | 0,03 [0,01; 0,05] | 1/15 (0,07 [0,00; 0,32]) | 15/15 (1,00 [0,78; 1,00]) | 15/15 (1,00 [0,78; 1,00]) | 0,99 [0,98; 1,00] | 1,00 [1,00; 1,00] |
| RMS relativo | 15 | 0,03 [0,01; 0,06] | 2/15 (0,13 [0,02; 0,40]) | 15/15 (1,00 [0,78; 1,00]) | 15/15 (1,00 [0,78; 1,00]) | 0,98 [0,97; 0,99] | 1,00 [1,00; 1,00] |
| **Bonferroni RMS + Mahalanobis (S3)** | 15 | no alcanzable | 0/15 (0,00 [0,00; 0,22]) | 0/15 (0,00 [0,00; 0,22]) | 0/15 (0,00 [0,00; 0,22]) | 0,97 [0,96; 0,98] | — |
| curtosis | 15 | 0,03 [0,01; 0,04] | 1/15 (0,07 [0,00; 0,32]) | 12/15 (0,80 [0,52; 0,96]) | 12/15 (0,80 [0,52; 0,96]) | 0,89 [0,79; 0,97] | 0,90 [0,79; 0,98] |
| envolvente, banda por SK | 15 | 0,05 [0,03; 0,07] | 2/15 (0,13 [0,02; 0,40]) | 10/15 (0,67 [0,38; 0,88]) | 9/15 (0,60 [0,32; 0,84]) | 0,65 [0,46; 0,83] | 0,66 [0,46; 0,84] |
| envolvente, banda fija | 15 | 0,02 [0,00; 0,05] | 2/15 (0,13 [0,02; 0,40]) | 8/15 (0,53 [0,27; 0,79]) | 9/15 (0,60 [0,32; 0,84]) | 0,74 [0,54; 0,91] | 0,74 [0,55; 0,92] |
| XGBoost source-only | 15 | 0,03 [0,01; 0,05] | 2/15 (0,13 [0,02; 0,40]) | 8/15 (0,53 [0,27; 0,79]) | 6/15 (0,40 [0,16; 0,68]) | 0,65 [0,48; 0,81] | 0,66 [0,48; 0,82] |

Comparación pareada del combinado frente a cada método ('fallo'): ΔAUROC sobre p-valores (combinado − método) y McNemar exacto sobre la alarma de grabación (b = solo alarma el combinado; c = solo el otro).

| frente a | ΔAUROC p [IC 95 %] | McNemar b/c | p |
|---|---|---|---|
| Mahalanobis S1 | -0,02 [-0,03; -0,01] | 0/15 | 0,000 |
| RMS relativo | -0,01 [-0,02; -0,00] | 0/15 | 0,000 |
| curtosis | 0,08 [-0,00; 0,18] | 0/12 | 0,000 |
| envolvente, banda por SK | 0,32 [0,14; 0,51] | 0/9 | 0,004 |
| envolvente, banda fija | 0,23 [0,05; 0,43] | 0/9 | 0,004 |
| XGBoost source-only | 0,32 [0,16; 0,49] | 0/6 | 0,031 |

En I el combinado tiene p mínima 2/21 = 0,095: con α = 0,05 no puede alarmar ("no alcanzable"). El combinado de Bonferroni necesita **n_cal ≥ 2/α − 1 ventanas sanas de calibración (39 para α = 0,05)**. En Ottawa-I solo hay 20 (2 s de calibración en una grabación sana de 10 s con ventanas de 0,1 s): es inalcanzable por el diseño del dataset, no por el método. No se cambia α (decisión de Julián, 2026-11-18).

### Entre unidades (escenario II: rodamiento nuevo, calibrado con los demás)

| método | n | FPR por ventana, α = 0,05 | FPR por unidad (C3, α_rec = 0,10) | detecta 'en desarrollo' (C3) | detecta 'fallo' (C3) | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) |
|---|---|---|---|---|---|---|---|
| Mahalanobis S1 | 15 | 0,04 [0,00; 0,11] | 1/15 (0,07 [0,00; 0,32]) | 7/15 (0,47 [0,21; 0,73]) | 7/15 (0,47 [0,21; 0,73]) | 0,92 [0,83; 0,99] | 0,92 [0,83; 0,99] |
| RMS relativo | 15 | 0,06 [0,00; 0,18] | 1/15 (0,07 [0,00; 0,32]) | 13/15 (0,87 [0,60; 0,98]) | 13/15 (0,87 [0,60; 0,98]) | 1,00 [1,00; 1,00] | 1,00 [1,00; 1,00] |
| **Bonferroni RMS + Mahalanobis (S3)** | 15 | 0,05 [0,00; 0,10] | 1/15 (0,07 [0,00; 0,32]) | 13/15 (0,87 [0,60; 0,98]) | 15/15 (1,00 [0,78; 1,00]) | 1,00 [0,99; 1,00] | — |
| curtosis | 15 | 0,05 [0,00; 0,15] | 1/15 (0,07 [0,00; 0,32]) | 8/15 (0,53 [0,27; 0,79]) | 6/15 (0,40 [0,16; 0,68]) | 0,90 [0,79; 0,98] | 0,90 [0,79; 0,98] |
| envolvente, banda por SK | 15 | 0,03 [0,00; 0,07] | 0/15 (0,00 [0,00; 0,22]) | 7/15 (0,47 [0,21; 0,73]) | 5/15 (0,33 [0,12; 0,62]) | 0,76 [0,58; 0,92] | 0,76 [0,58; 0,92] |
| envolvente, banda fija | 15 | 0,07 [0,00; 0,17] | 1/15 (0,07 [0,00; 0,32]) | 2/15 (0,13 [0,02; 0,40]) | 2/15 (0,13 [0,02; 0,40]) | 0,74 [0,55; 0,92] | 0,74 [0,55; 0,92] |
| XGBoost source-only | 15 | 0,07 [0,02; 0,13] | 1/15 (0,07 [0,00; 0,32]) | 4/15 (0,27 [0,08; 0,55]) | 5/15 (0,33 [0,12; 0,62]) | 0,65 [0,48; 0,82] | 0,66 [0,48; 0,82] |

Comparación pareada del combinado frente a cada método ('fallo'): ΔAUROC sobre p-valores (combinado − método) y McNemar exacto sobre la alarma de grabación (b = solo alarma el combinado; c = solo el otro).

| frente a | ΔAUROC p [IC 95 %] | McNemar b/c | p |
|---|---|---|---|
| Mahalanobis S1 | 0,07 [0,01; 0,16] | 8/0 | 0,008 |
| RMS relativo | -0,00 [-0,01; 0,00] | 2/0 | 0,500 |
| curtosis | 0,10 [0,02; 0,20] | 9/0 | 0,004 |
| envolvente, banda por SK | 0,24 [0,08; 0,42] | 10/0 | 0,002 |
| envolvente, banda fija | 0,25 [0,08; 0,45] | 13/0 | 0,000 |
| XGBoost source-only | 0,34 [0,18; 0,52] | 10/0 | 0,002 |

## Identificación (tipo de defecto)

Ottawa, análisis principal, grabaciones 'en desarrollo' y 'fallo' con la alarma de S1. La regla C1 se motivó al ver los errores de S2: su re-evaluación **no es independiente** (la prueba independiente será Paderborn).

| política | n rodamientos | cobertura | precisión condicionada | 'siempre diagnosticar' |
|---|---|---|---|---|
| S2 física con abstención (PROTOCOL_v2) | 15 | 0,33 [0,13; 0,53] | 0,60 [0,00; 0,91] | 0,33 [0,13; 0,53] |
| S2 + regla C1 'any' — *no independiente* | 15 | 0,00 [0,00; 0,00] | — (no diagnostica) | 0,47 [0,23; 0,70] |
| S2 + regla C1 'exclude' — *no independiente* | 15 | 0,37 [0,17; 0,57] | 0,36 [0,09; 0,75] | 0,47 [0,23; 0,70] |

XGBoost source-only (solo pista interna y externa, rodamientos 1–10, n = 10; sin abstención): exactitud 0,50 [0,20; 0,80]; S2 'siempre diagnosticar' en las mismas grabaciones 0,40 [0,15; 0,65]; diferencia pareada 0,10 [-0,40; 0,55]. Predicciones del XGBoost: {'normal': 0, 'inner': 20, 'outer': 0}.

## Severidad ordinal

Proporción de rodamientos con mediana sano < en desarrollo < fallo. **No es una severidad calibrada.**

| método | intra-unidad (I), sobre p-valor | entre unidades (II), sobre p-valor | I, sobre score | II, sobre score |
|---|---|---|---|---|
| Mahalanobis S1 | 1/15 (0,07 [0,00; 0,32]) | 5/15 (0,33 [0,12; 0,62]) | 10/15 (0,67 [0,38; 0,88]) | 5/15 (0,33 [0,12; 0,62]) |
| RMS relativo | 0/15 (0,00 [0,00; 0,22]) | 1/15 (0,07 [0,00; 0,32]) | 8/15 (0,53 [0,27; 0,79]) | 8/15 (0,53 [0,27; 0,79]) |
| **Bonferroni RMS + Mahalanobis (S3)** | 0/15 (0,00 [0,00; 0,22]) | 2/15 (0,13 [0,02; 0,40]) | — | — |
| curtosis | 2/15 (0,13 [0,02; 0,40]) | 6/15 (0,40 [0,16; 0,68]) | 7/15 (0,47 [0,21; 0,73]) | 7/15 (0,47 [0,21; 0,73]) |
| envolvente, banda por SK | 1/15 (0,07 [0,00; 0,32]) | 5/15 (0,33 [0,12; 0,62]) | 4/15 (0,27 [0,08; 0,55]) | 5/15 (0,33 [0,12; 0,62]) |
| envolvente, banda fija | 1/15 (0,07 [0,00; 0,32]) | 3/15 (0,20 [0,04; 0,48]) | 3/15 (0,20 [0,04; 0,48]) | 3/15 (0,20 [0,04; 0,48]) |
| XGBoost source-only | 1/15 (0,07 [0,00; 0,32]) | 2/15 (0,13 [0,02; 0,40]) | 2/15 (0,13 [0,02; 0,40]) | 2/15 (0,13 [0,02; 0,40]) |

## Modos de uso

**Modo principal (validado en los dos bancos): línea base de la propia máquina.** El detector se calibra con la historia sana de la MISMA máquina en la MISMA condición (Ottawa escenario I; Paderborn escenario C).
- Ottawa-I (15 rodamientos): FPR por ventana con α = 0,05 de Mahalanobis 0,03 [0,01; 0,05], RMS 0,03 [0,01; 0,06]; violaciones: ninguna.
- Paderborn-C (6 rodamientos sanos, 4 condiciones): FPR por ventana del combinado con α = 0,05 = 1500 rpm · 0,7 Nm · 1000 N 0,05 [0,03; 0,07]; 900 rpm · 0,7 Nm · 1000 N 0,06 [0,04; 0,08]; 1500 rpm · 0,1 Nm · 1000 N 0,06 [0,02; 0,14]; 1500 rpm · 0,7 Nm · 400 N 0,09 [0,04; 0,15]; violaciones: ninguna.

**Modo entre máquinas (línea base de OTRAS máquinas o de otra condición): NO validado — experimental, no recomendado.**
- Ottawa-II salió bien con la regla de S3 (con la regla vigente, v8: compatible con lo prometido) (alarma por grabación C3 del combinado: falsas alarmas 1/15 (0,07 [0,00; 0,32]), detecta 'fallo' 15/15 (1,00 [0,78; 1,00])).
- Paderborn-A/B falló: con la calibración en otros 2 rodamientos sanos, el combinado dio alarma en 0,98 [0,93; 1,00] de las mediciones de rodamientos sanos nuevos (A, 1500 rpm · 0,7 Nm · 1000 N), y en B los 12 pares de condiciones violan la validez. La recalibración en la condición nueva no lo arregla.
- La API deberá avisar cuando la línea base no sea de la misma máquina y condición.

**Qué aporta Rotorscope:** calibrar cualquier detector frente a la historia sana de la máquina (p-valores conformales con hipótesis explícitas), avisar cuando se usa fuera de su validez y abstenerse en la identificación. No es un detector superior.
- En Paderborn el mejor detector fue la **envolvente con banda por curtosis espectral** (A, 1500 rpm · 0,7 Nm · 1000 N: AUROC p en daño real 0,94 [0,80; 1,00], FPR por medición 0,00 [0,00; 0,00]), no el combinado de Rotorscope.

## Paderborn (banco independiente, Paso 4)

Generado desde `results/s4` (commit de evaluación `1f2eadd`, `PROTOCOL.md` v4). KAt Bearing DataCenter (Universität Paderborn, CC BY-NC 4.0): 32 rodamientos 6203 — 6 sanos (1 línea base, 2 calibración, 3 test), 12 con daño artificial y 14 con daño real —, 4 condiciones, 20 mediciones de 4 s por rodamiento y condición. IC 95 %: bootstrap jerárquico (rodamientos y mediciones). Alarma por medición con α = 0,05.

**Veredictos S4:** detección REVISAR · identificación REVISAR.

### Detección · A, misma condición (1500 rpm · 0,7 Nm · 1000 N)

| método | FPR por ventana, α = 0,05 (3 sanos) | FPR por medición | detecta daño artificial (12) | detecta daño real (14) | AUROC p artificial | AUROC p real |
|---|---|---|---|---|---|---|
| Mahalanobis S1 | 0,22 [0,00; 0,61] | 0,67 [0,00; 1,00] | 0,16 [0,00; 0,40] | 0,54 [0,29; 0,79] | 0,37 [0,00; 1,00] | 0,50 [0,15; 1,00] |
| RMS relativo | 0,15 [0,00; 0,43] | 0,32 [0,00; 0,93] | 0,17 [0,00; 0,42] | 0,44 [0,20; 0,69] | 0,67 [0,13; 1,00] | 0,69 [0,26; 0,98] |
| **Bonferroni RMS + Mahalanobis (S3)** | 0,12 [0,00; 0,31] | 0,98 [0,93; 1,00] **violación** | 0,27 [0,04; 0,52] | 0,85 [0,66; 0,99] | 0,14 [0,03; 0,26] | 0,43 [0,33; 0,50] |
| curtosis | 0,00 [0,00; 0,01] | 0,00 [0,00; 0,00] | 0,02 [0,00; 0,07] | 0,00 [0,00; 0,00] | 0,46 [0,17; 0,71] | 0,33 [0,00; 0,51] |
| envolvente, banda por SK | 0,00 [0,00; 0,00] | 0,00 [0,00; 0,00] | 0,07 [0,00; 0,20] | 0,61 [0,38; 0,85] | 0,96 [0,85; 1,00] | 0,94 [0,80; 1,00] |
| envolvente, banda fija | 0,01 [0,00; 0,04] | 0,00 [0,00; 0,00] | 0,33 [0,08; 0,67] | 0,37 [0,14; 0,63] | 0,81 [0,50; 1,00] | 0,83 [0,52; 1,00] |
| XGBoost source-only | 0,31 [0,08; 0,56] **violación** | 0,67 [0,00; 1,00] | 0,23 [0,04; 0,45] | 0,21 [0,00; 0,43] | 0,28 [0,02; 0,63] | 0,15 [0,02; 0,36] |

### Detección del combinado en cada condición y escenario

| escenario | calibrado en → probado en | FPR por ventana, α = 0,05 | FPR por medición | detecta daño real |
|---|---|---|---|---|
| A | 1500 rpm · 0,7 Nm · 1000 N | 0,12 [0,00; 0,31] | 0,98 [0,93; 1,00] **violación** | 0,85 [0,66; 0,99] |
| A | 900 rpm · 0,7 Nm · 1000 N | 0,28 [0,02; 0,48] | 0,97 [0,90; 1,00] **violación** | 0,66 [0,39; 0,87] |
| A | 1500 rpm · 0,1 Nm · 1000 N | 0,20 [0,00; 0,57] | 0,98 [0,93; 1,00] **violación** | 0,86 [0,64; 1,00] |
| A | 1500 rpm · 0,7 Nm · 400 N | 0,09 [0,00; 0,21] | 0,80 [0,55; 1,00] **violación** | 0,74 [0,50; 0,94] |
| B | 1500 rpm · 0,7 Nm · 1000 N → 900 rpm · 0,7 Nm · 1000 N | 0,71 [0,15; 1,00] **violación** | 0,78 [0,37; 1,00] **violación** | 0,83 [0,64; 0,97] |
| B | 1500 rpm · 0,7 Nm · 1000 N → 1500 rpm · 0,1 Nm · 1000 N | 0,19 [0,00; 0,50] | 0,98 [0,93; 1,00] **violación** | 0,86 [0,64; 1,00] |
| B | 1500 rpm · 0,7 Nm · 1000 N → 1500 rpm · 0,7 Nm · 400 N | 0,16 [0,01; 0,26] | 0,82 [0,58; 1,00] **violación** | 0,74 [0,50; 0,93] |
| B | 900 rpm · 0,7 Nm · 1000 N → 1500 rpm · 0,7 Nm · 1000 N | 0,65 [0,50; 0,83] **violación** | 1,00 [1,00; 1,00] **violación** | 1,00 [1,00; 1,00] |
| B | 900 rpm · 0,7 Nm · 1000 N → 1500 rpm · 0,1 Nm · 1000 N | 0,68 [0,54; 0,87] **violación** | 1,00 [1,00; 1,00] **violación** | 1,00 [1,00; 1,00] |
| B | 900 rpm · 0,7 Nm · 1000 N → 1500 rpm · 0,7 Nm · 400 N | 0,42 [0,25; 0,68] **violación** | 1,00 [1,00; 1,00] **violación** | 1,00 [1,00; 1,00] |
| B | 1500 rpm · 0,1 Nm · 1000 N → 1500 rpm · 0,7 Nm · 1000 N | 0,13 [0,00; 0,39] | 0,98 [0,93; 1,00] **violación** | 0,86 [0,67; 1,00] |
| B | 1500 rpm · 0,1 Nm · 1000 N → 900 rpm · 0,7 Nm · 1000 N | 0,70 [0,18; 1,00] **violación** | 0,78 [0,37; 1,00] **violación** | 0,77 [0,55; 0,95] |
| B | 1500 rpm · 0,1 Nm · 1000 N → 1500 rpm · 0,7 Nm · 400 N | 0,09 [0,00; 0,23] | 0,80 [0,58; 1,00] **violación** | 0,74 [0,50; 0,93] |
| B | 1500 rpm · 0,7 Nm · 400 N → 1500 rpm · 0,7 Nm · 1000 N | 0,11 [0,00; 0,32] | 0,98 [0,93; 1,00] **violación** | 0,86 [0,69; 1,00] |
| B | 1500 rpm · 0,7 Nm · 400 N → 900 rpm · 0,7 Nm · 1000 N | 0,69 [0,15; 1,00] **violación** | 0,77 [0,33; 1,00] **violación** | 0,83 [0,62; 0,98] |
| B | 1500 rpm · 0,7 Nm · 400 N → 1500 rpm · 0,1 Nm · 1000 N | 0,19 [0,01; 0,51] | 0,97 [0,90; 1,00] **violación** | 0,87 [0,67; 1,00] |
| B + recalibración en c' (variante) | 1500 rpm · 0,7 Nm · 1000 N → 900 rpm · 0,7 Nm · 1000 N | 0,53 [0,19; 0,96] **violación** | 0,97 [0,90; 1,00] **violación** | 0,50 [0,22; 0,79] |
| B + recalibración en c' (variante) | 1500 rpm · 0,7 Nm · 1000 N → 1500 rpm · 0,1 Nm · 1000 N | 0,20 [0,00; 0,57] | 0,98 [0,93; 1,00] **violación** | 0,86 [0,64; 1,00] |
| B + recalibración en c' (variante) | 1500 rpm · 0,7 Nm · 1000 N → 1500 rpm · 0,7 Nm · 400 N | 0,08 [0,00; 0,21] | 0,70 [0,47; 1,00] **violación** | 0,71 [0,49; 0,91] |
| B + recalibración en c' (variante) | 900 rpm · 0,7 Nm · 1000 N → 1500 rpm · 0,7 Nm · 1000 N | 0,15 [0,05; 0,31] | 0,98 [0,93; 1,00] **violación** | 0,98 [0,94; 1,00] |
| B + recalibración en c' (variante) | 900 rpm · 0,7 Nm · 1000 N → 1500 rpm · 0,1 Nm · 1000 N | 0,22 [0,02; 0,57] | 1,00 [1,00; 1,00] **violación** | 0,96 [0,88; 1,00] |
| B + recalibración en c' (variante) | 900 rpm · 0,7 Nm · 1000 N → 1500 rpm · 0,7 Nm · 400 N | 0,09 [0,01; 0,21] | 0,80 [0,55; 1,00] **violación** | 0,84 [0,64; 1,00] |
| B + recalibración en c' (variante) | 1500 rpm · 0,1 Nm · 1000 N → 1500 rpm · 0,7 Nm · 1000 N | 0,11 [0,00; 0,31] | 0,98 [0,93; 1,00] **violación** | 0,86 [0,67; 1,00] |
| B + recalibración en c' (variante) | 1500 rpm · 0,1 Nm · 1000 N → 900 rpm · 0,7 Nm · 1000 N | 0,39 [0,03; 0,66] | 0,97 [0,90; 1,00] **violación** | 0,50 [0,22; 0,79] |
| B + recalibración en c' (variante) | 1500 rpm · 0,1 Nm · 1000 N → 1500 rpm · 0,7 Nm · 400 N | 0,08 [0,00; 0,21] | 0,70 [0,47; 1,00] **violación** | 0,73 [0,50; 0,93] |
| B + recalibración en c' (variante) | 1500 rpm · 0,7 Nm · 400 N → 1500 rpm · 0,7 Nm · 1000 N | 0,12 [0,01; 0,31] | 0,98 [0,93; 1,00] **violación** | 0,86 [0,69; 1,00] |
| B + recalibración en c' (variante) | 1500 rpm · 0,7 Nm · 400 N → 900 rpm · 0,7 Nm · 1000 N | 0,43 [0,07; 0,76] **violación** | 0,97 [0,90; 1,00] **violación** | 0,64 [0,36; 0,86] |
| B + recalibración en c' (variante) | 1500 rpm · 0,7 Nm · 400 N → 1500 rpm · 0,1 Nm · 1000 N | 0,20 [0,00; 0,57] | 1,00 [1,00; 1,00] **violación** | 0,88 [0,68; 1,00] |

### Validez en el mismo rodamiento (C: mediciones 1–10 línea base, 11–15 calibración, 16–20 test)

| condición | combinado, sanos (6), α = 0,05 | combinado, dañados (26), α = 0,05 | RMS, sanos, α = 0,05 |
|---|---|---|---|
| 1500 rpm · 0,7 Nm · 1000 N | 0,05 [0,03; 0,07] | 0,07 [0,04; 0,11] | 0,05 [0,02; 0,08] |
| 900 rpm · 0,7 Nm · 1000 N | 0,06 [0,04; 0,08] | 0,05 [0,04; 0,06] | 0,03 [0,01; 0,06] |
| 1500 rpm · 0,1 Nm · 1000 N | 0,06 [0,02; 0,14] | 0,05 [0,04; 0,06] | 0,06 [0,01; 0,13] |
| 1500 rpm · 0,7 Nm · 400 N | 0,09 [0,04; 0,15] | 0,05 [0,04; 0,06] | 0,12 [0,04; 0,24] |

### Identificación (regla C1 revisada; primera prueba independiente)

| regla de solape | grupo | n rodamientos | cobertura | precisión condicionada | 'siempre diagnosticar' |
|---|---|---|---|---|---|
| tolerancia física (principal) | daño real, una pista | 11 | 0,06 [0,00; 0,18] | 1,00 [1,00; 1,00] | 0,54 [0,27; 0,81] |
| tolerancia física (principal) | daño artificial | 12 | 0,03 [0,00; 0,08] | 1,00 [1,00; 1,00] | 0,42 [0,21; 0,67] |
| tolerancia física (principal) | daño real, dos pistas | 3 | 0,00 [0,00; 0,00] | — (no diagnostica) | 0,00 [0,00; 0,00] |
| 2 % fijo (transparencia) | daño real, una pista | 11 | 0,00 [0,00; 0,00] | — (no diagnostica) | 0,51 [0,25; 0,78] |
| 2 % fijo (transparencia) | daño artificial | 12 | 0,00 [0,00; 0,00] | — (no diagnostica) | 0,51 [0,35; 0,67] |
| 2 % fijo (transparencia) | daño real, dos pistas | 3 | 0,00 [0,00; 0,00] | — (no diagnostica) | 0,00 [0,00; 0,00] |

Condición 1500 rpm · 0,7 Nm · 1000 N. El resto de condiciones está en `results/s4/report.md`.

### Severidad (τ_b de Kendall entre nivel de daño y score bruto; no calibrada)

| método | daño artificial | daño real |
|---|---|---|
| RMS relativo | 0,18 [-0,33; 0,66] | 0,58 [0,21; 0,83] |
| Mahalanobis S1 | -0,12 [-0,60; 0,44] | -0,08 [-0,53; 0,38] |

### Velocidad de giro estimada (f̂, C1 revisada)

| datos | n | error mediano (Hz) | error máximo (Hz) | σ_f mediana (Hz) | error ≤ 3σ_f |
|---|---|---|---|---|---|
| CWRU (validación) | 40 | 0,010 | 0,159 | 0,009 | 95 % |
| Ottawa (validación) | 60 | 0,683 | 1,604 | 0,007 | 15 % |
| Paderborn (descriptivo, frente al canal de velocidad) | 2559 | 0,167 | 1,250 | 0,199 | 90 % |

## IMS (ensayos hasta el fallo, Paso 5)

Generado desde `results/s5` (commit de evaluación `4dbe1e1`, `PROTOCOL.md` §S5 con la configuración de PROTOCOL_v5). NASA PCoE "4. Bearings" (IMS, University of Cincinnati): 3 ensayos hasta el fallo, 4 rodamientos por ensayo, snapshots de 1 s cada ~10 min. **Modo principal (línea base de la propia máquina):** primer 10 % de cada rodamiento (mitad ajusta, mitad calibra). Evento = ≥ 3 de 5 snapshots consecutivos con p < 0,05; refractario 6 h. **Descriptivo, sin regla GO/NO-GO** (4 rodamientos que fallan, 8 que no; n = 3 ensayos). Primera prueba independiente del combinado de 3 detectores de v5.

### Antelación: horas entre el primer evento y el final del ensayo (rodamientos que fallan)

| método | ensayo 1, rod. 3 (pista interior) | ensayo 1, rod. 4 (rodillo) — **ambiguo** | ensayo 2, rod. 1 (pista exterior) | ensayo 3, rod. 3 (pista exterior) |
|---|---|---|---|---|
| **Rotorscope v5 (RMS + Mahalanobis + envolvente SK)** | 79,0 h | 608,0 h | 74,7 h | sin aviso |
| RMS | 85,4 h | 623,0 h | 74,7 h | 233,7 h |
| curtosis | 78,9 h | 591,3 h | 48,2 h | sin aviso |
| envolvente, banda por SK | 0,2 h | sin aviso | 46,5 h | sin aviso |
| Bonferroni RMS + Mahalanobis (S3/S4) | 80,4 h | 622,2 h | 74,7 h | sin aviso |
| Mahalanobis S1 | 82,0 h | 595,1 h | 66,8 h | sin aviso |

**Ensayo 1, rodamiento 4 (rodillo): el primer aviso (~600 h antes del final, al 27 % del ensayo) es ambiguo** (decisión de Julián, 2026-11-19: se reportan las dos lecturas sin elegir). Lectura 1: aviso temprano de un daño que empieza y que la señal no vuelve a mostrar hasta el final. Lectura 2: falsa alarma en un tramo que luego vuelve a la normalidad. Sin una inspección intermedia del rodamiento no se puede distinguir. Para los pasos siguientes, PROTOCOL_v5 añade que un aviso solo cuenta para la antelación si se mantiene hasta el fallo (no se aplica a estos resultados).

### Falsas alarmas en la fase [10 %, 50 %] de los 8 rodamientos que no fallan

| método | eventos / horas de funcionamiento | por 100 h [IC 95 % Garwood] | FPR por snapshot [IC bootstrap] |
|---|---|---|---|
| **Rotorscope v5 (RMS + Mahalanobis + envolvente SK)** | 3 / 1369,6 | 0,22 [0,05; 0,64] | 0,3 % [0,0; 0,8] |
| RMS | 4 / 1369,6 | 0,29 [0,08; 0,75] | 0,5 % [0,0; 0,9] |
| curtosis | 0 / 1369,6 | 0,00 [0,00; 0,27] | 0,0 % [0,0; 0,0] |
| envolvente, banda por SK | 0 / 1369,6 | 0,00 [0,00; 0,27] | 0,0 % [0,0; 0,0] |
| Bonferroni RMS + Mahalanobis (S3/S4) | 3 / 1369,6 | 0,22 [0,05; 0,64] | 0,4 % [0,0; 0,9] |
| Mahalanobis S1 | 2 / 1369,6 | 0,15 [0,02; 0,53] | 0,2 % [0,0; 0,7] |

Los snapshots no son continuos, hay dependencia temporal (el IC de Poisson es optimista si los eventos se agrupan) y "final del ensayo" no es el instante exacto del fallo. Detalle por rodamiento y todos los eventos en `results/s5/report.md`.

**Sensibilidad (ensayo 3 con los 6324 ficheros del archivo, no solo los documentados):** con otra línea base (primer 10 % de todos) el combinado avisa 149,7 h antes del último fichero, pero da 22 eventos en la fase sana de los 3 rodamientos que no fallan (1263,4 h). Las falsas alarmas dependen mucho del tramo elegido como línea base.

## Paderborn con PROTOCOL_v5 (anexo, **no independiente**)

Generado desde `results/s4_v5` (commit `e757e6f`, `PROTOCOL.md` §S4_v5). **No es una prueba independiente**: las reglas de v5 se motivaron al ver S4 en estos mismos datos. Configuración v5: combinado de 3 detectores, exclusión de 16 kHz ± 1 kHz en la banda de envolvente, velocidad medida en la identificación y variante leave-one-healthy-out (LOHO) de Paderborn-A (en cada pliegue: 1 sano de test, 2 de línea base y 3 de calibración). Sigue siendo **modo entre máquinas**.

### LOHO: falsas alarmas por medición en sanos dejados fuera y detección por medición (α = 0,05)

| condición | método | FPR por medición [IC] | FPR por ventana [IC] | detección daño artificial | detección daño real | AUROC p, daño real |
|---|---|---|---|---|---|---|
| N15_M07_F10 | **Rotorscope v5 (RMS + Mahalanobis + envolvente SK)** | 0,32 [0,00; 0,67] | 0,18 [0,01; 0,42] | 0,85 [0,76; 0,94] | 0,98 [0,95; 1,00] | 0,84 [0,66; 1,00] |
| N15_M07_F10 | Bonferroni RMS + Mahalanobis | 0,32 [0,00; 0,67] | 0,19 [0,00; 0,44] | 0,31 [0,12; 0,54] | 0,57 [0,36; 0,78] | 0,65 [0,40; 0,88] |
| N15_M07_F10 | RMS relativo | 0,17 [0,00; 0,50] | 0,09 [0,00; 0,28] | 0,17 [0,00; 0,42] | 0,29 [0,08; 0,51] | 0,60 [0,34; 0,85] |
| N15_M07_F10 | Mahalanobis S1 | 0,17 [0,00; 0,50] | 0,14 [0,00; 0,41] | 0,30 [0,12; 0,52] | 0,60 [0,40; 0,79] | 0,75 [0,53; 0,93] |
| N15_M07_F10 | envolvente, banda por SK | 0,18 [0,00; 0,52] | 0,11 [0,01; 0,27] | 0,74 [0,58; 0,88] | 0,84 [0,65; 0,99] | 0,83 [0,62; 1,00] |
| N09_M07_F10 | **Rotorscope v5 (RMS + Mahalanobis + envolvente SK)** | 0,25 [0,00; 0,60] | 0,22 [0,01; 0,54] | 0,84 [0,70; 0,94] | 0,90 [0,74; 0,99] | 0,83 [0,62; 0,99] |
| N09_M07_F10 | Bonferroni RMS + Mahalanobis | 0,23 [0,00; 0,57] | 0,22 [0,00; 0,55] | 0,26 [0,16; 0,41] | 0,29 [0,18; 0,43] | 0,51 [0,29; 0,72] |
| N09_M07_F10 | RMS relativo | 0,07 [0,00; 0,21] | 0,05 [0,00; 0,11] | 0,08 [0,00; 0,25] | 0,07 [0,00; 0,21] | 0,41 [0,17; 0,68] |
| N09_M07_F10 | Mahalanobis S1 | 0,23 [0,00; 0,57] | 0,22 [0,00; 0,56] | 0,26 [0,17; 0,39] | 0,32 [0,20; 0,45] | 0,59 [0,35; 0,82] |
| N09_M07_F10 | envolvente, banda por SK | 0,18 [0,00; 0,52] | 0,13 [0,01; 0,34] | 0,77 [0,57; 0,92] | 0,83 [0,63; 0,98] | 0,82 [0,60; 0,98] |
| N15_M01_F10 | **Rotorscope v5 (RMS + Mahalanobis + envolvente SK)** | 0,22 [0,00; 0,56] | 0,16 [0,01; 0,40] | 0,88 [0,84; 0,92] | 0,95 [0,89; 0,99] | 0,88 [0,70; 0,99] |
| N15_M01_F10 | Bonferroni RMS + Mahalanobis | 0,22 [0,00; 0,56] | 0,15 [0,01; 0,38] | 0,26 [0,06; 0,49] | 0,48 [0,28; 0,69] | 0,66 [0,43; 0,87] |
| N15_M01_F10 | RMS relativo | 0,03 [0,00; 0,11] | 0,05 [0,00; 0,11] | 0,17 [0,00; 0,42] | 0,35 [0,13; 0,57] | 0,64 [0,39; 0,85] |
| N15_M01_F10 | Mahalanobis S1 | 0,22 [0,00; 0,56] | 0,16 [0,00; 0,42] | 0,26 [0,09; 0,48] | 0,58 [0,37; 0,78] | 0,72 [0,48; 0,92] |
| N15_M01_F10 | envolvente, banda por SK | 0,18 [0,00; 0,52] | 0,14 [0,01; 0,36] | 0,71 [0,53; 0,85] | 0,81 [0,62; 0,95] | 0,86 [0,64; 0,99] |
| N15_M07_F04 | **Rotorscope v5 (RMS + Mahalanobis + envolvente SK)** | 0,18 [0,00; 0,51] | 0,17 [0,02; 0,38] | 0,83 [0,75; 0,91] | 0,95 [0,89; 0,99] | 0,90 [0,72; 1,00] |
| N15_M07_F04 | Bonferroni RMS + Mahalanobis | 0,18 [0,00; 0,51] | 0,18 [0,00; 0,41] | 0,33 [0,13; 0,56] | 0,59 [0,39; 0,79] | 0,72 [0,49; 0,91] |
| N15_M07_F04 | RMS relativo | 0,18 [0,00; 0,51] | 0,09 [0,00; 0,25] | 0,17 [0,00; 0,42] | 0,31 [0,09; 0,55] | 0,60 [0,35; 0,81] |
| N15_M07_F04 | Mahalanobis S1 | 0,18 [0,00; 0,51] | 0,14 [0,00; 0,40] | 0,33 [0,15; 0,55] | 0,67 [0,47; 0,84] | 0,79 [0,55; 0,95] |
| N15_M07_F04 | envolvente, banda por SK | 0,18 [0,00; 0,52] | 0,12 [0,01; 0,31] | 0,69 [0,51; 0,83] | 0,79 [0,60; 0,94] | 0,82 [0,60; 0,99] |

### Identificación (velocidad medida, banda sin 16 kHz; regla C1 física)

| condición | grupo | rodamientos | cobertura | precisión condicionada |
|---|---|---|---|---|
| N15_M07_F10 | real_single | 11 | 0,10 [0,00; 0,28] | 1,00 [1,00; 1,00] |
| N15_M07_F10 | artificial | 12 | 0,16 [0,00; 0,39] | 1,00 [1,00; 1,00] |
| N15_M07_F10 | multiple | 3 | 0,00 [0,00; 0,00] | — |
| N09_M07_F10 | real_single | 11 | 0,00 [0,00; 0,00] | — |
| N09_M07_F10 | artificial | 12 | 0,00 [0,00; 0,00] | — |
| N09_M07_F10 | multiple | 3 | 0,00 [0,00; 0,00] | — |
| N15_M01_F10 | real_single | 11 | 0,07 [0,00; 0,20] | 1,00 [1,00; 1,00] |
| N15_M01_F10 | artificial | 12 | 0,16 [0,00; 0,39] | 1,00 [1,00; 1,00] |
| N15_M01_F10 | multiple | 3 | 0,00 [0,00; 0,00] | — |
| N15_M07_F04 | real_single | 11 | 0,00 [0,00; 0,00] | — |
| N15_M07_F04 | artificial | 12 | 0,16 [0,00; 0,40] | 1,00 [1,00; 1,00] |
| N15_M07_F04 | multiple | 3 | 0,00 [0,00; 0,00] | — |

**¿Cambia la conclusión sobre el modo entre máquinas?** Regla fijada antes de ejecutar: Se cumplen las condiciones fijadas en §S4_v5 en las 4 condiciones. Como el anexo no es independiente, esto **no** convierte el modo entre máquinas en recomendable: solo justifica una prueba independiente de la variante LOHO.

**Lectura honesta (añadida tras ver el resultado; no cambia la regla):** el criterio era débil. Con solo 6 sanos, el IC del FPR por medición va de 0 a más del 50 %, así que "sin violación" (límite inferior ≤ 5 %) se cumple casi siempre. Las estimaciones puntuales del FPR por medición del combinado son 32 %, 25 %, 22 %, 18 % en las 4 condiciones, frente al 5 % prometido. Hay sanos en alarma en ≥ 90 % de sus mediciones en alguna condición: K001 (90 %; 0 %; 0 %; 0 %), K002 (100 %; 100 %; 100 %; 100 %). Mejora mucho frente a S4-A (98 %), pero **el modo entre máquinas sigue sin ser recomendable**: un sano nuevo puede quedar en alarma permanente.

## Velocidad de giro estimada a partir de la nominal (Paso 7)

Generado desde `results/s7` (commit `e9a1708`, `PROTOCOL.md` §S7, PROTOCOL_v6 a). Estimador de un pico en ±5 % de la velocidad nominal (CWRU: la de su documentación por carga; Ottawa: 1750 rpm; Paderborn: la de cada condición). El error se mide solo donde la velocidad es conocida. CWRU es el conjunto de desarrollo. **Descriptivo.**

| fuente | grabaciones / unidades | error absoluto mediano, Hz [IC] | p90 / máx., Hz | errores > 1 % | |error| ≤ 3σ_f [IC] | máximo en el borde |
|---|---|---|---|---|---|---|
| CWRU | 38 / 38 | 0,008 [0,006; 0,013] | 0,037 / 0,16 | 0 | 0,95 [0,90; 1,00] | 0 |
| Ottawa | 60 / 20 | 0,683 [0,342; 1,029] | 1,671 / 6,79 | 44 | 0,17 [0,05; 0,28] | 4 |
| Paderborn | 2559 / 32 | 0,167 [0,125; 0,224] | 0,757 / 1,27 | 1088 | 0,91 [0,90; 0,91] | 375 |

Identificación con la alarma supuesta (grabaciones con defecto): cobertura y precisión condicionada con velocidad conocida frente a estimada.

| fuente | brazo | cobertura [IC] | precisión condicionada [IC] |
|---|---|---|---|
| CWRU | velocidad conocida | 0,61 [0,44; 0,78] | 0,91 [0,77; 1,00] |
| CWRU | velocidad estimada (con rpm_uncertain) | 0,61 [0,44; 0,78] | 0,91 [0,77; 1,00] |
| CWRU | velocidad estimada, sin rpm_uncertain | 0,61 [0,44; 0,78] | 0,91 [0,77; 1,00] |
| CWRU | diferencia pareada (estimada − conocida) | 0,00 [0,00; 0,00] | 0,00 [0,00; 0,00] |
| Ottawa | velocidad conocida | 0,30 [0,13; 0,50] | 0,67 [0,00; 1,00] |
| Ottawa | velocidad estimada (con rpm_uncertain) | 0,20 [0,00; 0,40] | 1,00 [1,00; 1,00] |
| Ottawa | velocidad estimada, sin rpm_uncertain | 0,20 [0,00; 0,40] | 1,00 [1,00; 1,00] |
| Ottawa | diferencia pareada (estimada − conocida) | -0,10 [-0,20; 0,00] | 0,33 [0,00; 0,71] |
| Paderborn | velocidad conocida | 0,09 [0,00; 0,21] | 1,00 [1,00; 1,00] |
| Paderborn | velocidad estimada (con rpm_uncertain) | 0,01 [0,00; 0,03] | 0,92 [0,00; 1,00] |
| Paderborn | velocidad estimada, sin rpm_uncertain | 0,05 [0,01; 0,10] | 0,87 [0,17; 0,96] |
| Paderborn | diferencia pareada (estimada − conocida) | -0,08 [-0,18; 0,00] | -0,08 [-1,00; 0,00] |

Detalle por grabación y por unidad en `results/s7/`.

### Después de S7 (POST-HOC, descriptivo, sin veredicto)

Adenda POST-HOC de PROTOCOL_v6 (commit `9f93382`), declarada **después de ver S7**: no la valida. `--rpm-nominal` queda EXPERIMENTAL. Regla: f̂ en el 10 % exterior de la ventana (más de 4,5 % de la nominal) → ABSTAIN(rpm_uncertain). Desde `results/s7_posthoc`.

| fuente | marcadas / grabaciones | errores grandes capturados | abstenciones innecesarias | diferencia de cobertura (con regla − sin ella) [IC] |
|---|---|---|---|---|
| CWRU | 0 / 38 | 0 de 0 | 0 | 0,00 [0,00; 0,00] |
| Ottawa | 5 / 60 | 5 de 44 | 0 | 0,00 [0,00; 0,00] |
| Paderborn | 409 / 2559 | 409 de 1088 | 0 | 0,00 [0,00; 0,00] |

La regla no cambia ninguna identificación de S7: las grabaciones que marca ya se abstenían (por el máximo en el borde o por otros motivos). Captura una parte de los errores grandes, no la mayoría.

Diagnóstico de la velocidad registrada en Ottawa (`results/s7_diag/`, descriptivo): referencia dudosa 18, registrada con soporte 17, coinciden 16, indeterminado 9 (de 60 ficheros). Los ficheros "referencia dudosa" están en DATA.md.

## ¿Cuántos datos sanos necesita una máquina nueva? (Paso 9)

Generado desde `results/s9` (commit `6042956`, `PROTOCOL.md` §S9, PROTOCOL_v7). La API tal cual, con los PRIMEROS datos sanos de cada máquina; falsas alarmas = decisiones sanas con alarma, media por unidad (IC por bootstrap de unidades) y veredicto por la regla 10. Paderborn-C (6 sanos) e IMS (8) no pueden llegar a 'cumple' por construcción (< 10 unidades). **Descriptivo.**

| banco | combinado (por defecto) | RMS | envolvente (SK) | Mahalanobis |
|---|---|---|---|---|
| IMS | potencia insuficiente | potencia insuficiente | potencia insuficiente | potencia insuficiente |
| Ottawa-I | no alcanzable | **cumple desde 8 s** | **cumple desde 8 s** | **cumple desde 8 s** |
| Paderborn-C | potencia insuficiente | potencia insuficiente | potencia insuficiente | potencia insuficiente |

Con la regla v8 (PROTOCOL_v8 a; **solo nota, el veredicto original no cambia**): RMS en Ottawa-I a 8 s: IC [0,0; 21,8 (CP)] → **compatible con lo prometido**; envolvente (SK) en Ottawa-I a 8 s: IC [0,0; 21,8 (CP)] → **compatible con lo prometido**; Mahalanobis en Ottawa-I a 8 s: IC [0,0; 21,8 (CP)] → **compatible con lo prometido**. Cada máquina aporta una sola decisión sana, así que el IC es Clopper-Pearson sobre máquinas: 0 de 15 no descarta hasta un 21,8 % de falsas alarmas, más que 2α = 10 %.

Falsas alarmas del combinado y de RMS en cada punto alcanzable (última columna: regla v8, solo nota):

| banco | detector | aprendizaje | unidades | FPR por decisión [IC] | veredicto (v7) | IC v8 | regla v8 (nota) |
|---|---|---|---|---|---|---|---|
| IMS | combinado (por defecto) | 2 h | 2 | 33,4 % [0,1; 66,7] | potencia insuficiente | [0,1; 66,7 (bootstrap)] | potencia insuficiente |
| IMS | combinado (por defecto) | 4 h | 8 | 7,0 % [0,0; 21,1] | potencia insuficiente | [0,0; 21,1 (bootstrap)] | potencia insuficiente |
| IMS | combinado (por defecto) | 8 h | 8 | 4,7 % [0,0; 14,2] | potencia insuficiente | [0,0; 14,2 (bootstrap)] | potencia insuficiente |
| IMS | combinado (por defecto) | 16 h | 8 | 0,6 % [0,0; 1,8] | potencia insuficiente | [0,0; 1,8 (bootstrap)] | potencia insuficiente |
| IMS | RMS | 1 h | 2 | 50,1 % [7,5; 92,6] | violación | [7,5; 92,6 (bootstrap)] | violación |
| IMS | RMS | 2 h | 8 | 11,4 % [0,0; 34,1] | potencia insuficiente | [0,0; 34,1 (bootstrap)] | potencia insuficiente |
| IMS | RMS | 4 h | 8 | 9,5 % [0,0; 28,4] | potencia insuficiente | [0,0; 28,4 (bootstrap)] | potencia insuficiente |
| IMS | RMS | 8 h | 8 | 8,7 % [0,0; 25,9] | potencia insuficiente | [0,0; 25,9 (bootstrap)] | potencia insuficiente |
| IMS | RMS | 16 h | 8 | 2,6 % [0,0; 7,9] | potencia insuficiente | [0,0; 7,9 (bootstrap)] | potencia insuficiente |
| Ottawa-I | RMS | 8 s | 15 | 0,0 % [0,0; 0,0] | cumple | [0,0; 21,8 (CP)] | compatible con lo prometido |
| Paderborn-C | combinado (por defecto) | 24 s | 6 | 4,2 % [0,0; 12,5] | potencia insuficiente | [0,0; 12,5 (bootstrap)] | potencia insuficiente |
| Paderborn-C | combinado (por defecto) | 32 s | 6 | 4,2 % [0,0; 12,5] | potencia insuficiente | [0,0; 12,5 (bootstrap)] | potencia insuficiente |
| Paderborn-C | combinado (por defecto) | 40 s | 6 | 4,2 % [0,0; 12,5] | potencia insuficiente | [0,0; 12,5 (bootstrap)] | potencia insuficiente |
| Paderborn-C | combinado (por defecto) | 48 s | 6 | 0,8 % [0,0; 2,5] | potencia insuficiente | [0,0; 2,5 (bootstrap)] | potencia insuficiente |
| Paderborn-C | combinado (por defecto) | 56 s | 6 | 0,0 % [0,0; 0,0] | potencia insuficiente | [0,0; 45,9 (CP)] | potencia insuficiente |
| Paderborn-C | RMS | 8 s | 6 | 3,3 % [0,0; 10,0] | potencia insuficiente | [0,0; 10,0 (bootstrap)] | potencia insuficiente |
| Paderborn-C | RMS | 12 s | 6 | 5,0 % [0,0; 15,0] | potencia insuficiente | [0,0; 15,0 (bootstrap)] | potencia insuficiente |
| Paderborn-C | RMS | 16 s | 6 | 4,2 % [0,0; 12,5] | potencia insuficiente | [0,0; 12,5 (bootstrap)] | potencia insuficiente |
| Paderborn-C | RMS | 24 s | 6 | 4,2 % [0,0; 12,5] | potencia insuficiente | [0,0; 12,5 (bootstrap)] | potencia insuficiente |
| Paderborn-C | RMS | 32 s | 6 | 5,0 % [0,0; 15,0] | potencia insuficiente | [0,0; 15,0 (bootstrap)] | potencia insuficiente |
| Paderborn-C | RMS | 40 s | 6 | 5,0 % [0,0; 15,0] | potencia insuficiente | [0,0; 15,0 (bootstrap)] | potencia insuficiente |
| Paderborn-C | RMS | 48 s | 6 | 2,5 % [0,0; 7,5] | potencia insuficiente | [0,0; 7,5 (bootstrap)] | potencia insuficiente |
| Paderborn-C | RMS | 56 s | 6 | 2,5 % [0,0; 7,5] | potencia insuficiente | [0,0; 7,5 (bootstrap)] | potencia insuficiente |

**FPR por ventana con el límite inferior del IC bootstrap por encima de α = 5 %** (métrica secundaria de S9; el veredicto de S9 es por decisión y no cambia; nota añadida en el Paso 13): combinado (por defecto) en IMS con 2 h: 42,4 % [11,1; 73,8]; RMS en IMS con 1 h: 57,9 % [30,9; 84,9]; combinado (por defecto) en Paderborn-C con 24 s: 10,5 % [5,3; 19,1]; envolvente (SK) en Paderborn-C con 12 s: 6,4 % [5,4; 7,2]; Mahalanobis en Paderborn-C con 8 s: 11,3 % [6,0; 19,7]; Mahalanobis en Paderborn-C con 12 s: 9,9 % [5,6; 17,3]. Con el IC bootstrap parecían violaciones; con el IC de PROTOCOL_v9 (sección "Regla vigente" más abajo) **ninguna es significativa**: con 2–8 unidades el IC no confirma ni descarta una violación (potencia insuficiente). Aun así, el valor puntual llega a duplicar α (Paderborn-C, combinado, 24 s): los datos sanos posteriores pueden no ser intercambiables con los primeros (deriva).

Detalle (detección en Ottawa, antelación en IMS, puntos no alcanzables): `results/s9/report.md`.

## Regla de validez de falsas alarmas de PROTOCOL_v6 aplicada a los resultados anteriores (solo nota)

Desde el 2026-11-19 una condición de validez de las falsas alarmas solo **cumple** si se dan tres cosas: no hay violación significativa, el valor puntual es ≤ 2α y hay ≥ 10 unidades sanas. Si no, el resultado es "potencia insuficiente" (o "violación"). **No es retroactiva:** los veredictos originales no cambian. Esta tabla solo muestra cómo quedarían.

Desde el 2026-11-24 (PROTOCOL_v8 a y su adenda) la regla tiene **cinco niveles**: "cumple" exige además que el límite superior del IC 95 % sea ≤ 2α (si no, "compatible con lo prometido"), y con ≥ 10 unidades y valor puntual > 2α sin violación el resultado es "no cumple (sin significación)". La última columna lo aplica a los mismos IC (solo nota). Ninguna fila de esta tabla tiene un IC degenerado.

| estudio | qué se mide | unidades sanas | FPR puntual [IC] | α | con la regla v6 | con la regla v8 |
|---|---|---|---|---|---|---|
| Ottawa-I (mismo rodamiento) | Mahalanobis S1, por ventana | 15 | 0,03 [0,01; 0,05] | 0,05 | cumple | cumple |
| Ottawa-II (rodamiento nuevo) | Mahalanobis S1, por ventana | 15 | 0,04 [0,00; 0,11] | 0,05 | cumple | compatible con lo prometido |
| Ottawa-II (rodamiento nuevo) | **Bonferroni RMS + Mahalanobis (S3)**, por ventana | 15 | 0,05 [0,00; 0,10] | 0,05 | cumple | cumple |
| Ottawa-II (rodamiento nuevo) | Bonferroni S3, por unidad (C3, α_rec = 0,10) | 15 | 0,07 [0,00; 0,32] | 0,10 | cumple | compatible con lo prometido |
| Paderborn-A N15_M07_F10 | Bonferroni S3, por medición | 3 | 0,98 [0,93; 1,00] | 0,05 | violación | violación |
| Paderborn-A N09_M07_F10 | Bonferroni S3, por medición | 3 | 0,97 [0,90; 1,00] | 0,05 | violación | violación |
| Paderborn-A N15_M01_F10 | Bonferroni S3, por medición | 3 | 0,98 [0,93; 1,00] | 0,05 | violación | violación |
| Paderborn-A N15_M07_F04 | Bonferroni S3, por medición | 3 | 0,80 [0,55; 1,00] | 0,05 | violación | violación |
| Paderborn-C N15_M07_F10 | Bonferroni S3, por ventana | 6 | 0,05 [0,03; 0,07] | 0,05 | potencia insuficiente | potencia insuficiente |
| Paderborn-C N09_M07_F10 | Bonferroni S3, por ventana | 6 | 0,06 [0,04; 0,08] | 0,05 | potencia insuficiente | potencia insuficiente |
| Paderborn-C N15_M01_F10 | Bonferroni S3, por ventana | 6 | 0,06 [0,02; 0,14] | 0,05 | potencia insuficiente | potencia insuficiente |
| Paderborn-C N15_M07_F04 | Bonferroni S3, por ventana | 6 | 0,09 [0,04; 0,15] | 0,05 | potencia insuficiente | potencia insuficiente |
| IMS (fase sana de los que no fallan) | Rotorscope v5, por ventana | 8 | 0,03 [0,03; 0,04] | 0,05 | potencia insuficiente | potencia insuficiente |
| Paderborn LOHO N15_M07_F10 (anexo v5) | Rotorscope v5, por medición | 6 | 0,32 [0,00; 0,67] | 0,05 | potencia insuficiente | potencia insuficiente |
| Paderborn LOHO N09_M07_F10 (anexo v5) | Rotorscope v5, por medición | 6 | 0,25 [0,00; 0,60] | 0,05 | potencia insuficiente | potencia insuficiente |
| Paderborn LOHO N15_M01_F10 (anexo v5) | Rotorscope v5, por medición | 6 | 0,22 [0,00; 0,56] | 0,05 | potencia insuficiente | potencia insuficiente |
| Paderborn LOHO N15_M07_F04 (anexo v5) | Rotorscope v5, por medición | 6 | 0,18 [0,00; 0,51] | 0,05 | potencia insuficiente | potencia insuficiente |

## Regla vigente con el IC de PROTOCOL_v9 (falsas alarmas)

Desde el 2026-12-01 (PROTOCOL_v9) el IC 95 % por unidad de las falsas alarmas es el de **Chernoff–Hoeffding en forma KL** sobre las tasas por unidad (Clopper-Pearson si cada unidad aporta ≤ 1 decisión), válido con pocas unidades para cualquier distribución de las tasas. Se recalcula desde `results/` **sin volver a evaluar**: la media de las tasas por unidad se comprueba contra el valor publicado. Los veredictos originales (columna "IC publicado" y secciones de arriba) **no cambian**; lo público (README, MODEL_CARD, documentación) usa la última columna. Simulación de cobertura (`results/v9_sim/report.md`, 24 escenarios × 6 valores de n): peor cobertura bilateral v8 27,6 % (con n = 3 unidades), intervalo t 43,0 %, **v9 100,0 %** (criterio ≥ 94 %: cumple).

| estudio | qué se mide | unidades | α | FPR puntual | IC publicado (método) | IC v9 | veredicto v9 |
|---|---|---|---|---|---|---|---|
| Ottawa-I (mismo rodamiento) | Mahalanobis S1, por ventana | 15 | 5 % | 2,7 % | [0,9; 4,7] (bootstrap) | [0,0; 29,2] | compatible con lo prometido |
| Ottawa-II (rodamiento nuevo) | Mahalanobis S1, por ventana | 15 | 5 % | 4,4 % | [0,0; 10,7] (bootstrap) | [0,0; 32,7] | compatible con lo prometido |
| Ottawa-II (rodamiento nuevo) | **Bonferroni RMS + Mahalanobis (S3)**, por ventana | 15 | 5 % | 4,7 % | [0,2; 9,6] (bootstrap) | [0,0; 33,1] | compatible con lo prometido |
| Ottawa-II (rodamiento nuevo) | Bonferroni S3, por unidad (C3, α_rec = 0,10) | 15 | 10 % | 6,7 % | [0,2; 31,9] (CP) | [0,2; 31,9] | compatible con lo prometido |
| Paderborn-A N15_M07_F10 | Bonferroni S3, por medición | 3 | 5 % | 98,3 % | [93,3; 100,0] (bootstrap) | [26,4; 100,0] | **violación** |
| Paderborn-A N09_M07_F10 | Bonferroni S3, por medición | 3 | 5 % | 96,7 % | [90,0; 100,0] (bootstrap) | [24,3; 100,0] | **violación** |
| Paderborn-A N15_M01_F10 | Bonferroni S3, por medición | 3 | 5 % | 98,3 % | [93,3; 100,0] (bootstrap) | [26,4; 100,0] | **violación** |
| Paderborn-A N15_M07_F04 | Bonferroni S3, por medición | 3 | 5 % | 80,0 % | [55,0; 100,0] (bootstrap) | [11,9; 100,0] | **violación** |
| Paderborn-C N15_M07_F10 | Bonferroni S3, por ventana | 6 | 5 % | 4,8 % | [2,7; 7,5] (bootstrap jerárquico) | [0,0; 55,9] | potencia insuficiente |
| Paderborn-C N09_M07_F10 | Bonferroni S3, por ventana | 6 | 5 % | 5,8 % | [4,1; 8,0] (bootstrap jerárquico) | [0,0; 57,5] | potencia insuficiente |
| Paderborn-C N15_M01_F10 | Bonferroni S3, por ventana | 6 | 5 % | 6,0 % | [2,1; 13,5] (bootstrap jerárquico) | [0,0; 57,7] | potencia insuficiente |
| Paderborn-C N15_M07_F04 | Bonferroni S3, por ventana | 6 | 5 % | 9,1 % | [4,3; 15,3] (bootstrap jerárquico) | [0,0; 61,8] | potencia insuficiente |
| IMS (fase sana de los que no fallan) | Rotorscope v5, por ventana | 8 | 5 % | 3,3 % | [2,8; 3,9] (bootstrap) | [0,0; 45,2] | potencia insuficiente |
| Paderborn LOHO N15_M07_F10 (anexo v5) | Rotorscope v5, por medición | 6 | 5 % | 31,7 % | [0,0; 66,7] (bootstrap) | [2,1; 82,1] | potencia insuficiente |
| Paderborn LOHO N09_M07_F10 (anexo v5) | Rotorscope v5, por medición | 6 | 5 % | 25,0 % | [0,0; 60,0] (bootstrap) | [0,9; 77,3] | potencia insuficiente |
| Paderborn LOHO N15_M01_F10 (anexo v5) | Rotorscope v5, por medición | 6 | 5 % | 21,7 % | [0,0; 55,8] (bootstrap) | [0,5; 74,6] | potencia insuficiente |
| Paderborn LOHO N15_M07_F04 (anexo v5) | Rotorscope v5, por medición | 6 | 5 % | 17,5 % | [0,0; 50,8] (bootstrap) | [0,2; 70,9] | potencia insuficiente |
| S9 IMS, combinado (por defecto), 2 h | por decisión (lo que decide la API) | 2 | 5 % | 33,4 % | [0,1; 66,7] (v8) | [0,1; 97,6] | potencia insuficiente |
| S9 IMS, combinado (por defecto), 2 h | por ventana | 2 | 5 % | 42,4 % | [11,1; 73,8] (bootstrap) | [0,3; 98,7] | potencia insuficiente |
| S9 IMS, combinado (por defecto), 4 h | por decisión (lo que decide la API) | 8 | 5 % | 7,0 % | [0,0; 21,1] (v8) | [0,0; 51,3] | potencia insuficiente |
| S9 IMS, combinado (por defecto), 4 h | por ventana | 8 | 5 % | 10,4 % | [1,2; 25,7] (bootstrap) | [0,0; 55,9] | potencia insuficiente |
| S9 IMS, combinado (por defecto), 8 h | por decisión (lo que decide la API) | 8 | 5 % | 4,7 % | [0,0; 14,2] (v8) | [0,0; 47,6] | potencia insuficiente |
| S9 IMS, combinado (por defecto), 8 h | por ventana | 8 | 5 % | 8,6 % | [1,1; 20,9] (bootstrap) | [0,0; 53,6] | potencia insuficiente |
| S9 IMS, combinado (por defecto), 16 h | por decisión (lo que decide la API) | 8 | 5 % | 0,6 % | [0,0; 1,8] (v8) | [0,0; 39,1] | potencia insuficiente |
| S9 IMS, combinado (por defecto), 16 h | por ventana | 8 | 5 % | 5,2 % | [1,6; 11,0] (bootstrap) | [0,0; 48,5] | potencia insuficiente |
| S9 IMS, envolvente (SK), 1 h | por decisión (lo que decide la API) | 2 | 5 % | 0,0 % | [0,0; 84,2] (v8) | [0,0; 84,2] | potencia insuficiente |
| S9 IMS, envolvente (SK), 1 h | por ventana | 2 | 5 % | 1,3 % | [0,2; 2,4] (bootstrap) | [0,0; 85,6] | potencia insuficiente |
| S9 IMS, envolvente (SK), 2 h | por decisión (lo que decide la API) | 8 | 5 % | 0,0 % | [0,0; 0,0] (v8) | [0,0; 37,0] | potencia insuficiente |
| S9 IMS, envolvente (SK), 2 h | por ventana | 8 | 5 % | 2,0 % | [0,6; 3,6] (bootstrap) | [0,0; 42,4] | potencia insuficiente |
| S9 IMS, envolvente (SK), 4 h | por decisión (lo que decide la API) | 8 | 5 % | 0,0 % | [0,0; 0,0] (v8) | [0,0; 37,0] | potencia insuficiente |
| S9 IMS, envolvente (SK), 4 h | por ventana | 8 | 5 % | 1,7 % | [0,3; 3,6] (bootstrap) | [0,0; 41,9] | potencia insuficiente |
| S9 IMS, envolvente (SK), 8 h | por decisión (lo que decide la API) | 8 | 5 % | 0,0 % | [0,0; 36,9] (v8) | [0,0; 36,9] | potencia insuficiente |
| S9 IMS, envolvente (SK), 8 h | por ventana | 8 | 5 % | 2,1 % | [0,8; 3,6] (bootstrap) | [0,0; 42,7] | potencia insuficiente |
| S9 IMS, envolvente (SK), 16 h | por decisión (lo que decide la API) | 8 | 5 % | 0,0 % | [0,0; 36,9] (v8) | [0,0; 36,9] | potencia insuficiente |
| S9 IMS, envolvente (SK), 16 h | por ventana | 8 | 5 % | 2,5 % | [0,8; 4,5] (bootstrap) | [0,0; 43,5] | potencia insuficiente |
| S9 IMS, Mahalanobis, 1 h | por decisión (lo que decide la API) | 2 | 5 % | 0,0 % | [0,0; 84,2] (v8) | [0,0; 84,2] | potencia insuficiente |
| S9 IMS, Mahalanobis, 1 h | por ventana | 2 | 5 % | 1,2 % | [0,0; 2,4] (bootstrap) | [0,0; 85,5] | potencia insuficiente |
| S9 IMS, Mahalanobis, 2 h | por decisión (lo que decide la API) | 8 | 5 % | 12,4 % | [0,0; 36,3] (v8) | [0,1; 58,5] | potencia insuficiente |
| S9 IMS, Mahalanobis, 2 h | por ventana | 8 | 5 % | 16,9 % | [3,4; 39,3] (bootstrap) | [0,5; 63,6] | potencia insuficiente |
| S9 IMS, Mahalanobis, 4 h | por decisión (lo que decide la API) | 8 | 5 % | 0,0 % | [0,0; 36,9] (v8) | [0,0; 36,9] | potencia insuficiente |
| S9 IMS, Mahalanobis, 4 h | por ventana | 8 | 5 % | 7,4 % | [2,8; 13,6] (bootstrap) | [0,0; 51,9] | potencia insuficiente |
| S9 IMS, Mahalanobis, 8 h | por decisión (lo que decide la API) | 8 | 5 % | 0,1 % | [0,0; 0,3] (v8) | [0,0; 37,4] | potencia insuficiente |
| S9 IMS, Mahalanobis, 8 h | por ventana | 8 | 5 % | 9,4 % | [2,2; 22,4] (bootstrap) | [0,0; 54,6] | potencia insuficiente |
| S9 IMS, Mahalanobis, 16 h | por decisión (lo que decide la API) | 8 | 5 % | 0,6 % | [0,0; 1,5] (v8) | [0,0; 39,2] | potencia insuficiente |
| S9 IMS, Mahalanobis, 16 h | por ventana | 8 | 5 % | 14,0 % | [4,4; 26,8] (bootstrap) | [0,2; 60,3] | potencia insuficiente |
| S9 IMS, RMS, 1 h | por decisión (lo que decide la API) | 2 | 5 % | 50,1 % | [7,5; 92,6] (v8) | [0,6; 99,4] | potencia insuficiente |
| S9 IMS, RMS, 1 h | por ventana | 2 | 5 % | 57,9 % | [30,9; 84,9] (bootstrap) | [1,3; 99,8] | potencia insuficiente |
| S9 IMS, RMS, 2 h | por decisión (lo que decide la API) | 8 | 5 % | 11,4 % | [0,0; 34,1] (v8) | [0,1; 57,2] | potencia insuficiente |
| S9 IMS, RMS, 2 h | por ventana | 8 | 5 % | 12,9 % | [0,9; 33,3] (bootstrap) | [0,1; 59,1] | potencia insuficiente |
| S9 IMS, RMS, 4 h | por decisión (lo que decide la API) | 8 | 5 % | 9,5 % | [0,0; 28,4] (v8) | [0,0; 54,7] | potencia insuficiente |
| S9 IMS, RMS, 4 h | por ventana | 8 | 5 % | 12,3 % | [0,5; 32,0] (bootstrap) | [0,1; 58,4] | potencia insuficiente |
| S9 IMS, RMS, 8 h | por decisión (lo que decide la API) | 8 | 5 % | 8,7 % | [0,0; 25,9] (v8) | [0,0; 53,6] | potencia insuficiente |
| S9 IMS, RMS, 8 h | por ventana | 8 | 5 % | 11,5 % | [0,4; 29,0] (bootstrap) | [0,1; 57,4] | potencia insuficiente |
| S9 IMS, RMS, 16 h | por decisión (lo que decide la API) | 8 | 5 % | 2,6 % | [0,0; 7,9] (v8) | [0,0; 43,8] | potencia insuficiente |
| S9 IMS, RMS, 16 h | por ventana | 8 | 5 % | 7,3 % | [0,9; 17,4] (bootstrap) | [0,0; 51,7] | potencia insuficiente |
| S9 Ottawa-I, envolvente (SK), 8 s | por decisión (lo que decide la API) | 15 | 5 % | 0,0 % | [0,0; 21,8] (v8) | [0,0; 21,8] | compatible con lo prometido |
| S9 Ottawa-I, envolvente (SK), 8 s | por ventana | 15 | 5 % | 6,0 % | [2,0; 10,7] (bootstrap) | [0,0; 35,4] | compatible con lo prometido |
| S9 Ottawa-I, Mahalanobis, 8 s | por decisión (lo que decide la API) | 15 | 5 % | 0,0 % | [0,0; 21,8] (v8) | [0,0; 21,8] | compatible con lo prometido |
| S9 Ottawa-I, Mahalanobis, 8 s | por ventana | 15 | 5 % | 3,3 % | [0,0; 8,0] (bootstrap) | [0,0; 30,6] | compatible con lo prometido |
| S9 Ottawa-I, RMS, 8 s | por decisión (lo que decide la API) | 15 | 5 % | 0,0 % | [0,0; 21,8] (v8) | [0,0; 21,8] | compatible con lo prometido |
| S9 Ottawa-I, RMS, 8 s | por ventana | 15 | 5 % | 0,7 % | [0,0; 2,0] (bootstrap) | [0,0; 24,3] | compatible con lo prometido |
| S9 Paderborn-C, combinado (por defecto), 24 s | por decisión (lo que decide la API) | 6 | 5 % | 4,2 % | [0,0; 12,5] (v8) | [0,0; 54,9] | potencia insuficiente |
| S9 Paderborn-C, combinado (por defecto), 24 s | por ventana | 6 | 5 % | 10,5 % | [5,3; 19,1] (bootstrap) | [0,0; 63,5] | potencia insuficiente |
| S9 Paderborn-C, combinado (por defecto), 32 s | por decisión (lo que decide la API) | 6 | 5 % | 4,2 % | [0,0; 12,5] (v8) | [0,0; 54,9] | potencia insuficiente |
| S9 Paderborn-C, combinado (por defecto), 32 s | por ventana | 6 | 5 % | 7,8 % | [3,4; 15,9] (bootstrap) | [0,0; 60,2] | potencia insuficiente |
| S9 Paderborn-C, combinado (por defecto), 40 s | por decisión (lo que decide la API) | 6 | 5 % | 4,2 % | [0,0; 12,5] (v8) | [0,0; 54,9] | potencia insuficiente |
| S9 Paderborn-C, combinado (por defecto), 40 s | por ventana | 6 | 5 % | 8,1 % | [3,5; 15,9] (bootstrap) | [0,0; 60,5] | potencia insuficiente |
| S9 Paderborn-C, combinado (por defecto), 48 s | por decisión (lo que decide la API) | 6 | 5 % | 0,8 % | [0,0; 2,5] (v8) | [0,0; 48,4] | potencia insuficiente |
| S9 Paderborn-C, combinado (por defecto), 48 s | por ventana | 6 | 5 % | 5,9 % | [4,2; 8,5] (bootstrap) | [0,0; 57,6] | potencia insuficiente |
| S9 Paderborn-C, combinado (por defecto), 56 s | por decisión (lo que decide la API) | 6 | 5 % | 0,0 % | [0,0; 45,9] (v8) | [0,0; 45,9] | potencia insuficiente |
| S9 Paderborn-C, combinado (por defecto), 56 s | por ventana | 6 | 5 % | 5,9 % | [4,0; 8,3] (bootstrap) | [0,0; 57,5] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 8 s | por decisión (lo que decide la API) | 6 | 5 % | 0,0 % | [0,0; 45,9] (v8) | [0,0; 45,9] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 8 s | por ventana | 6 | 5 % | 4,7 % | [3,7; 5,8] (bootstrap) | [0,0; 55,8] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 12 s | por decisión (lo que decide la API) | 6 | 5 % | 0,0 % | [0,0; 45,9] (v8) | [0,0; 45,9] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 12 s | por ventana | 6 | 5 % | 6,4 % | [5,4; 7,2] (bootstrap) | [0,0; 58,3] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 16 s | por decisión (lo que decide la API) | 6 | 5 % | 0,0 % | [0,0; 45,9] (v8) | [0,0; 45,9] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 16 s | por ventana | 6 | 5 % | 5,9 % | [4,2; 7,2] (bootstrap) | [0,0; 57,5] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 24 s | por decisión (lo que decide la API) | 6 | 5 % | 0,0 % | [0,0; 45,9] (v8) | [0,0; 45,9] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 24 s | por ventana | 6 | 5 % | 6,0 % | [4,9; 7,5] (bootstrap) | [0,0; 57,7] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 32 s | por decisión (lo que decide la API) | 6 | 5 % | 0,0 % | [0,0; 45,9] (v8) | [0,0; 45,9] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 32 s | por ventana | 6 | 5 % | 5,0 % | [4,3; 6,0] (bootstrap) | [0,0; 56,2] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 40 s | por decisión (lo que decide la API) | 6 | 5 % | 0,0 % | [0,0; 45,9] (v8) | [0,0; 45,9] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 40 s | por ventana | 6 | 5 % | 4,9 % | [4,0; 6,0] (bootstrap) | [0,0; 56,1] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 48 s | por decisión (lo que decide la API) | 6 | 5 % | 0,0 % | [0,0; 45,9] (v8) | [0,0; 45,9] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 48 s | por ventana | 6 | 5 % | 5,3 % | [4,1; 6,7] (bootstrap) | [0,0; 56,7] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 56 s | por decisión (lo que decide la API) | 6 | 5 % | 0,0 % | [0,0; 45,9] (v8) | [0,0; 45,9] | potencia insuficiente |
| S9 Paderborn-C, envolvente (SK), 56 s | por ventana | 6 | 5 % | 5,6 % | [4,0; 7,4] (bootstrap) | [0,0; 57,2] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 8 s | por decisión (lo que decide la API) | 6 | 5 % | 1,7 % | [0,0; 5,0] (v8) | [0,0; 50,3] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 8 s | por ventana | 6 | 5 % | 11,3 % | [6,0; 19,7] (bootstrap) | [0,0; 64,5] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 12 s | por decisión (lo que decide la API) | 6 | 5 % | 0,8 % | [0,0; 2,5] (v8) | [0,0; 48,4] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 12 s | por ventana | 6 | 5 % | 9,9 % | [5,6; 17,3] (bootstrap) | [0,0; 62,8] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 16 s | por decisión (lo que decide la API) | 6 | 5 % | 3,3 % | [0,0; 10,0] (v8) | [0,0; 53,5] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 16 s | por ventana | 6 | 5 % | 10,3 % | [4,9; 20,0] (bootstrap) | [0,0; 63,3] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 24 s | por decisión (lo que decide la API) | 6 | 5 % | 4,2 % | [0,0; 12,5] (v8) | [0,0; 54,9] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 24 s | por ventana | 6 | 5 % | 9,9 % | [4,4; 19,5] (bootstrap) | [0,0; 62,8] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 32 s | por decisión (lo que decide la API) | 6 | 5 % | 3,3 % | [0,0; 10,0] (v8) | [0,0; 53,5] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 32 s | por ventana | 6 | 5 % | 8,8 % | [4,3; 17,0] (bootstrap) | [0,0; 61,5] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 40 s | por decisión (lo que decide la API) | 6 | 5 % | 2,5 % | [0,0; 7,5] (v8) | [0,0; 52,0] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 40 s | por ventana | 6 | 5 % | 9,0 % | [4,7; 16,9] (bootstrap) | [0,0; 61,7] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 48 s | por decisión (lo que decide la API) | 6 | 5 % | 1,7 % | [0,0; 5,0] (v8) | [0,0; 50,3] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 48 s | por ventana | 6 | 5 % | 7,6 % | [4,6; 12,7] (bootstrap) | [0,0; 59,9] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 56 s | por decisión (lo que decide la API) | 6 | 5 % | 2,5 % | [0,0; 7,5] (v8) | [0,0; 52,0] | potencia insuficiente |
| S9 Paderborn-C, Mahalanobis, 56 s | por ventana | 6 | 5 % | 7,1 % | [4,3; 11,7] (bootstrap) | [0,0; 59,3] | potencia insuficiente |
| S9 Paderborn-C, RMS, 8 s | por decisión (lo que decide la API) | 6 | 5 % | 3,3 % | [0,0; 10,0] (v8) | [0,0; 53,5] | potencia insuficiente |
| S9 Paderborn-C, RMS, 8 s | por ventana | 6 | 5 % | 11,2 % | [4,9; 21,3] (bootstrap) | [0,0; 64,3] | potencia insuficiente |
| S9 Paderborn-C, RMS, 12 s | por decisión (lo que decide la API) | 6 | 5 % | 5,0 % | [0,0; 15,0] (v8) | [0,0; 56,2] | potencia insuficiente |
| S9 Paderborn-C, RMS, 12 s | por ventana | 6 | 5 % | 8,7 % | [3,7; 18,1] (bootstrap) | [0,0; 61,4] | potencia insuficiente |
| S9 Paderborn-C, RMS, 16 s | por decisión (lo que decide la API) | 6 | 5 % | 4,2 % | [0,0; 12,5] (v8) | [0,0; 54,9] | potencia insuficiente |
| S9 Paderborn-C, RMS, 16 s | por ventana | 6 | 5 % | 9,8 % | [4,2; 19,1] (bootstrap) | [0,0; 62,7] | potencia insuficiente |
| S9 Paderborn-C, RMS, 24 s | por decisión (lo que decide la API) | 6 | 5 % | 4,2 % | [0,0; 12,5] (v8) | [0,0; 54,9] | potencia insuficiente |
| S9 Paderborn-C, RMS, 24 s | por ventana | 6 | 5 % | 9,7 % | [4,3; 18,7] (bootstrap) | [0,0; 62,6] | potencia insuficiente |
| S9 Paderborn-C, RMS, 32 s | por decisión (lo que decide la API) | 6 | 5 % | 5,0 % | [0,0; 15,0] (v8) | [0,0; 56,2] | potencia insuficiente |
| S9 Paderborn-C, RMS, 32 s | por ventana | 6 | 5 % | 9,5 % | [3,9; 19,0] (bootstrap) | [0,0; 62,3] | potencia insuficiente |
| S9 Paderborn-C, RMS, 40 s | por decisión (lo que decide la API) | 6 | 5 % | 5,0 % | [0,0; 15,0] (v8) | [0,0; 56,2] | potencia insuficiente |
| S9 Paderborn-C, RMS, 40 s | por ventana | 6 | 5 % | 9,6 % | [4,0; 19,2] (bootstrap) | [0,0; 62,4] | potencia insuficiente |
| S9 Paderborn-C, RMS, 48 s | por decisión (lo que decide la API) | 6 | 5 % | 2,5 % | [0,0; 7,5] (v8) | [0,0; 52,0] | potencia insuficiente |
| S9 Paderborn-C, RMS, 48 s | por ventana | 6 | 5 % | 6,5 % | [3,8; 10,9] (bootstrap) | [0,0; 58,4] | potencia insuficiente |
| S9 Paderborn-C, RMS, 56 s | por decisión (lo que decide la API) | 6 | 5 % | 2,5 % | [0,0; 7,5] (v8) | [0,0; 52,0] | potencia insuficiente |
| S9 Paderborn-C, RMS, 56 s | por ventana | 6 | 5 % | 6,7 % | [4,2; 10,5] (bootstrap) | [0,0; 58,7] | potencia insuficiente |

Filas que "cumplen" con la regla vigente: 0. Con pocas unidades y tasas por unidad cualesquiera en [0, 1], el límite superior v9 queda por encima de 2α salvo con muchas unidades (declarado de antemano en PROTOCOL_v9 a); las violaciones siguen siéndolo.

## Qué NO demuestra

- Nada a nivel industrial: es validación de nivel 1–2 (bancos de laboratorio, fallos acelerados o sembrados).
- n = 15 rodamientos en el análisis principal (5 por tipo de fallo): los IC son anchos y las diferencias pequeñas no se pueden distinguir.
- La garantía conformal no es por máquina, por hora ni bajo cambio de condiciones (carga, velocidad, sensor).
- "Sin violación significativa" no prueba que la garantía se cumpla.
- La identificación en Ottawa depende de una velocidad registrada que, en algunos rodamientos, difiere de la real; y con su geometría casi todas las líneas de defecto coinciden con armónicos del eje.
- El GO de S3 se refiere a la detección entre unidades (escenario II) con la alarma calibrada. En el escenario I el combinado no puede alarmar con α = 0,05 (p mínima 0,095), y frente al RMS su ventaja en 'fallo' (2 rodamientos) no es significativa (McNemar).
- La severidad sobre p-valores se satura en la p mínima: casi nunca separa 'en desarrollo' de 'fallo'. No dice que los métodos no ordenen la severidad, sino que el p-valor no sirve para medirla.
- La re-evaluación de S2 con la regla C1 no es independiente.
- Paderborn: solo 3 rodamientos sanos de test; la validez se mide con IC muy anchos. Los rodamientos con daño artificial no se rodaron y los sanos sí: parte de la diferencia puede deberse al rodaje.
- La regla C1 revisada se ha probado en un solo banco independiente (Paderborn).
- El XGBoost source-only no se ajustó a Ottawa a propósito: mide el cambio de dominio, no lo mejor que puede hacer un modelo supervisado.

## Cómo reproducir

```bash
uv sync --all-groups
uv run python scripts/get_data.py
uv run python scripts/extract_ottawa.py   # tras descargar el zip de Mendeley a data/ottawa/
uv run python -m rotorscope.bench.dev --step s3   # desarrollo en CWRU (umbrales, source-only)
uv run python -m rotorscope.bench.final           # S1 (una vez por protocolo)
uv run python -m rotorscope.bench.final --step s2 # S2
uv run python -m rotorscope.bench.final --step s3 # S3
uv run python scripts/get_paderborn.py            # Paderborn: 32 .rar del servidor oficial (≈ 5 GB)
uv run python -m rotorscope.bench.dev --step s4   # f̂ y umbrales en CWRU
uv run python -m rotorscope.bench.final --step s4 # S4
uv run python scripts/get_ims.py                  # IMS (NASA PCoE, ≈ 1,1 GB comprimido)
uv run python -m rotorscope.bench.final --step s5 # S5
uv run python -m rotorscope.bench.final --step s7 # S7 (y s7_posthoc, s7_diag)
uv run python -m rotorscope.bench.final --step s9 # S9
uv run python scripts/make_benchmark.py          # --check: comprueba que BENCHMARK.md no cambia
```

Sin descargar nada, `examples/03_reproduce_benchmark/` regenera esta página desde `results/` y recalcula una cifra desde las decisiones guardadas.

`bench.final` se niega a ejecutarse si PROTOCOL.md tiene cambios sin guardar o si `results/<paso>/` ya existe.
