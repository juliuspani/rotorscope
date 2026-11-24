# Ficha del benchmark — Rotorscope

Resumen de cómo se evalúa Rotorscope. El detalle, con todas las cifras, está en `BENCHMARK.md` (generado desde
`results/` por `scripts/make_benchmark.py`). Los protocolos, en `PROTOCOL.md` (v1–v8; hashes en `DECISIONS.md`).

## Reglas de la evaluación

- **Unidad independiente**: el rodamiento, la grabación o el vuelo; nunca la ventana. IC 95 % por unidad (bootstrap
  de unidades o Clopper-Pearson).
- **Protocolo antes del test**: cada protocolo se guarda en git antes de cargar los datos de test; los datos de test
  solo se cargan con `rotorscope.bench.final`, que exige el protocolo sin cambios pendientes y registra el commit.
  Nada se cambia después de ver el test: los cambios se declaran como una versión nueva (PROTOCOL_vN), no
  retroactiva.
- **Validez de las falsas alarmas** (regla vigente: PROTOCOL_v8 y su adenda), cinco niveles: violación /
  potencia insuficiente (< 10 unidades) / no cumple (sin significación) (≥ 10 unidades y punto > 2α) / cumple
  (punto ≤ 2α, ≥ 10 unidades y límite superior ≤ 2α) / compatible con lo prometido (límite superior > 2α). Los
  veredictos anteriores no cambian; `BENCHMARK.md` anota cómo quedarían. Esta ficha usa la regla vigente.
- Ningún número sin un script reejecutable con semilla.

## Datos, unidades y escenarios

| fuente | rol | unidades | escenarios |
|---|---|---|---|
| CWRU | desarrollo: umbrales de identificación, estimador de velocidad | 38 grabaciones | — |
| Ottawa UORED-VAFCLS (42 kHz, 10 s por grabación) | test | 20 rodamientos × (sano, en desarrollo, fallo); análisis principal n = 15 (los de bola 11–15 tienen la carga confundida con el fallo) | I: mismo rodamiento; II: rodamiento nuevo, calibrado con los demás |
| Paderborn KAt (64 kHz, mediciones de 4 s) | test independiente | 32 rodamientos 6203 (6 sanos, 12 daño artificial, 14 real), 4 condiciones, 20 mediciones por rodamiento y condición | A: otros rodamientos, misma condición; B: otra condición; C: mismo rodamiento y condición |
| IMS (NASA PCoE, snapshots de 1 s cada ~10 min) | test hasta el fallo | 3 ensayos, 12 rodamientos (4 fallan, 8 no) | modo principal: primer 10 % de cada rodamiento como línea base |
| UAV-FD, PADRE, DronePropB | auditoría (Paso 8), sin evaluación | ≤ 9 vuelos sanos por vehículo | — |

## Pasos evaluados

| paso | pregunta | resultado (resumen) |
|---|---|---|
| S1–S3 (Ottawa) | ¿alarma calibrada y detección? | I: Mahalanobis por ventana "cumple" (0,03 [0,01; 0,05], 15 rodamientos); II: combinado por grabación "compatible con lo prometido" (1/15, IC 0,00–0,32) (S3: GO con su protocolo) |
| S2 (Ottawa) | ¿identificación con abstención? | REVISAR: la geometría hace coincidir defectos con armónicos del eje |
| S4 (Paderborn) | ¿generaliza a otro banco? | C válido; A y B violan (modo entre máquinas no recomendado); identificación REVISAR |
| S5 (IMS) | ¿antelación y falsas alarmas en el tiempo? | aviso en 3 de 4; 0,22 falsas alarmas por 100 h [0,05; 0,64] |
| S7 (CWRU, Ottawa, Paderborn) | ¿velocidad a partir de la nominal? | bien en CWRU, mal en Ottawa, regular en Paderborn → EXPERIMENTAL |
| S9 (Ottawa, Paderborn, IMS) | ¿cuántos datos sanos necesita una máquina nueva? | combinado ≥ 24 s (no alcanzable en Ottawa); un detector solo, 8 s en Ottawa ("compatible con lo prometido" con v8) |

## Límites

- Solo niveles de validación 1 (mismo banco) y 2 (bancos distintos). **Nivel 3 (equipos industriales reales): no.**
- Pocas unidades (6–15 sanas por banco): IC anchos; varias condiciones dan "potencia insuficiente".
- Fallos sembrados (Ottawa, Paderborn artificial) o acelerados (Paderborn real, IMS): no son fallos naturales de
  planta.
- IMS: snapshots discontinuos y dependencia temporal; "final del ensayo" no es el instante exacto del fallo.
- Re-evaluaciones motivadas por un resultado (S2 con la regla C1, anexo S4_v5, adenda post-hoc de S7) **no son
  independientes** y se marcan así.

## Qué no está validado (y por qué)

- **Ottawa, referencia de velocidad dudosa en 18 de 60 ficheros** (rodamientos 6–8 y 11–15): la velocidad registrada
  no tiene soporte en el espectro. Excluidos de las métricas que usan esa velocidad desde PROTOCOL_v7; los resultados
  anteriores (S1–S7) no cambian y la identificación de Ottawa de esos pasos debe leerse con esta nota.
- El modo entre máquinas o entre condiciones, `--rpm-nominal` fuera de CWRU, el arranque en frío del combinado y
  cualquier resultado en drones.

## Licencias por fuente

| fuente | licencia | qué implica |
|---|---|---|
| Ottawa UORED-VAFCLS | CC BY 4.0 | uso comercial permitido con atribución; el repositorio incluye un recorte de 2 ficheros, con atribución |
| Paderborn KAt | CC BY-NC 4.0 | solo uso no comercial; no se redistribuye |
| CWRU | sin licencia explícita | consultar antes de un uso comercial; no se redistribuye |
| IMS (NASA PCoE) | sin licencia explícita; se pide citar | consultar antes de un uso comercial; no se redistribuye |
| UAV-FD, DronePropB | CC BY 4.0 | no se redistribuyen |
| PADRE | **sin licencia declarada** en el repositorio | no se redistribuye nada; se descarga del original |

## Cómo reproducir

`examples/03_reproduce_benchmark/` regenera `BENCHMARK.md` desde `results/` sin descargar nada. Desde los datos
brutos: `uv run python -m rotorscope.bench.final --step <paso>` (ver "Cómo reproducir" en `BENCHMARK.md`).
