# DECISIONS — Rotorscope

Registro de decisiones con fecha y motivo. Los hashes de los protocolos congelados se anotan aquí.

## Hashes de protocolos congelados

| Fecha | Protocolo | Commit | Notas |
|---|---|---|---|
| 2026-11-18 | PROTOCOL v1 (S1) | `62db617051ea67c112c996ca2c8880a8f307e4ef` | antes de evaluar S1 en Ottawa |
| 2026-11-18 | PROTOCOL_v2 (S2) | `76eba64247781d6ceab1cd8a00cf673e92fe8808` | antes de evaluar S2 en Ottawa |
| 2026-11-18 | PROTOCOL_v3 (S3) | `89f5e0a9be8d5a8b3e5456180bbc4134af16db59` | antes de evaluar S3 en Ottawa |

## Decisiones

### 2026-11-18 · S1
- **PROTOCOL v1 (S1)** guardado en el commit `62db617051ea67c112c996ca2c8880a8f307e4ef` (blob de PROTOCOL.md
  `44b6d61375028ddf621aa010f030211135d2fb50`), antes de cualquier evaluación en Ottawa.
- **Ventanas de 0,1 s en lugar de 1 s.** Con 1 s, la calibración del escenario I tiene 2 ventanas y p_min = 1/3, así
  que ninguna alarma es posible para α ≤ 0,10. Con 0,1 s, p_min = 1/21. Se deduce de la aritmética, sin mirar datos.
  **Pendiente de que Julián lo valide.**
- **Tramo de test 7–10 s también en las grabaciones de fallo**, para que la alarma de grabación (≥ 3 de 30 ventanas)
  sea simétrica entre sanos y fallos.
- **Escenario II, línea base y calibración separadas por rodamiento** (alternando por número), no por tiempo: la
  calibración debe contener rodamientos que la línea base no ha visto.
- **Grupos del escenario II por condición de carga documentada** ({11–15} a 0 N, resto a 400 N), porque la asignación
  rodamiento↔modelo (6203ZZ / FAFNIR) no está verificada (regla 6).
- **AUROC por rodamiento y promediado**: en el escenario I cada rodamiento tiene su propia línea base, y sus scores no
  son comparables entre rodamientos.
- **CWRU "normal" a 48 kHz** (hallazgo A1 de DATA.md) → se remuestrea a 12 kHz; 97.mat (5 s) se excluye del dev.
- **Una violación en II impide el GO** (interpretación literal: el plan pone "validez en I pero violación en II" en
  REVISAR).

### 2026-11-18 · Decisiones de Julián sobre S1 (antes de evaluar en Ottawa)
- **(1a) Ventanas de 0,1 s aceptadas** para la detección. En el escenario I, α = 0,01 se reporta como "no alcanzable
  (p mínimo 1/21)" y no cuenta ni como cumplido ni como violado. Solo cambia cómo se presenta en el informe
  (`bench/final.py`); PROTOCOL.md ya lo establecía. El Paso 2 necesitará ventanas ≥ 1 s para el espectro de envolvente.
- **(1b) Agrupación por carga aceptada** como agrupación principal del escenario II.
- **(1c) Licencia del dataset de Ottawa: CC BY 4.0**, según la página de Mendeley vista por Julián. Desde la máquina de
  la sesión, Mendeley seguía dando HTTP 500, así que Claude no pudo verlo directamente.

### 2026-11-18 · Auditoría de los ficheros de Ottawa (antes de evaluar)
- **Adaptación del lector, no del protocolo**: en el formato real, la velocidad es un escalar en la fila 0 de la
  columna 3, y la mediana de la columna sería 0. El cargador lee la fila 0, que es "la velocidad registrada en el
  fichero" que pretendía PROTOCOL.md. Sin este cambio se usarían siempre las 1750 rpm nominales. PROTOCOL.md permite
  adaptar el lector al formato real si no cambia ningún parámetro.
- Nombres con guion bajo (`H_1_0.mat`): el patrón del cargador acepta "-" y "_".
- **Sin PROTOCOL_v2**: los metadatos no permiten asignar 6203ZZ/FAFNIR a cada rodamiento.
- **Grupos del escenario II**: se mantienen los de PROTOCOL v1, aunque la auditoría muestra que H_11_0…H_15_0 son a
  400 N (solo sus fallos de bola son a 0 N). No se cambia el protocolo. Se anota como confusión de carga en los
  rodamientos de bola y queda **para revisión de Julián**.

### 2026-11-18 · Paso 2 (antes de evaluar en Ottawa)
- **(A) Informe S1 completado sin reevaluar**: anexo en `results/s1/report.md` (`scripts/s1_addendum.py`) con la
  detección de "en desarrollo" por escenario, leída de metrics.json, y la nota de la carga confundida en 11–15.
- **(B) PROTOCOL_v2** (ver PROTOCOL.md): bola 11–15 fuera del análisis principal; dos geometrías candidatas con
  regla de acuerdo; espectro de envolvente sobre los 10 s; z_min y m_min solo con CWRU.
