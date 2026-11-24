# DATA — Auditoría de datos

Descarga reproducible: `uv run python scripts/get_data.py` → `data/` (no versionado) + `data/MANIFEST.json` (URL, bytes,
SHA-256). Hashes esperados versionados en `scripts/data_hashes.json`. Ottawa: zip de Mendeley descargado a mano en
`data/ottawa/` y extraído con `uv run python scripts/extract_ottawa.py` → `data/ottawa/UORED/raw_mat/{healthy,inner,
outer,ball,cage}/` (+ `name_map.json`).

Estado de la PUERTA A (2026-11-18, segunda sesión): **SUPERADA**. CWRU disponible y coherente; Ottawa disponible (60/60
ficheros brutos) y coherente con el artículo, con las diferencias anotadas en §2 "Auditoría de los ficheros".

---

## 1. CWRU Bearing Data Center — rol: SOLO DESARROLLO

| Campo | Valor | Fuente |
|---|---|---|
| URL | https://engineering.case.edu/bearingdatacenter (ficheros `https://engineering.case.edu/sites/default/files/{n}.mat`) | web CWRU |
| Licencia | **No figura** en las páginas del Bearing Data Center (solo "© Case Western Reserve University"). | web CWRU |
| Banco | Motor de 2 hp, rodamientos con defectos sembrados por electroerosión (EDM) | web CWRU (apparatus-and-procedures) |
| Sensores / canales | Acelerómetros en drive end (DE), fan end (FE) y, en ficheros de fallo, base (BA). Se usa SOLO `DE`. | ficheros .mat |
| fs | 12 kHz (ficheros de fallo "12k Drive End"). Ver hallazgo A1 para los "normal". | web CWRU + auditoría |
| Velocidad | Variable `XnnnRPM` en el fichero (1721–1797 rpm); 98.mat y 99.mat no la traen → nominal por carga (0/1/2/3 HP → 1797/1772/1750/1730 rpm). | ficheros + web CWRU |
| Carga | 0, 1, 2, 3 HP | web CWRU |
| Formato / tamaño | MATLAB .mat v5; 40 ficheros, 140 322 880 bytes | `data/MANIFEST.json` |
| Duración | Fallo: ~10 s (121 265–122 917 muestras a 12 kHz). Normal: ver A1. | auditoría |

Ficheros usados (12k Drive End; OR centrado a las 6:00): normal 97–100; IR007 105–108; B007 118–121; OR007 130–133;
IR014 169–172; B014 185–188; OR014 197–200; IR021 209–212; B021 222–225; OR021 234–237 (cada lista = 0, 1, 2, 3 HP).

### Unidades físicas (CWRU)

| Clase | Rodamientos físicos | Grabaciones | Comentario |
|---|---|---|---|
| Normal | **1** (el mismo rodamiento sano) | 4 (una por carga) | Problema conocido: un único rodamiento sano; las cargas NO son unidades independientes |
| IR / B / OR × 0,007 / 0,014 / 0,021" | Desconocido (la web no indica si cada diámetro de defecto es un rodamiento distinto) | 4 por clase (una por carga) | Defectos sembrados (EDM), no naturales |

### Geometría (CWRU drive end)

| Campo | Valor | Fuente | verified |
|---|---|---|---|
| Modelo | 6205-2RS JEM SKF, rodamiento rígido de bolas | https://engineering.case.edu/bearingdatacenter/bearing-information | true |
| d bola / D primitivo | 0,3126" / 1,537" | ídem | true |
| Múltiplos de defecto (× f_eje) | BPFI 5,4152; BPFO 3,5848; FTF 0,39828; "Rolling Element" 4,7135 | ídem | true |
| Nº de bolas | No figura en la página. Los múltiplos publicados se reproducen con n = 9 y ángulo 0° (`tests/test_dsp.py`). | derivado | false |

Nota: el "Rolling Element" de CWRU (4,7135) es **2·BSF** de la fórmula clásica (2,3567).

