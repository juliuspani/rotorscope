# Revisión interna (agente) — usuario nuevo

> Revisión interna hecha por un agente de IA con un rol asignado (ingeniero de mantenimiento que sabe algo de Python y
> no conoce el proyecto), **no por un usuario humano**. Fecha: 2026-12-01. Solo lectura respecto al repositorio:
> todo se ejecutó en un directorio temporal aparte (`scratchpad/newuser`), con el wheel `rotorscope-0.1.0`.

Fuentes leídas: `README.md`, `examples/quickstart.md` y, porque el quickstart lo enlaza como "versión ejecutable",
`examples/01_quickstart/README.md` y `examples/data/ATTRIBUTION.md`. No se leyeron `src/` ni `tests/`. Se usaron
`rotorscope --help` y la ayuda de cada subcomando, y en un caso `inspect.signature(diagnose)`, como haría un usuario
con algo de Python.

## Entorno

| | |
|---|---|
| SO | Windows 11 Pro (10.0.26300), Git Bash + PowerShell 5.1 |
| Python | CPython 3.11.18 (descargado por uv 0.13.9), venv nuevo `uv venv --seed --python 3.11 .venv` |
| Instalación | `.venv/Scripts/python.exe -m pip install --no-cache-dir rotorscope-0.1.0-py3-none-any.whl` |
| Tiempo de instalación | **4 min 19 s** (descarga e instalación de 30 paquetes) |
| Espacio | venv vacío 12 MB → **440 MB** con Rotorscope (scipy 119, pandas 79, sklearn 47, numpy 37 + 21, matplotlib 34, scipy.libs 20, PIL 17 MB) |
| Arranque de la CLI | `rotorscope --help`: 16,9 s y 14,1 s en las dos primeras llamadas; después, ~3,7 s por `fit-baseline` y ~5,0 s por `diagnose` |
| Wheel | 315 kB; **no incluye** `examples/data/` (se copió a mano desde `public/examples/data/`) |

Nota: con `uv venv` sin `--seed` el venv no trae pip (`No module named pip`). Esto no es culpa de Rotorscope, pero
quien siga la consigna "uv venv + pip install" se tropieza con ello.

## Recorrido paso a paso

1. **README → "Quickstart (3 commands)".** El primer comando es `git clone https://github.com/juliuspani/rotorscope.git && cd rotorscope && uv sync`.
   El repositorio es privado y el paquete no está en PyPI: no hay forma de seguirlo. No hay ninguna alternativa del
   tipo `pip install rotorscope` ni `pip install <wheel>` → **NU-1**. Usé el wheel.
2. Los ficheros `examples/data/ottawa_*.npy` del README no vienen con el wheel y el README no dice de dónde sacarlos
   (salvo el clon) → **NU-1**. Los copié de `public/examples/data/` a `newuser/examples/data/`.
3. `uv run rotorscope fit-baseline examples/data/ottawa_H_1_0.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o base`:
   funciona (uv usa el `.venv` del directorio). La salida coincide con la del quickstart: `combo … cannot alarm: needs ≥ 120 calibration windows`, `rms/mahalanobis/env_sk OK`, y la nota que sugiere `--detector rms`. Clara.
4. `uv run rotorscope diagnose … --detector rms -o diagnosis.json --html report.html`: `Alarm: YES (conformal p-value 0.0392, α = 0.05, detector rms) · state: I don't know (shaft_harmonic_overlap, weak_evidence) · validity: verified`. Es idéntico al documentado. Genera `diagnosis.json` (78,6 kB) y `report.html` (749 kB).
5. El mismo comando en PowerShell funciona tal cual: las barras `/` valen y no hay continuaciones de línea. En cambio, el
   `rotorscope …` sin `uv run` del quickstart **no se encuentra** si no activas el venv → **NU-3**.
