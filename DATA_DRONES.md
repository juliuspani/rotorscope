# DATA_DRONES — Datos de drones (Paso 8, auditoría)

Auditoría de estructura y metadatos, **sin métricas** (2026-11-24). Descarga y verificación:
`uv run python scripts/get_drone_data.py` → `data/drones/` (no versionado). Tabla por unidad y resumen:
`uv run python scripts/audit_drones.py` → `results/drones_audit/units.csv` y `audit.json`. Cargadores:
`src/rotorscope/io/drones/` (estructura común `DroneRecording`). Protocolo: `PROTOCOL_DRONES.md`.
No hizo falta `pymavlink`: los logs de UAV-FD vienen ya exportados a .mat, no en .bin.

## Drones: datos buscados (qué falta)

Los drones quedaron en **solo auditoría** (Paso 8): ninguno de los conjuntos públicos revisados
(UAV-FD, PADRE, DronePropB) basta para evaluar alarmas calibradas. Para retomarlo hacen falta datos con:
- **≥ 10 vuelos sanos por vehículo** (y por condición), para que la regla de validez de falsas alarmas pueda cumplirse;
- **velocidad medida de cada motor**, para trabajar en órdenes de giro;
- **muestreo ≥ 1 kHz** en la vibración (IMU o acelerómetro), para ver más que el 1× del rotor.

Los cargadores ya existen (`src/rotorscope/io/drones/`, estructura común `DroneRecording`) y `PROTOCOL_DRONES.md` fija
cómo se evaluaría (unidad = vuelo, sin mezclar segmentos de un vuelo entre particiones).

## Resumen: unidades por clase

| fuente / vehículo | unidad | sanas | con fallo | fs real | velocidad del motor | etiqueta de rotor |
|---|---|---|---|---|---|---|
| UAV-FD / hexarrotor | vuelo (log) | **6** | 12 (M1–M6 × 5 % y 10 %) | IMU ≈ 375–387 Hz, irregular | **sí** (ESC, ≈ 5–9 Hz) | sí (M1–M6) |
| PADRE / Parrot Bebop 2 | vuelo | **1** | 27 | IMU 500 Hz | no | sí (A–D) |
| PADRE / 3DR Solo | vuelo | **1** | 8 | IMU 500 Hz | no | sí (A–D) |
| DronePropB / C1, C2, C3 (cada uno) | experimento en tierra | **9** (3 por velocidad SP1–SP3) | 27 | piezo 10 000 Hz; IMU 1000 Hz | no | **no** |
| DronePropB / C4 | experimento | 3 (solo SP0, solo piezo) | 0 | piezo 10 000 Hz | no | — |

**Ningún vehículo tiene ≥ 10 unidades sanas** (regla 10). Por condición (vehículo y velocidad) hay como mucho 6
(UAV-FD) o 3 (DronePropB).

## 1. UAV-FD — rol: candidato (no usado en ninguna evaluación)

| Campo | Valor | Fuente |
|---|---|---|
| DOI | 10.5281/zenodo.7648996 ("UAV-FD: a dataset for actuator fault detection in multirotor drones", 2023-02-26) | Zenodo |
| Licencia | **CC BY 4.0** | Zenodo (metadatos del registro) |
| Vehículo | Hexarrotor con ArduPilot (firmware modificado para registrar la IMU más rápido); pala astillada | descripción de Zenodo |
| Ficheros | NO_FAULT1–6.mat; FAULT_M{1..6}_{5,10}.mat; scripts .m (no se ejecutan); se omite `data_feature_Table_zoh.mat` (features derivadas, 177 MB). MD5 verificados (29/29). | Zenodo |
| Formato | Log de ArduPilot exportado a MATLAB: una matriz por mensaje y su cabecera en `<MSG>_label`. IMU_0..2: TimeUS, GyrX/Y/Z, AccX/Y/Z (unidades de ArduPilot: rad/s y m/s²). ESC_0..5: RPM, corriente, tensión… | ficheros (verificado) |
| fs real | **≈ 375–387 Hz** (mediana de 1/Δt), **irregular**: huecos típicos de 70–170 ms y, en 6 logs, huecos de 7–85 s (aterrizajes o pausas dentro del log). La descripción dice "alta frecuencia", pero es **< 1 kHz**. | `results/drones_audit` |
| Duración | 72–303 s por log | idem |
| Velocidad del motor | RPM de los 6 ESC, ≈ 5–9 Hz. En vuelo, mediana 5272–5507 rpm (≈ 88–92 Hz de giro), p95 ≈ 6300–6600 rpm | idem |
| Sin verificar | Correspondencia ESC_i ↔ motor M(i+1) (no documentada; `esc_to_motor_verified = False`); número de palas; modelo de hélice; maniobras de cada vuelo | — |

**Observabilidad (fs ≈ 380 Hz, límite útil 0,45·fs ≈ 170 Hz)**: el giro del rotor (1×, ≈ 90 Hz; hasta ≈ 110 Hz en
p95) es observable. El 2× (≈ 180 Hz) y el paso de pala (si son 2 palas, también ≈ 180 Hz) quedan en el límite o por
encima, y 3× o más aparece **plegado** (aliasing). Solo se pueden usar el 1× y, con cuidado, los subarmónicos.

## 2. PADRE — rol: candidato (no usado en ninguna evaluación)