### Hallazgos de la auditoría CWRU
- **A1 — fs de los ficheros "normal".** 97–100 son coherentes con **48 kHz**, no 12 kHz: con 48 kHz el pico de baja
  frecuencia cae en 1x (97: 30,0 Hz con 1796 rpm) o 2x (100: 57,5 Hz con 1725 rpm); con 12 kHz cae en 40,5 / 38,75 Hz,
  que no corresponde a ningún armónico. El cargador los remuestrea a 12 kHz (`resample_poly(1, 4)`). Con 48 kHz, 97.mat
  dura solo 5,1 s, y `bench.dev` lo omite (el esquema necesita 10 s).
- **A2 —** 99.mat contiene también las variables `X098_*`. Se usa siempre la variable del propio número.
- **A3 —** 98.mat y 99.mat no traen RPM → velocidad nominal de CWRU.
- **A4 — Fugas en la literatura**: es frecuente partir ventanas de una misma grabación entre entrenamiento y test, y hay
  un único rodamiento sano, lo que infla los resultados. Por eso CWRU solo se usa para desarrollo y comprobar que el
  código funciona, nunca como evidencia.

---

## 2. Ottawa UORED-VAFCLS — rol: TEST

| Campo | Valor | Fuente |
|---|---|---|
| DOI / URL | 10.17632/y2px5tg92h — https://data.mendeley.com/datasets/y2px5tg92h | Mendeley Data |
| Artículo | Sehri, Dumond, Bouchard. *University of Ottawa constant load and speed rolling-element bearing vibration and acoustic fault signature datasets*. Data in Brief 49:109327 (2023). doi:10.1016/j.dib.2023.109327 | PMC10331275 |
| Licencia | Dataset: **CC BY 4.0** (página de Mendeley Data, confirmada por Julián el 2026-11-18). Artículo: CC BY 4.0. | Mendeley Data; artículo |
| Sensores | Acelerómetro PCB 623C01 (dentro de la carcasa del motor); micrófono PCB 130F20; célula de carga OMEGA LCM302; Hall OMEGA OMDC-MPU-A (velocidad); 2 termopares OMEGA KTSS-HH; acondicionador PCB 482C; DAQ NI USB-6212 | artículo |
| Canales | 5 columnas: acelerómetro, micrófono, velocidad (RPM), carga (N), temperatura (diferencial rodamiento − ambiente). Se usa la columna 1 (vibración) y la velocidad registrada en el fichero. | artículo + ficheros (verificado) |
| fs / duración | 42 000 Hz; 10 s (420 000 muestras por fichero) | artículo |
| Velocidad | 1750 rpm nominal, constante | artículo |
| Carga | 400 N nominal para sanos y fallos de pista interna, externa y jaula; **0 N para los fallos de bola** (crecieron de forma natural sin carga). No queda claro si H-11-0…H-15-0 también son a 0 N. | artículo §3.2 |
| Formato | Zip de Mendeley (3 237 699 953 bytes, SHA-256 `4aa90887…` en `scripts/data_hashes.json`): los mismos 60 ficheros brutos en .csv, .xlsx y .mat, más 2 zips de espectrogramas (acelerómetro 1,0 GB y micrófono 0,78 GB). Se usan solo los **.mat**: una variable por fichero, con el nombre del fichero, `float64` de forma (420 000, 5). | ficheros |
| Tamaño | 60 .mat brutos, de 3,6 a 7,8 MB cada uno | ficheros |
| Cómo se generaron los fallos | Ensayos de sano hasta fallo, quitando el sello del lado de accionamiento y desengrasando para acelerar el deterioro. Cada fichero es un tramo de 10 s elegido de un conjunto de ~50 ficheros; el sano, dentro de los 5 primeros. | artículo §3 |

Nombres de fichero: `{Letra}_{rodamiento}_{estado}.mat` (el artículo los escribe con guiones); letra H (sano),
I (interna), O (externa), B (bola), C (jaula); estado 0 = sano, 1 = en desarrollo, 2 = fallo. **Verificado**: existen
los 60 ficheros, incluido `B_12_2`, así que el "B-12-1" de la tabla 1 del artículo es una errata.

### Auditoría de los ficheros (2026-11-18; solo estructura y metadatos, sin métricas)
- 60/60 ficheros, todos con forma (420 000, 5) → 10 s a 42 kHz. La variable de cada fichero se llama como el fichero.
- **Velocidad y carga son un escalar en la fila 0** (el resto de esas columnas son ceros), no series. El cargador lee
  la fila 0 (adaptación de formato, ver DECISIONS.md).
