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

## PROTOCOL_v4 (2026-11-18) — decisiones de Julián tras el GO de S3, y sección S4

Guardado en git ANTES de cualquier evaluación en Paderborn; su hash va en DECISIONS.md. S1–S3 (v1–v3) no cambian y
sus resultados siguen publicados en `results/s1`–`results/s3`.

### Cambios de v4
1. **Escenario I: no se cambia α.** El combinado de Bonferroni necesita **n_cal ≥ 2/α − 1 ventanas sanas de
   calibración (39 para α = 0,05)**. En Ottawa-I hay 20: es inalcanzable por el diseño del dataset (10 s de grabación
   sana por rodamiento), no por el método. Se documenta en BENCHMARK.md.
2. **Severidad sobre scores continuos** (RMS relativo bruto y Mahalanobis bruto), pre-registrada en §S4. La medida sobre
   p-valores de S3 se saturaba.
3. **Regla C1 revisada** (sustituye al 2 % fijo):
   - (a) **f_eje estimada del espectro** (`rotorscope.speed.estimate_shaft_frequency`): señal bajada a ≈ 2 kHz
     (`resample_poly`), segmentos de 1 s sin solape, Hann, relleno de ceros ×16, espectro de potencia medio; f̂ = pico
     máximo en ±5 % de la velocidad de referencia (registrada; nominal si falta), con interpolación parabólica sobre
     log-potencia (sin interpolar si el máximo cae en el borde, que se marca). **σ_f = desviación típica de f̂ en 200
     réplicas bootstrap de los segmentos** (semilla 20261118). Validación SOLO con datos de velocidad conocida: CWRU
     (desarrollo, `bench.dev --step s4`: error absoluto mediano 0,010 Hz, p90 0,039 Hz, máximo 0,16 Hz; σ_f mediana
     0,009 Hz; |error| ≤ 3σ_f en el 95 %) y Ottawa (dentro de `bench.final --step s4`, solo se reporta; no se usa para
     elegir nada). En Paderborn el error frente al canal de velocidad se reporta como descriptivo.
   - (b) **Tolerancia física** del solape defecto–armónico del eje: una línea k_d·f_defecto (k_d = 1, 2, 3) no es
     utilizable si |k_d·f_defecto − k·f̂| ≤ tol_k = max(2·Δf_bin, 3·k·σ_f) para algún armónico k = 1..10, con Δf_bin la
     resolución del espectro de envolvente de la medición (≈ 0,25 Hz con 4 s). f̂ se usa en TODA la identificación
     (frecuencias de defecto, exclusión de ±0,5 Hz alrededor de los armónicos del eje y solape). La detección sigue
     usando la velocidad registrada (feature de armónicos de S1, sin cambios).
   - (c) **Regla principal en Paderborn = "any" con la tolerancia física.** Se reporta también "any" con el 2 % fijo
     (misma f̂), por transparencia. z_min y m_min recalibrados SOLO con CWRU con el criterio de S2 (máxima cobertura
     con precisión ≥ 0,90), con f̂ y cada regla (`results/dev/s4_calibration.json`): **z_min = 25, m_min = 5** en las
     dos (cobertura 0,611, precisión 0,909 en CWRU), iguales a S2/S3.
   - (d) **Esta revisión se motivó por los resultados de Ottawa (S2/S3).** Paderborn es su primera prueba
     independiente.
   - Consecuencia calculable solo con la geometría (hojas de datos, f nominal, Δf_bin = 0,249 Hz), escrita antes de
     evaluar. Rodamientos IBU/MTK (primitivo 29,05 mm; BPFO 3,071, BPFI 4,929, BSF 2,036, FTF 0,384 × f_eje): con el
     **2 % fijo**, BSF pierde sus tres líneas (a 0,9 / 1,8 / 2,7 Hz de 2, 4 y 6·f_eje a 1500 rpm) y BPFI la 1× y la 2×;
     con la **tolerancia física** y σ_f ≤ 0,05 Hz no se pierde ninguna (el caso más justo es BSF 1× a 900 rpm: 0,54 Hz
     de 2·f_eje frente a tol = 0,50 Hz; se perdería con σ_f > 0,09 Hz). Rodamientos FAG (primitivo 28,55 mm: KA04, KA15,
     KB24, KB27, KI16, KI21; BSF = 1,997·f_eje): **BSF cae sobre 2, 4 y 6·f_eje (a 0,08–0,25 Hz) también con la
     tolerancia física**, y con el 2 % fijo además BPFO. Por tanto: con "any" y el 2 % fijo **toda medición de
     Paderborn se abstendrá**; con "any" y la tolerancia física **los 6 rodamientos FAG se abstendrán siempre**
     (`shaft_harmonic_overlap`: la bola no se puede ni confirmar ni descartar), lo que limita la cobertura máxima del
     análisis principal a 7/11 rodamientos.
4. **Persistencia (decisión 4):** lo que es por ventana va a `results/<paso>/per_window.parquet` (zstd); metrics.json
   guarda solo agregados y resultados por unidad. S3 se migra sin reevaluar (`scripts/migrate_s3_parquet.py`, que
   comprueba los agregados y que metrics.json + parquet reproducen exactamente el original). En S4, por tamaño,
   `per_window.parquet` contiene los escenarios A y C; B y la variante se guardan por medición en
   `per_measurement.parquet` (se pueden recalcular con el mismo código y semilla).

## S4 — Paderborn (banco independiente, daños reales y artificiales, cambio de condiciones)

### Datos y unidades
- KAt Bearing DataCenter, Universität Paderborn (DATA.md §3; CC BY-NC 4.0). 32 rodamientos 6203: sanos K001–K006,
  12 con daño artificial (tabla 4 de Lessmeier et al. 2016) y 14 con daño real de ensayos de vida acelerados (tabla 5).
  Cuatro condiciones (tabla 6): N15_M07_F10 (1500 rpm, 0,7 Nm, 1000 N; **condición principal**), N09_M07_F10,
  N15_M01_F10, N15_M07_F04. 20 mediciones de ≈ 4 s por rodamiento y condición. Vibración `vibration_1` a 64 kHz, sin
  remuestrear. Velocidad registrada = mediana del canal `speed` (si se aparta > 5 % de la nominal, la nominal).
- **Unidad independiente = el rodamiento.** IC 95 %: **bootstrap jerárquico** (rodamientos con reemplazo y, dentro de
  cada uno, mediciones con reemplazo; 2000 réplicas, semilla 20261118); Clopper-Pearson para proporciones de
  rodamientos. Las tasas por medición son medias por rodamiento (media de medias).
- Ventanas de 0,1 s sin solape (40 por medición), las mismas features y métodos de S3: Mahalanobis S1, RMS relativo,
  **combinado de Bonferroni (primario)**, curtosis, envolvente con banda por SK, envolvente con banda fija y XGBoost
  source-only (entrenado con todo CWRU, aplicado sin adaptar: Paderborn se remuestrea a 12 kHz para sus features).
- Paderborn solo se carga en `bench.final`. Antes de evaluar solo se auditan estructura y metadatos
  (`scripts/audit_paderborn.py`: ficheros, canales, longitud, velocidad/par/fuerza registrados y hojas de datos; nunca
  el contenido de la vibración). Resultado (DATA.md §3): 2560 ficheros; **`N15_M01_F10_KA08_2.mat` no se puede leer
  y se excluye** (KA08 tiene 19 mediciones en esa condición); las mediciones duran 249 940–299 038 muestras (39–46
  ventanas de 0,1 s; se usan todas); el par registrado no coincide con el nominal (se reporta, no se usa).
- **Geometría por rodamiento** desde su hoja de datos: 6203, 8 bolas de 6,75 mm, 0°; diámetro primitivo 29,05 mm (IBU,
  MTK) o **28,55 mm (FAG: KA04, KA15, KB24, KB27, KI16, KI21)**. Todas con fuente → verified = true.

### Escenarios
- **Reparto de los sanos** (fijado de antemano; los sanos de calibración nunca entran en el test): línea base =
  **K001**; calibración conformal = **K002 y K003**; sanos de test = **K004, K005, K006**. Dos rodamientos de
  calibración (40 mediciones) en vez de uno porque el combinado necesita n_cal ≥ 2/α − 1 = 39 calibraciones por
  medición (cambio 1), y porque más rodamientos de calibración protegen mejor la intercambiabilidad entre rodamientos.
- **A, misma condición**: para cada condición c, línea base y calibración en c; test = sanos de test y los 26 dañados
  en c.
- **B, condición distinta**: línea base y calibración en c; test en c' ≠ c (12 pares ordenados).
- **Variante (adicional, no sustituye a B): "calibración por condición conocida".** Solo en los pares de B en los que
  el combinado tenga alguna violación (validez por ventana o FPR por medición): misma línea base (c) y calibración
  conformal con K002 y K003 en c'. Se reportan todos los métodos en esos pares.
