# Preguntas frecuentes

Respuestas cortas y honestas. Todas las cifras salen de [BENCHMARK](benchmark.md) (generado desde `results/`).

## ¿Puedo usarlo en planta?

**Como herramienta de apoyo y con cautela, sí; como sistema de protección validado, no.**

- Hay tres niveles de validación: (1) laboratorio, mismo banco; (2) bancos distintos; (3) equipos industriales
  reales. Rotorscope **solo ha demostrado los niveles 1 y 2** (Ottawa, Paderborn e IMS, con CWRU para desarrollo).
- **No se ha probado en ninguna máquina industrial real.** Los bancos tienen fallos sembrados o acelerados,
  condiciones controladas y pocas máquinas (de 6 a 15 sanas por banco).
- Si lo pruebas en planta: una línea base por máquina y condición, ≥ 24 s sanos, y contrasta sus alarmas con tu
  programa de mantenimiento durante un tiempo antes de confiar en él. Y cuéntanos qué tal
  (plantilla "Aportar datos" en GitHub).

## ¿Cuántos datos sanos necesito?

Depende del detector (Paso 9, `results/s9/report.md`):

- **Detector por defecto (`combo`)**: al menos **24 s** de señal sana de esa máquina en esa condición, solo para que
  la alarma sea **posible** con α = 5 %. Ningún banco con ≥ 10 máquinas tenía tanto: no sabemos con potencia
  suficiente cuántos hacen falta para que las falsas alarmas cumplan. Indicios: en IMS (8 máquinas) las falsas
  alarmas fueron 7,0 % [0,0; 21,1] con 4 h de aprendizaje y 0,6 % [0,0; 1,8] con 16 h; en Paderborn (6), 0–4 % con
  24–56 s. En ambos casos, "potencia insuficiente".
- **Un detector solo (`--detector rms`)**: **8 s** como mínimo. En Ottawa (15 máquinas) dio 0 falsas alarmas de 15:
  con la regla v8 es **"compatible con lo prometido"**, no "cumple", porque el IC exacto llega al 21,8 %. Es un solo
  banco. En IMS, RMS con 1 h de aprendizaje dio un 50 % de falsas alarmas (violación, 2 máquinas).
- Más datos sanos = alarmas más fiables. Medir de verdad el "arranque en frío" requiere un banco con ≥ 10 máquinas
  sanas y grabaciones largas (ROADMAP v0.2).

## ¿Sirve entre máquinas distintas?

**No lo recomendamos.** Calibrar con otras máquinas (o con otra condición) rompe la hipótesis de intercambiabilidad:

| caso | falsas alarmas en máquinas sanas nuevas | lectura |
|---|---|---|
| Ottawa-II (calibrado con los otros 14 rodamientos) | 1/15 grabaciones, IC 0–32 % | salió bien, pero con la regla v8 sería solo "compatible con lo prometido" |
| Paderborn-A (calibrado con otros 2 rodamientos sanos, misma condición) | **98 %** [93; 100] de las mediciones | violación |
| Paderborn-B (otra condición de operación) | las 12 combinaciones violan, también recalibrando | violación |
| Paderborn, variante "dejar uno fuera" (no independiente) | 18–32 % por medición | potencia insuficiente |

Si aun así lo usas, el informe muestra el aviso "modo entre máquinas: no validado".

## ¿Y si no tengo tacómetro?

- **La alarma funciona igual**: la velocidad solo hace falta para identificar la pieza (y como rasgo de Mahalanobis;
  sin ella, `combo` y `mahalanobis` no están disponibles y quedan `rms` y `env_sk`).
- **`--rpm-nominal` (EXPERIMENTAL)**: das la velocidad de placa o la consigna del variador y Rotorscope estima la real
  en ±5 % de ella. Funcionó en CWRU (error mediano 0,008 Hz), pero **falló a menudo en otros bancos**: en Ottawa, 44
  de 60 grabaciones con error > 1 % (error mediano 0,68 Hz); en Paderborn, 1088 de 2559. Si la estimación cae cerca
  del borde de la ventana, la identificación se abstiene (`rpm_uncertain`).
- **Sin ninguna de las dos**: hay alarma, pero la pieza no se identifica (`rpm_missing`). No hay estimación a ciegas
  (falló en desarrollo).

## ¿Y en drones?

**Solo auditoría.** En el Paso 8 se revisaron tres conjuntos públicos (UAV-FD, PADRE y DronePropB). Ninguno tiene
≥ 10 vuelos sanos por vehículo (máximo: 9 por dron y 3 por velocidad), así que la regla de validez daría siempre
"potencia insuficiente". Además, ninguno mide la velocidad de cada motor, y UAV-FD muestrea a menos de 1 kHz.

Buscamos datos con ≥ 10 vuelos sanos por vehículo, la velocidad de cada motor y muestreo ≥ 1 kHz. Si los tienes,
usa la plantilla "Aportar datos" en GitHub. Los cargadores (`rotorscope.io.drones`) y el protocolo
(`PROTOCOL_DRONES.md`) ya existen.

## ¿Por qué a veces dice "no lo sé"?

Porque nombrar una pieza sin evidencia sería peor. En Ottawa es la respuesta más frecuente: con su geometría casi
todas las frecuencias de defecto coinciden con armónicos del eje. Ver
[Cómo leer el resultado](interpretacion.md#abstain-no-lo-se).

## ¿El p-valor es la probabilidad de fallo?

No. Mide cuánto se parece la medición a la máquina sana, bajo hipótesis. Ver [Hipótesis](hipotesis.md).