- Velocidad registrada: 1700–2190 rpm (nominal 1750). En algunos rodamientos cambia entre estados: 7 (1880 → 2190 rpm
  en "fallo"), 16 (1780 → 1700), 17 (1800 → 1730), 20 (1778 → 1767). El resto, ≤ 10 rpm de diferencia.
- Carga registrada: 400 N en todos los ficheros **excepto B_11–15 estados 1 y 2 (0 N)**. Los sanos H_11_0…H_15_0
  son a **400 N**: en los rodamientos de bola, el cambio de carga va mezclado con el fallo (en los escenarios I y II se
  compara el sano a 400 N con el fallo a 0 N).
- El zip no trae readme. Los nombres y metadatos **no permiten saber qué rodamientos son 6203ZZ y cuáles FAFNIR** →
  sin agrupación por modelo, y sin PROTOCOL_v2.

| Rodamiento | rpm (sano / desarrollo / fallo) | carga N |
|---|---|---|
| 1–5 (I) | 1819/1819/1819 · 1800/1800/1790 · 1790/1790/1790 · 1789/1789/1792 · 1799/1799/1795 | 400 |
| 6–10 (O) | 1818/1818/1818 · 1880/1880/2190 · 1948/1948/1945 · 1800/1800/1800 · 1796/1796/1796 | 400 |
| 11–15 (B) | 1709/1709/1709 · 1720/1720/1720 · 1725/1725/1725 · 1736/1736/1736 · 1720/1720/1722 | 400 / 0 / 0 |
| 16–20 (C) | 1780/1780/1700 · 1800/1800/1730 · 1780/1780/1780 · 1785/1785/1785 · 1778/1778/1767 | 400 |

### Velocidad registrada: "referencia dudosa" (diagnóstico descriptivo, 2026-11-24)
Adenda POST-HOC de PROTOCOL_v6 (c) → `results/s7_diag/` (tabla por fichero en `ottawa_speed_diag.csv`). **No cambia
ningún veredicto anterior.** Se compara la prominencia de 1×, 2× y 3× en la velocidad registrada y en la estimada por S7
(espectro de Welch con segmentos de 4 s; soporte = ≥ 2 de 3 armónicos con ≥ 6 dB).
- **"Referencia dudosa" (18 de 60)**: la velocidad registrada no tiene soporte espectral y la estimada sí, y difieren
  más de un 1 %: O_6_1, H_7_0, O_7_1, O_7_2, H_8_0, O_8_1, O_8_2, H_11_0, B_11_2, H_12_0, B_12_1, B_12_2, B_13_1,
  B_13_2, B_14_1, B_14_2, B_15_1 y B_15_2. En todos, la línea del eje está en ~1781–1788 rpm, aunque el fichero diga
  1709–1736 (rodamientos 11–15) o 1818–2190 (6–8).
- Coinciden: 16; registrada con soporte: 17; indeterminado (ninguna de las dos tiene soporte): 9, casi todos de jaula
  (16–19), donde el espectro no muestra una línea 1× clara.
- Límite del método: si las dos velocidades están a menos de ~1 Hz, la "prominencia" de la registrada puede ser la
  fuga espectral del pico de la estimada (p. ej. 1819 frente a 1782 rpm). Por eso "registrada con soporte" no
  confirma la registrada en esos casos.
- **Motor**: el pico de los rodamientos 1–15 y 20 está en 1767–1788 rpm, un deslizamiento del 0,7–1,8 % respecto a
  1800 rpm, típico de un motor de inducción de 4 polos a 60 Hz con poca carga. No parece un artefacto de la red: no
  está en 30,00 Hz exactos, cambia de un fichero a otro y su 2× se separa de 60 Hz en 58 de 60 ficheros. Hay una línea
  fuerte en 120 Hz (mediana 44,9 dB), el doble de la frecuencia de red, lo esperable en un motor alimentado a 60 Hz.
  12 de 60 ficheros registran > 1800 rpm, algo imposible para ese motor conectado directamente a la red (sí con
  variador; la documentación no lo aclara).

### Unidades físicas (Ottawa)

