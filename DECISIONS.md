# DECISIONS — Rotorscope

Registro de decisiones con fecha y motivo. Los hashes de los protocolos congelados se anotan aquí.

## Hashes de protocolos congelados

| Fecha | Protocolo | Commit | Notas |
|---|---|---|---|
| 2026-11-18 | PROTOCOL v1 (S1) | `62db617051ea67c112c996ca2c8880a8f307e4ef` | antes de evaluar S1 en Ottawa |
| 2026-11-18 | PROTOCOL_v2 (S2) | `76eba64247781d6ceab1cd8a00cf673e92fe8808` | antes de evaluar S2 en Ottawa |
| 2026-11-18 | PROTOCOL_v3 (S3) | `89f5e0a9be8d5a8b3e5456180bbc4134af16db59` | antes de evaluar S3 en Ottawa |
| 2026-11-19 | PROTOCOL_v4 (S4) | `7a93167d53d3234f5e0881a7c87f86a9875f9747` | antes de evaluar S4 en Paderborn (blob de PROTOCOL.md `bc9e7aa`) |
| 2026-11-19 | PROTOCOL_v5 | `226f746b47c0d60d352faa89ce4d72cde2519055` | redactado tras S4; sin evaluar |
| 2026-11-19 | PROTOCOL.md §S5 (IMS, configuración v5) | `0f738a5dab91b9821919de2e6cc7ef720753cc25` | antes de evaluar S5 en IMS (blob de PROTOCOL.md `93ec5de`) |
| 2026-11-19 | PROTOCOL_v5, adenda (antelación con aviso mantenido; cita de Rüger) | `6c71c14f00b3b566ea5644f0e572cb9a344f74ce` | para los pasos siguientes; no se aplica a S5 (blob de PROTOCOL.md `828d78d`) |
| 2026-11-19 | PROTOCOL.md §S4_v5 (anexo Paderborn con v5, no independiente) | `64a28e12ede0284cf755f8009482a02b0fd1ea80` | antes de ejecutar el anexo (blob de PROTOCOL.md `98588bd`) |
| 2026-11-19 | PROTOCOL_v6 (retira el estimador de varios armónicos de v5 c; regla de validez de falsas alarmas) | `1ba99d6d041d86769c314385dfb807e094e21dbe` | antes de evaluar nada con estas reglas (blob de PROTOCOL.md `7239dee`) |
| 2026-11-20 | PROTOCOL.md §S7 (velocidad estimada a partir de la nominal) | `47dd807536e621aa5c8010d64717e704b4ca29a3` | antes de ejecutar S7 (blob de PROTOCOL.md `e07e0ec`) |
| 2026-11-24 | PROTOCOL_v6, adenda POST-HOC (regla del 10 % exterior; efecto descriptivo sobre S7; diagnóstico de Ottawa) | `93293f83880faaeeb91e1de2b3ec4480927ecc5e` | declarada tras ver S7; antes de ejecutar s7_posthoc y s7_diag (blob de PROTOCOL.md `64314a0`) |
| 2026-11-24 | PROTOCOL_DRONES.md (unidad = vuelo/experimento; línea base por vehículo; regla 10; sin mezclar segmentos de una unidad) | `0642031ae7ab10883e7295f6f0d7d56435135952` | antes de evaluar nada con drones (blob `69bd32b`) |
| 2026-11-24 | PROTOCOL_v7 (exclusión Ottawa "referencia dudosa" en identificación) y §S9 (datos sanos para una máquina nueva) | `bfab509ffab644034d9ccf103d820c15c76e0789` | antes de ejecutar S9 y de cualquier evaluación nueva (blob de PROTOCOL.md `485b76a`) |
| 2026-11-24 | PROTOCOL_v8 (veredicto de falsas alarmas en 4 niveles con IC por unidad y Clopper-Pearson; detector reducido sugerido; ejemplos) | `3625821b1cbea319e33bd09742cd4ea04e633a6b` | antes de usar la regla nueva; no retroactivo (blob de PROTOCOL.md `50b47f7`) |
| 2026-11-24 | PROTOCOL_v8, adenda (nivel "no cumple (sin significación)"; lo público usa la regla vigente) | `38fdc3ed5f3141bdcbc8b1e1be9448d90964cd71` | antes de usarla; no retroactiva (blob de PROTOCOL.md `738663b`) |
| 2026-12-01 | PROTOCOL_v9 (IC por unidad de las falsas alarmas: Chernoff–Hoeffding KL; simulación de cobertura con criterio) | `ef83d8271bb1454ba4d2873ada12dfabbe99fb6d` | antes de recalcular nada; recálculo desde `results/` sin `bench.final`; no retroactivo (blob de PROTOCOL.md `9a42ff1`) |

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


### 2026-11-18 · Paso 4 (decisiones de Julián tras el GO de S3; PROTOCOL_v4, antes de evaluar Paderborn)

