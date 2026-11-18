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