| Tipo de fallo final | Rodamientos | Sano (estado 0) | En desarrollo (1) | Fallo (2) |
|---|---|---|---|---|
| Pista interna | 1–5 | H-1-0…H-5-0 | I-1-1…I-5-1 | I-1-2…I-5-2 |
| Pista externa | 6–10 | H-6-0…H-10-0 | O-6-1…O-10-1 | O-6-2…O-10-2 |
| Bola (sin carga) | 11–15 | H-11-0…H-15-0 | B-11-1…B-15-1 | B-11-2…B-15-2 |
| Jaula | 16–20 | H-16-0…H-20-0 | C-16-1…C-20-1 | C-16-2…C-20-2 |

20 rodamientos físicos y 1 grabación de 10 s por rodamiento y estado. La unidad independiente es el rodamiento.

### Modelo de rodamiento por unidad — verified = false
El artículo dice: "the first 5 tests included the 6203ZZ bearings; the subsequent 15 tests consisted of FAFNIR
203KD". **No dice qué números de rodamiento son los 5 primeros ensayos**, ni si la numeración es cronológica. Si lo
fuera, 1–5 (todos de pista interna) serían 6203ZZ, pero eso es una inferencia y no se usa. `MODEL_BY_BEARING` queda
vacío hasta que la documentación del dataset lo confirme. Consecuencia en PROTOCOL.md (escenario II).

### Geometría (Ottawa) — modelo por rodamiento no verificado → dos geometrías candidatas (PROTOCOL_v2)

| Campo | 6203ZZ (NSK) | FAFNIR 203KD |
|---|---|---|
| Fuente | catálogo NSK | **autores del dataset (no publicada por Timken)** — aceptada por Julián (2026-11-18) |
| Nº de bolas | 8 — catálogo NSK 6203ZZ | 8 — autores del dataset ("ambos modelos") |
| d bola | 6,747 mm — catálogo NSK | 6,77 mm — autores del dataset |
| D primitivo | 28,5 mm = (17 + 40)/2, aproximación estándar (NSK no publica dm) | 28,50 mm — autores del dataset |
| Ángulo de contacto | 0° — rodamiento rígido radial (NSK, "Types of Rolling Bearings") | 0° — ídem |
| BPFO / BPFI / BSF / FTF (× f_eje) | 3,053 / 4,947 / 1,994 / 0,382 | 3,050 / 4,950 / 1,986 / 0,381 |

Fuentes: https://www.nsk.com/engineering/6203zz-dgbb-sr.html (Z = 8, Dw = 6,747 mm, 17 × 40 × 12 mm). **Timken/Fafnir
no publica el número ni el diámetro de las bolas del 203KD**: lo comprobé en el catálogo Timken de rodamientos de
bolas y en la ficha CAD del 203K. El "8 × 17/64" que aparece en Timken es del MM203K (husillo de precisión), no del
203KD. Por eso la geometría FAFNIR viene del artículo del dataset, que el plan admite como fuente citable. Las dos
geometrías son casi idénticas (diferencia ≈ 0,1 %), así que la regla de las dos geometrías apenas discrimina. Lo que
no se sabe es qué modelo monta cada rodamiento, y eso no lo resuelve ninguna fuente disponible.

## 3. Paderborn — KAt Bearing DataCenter — rol: TEST (Paso 4, banco independiente)

- **Fuente**: Chair of Design and Drive Technology (KAt), Universität Paderborn. Descarga oficial **sin registro**:
  https://groups.uni-paderborn.de/kat/BearingDataCenter/ (un `.rar` por rodamiento, ≈ 160 MB; 32 ficheros, ≈ 5,1 GB;
  26 GB descomprimidos). `scripts/get_paderborn.py` descarga, registra el SHA-256 de cada `.rar` en
  `scripts/data_hashes.json` y `data/MANIFEST.json`, y extrae cada uno en su carpeta `data/paderborn/<código>/` con el
  `tar` de Windows (libarchive). Descargado el 2026-11-18 (ficheros del servidor de 2016).
- **Documentación**: Lessmeier, Kimotho, Zimmer y Sextro, "Condition Monitoring of Bearing Damage in Electromechanical
  Drive Systems by Using Motor Current Signals of Electric Motors: A Benchmark Data Set for Data-Driven Classification",
  European Conference of the PHM Society, 2016 (tablas 4–7). Cada `.rar` trae la hoja de datos del rodamiento
  (`<código>.pdf`) y el registro de medida (`measuring_log_<código>.pdf`).
