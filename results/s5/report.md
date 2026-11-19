# Rotorscope · S5 — IMS (ensayos hasta el fallo; NASA PCoE / IMS, University of Cincinnati)

Protocolo: `PROTOCOL.md` §S5 (configuración de detección PROTOCOL_v5) congelado en el commit `4dbe1e12d8c33465d1e5dca18af1ed24fdca486d`. **Modo principal: línea base de la propia máquina.** Primera prueba independiente de las novedades de v5 (combinado de 3 detectores; exclusión de bandas configurable: en IMS no hay inversor documentado, no se excluye ninguna banda).

**Sin regla GO/NO-GO (descriptivo, declarado antes de evaluar):** n = 3 ensayos, 4 rodamientos que fallan y 8 que no fallan.

## Datos

| ensayo | snapshots | inicio → final | duración (h) | línea base (snapshots: ajuste + calibración) | ventanas de calibración | rodamientos que fallan (Readme) |
|---|---|---|---|---|---|---|
| Ensayo 1 | 2156 | 2003-10-22 12:06:24 → 2003-11-25 23:39:56 | 827,6 | 215 (107 + 108) | 1080 | rodamiento 3 (pista interior), rodamiento 4 (rodillo) |
| Ensayo 2 | 984 | 2004-02-12 10:32:39 → 2004-02-19 06:22:39 | 163,8 | 98 (49 + 49) | 490 | rodamiento 1 (pista exterior) |
| Ensayo 3 | 4448 | 2004-03-04 09:27:46 → 2004-04-04 19:01:57 | 753,6 | 444 (222 + 222) | 2220 | rodamiento 3 (pista exterior) |

## Antelación (rodamientos que fallan): horas entre el primer evento de alarma y el final del ensayo

Evento = ≥ 3 de 5 snapshots consecutivos con p < 0,05; refractario 6 h. 0 = ningún evento. Horas de reloj; entre paréntesis, horas de funcionamiento (sin paradas) y momento del primer evento como % de la duración del ensayo.

| método | Ensayo 1 · rod. 3 (pista interior) | Ensayo 1 · rod. 4 (rodillo) | Ensayo 2 · rod. 1 (pista exterior) | Ensayo 3 · rod. 3 (pista exterior) | con algún evento |
|---|---|---|---|---|---|
| Rotorscope v5 (Bonferroni RMS + Mahalanobis + envolvente SK) | 79,0 h (52,0 h de funcionamiento; 90 %) | 608,0 h (292,5 h de funcionamiento; 27 %) | 74,7 h (74,7 h de funcionamiento; 54 %) | 0 (sin evento) | 3/4 |
| RMS | 85,4 h (58,4 h de funcionamiento; 90 %) | 623,0 h (305,6 h de funcionamiento; 25 %) | 74,7 h (74,7 h de funcionamiento; 54 %) | 233,7 h (232,5 h de funcionamiento; 69 %) | 4/4 |
| curtosis | 78,9 h (51,9 h de funcionamiento; 90 %) | 591,3 h (275,9 h de funcionamiento; 29 %) | 48,2 h (48,2 h de funcionamiento; 71 %) | 0 (sin evento) | 3/4 |
| envolvente (banda por SK) | 0,2 h (0,2 h de funcionamiento; 100 %) | 0 (sin evento) | 46,5 h (46,5 h de funcionamiento; 72 %) | 0 (sin evento) | 2/4 |
| Bonferroni RMS + Mahalanobis (S3/S4) | 80,4 h (53,4 h de funcionamiento; 90 %) | 622,2 h (304,8 h de funcionamiento; 25 %) | 74,7 h (74,7 h de funcionamiento; 54 %) | 0 (sin evento) | 3/4 |
| Mahalanobis S1 | 82,0 h (55,0 h de funcionamiento; 90 %) | 595,1 h (279,7 h de funcionamiento; 28 %) | 66,8 h (66,8 h de funcionamiento; 59 %) | 0 (sin evento) | 3/4 |

Todos los eventos de los rodamientos que fallan (horas antes del final), para ver si el primero es aislado:

