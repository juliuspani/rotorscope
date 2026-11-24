"""Ottawa UORED-VAFCLS (Mendeley Data, DOI 10.17632/y2px5tg92h). Conjunto de TEST: solo lo carga bench.final.

Estructura documentada (Sehri, Dumond y Bouchard, Data in Brief 49:109327, 2023):
- Ficheros brutos "{Letra}_{rodamiento}_{estado}.mat" (el artículo los escribe con guiones): letra H/I/O/B/C;
  estado 0 = sano, 1 = en desarrollo, 2 = fallo. Variable = nombre del fichero, forma (420000, 5), 42 kHz, 10 s.
- 5 columnas: acelerómetro, micrófono, velocidad (RPM), carga (N), temperatura. Formato real (auditoría 2026-11-18):
  velocidad y carga son un ESCALAR en la fila 0 y el resto de la columna son ceros.
- Rodamientos 1–5 pista interna, 6–10 externa, 11–15 bola, 16–20 jaula.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio

from rotorscope.io import Recording
from rotorscope.physics import BearingGeometry

FS = 42000.0
NOMINAL_RPM = 1750.0
NAME_RE = re.compile(r"^([HIOBC])[-_](\d{1,2})[-_]([012])$")
STATES = {0: "healthy", 1: "developing", 2: "faulty"}
FAULT_TYPES = {"I": "inner", "O": "outer", "B": "ball", "C": "cage"}
BEARING_FAULT = {**{i: "inner" for i in range(1, 6)}, **{i: "outer" for i in range(6, 11)},
                 **{i: "ball" for i in range(11, 16)}, **{i: "cage" for i in range(16, 21)}}
# Modelo por rodamiento: SOLO si la documentación lo asigna explícitamente. Vacío = verified=false (ver DATA.md).
MODEL_BY_BEARING: dict[int, str] = {}
# PROTOCOL_v7 a): velocidad registrada sin soporte espectral (results/s7_diag/, "referencia dudosa"). Se excluyen de
# toda métrica que use la velocidad registrada (identificación); siguen en detección.
DOUBTFUL_SPEED_REFERENCE = frozenset({
    "O_6_1", "H_7_0", "O_7_1", "O_7_2", "H_8_0", "O_8_1", "O_8_2", "H_11_0", "B_11_2", "H_12_0", "B_12_1", "B_12_2",
    "B_13_1", "B_13_2", "B_14_1", "B_14_2", "B_15_1", "B_15_2"})


def speed_reference_ok(file: str) -> bool:
    """False si la velocidad registrada del fichero es "referencia dudosa" (PROTOCOL_v7 a); acepta guiones o _."""
    return Path(file).stem.replace("-", "_") not in DOUBTFUL_SPEED_REFERENCE


def _read_matrix(path: Path) -> np.ndarray:
    if path.suffix.lower() == ".mat":
        m = sio.loadmat(path)
        arrays = [np.asarray(v) for k, v in m.items() if not k.startswith("__") and np.asarray(v).ndim == 2]
        arr = max(arrays, key=lambda a: a.size)
        return arr if arr.shape[0] >= arr.shape[1] else arr.T
    df = pd.read_csv(path, header=None)
    if not np.issubdtype(df.dtypes.iloc[0], np.number):
        df = pd.read_csv(path)
    return np.asarray(df.to_numpy(dtype=np.float64))


def load(path: Path) -> Recording:
    m = NAME_RE.match(path.stem)
    if m is None:
        raise ValueError(f"Nombre no reconocido: {path.name}")
    letter, bearing, state = m.group(1), int(m.group(2)), int(m.group(3))
    data = _read_matrix(path)
    rpm_file = float(data[0, 2]) if data.shape[1] >= 3 else float("nan")  # escalar en la fila 0
    rpm_ok = 1000.0 <= rpm_file <= 2500.0
    meta: dict[str, object] = {
        "bearing_id": f"ottawa-{bearing:02d}", "bearing": bearing,
        "model": MODEL_BY_BEARING.get(bearing, "unknown"), "model_verified": bearing in MODEL_BY_BEARING,
        "state": STATES[state], "fault_type": "none" if state == 0 else FAULT_TYPES[letter],
        "bearing_fault_type": BEARING_FAULT[bearing],
        "rpm": rpm_file if rpm_ok else NOMINAL_RPM, "rpm_source": "speed_channel" if rpm_ok else "nominal",
        "load_N": float(data[0, 3]) if data.shape[1] >= 4 else float("nan"),
        "n_columns": int(data.shape[1]), "file": path.name, "speed_reference_ok": speed_reference_ok(path.name),
    }
    return Recording(np.asarray(data[:, 0], dtype=np.float64), FS, meta)


def find_files(root: Path) -> dict[tuple[int, int], Path]:
    """(rodamiento, estado) → fichero. Prefiere .mat sobre .csv si existen ambos."""
    out: dict[tuple[int, int], Path] = {}
    for p in sorted(root.rglob("*")):
        m = NAME_RE.match(p.stem)
        if m and p.suffix.lower() in {".mat", ".csv"}:
            key = (int(m.group(2)), int(m.group(3)))
            if key not in out or p.suffix.lower() == ".mat":
                out[key] = p
    return out

# Geometrías candidatas (PROTOCOL_v2 §S2): no se sabe qué modelo monta cada rodamiento → se evalúan LAS DOS.
GEOMETRIES = {
    "6203ZZ": BearingGeometry(
        name="NSK 6203ZZ", n_balls=8, d_ball=6.747, d_pitch=28.5, contact_angle_deg=0.0,
        source="Catálogo NSK 6203ZZ (https://www.nsk.com/engineering/6203zz-dgbb-sr.html): Z = 8, Dw = 6,747 mm, "
               "d = 17 mm, D = 40 mm. dm = (d + D)/2 = 28,5 mm (aproximación estándar; NSK no publica dm). "
               "Ángulo 0°: rodamiento rígido de bolas radial (NSK, 'Types of Rolling Bearings').",
        verified=True,
    ),
    "FAFNIR_203KD": BearingGeometry(
        name="FAFNIR 203KD", n_balls=8, d_ball=6.77, d_pitch=28.50, contact_angle_deg=0.0,
        source="Autores del dataset (no publicada por Timken); aceptada por Julián el 2026-11-18. "
               "Timken/Fafnir NO publica el número ni el diámetro de las bolas del 203KD (catálogo Timken de "
               "rodamientos de bolas y ficha CAD 203K consultados). Fuente: artículo del dataset (Sehri et al., "
               "Data in Brief 49:109327, 2023): 8 bolas, 6,77 mm, dm 28,50 mm 'para ambos modelos'. Ángulo 0° "
               "(rodamiento rígido radial).",
        verified=True,
    ),
}