- **Licencia: CC BY-NC 4.0** (artículo, §6: "Noncommercial academic use of the data is explicitly allowed, but a
  citation of the origin is required"). Rotorscope no redistribuye los datos (`data/` está en `.gitignore`); el código
  (MIT) solo los lee. Cualquier uso comercial de los datos exige contactar con los autores.

### Estructura (auditoría 2026-11-18, `scripts/audit_paderborn.py`; solo metadatos, nunca el contenido de la vibración)
- Ficheros `{condición}_{código}_{n}.mat`, n = 1..20, 4 condiciones × 32 rodamientos = **2560 ficheros, ninguno falta**.
  Variable = nombre del fichero; struct con `Y` (7 canales): `force`, `speed` (rpm) y `torque` a 4 kHz,
  `phase_current_1/2` y **`vibration_1` a 64 kHz** (acelerómetro PCB 336C04 en el alojamiento, filtro de 30 kHz),
  `temp_2_bearing_module` a 1 Hz.
- **`N15_M01_F10_KA08_2.mat` no se puede leer** (scipy: "Expecting matrix here") → se excluye (PROTOCOL_v4).
- Longitud de la vibración: 249 940–299 038 muestras (3,9–4,7 s; mediana 256 001) → 39–46 ventanas de 0,1 s.
- Velocidad registrada (mediana del canal): 1498–1502 rpm en las condiciones de 1500 y 899–900 rpm en la de 900;
  todas dentro de ±5 % de la nominal. Fuerza radial registrada: mediana 1025–1049 N en las condiciones de 1000 N y
  409 N en la de 400 N. **El par registrado no coincide con el nominal** (mediana 1,24 Nm donde la tabla dice 0,7 Nm y
  0,62 Nm donde dice 0,1 Nm): se reporta y no se usa.

### Condiciones (tabla 6)
| Código | Velocidad | Par de carga | Fuerza radial |
|---|---|---|---|
| N15_M07_F10 (principal) | 1500 rpm | 0,7 Nm | 1000 N |
| N09_M07_F10 | 900 rpm | 0,7 Nm | 1000 N |
| N15_M01_F10 | 1500 rpm | 0,1 Nm | 1000 N |
| N15_M07_F04 | 1500 rpm | 0,7 Nm | 400 N |

### Unidades físicas por clase (verificadas con las tablas 4, 5 y 7 del artículo)
| Clase | Rodamientos | n |
|---|---|---|
| Sanos (rodados 1 – > 50 h) | K001–K006 | 6 |
| Daño artificial (EDM, taladro, grabador eléctrico; **no se rodaron**) | pista exterior KA01, KA03, KA05, KA06, KA07, KA08, KA09; pista interior KI01, KI03, KI05, KI07, KI08 | 12 |
| Daño real (ensayos de vida acelerados: picaduras por fatiga o indentaciones) | pista exterior KA04, KA15, KA16, KA22, KA30; pista interior KI04, KI14, KI16, KI17, KI18, KI21; las dos pistas KB23, KB24, KB27 | 14 |

Nivel de extensión del daño (tabla 2: 1 ≤ 2 mm, 2 > 2 mm, 3 > 4,5 mm) en `io/paderborn.py` (tablas 4 y 5). Los
sanos se rodaron antes de medir y los de daño artificial no (hoja de datos: "bearing was not operated"): posible
confusión entre "daño" y "sin rodar" en los artificiales.

### Geometría (hoja de datos de cada rodamiento) — verificada
| Campo | IBU y MTK (26 rodamientos) | FAG (KA04, KA15, KB24, KB27, KI16, KI21) |
|---|---|---|
| Designación | 6203 | 6203 |
| Nº de bolas | 8 | 8 |
| Ø bola | 6,75 mm | 6,75 mm |
| Ø primitivo | 29,05 mm | **28,55 mm** |
| Ángulo nominal | 0° | 0° |
| BPFO / BPFI / BSF / FTF (× f_eje) | 3,071 / 4,929 / 2,036 / 0,384 | 3,054 / 4,946 / 1,997 / 0,382 |

Fabricantes: IBU 15, MTK 11, FAG 6. Fuente de cada fila: `<código>.pdf` dentro de `<código>.rar`. En los FAG la
frecuencia de la bola (BSF) coincide casi exactamente con 2·f_eje: la evidencia de bola no se puede separar del
segundo armónico del eje (consecuencia en PROTOCOL_v4).

## 4. Licencias de los datos e implicaciones (2026-11-19)

| Dataset | Rol | Licencia | Uso comercial |
|---|---|---|---|
| CWRU Bearing Data Center | desarrollo | sin licencia explícita en la web; uso académico habitual con cita | no aclarado: consultar a Case Western antes de cualquier uso comercial |
| Ottawa UORED-VAFCLS | test (S1–S3) | **CC BY 4.0** | permitido, con atribución (citar a Sehri, Dumond y Bouchard, 2023) |
| Paderborn KAt DataCenter | test (S4) | **CC BY-NC 4.0** | **no permitido** sin permiso de los autores (Lessmeier et al., 2016) |
| IMS (NASA PCoE "4. Bearings") | test (S5) | sin licencia explícita; se pide citar el repositorio y a los donantes (§5) | no aclarado: consultar a NASA/IMS antes de cualquier uso comercial |

Implicaciones:
- Rotorscope (código MIT) no redistribuye ningún dataset: `data/` está en `.gitignore` y cada usuario descarga los datos
  de su fuente oficial.
- Los resultados publicados (números, figuras) derivados de Paderborn son de uso académico. Un uso comercial futuro
  (p. ej. un producto o un servicio que se apoye en el benchmark de Paderborn, o modelos entrenados con esos datos)
  exige pedir permiso a la Universität Paderborn o rehacer esa validación con datos con licencia comercial.
- Ottawa sí permite uso comercial con atribución. CWRU debe aclararse con su fuente antes de usarlo comercialmente.

---

## 5. IMS Bearing Data (NASA PCoE "4. Bearings") — rol: TEST (Paso 5, ensayos hasta el fallo)

- **Fuente**: NASA Prognostics Data Repository (Prognostics Center of Excellence, NASA Ames), entrada "4. Bearings":
  datos del NSF I/UCR Center for Intelligent Maintenance Systems (IMS), University of Cincinnati, con Rexnord.
  Enlace de descarga de la página oficial (consultada el 2026-11-19):
  https://phm-datasets.s3.amazonaws.com/NASA/4.+Bearings.zip (1 075 597 174 bytes). `scripts/get_ims.py` descarga,
  registra el SHA-256 del zip y de cada archivo interno (`IMS.7z`, `1st_test.rar`, `2nd_test.rar`, `3rd_test.rar` y el
  Readme) en `data/MANIFEST.json` y `scripts/data_hashes.json`, y extrae con el `tar` de Windows (libarchive).
  SHA-256 del zip: `21001ac266c465f5d345ec42d7b508c6a6328487fd9d4d7774422dd5ea10ad83`.
- **Documentación**: "Readme Document for IMS Bearing Data.pdf" (dentro de `IMS.7z`) y el artículo de referencia que
  cita: Qiu, Lee, Lin, Yu, "Wavelet filter-based weak signature detection method and its application on roller bearing
  prognostics", Journal of Sound and Vibration 289 (2006) 1066–1090.
- **Condiciones de uso, tal como figuran**: ni el Readme ni la página de NASA indican una licencia. La página pide que
  las publicaciones que usen los datos reconozcan el repositorio y a los donantes, con la cita "J. Lee, H. Qiu, G. Yu,
  J. Lin, and Rexnord Technical Services (2007). IMS, University of Cincinnati. 'Bearing Data Set', NASA Prognostics
  Data Repository, NASA Ames Research Center, Moffett Field, CA", y avisa de que los datos se usan bajo la propia
  responsabilidad (ni NASA ni los donantes asumen responsabilidad por su uso ni por sistemas desarrollados con ellos).
  Uso comercial: **no aclarado** (sin licencia explícita); consultar antes de cualquier uso comercial. Rotorscope no
  redistribuye los datos.
- **Banco (Readme)**: 4 rodamientos Rexnord ZA-2115 de doble hilera en un eje; 2000 rpm constantes (motor de
  corriente alterna acoplado por correas); carga radial de 6000 lb aplicada por un muelle (en la figura 1, sobre los
  rodamientos 2 y 3); lubricación forzada. Acelerómetros PCB 353B33 en el alojamiento (ensayo 1: dos por rodamiento, x
  e y; ensayos 2 y 3: uno). Tarjeta NI DAQ 6062E. "Todos los fallos ocurrieron tras superar la vida de diseño (más de
  100 millones de revoluciones)". **No se documenta inversor ni interferencia eléctrica** → en S5 no se excluye ninguna
  banda (PROTOCOL_v5 b). No hay canal de velocidad. Geometría del ZA-2115: no está en el Readme → verified = false (no
  se usa: S5 no hace identificación).
