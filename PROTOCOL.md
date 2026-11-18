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
