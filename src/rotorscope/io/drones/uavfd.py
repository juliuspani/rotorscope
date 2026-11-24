"""UAV-FD (Zenodo 10.5281/zenodo.7648996, CC BY 4.0): hexarrotor con ArduPilot, pala astillada.

Ficheros: NO_FAULT{1..6}.mat (vuelos sanos) y FAULT_M{1..6}_{5,10}.mat (motor m con la pala astillada un 5 % o un
10 %). Cada .mat es un log de ArduPilot exportado a MATLAB: una matriz por mensaje (IMU_0..2, ESC_0..5, ...) y su
cabecera en "<MENSAJE>_label". IMU: TimeUS, GyrX/Y/Z (rad/s), AccX/Y/Z (m/s²); muestreo irregular (~385 Hz).
ESC: RPM medida por motor (~5–9 Hz). La unidad es el fichero (log); ver DATA_DRONES.md.
"""

from __future__ import annotations

import re
import warnings
from pathlib import Path

import numpy as np
import scipy.io as sio

from rotorscope.io.drones import Array, DroneRecording

NAME_RE = re.compile(r"^(?:NO_FAULT(\d)|FAULT_M(\d)_(\d+))$")
VEHICLE = "uavfd-hexarotor"
IMU_AXES = {"GyrX": "gyr_x", "GyrY": "gyr_y", "GyrZ": "gyr_z", "AccX": "acc_x", "AccY": "acc_y", "AccZ": "acc_z"}


def _labels(m: dict[str, object], msg: str) -> list[str]:
    lab = np.asarray(m[f"{msg}_label"]).ravel()
    return [str(np.asarray(x).ravel()[0]) for x in lab]


def load(path: Path) -> DroneRecording:
    mm = NAME_RE.match(path.stem)
    if mm is None:
        raise ValueError(f"Nombre no reconocido: {path.name}")
    with warnings.catch_warnings():  # el export de MATLAB repite nombres de etiquetas de texto (no se usan)
        warnings.simplefilter("ignore")
        m = sio.loadmat(path)
    li, le = _labels(m, "IMU"), _labels(m, "ESC")
    signals: dict[str, Array] = {}
    t: dict[str, Array] = {}
    fs: dict[str, float] = {}
    for i in range(3):
        a = np.asarray(m[f"IMU_{i}"], dtype=np.float64)
        g = f"imu{i}"
        t[g] = a[:, li.index("TimeUS")] * 1e-6
        fs[g] = float(1.0 / np.median(np.diff(t[g])))
        for src, dst in IMU_AXES.items():
            signals[f"{g}.{dst}"] = a[:, li.index(src)]
    rpm: dict[str, tuple[Array, Array]] = {}
    for i in range(6):
        e = np.asarray(m[f"ESC_{i}"], dtype=np.float64)
        rpm[f"esc{i}"] = (e[:, le.index("TimeUS")] * 1e-6, e[:, le.index("RPM")])
    healthy = mm.group(1) is not None
    fault: dict[str, object] = {} if healthy else {
        "rotors": [int(mm.group(2))], "type": "chipped_blade", "severity_pct": int(mm.group(3))}
    return DroneRecording(source="UAV-FD", vehicle=VEHICLE, unit=path.stem, healthy=healthy, signals=signals, t=t,
                          fs=fs, fault=fault, motor_rpm=rpm,
                          meta={"file": path.name, "irregular_sampling": True,
                                "esc_to_motor_verified": False})  # ESC_i ↔ motor M(i+1): sin documentar


def find_files(root: Path) -> list[Path]:
    return sorted(p for p in root.glob("*.mat") if NAME_RE.match(p.stem))