- Ensayo 1 · rod. 3 · Rotorscope v5 (Bonferroni RMS + Mahalanobis + envolvente SK): 79,0, 72,4, 66,4, 60,4, 54,2, 48,1, 42,1, 34,8, 28,7, 12,9, 0,4
- Ensayo 1 · rod. 3 · RMS: 85,4, 79,4, 72,0, 66,0, 60,0, 54,0, 48,0, 42,0, 34,8, 28,7, 12,9, 0,4
- Ensayo 1 · rod. 3 · curtosis: 78,9, 72,0, 66,0, 56,2, 49,8, 43,8, 37,6, 31,5, 24,5, 12,9, 0,4
- Ensayo 1 · rod. 3 · envolvente (banda por SK): 0,2
- Ensayo 1 · rod. 4 · Rotorscope v5 (Bonferroni RMS + Mahalanobis + envolvente SK): 608,0, 600,6, 594,6, 588,6, 582,6, 576,6, 541,8, 205,1, 199,1, 193,1, 187,1, 181,1, 175,1, 158,6, 152,4, 146,4, 131,8, 125,8, 119,8, 113,8, 107,7, 101,5, 95,5, 89,5, 83,5, … (36 en total)
- Ensayo 1 · rod. 4 · RMS: 623,0, 617,0, 611,0, 605,0, 599,0, 593,0, 587,0, 581,0, 541,8, 205,1, 199,1, 193,1, 187,1, 181,1, 175,1, 158,6, 152,4, 146,4, 131,8, 125,8, 119,8, 113,8, 107,7, 101,5, 95,5, … (38 en total)
- Ensayo 1 · rod. 4 · curtosis: 591,3, 156,6, 150,6, 125,6, 119,6, 113,6, 107,5, 101,4, 95,4, 89,4, 83,4, 60,2
- Ensayo 1 · rod. 4 · envolvente (banda por SK): ninguno
- Ensayo 2 · rod. 1 · Rotorscope v5 (Bonferroni RMS + Mahalanobis + envolvente SK): 74,7, 68,7, 62,7, 56,7, 50,7, 44,7, 38,7, 32,7, 26,7, 20,7, 14,7, 8,7, 2,7
- Ensayo 2 · rod. 1 · RMS: 74,7, 68,7, 62,7, 56,7, 50,7, 44,7, 38,7, 32,7, 26,7, 20,7, 14,7, 8,7, 2,7
- Ensayo 2 · rod. 1 · curtosis: 48,2, 42,2, 36,2, 30,0, 24,0, 18,0, 12,0, 2,0
- Ensayo 2 · rod. 1 · envolvente (banda por SK): 46,5, 26,7, 20,5, 13,2, 0,7
- Ensayo 3 · rod. 3 · Rotorscope v5 (Bonferroni RMS + Mahalanobis + envolvente SK): ninguno
- Ensayo 3 · rod. 3 · RMS: 233,7, 24,8
- Ensayo 3 · rod. 3 · curtosis: ninguno
- Ensayo 3 · rod. 3 · envolvente (banda por SK): ninguno

## Falsas alarmas: eventos por hora en la fase [10 %, 50 %] de los rodamientos que NO fallan

IC 95 % de Poisson exacto (Garwood). Exposición principal = horas de funcionamiento vigilado en esa fase (intervalos entre snapshots ≤ 30 min; las paradas no cuentan); secundaria = horas de reloj. Los snapshots duran 1 s cada ~10 min: no es vigilancia continua.

| método | eventos / horas de funcionamiento | por 100 h [IC 95 %] | por 100 h de reloj [IC 95 %] | ensayo 1 | ensayo 2 | ensayo 3 |
|---|---|---|---|---|---|---|
| Rotorscope v5 (Bonferroni RMS + Mahalanobis + envolvente SK) | 3 / 1369,6 | 0,22 [0,05; 0,64] | 0,16 [0,03; 0,46] | 2/284 h | 0/197 h | 1/888 h |
| RMS | 4 / 1369,6 | 0,29 [0,08; 0,75] | 0,21 [0,06; 0,53] | 2/284 h | 0/197 h | 2/888 h |
| curtosis | 0 / 1369,6 | 0,00 [0,00; 0,27] | 0,00 [0,00; 0,19] | 0/284 h | 0/197 h | 0/888 h |
| envolvente (banda por SK) | 0 / 1369,6 | 0,00 [0,00; 0,27] | 0,00 [0,00; 0,19] | 0/284 h | 0/197 h | 0/888 h |
| Bonferroni RMS + Mahalanobis (S3/S4) | 3 / 1369,6 | 0,22 [0,05; 0,64] | 0,16 [0,03; 0,46] | 2/284 h | 0/197 h | 1/888 h |
| Mahalanobis S1 | 2 / 1369,6 | 0,15 [0,02; 0,53] | 0,10 [0,01; 0,38] | 2/284 h | 0/197 h | 0/888 h |

### Validez descriptiva en esa fase (media por rodamiento, IC por bootstrap de los 8 rodamientos)

| método | FPR por snapshot (α = 0,05) | FPR por ventana α = 0,01 | α = 0,05 | α = 0,10 |
|---|---|---|---|---|
| Rotorscope v5 (Bonferroni RMS + Mahalanobis + envolvente SK) | 0,3 % [0,0; 0,8] | 0,7 % [0,4; 0,9] | 3,3 % [2,8; 3,9] | 7,1 % [5,9; 8,3] |
| RMS | 0,5 % [0,0; 0,9] | 0,9 % [0,5; 1,4] | 3,3 % [1,9; 4,7] | 6,4 % [3,8; 8,8] |
| curtosis | 0,0 % [0,0; 0,0] | 0,6 % [0,3; 1,0] | 4,5 % [3,7; 5,4] | 10,1 % [8,6; 11,7] |
| envolvente (banda por SK) | 0,0 % [0,0; 0,0] | 0,6 % [0,4; 0,9] | 3,9 % [2,6; 5,3] | 8,8 % [6,6; 10,7] |
| Bonferroni RMS + Mahalanobis (S3/S4) | 0,4 % [0,0; 0,9] | 0,8 % [0,6; 1,1] | 3,9 % [3,3; 4,5] | 8,9 % [6,9; 11,4] |
| Mahalanobis S1 | 0,2 % [0,0; 0,7] | 0,7 % [0,5; 0,8] | 6,1 % [4,1; 9,4] | 12,7 % [8,6; 19,3] |

