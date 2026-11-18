# DATA — Auditoría de datos

Descarga reproducible: `uv run python scripts/get_data.py` → `data/` (no versionado) + `data/MANIFEST.json` (URL, bytes,
SHA-256). Hashes esperados versionados en `scripts/data_hashes.json`.

Estado de la PUERTA A (2026-11-18): **CWRU disponible y coherente; Ottawa NO disponible** (Mendeley Data devuelve
HTTP 500 en toda la web, incluida la portada y la API pública, durante toda la sesión). Ver PROGRESS.md.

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
| Canales | 5 columnas: acelerómetro, micrófono, velocidad (RPM), carga, temperatura (diferencial rodamiento − ambiente). Se usa la columna 1 (vibración) y la mediana de la columna 3 (velocidad). | artículo; **pendiente de verificar en ficheros** |
| fs / duración | 42 000 Hz; 10 s (420 000 muestras por fichero) | artículo |
| Velocidad | 1750 rpm nominal, constante | artículo |
| Carga | 400 N nominal para sanos y fallos de pista interna, externa y jaula; **0 N para los fallos de bola** (crecieron de forma natural sin carga). No queda claro si H-11-0…H-15-0 también son a 0 N. | artículo §3.2 |
| Formato | El artículo lista .mat, .xlsx, .csv y .png sin asignarlos a bruto o procesado. **Pendiente de verificar.** | artículo |
| Tamaño | 60 ficheros brutos (20 rodamientos × 3 estados). Tamaño en bytes: pendiente. | artículo |
| Cómo se generaron los fallos | Ensayos de sano hasta fallo, quitando el sello del lado de accionamiento y desengrasando para acelerar el deterioro. Cada fichero es un tramo de 10 s elegido de un conjunto de ~50 ficheros; el sano, dentro de los 5 primeros. | artículo §3 |

Nombres de fichero (artículo): `{Letra}-{rodamiento}-{estado}`; letra H (sano), I (interna), O (externa), B (bola),
C (jaula); estado 0 = sano, 1 = en desarrollo, 2 = fallo. La tabla 1 del artículo dice "B-12-1" en la fila de "fallo";
probablemente es una errata por B-12-2. **Pendiente de verificar en los ficheros.**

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

### Geometría (Ottawa) — verified = false

| Campo | Valor | Fuente |
|---|---|---|
| Nº de bolas | 8 (ambos modelos) | artículo |
| d bola | 6,77 mm | artículo |
| D primitivo | 28,50 mm | artículo |
| Ángulo de contacto | **No figura** | — |

Se marca verified=false porque falta el ángulo de contacto. Las figuras de Ottawa solo marcan armónicos de la
velocidad de giro, y la identificación (Paso 2) se abstendrá mientras no se verifique.