- **C, intra-rodamiento por bloques temporales** (DESVIACIÓN DECLARADA respecto a "intra-medición"): una medición de
  4 s da 40 ventanas, y con línea base, calibración y test dentro de ella la calibración tendría ≤ 15 ventanas (p mínima
  del combinado ≥ 0,125). Además los rodamientos dañados no tienen tramo sano. Por eso C usa las 20 mediciones
  consecutivas de cada rodamiento y condición: **1–10 línea base, 11–15 calibración, 16–20 test** (se asume que la
  numeración sigue el orden temporal de registro). Solo mide **validez por ventana**: sanos (principal, 6
  rodamientos) y dañados (estacionariedad, secundario, 26).

### Alarma y p-valores
- Por ventana: p = (1 + #{s_cal ≥ s}) / (n_cal + 1) frente a las ventanas de calibración (1600 en A/B); combinado =
  min(1, 2·min(p_RMS, p_Mahalanobis)).
- **Por medición** (detección): score de la medición = mediana del score de sus 40 ventanas; p-valor conformal frente
  a las medianas de las 40 mediciones de calibración (K002, K003); combinado = Bonferroni de los p-valores por medición
  de RMS y Mahalanobis (p mínima 2/41 = 0,049). **Alarma si p < α = 0,05.** Válido marginalmente por medición si las
  mediciones sanas de calibración y de test son intercambiables (rodamientos sanos intercambiables).

### Métricas (A y B; C solo validez)
1. **Validez por ventana**, α ∈ {0,01; 0,05; 0,10}: FPR de las ventanas de los sanos de test; media por rodamiento con
   IC jerárquico. Violación si el límite inferior > α (solo si α > p mínima). Limitación declarada: el IC remuestrea
   los rodamientos y mediciones de TEST con el conjunto de calibración fijo; no incluye la variabilidad de haber sacado
   esa calibración (en una simulación intercambiable con 400 ventanas de calibración, el FPR condicionado a la
   calibración varió ±0,013 alrededor de 0,047). Con 3 rodamientos sanos de test una "violación" puede deberse a eso;
   se reporta igual, con la misma regla que S1–S3.
2. **FPR por medición** (sanos de test con alarma, α = 0,05): media por rodamiento, IC jerárquico, violación igual.
3. **Detección por medición** con α = 0,05, **daños artificiales y reales por separado**: media por rodamiento de la
   fracción de mediciones con alarma, IC jerárquico. Secundario: rodamientos con alarma en ≥ 50 % de sus mediciones,
   con Clopper-Pearson.
4. **AUROC por medición** (sanos de test frente a dañados, agrupando mediciones), artificial y real por separado:
   principal sobre −log10(p por medición) para todos los métodos; secundario sobre el score bruto (no el combinado).
   IC por bootstrap jerárquico estratificado (sanos y dañados por separado).
5. **Comparación pareada** (A, cada condición): combinado frente a cada método, ΔAUROC p con las mismas réplicas y
   McNemar exacto sobre la detección por mayoría de cada rodamiento dañado.
6. **Severidad** (decisión 2; A, cada condición; descriptiva): **τ_b de Kendall** entre el nivel de extensión del daño
   (0 = sanos de test; 1–3 según las tablas 4 y 5) y la mediana del score de las 20 mediciones de cada rodamiento, para
   **RMS relativo bruto y Mahalanobis bruto**; artificial y real por separado; IC por bootstrap de rodamientos. No es
   una severidad calibrada.

### Identificación (Paso 2 con la regla C1 revisada)
- Mediciones de rodamientos dañados. Alarma de entrada = combinado, escenario A, por medición, α = 0,05. Espectro de
  envolvente de la medición completa en la banda de máxima SK (8 bandas fijas), hasta 1000 Hz. Geometría de la hoja
  de datos de cada rodamiento (una por rodamiento, verificada). Resto de motivos y política, como S2 (z_min = 25,
  m_min = 5).
- Verdad: KA → pista exterior, KI → pista interior. **KB (daño en las dos pistas) aparte**: no tiene una única verdad.
- **Análisis principal: daños reales de un solo componente** (KA04, KA15, KA16, KA22, KA30, KI04, KI14, KI16, KI17,
  KI18, KI21; n = 11 rodamientos), condición principal, regla física "any". Se reportan además los artificiales, KB y
  las demás condiciones, y la regla "any" con el 2 % fijo.
- Métricas de S2: cobertura y precisión condicionada con IC por bootstrap de rodamientos, "siempre diagnosticar" y su
  diferencia pareada, abstenciones por motivo y curva riesgo-cobertura (en metrics.json).

### Reglas de decisión
**Detección** (en este orden):
1. **NO-GO** si el combinado tiene alguna violación de validez por ventana en C (sanos, cualquier condición y α
   alcanzable) o si su detección por medición de daños reales en A, condición principal, es < 0,50.
2. **GO** si además: (a) en A, en las cuatro condiciones, el combinado no tiene violaciones de validez por ventana ni
   de FPR por medición; (b) en A, condición principal, daños reales: detección del combinado ≥ la del RMS (punto) y
   ΔAUROC p (combinado − RMS) con límite inferior ≥ −0,05.
3. **REVISAR** en otro caso. B no entra en el veredicto: es el diagnóstico de dónde falla la calibración; si viola, la
   calibración por condición pasa a ser un requisito documentado.

**Identificación** (regla de S2, análisis principal): GO si cobertura ≥ 0,30 y la diferencia pareada (precisión −
"siempre diagnosticar") es > 0 con límite inferior ≥ 0; REVISAR en otro caso (incluida cobertura < 0,30).

### Figuras (elección fijada, norma "Figuras" de CLAUDE.md)
1. `fig_validity_ABC.png`: FPR por ventana del combinado (α = 5 %) en A (4 condiciones), B (12 pares) y C (4
   condiciones, sanos), con IC y la línea de α.
2. `fig_detection_A.png`: detección por medición de cada método, artificial y real, A, condición principal.
3. `fig_envelope_real_outer.png`: espectro de envolvente de KA04 (primer daño real de pista exterior), condición
   principal, medición 1, con BPFO 1–3× y los armónicos de f̂.

### Ejecución y salidas
`uv run python -m rotorscope.bench.final --step s4`, una sola vez → `results/s4/` (report.md, metrics.json,
per_window.parquet, per_measurement.parquet, identification_rows.parquet, config.yaml, data_versions.json,
git_hash.txt, figuras). BENCHMARK.md
añade la sección Paderborn generada desde `results/s4`.

## PROTOCOL_v5 (2026-11-19) — decisiones de Julián tras el REVISAR de S4 (para los pasos siguientes)

Redactado y guardado en git SIN evaluar nada. S1–S4 (v1–v4) no cambian y sus resultados siguen publicados en
`results/s1`–`results/s4`. Lo que aquí se re-evalúe en Paderborn **no es independiente**: estas reglas se motivaron al
ver los resultados de S4. La evaluación de v5 se hará en un paso posterior, con su propia sección de ejecución y su
propia carpeta (`results/s4_v5/`), tras implementarla y con el visto bueno de Julián.

### Cambio de mensaje del producto (no cambia ningún dato)
- **Modo principal = línea base de la propia máquina** (Ottawa escenario I, Paderborn escenario C): validado en los dos
  bancos.
- **Modo entre máquinas** (Ottawa II, Paderborn A/B): **no validado; experimental, no recomendado**. Funcionó en
  Ottawa-II y falló en Paderborn-A/B. La API avisará cuando la línea base no sea de la misma máquina y condición.
- El valor de Rotorscope es calibrar cualquier detector frente a la historia sana de la máquina, avisar fuera de
  validez y abstenerse; no ser un detector superior. En Paderborn el mejor detector fue la envolvente con banda por
  curtosis espectral (BENCHMARK.md, "Modos de uso").

### a) Variante leave-one-healthy-bearing-out en Paderborn-A (VARIANTE, no sustituye a A)
- Para cada sano h ∈ {K001…K006} y cada condición c: los otros 5 sanos, ordenados por código, se reparten así:
  posiciones 1 y 3 → **línea base** (2 rodamientos); posiciones 0, 2 y 4 → **calibración conformal** (3 rodamientos,
  60 mediciones). Test = h y los 26 dañados en c. El combinado de 3 detectores (d) necesita n_cal ≥ 3/α − 1 = 59
  calibraciones por medición: con 60, p mínima = 3/61 = 0,049.
- Métricas de S4-A: FPR por medición en cada h (6 valores, uno por pliegue; IC por bootstrap jerárquico sobre los 6
  sanos), validez por ventana, detección por medición de los dañados (media de los 6 pliegues por rodamiento dañado),
  AUROC. Artificial y real por separado.
- Sigue siendo **modo entre máquinas**: aunque mejore, no cambia que ese modo es experimental.

### b) Exclusión de bandas de interferencia eléctrica conocidas — motivada por S4; re-evaluación en Paderborn NO independiente
- Configuración `interference_bands: [(f_centro, margen)]`, vacía por defecto en general. **Por defecto en Paderborn:
  [(16 000 Hz, 1 000 Hz)]**: la frecuencia de conmutación del inversor documentada (Lessmeier et al. 2016, §4.1:
  "switching frequency of 16 kHz") con un margen igual a la frecuencia máxima del espectro de envolvente analizado
  (1000 Hz). Justificación física: cualquier componente a menos de 1000 Hz de la portadora se demodula dentro del rango
  de envolvente que se analiza (0–1000 Hz) y aparece como una "huella" falsa; uno más lejano cae fuera.
- Regla: se descarta toda banda candidata de curtosis espectral que se solape con [f_centro − margen, f_centro +
  margen] (y con sus armónicos por debajo de 0,9·fs/2). Afecta a la banda elegida para la detección (env_sk y la
  feature de Mahalanobis) y para la identificación. La banda fija de 2–5 kHz no cambia.
- Motivación declarada: en S4 la banda elegida para KA04 (14,6–18,2 kHz) contenía los 16 kHz y su espectro de
  envolvente mostraba picos a múltiplos de ≈ 52,5 Hz que no son ni defecto ni eje (observación a posteriori).

### c) Velocidad de giro
- **Paderborn incluye la velocidad medida** (comprobado en la estructura de los ficheros: canal `speed` de `Y`, en rpm,
  a 4 kHz; auditoría de S4: mediana 1498–1502 rpm y 899–900 rpm). En v5, f_eje = mediana del canal `speed` / 60, y la
  incertidumbre σ_f = desviación típica del canal en la medición / 60 (fluctuación real de la velocidad durante los
  4 s). Sustituye en Paderborn a la estimación espectral de v4 (σ_f mediana 0,20 Hz en S4, frente a ≤ 0,05 Hz supuesto).
- Si un fichero no trae velocidad medida: **estimación con varios armónicos** del eje (1× a 5×) en lugar de uno:
  f̂ = argmax en ±5 % de la referencia de Σ_{k=1..5} log P(k·f) (espectro de potencia medio de segmentos de 1 s),
  con interpolación parabólica de esa suma; σ_f por bootstrap de segmentos (como v4). Se valida antes solo en CWRU
  (desarrollo) y se reporta en Ottawa.
- La tolerancia física de C1 (v4, b) no cambia: tol_k = max(2·Δf_bin, 3·k·σ_f).

### d) Detector por defecto: combinado de 3 detectores
- La **envolvente con banda por curtosis espectral (env_sk)** entra como detector de primera clase. Combinado por
  defecto = **Bonferroni sobre RMS relativo, Mahalanobis y env_sk**: p = min(1, 3·min(p_RMS, p_Mah, p_envSK)), con los
  tres p-valores de la MISMA línea base y calibración. Válido bajo cualquier dependencia (marginal, por ventana o por
  medición, bajo intercambiabilidad). **p mínima = 3/(n_cal + 1)**: necesita n_cal ≥ 3/α − 1 = 59 para α = 0,05. En
  Ottawa-I (20 ventanas) sigue sin ser alcanzable por el diseño del dataset.
- El combinado de 2 detectores de S3/S4 se sigue reportando como referencia.

### Qué no cambia
Unidad independiente, bootstrap jerárquico, umbrales de identificación (z_min = 25, m_min = 5; se recalibran solo con
CWRU si cambia la banda o la velocidad), reglas de decisión de S4 y figuras con la norma de CLAUDE.md.

## S5 — IMS: antelación de la alarma y falsas alarmas en el tiempo (configuración PROTOCOL_v5)

Guardado en git ANTES de cargar la vibración de IMS; su hash va en DECISIONS.md. Es la **primera prueba independiente
de las novedades de v5** (combinado de 3 detectores y exclusión configurable de bandas de interferencia): ninguna se
motivó con IMS. Modo de uso evaluado: **el principal (línea base de la propia máquina)**.

### Datos y unidades
- IMS Bearing Data (NASA PCoE, "4. Bearings"; IMS, University of Cincinnati, con Rexnord). DATA.md §5. Tres ensayos
  hasta el fallo, 4 rodamientos Rexnord ZA-2115 por ensayo, 2000 rpm constantes, snapshots de 1 s (20 480 muestras a
  20 kHz) cada 10 min (los 43 primeros del ensayo 1, cada 5 min). Huecos mayores = el banco se paró y se reanudó.
- **Rodamientos que fallan (Readme oficial, verificado en DATA.md §5)**: ensayo 1 → rodamiento 3 (pista interior) y
  rodamiento 4 (rodillo); ensayo 2 → rodamiento 1 (pista exterior); ensayo 3 → rodamiento 3 (pista exterior). Los
  otros 8 rodamientos-ensayo = **"no fallan"** (el Readme no cita defecto en ellos; no consta una inspección individual).
- **Ensayo 3 — discrepancia con el Readme (auditoría de estructura, DATA.md §5)**: el Readme da 4448 ficheros hasta el
  2004-04-04 19:01:57; el archivo contiene 6324 hasta el 2004-04-18 02:42:55, y los 4448 documentados son exactamente
  los primeros. **Análisis principal = rango documentado** (primeros 4448; "final del ensayo" = 2004-04-04 19:01:57),
  porque el Readme (recuento, final y rodamiento que falla) se refiere a él. **Sensibilidad, reportada aparte** = los
  6324 ficheros (línea base = primer 10 % de los 6324; final = último fichero). Ensayos 1 y 2: el archivo coincide con
  el Readme (2156 y 984 ficheros, mismo primer y último fichero).
- **Canal**: ensayos 2 y 3, el único canal de cada rodamiento; ensayo 1 (dos canales, x e y, por rodamiento), **el
  primero de cada par** (canales 1, 3, 5, 7), fijado sin mirar datos. El segundo canal no se evalúa.
- **Unidad independiente = el rodamiento dentro de su ensayo** (12 en total; 4 que fallan y 8 que no). Los 4
  rodamientos de un ensayo comparten eje, motor y paradas: no son independientes entre sí; n efectivo = 3 ensayos.
- Velocidad = nominal de 2000 rpm (Readme; no hay canal de velocidad). Se usa solo en la feature de armónicos del eje
  de Mahalanobis. No hay identificación en S5.
- **Interferencias**: el Readme no documenta inversor ni ninguna interferencia eléctrica (solo "AC motor" acoplado por
  correas; no se dice cómo se alimenta). Por la regla de v5 b) (sin fuente no se excluye nada):
  `interference_bands = []`, todas las bandas candidatas permitidas.