6. Con el detector por defecto (como cuenta `01_quickstart`): `Error: The baseline has 50 calibration windows and detector 'combo' with α = 0.05 needs at least 120 … (minimum p-value = 2·3/(n_cal + 1)) … in Python, detector="rms".` con exit 2. Está bien, aunque con jerga (**NU-20**).
7. **quickstart.md, paso 0.** Repite `git clone` y después pide descargar el dataset de Ottawa de Mendeley (`H_1_0.mat`, `I_1_2.mat`) aunque el repo ya trae los recortes. El comando literal falla: `Error: The file 'H_1_0.mat' does not exist.` → **NU-2**. Seguí con los `.npy` (`--channel 0` se acepta con un `.npy` 1-D).
8. **Paso 2 con `--rpm-nominal 1750`.** Salió `Estimated speed: 1797.3 ± 0.7 rpm` y `state: I don't know (shaft_harmonic_overlap, weak_evidence)`. El documento muestra `1786.6 ± 2.0` y `rpm_uncertain`, porque usa el `.mat` completo y no el recorte de 2 s. El texto que sigue (que el resultado es otra vez `rpm_uncertain`) no coincide con lo que ve quien usa los datos incluidos → **NU-2**. Además, el texto cita un "Step 4" que no existe en el quickstart → **NU-10**.
9. Sin `--rpm` ni `--rpm-nominal`: `state: I don't know (rpm_missing) · validity: unverifiable`. Coincide en el fondo, aunque el documento dice "not verifiable" → **NU-14**.
10. **Paso 3.** `rotorscope report diagnosis.json -o report.html` y `--lang es` funcionan (749 kB y 748 kB).
11. **API de Python** (adaptada a los `.npy`). Funciona, pero da `unknown ['geometry_unverified']` porque el fragmento no pasa ningún rodamiento. El motivo engaña: no es que la geometría no esté verificada, es que no se dio ninguna. Y `bearing=` pide objetos `BearingGeometry`, no nombres del catálogo, sin explicar cómo obtenerlos → **NU-9**.
12. **Inspección de `diagnosis.json`.** Hay 23 claves de primer nivel. `alarm`, `p_value`, `state`, `abstain_reasons`, `validity` y `warnings` se entienden. Lo confuso está en **NU-14**: `defect: "ABSTAIN"` y `state: "unknown"` duplicados; `evidence.*.peaks` como listas posicionales sin nombres (`["1×BPFO", 91.46, 90.5, 5.79, true]`); `envelope.band: [500, 2800]` frente a la banda de la línea base `[16600, 18900]`; `config.n_cal_required: 40`. Los 20 `window_p` valen 0,0196 (= 1/51, el mínimo posible), y el `p_value` 0,0392 es el mínimo alcanzable con esta línea base → **NU-8**.
13. **Inspección de `report.html`.** Es autocontenido (0 referencias http, 0 `<script>`, 4 imágenes embebidas). El texto se entiende bien en general: resumen, avisos de "Reduced detector" y "Few calibration windows", tabla de evidencias, detalles técnicos y "Assumptions and limits". Tiene detalles que confunden: `nan` en la tabla, el aviso "50 for a minimum of 40", "Verdict rule v8 + adenda · 38fdc3e", carga "400" sin unidad y referencias a BENCHMARK.md sin enlace → **NU-10, NU-11, NU-12, NU-13**.
14. **Errores de novato.** Están en los hallazgos NU-4 a NU-7 y NU-15 a NU-21, y los mensajes claros en "Lo que está bien".

## Hallazgos

