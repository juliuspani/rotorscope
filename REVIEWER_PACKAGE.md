# Rotorscope — paquete para revisores / reviewer package

[Español](#español) · [English](#english)

---

## Español

### Qué es
Rotorscope es un motor open source (MIT) de diagnóstico de maquinaria rotativa por vibración. Da una alarma calibrada
contra la historia sana de la propia máquina (p-valor conformal, con sus hipótesis), muestra la evidencia física
(espectro de envolvente y frecuencias de defecto) y dice "no lo sé" con su motivo cuando la evidencia no basta.

### Cómo acceder mientras el repositorio es privado
Elige una de las dos opciones (Julián te dirá cuál te ha enviado):
1. **Invitación como colaborador de solo lectura** en GitHub (permiso *Read*). Acepta la invitación del correo y
   clona el repositorio; la documentación está en `docs/` y se lee directamente en GitHub.
2. **Sin cuenta de GitHub**: un zip con el wheel (`rotorscope-0.1.0-py3-none-any.whl`), los dos ficheros de ejemplo
   (`ottawa_H_1_0.npy`, `ottawa_I_1_2_2s.npy`, recorte de Ottawa con licencia CC BY 4.0) y la documentación en PDF/HTML
   (README, BENCHMARK, MODEL_CARD).

Requisitos: Python 3.11 o 3.12; unos 600 MB de disco para las dependencias; la instalación tarda unos minutos.

### 3 comandos para probarlo
Con el wheel (en una carpeta con los dos `.npy`; mejor dentro de un entorno virtual nuevo):
```bash
pip install rotorscope-0.1.0-py3-none-any.whl
rotorscope fit-baseline ottawa_H_1_0.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o base
rotorscope diagnose ottawa_I_1_2_2s.npy -b base --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json --html report.html
```
Con el repositorio: los mismos dos últimos comandos con `uv run` delante, tras
`git clone https://github.com/juliuspani/rotorscope.git && cd rotorscope && uv sync` (rutas `examples/data/…`).
Abre `report.html` en el navegador. Con tus propios ficheros: CSV, WAV, MAT o NPY (`rotorscope --help`).

### Qué mirar (15–30 min)
- **El informe** (`report.html`): ¿se entiende sin ayuda? ¿Es honesto el "no lo sé" sobre la pieza?
- **README** (cuadrícula de 4 figuras y "What makes it different — and its caveats").
- **BENCHMARK.md**: los veredictos de falsas alarmas (cinco niveles, con IC por unidad) y lo que **no** se ha
  demostrado. Solo hay validación en laboratorio (mismo banco y bancos distintos), nunca en planta.
- **MODEL_CARD.md** y `docs/hipotesis.md`: hipótesis (intercambiabilidad, misma máquina, misma condición) y límites.

### 5 preguntas (contesta en el orden que quieras; con 2 líneas por pregunta basta)
1. **¿Usarías esto?** ¿En qué situación, o por qué no?
2. **¿Qué falta para un piloto** en una máquina real (datos, integración, informes, certificaciones…)?
3. **¿Son razonables las hipótesis?** (línea base sana de la misma máquina, intercambiabilidad, misma velocidad y
   carga, geometrías con fuente o abstención).
4. **¿Qué formato tienen tus datos?** (sensor, frecuencia de muestreo, duración, fichero, ¿hay tacómetro?).
5. **¿Qué te sobra?** (texto, opciones, figuras o pasos que no aportan).

Tus respuestas se guardan de forma anónima (ver `feedback/README.md`): ni tu nombre ni tu empresa aparecerán en el
repositorio.

---

## English

### What it is
Rotorscope is an open-source (MIT) vibration-diagnostics engine for rotating machinery. It raises an alarm calibrated
against the machine's own healthy history (a conformal p-value, with its assumptions), shows the physical evidence
(envelope spectrum and defect frequencies), and says "I don't know", with the reason, when the evidence is not enough.

### How to get access while the repository is private
One of two options (Julián will tell you which one you received):
1. **Read-only collaborator invitation** on GitHub (*Read* permission). Accept the e-mail invitation and clone the
   repository; the documentation is in `docs/` and reads directly on GitHub.
2. **No GitHub account needed**: a zip with the wheel (`rotorscope-0.1.0-py3-none-any.whl`), the two example files
   (`ottawa_H_1_0.npy`, `ottawa_I_1_2_2s.npy`, an excerpt of the Ottawa dataset, CC BY 4.0) and the documentation as
   PDF/HTML (README, BENCHMARK, MODEL_CARD).

Requirements: Python 3.11 or 3.12; about 600 MB of disk for the dependencies; installing takes a few minutes.

### 3 commands to try it
With the wheel (in a folder holding the two `.npy` files; ideally inside a fresh virtual environment):
```bash
pip install rotorscope-0.1.0-py3-none-any.whl
rotorscope fit-baseline ottawa_H_1_0.npy --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 -o base
rotorscope diagnose ottawa_I_1_2_2s.npy -b base --fs 42000 --rpm 1819 --load 400 --asset-id ottawa-01 --bearing 6203ZZ --bearing FAFNIR_203KD --detector rms -o diagnosis.json --html report.html
```
From the repository: the last two commands prefixed with `uv run`, after
`git clone https://github.com/juliuspani/rotorscope.git && cd rotorscope && uv sync` (paths `examples/data/…`).
Open `report.html` in a browser. With your own files: CSV, WAV, MAT or NPY (`rotorscope --help`).

### What to look at (15–30 min)
- **The report** (`report.html`): is it clear without help? Is the "I don't know" about the part honest?
- **README** (the 4-figure grid and "What makes it different — and its caveats").
- **BENCHMARK.md**: the false-alarm verdicts (five levels, with per-unit confidence intervals) and what has **not**
  been shown. Validation is lab-only (same rig and different rigs), never on a plant.
- **MODEL_CARD.md** and `docs/hipotesis.md` (Spanish): assumptions (exchangeability, same machine, same operating
  condition) and limits.

### 5 questions (any order; two lines each is plenty)
1. **Would you use this?** In which situation — or why not?
2. **What is missing for a pilot** on a real machine (data, integration, reports, certification…)?
3. **Are the assumptions reasonable?** (healthy baseline from the same machine, exchangeability, same speed and load,
   bearing geometries with a source or abstention).
4. **What format is your data in?** (sensor, sampling rate, duration, file type, is there a tachometer?).
5. **What would you remove?** (text, options, figures or steps that add nothing).

Your answers are stored anonymously (see `feedback/README.md`): neither your name nor your company will appear in the
repository.