- IMS solo se carga en `bench.final`. Antes de evaluar solo se audita la estructura (`scripts/audit_ims.py`: nombres,
  fechas, intervalos, paradas, filas × columnas; nunca los valores de la vibración). Resultado en DATA.md §5.

### Línea base, calibración y p-valores
- Para cada rodamiento, con n = nº de snapshots de su ensayo: **línea base = primeros ⌊0,10·n⌋ snapshots**; de ellos,
  la **primera mitad (⌊n_base/2⌋) ajusta** (mediana del RMS, banda de envolvente por SK y Mahalanobis robusta) y la
  **segunda mitad calibra** (bloques contiguos en el tiempo). Monitorización = todos los snapshots siguientes.
- **Ventanas de 0,1 s** sin solape dentro de cada snapshot: 10 ventanas por snapshot (2000 muestras; se descartan las
  480 finales). Features y detectores de S1–S4 sin cambios (8 bandas candidatas entre 500 Hz y 9 kHz).
- **Comprobación previa**: n_cal (ventanas de calibración) ≥ 3/α − 1 = 59 en cada rodamiento (decisión de Julián) y,
  por la mezcla del snapshot (abajo), p_snap mínima del combinado 6/(n_cal + 1) < α, es decir n_cal ≥ 120; si no, se
  informa y se para (`bench.final` aborta antes de escribir nada). Con los recuentos de la auditoría (snapshots de
  línea base = ajuste + calibración; ventanas de calibración): ensayo 1 → 215 = 107 + 108 (1080); ensayo 2 → 98 =
  49 + 49 (490); ensayo 3 → 444 = 222 + 222 (2220); sensibilidad del ensayo 3 → 632 = 316 + 316 (3160). Se cumple.