- **0. CI en el cierre de sesión.** CLAUDE.md, punto 1: tras el push, `gh run list --limit 3` y reportar su estado; si
  falla, arreglarlo antes de marcar COMPLETADO. Comprobado al empezar el paso: los 3 últimos runs (hasta `209a446`)
  en verde.
- **1. Escenario I: no se cambia α.** El combinado de Bonferroni requiere **n_cal ≥ 2/α − 1 ventanas sanas de
  calibración (39 para α = 0,05)**. En Ottawa-I hay 20 (2 s de calibración con ventanas de 0,1 s): inalcanzable por el
  diseño del dataset, no por el método. Documentado en BENCHMARK.md (`scripts/make_benchmark.py`) y en PROTOCOL_v4.
  En S4 el reparto de sanos se eligió para cumplirlo: 2 rodamientos de calibración = 40 mediciones (p mínima del
  combinado por medición 2/41 = 0,049).
- **2. Severidad sobre scores continuos** (RMS relativo bruto y Mahalanobis bruto): τ_b de Kendall entre el nivel de
  extensión del daño y la mediana del score por rodamiento (PROTOCOL_v4 §S4). Pre-registrada, descriptiva.
- **3. Regla C1 revisada** (PROTOCOL_v4): f_eje estimada del espectro con σ_f por bootstrap de segmentos
  (`rotorscope/speed.py`); tolerancia física tol_k = max(2·Δf_bin, 3·k·σ_f); regla principal "any" con esa tolerancia
  y "any" con el 2 % fijo por transparencia. **Motivada por los resultados de Ottawa (S2/S3); Paderborn es su primera
  prueba independiente.** Validación del estimador en CWRU (desarrollo): error absoluto mediano 0,010 Hz, máximo
  0,16 Hz, |error| ≤ 3σ_f en el 95 % (`results/dev/s4_calibration.json`). En Ottawa se valida dentro de
  `bench.final --step s4` (solo se reporta). z_min = 25 y m_min = 5 con las dos reglas, recalibrados solo con CWRU.
- **4. Persistencia.** `results/<paso>/per_window.parquet` (zstd) para lo que es por ventana; metrics.json con
  agregados y resultados por unidad. **Migración de S3 sin reevaluar** (`scripts/migrate_s3_parquet.py`): 25 200
  ventanas → parquet de 158 kB; metrics.json de 1,8 MB a 763 kB; metrics.json nuevo + parquet reproducen exactamente
  el original, y los agregados por unidad (medianas, p mínima observada, ventanas bajo cada α, alarma ≥ 3 de 30,
  AUROC sobre p) coinciden. **Hallazgo preexistente en S3**: los scores por ventana se habían guardado redondeados a 6
  decimales y, en el XGBoost source-only (scores ≈ 0), eso crea empates: 18 AUROC por unidad guardados (calculados
  antes de redondear) no se reproducen desde los scores guardados (diferencia máxima 0,014). No cambia ningún número
  publicado; el parquet de pasos nuevos guarda float64 sin redondear.
- **Datos de Paderborn**: no requieren registro (servidor oficial de la universidad); descargados con permiso de
  Julián (`scripts/get_paderborn.py`, SHA-256 registrados). **Licencia CC BY-NC 4.0** (uso académico no comercial con
  cita): Rotorscope no redistribuye los datos.
- **Auditoría antes de evaluar** (`scripts/audit_paderborn.py`, solo metadatos y hojas de datos; nunca la vibración):
  2560 ficheros; `N15_M01_F10_KA08_2.mat` ilegible → excluido; mediciones de 39–46 ventanas; par registrado ≠ nominal
  (no se usa). **Las hojas de datos dan dos geometrías**: 29,05 mm de diámetro primitivo (IBU, MTK) y 28,55 mm (FAG:
  KA04, KA15, KB24, KB27, KI16, KI21) → geometría por rodamiento. Consecuencia calculada solo con la geometría y
  escrita en el protocolo antes de evaluar: en los FAG la BSF (1,997·f_eje) cae sobre 2·f_eje incluso con la
  tolerancia física → esos 6 rodamientos se abstendrán siempre con "any" (cobertura máxima del análisis principal
  7/11); con el 2 % fijo se abstiene todo.
- **Reparto de sanos de S4** (fijado antes de evaluar): línea base K001, calibración K002 y K003, test K004–K006.
- **Escenario C**: "intra-medición" no es viable (40 ventanas por medición; los dañados no tienen tramo sano) →
  bloques temporales de mediciones consecutivas del mismo rodamiento (1–10 / 11–15 / 16–20), solo validez. Declarado
  como desviación en PROTOCOL_v4.
