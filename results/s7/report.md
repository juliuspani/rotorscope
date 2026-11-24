# Rotorscope · S7 — Velocidad de giro estimada a partir de la nominal

Protocolo: `PROTOCOL.md` §S7 (PROTOCOL_v6 a), commit `e9a17087c89f33c366f275fa84162cafb5baa19c`. Estimador de un pico de PROTOCOL_v4: máximo del espectro de potencia medio en ±5 % de la velocidad NOMINAL (CWRU: la de su documentación por carga; Ottawa: 1750 rpm; Paderborn: la de cada condición), con interpolación parabólica; σ_f por bootstrap de segmentos de 1 s. El error se mide SOLO donde la velocidad es conocida. IC 95 % por bootstrap de unidades (CWRU: grabación; Ottawa y Paderborn: rodamiento; 2000 réplicas, semilla 20261118). Error grande = |f̂ − f| > 1 % de f. **Descriptivo, sin regla GO/NO-GO.**

## Error de la velocidad estimada, por fuente

| fuente (velocidad de referencia) | grabaciones / unidades | desvío de la nominal frente a la real | error absoluto mediano, Hz [IC] | p90 / máx., Hz | errores grandes (> 1 %): n · media por unidad [IC] | |error| ≤ 3σ_f [IC] | σ_f mediana, Hz | máximo en el borde |
|---|---|---|---|---|---|---|---|---|
| CWRU (registrada en el fichero (desarrollo)) | 38 / 38 | -0,2 % a 0,5 % | 0,008 [0,006; 0,013] | 0,037 / 0,16 | 0 · 0,00 [0,00; 0,00] | 0,95 [0,90; 1,00] | 0,009 | 0 |
| Ottawa (registrada en el fichero) | 60 / 20 | -20,1 % a 2,9 % | 0,683 [0,342; 1,029] | 1,671 / 6,79 | 44 · 0,73 [0,61; 0,86] | 0,17 [0,05; 0,28] | 0,007 | 4 |
| Paderborn (canal de velocidad medido (mediana)) | 2559 / 32 | -0,1 % a 0,1 % | 0,167 [0,125; 0,224] | 0,757 / 1,27 | 1088 · 0,43 [0,36; 0,49] | 0,91 [0,90; 0,91] | 0,204 | 375 |

## Identificación con velocidad conocida frente a estimada

Grabaciones con defecto, con la alarma supuesta (para aislar el efecto de la velocidad). Política del Paso 4 (regla C1 física 'any', z_min 25, m_min 5) más la regla rpm_uncertain (también en el brazo 'conocida', con su σ_f; el máximo en el borde solo existe en el estimado).

| fuente | brazo | grabaciones / unidades | cobertura [IC] | precisión condicionada [IC] | abstenciones por motivo |
|---|---|---|---|---|---|
| CWRU | velocidad conocida | 36 / 36 | 0,61 [0,44; 0,78] | 0,91 [0,77; 1,00] | {"weak_evidence": 14} |
| CWRU | velocidad estimada (con rpm_uncertain) | 36 / 36 | 0,61 [0,44; 0,78] | 0,91 [0,77; 1,00] | {"weak_evidence": 14, "rpm_uncertain": 2} |
| CWRU | velocidad estimada, sin la regla rpm_uncertain | 36 / 36 | 0,61 [0,44; 0,78] | 0,91 [0,77; 1,00] | {"weak_evidence": 14} |
| CWRU | diferencia pareada (estimada − conocida) | | 0,00 [0,00; 0,00] | 0,00 [0,00; 0,00] | |
| Ottawa | velocidad conocida | 30 / 15 | 0,30 [0,13; 0,50] | 0,67 [0,00; 1,00] | {"weak_evidence": 15, "geometry_ambiguous": 6} |
| Ottawa | velocidad estimada (con rpm_uncertain) | 30 / 15 | 0,20 [0,00; 0,40] | 1,00 [1,00; 1,00] | {"weak_evidence": 23, "shaft_harmonic_overlap": 10, "rpm_uncertain": 11} |
| Ottawa | velocidad estimada, sin la regla rpm_uncertain | 30 / 15 | 0,20 [0,00; 0,40] | 1,00 [1,00; 1,00] | {"weak_evidence": 23, "shaft_harmonic_overlap": 10} |
| Ottawa | diferencia pareada (estimada − conocida) | | -0,10 [-0,20; 0,00] | 0,33 [0,00; 0,71] | |
| Paderborn | velocidad conocida | 1839 / 23 | 0,09 [0,00; 0,21] | 1,00 [1,00; 1,00] | {"weak_evidence": 1668, "shaft_harmonic_overlap": 320, "rpm_uncertain": 20} |
| Paderborn | velocidad estimada (con rpm_uncertain) | 1839 / 23 | 0,01 [0,00; 0,03] | 0,92 [0,00; 1,00] | {"weak_evidence": 1654, "ambiguous": 1, "shaft_harmonic_overlap": 1245, "rpm_uncertain": 1582} |
| Paderborn | velocidad estimada, sin la regla rpm_uncertain | 1839 / 23 | 0,05 [0,01; 0,10] | 0,87 [0,17; 0,96] | {"weak_evidence": 1654, "ambiguous": 1, "shaft_harmonic_overlap": 1245} |
| Paderborn | diferencia pareada (estimada − conocida) | | -0,08 [-0,18; 0,00] | -0,08 [-1,00; 0,00] | |

## Límites

- Ottawa: la velocidad de referencia es la registrada en el fichero; en S4 se vio que en algunos rodamientos difiere de la que muestra el espectro (hasta 0,68 Hz), así que parte del 'error' puede ser de la referencia.
- CWRU es el conjunto de desarrollo (con él se fijaron z_min y m_min); su identificación no es independiente.
- Paderborn: 4 s por medición → solo 4 segmentos para el bootstrap de σ_f.
- Con la velocidad conocida en CWRU y Ottawa se usa σ_f = 0 (no hay medida de su fluctuación).
- La identificación supone alarma en todas las grabaciones con defecto: no mide la detección.

Por grabación: `speed_rows.parquet` e `identification_rows.parquet`; por unidad: `per_unit.parquet`.