- **p-valor por ventana**: conformal, p = (1 + #{s_cal ≥ s}) / (n_cal + 1), frente a las ventanas de calibración del
  mismo rodamiento, para RMS, Mahalanobis S1, envolvente con banda por SK (env_sk) y curtosis.
- **Detector principal = combinado de PROTOCOL_v5 d)**: p = min(1, 3·min(p_RMS, p_Mah, p_envSK)) por ventana.
- **p-valor del snapshot (definición de S5)**: p_snap = min(1, 2·p₍₅₎), con p₍₅₎ el 5.º menor de los 10 p-valores de
  ventana del snapshot (mezcla por cuantiles). Es válido con cualquier dependencia entre las ventanas: si 2·p₍₅₎ ≤ α,
  al menos 5 de los 10 p-valores son ≤ α/2, y por la desigualdad de Markov P(#{p ≤ α/2} ≥ 5) ≤ 10·(α/2)/5 = α. Así la
  calibración se hace por ventana (decisión de Julián) y la regla del evento trabaja por snapshot.
  p_snap mínimo del combinado = 2·3/(n_cal + 1): 0,0055 / 0,012 / 0,0027 en los ensayos 1/2/3 (< α).
  Alternativa descartada, declarada: calibrar la mediana del snapshot frente a las medianas de los snapshots de
  calibración (como S4 por medición) daría n_cal = 49 en el ensayo 2 y p mínima 3/50 = 0,06 > α (inalcanzable).
- Hipótesis de validez: intercambiabilidad entre las ventanas de calibración (≈ el 5–10 % inicial del ensayo) y las
  posteriores mientras el rodamiento siga sano. Es marginal; no dice nada por hora ni por rodamiento.

### Evento de alarma, antelación y falsas alarmas
- **Snapshot en alarma** si p_snap < α, **α = 0,05**.
- **Evento** = en los últimos 5 snapshots consecutivos de la lista de ficheros (incluido el actual), ≥ 3 en alarma.
  "Consecutivos" = consecutivos en la lista aunque haya una parada entre ellos (limitación declarada). Solo cuentan
  snapshots de monitorización (los de la línea base no se evalúan).
- **Periodo refractario = 6 h** (de reloj) desde el último evento: durante ese tiempo no se dispara otro. Si la
  condición sigue cumpliéndose al terminar el refractario, cuenta como un evento nuevo.
- **Antelación** (solo los 4 que fallan) = horas de reloj entre el **primer** evento y el final del ensayo (último
  fichero). 0 si no hay ningún evento. Secundario: la misma antelación en horas de funcionamiento (sin paradas). Se
  listan además todos los eventos (horas antes del final), para ver si el primero es aislado.
- **Falsas alarmas** = eventos por hora en la **fase [10 %, 50 %]** (snapshots ⌊0,10·n⌋ … ⌊0,50·n⌋ − 1) de los **8
  rodamientos que no fallan**, agregando eventos y exposición. **Exposición principal = horas de funcionamiento
  vigilado** en esa fase: suma de los intervalos entre snapshots consecutivos ≤ 30 min (un hueco mayor es una parada
  del banco y no cuenta: con el banco parado no puede haber falsas alarmas). Secundaria: horas de reloj. **IC 95 % de
  Poisson exacto (Garwood)**: [χ²(0,025; 2k)/2, χ²(0,975; 2k + 2)/2] / T. Se reporta también por ensayo.
- Advertencias que irán en el informe: los snapshots NO son continuos (1 s cada ~10 min); hay dependencia temporal
  (eventos agrupados → el IC de Poisson es optimista); n = 3 ensayos de un solo banco; "no falla" no significa
  inspeccionado; "final del ensayo" no es el instante exacto del fallo.
- **Validez descriptiva** en esa misma fase de los 8 que no fallan: FPR por snapshot (α = 0,05) y por ventana (α ∈
  {0,01; 0,05; 0,10}); media por rodamiento con IC por bootstrap de rodamientos (2000 réplicas, semilla 20261118). Se
  marca si el límite inferior supera α; con 8 rodamientos de 3 ensayos y posible deriva lenta es descriptivo.

### Referencias (misma línea base, calibración, p-valor de snapshot y lógica de evento)
RMS sola, curtosis sola y envolvente-SK sola. Se reportan además el combinado de 2 detectores de S3/S4 (RMS +
Mahalanobis) y Mahalanobis S1 solo. Sin XGBoost source-only (no se pidió; IMS no se usa para entrenar nada).

### Regla de decisión
**Ninguna (descriptivo, declarado antes de evaluar).** Con 4 rodamientos que fallan no hay potencia para un GO/NO-GO.
El paso se da por COMPLETADO si `results/s5/report.md` contiene la antelación por rodamiento y las falsas alarmas por
hora con IC de Garwood para el combinado y las tres referencias.

### Figuras (norma "Figuras" de CLAUDE.md)
1. `fig_timeline.png` (principal): para cada uno de los 4 rodamientos que fallan, a la izquierda el score de
   Mahalanobis (mediana del snapshot) y a la derecha el p-valor del snapshot del combinado, en horas hasta el final del
   ensayo, con el límite α, los eventos de alarma y el final del ensayo.
2. `fig_lead_time.png`: antelación por método y rodamiento.

### Ejecución y salidas
`uv run python -m rotorscope.bench.final --step s5`, una sola vez → `results/s5/` (report.md, metrics.json,
per_window.parquet con p y score de cada ventana de calibración y de monitorización de los 4 detectores base — los
combinados se obtienen con su fórmula —, per_snapshot.parquet con el p-valor de snapshot de todos los métodos,
config.yaml, data_versions.json, git_hash.txt, figuras). BENCHMARK.md añade la sección IMS generada desde `results/s5`.

## PROTOCOL_v5 — adenda (2026-11-19, decisión de Julián tras S5; para los pasos siguientes)

Guardada en git antes de cualquier evaluación que la use; su hash va en DECISIONS.md. **No se aplica a `results/s5`**
(S5 no se reevalúa; allí el aviso a ~600 h del rodillo del ensayo 1 se reporta como "ambiguo").

- **Antelación con aviso mantenido hasta el fallo.** Un aviso cuenta para la antelación solo si se mantiene hasta el
  final del ensayo. Sea e₁ < … < e_m la lista de eventos de alarma (con la definición y el refractario de §S5). La racha
  final es la secuencia más larga e_j, …, e_m sin ningún hueco > 24 h entre eventos consecutivos y con e_m a ≤ 24 h del
  final del ensayo.
  - **Antelación = horas entre e_j y el final del ensayo.**
  - Si e_m queda a más de 24 h del final, no hay aviso válido (antelación 0, "sin aviso mantenido").
  - Con el refractario de 6 h, una alarma que persiste genera un evento cada 6 h, así que una alarma continua no deja
    huecos de 24 h.
  - Se sigue listando el primer evento (antelación de §S5) como dato secundario.
- **Cita de la combinación de p-valores** usada en el snapshot de §S5 (n/r·p₍ᵣ₎ con n = 10 y r = 5) y en la API (p de
  la medición = 2·p₍⌈K/2⌉₎): **combinación de Rüger** (Rüger, B. 1978, *Metrika* 25: 171–178). Es válida bajo
  dependencia arbitraria entre los p-valores combinados. Solo cambia el nombre en la documentación, no la regla.

## S4_v5 — Anexo: Paderborn con PROTOCOL_v5 (NO independiente)

Guardado en git ANTES de ejecutar; su hash va en DECISIONS.md. Una sola ejecución → `results/s4_v5/`. **No es una
prueba independiente**: las reglas de v5 se motivaron al ver S4 en estos mismos datos. `results/s4` no cambia.

### Datos
Las mismas mediciones de Paderborn que S4: mismos ficheros y hashes, y el mismo fichero ilegible excluido. Hay dos
diferencias en lo que se calcula de cada medición:
- se guarda también la desviación típica del canal `speed`;
- no se calcula el score source-only.

### Configuración (PROTOCOL_v5 a–d)
- **(d) Combinado de 3 detectores** (primario): p = min(1, 3·min(p_RMS, p_Mah, p_envSK)), con la misma línea base y
  calibración, por ventana y por medición.
  - Referencias, con la misma configuración: Bonferroni de 2 (S3/S4), RMS relativo, Mahalanobis S1 y env_sk.
- **(b) Exclusión de 16 kHz ± 1 kHz**: con fs = 64 kHz solo se excluye la banda candidata 5 (14,65–18,19 kHz).
  - Se aplica a la banda de env_sk y a la feature de envolvente de Mahalanobis (elegidas con la línea base de cada
    pliegue).
  - También se aplica a la banda de la identificación (máxima SK de cada medición entre las permitidas).
- **(c) Velocidad medida** en la identificación: f_eje = mediana del canal `speed`/60 y σ_f = desviación típica del
  canal/60. La detección sigue usando la velocidad registrada, como en S4.
- **Umbrales de identificación sin cambios (z_min = 25, m_min = 5).** v5 pide recalibrarlos con CWRU solo si cambian
  sus entradas en CWRU, y aquí no cambian:
  - CWRU no tiene inversor, así que la exclusión no le afecta;
  - CWRU no trae canal de velocidad, así que sigue con f̂.
- Ventanas de 0,1 s y α = 0,05, como en S4.

### Escenarios
- **(a) LOHO de Paderborn-A**, en cada una de las 4 condiciones y para cada sano h:
  - los otros 5 sanos se ordenan por código; los de las posiciones 1 y 3 son la línea base y los de las posiciones 0,
    2 y 4 son la calibración (60 mediciones; p mínima por medición del combinado = 3/61 = 0,049);
  - test = h y los 26 dañados.
  Métricas por condición, con las funciones de S4 sobre la concatenación de los 6 pliegues (cada sano de test aparece
  una vez; cada dañado, 6 veces, así que su tasa es la media de los pliegues):
  - validez por ventana;
  - FPR por medición de los sanos dejados fuera, con IC por bootstrap jerárquico sobre los 6 sanos;
  - detección por medición de los daños artificiales y reales;
  - AUROC sobre p;
  - comparación pareada frente al combinado.
  Además, el FPR por medición del combinado en cada pliegue.
- **C** (mismo rodamiento: bloques 1–10 / 11–15 / 16–20) con la configuración v5: solo la validez por ventana, como en S4.
  - Por medición no es alcanzable (5 mediciones de calibración).
  - A y B de S4 no se repiten: v5 no los cambia, salvo con la variante LOHO.

### Identificación
- Política de S4 con la regla C1 física "any" (y "fixed2pct" por transparencia), con la velocidad medida y la banda
  sin 16 kHz.
- Una medición dañada está "en alarma" si el combinado alarma en ≥ 4 de sus 6 pliegues LOHO.
- Cobertura y precisión por condición y grupo, como en S4.

### Interpretación (fijada antes de ejecutar)
Solo se interpreta si cambia la conclusión de que **el modo entre máquinas no es recomendable**. Podría cambiar solo
si se cumplen las tres condiciones siguientes en las 4 condiciones:
- en LOHO el combinado no muestra violación del FPR por medición (alcanzable, y límite inferior del IC ≤ 0,05);
- tampoco muestra violación de la validez por ventana con α = 0,05;
- detecta ≥ 0,50 del daño real.

Aun así, por no ser independiente, lo máximo que se diría es que la variante LOHO **merece una prueba independiente**,
no que el modo sea recomendable. Si no se cumplen, la conclusión no cambia.

### Ejecución y salidas
`uv run python -m rotorscope.bench.final --step s4_v5`, una sola vez. Genera `results/s4_v5/`:
- `report.md` y `metrics.json`;
- `per_measurement.parquet`: p y score de cada medición, por pliegue y método;
- `per_window.parquet`: detectores base del LOHO;
- `identification_rows.parquet`;
- `config.yaml`, `data_versions.json` y `git_hash.txt`.

BENCHMARK.md tendrá un apartado separado, "Paderborn con PROTOCOL_v5 (no independiente)", generado desde
`results/s4_v5`.

## PROTOCOL_v6 (2026-11-19) — decisiones de Julián para el Paso 7 y los protocolos futuros

Guardado en git ANTES de evaluar nada con estas reglas; su hash va en DECISIONS.md. No cambia ningún resultado
publicado (`results/s1`–`results/s5`, `results/s4_v5`).

### a) Se retira el estimador de varios armónicos de PROTOCOL_v5 c
- El estimador Σ_{k=1..5} log P(k·f) en ±5 % de la referencia **se retira**. No pasó su validación en CWRU: error
  mediano 0,19 Hz frente a 0,008 Hz del estimador de un pico, y σ_f subestimada (solo el 39 % de los errores quedan
  dentro de ±3σ_f) (`scripts/dev_s7_blind_speed.py` → `results/dev/s7_blind_speed.json`). No se usó en ningún
  resultado.
- **Alternativa cuando no hay velocidad medida = estimador de un pico de PROTOCOL_v4 (a)**
  (`rotorscope.speed.estimate_shaft_frequency`):
  - f̂ es el máximo del espectro de potencia medio (segmentos de 1 s, Hann, relleno ×16, señal bajada a ≈ 2 kHz) en
    ±5 % de la **velocidad nominal** (de placa o consigna del variador), con interpolación parabólica;
  - σ_f se obtiene por bootstrap de 200 réplicas de los segmentos.
- No se implementa la estimación a ciegas (sin referencia): dos intentos fallaron en CWRU (DECISIONS.md, Paso 7). El
  borrador queda en la rama `paso7-borrador`, sin usar.
- En Paderborn con velocidad medida no cambia nada: v5 c sigue usando el canal `speed`.

### b) Regla de validez de las falsas alarmas (todos los protocolos futuros; no retroactiva)
Una condición de validez de las falsas alarmas (FPR por ventana, por medición o por unidad, frente a α) **se cumple**
solo si se dan las tres cosas:
- (a) **no hay violación significativa**: el límite inferior del IC 95 % no supera α;
- (b) el **valor puntual es ≤ 2α**;
- (c) hay **≥ 10 unidades sanas** independientes.

Si falla (b) o (c) sin que haya violación, el resultado es **"potencia insuficiente"**, no "cumple". Con violación
significativa es "violación". BENCHMARK.md incluye una nota sobre cómo quedarían los resultados anteriores con esta
regla, sin cambiar sus veredictos originales.

## S7 — Velocidad de giro estimada a partir de la nominal (PROTOCOL_v6 a)

Guardado en git ANTES de ejecutar; su hash va en DECISIONS.md. Una sola ejecución → `results/s7/`.
**Descriptivo, sin regla GO/NO-GO.** El paso se da por terminado si `results/s7/report.md` incluye el error de la
estimación por fuente y el impacto en la identificación.

### Estimador
- Estimador de un pico de PROTOCOL_v4 (a) (`rotorscope.speed.estimate_shaft_frequency`):
  - f̂ = máximo del espectro de potencia medio en **±5 % de la velocidad nominal** (señal bajada a ≈ 2 kHz, segmentos
    de 1 s, Hann, relleno ×16), con interpolación parabólica;
  - σ_f = desviación típica de f̂ en 200 réplicas bootstrap de los segmentos, con semilla 20261118;
  - se marca si el máximo cae en el borde de la ventana.
- **Velocidades nominales**:
  - CWRU: las de su documentación por carga (0–3 HP: 1797, 1772, 1750 y 1730 rpm);
  - Ottawa: 1750 rpm;
  - Paderborn: la de cada condición (N15 = 1500, N09 = 900 rpm).

### Velocidad de referencia ("real"; el error se mide SOLO donde se conoce)
- CWRU: la RPM del fichero. Se excluye `98.mat`, que no la trae. Es el conjunto de desarrollo: se usó al desarrollar
  el Paso 7.
- Ottawa: la registrada en el fichero, solo si es válida (`rpm_source = speed_channel`). Límite declarado: en S4 la
  registrada difería hasta 0,68 Hz de la del espectro en algunos rodamientos.
- Paderborn: la mediana del canal `speed` medido, solo si es válida.
- Unidades para los IC (bootstrap de unidades, 2000 réplicas, semilla 20261118):
  - CWRU: la grabación (cada fichero es un defecto y una carga distintos; mismo banco);
  - Ottawa y Paderborn: el rodamiento.

### Métricas de la velocidad, por fuente
- |f̂ − f|: mediana (IC), p90 y máximo, y error relativo mediano.
- Errores grandes (|f̂ − f| > 1 % de f): número y proporción media por unidad (IC).
- Proporción con |f̂ − f| ≤ 3σ_f (IC), σ_f mediana y número de máximos en el borde.
- Rango del desvío de la nominal frente a la real.

### Impacto en la identificación
- Grabaciones con defecto y velocidad conocida, **con la alarma supuesta** para aislar el efecto de la velocidad:
  - CWRU: todas las grabaciones con defecto (geometría 6205);
  - Ottawa: rodamientos 1–10 y 16–20, en desarrollo y fallo, con las dos geometrías candidatas;
  - Paderborn: daño artificial y daño real de un solo componente (sin KB), en las 4 condiciones, con la geometría de
    cada hoja de datos y la banda de envolvente sin 16 kHz ± 1 kHz (v5 b).
- Política del Paso 4: regla C1 física "any", z_min 25, m_min 5, tol 0,02, armónicos del eje hasta 10 y envolvente
  hasta 1000 Hz. Se añade **`rpm_uncertain`** (DECISIONS, Paso 7): hay solape si |h_a − h_b|·f̂ ≤ tol_a + tol_b, con
  tol = max(2·Δf_bin, 3·h·σ_f), y solo cuenta si no se solapan con σ_f = 0.
- **Brazos:**
  - "conocida": f = la de referencia; σ_f = 0 en CWRU y Ottawa y la desviación típica del canal / 60 en Paderborn; con
    `rpm_uncertain`;
  - "estimada": f̂ y σ_f del estimador; con `rpm_uncertain`, y también si el máximo cae en el borde;
  - "estimada sin la regla": secundario, para separar el efecto de la regla del de la estimación.
- **Métricas por fuente y brazo:**
  - cobertura y precisión condicionada, con IC por bootstrap de unidades;
  - **diferencia pareada estimada − conocida** de la cobertura y de la precisión, con IC por bootstrap de unidades;
  - abstenciones por motivo.

### Figura
`fig_speed_error.png`: "¿Acierta la velocidad estimada a partir de la nominal?". Muestra el error relativo por
grabación y por fuente, en escala logarítmica, con la línea del error grande (1 %).

### Ejecución y salidas
`uv run python -m rotorscope.bench.final --step s7`, una sola vez. Genera `results/s7/`:
- `report.md`, `metrics.json` y la figura;
- `speed_rows.parquet` e `identification_rows.parquet` (por grabación);
- `per_unit.parquet` (por unidad);
- `config.yaml`, `data_versions.json` y `git_hash.txt`.

BENCHMARK.md tendrá una sección S7.

## PROTOCOL_v6 — adenda POST-HOC (2026-11-24, decisiones de Julián tras S7)

**Declarada después de ver `results/s7/`**: la regla (a) está motivada por esos resultados. Por eso todo lo que se
mida con ella sobre S7 es **descriptivo, sin veredicto y sin llamarlo validado**. No cambia `results/s7/` ni su
lectura. Guardada en git ANTES de ejecutar nada; su hash va en DECISIONS.md.

### a) Regla de seguridad: pico estimado cerca del borde de la ventana → ABSTAIN("rpm_uncertain")
- Solo cuando la velocidad se estima a partir de la nominal (`rpm_nominal` sin `rpm`).
- Ventana de búsqueda: f_nom·(1 ± 0,05). Su **10 % exterior** es la franja |f̂/f_nom − 1| > 0,9 · 0,05 = **4,5 %**
  (de 4,5 % a 5 % a cada lado; incluye el máximo en el borde).
- Si f̂ cae ahí: identificación ABSTAIN con el motivo `rpm_uncertain` y el aviso `speed_estimate_near_edge`.
- `--rpm-nominal` queda **EXPERIMENTAL** (aviso `rpm_nominal_experimental` en API, CLI, informe, README y
  quickstart): "validado solo en CWRU; en otros bancos falló con frecuencia (BENCHMARK §S7)".

### b) Efecto descriptivo de la regla (a) sobre las filas de S7 (sin volver a cargar datos)
`uv run python -m rotorscope.bench.final --step s7_posthoc`, una vez → `results/s7_posthoc/`. Lee solo
`results/s7/speed_rows.parquet` e `identification_rows.parquet`.
- Por fuente: grabaciones marcadas por la regla; cuántas de ellas tenían error grande (> 1 %, "capturadas") y cuántas
  no (abstención innecesaria); fracción de los errores grandes capturados.
- Brazo nuevo "estimada + regla del 10 % exterior" = brazo "estimada" de S7 con ABSTAIN añadido en las grabaciones
  marcadas. Cobertura y precisión condicionada con IC por bootstrap de unidades (las de S7: 2000 réplicas, semilla
  20261118) y diferencia pareada frente al brazo "estimada".
- Sin regla GO/NO-GO. CWRU es desarrollo.

### c) Diagnóstico de la velocidad registrada en Ottawa (descriptivo; no cambia ningún veredicto)
`uv run python -m rotorscope.bench.final --step s7_diag`, una vez → `results/s7_diag/` (tabla por fichero en
`ottawa_speed_diag.csv` y `report.md`). Los 60 ficheros de Ottawa.
- Espectro: señal bajada ×20 (2100 Hz); Welch con Hann, segmentos de 4 s, solape 50 %, relleno ×4 (bin 0,0625 Hz).
- f_reg = velocidad registrada en el fichero; f_est = estimador de S7 (un pico en ±5 % de 1750 rpm, misma semilla).
  Se comprueba que f_est coincide con `results/s7/speed_rows.parquet` donde exista.
- Para g = k·f, k = 1, 2, 3, con f = f_reg y f = f_est: pico = máximo de P en [g − 0,3; g + 0,3] Hz; fondo =
  mediana de P en [g − 5; g + 5] Hz sin [g − 1; g + 1]; **prominencia = 10·log10(pico/fondo) dB**.
- Una velocidad tiene **soporte espectral** si al menos 2 de sus 3 armónicos tienen prominencia ≥ 6 dB.
- Clasificación por fichero:
  - "coinciden": |f_reg − f_est| ≤ 1 % de f_reg;
  - **"referencia dudosa"**: no coinciden, f_reg sin soporte y f_est con soporte;
  - "registrada con soporte": no coinciden y f_reg tiene soporte;
  - "indeterminado": ninguna de las dos tiene soporte.
- Motor de inducción de 4 polos a 60 Hz (síncrona 1800 rpm): deslizamiento s = (1800 − rpm)/1800; compatible si
  0 < s ≤ 5 %. Una velocidad > 1800 rpm no es posible con ese motor alimentado directamente de la red (sí con
  variador; la documentación de Ottawa que tenemos no dice cuál es el caso).
- Artefacto eléctrico: se informa |f_est − 30,000| Hz, la prominencia en 60 y 120 Hz y si 2·f_est se separa de 60 Hz
  (|2·f_est − 60| ≥ 0,25 Hz). Si f_est fuera un artefacto de la red estaría en 30,00 Hz exactos en todos los ficheros.
- DATA.md marca como "referencia dudosa" los ficheros así clasificados. Ningún veredicto anterior cambia.

## PROTOCOL_v7 (2026-11-24) — decisiones de Julián tras el Paso 8, y sección S9

Guardado en git ANTES de cualquier evaluación nueva; su hash va en DECISIONS.md. **No retroactivo**: no cambia
`results/s1`–`results/s7`, `results/s4_v5` ni `results/s7_posthoc` / `results/s7_diag`.

### a) Ottawa: exclusión de los ficheros con "referencia dudosa" de la velocidad registrada
- Los 18 ficheros clasificados como "referencia dudosa" en `results/s7_diag/` (lista en DATA.md y en
  `rotorscope.io.ottawa.DOUBTFUL_SPEED_REFERENCE`): O_6_1, H_7_0, O_7_1, O_7_2, H_8_0, O_8_1, O_8_2, H_11_0, B_11_2,
  H_12_0, B_12_1, B_12_2, B_13_1, B_13_2, B_14_1, B_14_2, B_15_1 y B_15_2.
- **Se excluyen de toda métrica que use la velocidad registrada** (la identificación del defecto y cualquier error de
  velocidad medido frente a ella), con `rotorscope.io.ottawa.speed_reference_ok`.
- **Siguen incluidos en la detección** (la velocidad solo entra en una feature de Mahalanobis, no en la validez del
  p-valor). Lo comprueba un test.

## S9 — ¿Cuántos datos sanos necesita una máquina nueva? (arranque en frío, PROTOCOL_v7)

Guardado en git ANTES de ejecutar; su hash va en DECISIONS.md. Una sola ejecución → `results/s9/`. **Descriptivo,
sin regla GO/NO-GO**: el resultado es, por banco y detector, la cantidad mínima de la rejilla en la que se cumple la
regla 10, o por qué no se alcanza.

### Pregunta y modo
- Con cuántos datos sanos de aprendizaje (ajuste + calibración) de la **propia máquina** las falsas alarmas cumplen
  lo prometido (regla 10: sin violación significativa, valor puntual ≤ 2α y ≥ 10 unidades sanas), y cuánta detección
  se pierde con menos datos.
- **Solo el modo principal** (línea base de la propia máquina): Ottawa-I, Paderborn-C e IMS.
- **Se evalúa la API tal cual**: `Baseline` y la misma cadena de detección que `diagnose`, extraída a
  `api.detection_p` para que S9 y `diagnose` usen el mismo código. Ventanas de 0,1 s; los datos de aprendizaje, en
  orden temporal, se parten en dos bloques contiguos (primera mitad ajusta, segunda mitad calibra); p-valor conformal
  por ventana; p de cada elemento de test (grabación, medición o snapshot) = min(1, 2·p₍⌈K/2⌉₎) de sus K ventanas
  (Rüger); **alarma si p < α, α = 0,05**.
- **Detectores**: `combo` (por defecto en la API; principal), `rms`, `env_sk` y `mahalanobis`.
- **Mínimo de la API**: si n_cal < `n_cal_required(detector, α)` (combo: 120 ventanas de calibración; cada detector
  solo: 40), la API se niega a diagnosticar → el punto de la rejilla es **"no alcanzable"** (ni cumple ni viola). Si
  la línea base no se puede ajustar (con velocidad, Mahalanobis necesita ≥ 13 ventanas de ajuste), también.
- La velocidad de cada elemento es la que la API recibiría de un tacómetro: Ottawa, la registrada en su fichero;
  Paderborn, la mediana del canal medido; IMS, la nominal de 2000 rpm. Solo entra en la feature de Mahalanobis.

### Rejilla (fijada con DATA.md y la aritmética de la API, sin mirar resultados)
| banco | unidad natural | rejilla de aprendizaje | ventanas de aprendizaje (calibración) |
|---|---|---|---|
| Ottawa-I | segundos de señal | 1, 2, 4, 6, 8 s | 10, 20, 40, 60, 80 (5, 10, 20, 30, 40) |
| Paderborn-C | segundos (mediciones de 4 s) | 1, 2, 3, 4, 6, 8, 10, 12, 14 mediciones = 4–56 s | 40·m (20·m) |
| IMS | horas de funcionamiento | 1, 2, 4, 8, 16 h | ≈ 60·T (≈ 30·T); las exactas, en el informe |

Consecuencias que se deducen antes de ejecutar:
- **Ottawa**: cada rodamiento tiene una sola grabación sana de 10 s. El combinado necesitaría 24 s de aprendizaje
  (120 ventanas de calibración): **no alcanzable en ningún punto de la rejilla**; no se fuerza. Un detector solo
  necesita 8 s (40 de calibración): solo es alcanzable en el último punto.
- **Paderborn-C**: 6 rodamientos sanos → **< 10 unidades: "potencia insuficiente" por construcción** en cualquier
  punto. Se reporta igualmente (descriptivo). Combinado alcanzable desde 6 mediciones (24 s); un detector solo,
  desde 2.
- **IMS**: 8 rodamientos que no fallan → **"potencia insuficiente" por construcción**. Combinado alcanzable desde 4 h
  (si n_cal ≥ 120); un detector solo, desde 2 h.
- Por tanto **solo Ottawa-I puede llegar a "cumple"**, y solo con un detector solo a 8 s.

### Datos, aprendizaje y test por banco
- **Ottawa-I** (análisis principal de S1: rodamientos 1–10 y 16–20, n = 15; los de bola 11–15 no entran, por la carga
  confundida con el fallo). Aprendizaje = segundos [0, T) de H-i-0. **Hueco de seguridad** = [T, 9) s (≥ 1 s). Test
  sano = [9, 10) s de H-i-0 (10 ventanas, una decisión). Test con fallo = [9, 10) s de i-1 ("en desarrollo") e i-2
  ("fallo").
- **Paderborn-C** (K001–K006, 4 condiciones; la numeración de las 20 mediciones se toma como orden temporal, como en
  S4). Aprendizaje = mediciones 1..m del rodamiento y condición. **Hueco** = mediciones m+1..15. Test sano =
  mediciones 16–20 (5 decisiones de 40 ventanas). Banda de 16 kHz ± 1 kHz excluida (PROTOCOL_v5 b), con el parámetro
  `interference` de la API. **Sin detección**: los rodamientos dañados no tienen historia sana propia. Unidad =
  rodamiento (las 4 condiciones se agregan dentro del rodamiento). Las mediciones ilegibles (`paderborn.UNREADABLE`)
  se omiten y se cuentan.
- **IMS** (12 rodamientos-ensayo, rango documentado; ensayo 1, primer canal de cada par). Aprendizaje = snapshots
  desde el primero mientras las horas de funcionamiento acumuladas (intervalos ≤ 30 min, como en S5) sean < T. Se
  exige que el aprendizaje termine antes de ⌊0,10·n⌋ (en el ensayo 2, 16 h ≈ 96 de 98 snapshots); si no, ese punto
  queda "sin datos". Monitorización = todos los snapshots siguientes (cada uno, una decisión de 10 ventanas, igual
  que el p_snap de S5). **Hueco de seguridad** para las falsas alarmas = del final del aprendizaje a ⌊0,10·n⌋.
  - **Falsas alarmas**: fase fija [⌊0,10·n⌋, ⌊0,50·n⌋) de los 8 que no fallan, la misma en todos los puntos.
  - **Eventos** (S5: ≥ 3 de 5 snapshots consecutivos en alarma, refractario de 6 h) sobre toda la monitorización.
  - **Detección** (4 que fallan): antelación con aviso mantenido (adenda de PROTOCOL_v5: racha final sin huecos > 24 h
    y último evento a ≤ 24 h del final); secundaria, antelación del primer evento.
  - **Tiempo hasta la primera alarma** = horas de funcionamiento desde el final del aprendizaje hasta el primer evento,
    en los 12 (en los que no fallan, es el tiempo hasta la primera falsa alarma).

### Métricas (por unidad, con IC)
- **Falsas alarmas (principal)**: FPR por decisión en el test sano = proporción de decisiones sanas con alarma, por
  unidad; media entre unidades con IC 95 % por bootstrap de unidades (2000 réplicas, semilla 20261124).
  **Veredicto por la regla 10**: "no alcanzable" (mínimo de la API) / "violación" (límite inferior > α) / "cumple"
  (sin violación, punto ≤ 2α = 10 % y ≥ 10 unidades) / "potencia insuficiente" (el resto).
- Secundaria (descriptiva): FPR por ventana (p de ventana < α) en el mismo test sano, agregada igual.
- **Detección**: Ottawa, proporción de rodamientos con alarma en "en desarrollo" y en "fallo" (Clopper-Pearson); IMS,
  antelación por rodamiento (4) y su mediana. Pérdida de detección = diferencia frente al punto más alto alcanzable
  de la rejilla (Ottawa: pareada por rodamiento, bootstrap de unidades).
- IMS, descriptivo: falsas alarmas por hora de funcionamiento en la fase sana (Garwood, como S5) y tiempo hasta la
  primera alarma.
- **Resultado principal**, por banco y detector: la cantidad mínima de la rejilla con "cumple"; si no hay ninguna,
  "no se alcanza en la rejilla" (había puntos alcanzables con ≥ 10 unidades), "potencia insuficiente" (< 10 unidades)
  o "no alcanzable" (los datos no llegan al mínimo de la API).

### Figuras (norma "Figuras" de CLAUDE.md)
1. `fig_false_alarms.png`: "¿Cuántos datos sanos necesita una máquina nueva?". Un panel por banco; eje X "Datos sanos
   usados para aprender (segundos / horas)", eje Y "Falsas alarmas reales en máquinas sanas (FPR, %)"; línea "Lo
   prometido (α = 5 %)"; IC por unidad; los puntos no alcanzables, marcados aparte.
2. `fig_detection.png`: "¿Se pierde detección con menos datos sanos?": Ottawa, rodamientos con alarma (%) frente a
   segundos; IMS, antelación del aviso mantenido (horas) frente a horas de aprendizaje.

### Ejecución y salidas
`uv run python -m rotorscope.bench.final --step s9`, una sola vez → `results/s9/`: `report.md`, `metrics.json`,
`per_unit.parquet` (unidad × detector × punto de la rejilla), `per_decision.parquet` (cada grabación, medición o
snapshot de test con su p y su alarma), `per_window.parquet` (p por ventana de test de Ottawa y Paderborn),
`config.yaml`, `git_hash.txt` y las figuras. BENCHMARK.md tendrá una sección S9 y el README una frase con la cifra.

## PROTOCOL_v8 (2026-11-24) — decisiones de Julián tras el Paso 9

Guardado en git ANTES de usar estas reglas; su hash va en DECISIONS.md. **No retroactivo**: no cambia ningún veredicto
de `results/s1`–`results/s9` (incluidos los anexos). BENCHMARK.md solo añade una nota de cómo quedarían.

### a) Veredicto de las falsas alarmas en cuatro niveles (sustituye a PROTOCOL_v6 b en los protocolos futuros)
Para una condición de validez de las falsas alarmas (FPR por ventana, por decisión o por unidad, frente a α), con su
valor puntual, su IC 95 % por unidad [lo; hi] y n unidades sanas independientes, en este orden:
1. **"violación"**: lo > α (violación significativa).
2. **"potencia insuficiente"**: n < 10, o valor puntual > 2α (no hay violación, pero tampoco datos para afirmar nada;
   igual que en PROTOCOL_v6 b).
3. **"cumple"**: valor puntual ≤ 2α, n ≥ 10 y **hi ≤ 2α**.
4. **"compatible con lo prometido"**: valor puntual ≤ 2α y n ≥ 10, pero hi > 2α (lo observado encaja con lo
   prometido, pero el IC no descarta un FPR por encima de 2α).

**IC por unidad.**
- Por defecto, bootstrap de unidades (media de la tasa por unidad; percentil, 2000 réplicas, semilla del protocolo).
- **Clopper-Pearson sobre unidades** si (i) cada unidad aporta ≤ 1 decisión, o (ii) el bootstrap sale degenerado
  (lo = hi, p. ej. [0; 0] cuando todas las unidades valen 0). Entonces k = nº de unidades con al menos una falsa
  alarma y n = nº de unidades; IC exacto de k/n. Con ≤ 1 decisión por unidad k/n es la tasa misma; con varias, k/n ≥
  la media de las tasas por unidad, así que el límite superior es conservador.
- Implementación única: `rotorscope.stats.false_alarm_verdict` (con tests). Ejemplo: 0 de 15 unidades → [0; 21,8 %]
  → con α = 5 %, "compatible con lo prometido" (21,8 % > 10 %), no "cumple".

### b) Detector reducido en la API (no es una evaluación; no produce números nuevos)
- `diagnose(..., detector="rms")` y `rotorscope diagnose --detector rms` ya existían. Desde v8: si la línea base no
  llega al mínimo del combinado pero sí al de RMS, el error lo sugiere: "con estos datos puedes usar --detector rms
  (evidencia limitada: ver BENCHMARK §S9)". **Nunca se cambia de detector automáticamente.**
- Con un detector solo (rms, env_sk o mahalanobis) el diagnóstico lleva el aviso `single_detector`, que el informe y
  la CLI muestran junto al detector usado.

### c) Ejemplos y documentación
Los ejemplos de `examples/` no son evaluaciones: no se calcula ninguna métrica ni veredicto con ellos. El ejemplo 01
usa un recorte de dos ficheros de Ottawa (CC BY 4.0, con atribución), igual que `examples/quickstart.md` desde el
Paso 6; no entra en ningún resultado.

### PROTOCOL_v8 — adenda (2026-11-24, decisión de Julián tras el Paso 10)
Guardada en git ANTES de usarla; su hash va en DECISIONS.md. No retroactiva.
- El caso que v8 a) dejaba como "potencia insuficiente" por valor puntual > 2α pasa a un nivel propio:
  **"no cumple (sin significación)"** = sin violación significativa (lo ≤ α), ≥ 10 unidades y valor puntual > 2α.
