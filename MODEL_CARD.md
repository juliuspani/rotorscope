# Ficha del modelo — Rotorscope 0.1.0

Rotorscope no es un modelo entrenado una vez para todas las máquinas: es un **procedimiento** que se ajusta con la
historia sana de cada máquina. Esta ficha describe ese procedimiento, dónde se probó y sus límites. Las cifras salen
de `BENCHMARK.md` (generado desde `results/`).

## Qué hace

- **Entrada**: vibración de una máquina rotativa (acelerómetro; CSV, WAV, MAT o NPY), fs ≥ 2 kHz. Opcional: velocidad
  medida (`rpm`) o nominal (`rpm_nominal`, experimental), carga, identificador de máquina y geometría del rodamiento
  con fuente.
- **Salida**: alarma sí/no con su **p-valor conformal**; estado `healthy` / `fault` / `unknown`; pieza (pista
  exterior, pista interior, bola, jaula) o **ABSTAIN** con motivos; avisos de validez; informe HTML.
- **Detectores**: `combo` (por defecto; Bonferroni de RMS, Mahalanobis y energía de la envolvente en la banda de
  máxima curtosis espectral), o uno solo (`rms`, `mahalanobis`, `env_sk`). Ventanas de 0,1 s; p de la medición =
  min(1, 2·mediana de los p por ventana) (Rüger).
- **Identificación**: evidencia en el espectro de la envolvente en 1×–3× de cada frecuencia de defecto; reglas con
  umbrales fijados en CWRU (z ≥ 25, margen ≥ 5) y abstención explícita.

## Uso previsto

- Vigilar **una máquina frente a su propia historia sana, en la misma condición** (modo principal).
- Investigación y docencia sobre alarmas calibradas y abstención.

## Usos no previstos / no recomendados

- Calibrar con **otras máquinas o condiciones** (modo entre máquinas): falló en Paderborn (98 % de falsas alarmas en
  rodamientos sanos nuevos). La API avisa.
- Leer el p-valor o el score como **probabilidad de fallo**.
- Decisiones de seguridad sin supervisión humana: **no validado en equipos industriales reales**.
- Drones: solo hay una auditoría de datos (ningún conjunto público basta).

## Datos con los que se probó

| fuente | rol | unidades independientes | licencia |
|---|---|---|---|
| CWRU | desarrollo (umbrales, estimador de velocidad) | 38 grabaciones | sin licencia explícita |
| Ottawa UORED-VAFCLS | test (S1–S3, S7, S9) | 20 rodamientos; análisis principal n = 15 | CC BY 4.0 |
| Paderborn KAt | test independiente (S4, S9) | 32 rodamientos (6 sanos, 12 daño artificial, 14 real), 4 condiciones | CC BY-NC 4.0 |
| IMS (NASA PCoE) | test hasta el fallo (S5, S9) | 12 rodamientos en 3 ensayos (4 fallan) | sin licencia explícita; se pide citar |
| UAV-FD, PADRE, DronePropB | solo auditoría (Paso 8) | ≤ 9 vuelos sanos por vehículo | CC BY 4.0 / **sin licencia** / CC BY 4.0 |

La unidad independiente es el rodamiento, la grabación o el vuelo; los IC se calculan por unidad.

## Resultados principales (modo principal)

- **Falsas alarmas**: Ottawa-I (mismo rodamiento, 15): FPR por ventana con α = 5 % de 0,03 [0,01; 0,05]
  (Mahalanobis) y 0,03 [0,01; 0,06] (RMS); Paderborn-C (6 sanos): 0,05–0,09, sin violaciones; IMS (8 que no fallan):
  0,22 falsas alarmas por 100 h [0,05; 0,64] con el combinado.
- **Detección**: Ottawa-I, 15/15 en "fallo" con Mahalanobis o RMS; IMS (S5), el combinado avisa en 3 de 4
  rodamientos que fallan (79 h y 75 h antes del final en los dos claros; el tercero, ~600 h antes, es ambiguo) y no
  avisa en el del ensayo 3; Paderborn-A, el mejor detector fue `env_sk` (AUROC 0,94 [0,80; 1,00]).
- **Identificación**: con abstención; cobertura baja fuera de CWRU (Ottawa 0,30 y Paderborn 0,09 con velocidad
  conocida, S7) y precisión condicionada de 0,67 (Ottawa) y 1,00 (Paderborn), con IC muy anchos.
- **Datos sanos mínimos** (S9): `combo` necesita ≥ 24 s para poder alarmar; un detector solo, ≥ 8 s (Ottawa: 0/15
  falsas alarmas, "compatible con lo prometido" con la regla v8).

## Hipótesis y límites

- La garantía P(p ≤ α) ≤ α es **marginal, por ventana** y solo bajo **intercambiabilidad** entre las ventanas sanas de
  calibración y las nuevas. No implica nada por máquina, por grabación, por hora ni bajo cambio de condiciones.
- Validación de **niveles 1 y 2** (laboratorio, mismo banco y bancos distintos). **El nivel 3 (equipos industriales
  reales) no está demostrado.**
- Pocas unidades por banco (6–15 sanas): IC anchos; en Paderborn e IMS las falsas alarmas tienen "potencia
  insuficiente".
- Las geometrías nunca se inventan: sin fuente, `verified = false` y la identificación se abstiene.

## Qué NO está validado

- Equipos industriales reales (nivel 3) y fallos naturales fuera de IMS.
- El modo entre máquinas o entre condiciones (falló en Paderborn).
- `--rpm-nominal`: validado solo en CWRU; en Ottawa 44 de 60 grabaciones con error > 1 %.
- La regla post-hoc del 10 % exterior de la ventana de velocidad (declarada después de ver S7).
- El "arranque en frío" con el combinado: ningún banco con ≥ 10 máquinas tenía ≥ 24 s sanos por máquina.
- **Ottawa, velocidad registrada**: en 18 de 60 ficheros (rodamientos 6–8 y 11–15) la velocidad del fichero no tiene
  soporte en el espectro ("referencia dudosa"). Desde PROTOCOL_v7 se excluyen de toda métrica que use esa velocidad
  (identificación); siguen en detección. Los resultados anteriores a v7 no cambian.
- Severidad: el p-valor se satura y no ordena "en desarrollo" frente a "fallo".
- Drones: nada (solo auditoría).

## Licencias

- Código: MIT.
- Datos: no se redistribuyen, salvo un recorte de dos ficheros de Ottawa (CC BY 4.0, con atribución en
  `examples/data/ATTRIBUTION.md`). **Paderborn es CC BY-NC 4.0**: sus resultados no pueden apoyar un uso comercial
  sin permiso de sus autores. PADRE no declara licencia: no se redistribuye nada. CWRU: consultar a su fuente antes de
  un uso comercial.

## Reproducibilidad

Cada número tiene un script reejecutable con semilla (`results/<paso>/config.yaml` y `git_hash.txt`). Los protocolos
se guardan en git antes de evaluar (`PROTOCOL.md`, hashes en `DECISIONS.md`).