- **Prueba del código antes de congelar**: `s4.run_final` se ejecutó de punta a punta con mediciones SINTÉTICAS (no
  Paderborn). Reveló que, con un único conjunto de calibración, el FPR por ventana condicionado a esa calibración varía
  ±0,013 alrededor de 0,047 aunque los datos sean intercambiables (simulación con 30 semillas); el IC jerárquico no
  incluye esa variabilidad. Se mantiene la regla de violación de S1–S3 y se declara la limitación en el protocolo.
- **Primera ejecución de `bench.final --step s4` abortada** por un error de recursos ANTES de evaluar nada: al
  procesar las mediciones en paralelo (11 procesos × 12 hilos de OpenBLAS) OpenBLAS se quedó sin memoria y el proceso
  se paró a mano. No se escribió `results/s4/` ni se calculó ninguna métrica. Corrección: un hilo de BLAS por proceso
  y como máximo 6 procesos (`s4.load_all`). PROTOCOL.md no cambia. Se vuelve a ejecutar una vez.

### 2026-11-19 · Tras el REVISAR de S4 (decisiones de Julián; PROTOCOL_v5 redactado, sin evaluar)

- **Cierre del Paso 4 completado sin reevaluar `results/s4`**: CI del último commit (`c99353e`) en verde; figuras
  candidatas `s4_validity_ABC.png` y `s4_detection_A.png`; notas de Obsidian.
- **Cambio de mensaje del producto.** Modo PRINCIPAL = línea base de la propia máquina (Ottawa-I, Paderborn-C),
  validado en los dos bancos. Modo entre máquinas (Ottawa-II, Paderborn-A/B) = **no validado, experimental, no
  recomendado**: funcionó en Ottawa-II y falló en Paderborn-A/B; la API avisará si la línea base no es de la misma
  máquina y condición. El valor de Rotorscope es calibrar cualquier detector frente a la historia sana de la máquina,
  avisar fuera de validez y abstenerse; no un detector superior. En Paderborn el mejor detector fue la envolvente con
  banda por curtosis espectral. Escrito en BENCHMARK.md ("Modos de uso", generado desde `results/`).
- **Licencias**: Paderborn CC BY-NC 4.0 (no comercial), Ottawa CC BY 4.0; implicaciones en DATA.md §4 y README.
- **PROTOCOL_v5** (redactado y guardado; nada evaluado): (a) variante leave-one-healthy-bearing-out en Paderborn-A;
  (b) exclusión de bandas de interferencia eléctrica (por defecto en Paderborn 16 kHz ± 1 kHz), motivada por S4 y
  por tanto no independiente en Paderborn; (c) velocidad medida de Paderborn (canal `speed`, comprobado en la
  estructura) y, si falta, estimación con los armónicos 1×–5×; (d) combinado de 3 detectores (RMS, Mahalanobis,
  env_sk) con p mínima 3/(n+1).

### 2026-11-19 · Paso 5 (IMS; decisiones de Julián; sección S5 de PROTOCOL.md, antes de evaluar)

- **Configuración de detección = PROTOCOL_v5**: combinado de 3 detectores (RMS, Mahalanobis, env_sk; p mínima
  3/(n+1)) y exclusión configurable de bandas de interferencia (`features.allowed_bands`, `interference_bands`). En IMS
  el Readme no documenta inversor ni interferencia → **no se excluye ninguna banda**. IMS es la primera prueba
  independiente de esas novedades.
- **Definiciones de Julián** escritas como §S5 de PROTOCOL.md (no hace falta un v6: no cambian ninguna regla de v5).
  Añadidas por mí, declaradas antes de evaluar: (1) **p-valor del snapshot** = min(1, 2·p₍₅₎) de sus 10 ventanas
  (mezcla por cuantiles, válida con cualquier dependencia; la calibración sigue siendo por ventana como pidió Julián;
  la alternativa por medianas de snapshot dejaba el ensayo 2 con p mínima 0,06 > α); (2) por esa mezcla, segunda
  comprobación n_cal ≥ 120 además de ≥ 59; (3) **exposición de las falsas alarmas = horas de funcionamiento** (los
  huecos > 30 min son paradas del banco; el ensayo 1 estuvo parado 486 de sus 828 h); horas de reloj como secundaria;
  (4) "consecutivos" = consecutivos en la lista de ficheros; (5) canal del ensayo 1 = el primero de cada par.
- **Ensayo 3: discrepancia con el Readme** (auditoría de estructura): el archivo trae 6324 ficheros hasta el
  2004-04-18; el Readme, 4448 hasta el 2004-04-04 19:01:57, que son exactamente los primeros. Principal = rango
  documentado; sensibilidad = 6324 ficheros. Decidido sin cargar la vibración.
- **Sin regla GO/NO-GO** en S5 (descriptivo): 4 rodamientos que fallan en 3 ensayos.
- **Prueba del código antes de congelar**: `s5.run_final` de punta a punta con snapshots SINTÉTICOS (no IMS). Mostró
  que con n_cal = 100 ventanas el combinado no puede alarmar por snapshot (p mínima 0,059): de ahí la comprobación (2).