- "Potencia insuficiente" queda solo para < 10 unidades sanas (sin violación).
- Cinco niveles, en este orden: violación → potencia insuficiente → no cumple (sin significación) → cumple (hi ≤ 2α)
  → compatible con lo prometido (hi > 2α). Implementación: `rotorscope.stats.false_alarm_verdict`.
- **Comunicación pública** (README, documentación): usa siempre la regla vigente más exigente. BENCHMARK.md conserva
  los veredictos originales con su protocolo y anota cómo quedarían con la regla vigente.

## PROTOCOL_v9 (2026-12-01) — IC por unidad de las falsas alarmas con pocas unidades (decisión de Julián, Paso 13)

Guardado en git ANTES de recalcular nada; su hash va en DECISIONS.md. Motivo: la revisión interna del Paso 13
(issues 26 y 28) mostró que el IC de PROTOCOL_v8 a) (bootstrap percentil de unidades, con Clopper-Pearson sobre
unidades si sale degenerado) es anticonservador con pocas unidades y discontinuo (en Paderborn-C, pasar de 0 a 1
unidad con alguna falsa alarma bajaba el límite superior de 45,9 % a 2,5 %), y que el recurso a Clopper-Pearson
estima otra cantidad (proporción de unidades con ≥ 1 falsa alarma). **Solo cambia el IC.** La regla de cinco niveles
(PROTOCOL_v8 a y adenda), α, las unidades, los datos y los valores puntuales no cambian. No se vuelve a ejecutar
`bench.final`: los IC se recalculan desde las tasas por unidad de los ficheros por ventana / medición / decisión ya
guardados en `results/` (y se comprueba que su media coincide con el valor puntual publicado).