| id | sev. | categoría | resumen |
|---|---|---|---|
| NU-1 | Alta | documentación | Instalación del README imposible (`git clone` de repo privado, sin PyPI, sin vía wheel/pip); los datos de ejemplo no van en el wheel ni se dice de dónde sacarlos |
| NU-2 | Media | documentación | El quickstart manda descargar `.mat` de Mendeley en vez de usar los `.npy` incluidos; su salida (`--rpm-nominal`) no coincide con la de los datos incluidos |
| NU-3 | Media | documentación | El quickstart usa `rotorscope …` sin `uv run` ni activar el venv: "no se reconoce como nombre de un cmdlet" |
| NU-4 | Media | usabilidad | `diagnose --rpm -1819` → traceback de numpy; `--rpm 0` se acepta con RuntimeWarning |
| NU-5 | Media | usabilidad | CSV europeo (`;` y coma decimal) → traceback de pandas; con `;` y punto → mensaje engañoso "non-numeric columns" |
| NU-6 | Media | usabilidad | Elegir la columna de tiempo (`--channel 0`) → traceback de sklearn sobre la covarianza |
| NU-7 | Media | usabilidad | `fit-baseline` con 3 s guarda, con exit 0 y sin nota, una línea base con la que ningún detector puede alarmar; tres umbrales de duración (2,6 / 8 / 24 s) sin explicar juntos |
| NU-8 | Media | usabilidad | p = 0,0392 es el mínimo alcanzable con 50 ventanas de calibración y nada lo dice: parece una alarma "justa" cuando es la más fuerte posible |
| NU-9 | Media | documentación | Sin `--bearing` (o en la API) el motivo es `geometry_unverified`, que confunde; la API pide `BearingGeometry` sin explicar cómo crearla; el formato JSON de rodamiento no está documentado |
| NU-10 | Media | documentación | Referencias que el usuario del wheel no puede abrir: "BENCHMARK §S9/§S7", `results/s7/report.md`, "Step 4", "PROTOCOL_v6" |
| NU-11 | Baja | usabilidad | El informe muestra `nan` en la tabla de evidencias (y "Cage nan" con 3 líneas usables) |
| NU-12 | Baja | usabilidad | Aviso "Few calibration windows (50 for a minimum of 40)" aunque 50 > 40; `n_cal_required: 40` frente a los 120 de combo |
| NU-13 | Baja | usabilidad | Se cuela español en la interfaz "en inglés": fuentes de `rotorscope bearings`, error de `--lang fr`, "v8 + adenda", ATTRIBUTION.md |
| NU-14 | Baja | documentación | `diagnosis.json` sin esquema documentado: campos duplicados, `peaks` posicionales, banda de envolvente distinta sin explicar, `unverifiable` frente a "not verifiable" |
| NU-15 | Baja | usabilidad | Una rpm mal tecleada da "WARNING: cross-machine mode: not validated (speed_outside)": el texto apunta a otra máquina, no a un error de velocidad |
| NU-16 | Baja | usabilidad | Sin `--version`; arranque lento (14–17 s las primeras veces, ~4 s después); la ayuda muestra `<bool>` en `--help` |
| NU-17 | Baja | documentación | No se dice cuánto ocupa ni cuánto tarda la instalación (440 MB, ~4 min); el quickstart está probado en 3.12 y el README dice 3.11 y 3.12 |
| NU-18 | Baja | usabilidad | Un CSV con cabecera saca un `DtypeWarning` de pandas con la ruta interna (funciona, pero asusta) |
| NU-19 | Baja | usabilidad | Los nombres de rodamiento distinguen mayúsculas (`6203zz` rechazado) |
| NU-20 | Baja | usabilidad | Error de combo con fórmula `2·3/(n_cal + 1)` y "in Python, detector=…" en la CLI; en la API, `str(e)` con α rompe `print` en una consola cp1252 redirigida |
| NU-21 | Baja | usabilidad | `fit-baseline -o base` sobrescribe una línea base existente sin avisar |

### Detalle

**NU-1 · Alta · documentación**
- Paso: README, "Quickstart (3 commands)", línea 1.
- Comando: `git clone https://github.com/juliuspani/rotorscope.git && cd rotorscope && uv sync`.
- Resultado: no se puede seguir (repo privado; tampoco hay `pip install rotorscope`). Los comandos 2 y 3 usan `examples/data/…`, que no vienen en el wheel (`pip show -f rotorscope` no lista ningún `.npy`).
- Esperaba: una vía de instalación para quien no clona (pip/wheel) y una forma de obtener los dos ficheros de ejemplo.
- Propuesta: añadir "Install: `pip install rotorscope` (or `pip install rotorscope-0.1.0-py3-none-any.whl`)" y una de dos: (a) un enlace de descarga directa a `examples/data/` en la release, o (b) incluir los dos `.npy` (2 MB) en el wheel y documentar cómo obtener su ruta. Hasta publicar, decir explícitamente que hace falta el clon.

**NU-2 · Media · documentación**
- Paso: quickstart.md §0–§2.
- Comando: `rotorscope fit-baseline H_1_0.mat --fs 42000 --channel 0 …`
- Salida: `Error: The file 'H_1_0.mat' does not exist.`
- Con los `.npy` incluidos y `--rpm-nominal 1750`: `Estimated speed: 1797.3 ± 0.7 rpm` y `state: I don't know (shaft_harmonic_overlap, weak_evidence)`. El documento muestra `1786.6 ± 2.0 rpm` y `rpm_uncertain`, y su explicación depende de ese `rpm_uncertain`.
- Esperaba: que el quickstart usara los mismos ficheros que el README (ya están en el repo) y que las salidas coincidieran.
- Propuesta: reescribir el §0 sobre `examples/data/ottawa_*.npy` (la descarga de Mendeley como opción) y regenerar las salidas mostradas con esos ficheros, o avisar de que con el recorte de 2 s la estimación sale distinta.