### 2026-11-19 · Paso 6 (API, CLI e informe HTML; condiciones de Julián)

- **Detección de la API = configuración de PROTOCOL_v5 tal como se evaluó en IMS** (sin umbrales nuevos):
  - ventanas de 0,1 s; la línea base se parte en bloques contiguos (la primera mitad ajusta, la segunda calibra);
  - p-valor por ventana de cada detector; combinado = Bonferroni de 3;
  - **p de la medición = min(1, 2·p₍⌈K/2⌉₎)** de sus K ventanas (la misma mezcla por cuantiles que el p del
    snapshot de S5, generalizada a K ventanas); alarma si p < α.
  - Detectores: `combo` (por defecto), `rms`, `mahalanobis`, `env_sk`.
  - La identificación usa la política del Paso 4 (C1 revisada, f̂ y σ_f de la señal, z_min 25 y m_min 5 fijados con
    CWRU), con la banda de máxima SK de la propia medición, igual que en S4.
- **n_cal mínimo** = ⌊2·k/α⌋ (k = detectores combinados): combo 120 y uno solo 40 con α = 5 %. Si no se llega, error con
  el mínimo y alternativas. Si n_cal < 2× el mínimo, aviso `low_calibration`. Este último umbral es una regla de
  presentación mía, no evaluada; no cambia la alarma.
- **Validez** (definición de Julián en PROGRESS.md):
  - fs distinta = error;
  - otra máquina (asset_id), o velocidad o carga fuera del rango de la línea base ± 5 % → `not_validated` + aviso
    "modo entre máquinas: no validado";
  - sin asset_id o sin velocidad → "validez no verificable".
  - Añadido por mí: la carga solo se compara si se conoce en las dos. Si falta, queda una nota y no bloquea, porque
    Julián dijo "y carga, si se conoce".
- **Sin jinja2**: el HTML se genera con la biblioteca estándar (`html.escape`) y las figuras van embebidas en base64.
  Es una dependencia menos y el resultado es el mismo informe autocontenido.
- **mypy --strict** en `src/` (se corrigieron 9 avisos antiguos sin cambiar la lógica) y **cobertura ≥ 85 % del núcleo**
  (`[tool.coverage]` en pyproject: fuera quedan los bancos, viz y los cargadores de cada dataset). Las dos van en la CI.
- **Quickstart con Ottawa** (datos que fueron de test): ya no hay ninguna evaluación pendiente en Ottawa (S1–S3 cerrados),
  así que usar dos de sus ficheros como demostración no contamina nada y no produce métricas. Se probaron los 3
  detectores simples en `I_1_2`:
  - RMS: alarma, p 3,9 %;
  - Mahalanobis: sin alarma, p 7,8 %, aunque el 100 % de sus ventanas están por debajo del 5 %;
  - env_sk: sin alarma, p 35 %.
  El ejemplo usa RMS y lo dice en `examples/quickstart.md`.

### 2026-11-19 · Decisiones de Julián sobre los Pasos 5 y 6 (sesión del Paso 7)

- **Paso 6, aceptado:**
  - (a) p de la medición completa = 2 × el p-valor de ventana central. Es la **combinación de Rüger** (Rüger, B.
    1978, *Metrika* 25: 171–178) con r = n/2, válida bajo dependencia arbitraria.
  - (b) La carga solo se compara si se conoce en las dos.
  - (c) Aviso de "pocas ventanas" por debajo del doble del mínimo.
- **Paso 5, aceptado:**
  - las tres definiciones de S5: (1) p del snapshot = combinación de Rüger n/r·p₍ᵣ₎ con n = 10 y r = 5; (2)
    exposición en horas de funcionamiento; (3) canal 1 de cada par en el ensayo 1.
  - El aviso a ~600 h del rodillo del ensayo 1 se reporta como **"ambiguo"** en BENCHMARK.md, con las dos lecturas y
    sin elegir. Cambio de presentación en `scripts/make_benchmark.py`; `results/s5` no se toca.
  - La discrepancia del ensayo 3 de IMS (Readme 4448 ficheros, archivo 6324) queda documentada en DATA.md §5. No se
    contacta con NASA.
- **Adenda de PROTOCOL_v5** (para el futuro, no se aplica a S5): un aviso cuenta para la antelación solo si se
  mantiene hasta el fallo, es decir, si los eventos no dejan un hueco > 24 h hasta el final. Hash en la tabla de abajo.

### 2026-11-19 · Paso 7: velocidad sin tacómetro — **BLOQUEADO** (estimación sin referencia)