### Por rodamiento (combinado de 3 detectores)

| ensayo | rodamiento | falla | banda env-SK (Hz) | eventos en fase sana / horas | FPR snapshot fase sana | % snapshots con alarma en el último 10 % |
|---|---|---|---|---|---|---|
| Ensayo 1 | 1 | no | 3688–4750 | 2 / 142,1 | 1,7 % | 12 % |
| Ensayo 1 | 2 | no | 7938–9000 | 0 / 142,1 | 0,0 % | 19 % |
| Ensayo 1 | 3 | pista interior | 6875–7938 | 0 / 142,1 | 0,0 % | 93 % |
| Ensayo 1 | 4 | rodillo | 7938–9000 | 7 / 142,1 | 17,7 % | 100 % |
| Ensayo 2 | 1 | pista exterior | 5812–6875 | 0 / 65,7 | 0,0 % | 100 % |
| Ensayo 2 | 2 | no | 7938–9000 | 0 / 65,7 | 0,0 % | 100 % |
| Ensayo 2 | 3 | no | 7938–9000 | 0 / 65,7 | 0,0 % | 98 % |
| Ensayo 2 | 4 | no | 4750–5812 | 0 / 65,7 | 0,0 % | 100 % |
| Ensayo 3 | 1 | no | 7938–9000 | 0 / 296,1 | 0,0 % | 0 % |
| Ensayo 3 | 2 | no | 6875–7938 | 0 / 296,1 | 0,0 % | 0 % |
| Ensayo 3 | 3 | pista exterior | 4750–5812 | 0 / 296,1 | 0,1 % | 1 % |
| Ensayo 3 | 4 | no | 5812–6875 | 1 / 296,1 | 0,9 % | 50 % |

Rodamientos que no fallan en el análisis de falsas alarmas: 8.

## Sensibilidad (declarada antes de evaluar): ensayo 3 con los 6324 ficheros del archivo

El Readme describe 4448 ficheros hasta 2004-04-04 19:01:57; el archivo descargado trae 6324 hasta 2004-04-18 02:42:55 (los documentados son exactamente los primeros). Aquí se repite el ensayo 3 con todos los ficheros: línea base = primer 10 % de los 6324, final del ensayo = último fichero. No sustituye al análisis principal.

| método | antelación rod. 3 (pista exterior) | eventos en fase sana de los rod. 1, 2 y 4 / horas de funcionamiento |
|---|---|---|
| Rotorscope v5 (Bonferroni RMS + Mahalanobis + envolvente SK) | 149,7 h (86 %) | 22 / 1263,4 |
| RMS | 553,3 h (48 %) | 27 / 1263,4 |
| curtosis | 26,7 h (98 %) | 0 / 1263,4 |
| envolvente (banda por SK) | 0,7 h (100 %) | 0 / 1263,4 |
| Bonferroni RMS + Mahalanobis (S3/S4) | 167,2 h (84 %) | 26 / 1263,4 |
| Mahalanobis S1 | 59,0 h (95 %) | 1 / 1263,4 |

## Figuras

- `fig_timeline.png` — score y p-valor del combinado en el tiempo hasta el final del ensayo, para los 4 rodamientos que fallan, con los eventos de alarma y el final del ensayo.
- `fig_lead_time.png` — antelación por método y rodamiento.

## Qué NO demuestra este resultado

- n = 3 ensayos del MISMO banco (nivel 1 de validación) y solo 4 rodamientos que fallan: la antelación es anecdótica por rodamiento, no una estimación con IC.
- Los snapshots duran 1 s cada ~10 min (5 min al principio del ensayo 1): no es una vigilancia continua, y "consecutivos" significa consecutivos en la lista de ficheros aunque haya huecos de tiempo.
- Hay dependencia temporal entre snapshots: el IC de Poisson de las falsas alarmas supone eventos independientes, y es optimista si se agrupan.
- La garantía conformal es marginal, por ventana (y por snapshot con la mezcla por cuantiles), y solo bajo intercambiabilidad entre la calibración (primer 10 %) y lo que viene después. Un rodamiento que cambia lentamente sin fallar (rodaje, temperatura) rompe esa hipótesis: una falsa alarma puede ser un cambio real que no es un fallo.
- "Final del ensayo" no es el momento exacto del fallo: el Readme solo dice que al final del ensayo había un defecto en esos rodamientos. La antelación mide cuánto antes del final del ensayo se avisa.
- Los rodamientos "que no fallan" no se inspeccionaron uno a uno según el Readme: que no se cite un defecto no garantiza que estén perfectos.
- Los scores no son probabilidades de fallo.
