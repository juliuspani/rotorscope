# PROTOCOL — Rotorscope

Este fichero se guarda en git ANTES de cualquier evaluación final. `rotorscope.bench.final` se niega a ejecutarse si
tiene cambios sin guardar y registra el hash del commit en `results/<paso>/git_hash.txt`. Cualquier cambio posterior se
declara como PROTOCOL_vN, con su motivo, en DECISIONS.md.

---

## S1 — Detector conformal (PROTOCOL v1, 2026-11-18)

### Hipótesis declaradas
- La garantía conformal P(p ≤ α) ≤ α es **marginal, por ventana y solo bajo intercambiabilidad** entre los sanos de
  calibración y los de test. No implica nada por máquina, por grabación, por hora ni bajo cambio de condiciones.
  "No hay violación significativa" NO es una prueba de que la garantía se cumpla.
- Las ventanas de una grabación están correlacionadas en el tiempo. Un rodamiento o montaje distinto rompe en general
  la intercambiabilidad.
- Los scores no son probabilidades.

### Datos y unidades
- Test: Ottawa UORED-VAFCLS (DATA.md §2). Unidad = rodamiento físico (20). Desarrollo: CWRU (DATA.md §1).
- Señal: columna de vibración; fs = 42 kHz, sin remuestreo. Velocidad del eje = mediana del canal de velocidad del
  fichero (si está fuera de [1000, 2500] rpm, se usa la nominal de 1750 rpm y se registra).
- Ottawa solo se carga desde `rotorscope.bench.final`. Se permiten adaptaciones del lector al formato real de los
  ficheros (nombres de variables, cabeceras) si no cambian ningún parámetro de este protocolo. Se anotan en DECISIONS.md.

### Ventanas — DESVIACIÓN DECLARADA respecto al prompt del Paso 1
El prompt fijaba ventanas de 1 s. Con 1 s, el bloque de calibración del escenario I (4–6 s) tiene 2 ventanas y el
p-valor mínimo alcanzable es 1/(2+1) = 1/3. **Ninguna alarma sería posible para α ≤ 0,10.** Esto se deduce de la
aritmética del protocolo, sin mirar datos. Decisión: **ventanas de 0,1 s sin solape**, dentro de los mismos bloques
temporales. Así hay 40 ventanas de línea base, 20 de calibración y 30 de test, y p_min = 1/21 ≈ 0,048.
Consecuencias, declaradas de antemano:
- En el escenario I, α = 0,01 **no es alcanzable** (p_min > 0,01): FPR = 0 y detección = 0 por construcción. Se
  reporta como "α < p_min" y no se considera una violación ni una evidencia de validez.
- Con 0,1 s la resolución espectral es de 10 Hz (suficiente para f_eje ≈ 29 Hz y sus armónicos, aunque justa).

### Escenario I — intra-unidad
Para cada rodamiento i, con su grabación sana H-i-0:
- línea base = ventanas de los segundos [0, 4); calibración conformal = [4, 6); hueco = [6, 7); test sano = [7, 10).
- Test con fallo: tramo [7, 10) de sus grabaciones "en desarrollo" (i-1) y "fallo" (i-2). Se usa el mismo tramo de
  30 ventanas en todas las grabaciones de test, para que la alarma de grabación sea simétrica.

### Escenario II — entre unidades (leave-one-bearing-out)
- Para cada rodamiento i: los demás rodamientos de su grupo, ordenados por número, se reparten alternadamente: los de
  posición par forman la **línea base** y los de posición impar la **calibración** (grabaciones sanas completas, 0–10 s).
  Así la calibración contiene rodamientos que la línea base no ha visto, como pasará con el rodamiento de test.
- Test: tramo [7, 10) de H-i-0, i-1 e i-2 (igual que en I).
- **Grupos**: por modelo de rodamiento (6203ZZ / FAFNIR 203KD) **solo si la asignación rodamiento↔modelo está
  verificada** en la documentación (DATA.md). Si no lo está (estado a 2026-11-18), los grupos son las **condiciones de
  carga documentadas** en el artículo: {11–15} (bola, 0 N) y {1–10, 16–20} (400 N). Mezclar ambas cargas rompería la
  intercambiabilidad por diseño.