- **Dos intentos honestos fallan en CWRU (desarrollo)**. Script: `scripts/dev_s7_blind_speed.py`; resultados:
  `results/dev/s7_blind_speed.json`; 38 grabaciones con velocidad en el fichero.
  1. Estimador de varios armónicos de PROTOCOL_v5 c (Σ log P(k·f), k = 1..5) buscando en 5–100 Hz sin referencia:
     error mediano 56,7 Hz, con error grueso (> 5 %) en las 38. Elige un múltiplo de la velocidad (≈ 3×): un peine
     en 3f también cae sobre armónicos reales.
  2. Espectro blanqueado (log P menos su mediana móvil de 4 Hz) y peine con todos los armónicos hasta 500 Hz, con
     umbral por diente τ ∈ {0; 0,5; 1}: error mediano 23,3 / 17,4 / 57,5 Hz, con 38 / 29 / 38 errores gruesos. Elige
     subarmónicos o múltiplos.
  Por la regla 8 se para aquí. **No se congela §S7 ni se ejecuta `bench.final` con un estimador que falla en
  desarrollo.**
- **Con referencia nominal ± 5 %** (dato de placa):
  - el estimador de un pico de PROTOCOL_v4 (el que ya usa la API cuando se da `--rpm`) tiene en CWRU un error mediano
    de 0,008 Hz (p90 0,037; máximo 0,16);
  - el de varios armónicos de v5 c es peor: 0,19 Hz, y su σ_f subestima el error (solo el 39 % queda dentro de ±3σ_f).
  Es decir, **el estimador de v5 c no pasa su validación en CWRU**. v5 c decía que se validaría antes en CWRU.
- **Lo que sí entra en `main`:**
  - la regla **`rpm_uncertain`** (`physics.rpm_uncertain`, `identify(..., rpm_uncertain=)`), aplicada en la API
    siempre que hay identificación;
  - la definición: la banda de una línea en h·f_eje es h·f̂ ± max(2·Δf_bin, 3·h·σ_f), que es la tolerancia física de
    v4. Hay abstención si se solapan las bandas de dos defectos distintos, o de un defecto y un armónico del eje 1..10,
    y ese solape aparece **por** la incertidumbre: con σ_f = 0 no se solaparían. Las coincidencias geométricas siguen
    siendo `shaft_harmonic_overlap`. También hay abstención con σ_f no finito o con f̂ en el borde de su ventana.
  - Con `rpm=None` la API sigue como en el Paso 6: no hay identificación y el motivo es `rpm_missing`. No se muestra
    ninguna velocidad estimada, porque sería engañosa.
- **Borrador** (sin evaluar) en la rama `paso7-borrador`, archivada el 2026-12-01 como la etiqueta anotada
  `archive/paso7-blind-speed` (commit `64d69b4`; la rama se borró): estimador a ciegas, API con `rpm=None` y módulo S7 (error de
  velocidad por fuente y brazos de identificación real / estimada).
- **Decisión pendiente para Julián**, una de dos:
  - (A) la API pide una velocidad **aproximada** (`--rpm-nominal`, de placa) y estima la real en ±5 % con el
    estimador v4, que funciona en CWRU, más `rpm_uncertain`; S7 evaluaría ese caso en CWRU, Ottawa y Paderborn;
  - (B) otro diseño de estimador sin referencia (p. ej. con el canal de corriente o con cepstrum), con su propio
    desarrollo en CWRU.

### 2026-11-19 · Anexo S4_v5 ejecutado una vez (Paderborn con PROTOCOL_v5, no independiente)

- `bench.final --step s4_v5` se ejecutó **una vez** (commit `e757e6f`). Escribió `metrics.json`, `per_measurement.parquet`,
  `per_window.parquet`, `identification_rows.parquet`, `config.yaml` y `data_versions.json`. Después **falló al escribir
  `report.md`**: la plantilla pedía la clave `mean` en la cobertura, que se guarda como `point`.
  - Se corrigió solo la plantilla y se generó `report.md` desde `metrics.json` con `--step s4_v5 --report-only`, que
    no evalúa nada y comprueba que `metrics.json` no cambia.
  - Ningún número cambió.
- **Resultado según la regla fijada**: "se cumplen las condiciones" en las 4 condiciones. Por tanto, solo justifica una
  prueba independiente de LOHO.
- **Lectura honesta, añadida tras ver el resultado** (en BENCHMARK.md, sin cambiar la regla): el criterio era débil,
  porque con 6 sanos el límite inferior del IC es casi siempre 0.
  - El FPR puntual por medición del combinado es del 18–32 %.
  - K002 está en alarma en el 100 % de sus mediciones en las 4 condiciones.
  - **El modo entre máquinas sigue sin ser recomendable.**
  - Para futuros protocolos con pocos sanos, mejor fijar también un límite para la estimación puntual (o el límite
    superior). Decide Julián.

### 2026-11-24 · S7: primera ejecución interrumpida (sin resultados), relanzada