- **Snapshots**: ficheros de texto ASCII de 1 s (20 480 muestras a 20 kHz), una columna por canal; el nombre es la fecha
  y hora (AAAA.MM.DD.hh.mm.ss). Intervalo de 10 min (los primeros del ensayo 1, cada 5 min). "Los intervalos más largos
  indican que el ensayo se reanudó el siguiente día laborable" (Readme).

### Rodamientos que fallan (Readme, verificado)

| ensayo | canales | rodamiento que falla al final del ensayo | resto ("no fallan") |
|---|---|---|---|
| 1 (2003-10-22 → 2003-11-25) | 8: rod. 1 = 1-2, rod. 2 = 3-4, rod. 3 = 5-6, rod. 4 = 7-8 | **rod. 3: pista interior; rod. 4: rodillo** | 1, 2 |
| 2 (2004-02-12 → 2004-02-19) | 4: rod. k = canal k | **rod. 1: pista exterior** | 2, 3, 4 |
| 3 (2004-03-04 → 2004-04-04) | 4: rod. k = canal k | **rod. 3: pista exterior** | 1, 2, 4 |

El Readme dice "al final del ensayo hasta el fallo" ocurrió el defecto: no da el instante del fallo ni consta una
inspección de los rodamientos que no se citan.

### Auditoría de estructura (2026-11-19, `scripts/audit_ims.py`; nombres, fechas y filas × columnas, nunca los valores)