- **Geometrías**: 6203ZZ del catálogo NSK. Para el FAFNIR 203KD no hay catálogo con las bolas → se usa el artículo
  del dataset. Las dos son casi iguales, así que la regla de las dos geometrías protege poco. **Para revisión de
  Julián.**
- **Calibración en CWRU**: la primera rejilla (z ≤ 10) se quedaba en su borde, porque los z de los espectros de 10 s
  son grandes (aciertos > 40). Se amplió a z ≤ 60 y m ≤ 30, todavía solo con CWRU. Resultado: z_min = 25,
  m_min = 5 (cobertura 0,611, precisión 0,909 en CWRU). Los fallos de bola de CWRU no se identifican (0/12): 10 se
  abstienen y 2 se diagnostican como pista interna. Es un problema conocido de CWRU.
- **Diseño de la evidencia** (decidido sin mirar Ottawa): se excluye ±0,5 Hz alrededor de los armónicos del eje,
  porque BPFO ≈ 3,05·f_eje queda a 1,6 % de 3·f_eje, dentro de la tolerancia del 2 %. El clipping se define como
  una meseta exacta en max|x| (el primer criterio, ≥ 99,9 % del máximo, marcaba como clipping una senoide limpia).
- **Regla GO de S2**: "su IC no queda por debajo" se interpreta como un límite inferior ≥ 0 en el IC pareado de
  (precisión de la política − precisión de "siempre diagnosticar").
- **Primera ejecución de `bench.final --step s2` abortada** por un error de código, ANTES de escribir ningún
  resultado (no existía results/s2/ ni se imprimió ninguna métrica). `stats.bootstrap_units` fallaba cuando el
  estadístico no estaba definido en ninguna réplica (precisión sin diagnósticos). Corregido (IC = NaN), con test.
  PROTOCOL.md no cambia. Se vuelve a ejecutar una vez.

### 2026-11-18 · Legibilidad de las figuras (solo presentación)

- A petición de Julián, todas las figuras usan títulos en forma de pregunta, ejes con el nombre claro primero y el
  técnico entre paréntesis y porcentajes (norma "Figuras" en CLAUDE.md). No cambia ningún dato ni resultado.
- `--replot-fig3` se sustituye por `--replot` en `bench.final` (rehace las figuras de results/s1 y results/s2) y en
  `bench.dev` (figura de CWRU). No reevalúa: la fig. 3 y la curva riesgo-cobertura salen de metrics.json; los
  espectros y los p-valores del rodamiento 6 se recalculan de forma determinista con el mismo código (el escenario I
  es intra-rodamiento, así que no depende de los demás). Las puntuaciones de los tres casos de S2 se comprueban contra
  metrics.json, y el hash de metrics.json y report.md se comprueba antes y después.

### 2026-11-18 · Paso 3 (decisiones de Julián tras el REVISAR de S2; PROTOCOL_v3)

- **A.** Geometría FAFNIR 203KD aceptada; fuente en DATA.md = "autores del dataset (no publicada por Timken)".
- **B.** Todo metrics.json guarda desde S3 los resultados por unidad (test en `tests/test_s3.py`).
- **C1.** Regla de armónicos del eje. El texto "si un defecto se queda sin líneas utilizables → ABSTAIN" se lee de
  forma literal como regla principal ("any") y se declara una secundaria ("exclude"). Su consecuencia en Ottawa
  (abstención en todas las grabaciones con la principal) se calculó solo con la geometría y se escribió en el
  protocolo antes de evaluar. Re-evaluación de S2 marcada como no independiente.
- **C2.** El RMS relativo coincide con la referencia RMS (mismos p-valores). Combinado de Bonferroni como primario.
  En desarrollo (CWRU) se vio que el AUROC del combinado, calculado sobre su p-valor, se satura frente a los scores
  brutos. Por eso el AUROC y la severidad principales de S3 se calculan sobre −log10 p para todos los métodos (misma
  calibración); los del score bruto quedan como secundarios. Decidido antes de evaluar en Ottawa.
- **C3.** Alarma por grabación con p-valor conformal leave-one-out sobre las grabaciones sanas completas; α_rec = 0,10
  porque con 14 rodamientos de calibración la p mínima es 1/15 (0,05 no es alcanzable).
- **Source-only.** XGBoost entrenado con todo CWRU; en Ottawa se remuestrea a 12 kHz y se usan las ventanas comunes
  de 0,1 s (no las de 2048 muestras del entrenamiento) para mantener la misma calibración y ventanas que el resto.
- **Ejecución de S3** (una vez, commit `e7550a6`): veredicto GO. Después, solo por presentación, se reajustaron el
  subtítulo de `fig_recording_alarm.png` (salía cortado) y el eje de `fig_severity.png` desde metrics.json; `--replot`
  incluye ahora S3. Ningún número cambia.

