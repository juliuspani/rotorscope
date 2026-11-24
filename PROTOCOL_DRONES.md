# PROTOCOL_DRONES — Rotorscope en drones (extensión experimental)

Guardado en git **antes de evaluar nada** con datos de drones (2026-11-24); su hash va en DECISIONS.md. Hasta ahora solo
se ha auditado la estructura de los datos (`scripts/audit_drones.py` → `results/drones_audit/`, sin métricas). Las
reglas científicas de CLAUDE.md se aplican igual que en la industria. Cualquier cambio tras ver resultados se declara
como PROTOCOL_DRONES_vN.

## 1. Unidad independiente
- **UAV-FD**: el vuelo (un fichero de log). **PADRE**: el vuelo (un fichero por combinación de fallos). **DronePropB**:
  el experimento (un fichero; las repeticiones R1–R3 de un mismo sano son experimentos distintos).
- Nunca la ventana ni el segmento. Todos los IC se calculan por bootstrap de unidades (2000 réplicas, semilla
  20261124) o con Clopper-Pearson sobre unidades.
- **Ninguna partición (ajuste, calibración, test) puede mezclar segmentos de un mismo vuelo o experimento.** Las
  particiones se hacen con `rotorscope.io.drones.split_units` y los segmentos heredan la de su unidad
  (`segment_partition`). Lo comprueba `tests/test_drones.py::test_split_units_never_mixes_a_flight`, y cada
  evaluación debe volver a comprobarlo sobre sus propias particiones antes de calcular nada.

## 2. Línea base sana por vehículo
- La línea base es siempre de **un vehículo** y, en DronePropB, de **una velocidad** (SP), con unidades sanas de ese
  vehículo. No se mezclan vehículos en una línea base.
- Ajuste y calibración con unidades sanas distintas; el test sano, con unidades sanas que no se usaron en ninguna de
  las dos (leave-one-healthy-unit-out si hace falta).
- UAV-FD: solo tramos continuos (sin huecos > 0,1 s entre muestras de la IMU) con los motores girando (RPM de los ESC
  > 1000); el muestreo irregular se remuestrea a una rejilla uniforme dentro de cada tramo.

## 3. Escenarios
- **Intra-vehículo** (principal): línea base y test del mismo vehículo (y misma velocidad en DronePropB).
- **Entre fuentes** (solo si las clases lo permiten): se entrena con una fuente y se prueba con otra. **No se
  hace**: los sensores, las fs (≈ 385 / 500 / 1000–10 000 Hz), los vehículos y las condiciones (vuelo frente a
  tierra) son distintos y no hay vehículo común. Queda descartado de antemano.

## 4. Métricas (las mismas que en la industria)
- Detección: p-valor conformal por ventana con la configuración de PROTOCOL_v5 (detectores y combinación de Rüger), y
  alarma por unidad si p < α (α = 0,05). FPR por ventana y por unidad en los sanos de test, detección por unidad en los
  vuelos con fallo, AUROC por unidad.
- **Regla 10 de validez de las falsas alarmas**: una condición se cumple solo si (a) no hay violación significativa,
  (b) el valor puntual es ≤ 2α y (c) hay **≥ 10 unidades sanas**. Si no, el resultado es **"potencia insuficiente"**,
  nunca "cumple".
- **Identificación del rotor**: solo si la fuente etiqueta el rotor con el fallo (UAV-FD: motor M1–M6; PADRE: rotor
  A–D). En DronePropB no hay etiqueta de rotor → no se identifica el rotor. Cobertura y precisión condicionada con
  abstención, igual que en la industria.
- Órdenes de giro: solo donde se mide la velocidad del motor (UAV-FD, ESC). Solo se usan órdenes por debajo de 0,45·fs
  (ver DATA_DRONES.md, "observabilidad").

## 5. Qué se podría afirmar con estos datos (fijado antes de ver resultados)
- Con < 10 unidades sanas por vehículo (situación de los tres conjuntos, DATA_DRONES.md), las falsas alarmas solo
  pueden salir "potencia insuficiente": no se puede afirmar que el detector cumpla α en drones.
- La detección de fallos sería descriptiva (proporción de vuelos con fallo detectados, con IC por unidad), sin
  garantía sobre falsas alarmas.
- Nivel de validación 1 (mismo banco / mismo vehículo). Nada sobre drones en servicio.

## 6. Decisión de alcance
La decisión GO (Paso 9) o "solo auditoría" está en PROGRESS.md (2026-11-24). Si es GO, el Paso 9 añadirá aquí su
sección (escenarios concretos, ventanas, salidas) y la guardará antes de ejecutar.