| ensayo | ficheros (Readme) | ficheros en el archivo | primero → último | forma | intervalo mediano | paradas > 30 min | horas de funcionamiento (intervalos ≤ 30 min) |
|---|---|---|---|---|---|---|---|
| 1 | 2156 | 2156 | 2003-10-22 12:06:24 → 2003-11-25 23:39:56 | 20 480 × 8 (todos) | 10 min (149 de 5 min; mínimo 13 s) | 24 (486 h) | 341 h de 828 h de reloj |
| 2 | 984 | 984 | 2004-02-12 10:32:39 → 2004-02-19 06:22:39 | 20 480 × 4 (todos) | 10 min (todos) | 0 | 164 h |
| 3 | 4448 | **6324** | 2004-03-04 09:27:46 → **2004-04-18 02:42:55** | 20 480 × 4 (todos) | 10 min | 4 (20,5 h) | 1053 h de 1073 h de reloj |

**Discrepancia del ensayo 3**: el Readme da 4448 ficheros hasta el 2004-04-04 19:01:57; el archivo `3rd_test.rar`
contiene 6324 (en una carpeta llamada `4th_test/txt`) hasta el 2004-04-18 02:42:55. Los 4448 del Readme son
**exactamente los primeros** (el n.º 4448 es `2004.04.04.19.01.57`), y después el registro sigue cada 10 min otros 14
días sin documentación. Decisión, tomada antes de cargar la vibración (PROTOCOL.md §S5): **análisis principal = rango
documentado (4448 ficheros; "final del ensayo" = 2004-04-04 19:01:57)**; **sensibilidad = los 6324 ficheros** (final =
último fichero). Pendiente para Julián: preguntar a NASA/IMS cuál es el final real del ensayo 3.

Línea base resultante (primer 10 % del rango documentado; mitad ajusta, mitad calibra): ensayo 1 → 215 snapshots
(107 + 108; 1080 ventanas de calibración), ensayo 2 → 98 (49 + 49; 490), ensayo 3 → 444 (222 + 222; 2220). Todas ≥ 59
y ≥ 120 ventanas (PROTOCOL.md §S5).
