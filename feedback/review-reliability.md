# Revisión interna (agente) — fiabilidad industrial

> Revisión interna hecha por un agente de IA con un rol asignado (ingeniero de fiabilidad / análisis de vibraciones,
> perspectiva de planta), **no por un experto humano**. Solo lectura sobre la copia pública del repositorio.
> Fecha: 2026-12-01.

Rutas relativas a la raíz de la copia pública. Las comprobaciones marcadas **[probado]** se hicieron ejecutando el
código de `src/rotorscope` en memoria con señales sintéticas (sin crear ficheros ni instalar nada). Lo que no he podido
comprobar lo digo.

## Resumen

- Rotorscope es un detector de anomalías **de rodamientos de elementos rodantes** con un p-valor conformal calibrado
  contra la propia máquina, más una identificación de defecto con abstención. La disciplina estadística (protocolo
  previo, IC por unidad, abstención explícita) está muy por encima de lo habitual en proyectos open source del sector.
- Pero las cifras de falsas alarmas que llevan el veredicto "cumple" se midieron **segundos después, dentro de la misma
  grabación de 10 s** (Ottawa). Fuera de Ottawa, todo es "potencia insuficiente" o "violación". Lo que importa en
  planta (falsas alarmas semanas después, con el sensor recolocado, otra temperatura u otra carga) solo lo toca IMS, con
  8 rodamientos y una regla de persistencia que la CLI no implementa.
- Hay errores reales de código con datos de planta: un sensor muerto no da alarma con `--detector rms`; la evidencia de
  pista interior se pierde si 3×BPFI pasa de ~900 Hz; el estimador de velocidad se engancha a 50/60 Hz en motores de 2
  polos e ignora el tacómetro; un CSV con coma decimal se lee como basura; por debajo de ~110 rpm, la CLI acaba en un
  traceback.
- Para un piloto falta casi todo lo de integración: unidades y cadena de medida, tacómetro o keyphasor, velocidad
  variable, varios puntos de medida, tendencias, severidad ISO 20816, gestión de alarmas e informe para el planificador.

## Veredicto: ¿lo usaría en planta?

**Como sistema de alarma: no.** **Como segunda opinión en modo sombra en una o dos máquinas elegidas: sí**, si se dan
estas condiciones:

- **Sí, con condiciones:** máquina crítica con **acelerómetro fijo** (no ruta con colector portátil), velocidad y carga
  constantes (bomba o ventilador de velocidad fija entre ~900 y ~2200 rpm, el rango de los bancos), fs ≥ 12 kHz, línea
  base de **horas** (no 24 s) y en paralelo al sistema actual (Bently Nevada System 1, @ptitude o AMS), sin que dispare
  nada. Serviría para aprender si su p-valor añade algo a la tendencia de overall y gE que ya tengo.
- **No:** rutas con colector portátil (sensor recolocado en cada medida); máquinas con variador o velocidad variable;
  máquinas lentas (< 600 rpm) o motores de 2 polos con identificación; reductoras; cojinetes de fricción con sondas de
  proximidad; protección de máquina (API 670); cualquier cosa que deba informar de severidad según ISO 20816. Tampoco
  como "diagnóstico": la identificación se abstiene en la mayoría de los casos fuera de CWRU (cobertura de 0,09 a 0,30)
  y no cubre desequilibrio, desalineación, holguras ni engranajes.

## Hallazgos

### Tabla

**A. Errores y afirmaciones exageradas**