### Score de Rotorscope (versión S1)
Por ventana, sin etiquetas de fallo:
1. log(RMS / mediana del RMS de la línea base);
2. log(curtosis);
3. log(factor de cresta);
4. curtosis espectral máxima entre 8 bandas contiguas de igual anchura en [500 Hz, 0,9·fs/2]
   (SK = E|z|⁴/(E|z|²)² − 2 sobre la señal analítica de cada banda, Butterworth de orden 4 con filtfilt);
5. log(energía de modulación de la envolvente) en la banda **elegida con la línea base**: la de mayor SK mediana en la
   línea base. Energía = potencia del espectro de e/mean(e) − 1 entre 5 y 500 Hz;
6. log(fracción de potencia en los armónicos k·f_eje, k = 1…5, ±5 Hz) respecto a la potencia en [10 Hz, 5,5·f_eje].

Score = distancia de Mahalanobis al cuadrado respecto a la línea base, con localización y covarianza robustas
(MinCovDet, random_state = semilla).

### Referencias (misma línea base, calibración, ventanas y unidades)
- score = RMS de la ventana;
- score = curtosis de la ventana;
- score = energía de modulación de la envolvente en la banda fija de 2000–5000 Hz.

### p-valor conformal y alarma
- p = (1 + #{s_cal ≥ s}) / (n_cal + 1), una cola (score alto = anómalo).
- Alarma de grabación: ≥ 3 ventanas con p < α entre las 30 del tramo de test. (Aunque los p-valores sean válidos e
  independientes, el FPR por grabación con α = 0,05 es ≈ 0,19. Se reporta tal cual.)

### Métricas (α ∈ {0,01; 0,05; 0,10})
1. **Validez**: FPR por ventana en test sano = media de los FPR por rodamiento. IC 95 % por bootstrap de rodamientos
   (2000 réplicas, percentil). Hay **violación** si el límite inferior del IC > α.
2. **FPR por unidad**: rodamientos sanos con alarma de grabación, con IC de Clopper-Pearson al 95 %.
3. **Detección por unidad** con α = 0,05: rodamientos "en desarrollo" y "fallo" con alarma, con Clopper-Pearson.
4. **AUROC por ventana** (sano frente a "fallo", y sano frente a "en desarrollo"): se calcula por rodamiento (sus 30
  ventanas sanas de test frente a sus 30 de fallo) y se promedia. IC por bootstrap de rodamientos.
5. **Comparación pareada** con cada referencia: McNemar exacto bilateral sobre rodamientos (detección con α = 0,05) y
   bootstrap pareado por rodamiento de la diferencia de AUROC medio (Rotorscope − referencia).

Semilla global: 20261118. Bootstrap: 2000 réplicas.

### Regla de decisión (definida de antemano; con n ≈ 20 los IC serán anchos y se reportan así)
Se evalúa en este orden:
1. **NO-GO** si hay violación significativa en el escenario I en algún α, o si la detección de "fallo" en I con
   α = 0,05 es < 0,50.
2. **GO** si: no hay violación en I en ningún α; la detección de "fallo" en I con α = 0,05 es ≥ 0,80 (punto); el AUROC
   de "fallo" en I es ≥ el de la mejor referencia (punto) y no significativamente peor (límite superior del IC de la
   diferencia ≥ 0); **y además** no hay violación en II. (Interpretación: el texto del plan pone "validez en I pero
   violación en II" dentro de REVISAR, así que una violación en II impide el GO.)
3. **REVISAR** en cualquier otro caso, indicando el motivo: violación en II (→ la línea base por máquina pasa a ser
   requisito documentado), no superar a la mejor referencia (→ el valor está en la calibración y la abstención) o
   detección de "fallo" entre 0,50 y 0,80.

La mejor referencia es la de mayor AUROC medio de "fallo" en el escenario I.

### Figuras (elección fijada de antemano)
1. Espectro de envolvente del rodamiento 6 (primer rodamiento de pista externa), estado "fallo", en la banda de máxima
   SK. Como la geometría de Ottawa no está verificada (falta el ángulo de contacto), solo se marcan los armónicos de
   la velocidad de giro, y se indica en la figura.
2. p-valores en el tiempo, escenario I, rodamiento 6: test sano frente a "fallo".
3. FPR empírico frente a α, por escenario (Rotorscope).

### Qué se ajustó en CWRU (desarrollo)
Nada se ajusta mirando el test de Ottawa. Todos los parámetros anteriores son reglas fijas. CWRU (`bench.dev`) solo se
usó para comprobar que el código funciona de punta a punta (3 cargas con grabación sana de ≥ 10 s), sin ajustar
umbrales ni bandas.

---

## PROTOCOL_v2 (2026-11-18) — cambios para los pasos siguientes y sección S2

S1 (arriba) queda congelado tal como se evaluó (commit `62db617`). Los cambios de v2 los decidió Julián tras el
veredicto REVISAR de S1 y se aplican **desde el Paso 2**, antes de cualquier evaluación nueva.

### Cambios de v2
1. **Rodamientos de bola 11–15 fuera del análisis PRINCIPAL**: su sano se grabó a 400 N y sus fallos a 0 N, así que
   la carga está confundida con el fallo. Se reportan aparte como "confundidos", con las mismas métricas.
2. **Geometría por rodamiento no verificada → dos geometrías candidatas** (DATA.md): 6203ZZ (catálogo NSK) y FAFNIR
   203KD (Timken no publica las bolas; se usa el artículo del dataset). Para cada grabación se calcula la evidencia
   con LAS DOS, y solo se diagnostica si ambas superan los umbrales y coinciden en el defecto. Si no:
   `ABSTAIN("geometry_ambiguous")`. Prohibido elegir la geometría a partir de picos observados en Ottawa.
3. **Ventanas de identificación**: espectro de envolvente de la grabación completa (10 s → resolución 0,1 Hz).
4. **z_min y m_min solo con CWRU** (geometría verificada en la web de CWRU).

## S2 — Identificación del defecto con abstención

### Entrada y alarma
- Grabaciones "en desarrollo" y "fallo" de cada rodamiento de Ottawa. Verdad = tipo de fallo del rodamiento.
- Alarma = detector S1 congelado, escenario I, α = 0,05, ≥ 3 de 30 ventanas (recalculado con el mismo código y la
  misma semilla). Sin alarma → `ABSTAIN("no_alarm")`.

### Evidencia física (`physics.evidence`)
- Espectro de envolvente de la grabación completa en la banda de máxima curtosis espectral mediana (8 bandas fijas,
  como S1), hasta 1000 Hz. f_eje = velocidad registrada en el fichero.
- Frecuencias de defecto (BPFO → externa, BPFI → interna, BSF → bola, FTF → jaula) con cada geometría candidata.
- Para los armónicos k = 1, 2, 3: el mayor pico en ±2 % de k·f_defecto, excluyendo ±0,5 Hz alrededor de los
  armónicos del eje (no son evidencia de defecto). z = (pico − mediana)/(1,4826·MAD) del suelo local (bins en ±10 %
  del objetivo, fuera de la ventana de búsqueda). **Score del defecto = media de los tres z.** Las bandas laterales
  (BPFI ± f_eje, BSF ± FTF) se reportan, pero no entran en el score.

### Política (`identify.identify`), en este orden de motivos
`no_alarm`; `rpm_missing`; `geometry_unverified` (alguna geometría candidata sin fuente); `fs_insufficient`
(fs/2 < 3·BPFI); `clipping` (más del 0,01 % de las muestras exactamente en max|x|); y con la evidencia:
`weak_evidence` (score máximo < z_min); `ambiguous` (margen entre el 1.º y el 2.º < m_min); `geometry_ambiguous`
(alguna geometría supera los umbrales pero no todas, o no coinciden). Sin probabilidades.

**Política operativa: z_min = 25, m_min = 5**, elegidos SOLO con CWRU (`uv run python -m rotorscope.bench.dev --step
s2` → `results/dev/s2_calibration.json`). Regla: máxima cobertura con precisión ≥ 0,90; empate → mayor z_min y m_min.
En CWRU: cobertura 0,611, precisión 0,909 (n = 36 grabaciones de 4 cargas; no son independientes).

### Métricas (análisis principal = rodamientos 1–10 y 16–20; los "confundidos" 11–15 aparte)
- Cobertura y precisión condicionada sobre grabaciones, con IC 95 % por bootstrap de rodamientos (2000 réplicas,
  semilla 20261118).
- Curva riesgo-cobertura: barrido de z_min de 0 a 150 con m_min = 5.
- Abstenciones por motivo; matriz de confusión de lo no abstenido; cobertura y precisión por estado.
- Referencia **"siempre diagnosticar"**: el defecto con mayor score medio entre las dos geometrías, sin abstención
  (cobertura 1). Diferencia pareada (precisión de la política − precisión de "siempre"), con bootstrap por rodamiento.

### Regla de decisión
- La política operativa no puede tener una cobertura < 0,30. Si la tiene → **REVISAR** (política no válida).
- **GO** si la precisión condicionada supera a la de "siempre diagnosticar" (punto) y el IC 95 % pareado de la
  diferencia tiene un límite inferior ≥ 0. (Interpretación de "su IC no queda por debajo": la diferencia no puede ser
  plausiblemente negativa.)
- **REVISAR** en cualquier otro caso.

### Figuras (elección fijada)
Riesgo-cobertura. Y del análisis principal, recorriendo los rodamientos en orden y luego los estados, el primer
acierto, la primera abstención y el primer error. Si un tipo no aparece, se dice y no se genera su figura.

## PROTOCOL_v3 (2026-11-18) — decisiones de Julián tras el REVISAR de S2, y sección S3

Guardado en git ANTES de cualquier evaluación de S3 en Ottawa; su hash va en DECISIONS.md. S1 (v1) y S2 (v2) no
cambian y sus resultados siguen publicados en `results/s1/` y `results/s2/`.

### Cambios de v3
- **A. Geometría FAFNIR 203KD**: se acepta la de los autores del dataset (no publicada por Timken). DATA.md lo dice.
- **B. Persistencia**: todo `metrics.json` desde S3 guarda los resultados POR UNIDAD (rodamiento o grabación):
  p-valores y scores de cada ventana de test, agregados (mediana, mínimo, nº de ventanas bajo cada α), alarmas, AUROC
  por unidad, severidad ordenada o no y, en identificación, diagnóstico y motivos de abstención por grabación.
- **C4. Análisis principal sin los rodamientos 11–15** (carga confundida: sano a 400 N, fallo a 0 N) en detección,
  severidad e identificación. Se reportan aparte como "confundidos", con el mismo código.

### C1 — Regla física de confusión con armónicos del eje
- Una línea k·f_defecto (k = 1, 2, 3) **no cuenta como evidencia** si su ventana de búsqueda (±2 % de la línea)
  contiene algún armónico m·f_eje con m = 1..10. El score del defecto pasa a ser la media de los z de sus líneas
  utilizables.
- Si un defecto se queda sin líneas utilizables → `ABSTAIN("shaft_harmonic_overlap")`. Interpretación PRINCIPAL
  (literal, `overlap_rule = "any"`): basta con que UN defecto, con alguna geometría candidata, se quede sin líneas,
  porque ese defecto no se puede ni confirmar ni descartar. Interpretación SECUNDARIA, declarada ahora y reportada
  aparte (`"exclude"`): los defectos sin líneas salen del ranking y solo se abstiene por este motivo si no queda
  ninguno.
- **Esta regla se motivó al ver los errores "interna → bola" de S2 en Ottawa.** Su re-evaluación en Ottawa se reporta
  como **"no independiente"**; la prueba independiente será Paderborn (Paso 4). El resultado original de S2 se
  mantiene publicado y no se sustituye.
- **Consecuencia previsible, calculada solo con la geometría (sin datos):** con tolerancia 2 % y m = 1..10, en Ottawa
  BPFO = 3,05·f_eje (1–3× a 1,7 % de 3, 6 y 9·f_eje) y BSF = 1,99·f_eje (1–3× a 0,3 % de 2, 4 y 6·f_eje) no conservan
  ninguna línea; BPFI = 4,95·f_eje solo conserva la 3× (14,8·f_eje, m > 10); FTF conserva las tres. Con la regla
  principal TODA grabación de Ottawa se abstendrá por `shaft_harmonic_overlap`. En CWRU (6205) solo se pierde la 3×
  de BSF y ningún defecto se queda sin líneas.
- z_min y m_min se recalibran SOLO con CWRU con la regla C1 y el mismo criterio de S2 (máxima cobertura con precisión
  ≥ 0,90): `uv run python -m rotorscope.bench.dev --step s3` → `results/dev/s3_calibration.json`. Resultado (ambas
  interpretaciones): **z_min = 25, m_min = 5** (cobertura 0,611, precisión 0,909 en CWRU), iguales a S2.
- Alarma de entrada, geometrías, ventanas de envolvente y demás motivos: idénticos a S2.

### C2 — Score revisado, pre-registrado
- (a) **RMS relativo a la línea base** como score de primera clase: RMS de la ventana / mediana del RMS de la línea
  base. Dividir por una constante no cambia el orden ni los p-valores: coincide con la referencia "RMS" de S1, y por
  eso es la misma entrada en las tablas.
- (b) **Score combinado (primario de S3)**: p_comb = min(1, 2·min(p_RMS, p_Mahalanobis)) por ventana (Bonferroni),
  con los dos p-valores conformales calculados con la MISMA línea base y calibración. Es un p-valor válido bajo
  cualquier dependencia entre los dos: P(p_comb ≤ α) ≤ P(p_RMS ≤ α/2) + P(p_Mah ≤ α/2) ≤ α (marginal, por ventana,
  bajo intercambiabilidad).
- p mínima del combinado = 2/(n_cal + 1). **En el escenario I (n_cal = 20) es 0,095: α = 0,05 y α = 0,01 NO son
  alcanzables** y el combinado no puede alarmar con el α operativo; se reporta "no alcanzable" (como α = 0,01 en S1)
  y se reporta también α = 0,10. En el escenario II (n_cal ≈ 700) no hay ese problema.
- Ambos (y todas las referencias) se evalúan en los escenarios I y II de S1 (mismas ventanas de 0,1 s, mismos
  bloques, mismo leave-one-bearing-out). En el análisis principal (C4) el escenario II tiene un solo grupo (400 N,
  15 rodamientos): línea base y calibración con los otros 14, en orden de id alterno, como en S1.

### C3 — Alarma por grabación calibrada (escenario II)
- Estadístico de grabación T = nº de ventanas de la grabación COMPLETA (10 s, 100 ventanas) con p < 0,05.
- Para el rodamiento u, su p-valor de grabación se calibra con los T de las grabaciones sanas completas de los DEMÁS
  rodamientos del grupo (leave-one-out): cada T_v se calcula evaluando v como test con el mismo leave-one-bearing-out
  del escenario II (modelo con todos menos v). p_rec = (1 + #{v ≠ u: T_v ≥ T_u}) / (n + 1). **Alarma si p_rec ≤
  α_rec = 0,10.** Por simetría, bajo intercambiabilidad entre rodamientos sanos, P(p_rec ≤ α) ≤ α para la grabación
  sana de u. Límite declarado: los modelos de los v incluyen la grabación SANA de u (nunca sus grabaciones con fallo).
- Con n = 14 rodamientos de calibración la **p mínima alcanzable es 1/15 = 0,067**: α_rec = 0,05 no es alcanzable, por
  eso α_rec = 0,10. En los confundidos (n = 4) la p mínima es 0,2: no pueden alarmar.
- Se reportan el FPR por unidad (sanos con alarma) y la detección de 'en desarrollo' y 'fallo', con Clopper-Pearson.
- En el escenario I la alarma de grabación sigue siendo la de S1 (≥ 3 de 30 ventanas con p < 0,05).

## S3 — Referencias completas, severidad ordinal y source-only

**Referencias de detección** (todas con la MISMA línea base, calibración conformal, ventanas y unidades):
Mahalanobis S1; RMS relativo (= RMS); combinado (C2b); curtosis; energía de envolvente en la banda de máxima curtosis
espectral (elegida con la línea base, `env_sk`); energía de envolvente en banda fija 2–5 kHz (la de S1, `env_fixed`);
y **source-only XGBoost** (`xgb_source`).

**Source-only XGBoost**: 9 features temporales (max, min, mean, std, RMS, skew, curtosis, factor de cresta, factor de
forma). Entrenado con TODO CWRU (12 kHz; clases comunes normal / pista interna / pista externa; los fallos de bola de
CWRU no se usan) en ventanas de 2048 muestras, con pesos equilibrados por clase y parámetros fijos (200 árboles,
profundidad 4, learning rate 0,1, `hist`, 1 hilo, semilla 20261118). En Ottawa se aplica SIN adaptar: la señal se
remuestrea a 12 kHz y se usan las mismas ventanas de 0,1 s (1200 muestras) que el resto. Score de detección =
1 − P(normal). Identificación: mayoría de ventanas de la grabación completa entre las 3 clases, solo en los
rodamientos de pista interna y externa (1–10), frente a S2 en las mismas grabaciones. La diferencia de longitud de
ventana (2048 frente a 1200 muestras) y de unidades del sensor forma parte del cambio de dominio que se mide.

**AUROC**: principal = AUROC sobre −log10(p conformal) para TODOS los métodos (misma calibración; el combinado no tiene
otro score). Secundario = AUROC sobre el score bruto (como S1). Motivo (visto en CWRU, desarrollo): el combinado se
satura en su p mínima y compararlo con scores brutos sin límite sería injusto.

**Severidad ordinal**: proporción de rodamientos con mediana(sano) < mediana(en desarrollo) < mediana(fallo) en el
bloque de test, con Clopper-Pearson. Principal sobre −log10 p; secundaria sobre el score bruto. **No es una severidad
calibrada.**

**Comparaciones pareadas por rodamiento** (combinado frente a cada método): McNemar exacto sobre la alarma de
grabación ('en desarrollo' y 'fallo'; I: ≥ 3 de 30 con α = 0,05; II: C3) y bootstrap pareado de la diferencia de
AUROC (2000 réplicas, semilla 20261118).

**Identificación**: re-evaluación de S2 con C1 (principal "any" y secundaria "exclude"), **no independiente**; y
XGBoost source-only en 1–10. Sin regla de decisión: es descriptivo.

### Regla de decisión de S3 (detección, análisis principal)
**GO** si se cumplen las cuatro condiciones; **REVISAR** en otro caso:
1. El combinado no tiene violaciones de validez por ventana (límite inferior del IC del FPR > α) en I ni en II, en
   los α alcanzables.
2. C3 del combinado: α_rec alcanzable y sin violación del FPR por unidad (límite inferior de Clopper-Pearson ≤ 0,10).
3. ΔAUROC (combinado − RMS) sobre p-valores, 'fallo', escenario II: límite inferior del IC ≥ −0,05 (no inferioridad).
4. Detección de 'fallo' con C3: combinado ≥ RMS (punto).

### Ejecución y salidas
`uv run python -m rotorscope.bench.final --step s3`, una sola vez → `results/s3/` (report.md, metrics.json con
resultados por unidad, config.yaml, git_hash.txt y figuras). BENCHMARK.md v1 se escribe a partir de `results/s1`,
`results/s2` y `results/s3`. Figuras con la norma "Figuras" de CLAUDE.md: AUROC por método, alarma por grabación (C3)
y severidad ordinal.
