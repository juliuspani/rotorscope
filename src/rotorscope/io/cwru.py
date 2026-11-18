"""CWRU Bearing Data Center, 12 kHz drive end (solo desarrollo).

Auditoría (ver DATA.md): los ficheros "normal" 97–100 son coherentes con fs = 48 kHz (picos 1x/2x en la velocidad
registrada solo con 48 kHz); se remuestrean a 12 kHz con resample_poly(1, 4). 99.mat contiene también las variables
de 98; se usa siempre la variable cuyo número coincide con el fichero. 98.mat no trae RPM: se usa la nominal de CWRU.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import scipy.io as sio
from scipy import signal as sps

from rotorscope.io import Recording
from rotorscope.physics import BearingGeometry

FS = 12000.0
NORMAL_FS = 48000.0
NOMINAL_RPM = {0: 1797.0, 1: 1772.0, 2: 1750.0, 3: 1730.0}  # CWRU, tabla de cargas del motor
FILES: dict[str, list[int]] = {
    "normal": [97, 98, 99, 100],
    "IR007": [105, 106, 107, 108], "B007": [118, 119, 120, 121], "OR007": [130, 131, 132, 133],
    "IR014": [169, 170, 171, 172], "B014": [185, 186, 187, 188], "OR014": [197, 198, 199, 200],
    "IR021": [209, 210, 211, 212], "B021": [222, 223, 224, 225], "OR021": [234, 235, 236, 237],
}
# Fuente: https://engineering.case.edu/bearingdatacenter/bearing-information (6205-2RS JEM SKF, drive end).
DEFECT_MULTIPLES = {"BPFI": 5.4152, "BPFO": 3.5848, "FTF": 0.39828, "BSF": 4.7135}  # "BSF" de CWRU = 2·BSF clásico
FAULT_TYPES = {"normal": "none", "IR": "inner", "OR": "outer", "B": "ball"}


def load(path: Path, cls: str, load_hp: int) -> Recording:
    n = int(path.stem)
    m = sio.loadmat(path)
    x = np.asarray(m[f"X{n:03d}_DE_time"], dtype=np.float64).ravel()
    rpm_key = f"X{n:03d}RPM"
    rpm = float(np.ravel(m[rpm_key])[0]) if rpm_key in m else NOMINAL_RPM[load_hp]
    fs = FS
    if cls == "normal":
        x = sps.resample_poly(x, 1, 4)
    prefix = cls.rstrip("0123456789")
    meta: dict[str, object] = {
        "bearing_id": f"cwru-{cls}-{load_hp}hp", "model": "6205-2RS JEM SKF",
        "state": "healthy" if cls == "normal" else "fault", "fault_type": FAULT_TYPES[prefix],
        "rpm": rpm, "rpm_source": "file" if rpm_key in m else "nominal", "load_hp": load_hp, "file": path.name,
    }
    return Recording(x, fs, meta)


def load_all(root: Path) -> list[Recording]:
    return [load(root / f"{n}.mat", cls, hp) for cls, nums in FILES.items() for hp, n in enumerate(nums)]

# Geometría verificada: d y D de la página de CWRU; n = 9 y ángulo 0° reproducen los múltiplos publicados por CWRU
# (BPFO 3,5848, BPFI 5,4152, FTF 0,39828, 2·BSF 4,7135) con error < 1e-3 (tests/test_dsp.py).
GEOMETRY = BearingGeometry(
    name="6205-2RS JEM SKF (CWRU DE)", n_balls=9, d_ball=0.3126, d_pitch=1.537, contact_angle_deg=0.0,
    source="https://engineering.case.edu/bearingdatacenter/bearing-information (d, D y múltiplos de defecto; "
           "n = 9 y 0° reproducen los múltiplos publicados)",
    verified=True,
)