### a) Método del IC (sustituye al de v8 a)
Sea x_i ∈ [0, 1] la tasa de falsas alarmas de la unidad sana i (proporción de sus decisiones sanas con alarma), con
n unidades independientes, y x̄ su media (el valor puntual de siempre). La cantidad que se estima es μ = la media
poblacional de la tasa por unidad.
1. **Si cada unidad aporta ≤ 1 decisión** (x_i ∈ {0, 1}): Clopper-Pearson exacto de k = Σ x_i sobre n (igual que v8;
   aquí k/n es la media misma).
2. **En otro caso: intervalo de Chernoff–Hoeffding (forma KL)** al 95 %, 2,5 % por cola:
   hi = máx{q ∈ [x̄, 1] : n · KL(x̄ ‖ q) ≤ ln(1/0,025)}, lo = mín{q ∈ [0, x̄] : n · KL(x̄ ‖ q) ≤ ln(1/0,025)},
   con KL(a ‖ q) = a ln(a/q) + (1 − a) ln((1 − a)/(1 − q)) (Hoeffding 1963, teorema 1; Garivier y Cappé 2011,
   "KL-UCB"). Es válido en muestras finitas para **cualquier** distribución de las tasas en [0, 1] y cualquier
   dependencia entre las ventanas de una misma unidad (solo supone unidades independientes); con x̄ = 0 coincide
   con el Clopper-Pearson de 0/n (sin salto), y estima la media de las tasas, no la proporción de unidades con
   alarma. Se resuelve por bisección (tolerancia 1e-9).