| id | sev. | categoría | resumen |
|---|---|---|---|
| REL-1 | Alta | documentación / corrección científica | El "cumple" de Ottawa-I y el "máquina nueva con 8 s" se midieron segundos después en la misma grabación |
| REL-2 | Alta | documentación | "Nivel 2 demostrado": fuera de Ottawa no hay ningún "cumple" en el modo principal |
| REL-3 | Alta | documentación | Paderborn `env_sk` "0.00 falsas alarmas": son 3 sanos en modo entre máquinas (IC degenerado); se repite en la ayuda de la CLI |
| REL-4 | Alta | documentación / corrección científica | "0,22 falsas alarmas por 100 h" depende de una regla de persistencia que la CLI no tiene y de la longitud de la línea base |
| REL-5 | Alta | corrección científica | Sensor muerto o plano: con `rms` no hay alarma; con `combo` sale "anomalía de máquina" [probado] |
| REL-6 | Alta | documentación / corrección científica | Recolocar el sensor (colector portátil) rompe la intercambiabilidad y no se menciona |
| REL-7 | Media | corrección científica | La evidencia de un defecto queda en NaN si 3× su frecuencia supera el tope de 1000 Hz del espectro de envolvente [probado] |
| REL-8 | Media | corrección científica / documentación | La velocidad se re-estima de la vibración aunque haya tacómetro, y se engancha a 50/60 Hz en motores de 2 polos [probado] |
| REL-9 | Media | documentación | Detección 15/15 en Ottawa sesgada: sano de test en la misma grabación, fallos en otras (y con cambios de velocidad) |
| REL-10 | Media | documentación | Las cifras de identificación del README son de una política antigua; precisión 1,00 con IC degenerado presentada como "intervalos muy anchos" |
| REL-11 | Media | documentación | "Falsas alarmas ≤ α" frente a un "cumple" que admite hasta 2α |
| REL-12 | Media | documentación | Alcance: "maquinaria rotativa (rodamientos, ejes)", pero solo hay defectos de rodamientos de elementos rodantes |
| REL-13 | Media | documentación | "fs ≥ 2 kHz": lo validado es 12–64 kHz y 900–2190 rpm; no hay rango de velocidad documentado |
| REL-14 | Media | corrección (errores) | Por debajo de ~110 rpm, `fit-baseline` acaba en un traceback de sklearn en vez de un error accionable [probado] |
| REL-15 | Media | usabilidad | Cambiar la unidad o la sensibilidad (g ↔ m/s², 100 ↔ 10 mV/g) da una alarma de máquina sin aviso [probado] |
| REL-16 | Media | usabilidad | Un CSV con coma decimal ("0,123") se lee como dos columnas de enteros, y el signo se pierde [probado] |
| REL-17 | Media | usabilidad | En un .mat se toma en silencio la matriz numérica más grande |
| REL-18 | Media | usabilidad | Mínimo de 1 s por medición y fs idéntica obligatoria: deja fuera formas de onda típicas de colector |
| REL-19 | Media | corrección científica | La saturación solo bloquea la identificación; la alarma sale igual, como anomalía de máquina [probado] |
| REL-20 | Baja | documentación / corrección científica | La "frecuencia a la que golpea la bola" es 2×BSF, no BSF; el score de bola promedia 1×, 2× y 3× BSF |
| REL-21 | Baja | documentación | `verified` de la geometría es autodeclarado: basta un `source` no vacío |
| REL-22 | Baja | usabilidad | `diagnose` calcula las features del XGBoost de referencia (remuestreo a 12 kHz) que no usa; con ficheros largos cuesta tiempo (no medido) |

**B. Lo que falta (peticiones de función, no son errores)**

| id | sev. | categoría | resumen |
|---|---|---|---|
| REL-23 | Alta | petición de función | Cadena de medida: unidad, sensibilidad, tipo de sensor, integración a velocidad, filtro paso alto |
| REL-24 | Alta | petición de función | Tacómetro o keyphasor como canal, seguimiento de órdenes, velocidad variable y líneas base por estado de operación |
| REL-25 | Alta | petición de función | Severidad ISO 20816 (velocidad RMS 10–1000 Hz, zonas A–D) y niveles de envolvente |
| REL-26 | Alta | petición de función | Gestión de alarmas: persistencia (la regla de S5), niveles alerta/peligro, enclavamiento, reconocimiento, estado "canal no OK" |
| REL-27 | Alta | petición de función | Tendencias e historial con marcas de tiempo; gestión de líneas base (rebaseline tras mantenimiento o por estación) |
| REL-28 | Media | petición de función | Integración: OPC UA, historiadores, UFF58, TDMS, MAT v7.3/HDF5, CSV con columna de tiempo; procesamiento por lotes |
| REL-29 | Media | petición de función | Varios puntos de medida y direcciones (DE/NDE, H/V/A) por activo; jerarquía de activos |
| REL-30 | Media | petición de función | Informe para el planificador: prioridad, acción recomendada, plazo, historial, exportación al CMMS |
| REL-31 | Media | petición de función | Catálogo de rodamientos con fuente; dos hileras y rodillos cónicos; otras familias de fallo (desequilibrio, desalineación, engranajes, eléctricos) |
| REL-32 | Media | petición de función | Excluir la frecuencia de red y la del variador en el estimador de velocidad |

### Detalle — A. Errores y afirmaciones exageradas

**REL-1 · Alta · documentación / corrección científica — El "cumple" de Ottawa-I es intra-grabación, separado por
segundos.**
- Evidencia: `README.md:87` dice `| Ottawa, same bearing (Mahalanobis) | 15 | windows | 0.03 [0.01; 0.05] | meets |`, y
  `README.md:90` dice `| Ottawa, new machine with 8 s of healthy data (single detector) | 15 | recordings | 0/15, CI
  [0.0; 21.8] % | compatible with the promise |`. `README.md:116` repite "On Ottawa: 0 false alarms in 15 machines", y
  `MODEL_CARD.md:47-48,55-56` lo mismo.