**NU-3 · Media · documentación**
- Paso: quickstart.md §0 (`uv venv` + `uv pip install .`) y después `rotorscope fit-baseline …`.
- Salida (PowerShell): `rotorscope : El término 'rotorscope' no se reconoce como nombre de un cmdlet…`
- Esperaba: que los comandos funcionaran tal cual tras la instalación indicada.
- Propuesta: añadir "activa el entorno: `.venv\Scripts\activate` (Windows) / `source .venv/bin/activate`", o escribir `uv run rotorscope …` como en el README.

**NU-4 · Media · usabilidad**
- Comando: `rotorscope diagnose ottawa_I_1_2_2s.npy -b base --fs 42000 --rpm -1819 … --detector rms`
- Salida: traceback completo que acaba en `ValueError: attempt to get argmax of an empty sequence` (exit 1).
- `fit-baseline` sí lo valida: `Error: 'rpm' must be a positive number…`.
- `--rpm 0` se acepta y da `RuntimeWarning: invalid value encountered in multiply` (con la ruta de `physics.py`), `validity: not_validated` y `WARNING: cross-machine mode`.
- Esperaba: el mismo mensaje de `fit-baseline` (exit 2).
- Propuesta: validar `--rpm > 0` y `--rpm-nominal > 0` en `diagnose` (es una corrección, con su test).

**NU-5 · Media · usabilidad**
- Comando: `rotorscope fit-baseline healthy_eu.csv --fs 42000 --channel 1 --rpm 1819 -o e` (CSV con `;` y coma decimal, típico de un Excel en español).
- Salida: traceback de pandas, `ParserError: Error tokenizing data. C error: Expected 2 fields in line 2, saw 3`.
- Con `;` y punto decimal: `Error: healthy_semicolon_comma.csv: there are non-numeric columns; keep only numbers (and an optional header).` Es engañoso: el problema es el separador.
- Esperaba: "CSV separado por comas con punto decimal; tu fichero parece usar ';' y ',' decimal".
- Propuesta: capturar `ParserError` y detectar `;` en la primera línea para dar un mensaje claro; documentar el formato CSV admitido (separador, decimal, cabecera opcional).

**NU-6 · Media · usabilidad**
- Comando: `rotorscope fit-baseline healthy_2col.csv --fs 42000 --channel 0 --rpm 1819 -o e` (columna 0 = tiempo).
- Salida: traceback de sklearn, `ValueError: The covariance matrix of the support data is equal to 0, try to increase support_fraction`.
- Esperaba: "la columna 0 parece un eje de tiempo (monótona creciente); elige la de vibración con --channel".
- Propuesta: capturar el error y dar un mensaje de "señal degenerada o columna equivocada"; opcionalmente, detectar una columna monótona.

**NU-7 · Media · usabilidad**
- Comando: `rotorscope fit-baseline h_3s.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o b3`.
- Salida: los cuatro detectores `cannot alarm`, `→ b3.npz + b3.json`, exit 0, **sin la "Note"** que sí aparece con 10 s. Luego `diagnose` falla.
- Con 2 s: `at least 26 are needed (≥ 2.6 s of healthy signal)`. Hay tres umbrales (2,6 s para ajustar, 8 s para un solo detector, 24 s para combo) que el usuario descubre uno a uno.
- Esperaba: un aviso del tipo "no detector can alarm with this baseline: record at least 8 s (single detector) or 24 s (combo)".
- Propuesta: imprimir esa nota cuando ningún detector puede alarmar (o salir con un código distinto de 0) y poner una tabla de duraciones mínimas en el README.

