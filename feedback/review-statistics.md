# Revisión interna (agente) — estadística y ML

> Revisión interna hecha por un agente de IA con un rol asignado (estadístico / investigador de ML con experiencia en
> predicción conformal y bootstrap por clústeres), **no por un experto humano**. Fecha: 2026-12-01.
> Material: solo la copia pública del repositorio (README, docs/, MODEL_CARD, BENCHMARK(_CARD), PROTOCOL, src/, tests/,
> results/*/metrics.json y report.md). Sin historial de git ni DECISIONS.md (no están en la copia). Recálculos con
> Python de sistema sin numpy/scipy: solo JSON; **los .parquet no se han podido leer**.

## Resumen

- La maquinaria conformal es correcta: p-valor con empates conservadores, Bonferroni, mezcla por cuantiles (Rüger,
  2·p₍⌈K/2⌉₎), mínimo de calibración de la API y separación ajuste/calibración/test por bloques y por unidad.
- Los veredictos publicados se derivan bien de los números con la regla v8 (8 recalculados, todos coinciden).
- El punto débil es el **IC por unidad**: el bootstrap percentil con 2–15 unidades y casi todas a 0 da límites
  superiores absurdamente estrechos (1 falsa alarma "estrecha" el IC de 45,9 % a 2,5 %), y el recurso a
  Clopper-Pearson puede fabricar una "violación" espuria. Afecta a cifras del README (IMS 0,6 % [0,0; 1,8]).
- En el modo principal, S9 muestra **FPR por ventana significativamente > α** (Paderborn-C, combinado a 24 s:
  10,5 % [5,3; 19,1]) que no aparece en BENCHMARK ni en el README, que dicen "sin violaciones" y "garantía por ventana".
- Hay cifras del modo entre máquinas presentadas como positivas (Paderborn env_sk "0,00 falsas alarmas", 3 sanos, IC
  degenerado) y el combinado de S3 se diseñó tras ver S1 en los mismos 15 rodamientos sin declararlo como no
  independiente. No se declara la multiplicidad (decenas de pruebas de validez).

## Hallazgos

| id | severidad | categoría | resumen |
|---|---|---|---|
| STAT-1 | Alta | corrección científica | Bootstrap percentil por unidades anticonservador y discontinuo cuando pocas unidades tienen falsas alarmas |
| STAT-2 | Alta | corrección científica | FPR por ventana > α con significación en el modo principal (S9) no publicado; el texto público dice lo contrario |
| STAT-3 | Media | corrección científica | El recurso a Clopper-Pearson sobre unidades infla el límite inferior y puede dar "violación" espuria |
| STAT-4 | Media | corrección científica | "Cumple" de Ottawa-II (combinado) frágil: hi = 0,0956 vs 2α = 0,10; BCa ≈ 0,102; 3/15 unidades al 20–23 % |
| STAT-5 | Media | corrección científica | El combinado RMS+Mahalanobis (S3) se definió tras ver S1 en el mismo test; no se declara como no independiente |
| STAT-6 | Media | documentación | Paderborn env_sk "0,00 falsas alarmas" y "AUROC 0,94": modo entre máquinas, 3 sanos, IC degenerado, elegido a posteriori; MODEL_CARD lo pone en "main mode" |
| STAT-7 | Media | documentación | "Nivel 2 demostrado", "validado en los dos bancos", "C valid": con la regla vigente Paderborn-C e IMS son "potencia insuficiente" |
| STAT-8 | Media | documentación | La garantía es marginal también sobre la calibración: con una línea base concreta el FPR es aleatorio (n_cal = 40 → P(FPR > 10 %) ≈ 8 %); y la decisión de la API es por medición, no por ventana |
| STAT-9 | Media | documentación | Comparaciones múltiples sin declarar ni corregir (S3, S4, S9: decenas de pruebas de validez y de detectores) |
| STAT-10 | Media | documentación | "combined" designa detectores distintos según la fila; el detector por defecto (3 detectores) no tiene ningún veredicto con ≥ 10 unidades |
| STAT-11 | Media | corrección científica | IMS: los 8 rodamientos "independientes" vienen de 3 ensayos (mismo eje y banco); el IC por rodamiento ignora ese clúster |
| STAT-12 | Baja | corrección científica | Bootstrap con n = 2–3 unidades (IMS 1–2 h, Paderborn-A) y precisión condicionada con pocos denominadores: IC sin sentido |
| STAT-13 | Baja | documentación | Pre-registro no verificable desde la copia pública (DECISIONS.md ausente, sin historial); la guarda de bench.final es local |
| STAT-14 | Baja | documentación | "neither is the p-value [a probability]" es impreciso; "proportion of healthy windows ... does not exceed α" sugiere una garantía realizada |
| STAT-15 | Baja | documentación | McNemar "p = 0,000" del combinado en el escenario I, donde no puede alarmar por construcción |
| STAT-16 | Baja | corrección científica | (Sospecha) Envolvente y remuestreo se calculan sobre la señal completa antes de enventanar: ventanas de ajuste, calibración y test comparten bordes de filtro; la API no deja hueco |

### STAT-1 — Bootstrap percentil anticonservador y discontinuo (Alta, corrección científica, **comprobado**)

**Evidencia.** `src/rotorscope/stats.py:143-163` (`false_alarm_ci`): bootstrap percentil de la media de tasas por
unidad; solo pasa a Clopper-Pearson si el bootstrap es exactamente degenerado (`lo == hi`).

Con n pequeño y una sola unidad con falsas alarmas, el percentil 97,5 % está limitado por cuántas veces cae esa unidad
en el remuestreo, y el IC no representa la posibilidad de que otras unidades no vistas tengan tasas altas:

- `results/s9/metrics.json` (Paderborn-C, combinado): a 48 s, 0,8 % [0,0; **2,5**] (bootstrap); a 56 s, 0/6 →
  [0,0; **45,9**] (CP). Ver **una** falsa alarma reduce el límite superior de 45,9 % a 2,5 % (BENCHMARK.md:350-351).
- IMS, combinado a 16 h: 0,6 % [0,0; 1,8] con 8 unidades. Cálculo: punto = 0,00608 → una sola unidad con 4,87 %;
  P(Bin(8, 1/8) ≥ 4) ≈ 0,005 < 0,025 ≤ P(≥ 3) → hi = 3·0,0487/8 = 0,01825, exactamente el publicado. **Se publica en
  el README:114-115 y docs/faq.md:23-24** como evidencia de mejora con 16 h.
- Lo mismo en IMS env_sk 2–4 h (0,01 % [0,0; 0,04]) y Mahalanobis 8 h (0,1 % [0,0; 0,3]).

**Propuesta.** Hacer el IC monótono y al menos tan conservador como el de unidades: `hi = max(hi_bootstrap,
hi_CP(k, n))` con k = unidades con ≥ 1 falsa alarma; o usar un IC para proporciones agrupadas (p. ej. Clopper-Pearson
sobre el recuento total con tamaño efectivo por efecto de diseño, o bootstrap t/BCa) y exigir n ≥ 10 para bootstrap.
Declarar como PROTOCOL_vN (afecta a veredictos futuros) y anotar en BENCHMARK cómo cambian las cifras públicas.

### STAT-2 — FPR por ventana > α en el modo principal, sin publicar (Alta, corrección científica, **comprobado**)

**Evidencia.** `results/s9/report.md:73-80` y `results/s9/metrics.json` (métrica secundaria "FPR por ventana", misma
regla de agregación por unidad):

| banco · detector · aprendizaje | FPR por ventana [IC 95 % por unidad] | lo > α = 5 % |
|---|---|---|
| Paderborn-C · combinado · 24 s | 10,5 % [5,3; 19,1] | sí |
| Paderborn-C · Mahalanobis · 8 s | 11,3 % [6,0; 19,7] | sí |
| Paderborn-C · Mahalanobis · 12 s | 9,9 % [5,6; 17,3] | sí |
| Paderborn-C · env_sk · 12 s | 6,4 % [5,4; 7,2] | sí |
| IMS · Mahalanobis · 16 h | 14,0 % [4,4; 26,8] | no (punto ~3α) |
| IMS · combinado · 4 h | 10,4 % [1,2; 25,7] | no (punto > 2α) |

Es el modo principal (misma máquina y condición). El combinado Bonferroni por ventana debería ser ≤ α si cada p-valor
fuese válido: 10,5 % indica falta de intercambiabilidad entre las primeras mediciones y las 16–20 (deriva). Además, la
mezcla de Rüger esconde el exceso: IMS Mahalanobis 16 h da 0,6 % por decisión y 14,0 % por ventana.

Mientras tanto, el texto público dice: README:9 "The false-alarm guarantee is marginal, per window"; docs/hipotesis.md:23-24
"On Ottawa (same bearing) and on Paderborn-C (same bearing and condition) there were no violations"; MODEL_CARD.md:48
"Paderborn-C (6 healthy): 0.05–0.09, no violations"; BENCHMARK.md:98 "violaciones: ninguna". Esas frases se apoyan en
S4 (línea base de 40 s) y omiten S9. La regla 10 se aplica "por ventana, por decisión o por unidad" (PROTOCOL.md:935-936).

Matiz: con 6 unidades el bootstrap percentil es poco fiable (STAT-1/12), así que la "violación" tampoco es firme.

**Propuesta.** Publicar en BENCHMARK §S9 la columna por ventana con su veredicto (como descriptivo) y corregir
hipotesis.md, MODEL_CARD y README: "con línea base corta (24–48 s), en Paderborn-C el FPR por ventana superó α".
Explicar que la decisión por medición (Rüger) es más conservadora y que es la que usa la API.

### STAT-3 — El recurso a Clopper-Pearson puede producir "violación" espuria (Media, corrección científica, **comprobado por lectura**)

**Evidencia.** `stats.py:155-162`: si el bootstrap sale degenerado (`lo == hi`), se usa CP de k/n con k = unidades con
≥ 1 falsa alarma, **para los dos límites**. PROTOCOL.md:948-952 solo justifica que el límite *superior* es conservador
(k/n ≥ media). Pero el inferior también sube. Ejemplo: 12 unidades, cada una con 1 falsa alarma en 20 decisiones
(tasa 5 % en todas) → bootstrap [0,05; 0,05] → CP(12, 12) = [0,735; 1] → `false_alarm_verdict` devuelve "violación"
con valor puntual 5 % = α. No hay test de este caso (`tests/test_stats.py:56-69` solo prueba k = 0).

**Propuesta.** En el recurso, usar `lo = 0` (o el lo del bootstrap) y CP solo para `hi`; añadir un test con tasas
iguales y no nulas.

### STAT-4 — "Cumple" de Ottawa-II depende del método del IC (Media, corrección científica, **comprobado**)

**Evidencia.** README:88 y BENCHMARK.md:373: combinado S3, escenario II, 0,05 [0,00; 0,10] → "meets".
`results/s3/metrics.json`: media 0,04667, IC [0,00222; **0,09556**], 2α = 0,10. Ventanas sanas con p < 0,05 por
rodamiento (de 30): 0,0,0,0,0,1,0,0,7,0,7,6,0,0,0 → **3 de 15 rodamientos al 20–23 %** (4–5 veces α).
Recálculo (bootstrap propio, 20 000 réplicas): percentil [0,004; 0,093]; **BCa [0,013; 0,102] → "compatible con lo
prometido"**; t de Student hi 0,097; CP sobre unidades (k = 4/15) [0,078; 0,551]. El veredicto cambia con un IC más
adecuado para una media muy asimétrica con n = 15. Además es el modo entre máquinas (no recomendado, README:154) y
aparece en la misma tabla que los resultados del modo principal.

**Propuesta.** Anotar que "cumple" está en el límite y depende del IC percentil; mostrar la heterogeneidad (3/15 al
20 %); separar visualmente las filas del modo entre máquinas.

### STAT-5 — Combinado de S3 diseñado tras ver S1 en los mismos datos (Media, corrección científica, **comprobado el orden; la motivación es inferencia**)

**Evidencia.** `results/s1/report.md` (veredicto REVISAR: "no supera a la mejor referencia (rms)", AUROC RMS = 1,000).
PROTOCOL.md:176-236 (v3, "tras el REVISAR de S2") introduce C2b = Bonferroni(RMS, Mahalanobis) y lo evalúa en S3
sobre **los mismos 15 rodamientos de Ottawa** (además, v2 excluyó 11–15 tras S1, con justificación física). El GO de
S3 incluye "detección C3 combinado ≥ RMS" (PROTOCOL.md:269-275). BENCHMARK_CARD.md:47-48 y BENCHMARK.md:398-400 listan
como "no independientes" S2+C1, S4_v5 y S7 post-hoc, **pero no S3**. El README:88-89 usa esas cifras.

**Propuesta.** Declarar S3 (y sus cifras del README) como re-evaluación adaptativa en el mismo conjunto de test; la
prueba independiente del combinado de 2 detectores es S4 (donde falla en modo entre máquinas) y la del de 3, S5/S9.

### STAT-6 — Paderborn env_sk presentado como resultado positivo (Media, documentación, **comprobado**)

**Evidencia.** README:101 "AUROC 0.94 [0.80; 1.00] on real damage, with 0.00 false alarms per measurement";
MODEL_CARD.md:52 lo pone bajo "Main results (main mode)". `results/s4/metrics.json` →
`A/N15_M07_F10/methods/env_sk/measurement_fpr`: mean 0, lo 0, hi 0, **n_units 3** (escenario A = calibrado con otros
rodamientos, modo entre máquinas). Con la regla vigente (IC degenerado → CP sobre unidades): 0/3 → [0; **70,8 %**] →
"potencia insuficiente". Además, "el mejor detector" se eligió a posteriori entre 7 en los mismos datos, y su
detección por medición fue solo 0,07 (artificial) y 0,61 (real) (BENCHMARK.md:122), no citada.

**Propuesta.** Quitarlo de "main mode" en MODEL_CARD; en el README dar "0/3 sanos, IC [0; 71 %], potencia
insuficiente, modo entre máquinas, elegido a posteriori" o retirarlo.

### STAT-7 — "Validado / demostrado" frente a la regla vigente (Media, documentación, **comprobado**)

**Evidencia.** README:152 "level 2 (different rigs: Ottawa, Paderborn, IMS) are demonstrated"; docs/index.md:14
"validated on laboratory rigs (... level 2 ...)"; BENCHMARK.md:96 "Modo principal (validado en los dos bancos)";
BENCHMARK_CARD.md:36 "S4: C valid". Con la regla v8 Paderborn-C (6) e IMS (8) son "potencia insuficiente" (README:91-92)
y solo Ottawa (un banco) llega a "cumple". CLAUDE.md regla 4: "no hay violación" no es prueba de garantía.

**Propuesta.** "Nivel 2: evaluado en tres bancos; las falsas alarmas solo cumplen lo prometido en Ottawa; en
Paderborn e IMS, potencia insuficiente". Cambiar "valid/validado" por "sin violación significativa (potencia
insuficiente)".

### STAT-8 — Garantía marginal sobre la calibración y nivel de la decisión (Media, documentación, **comprobado**)

**Evidencia.** docs/hipotesis.md:3 "the proportion of healthy windows with an alarm does not exceed α"; :13 "marginal:
on average over many windows"; docs/interpretacion.md:15 "at most ~5% of the windows would raise an alarm". La
garantía promedia también sobre la extracción de la calibración. Para una línea base fija, el FPR por ventana con
umbral p ≤ α es ~ Beta(l, n+1−l), l = ⌊(n+1)α⌋ (Vovk 2012; Angelopoulos & Bates 2021, §3). Cálculo con α = 0,05:
n_cal = 40 (mínimo RMS de la API) → P(FPR > 10 %) ≈ 0,080 y P(FPR > 7,5 %) ≈ 0,19; n_cal = 120 → 0,016 y 0,11;
n_cal = 700 → ≈ 0. Un usuario tiene **una** línea base. Además la alarma de la API es por medición (Rüger,
`api.py:103-108, 460-462`), no por ventana, mientras README:9 y la tabla README:41 hablan de garantía "per window".

**Propuesta.** Añadir en hipotesis.md un párrafo "con tu línea base concreta" con la tabla Beta y la recomendación de
más datos de calibración; aclarar que la decisión de la API es por medición y que la garantía por ventana se hereda.

### STAT-9 — Comparaciones múltiples sin declarar (Media, documentación, **comprobado**)

**Evidencia.** No hay mención de multiplicidad en ningún .md (búsqueda de "múltiple", "multiplicidad", "multiple
testing"). Pruebas de validez: S1/S3 (7 métodos × 2 escenarios × 3 α), S4 (4 A + 12 B + 12 B-recal + 4 C, por ventana
y por medición), S9 (~50 puntos × 2 métricas). Cada "violación" se decide con un IC 95 % aislado; con ~100 pruebas,
del orden de 1–3 "violaciones" y otras tantas "cumple" pueden ser azar. El README además elige "el mejor detector" de
Paderborn (STAT-6).

**Propuesta.** Declarar en BENCHMARK_CARD el número de pruebas y que los IC son individuales; para afirmaciones de
familia ("ninguna violación en el modo principal") usar Bonferroni/Holm o decirlo explícitamente.

### STAT-10 — "combined" ambiguo; el detector por defecto no tiene veredicto con ≥ 10 unidades (Media, documentación, **comprobado**)

**Evidencia.** README:87-93: Ottawa-II y Paderborn usan el combinado de 2 detectores (S3/S4, BENCHMARK.md:51, 130-133,
379-382); IMS usa el de 3 (v5, BENCHMARK.md:383). El detector por defecto de la API es el de 3
(`api.py:45-50`); en Ottawa-I no es alcanzable y en los demás bancos hay < 10 unidades. MODEL_CARD.md:75 lo dice para
el arranque en frío, pero la tabla del README no.

**Propuesta.** Etiquetar "combined (2 detectors, S3)" frente a "default combined (3 detectors)" y añadir una frase:
"the default detector has no verdict with ≥ 10 healthy units yet".

### STAT-11 — IMS: unidades agrupadas por ensayo (Media, corrección científica, **comprobado el diseño**)

**Evidencia.** BENCHMARK.md:198 "8 que no fallan; n = 3 ensayos"; PROTOCOL.md:570-573 reconoce "8 rodamientos de 3
ensayos". El IC por ventana de S5 (`results/s5/metrics.json` → `aggregate/combo3/fpr_window_healthy/0.05`: 0,0333
[0,0277; 0,0385]) remuestrea rodamientos como independientes, pero los 4 de un ensayo comparten eje, carga, tiempo y
deriva ambiental. CLAUDE.md regla 1 define la unidad como "rodamiento, grabación o vuelo", pero aquí el clúster
natural es el ensayo.

**Propuesta.** Bootstrap jerárquico (ensayo → rodamiento) o, al menos, nota de que con 3 clústeres los IC son
optimistas.

### STAT-12 — Bootstrap con 2–3 unidades e IC de precisión condicionada (Baja, corrección científica, **comprobado**)

**Evidencia.** BENCHMARK.md:337-341 (IMS 1–2 h, n = 2: 3 remuestreos distintos), §S4 (Paderborn-A, 3 sanos: 10
remuestreos distintos). README:102 "correct in 0.60 [0.00; 0.91]" (precisión condicionada sobre los pocos rodamientos
que contestan). Las conclusiones de violación se sostienen con CP (2/2 → lo 0,158; 3/3 → lo 0,292), pero los IC
percentiles con n < 5 no tienen cobertura nominal.

**Propuesta.** Con n < 5 unidades, CP sobre unidades (o no dar IC); para la precisión, IC exacto sobre unidades que
responden y su número.

### STAT-13 — Pre-registro no verificable desde la copia pública (Baja, documentación, **comprobado en la copia**)

**Evidencia.** README:147 y PROTOCOL.md:3-5 remiten a "hashes in DECISIONS.md"; DECISIONS.md no está en la copia
pública ni hay historial. `bench/final.py:38-46` solo comprueba que PROTOCOL.md no tiene cambios sin guardar y que
`results/<paso>/` no existe en local; no impide repetir y borrar. Puede ser un artefacto de cómo se generó la copia.

**Propuesta.** Publicar DECISIONS.md (o una tabla paso → commit del protocolo → commit de evaluación → fecha) y, si
se quiere más garantía, etiquetas firmadas o un registro externo (OSF).

### STAT-14 — Lenguaje sobre el p-valor (Baja, documentación, **comprobado**)

**Evidencia.** README:46 "Scores are not probabilities, and neither is the p-value": el p-valor conformal sí es una
cantidad probabilística (P(p ≤ t) ≤ t bajo intercambiabilidad); lo que no es, es la probabilidad de fallo (como dice
bien docs/interpretacion.md:14). docs/hipotesis.md:3 "the proportion ... does not exceed α" suena a garantía realizada.
No he encontrado ningún score llamado "probabilidad".

**Propuesta.** "Neither is the p-value a probability of failure"; "the expected proportion ... (marginal)".

### STAT-15 — McNemar del combinado inalcanzable (Baja, documentación, **comprobado**)

**Evidencia.** BENCHMARK.md:36-41: "Mahalanobis S1 | ... | 0/15 | 0,000" en el escenario I, donde el combinado no
puede alarmar (p mínima 0,095, BENCHMARK.md:43). La p "0,000" es trivial por construcción.

**Propuesta.** Sustituir por "n/a (no alcanzable)".

### STAT-16 — Rasgos calculados sobre la señal completa (Baja, corrección científica, **sospecha**)

**Evidencia.** `features.py:67-91`: la envolvente por banda (`_band_env_matrix(x, ...)`, filtfilt) y el remuestreo
para XGBoost se calculan sobre toda la grabación y después se enventana. Las ventanas de ajuste, calibración y test de
la misma grabación comparten la respuesta del filtro en sus bordes. En S1 hay 1 s de hueco entre calibración y test;
en la API (`api.py:204-206`) ajuste y calibración son contiguos y sin hueco. Con ventanas de 100 ms y Butterworth de
orden 4 el efecto debería ser despreciable; no lo he podido medir.

**Propuesta.** Un test que compare rasgos por ventana calculados por separado frente a sobre la señal completa.

## Cifras comprobadas

| dónde | publicado | recalculado (fuente) | ¿coincide? |
|---|---|---|---|
| README:87, BENCHMARK:371 | Ottawa-I Mahalanobis 0,03 [0,01; 0,05], cumple | 0,02667 [0,00889; 0,04667], n = 15 → lo ≤ α, punto ≤ 2α, hi ≤ 2α → cumple (`s3/metrics.json`); recuentos por rodamiento 1,4,1,0,1,0,2,0,0,1,0,0,0,0,2 de 30 → 12/450 | sí |
| README:88, BENCHMARK:373 | Ottawa-II combinado 0,05 [0,00; 0,10], cumple | 0,04667 [0,00222; 0,09556] → cumple con IC percentil; BCa ≈ [0,013; 0,102] → compatible (STAT-4) | sí (frágil) |
| BENCHMARK:372 | Ottawa-II Mahalanobis 0,04 [0,00; 0,11], compatible | 0,04444 [0; 0,10667] → hi > 0,10 → compatible | sí |
| README:89, BENCHMARK:374 | C3 1/15, 0,07 [0,00; 0,32], α = 10 %, compatible | CP(1, 15) = [0,00169; 0,31948]; lo ≤ 0,10, punto ≤ 0,20, hi > 0,20 → compatible | sí |
| README:90, BENCHMARK:331 | 0/15, IC [0,0; 21,8] %, compatible | CP(0, 15) hi = 1 − 0,025^(1/15) = 0,21802 > 0,10 → compatible | sí |
| BENCHMARK:351 | Paderborn-C combinado 56 s, [0,0; 45,9 (CP)] | CP(0, 6) hi = 0,45926 | sí |
| README:93, BENCHMARK:375 | Paderborn-A 0,98 [0,93; 1,00], violación (3 unidades) | lo 0,93 > 0,05 → violación; robusto también con CP(3, 3) lo = 0,292 | sí |
| README:92, BENCHMARK:383 | IMS 0,03 [0,03; 0,04], potencia insuficiente | 0,03328 [0,02771; 0,03853], n = 8 → potencia insuficiente (`s5/metrics.json`) | sí (IC optimista, STAT-11) |
| README:100 | IMS 79,0 h y 74,7 h; tercero 608,0 h; falla el del ensayo 3 | 79,05; 74,67; 607,97; 0,0 (sin evento) (`s5/metrics.json`) | sí |
| MODEL_CARD:49, BENCHMARK:217 | 0,22 por 100 h [0,05; 0,64] | k = 3, T = 1369,6 h; Garwood χ²(0,025; 6)/2 = 0,619, χ²(0,975; 8)/2 = 8,767 → [0,045; 0,640] | sí |
| README:114 | IMS combinado 16 h 0,6 % [0,0; 1,8] | 0,00608 [0; 0,01825]; reproducido como artefacto del percentil (una unidad al 4,9 %) | sí, pero IC no fiable (STAT-1) |
| README:101 | Paderborn env_sk 0,00 falsas alarmas | 0/3 [0; 0] bootstrap; regla vigente → CP [0; 70,8 %] → potencia insuficiente | número sí; presentación no (STAT-6) |
| README:112, api.py:69-74 | 24 s (combinado) y 8 s (un detector) | n_cal ≥ 2k/α: 120 y 40 ventanas de 0,1 s, la mitad calibra → 24 s y 8 s; p mín. 6/121 = 0,0496 < 0,05 | sí |

## Lo que está bien

- **p-valor conformal** (`conformal.py:14-18`): (1 + #{s_cal ≥ s})/(n+1), empates contados a favor de no alarmar,
  alarma estricta p < α: válido y algo conservador. Test de cobertura i.i.d. (`tests/test_conformal.py:8-17`).
- **Combinaciones válidas bajo cualquier dependencia**: Bonferroni de 2 y 3 detectores; mezcla por cuantiles de Rüger
  (factor K/r ≤ 2, conservador con K impar, `api.py:103-108`); p_snap de IMS con la cota de Markov bien derivada
  (PROTOCOL.md:540-545). No se usa Fisher ni el mínimo sin corregir.
- **Separación**: ajuste (banda SK, RMS de referencia, MinCovDet) solo con la primera mitad; calibración con la
  segunda (`api.py:200-214`); en S1, bloques [0,4) / [4,6) / hueco / [7,10) sin solape de ventanas; en el escenario
  II, leave-one-bearing-out con línea base y calibración en rodamientos distintos (`bench/evaluate.py:107-118`).
  No he visto ningún ajuste de escaladores, bandas ni umbrales con datos de test; z_min y m_min se fijan en CWRU.
- **Mínimo de calibración** de la API (`api.py:69-74`) correcto también para α no "redondos"; `low_calibration`
  avisa cuando va justo.
- **`false_alarm_verdict`** implementa exactamente los cinco niveles y su orden (PROTOCOL.md:967-973); sus tests
  cubren el caso límite hi = 2α.
- **Honestidad**: hipótesis marginal/por ventana/intercambiabilidad repetidas en todos los documentos; ningún score
  llamado probabilidad; reevaluaciones no independientes marcadas (salvo S3, STAT-5); lectura honesta añadida en
  S4_v5 (BENCHMARK.md:276); "no alcanzable" separado de "cumple" y de "viola".
- **Reproducibilidad**: cada cifra de BENCHMARK que he buscado está en `results/*/metrics.json` con el mismo redondeo.