- La primera ejecución de `bench.final --step s7` (lanzada el 2026-11-20 sobre el commit `b305c33`, con §S7 ya guardado
  en `47dd807`) se interrumpió desde fuera de Python, con código 4 y sin traceback, mientras procesaba las
  grabaciones. Coincidió con el cierre de la sesión de trabajo.
  - No se creó `results/s7/` ni se escribió ningún número: no se vio ningún resultado.
- Se relanza una vez, con el mismo código y protocolo, el 2026-11-24. **No cuenta como segunda evaluación**: la
  primera no produjo ninguna salida.

### 2026-11-24 · Cierre del Paso 7 (decisiones de Julián)

- `--rpm-nominal` se mantiene como **EXPERIMENTAL**: API (aviso `rpm_nominal_experimental`), CLI, informe, README y
  quickstart dicen "velocidad estimada a partir de la nominal — validado solo en CWRU; en otros bancos falló con
  frecuencia (ver BENCHMARK §S7)". No se exige tacómetro.
- Regla nueva **POST-HOC** (adenda de PROTOCOL_v6, commit `93293f8`): si f̂ cae en el 10 % exterior de la ventana de
  ±5 % (|f̂/f_nom − 1| > 4,5 %) → ABSTAIN(`rpm_uncertain`). Su efecto sobre S7 se informa de forma descriptiva en
  `results/s7_posthoc/`, sin veredicto. `results/s7/` no cambia.
- Diagnóstico descriptivo de la velocidad registrada en Ottawa → `results/s7_diag/` y nota en DATA.md.

### 2026-11-24 · Adenda POST-HOC: ejecuciones e incidencia
- `bench.final --step s7_posthoc` se ejecutó una vez (commit `9f93382`) → `results/s7_posthoc/`.
- `bench.final --step s7_diag` se ejecutó una vez (commit `9f93382`). Escribió `ottawa_speed_diag.csv`, `config.yaml`
  y `git_hash.txt` y **falló al escribir `report.md`** (la plantilla leía la columna `class` con `itertuples`, que la
  renombra). Se corrigió solo la plantilla (commit `1d1cf69`) y se generó
  `report.md` desde el CSV con `--step s7_diag --report-only`, que no carga datos y comprueba que el CSV no cambia.
  Ningún número cambió (mismo precedente que S4_v5).
- Lectura (descriptiva): la regla del 10 % exterior marca 5 grabaciones de Ottawa y 409 de Paderborn, todas con error
  grande y ninguna sin él, pero **no cambia ninguna identificación**: las marcadas que tienen fila de identificación
  ya se abstenían (la mayoría, 379 de 414, ya tenían el máximo en el borde). Captura 5 de 44 errores grandes en Ottawa y 409 de 1088 en
  Paderborn: protege poco.

### 2026-11-24 · Paso 8: auditoría de datos de drones
- Descargados y verificados: UAV-FD (Zenodo, MD5), PADRE (GitHub `0613a4f`, hash de blob) y DronePropB (Mendeley,
  SHA-256). Ninguno exigió pasos manuales. `scripts/get_drone_data.py` lo reproduce.
- PADRE: el artículo se leyó en la copia de acceso abierto de UTS (Springer pedía iniciar sesión). El repositorio
  **no declara licencia** (decide Julián). Del Solo se usan los Range_data (g, dps): los binarios no cuadran con el
  formato descrito.
- DronePropB: sin artículo de datos; el significado de F/SV/SP/C se infiere del nombre → `codes_verified = False`.
- **Decisión: SOLO AUDITORÍA** (ver PROGRESS). Ningún vehículo tiene ≥ 10 unidades sanas: con la regla 10 las falsas
  alarmas solo pueden salir "potencia insuficiente". Los drones quedan documentados como trabajo futuro.

## ROADMAP (v0.2)
- **Velocidad a partir de la corriente del motor** (motivo: en Paderborn a 900 rpm la línea 1× casi no se ve en la
  vibración, y en Ottawa la referencia registrada es dudosa). Paderborn trae corriente de dos fases: permite
  desarrollarlo y evaluarlo con su propio protocolo.
- **Cuántos minutos de datos sanos necesita una máquina nueva** para que las alarmas sean fiables (curva de FPR y
  detección frente a la duración de la línea base, con la regla 10 de validez de falsas alarmas).
- **Aplazada (decisión de Julián, 2026-12-14)**: no se empieza hasta después de sergeant y de los exámenes de enero;
  datos: primero solo XJTU-SY (ver la decisión de esa fecha y `DATA_V02.md`).
- **Banco con ≥ 10 máquinas sanas y grabaciones largas** (decisión de Julián tras S9): para medir de verdad el
  arranque en frío con el detector combinado (necesita ≥ 24 s sanos) y la curva de falsas alarmas frente a la
  duración de la línea base con potencia suficiente.
