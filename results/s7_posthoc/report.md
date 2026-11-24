# Rotorscope · S7 post-hoc — regla del 10 % exterior (DESCRIPTIVO, sin veredicto)

Adenda POST-HOC de PROTOCOL_v6 (b), commit `9f93382741161d7d7770502a1052e124cc7fcc12`. **La regla se declaró después de ver S7**: estas cifras describen qué habría hecho sobre las mismas grabaciones; no la validan. `results/s7/` no cambia. Regla: si |f̂/f_nominal − 1| > 4,5 % (10 % exterior de la ventana de ±5 %) → ABSTAIN(rpm_uncertain). Error grande = |f̂ − f| > 1 % de f. IC 95 % por bootstrap de unidades.

## Qué grabaciones marca la regla

| fuente | grabaciones | marcadas | marcadas con error grande (capturadas) | marcadas sin error grande (abstención innecesaria) | errores grandes capturados |
|---|---|---|---|---|---|
| CWRU | 38 | 0 | 0 | 0 | 0 de 0 |
| Ottawa | 60 | 5 | 5 | 0 | 5 de 44 |
| Paderborn | 2559 | 409 | 409 | 0 | 409 de 1088 |

## Identificación (grabaciones con defecto, alarma supuesta, como en S7)

| fuente | brazo | grabaciones / unidades | cobertura [IC] | precisión condicionada [IC] |
|---|---|---|---|---|
| CWRU | estimada (S7) | 36 / 36 | 0,61 [0,44; 0,78] | 0,91 [0,77; 1,00] |
| CWRU | estimada + regla del 10 % exterior | 36 / 36 | 0,61 [0,44; 0,78] | 0,91 [0,77; 1,00] |
| CWRU | diferencia pareada (con regla − sin ella) | | 0,00 [0,00; 0,00] | 0,00 [0,00; 0,00] |
| Ottawa | estimada (S7) | 30 / 15 | 0,20 [0,00; 0,40] | 1,00 [1,00; 1,00] |
| Ottawa | estimada + regla del 10 % exterior | 30 / 15 | 0,20 [0,00; 0,40] | 1,00 [1,00; 1,00] |
| Ottawa | diferencia pareada (con regla − sin ella) | | 0,00 [0,00; 0,00] | 0,00 [0,00; 0,00] |
| Paderborn | estimada (S7) | 1839 / 23 | 0,01 [0,00; 0,03] | 0,92 [0,00; 1,00] |
| Paderborn | estimada + regla del 10 % exterior | 1839 / 23 | 0,01 [0,00; 0,03] | 0,92 [0,00; 1,00] |
| Paderborn | diferencia pareada (con regla − sin ella) | | 0,00 [0,00; 0,00] | 0,00 [0,00; 0,00] |

CWRU es el conjunto de desarrollo. Precisión '—' = el brazo no contesta nunca.
Errores grandes: CWRU 0, Ottawa 44, Paderborn 1088.
