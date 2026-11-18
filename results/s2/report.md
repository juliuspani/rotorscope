# Rotorscope · S2 — Identificación con abstención en Ottawa (test)

Protocolo: `PROTOCOL.md` v2 (§S2), commit `9b3123de8fa4b5ebc4a5bb4dd0d4895a24693307`. Política operativa fijada con CWRU: z_min = 25.0, m_min = 5.0. Espectro de envolvente de la grabación completa (10 s, resolución 0,1 Hz) en la banda de máxima curtosis espectral. Evidencia con las DOS geometrías candidatas (6203ZZ, catálogo NSK; FAFNIR 203KD, artículo del dataset); solo se diagnostica si ambas coinciden. IC 95 %: bootstrap por rodamiento (2000 réplicas, semilla 20261118).

## Veredicto: **REVISAR**

- cobertura = 0.333 [0.133, 0.533] (mínimo 0,30)
- precisión condicionada = 0.600 [0.000, 0.909]
- 'siempre diagnosticar' = 0.333 [0.133, 0.533]
- diferencia pareada = 0.267 [-0.100, 0.489]
- la precisión condicionada no supera a 'siempre diagnosticar' con IC ≥ 0

## Análisis principal (rodamientos 1–10 y 16–20)

n = 15 rodamientos, 30 grabaciones ('en desarrollo' + 'fallo'). El n por clase es pequeño (5 rodamientos por tipo de fallo): dilo al leer cualquier cifra.

| métrica | valor [IC 95 %] |
|---|---|
| cobertura | 0.333 [0.133, 0.533] |
| precisión condicionada | 0.600 [0.000, 0.909] |
| precisión 'siempre diagnosticar' (cobertura 1) | 0.333 [0.133, 0.533] |
| diferencia pareada (política − siempre) | 0.267 [-0.100, 0.489] |

Por estado: developing: cobertura 0.33, precisión 0.60; faulty: cobertura 0.33, precisión 0.60

Abstenciones: 20/30. Por motivo (una grabación puede tener varios): weak_evidence = 16, ambiguous = 3, geometry_ambiguous = 1.

Matriz de confusión de lo NO abstenido (filas = verdad, columnas = diagnóstico):

| verdad / diagnóstico | inner | outer | ball | cage |
|---|---|---|---|---|
| inner | 0 | 0 | 3 | 0 |
| outer | 0 | 6 | 0 | 0 |
| ball | 0 | 0 | 0 | 0 |
| cage | 0 | 0 | 1 | 0 |

<details><summary>Detalle por grabación</summary>

| rodamiento | estado | verdad | alarma S1 | diagnóstico | motivos | siempre | banda Hz |
|---|---|---|---|---|---|---|---|
| ottawa-01 | developing | inner | sí | ABSTAIN | geometry_ambiguous | inner | 16600–18900 |
| ottawa-01 | faulty | inner | sí | ABSTAIN | weak_evidence | ball | 5100–7400 |
| ottawa-02 | developing | inner | sí | ball | — | ball | 16600–18900 |
| ottawa-02 | faulty | inner | sí | ABSTAIN | weak_evidence | ball | 16600–18900 |
| ottawa-03 | developing | inner | sí | ball | — | ball | 2800–5100 |
| ottawa-03 | faulty | inner | sí | ABSTAIN | ambiguous | ball | 16600–18900 |
| ottawa-04 | developing | inner | sí | ABSTAIN | ambiguous | inner | 16600–18900 |
| ottawa-04 | faulty | inner | sí | ABSTAIN | ambiguous | ball | 9700–12000 |
| ottawa-05 | developing | inner | sí | ABSTAIN | weak_evidence | ball | 9700–12000 |
| ottawa-05 | faulty | inner | sí | ball | — | ball | 16600–18900 |
| ottawa-06 | developing | outer | sí | outer | — | outer | 12000–14300 |
| ottawa-06 | faulty | outer | sí | outer | — | outer | 12000–14300 |
| ottawa-07 | developing | outer | sí | ABSTAIN | weak_evidence | inner | 16600–18900 |
| ottawa-07 | faulty | outer | sí | ABSTAIN | weak_evidence | inner | 16600–18900 |
| ottawa-08 | developing | outer | sí | ABSTAIN | weak_evidence | ball | 2800–5100 |
| ottawa-08 | faulty | outer | sí | ABSTAIN | weak_evidence | inner | 5100–7400 |
| ottawa-09 | developing | outer | sí | outer | — | outer | 16600–18900 |
| ottawa-09 | faulty | outer | sí | outer | — | outer | 16600–18900 |
| ottawa-10 | developing | outer | sí | outer | — | outer | 16600–18900 |
| ottawa-10 | faulty | outer | sí | outer | — | outer | 16600–18900 |
| ottawa-16 | developing | cage | sí | ABSTAIN | weak_evidence | ball | 14300–16600 |
| ottawa-16 | faulty | cage | sí | ABSTAIN | weak_evidence | ball | 14300–16600 |
| ottawa-17 | developing | cage | sí | ABSTAIN | weak_evidence | ball | 14300–16600 |
| ottawa-17 | faulty | cage | sí | ABSTAIN | weak_evidence | ball | 12000–14300 |
| ottawa-18 | developing | cage | sí | ABSTAIN | weak_evidence | ball | 12000–14300 |
| ottawa-18 | faulty | cage | sí | ball | — | ball | 16600–18900 |
| ottawa-19 | developing | cage | sí | ABSTAIN | weak_evidence | ball | 16600–18900 |
| ottawa-19 | faulty | cage | sí | ABSTAIN | weak_evidence | cage | 16600–18900 |
| ottawa-20 | developing | cage | sí | ABSTAIN | weak_evidence | cage | 7400–9700 |
| ottawa-20 | faulty | cage | sí | ABSTAIN | weak_evidence | outer | 12000–14300 |