**NU-8 · Media · usabilidad**
- Paso: README, comando 3; `diagnosis.json`.
- Observado: los 20 `window_p` valen 0,0196 = 1/51 (el mínimo posible con 50 ventanas de calibración) y `p_value` = 0,0392 = 2/51, el mínimo alcanzable para la medida.
- Un novato lee "3,9 % frente a un límite del 5 %" como una alarma por los pelos, cuando es la señal más extrema que esta línea base puede dar. El aviso "Few calibration windows" lo insinúa, pero no lo dice.
- Propuesta: cuando `p_value` es el mínimo alcanzable, indicarlo ("lowest p-value this baseline can produce"), y mostrar ese suelo en los detalles técnicos.

**NU-9 · Media · documentación**
- Paso: quickstart.md, "Python API"; también la CLI sin `--bearing`.
- Salida: `True 0.0392… unknown ['geometry_unverified'] verified`; en la CLI, `state: I don't know (geometry_unverified)`.
- Esperaba: un motivo como `bearing_missing`, o que el ejemplo pasara el rodamiento.
- `inspect.signature(diagnose)` muestra `bearing: BearingGeometry | Sequence[BearingGeometry]`, y no hay ningún ejemplo de cómo obtener `6203ZZ` del catálogo en Python. La ayuda de `--bearing` admite "JSON file", pero el formato no está documentado en el README ni en el quickstart.
- Propuesta: completar el ejemplo de la API con el rodamiento (p. ej. la función del catálogo que corresponda), documentar el JSON de geometría (campos y `source` obligatoria) y aclarar en el texto del motivo que puede deberse a que no se dio ninguna geometría.

**NU-10 · Media · documentación**
- Lugares: la CLI y el informe ("See BENCHMARK §S9", "§S7") y el quickstart ("Step 4 had already found…", `results/s7/report.md`, "PROTOCOL_v6" en el docstring).
- Quien instala el wheel no tiene esos ficheros y no hay URL. "Step 4" no existe en el quickstart (es un paso interno del proyecto).
- Propuesta: usar URLs absolutas a la documentación o al repo (cuando sea público), y quitar o explicar "Step 4".

**NU-11 · Baja · usabilidad**
- `report.html`, tabla "Evidence for each part": `Ball nan 0`, `Cage nan 3` (NSK) y `Cage nan 3` (FAFNIR).
- Esperaba: "—" o "not computable (lines on shaft harmonics)". Que haya 3 líneas usables y la puntuación sea `nan` resulta contradictorio.
- Propuesta: mostrar "—" con una nota y revisar la coherencia entre `n_usable` y `score`.

**NU-12 · Baja · usabilidad**
- Informe: "⚠ Few calibration windows (50 for a minimum of 40)" y "Calibration windows (minimum…) 50 (40)". `diagnosis.json`: `config.n_cal_required: 40`, mientras que la CLI dice que combo necesita 120.
- Un aviso de "pocas" con 50 > 40 confunde.
- Propuesta: redactarlo como "close to the minimum (50; minimum 40): the alarm is strict…".

**NU-13 · Baja · usabilidad**
- `rotorscope bearings`: las fuentes están en español ("Catálogo NSK…", "aceptada por Julián…").
- `--lang fr`: `Error: --lang 'fr': opciones en, es.`
- El pie del informe dice "Verdict rule v8 + adenda · 38fdc3e" (jerga interna y hash de commit), y `examples/data/ATTRIBUTION.md` está en español.
- El README dice que todo lo público está en inglés.
- Propuesta: traducir esos textos (las fuentes pueden llevar una traducción junto a la cita original) y explicar o quitar "Verdict rule" del pie.

**NU-14 · Baja · documentación**
- `diagnosis.json` (78,6 kB):
  - `defect: "ABSTAIN"` y `state: "unknown"` dicen lo mismo;
  - `evidence.*.peaks` son listas sin nombres de campo;
  - `envelope.band: [500.0, 2800.0]`, mientras el informe dice "Envelope band of the detector 16.6–18.9 kHz" (son dos bandas con usos distintos, pero no se explica);
  - `validity` toma los valores `verified` / `unverifiable` / `not_validated`, y la documentación dice "not verifiable".
- Propuesta: una página corta "diagnosis.json fields" enlazada desde el README; usar objetos con nombre en `peaks` en una versión futura (cambio de formato → ROADMAP).

**NU-15 · Baja · usabilidad**
- `--rpm 3000` (error al teclear; la línea base es de 1819) → `validity: not_validated` y `WARNING: cross-machine mode: not validated (speed_outside)`, y la alarma sigue saliendo "YES".
- Propuesta: "speed 3000 rpm is outside the baseline range (1819 rpm): check --rpm; results not validated".