| Campo | Valor | Fuente |
|---|---|---|
| Repositorio | github.com/AeroLabPUT/UAV_measurement_data, commit `0613a4f`; hash de blob verificado (56/56 ficheros descargados) | GitHub |
| Artículo | Puchalski et al., "PADRE – A Repository for Research on Fault Detection and Isolation of UAV Propellers", J Intell Robot Syst 110:74 (2024), doi:10.1007/s10846-024-02101-7 | artículo (copia en acceso abierto de UTS) |
| Licencia | **El repositorio no declara licencia** (sin fichero LICENSE; la API de GitHub no detecta ninguna). El **artículo** es CC BY 4.0. **No se redistribuye nada de PADRE** (decisión de Julián, 2026-11-24): `scripts/get_drone_data.py` descarga cada fichero del repositorio original (commit fijado) y comprueba su hash; en este repositorio solo hay código y metadatos de la auditoría. No se ha contactado con los autores. | GitHub; artículo |
| Vehículos | Parrot Bebop 2 (vuelos en laboratorio) y 3DR Solo (vuelos en exterior), cuadricópteros en X. 4 IMU, una en cada brazo (rotores A–D) | artículo §3 |
| Sensores | Bebop 2: GY-6500, ±16 g y ±1000 dps. Solo: GY-91, ±16 g y ±2000 dps, más 4 barómetros y 4 micrófonos (48 kHz, no descargados) | artículo §3 |
| fs | **500 Hz** (IMU, por interrupción de reloj); 172,032 s por vuelo (86 016 muestras) | artículo §4; ficheros |
| Formato | Bebop 2: Raw_data en hexadecimal (24 enteros de 16 bits por línea); conversión del repositorio (raw + 0,5)·rango/32768, verificada contra su Range_data. Solo: Range_data (g, dps). Los Raw_data binarios del Solo tienen 68 bytes por línea y el formato descrito ocupa 60: no se usan. | ficheros (verificado) |
| Fallos | Bebop 2 (Readme): 1 borde astillado, 2 punta doblada, 3 punta cortada, 4 doblada + cortada; código de 4 dígitos por rotor A–D. El artículo describe 20 vuelos; el repositorio tiene 28 (añade los códigos 3 y 4). Solo: pérdida de 1 cm (1) o 2 cm (2) de punta, 9 vuelos. | Readme; artículo §4.1 |
| Velocidad del motor | **No se mide** ni se documenta | artículo |

**Observabilidad (fs = 500 Hz, límite útil 225 Hz)**: sin velocidad medida no se sabe qué órdenes caen por debajo de
225 Hz. Si el giro de un rotor pasa de ~225 Hz (≈ 13 500 rpm), ni siquiera el 1× es observable sin plegado. Los
rotores de este tamaño suelen girar a varios miles de rpm, pero **no hay dato del vehículo**: no se supone nada.

## 3. DronePropB — rol: candidato (no usado en ninguna evaluación)

| Campo | Valor | Fuente |
|---|---|---|
| DOI | 10.17632/xkvfjmm8zg.1 (2024-12-19), King Fahd University of Petroleum and Minerals | Mendeley Data |
| Licencia | **CC BY 4.0** | Mendeley Data (metadatos) |
| Ensayo | En tierra, drones comerciales con hélices defectuosas; "más de 100 experimentos" | descripción de Mendeley |
| Ficheros | 111 .mat (570 MB), SHA-256 verificados | Mendeley |
| Formato | `AccData` (piezo, 1 eje, `samplingRate` 10 000), `IMUData` (3 ejes, 1000 Hz), `BatteryVolt` (1000 Hz) | ficheros (verificado) |
| Duración | Piezo 20–60 s (C4: 120 s); IMU 32–95 s | `results/drones_audit` |
| Códigos | `F{f}_SV{s}_SP{p}_C{c}[_R{r}]`. La descripción nombra 4 factores (dron, tipo de fallo, severidad, velocidad); F = tipo (0 = sano), SV = severidad, SP = velocidad y C = dron se **infieren** del patrón de nombres (`codes_verified = False`). No se encontró artículo de datos (búsqueda en OpenAlex y Europe PMC, 2026-11-24). | — |
| Diseño | Por dron C1–C3: 3 velocidades × (3 repeticiones sanas + 3 tipos × 3 severidades con fallo, una vez cada uno). C4: 3 sanos a SP0, solo piezo, sin IMU: significado desconocido (¿motores parados o ruido de fondo?) → excluido hasta documentarlo. | ficheros |
| Rotor con el fallo | **No se indica** → no se puede identificar el rotor | — |
| Velocidad del motor | No se mide (solo el nivel SP) | — |

**Observabilidad**: el piezo a 10 kHz ve hasta ≈ 4,5 kHz (muchos órdenes del giro y del paso de pala); la IMU a 1 kHz,
hasta ≈ 450 Hz. Sin velocidad medida, los órdenes no se pueden asignar con certeza.

## Qué se puede afirmar y qué no
- **Se puede**: describir la detección de fallos por unidad dentro de un vehículo (proporción de vuelos o experimentos
  con fallo detectados, IC por unidad), y en UAV-FD y PADRE la identificación del rotor con abstención.
- **No se puede**: afirmar que las falsas alarmas cumplen α (≤ 6 unidades sanas por vehículo y condición → "potencia
  insuficiente" por la regla 10); comparar entre fuentes (sensores, fs y condiciones distintos); nada sobre drones en
  servicio (nivel 3).