</details>

## Confundidos: rodamientos de bola 11–15 (sano a 400 N, fallo a 0 N)

n = 5 rodamientos, 10 grabaciones ('en desarrollo' + 'fallo'). El n por clase es pequeño (5 rodamientos por tipo de fallo): dilo al leer cualquier cifra.

| métrica | valor [IC 95 %] |
|---|---|
| cobertura | 0.000 [0.000, 0.000] |
| precisión condicionada | nan [nan, nan] |
| precisión 'siempre diagnosticar' (cobertura 1) | 0.200 [0.000, 0.400] |
| diferencia pareada (política − siempre) | nan [nan, nan] |

Por estado: developing: cobertura 0.00, precisión — (nada diagnosticado); faulty: cobertura 0.00, precisión — (nada diagnosticado)

Abstenciones: 10/10. Por motivo (una grabación puede tener varios): weak_evidence = 10.

Matriz de confusión de lo NO abstenido (filas = verdad, columnas = diagnóstico):

| verdad / diagnóstico | inner | outer | ball | cage |
|---|---|---|---|---|
| inner | 0 | 0 | 0 | 0 |
| outer | 0 | 0 | 0 | 0 |
| ball | 0 | 0 | 0 | 0 |
| cage | 0 | 0 | 0 | 0 |

<details><summary>Detalle por grabación</summary>

| rodamiento | estado | verdad | alarma S1 | diagnóstico | motivos | siempre | banda Hz |
|---|---|---|---|---|---|---|---|
| ottawa-11 | developing | ball | sí | ABSTAIN | weak_evidence | ball | 5100–7400 |
| ottawa-11 | faulty | ball | sí | ABSTAIN | weak_evidence | outer | 5100–7400 |
| ottawa-12 | developing | ball | sí | ABSTAIN | weak_evidence | outer | 7400–9700 |
| ottawa-12 | faulty | ball | sí | ABSTAIN | weak_evidence | ball | 9700–12000 |
| ottawa-13 | developing | ball | sí | ABSTAIN | weak_evidence | outer | 16600–18900 |
| ottawa-13 | faulty | ball | sí | ABSTAIN | weak_evidence | outer | 5100–7400 |
| ottawa-14 | developing | ball | sí | ABSTAIN | weak_evidence | outer | 14300–16600 |
| ottawa-14 | faulty | ball | sí | ABSTAIN | weak_evidence | outer | 14300–16600 |
| ottawa-15 | developing | ball | sí | ABSTAIN | weak_evidence | outer | 7400–9700 |
| ottawa-15 | faulty | ball | sí | ABSTAIN | weak_evidence | outer | 16600–18900 |

</details>

## Figuras

- `fig_risk_coverage.png` — curva riesgo-cobertura (barrido de z_min con m_min fijo), análisis principal
- `fig_hit.png` — ottawa-06 · developing · verdad: outer · diagnóstico: outer
- `fig_abstention.png` — ottawa-01 · developing · verdad: inner · diagnóstico: ABSTAIN (geometry_ambiguous)
- `fig_error.png` — ottawa-02 · developing · verdad: inner · diagnóstico: ball

## Qué NO demuestra este resultado

- n = 15 rodamientos (5 por tipo de fallo) en el análisis principal: los IC son anchos y la precisión por clase no se puede estimar con fiabilidad.
- Las dos geometrías candidatas son casi idénticas (BPFO 3,053 frente a 3,050 × f_eje) porque la del FAFNIR 203KD sale del artículo del dataset, no de un catálogo: la regla de las dos geometrías apenas protege frente a un modelo de rodamiento mal asignado.
- Los umbrales se fijaron en CWRU (defectos sembrados por electroerosión, otro banco, 4 cargas de los mismos rodamientos). Esto es validación de nivel 1–2, no industrial.
- Los scores son z frente al suelo local del espectro de envolvente; no son probabilidades.
- Los fallos de Ottawa se aceleraron y el estado 'fallo' es severo.

## Observación a posteriori (no altera el veredicto ni el protocolo)

Al revisar las figuras de error y de abstención, la evidencia de "bola" cae sobre líneas que parecen armónicos
pares del eje. Con esta geometría, BSF ≈ 1,99·f_eje, prácticamente 2·f_eje. Diagnóstico descriptivo
(`scripts/s2_posthoc_shaft.py` → `posthoc/shaft.json`): en los rodamientos de pista interna 1–5, la línea 1x del
espectro de envolvente está 0,27–0,72 Hz por debajo de la velocidad registrada en el fichero. Por eso los armónicos
2x, 4x y 6x quedan fuera de la exclusión de ±0,5 Hz y entran en la ventana de búsqueda de BSF ±2 %. Es una
explicación plausible de los 3 errores "interna → bola", no una prueba. Cualquier corrección (un motivo de
abstención cuando una frecuencia de defecto está a menos de la tolerancia de un armónico del eje, o una velocidad
estimada del propio espectro como en el Paso 7) requiere un PROTOCOL_vN nuevo y una evaluación nueva.