3. Implementación única: `rotorscope.stats.false_alarm_ci_v9` (con tests); el veredicto sigue siendo
   `rotorscope.stats.false_alarm_verdict`. `false_alarm_ci` (v8) se conserva para reproducir lo publicado.

Por qué este método y no un bootstrap corregido o un intervalo t sobre medias por unidad: ambos son asintóticos y,
con tasas sesgadas cerca de 0 y unidades heterogéneas (p. ej. 3 de 15 rodamientos de Ottawa-II al 20–23 % por
ventana), pueden quedarse muy por debajo del 95 %. Con pocas unidades se prefiere un IC más ancho pero válido a uno
estrecho que promete de más. **Consecuencia declarada de antemano:** con 15 unidades y tasas pequeñas el límite
superior estará por encima de 2α, así que "cumple" pasará a ser, en la práctica, inalcanzable con los bancos
actuales (hacen falta del orden de 40 o más unidades).

### b) Validación por simulación de la cobertura (antes de aplicarlo a los resultados)
Script `scripts/sim_ci_coverage.py`, semilla 20261201, resultados en `results/v9_sim/` (metrics.json, report.md,
figura). Datos sintéticos agrupados por unidad con FPR real conocida μ y dependencia temporal:
- n ∈ {3, 6, 8, 10, 15, 20} unidades; m ∈ {30, 300} ventanas por unidad; μ ∈ {0,05; 0,10}.
- Tasa de cada unidad p_i: (H) igual para todas, p_i = μ; (B) Beta con media μ y concentración 20; (M) mezcla: el
  10 % de las unidades a 0,30 y el resto al valor que da media μ (unas pocas unidades malas).