- Diseño real: `PROTOCOL.md:37` fija "línea base = ventanas de los segundos [0, 4); calibración conformal = [4, 6);
  hueco = [6, 7); test sano = [7, 10)" de **la misma grabación sana H-i-0**. En S9 (`PROTOCOL.md` §S9 y
  `results/s9/report.md:108`, "tramo 9–10 s"), con 8 s de aprendizaje el test sano es **el segundo siguiente de la misma
  grabación**. Es decir, la "máquina nueva" es el mismo fichero un segundo después.
- Además, `BENCHMARK.md:13` dice "En el escenario I (mismo rodamiento, minutos de diferencia)", lo que contradice
  `PROTOCOL.md:37`: entre calibración y test sano hay **segundos**, no minutos.
- Qué sostienen los resultados: en el mismo registro, sin ningún cambio de montaje, temperatura ni carga, las falsas
  alarmas por ventana son ≈ 3 %. **No dicen nada** de las falsas alarmas al cabo de horas o semanas, que es la pregunta
  de planta.
- Propuesta: añadir a la tabla del README una columna "separación calibración → test sano" ("segundos, misma
  grabación"; Paderborn-C, "mediciones consecutivas"; IMS, "días"). Renombrar la fila de `README.md:90` a "Ottawa,
  same recording, 8 s learning, test = next 1 s". Corregir el texto de `BENCHMARK.md:13` en `scripts/make_benchmark.py`
  (es presentación, no cambia cifras).

**REL-2 · Alta · documentación — "Nivel 2 demostrado" exagera.**
- Evidencia: `README.md:152` dice "**Level 1 (same lab rig) and level 2 (different rigs: Ottawa, Paderborn, IMS) are
  demonstrated.**" (igual en `docs/README.es.md:152` y, con otras palabras, en `MODEL_CARD.md:63-64`).
- Qué sostienen `BENCHMARK.md` y `results/`: en el modo principal (el recomendado), Paderborn-C (6 sanos) e IMS (8) son
  "potencia insuficiente" (`BENCHMARK.md`, tabla de la regla v8, filas Paderborn-C e IMS). La detección de Paderborn en
  el modo principal **no se midió** ("Sin detección (los dañados no tienen historia sana)", `results/s9/report.md`,
  Límites). La única detección en modo principal en un segundo banco es IMS: 3 de 4 rodamientos (n = 4, 3 ensayos). Las
  cifras de detección de Paderborn son todas del escenario A (entre máquinas), que el propio proyecto declara en
  violación.
- Propuesta: "Level 2: tested on three rigs. Only Ottawa (same recording) reaches 'meets'; on Paderborn and IMS the
  false-alarm verdict is 'insufficient power', and main-mode detection on a second rig rests on 4 IMS bearings."

**REL-3 · Alta · documentación — La fila de Paderborn `env_sk` y la ayuda de la CLI.**
- Evidencia: `README.md:101` dice "the best detector was the envelope (SK band): AUROC 0.94 [0.80; 1.00] on real
  damage, with 0.00 false alarms per measurement" (igual en `docs/README.es.md:101`). `src/rotorscope/cli.py:24` dice
  "env_sk (Paderborn-A: best detector, AUROC 0.94 with no false alarms; weak on Ottawa and IMS)".
- Qué sostiene `BENCHMARK.md:122`: es el **escenario A** (calibrado con otros rodamientos: modo entre máquinas, "no
  recomendado"), con **3 rodamientos sanos de test** y un FPR por medición de "0,00 [0,00; 0,00]", un IC bootstrap
  degenerado. Con la regla vigente (CLAUDE/PROTOCOL_v8), menos de 10 unidades es "potencia insuficiente"; con
  Clopper-Pearson sobre 3 unidades, 0/3 deja un límite superior ≈ 71 %. Esa misma fila detecta daño real en solo 0,61.
  En IMS, `env_sk` avisó 0,2 h antes o nada (`BENCHMARK.md`, tabla de antelación).
- La misma ayuda de la CLI dice "rms (IMS: warned on 4/4 …)". Ese 4/4 cuenta el aviso de 233,7 h en el ensayo 3, que
  **no se mantiene** hasta el fallo: la antelación mantenida es 0 en `results/s9/report.md`, filas RMS
  "3rd_test/B3: 0". También cuenta como aviso el caso declarado ambiguo (ensayo 1, rodamiento 4).
- Propuesta: reescribir la fila como "Paderborn (cross-machine scenario A, 3 healthy test bearings): env_sk had the
  best AUROC, 0.94 [0.80; 1.00]; false alarms 0/3 bearings → insufficient power". En la ayuda de la CLI, quitar "with
  no false alarms" y "4/4", o calificarlos.

**REL-4 · Alta · documentación / corrección científica — "0,22 falsas alarmas por 100 h" no es lo que vería un
usuario de la CLI.**
- Evidencia: `MODEL_CARD.md:49` dice "IMS (8 that do not fail): 0.22 false alarms per 100 h [0.05; 0.64] with the
  combined detector". Lo mismo en `src/rotorscope/cli.py:22-23`, `BENCHMARK_CARD.md:131` y `docs/benchmark.md:35`.
- Qué sostienen los resultados:
  - Ese número cuenta **eventos**: "Evento = ≥ 3 de 5 snapshots consecutivos con p < 0,05; refractario 6 h"
    (`BENCHMARK.md:198`, `results/s5/report.md:17`). Esa regla existe solo en `src/rotorscope/bench/s5.py` y `s9.py`.
    `diagnose` decide medición a medición, sin persistencia ni refractario (`src/rotorscope/api.py:461-462`).
  - Sin la regla, el FPR por snapshot es 0,3 % [0,0; 0,8] (`results/s5/report.md:64`). Mi cálculo, suponiendo
    independencia: con una medida cada 10 min (144 al día) salen ≈ 0,4 falsas alarmas al día por punto; con 50 puntos,
    unas 20 al día. Si los eventos se agrupan, serían menos episodios distintos.
  - La cifra depende mucho de la línea base: S9 da 1,32/100 h con 4 h de aprendizaje y 1,17/100 h con 8 h
    (`results/s9/report.md`, tabla IMS). Con otra línea base, el ensayo 3 da 22 eventos en 1263 h (`BENCHMARK.md:226`).
  - Solo cubre la fase [10 %, 50 %] de la vida, con 8 rodamientos.
- Propuesta: en MODEL_CARD, la ayuda de la CLI y BENCHMARK_CARD, añadir "with the S5 event rule (≥ 3 of 5 consecutive
  snapshots, 6 h refractory), which the CLI does not implement; per measurement: 0.3 % of snapshots". Implementar la
  regla es la petición REL-26.

**REL-5 · Alta · corrección científica — Sensor muerto, plano o con solo DC.** [probado]
- Evidencia: `src/rotorscope/io/files.py:73-75` solo rechaza NaN o infinitos. Una señal de ceros produce features NaN.
  `src/rotorscope/conformal.py:17` (`searchsorted`) les asigna `n_ge = 0`, es decir, el p-valor mínimo.
- Lo que probé (línea base sintética de 30 s a 1500 rpm):
  - Señal de ceros con `combo`: alarma, estado `unknown`, motivos `clipping` y `rpm_uncertain`. Con `env_sk` o
    `mahalanobis`: alarma. **Con `rms`: sin alarma, p = 1,0 ("healthy").**
  - Señal de solo DC: alarma con `combo`, estado `unknown`.
- Riesgo de planta: un cable cortado, un sensor despegado o un fallo de polarización ICP pasa como máquina sana con el
  detector que la propia CLI sugiere cuando hay poca línea base (`README.md:61-62`). Con el detector combinado, se
  presenta como "anomalía de máquina, no sé qué pieza", no como "fallo de canal". Esa distinción en System 1 o AMS es
  básica (estado "Not OK" del canal).
- Propuesta (corrección con test): en `read_signal` y en `diagnose`, rechazar con `RotorscopeError` las señales cuya
  desviación típica sea ≤ un umbral relativo a la de la línea base, o constantes. Documentar en `interpretacion.md` que
  el detector RMS es de una cola: una **caída** de nivel no alarma.

**REL-6 · Alta · documentación / corrección científica — Recolocar el sensor (colector portátil).**
- Evidencia: `README.md:9` y `docs/hipotesis.md:22-23` exigen "same sensor" y "little time apart", pero no hablan del
  **montaje**. Las bandas de envolvente candidatas van de 500 Hz a 0,9·fs/2 (`src/rotorscope/dsp.py:84-87`), justo la
  zona donde la resonancia de una base magnética o de una punta cambia de una medida a otra. En los cuatro bancos
  (`DATA.md`) el sensor está fijo durante el ensayo.
- No lo he podido comprobar con datos: el proyecto no tiene ningún banco con sensor recolocado. En la práctica de
  planta, la repetibilidad por encima de unos kHz con base magnética es mala, y eso rompe la intercambiabilidad sobre la
  que descansa el p-valor.
- Propuesta: añadir en `hipotesis.md` y MODEL_CARD que la garantía supone un sensor fijo y sin recolocar, y que con
  rutas de colector portátil no hay evidencia. Recomendar montaje por espárrago, o una línea base hecha con varias
  recolocaciones (sin validar).

**REL-7 · Media · corrección científica — La evidencia de pista interior (u otra) se anula por el tope de 1000 Hz.**
[probado]
- Evidencia: `src/rotorscope/api.py:58` fija `ID_F_MAX_ENV = 1000.0`, y `api.py:476-477` recorta el espectro de
  envolvente a ≤ 1000 Hz. `src/rotorscope/physics.py:180-181` devuelve `z = NaN` si la ventana cae fuera, y
  `physics.py:213` hace que **todo el score** sea NaN si alguna línea lo es. `n_usable` sigue siendo 3, así que no
  aparece ningún motivo de abstención específico.
- Prueba: rodamiento de 15 rodillos a 2980 rpm, BPFI = 451 Hz, con picos fuertes en 1× y 2× BPFI (z = 164 y 185). Como
  3× BPFI cae en 1353 Hz, `inner.score = NaN`, que se ordena como −∞.
- Riesgo: en rodamientos grandes de motores de 2 polos, la pista interior **nunca** puede ganar. Si otro defecto tiene
  un z espurio ≥ 25, la herramienta nombra la pieza equivocada.
- Propuesta (corrección; toca el protocolo, así que va en PROTOCOL_vN): o bien marcar como no utilizables
  (`usable=False`) las líneas fuera del rango y calcular el score con las demás, o bien abstenerse con el motivo
  `fs_insufficient` cuando 3,3 × la mayor frecuencia de defecto supere `ID_F_MAX_ENV`. Añadir el test.

**REL-8 · Media · corrección científica / documentación — El tacómetro no manda, y en motores de 2 polos el estimador
se engancha a la red.** [probado]
- Evidencia: `src/rotorscope/cli.py:29` dice "--rpm Measured shaft speed in rpm (tachometer)". En cambio,
  `src/rotorscope/api.py:437-443,489` estima f̂ de la vibración en ±5 % **también cuando hay `--rpm`**, y la
  identificación usa f̂. `src/rotorscope/speed.py:302-314` toma el máximo del espectro en esa ventana. Solo
  `docs/concepto.md:52` lo dice ("estimated near the one you give").
- Prueba: motor de 2 polos a 2970 rpm (49,5 Hz) con 50 Hz de red en la señal: f̂ = 49,98 Hz, σ_f = 0,0014 Hz, sin
  marca de borde. Es decir, un error de ~1 % con una incertidumbre declarada mínima, así que `rpm_uncertain` no salta.
  En redes de 60 Hz con motores a 3550 rpm pasa lo mismo.
- Propuesta: documentar en la ayuda de `--rpm` que la velocidad se re-estima de la señal. Corrección: si hay tacómetro y
  |f̂ − rpm/60| supera la tolerancia del tacómetro, abstenerse (`rpm_uncertain`). La exclusión de la frecuencia de red
  es una función (REL-32).

**REL-9 · Media · documentación — La detección 15/15 en Ottawa no es simétrica con su FPR.**
- Evidencia: `README.md:99` dice "detects the 'faulty' state in 15/15 bearings (Mahalanobis and RMS)", y
  `MODEL_CARD.md:50` lo mismo.
- Qué hay detrás: el sano de test es [7, 10) s de la misma grabación de calibración. Los "en desarrollo" y "fallo" son
  **otras grabaciones** elegidas entre ~50 ficheros (`DATA.md:74`). Además, el rodamiento 7 pasa de 1880 a 2190 rpm en
  "fallo" (+16 %), y los 16, 17 y 20 también cambian de velocidad (`DATA.md:86-87` y la tabla de rpm). Cualquier
  diferencia entre grabaciones cuenta como "detección".
- Propuesta: añadir esta nota en MODEL_CARD y README. Lo ideal sería dar la detección excluyendo los rodamientos con un
  cambio de velocidad > 5 % (los que la API marcaría `speed_outside`), sin reevaluar: se calcula desde `results/` con el
  `--replot` o el script de BENCHMARK, sin tocar el test.

**REL-10 · Media · documentación — Las cifras de identificación no corresponden al código distribuido.**
- Evidencia: `README.md:102` dice "answers in 0.33 [0.13; 0.53] of faults, correct in 0.60 [0.00; 0.91]". Es la
  política S2 de PROTOCOL_v2 (`BENCHMARK.md:74`). El código usa la regla C1 revisada (`overlap_rule="any"` y
  tolerancia física, `src/rotorscope/api.py:488`), con la que Ottawa da cobertura 0,30 y precisión 0,67 con velocidad
  conocida (`BENCHMARK.md:296`), que es lo que cita `MODEL_CARD.md:53`. La figura riesgo-cobertura (`README.md:104`)
  también es de S2.
- `MODEL_CARD.md:53-54` dice "conditional precision of 0.67 (Ottawa) and 1.00 (Paderborn), with very wide intervals".
  Pero el IC de Paderborn es "1,00 [1,00; 1,00]" (`BENCHMARK.md:300`): **degenerado**, no ancho. Con una cobertura de
  0,09, son muy pocas respuestas.
- Propuesta: usar en el README las cifras de S7 con velocidad conocida (la política que se distribuye). Dar recuentos
  k/n y Clopper-Pearson cuando el bootstrap salga degenerado, como manda la propia regla del proyecto.

**REL-11 · Media · documentación — "≤ α" frente a "cumple ≤ 2α".**
- Evidencia: `README.md:41` dice "false alarms ≤ α". `README.md:79-80` dice que "meets" exige "CI upper bound ≤ 2α".
- Un jefe de mantenimiento leerá "cumple" como "≤ 5 %", cuando la regla admite hasta 10 %. La fila
  `README.md:88` ("0.05 [0.00; 0.10] | meets") tiene un valor puntual igual a α y un límite superior igual a 2α.
- Propuesta: en la cabecera de la tabla, escribir "meets = upper CI bound ≤ 2α (10 % at α = 5 %)".

**REL-12 · Media · documentación — Alcance de "maquinaria rotativa".**
- Evidencia: `docs/index.md:3` dice "Open-source engine to diagnose rotating machinery (bearings, shafts) from
  vibration". `README.md:1` (alt del banner) dice "Rotating-machinery diagnostics".
- No hay nada para los ejes: ni desequilibrio, ni desalineación, ni eje doblado, ni holguras. Los defectos son solo
  pista exterior e interior, bola y jaula (`src/rotorscope/identify.py`, `physics.py:111`). Tampoco hay nada para
  cojinetes de fricción ni engranajes.
- Propuesta: "rolling-element bearing anomaly detection and defect identification"; quitar "shafts".

**REL-13 · Media · documentación — Rango validado de fs y velocidad.**
- Evidencia: `MODEL_CARD.md:9` dice "fs ≥ 2 kHz", y `src/rotorscope/api.py:137-139` lo hace cumplir. Con fs = 2 kHz las
  bandas de envolvente quedan en 500–900 Hz, inútiles para demodular rodamientos.
- Lo validado es fs de 12 a 64 kHz (CWRU 12/48, IMS 20, Ottawa 42, Paderborn 64; `DATA.md`) y velocidades de 900 a
  2190 rpm. Ninguna página documenta el rango de velocidad. La ventana de 0,1 s es menor que una vuelta por debajo de
  600 rpm. La feature de armónicos usa una tolerancia fija de ±5 Hz y empieza en 10 Hz (`src/rotorscope/features.py:
  146,210-214`), así que pierde sentido a baja velocidad.
- Propuesta: en MODEL_CARD, "validated: fs 12–64 kHz, 900–2190 rpm, constant speed".

**REL-14 · Media · corrección (errores) — Traceback a baja velocidad.** [probado]
- Evidencia: con `rpm = 60`, `Baseline.fit` lanza `ValueError: Input X contains infinity…` de sklearn. La causa es
  `features.py:210`: la banda [10 Hz, 5,5·f_eje] queda vacía y da 0/0. Como `cli.py:116-118,191-193` solo captura
  `RotorscopeError`, el usuario ve un traceback. El umbral está en ≈ 110 rpm.
- Propuesta: validar la velocidad en `Baseline.fit` y en `diagnose` (por ejemplo, 5,5·rpm/60 > 10 Hz) con un mensaje
  accionable, más un test y su entrada en ISSUES.

**REL-15 · Media · usabilidad — Unidades y sensibilidad.** [probado]
- Evidencia: ni la línea base ni el diagnóstico guardan la unidad, la sensibilidad o el sensor (`src/rotorscope/
  api.py:147-167`). La medida sana ×9,81 (de g a m/s²) da alarma y estado `unknown`; ×0,1 también. Ningún aviso habla
  de un cambio de escala. En toda la documentación solo aparece "same sensor" (`README.md:9`).
- Propuesta: documentar ya en README y en `examples/02_new_machine/README.md` que la línea base y la medida deben estar
  en la misma unidad y con la misma sensibilidad, y que un cambio de ganancia sale como alarma. Los campos nuevos son
  la petición REL-23.

**REL-16 · Media · usabilidad — CSV con coma decimal.** [probado con pandas]
- Evidencia: `src/rotorscope/io/files.py:37-43` usa `pd.read_csv(path, header=None)` con el separador por defecto
  ",". Las líneas "0,123 / 0,456 / -0,789" se leen como dos columnas `int64`: [0, 123], [0, 456], [0, 789]. **El signo
  se pierde.** La CLI pide `--channel`, y cualquiera que se elija es basura. Es el formato que exportan por defecto
  muchos colectores y Excel en configuración regional española, alemana o francesa. El caso "0,1;0,2" acaba en un error
  genérico de "columnas no numéricas".
- Propuesta (corrección): si todas las columnas son enteras y hay exactamente dos, o si aparece ";", lanzar
  `RotorscopeError` con una pista sobre la coma decimal. Un `--decimal` sería una función.

**REL-17 · Media · usabilidad — .mat con varias variables.**
- Evidencia: `src/rotorscope/io/files.py:31-35` hace `max(numeric.values(), key=size)`. En ficheros con DE y FE del
  mismo tamaño (el estilo de CWRU) se queda con la primera, en silencio. Una variable de tiempo o un vector de rpm más
  largo ganaría. No se informa de qué variable se usó.
- Propuesta (corrección): si hay más de un candidato, lanzar `RotorscopeError` con la lista de variables, o al menos
  registrar la elegida en `diagnosis.json`.

**REL-18 · Media · usabilidad — Duración mínima y fs fija.**
- Evidencia: `src/rotorscope/api.py:57,434-435` exige ≥ 1 s por medición. Una forma de onda típica de ruta (16384
  muestras a 25,6 kHz = 0,64 s) se rechaza. `api.py:295-298` exige la misma fs que la línea base, sin remuestrear. El
  README no menciona el mínimo de 1 s.
- Propuesta: documentar ambos requisitos en README y en `examples/02_new_machine/README.md`. El remuestreo sería una
  función.

**REL-19 · Media · corrección científica — Saturación.** [probado]
- Evidencia: `src/rotorscope/identify.py:33-36,65-66`: el clipping solo añade el motivo de abstención. La detección
  sigue y emite la alarma (señal sana recortada a ±0,25: alarma, `unknown`, `clipping`). Además, el criterio de
  "muestras exactamente iguales al máximo" no detectará la saturación del acondicionador ICP, que suele ser blanda (no lo
  he probado con datos reales).
- Propuesta: con `clipped=True`, marcar la validez como no verificable y explicarlo en el informe ("canal saturado").
  Encaja como corrección, porque no añade campos.

**REL-20 · Baja · documentación / corrección científica — Terminología BSF.**
- Evidencia: `docs/concepto.md:53-54` dice "the frequencies at which each part would strike … ball (BSF)". Un defecto
  de bola golpea ambas pistas por cada vuelta de la bola: la línea característica es **2×BSF**, normalmente con bandas
  laterales a ±FTF. `src/rotorscope/physics.py:112,203` promedia los z de 1×, 2× y 3× BSF, y 1×BSF suele ser débil, así
  que el promedio se diluye.
- Propuesta: corregir el texto de la documentación. Revisar en un PROTOCOL_vN si el score de bola debe usar 2×BSF.

**REL-21 · Baja · documentación — `verified` autodeclarado.**
- Evidencia: `src/rotorscope/cli.py:147-150`: `verified = d.verified and bool(source)`. Basta escribir
  `"source": "x"`.
- Propuesta: decir en la documentación que la verificación es responsabilidad del usuario, y mostrar el `source` en el
  informe junto al defecto nombrado.

**REL-22 · Baja · usabilidad — Cálculo inútil en `diagnose`.**
- Evidencia: `src/rotorscope/features.py:215` remuestrea a 12 kHz y calcula las 9 features del XGBoost de referencia
  en cada diagnóstico, y nadie las usa fuera del benchmark. También aplica `hilbert` a la señal completa en 9 bandas
  (`features.py:200-204`).
- No he medido el tiempo ni la memoria con ficheros largos (por ejemplo, 10 min a 51,2 kHz).
- Propuesta: medirlo. Si molesta, separar las features del benchmark.

### Detalle — B. Lo que falta para un piloto (peticiones de función)

Ninguna de estas es un error; con la congelación de funciones van a ROADMAP o ISSUES.

- **REL-23 · Alta — Cadena de medida.** Campos `unit` (g, m/s², mm/s, µm), `sensitivity`, `sensor_type` y
  `sensor_id`/`mounting` en la línea base, con rechazo si no coinciden. Integración a velocidad, filtro paso alto
  configurable (rampa de baja frecuencia, deriva térmica del ICP) y tensión de polarización del ICP si el colector la
  da.
- **REL-24 · Alta — Velocidad.** Canal de tacómetro o keyphasor (pulsos), no un escalar. Seguimiento de órdenes y
  remuestreo angular para máquinas con variador. Arranques y paradas. Línea base por estado de operación (bins de
  velocidad y carga) y selección automática del bin. Hoy la validez es un ±5 % del rango (`api.py:288-316`).
- **REL-25 · Alta — Severidad.** Velocidad RMS 10–1000 Hz (o 2–1000 Hz) con zonas A–D de ISO 20816-1/-3 según el grupo
  de máquina y la cimentación. Overall de aceleración y envolvente (gE) con tendencia. El p-valor satura y no ordena la
  severidad (`MODEL_CARD.md:79`), así que hace falta una magnitud física.
- **REL-26 · Alta — Gestión de alarmas.** La regla de persistencia de S5 (3 de 5 y refractario) en la API. Niveles
  alerta y peligro, enclavamiento, reconocimiento, supresión temporal y banda muerta (ISA-18.2/IEC 62682). Estado de
  canal "no OK" (sensor muerto, saturado, sin polarización): ver REL-5 y REL-19.
- **REL-27 · Alta — Tendencias e historial.** Guardar cada diagnóstico con marca de tiempo y activo, ver la tendencia
  del p-valor y de los niveles físicos, y comparar con la última medida. Política de línea base: caducidad, recalibrar
  tras un mantenimiento o un cambio de rodamiento, y líneas base estacionales.
- **REL-28 · Media — Integración.** Cliente OPC UA, lectura de historiadores (PI/AF y similares), UFF58/UNV (el
  estándar de intercambio de colectores), TDMS, MAT v7.3/HDF5, CSV con columna de tiempo y cabecera de metadatos.
  Procesamiento por lotes de una ruta completa.
- **REL-29 · Media — Varios puntos de medida.** Activo con puntos DE/NDE y direcciones H/V/A, fusión de la evidencia
  entre puntos (el mismo BPFO en DE-H y DE-V refuerza el diagnóstico) y jerarquía planta → área → activo → punto.
- **REL-30 · Media — Informe para el planificador.** Prioridad, acción recomendada (inspeccionar, lubricar, planificar
  el cambio), ventana de intervención, historial del punto, exportación de un aviso al CMMS (por ejemplo, una
  notificación de SAP PM) y un resumen de ruta. Hoy el HTML es por medición, sin acción ni prioridad
  (`src/rotorscope/report.py:453-500`).
- **REL-31 · Media — Cobertura de la cinemática.** Catálogo de rodamientos con fuente (hoy hay 5 geometrías,
  `cli.py:125-130`). Ángulo de contacto y número de hileras para rodamientos de contacto angular, de rodillos cónicos y
  de rodillos a rótula. Frecuencias de engrane, de correas y de paso de álabe. Reglas para desequilibrio (1×),
  desalineación (2×, axial) y holguras.
- **REL-32 · Media — Estimador de velocidad.** Excluir la frecuencia de red (50/60 Hz y sus armónicos) y la del
  variador, igual que hace `--exclude-band` con la envolvente (ver REL-8).

## Lo que está bien

- **Honestidad metodológica poco común:** protocolo guardado antes del test, re-evaluaciones marcadas como "no
  independiente", veredictos por unidad (rodamiento) y no por ventana, y una lista explícita de "qué NO demuestra"
  (`BENCHMARK.md`, sección final). La FAQ (`docs/faq.md:7`) responde con claridad "as a validated protection system,
  no".
- **Abstención con motivo:** preferir "no sé" a nombrar una pieza sin evidencia es exactamente lo que quiero de una
  herramienta automática. Los códigos (`shaft_harmonic_overlap`, `rpm_missing`, `geometry_unverified`…) son útiles para
  un analista.
- **Rechaza lo que no sabe hacer:** la API rechaza una fs distinta (`api.py:295-298`), da errores accionables cuando la
  línea base es corta (`api.py:89-100`), nunca cambia de detector por su cuenta y avisa del modo entre máquinas.
- **Política de geometrías con fuente:** nada de BPFO inventados. La auditoría de la geometría FAFNIR (`DATA.md`) es
  más rigurosa que la de muchos informes comerciales.
- **Combinación de Rüger** para el p-valor de la medición: es válida con dependencia entre ventanas. Es una elección
  conservadora y correcta.
- **Modo entre máquinas declarado como fallido** (Paderborn: 98 % de falsas alarmas), en lugar de esconderlo. Es el
  error más común en productos de "IA para mantenimiento".
- **Reproducibilidad:** `results/` con configuración y hash, y BENCHMARK generado por un script.