- **Pack de hélices de drones** (antiguo Paso 9 del plan maestro; decisión de Julián, 2026-11-24): se retoma solo si
  aparecen datos con ≥ 10 vuelos sanos por vehículo, velocidad medida de cada motor y fs ≥ 1 kHz, con
  PROTOCOL_DRONES.md. Los cargadores ya existen.

### 2026-11-24 · Decisiones de Julián sobre el Paso 8
- Drones: **"solo auditoría" confirmado**. README y DATA_DRONES.md tienen una sección "Drones: datos buscados". El
  antiguo Paso 9 (pack de hélices) pasa al ROADMAP v0.2.
- PADRE: no se redistribuye nada; `scripts/get_drone_data.py` descarga del repositorio original. No se contacta con nadie.
- PROTOCOL_v7 (abajo, en PROTOCOL.md): los 18 ficheros de Ottawa "referencia dudosa" se excluyen de toda métrica que use
  la velocidad registrada (identificación); siguen en detección. No retroactivo.
- El nuevo **Paso 9** es "¿cuántos datos sanos necesita una máquina nueva?" (§S9 de PROTOCOL_v7).

### 2026-11-24 · S9 ejecutado una vez
- `bench.final --step s9` se ejecutó **una vez** (commit `6042956`, PROTOCOL_v7 en `bfab509`) → `results/s9/`. Sin
  incidencias. Después, solo presentación: `--step s9 --replot` (no reevalúa; comprueba que metrics.json y report.md
  no cambian) para que la leyenda no tape los ejes.
- Lectura honesta, añadida tras ver el resultado (no cambia el veredicto fijado): el "cumple a 8 s" de Ottawa son
  0 alarmas en 15 decisiones de 1 s. El IC por bootstrap de unidades sale [0; 0] porque todas las unidades valen 0;
  el límite superior exacto de Clopper-Pearson para 0/15 es 21,8 %. La regla 10 se cumple tal como está escrita, pero
  la evidencia es débil. Para protocolos futuros con FPR binarios por unidad, conviene usar Clopper-Pearson además del
  bootstrap (decide Julián).

### 2026-11-24 · Decisiones de Julián sobre el Paso 9 (PROTOCOL_v8)
- **Regla 10 en cuatro niveles** (CLAUDE.md y PROTOCOL_v8 a, commit `3625821`): "cumple" exige además que el límite
  superior del IC 95 % sea ≤ 2α; si no, "compatible con lo prometido". IC por unidad; Clopper-Pearson sobre unidades
  si cada unidad aporta ≤ 1 decisión o el bootstrap sale degenerado. No retroactiva: BENCHMARK.md añade una nota de
  cómo quedaría cada resultado anterior (S9 Ottawa, detector solo a 8 s → "compatible con lo prometido").
- **Hueco que Julián no especificó** (decidido aquí, a revisar): sin violación, con ≥ 10 unidades y valor puntual > 2α
  el veredicto es "potencia insuficiente", como en PROTOCOL_v6 b.
- **Detector reducido**: la API y la CLI sugieren `--detector rms` cuando la línea base no llega al combinado pero sí a
  RMS; nunca cambian de detector solas. Aviso `single_detector` en el diagnóstico, la CLI y el informe.
- **ROADMAP v0.2**: buscar un banco con ≥ 10 máquinas sanas y grabaciones largas para medir de verdad el arranque en
  frío (S9 solo pudo afirmar algo en Ottawa, con 10 s por máquina).

### 2026-11-24 · Decisiones de Julián sobre el Paso 10
- **Adenda de PROTOCOL_v8** (commit `38fdc3e`): sin violación, ≥ 10 unidades y valor puntual > 2α → "no cumple (sin
  significación)" (antes, "potencia insuficiente"). Cinco niveles. No retroactiva.
- **Lo público usa la regla vigente más exigente**: README y documentación dicen "compatible con lo prometido" (con su
  IC) donde antes decían "funcionó" o "cumple" (Ottawa-II, S9 Ottawa). BENCHMARK.md conserva los veredictos
  originales con su protocolo.
- Activar GitHub Pages pasa a la checklist del Paso 14.

### 2026-11-26 · Paso 12 · Estilo final "hoja de ensayo" (decisión de Julián)

- Julián rechazó el estilo de tarjetas (fondo, esquinas redondeadas, negritas, punto de acento: "gritan IA") y, tras
  tres pruebas (crema rechazada; oscura v1 "caótica"; v2 aprobada en estructura), aprobó el estilo final y pidió
  aplicarlo a todo sin más revisión. Es **presentación**: ningún dato, umbral ni protocolo cambia.
- Estilo único en `src/rotorscope/sheet.py`, usado por `viz.py` (figuras de `results/`), `report.py` (informe) y los
  scripts de figuras: hoja grafito plana, la misma en los dos temas de GitHub (es un documento); una sola rejilla muy
  tenue; leyendas en una línea sin caja; rotulación ISO 3098 (osifont, LGPL-3 con excepción de fuente) y datos en
  IBM Plex Mono (OFL), con DejaVu de reserva para los glifos que faltan (−, …).