**NU-16 · Baja · usabilidad**
- `rotorscope --version` → `No such option: --version`. `--help` tarda 14–17 s las primeras veces (luego ~4 s). La ayuda muestra `<bool>` junto a `--help`.
- Propuesta: añadir `--version` (es una opción nueva, así que bajo la congelación va a ROADMAP), y documentar que el primer arranque es lento.

**NU-17 · Baja · documentación**
- Instalación: 4 min 19 s y 440 MB. Ni el README ni el quickstart lo dicen.
- Propuesta: una línea "Install size ≈ 450 MB (numpy, scipy, scikit-learn, pandas, matplotlib); ~5 min".

**NU-18 · Baja · usabilidad**
- CSV con cabecera: `…\rotorscope\io\files.py:37: DtypeWarning: Columns (0: 0, 1: 1) have mixed types…`. El resultado es correcto (mismo `data_sha256` que sin cabecera), pero el aviso parece un error.
- Propuesta: leer con `low_memory=False` o detectar la cabecera para que no salga ese aviso.

**NU-19 · Baja · usabilidad**
- `--bearing 6203zz` → `Error: --bearing '6203zz' is neither in the catalogue (…) nor a JSON file.` El mensaje es bueno, pero exige las mayúsculas exactas.
- Propuesta: aceptar el nombre sin distinguir mayúsculas, o sugerir "did you mean 6203ZZ?".

**NU-20 · Baja · usabilidad**
- El error de combo incluye `(minimum p-value = 2·3/(n_cal + 1))` y "in Python, detector="rms"" dentro de la CLI.
- En la API, `print(str(e))` en una consola Windows cp1252 redirigida rompe con `UnicodeEncodeError: 'charmap' codec can't encode character 'α'`. La CLI sí escribe bien α.
- Propuesta: mover la fórmula a la documentación y separar el mensaje de la CLI del de la API.

**NU-21 · Baja · usabilidad**
- `fit-baseline … -o base` sobrescribe `base.npz` y `base.json` sin avisar.
- Propuesta: avisar al sobrescribir (una opción `--force` sería nueva, así que va a ROADMAP).

## Lo que está bien

- Los tres comandos del README (con el wheel y los datos copiados) funcionan a la primera, en Git Bash y en PowerShell, y su salida coincide **exactamente** con la documentada (`p-value 0.0392`, `shaft_harmonic_overlap, weak_evidence`, `verified`).
- La CLI nunca cambia de detector por su cuenta y lo explica. La nota de `fit-baseline` dice qué detector sí puede alarmar.
- Mensajes de error claros y accionables (exit 2):
  - fichero inexistente;
  - falta `--fs` ("Give it with --fs (in Hz, e.g. --fs 42000)");
  - CSV de 2 columnas sin `--channel` (dice cuántas columnas hay y cuál elegir);
  - `--channel 5` inexistente;
  - NaN en la señal;
  - medida de menos de 1 s;
  - `fs` distinta de la de la línea base ("resample… or fit a baseline at this fs");
  - `--alpha 5` ("between 0 and 1 (e.g. 0.05)");
  - detector desconocido (lista las opciones);
  - rodamiento desconocido (lista el catálogo);
  - línea base inexistente (dice qué ficheros faltan y cómo crearlos);
  - `--rpm` negativo en `fit-baseline`.
- `-b base.json` se acepta igual que `-b base`. Un CSV de una columna o con cabecera numérica funciona sin tocar nada.
- Un `asset_id` distinto o una velocidad fuera de rango marcan `validity: not_validated` con un aviso visible, en vez de callarse.
- El informe HTML es un único fichero autocontenido (749 kB, sin recursos externos ni scripts). Su texto está escrito para alguien no experto ("It is not the chance that the machine will fail"). Explica la garantía marginal y la intercambiabilidad sin exagerar, y la abstención va con un motivo legible.
- Como comprobación de coherencia (no como validación, porque esos datos se solapan con la calibración), los 2 últimos segundos del fichero sano dan `Alarm: NO (p 0.824) · state: healthy`.
- `rotorscope bearings` muestra la fuente de cada geometría, y la ayuda de `--detector` resume dónde se probó cada detector.