- Dependencia: latente gaussiano AR(1) por unidad con ρ ∈ {0; 0,9}; alarma en la ventana t si z_t > Φ⁻¹(1 − p_i).
- 2000 réplicas por celda (24 escenarios × 6 valores de n). Métodos: v8 (bootstrap percentil de 1000 réplicas en la
  simulación, con su recurso a Clopper-Pearson), intervalo t sobre medias por unidad (referencia), y v9.
- Se reportan la cobertura bilateral P(lo ≤ μ ≤ hi), la cobertura del límite superior P(μ ≤ hi) (la que importa para
  "cumple") y la anchura media.
- **Criterio fijado de antemano**: v9 se aplica si su cobertura bilateral es ≥ 94 % (95 % menos ~2 errores de Monte
  Carlo) en todas las celdas. Si no lo fuera en alguna, se para, se documenta y se marca BLOQUEADO (regla 8); no se
  cambia de método después de ver la simulación.

### c) Aplicación (no retroactiva) y comunicación
- BENCHMARK.md conserva cada veredicto original con su protocolo y añade una sección generada "Regla vigente con el
  IC de PROTOCOL_v9" con: estudio, qué se mide, n, tasa puntual, IC v8 (el publicado), IC v9 y veredicto v9. Se
  aplica a todas las condiciones de validez de falsas alarmas publicadas (las de la nota v6/v8, las de S9 y las de
  las tablas del README).
- README, MODEL_CARD y la documentación usan los IC y veredictos v9 (la regla vigente más exigente). La advertencia
  provisional del README sobre el IC con pocas unidades se quita cuando ya no aplique.
- La detección, la identificación, la antelación y las AUROC no cambian (no son condiciones de falsas alarmas).