- Firma: la chaveta del logo a escala (9/60 × 6/60 del lado, a ras del borde superior, a 0,14 lados de la esquina)
  en las letras de vista de la lámina y en los títulos de sección del informe. Ningún otro adorno.
- Lámina del README (vistas A–D) con cajetín de una fila y el logo a trazados con su margen de protección de 2k;
  los datos de cada vista (banco · n · veredicto vigente · protocolo + hash) se leen de `results/` y DECISIONS.md.
- Informe HTML: cabecera con logo, asset_id y fecha; cajetín al pie (asset_id, fecha, versión, detector, regla de
  veredicto). Se añade la **fecha de generación** (petición explícita de Julián: excepción documentada a la
  congelación, solo presentación). Al imprimir, blanco y negro con gráficas claras; ámbar oscuro #B07800 solo en la
  chaveta. Fuentes y logo incrustados: el informe sigue sin cargar nada de fuera (≈ 750 KB en lugar de ≈ 240 KB).
- Figuras de `results/` rehechas con `--replot` (metrics.json y report.md sin cambios, comprobado por el propio
  `--replot`). Se borran las variantes `-light` y la cuadrícula 2×2 del README.

### 2026-11-27 · Paso 12 · Idioma público, extra `[bench]` y `bench` fuera del clon (decisiones de Julián, ISSUES 9–11)

- **Idioma (ISSUES 9)**: todo lo público en inglés por defecto (API, CLI, mensajes de error, informe, documentación
  mkdocs, fichas, CONTRIBUTING, código de conducta, plantillas de GitHub, ejemplos y figuras del README); español solo
  con `--lang es` y en `docs/README.es.md`. Sin mezclas dentro de un mismo texto. Los registros científicos
  (`PROTOCOL.md`, `BENCHMARK.md`, `DECISIONS.md`, `DATA*.md`, `results/`) y el código del benchmark siguen en español:
  se escribieron antes de cada evaluación y traducirlos no cambia nada. La sugerencia del detector reducido citada en
  PROTOCOL_v8 b) se traduce ("with this data you can use --detector rms (limited evidence: see BENCHMARK §S9)"):
  mismo contenido, solo idioma; no es un cambio de protocolo.
- **Dependencias (ISSUES 11)**: xgboost, pyarrow, pyyaml, requests y rich pasan al extra `rotorscope[bench]`. El
  paquete base instala ≈ 440 MB (antes ≈ 675 MB) y el quickstart funciona sin ellas (entorno limpio, Python 3.11).
- **`rotorscope bench` (ISSUES 10)**: no se soporta desde el wheel; sin el repositorio o sin el extra da un mensaje
  claro que remite a REPRO.md.
- **Figuras sueltas**: las del README y la documentación van dentro de la hoja (marco, letra con chaveta, cajetín con
  logo); títulos a la izquierda en todas; leyendas fuera del área de datos; la figura de velocidad de S7 pasa a cajas
  con atípicos (Paderborn, 2559 puntos, era una mancha). Solo presentación: `--replot` comprobó que metrics.json y
  report.md no cambian.

### 2026-12-01 · Decisiones de Julián para cerrar el Paso 13 (PROTOCOL_v9)
- **No hubo revisores externos**: revisión interna adversarial con 3 agentes de IA (`feedback/`).
- **PROTOCOL_v9** (commit `ef83d82`, blob de PROTOCOL.md `9a42ff18d277b041954d11d8ea02e688e890d1e9`, guardado ANTES de
  recalcular nada): IC por unidad de las falsas alarmas = Chernoff–Hoeffding en forma KL (Clopper-Pearson si cada
  unidad aporta ≤ 1 decisión); validación previa por simulación de cobertura con criterio fijado (≥ 94 % en todas las
  celdas, si no BLOQUEADO); recálculo desde los ficheros guardados en `results/`, sin `bench.final`. No retroactivo:
  BENCHMARK conserva los veredictos originales; lo público usa los de v9.
- **Rama `paso7-borrador`**: archivada como la etiqueta anotada `archive/paso7-blind-speed` (→ `64d69b4`); rama local
  y remota borradas.
- **Historial**: no se hace nada en GitHub; decisión anotada fuera del repositorio.

### 2026-12-14 · Fin de la etapa v0.1 (decisión de Julián)
- **La congelación se mantiene.** La **v0.1.1 es la versión final de esta etapa**.
- **La v0.2 queda aplazada** hasta después de sergeant y de los exámenes de enero.
- Si se retoma, se empezará **solo con XJTU-SY** (`DATA_V02.md`), y se valorará añadir FEMTO y Ferrara después. Antes
  de cargar datos de test habrá que verificar en la fuente su licencia, geometría y estructura, y guardar el protocolo
  (con la regla de "fin de lo sano") en git.
