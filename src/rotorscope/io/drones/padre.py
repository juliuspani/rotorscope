"""PADRE (github.com/AeroLabPUT/UAV_measurement_data; Puchalski et al., J Intell Robot Syst 110:74, 2024).

Dos cuadricópteros en X con 4 IMU, una por brazo (rotores A, B, C, D), a 500 Hz, en vuelo (artículo, §3–4):
- Parrot Bebop 2 (laboratorio): Raw_data/Bebop2_16g_1kdps_raw_ABCD.csv, una línea por muestra con 24 enteros de 16
  bits en hexadecimal (byte alto y bajo) en el orden A_ax, A_ay, A_az, A_gx, A_gy, A_gz, B_..., D_gz. ±16 g y
  ±1000 dps. Código por rotor: 0 sano, 1 borde astillado, 2 punta doblada, 3 punta cortada, 4 doblada + cortada
  (Readme de Raw_data).
- 3DR Solo (exterior): Range_data/Solo_ACCEL_16g_GYRO_2kdps_range_ABCD.csv, ya en g y dps (cabecera + 24 columnas).
  Código: 0 sano, 1 pérdida de 1 cm de punta, 2 pérdida de 2 cm (artículo, §4.1.2). Los Raw_data binarios del Solo
  tienen 68 bytes por línea, que no cuadran con el formato descrito (60 bytes): no se usan.
Conversión del Bebop = la del repositorio: (raw + 0,5)·rango/32768 (verificada contra su Range_data, 2026-11-24).
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from rotorscope.io.drones import Array, DroneRecording

FS = 500.0
ROTORS = "ABCD"
AXES = ("acc_x", "acc_y", "acc_z", "gyr_x", "gyr_y", "gyr_z")
BEBOP_RE = re.compile(r"^Bebop2_16g_1kdps_raw_([0-4]{4})$")
SOLO_RE = re.compile(r"^Solo_ACCEL_16g_GYRO_2kdps_range_([0-2]{4})$")
FAULTS = {"bebop2": {1: "chipped_edge", 2: "bent_tip", 3: "cut_tip", 4: "bent_and_cut_tip"},
          "solo": {1: "tip_loss_1cm", 2: "tip_loss_2cm"}}
BEBOP_RANGE = np.tile([16.0] * 3 + [1000.0] * 3, 4)  # ±16 g, ±1000 dps por eje, 4 IMU


def bebop_matrix(text: str) -> Array:
    """Líneas hex de 96 caracteres → (n, 24) en g y dps."""
    lines = text.split()
    raw = np.frombuffer(bytes.fromhex("".join(lines)), dtype=">i2").reshape(len(lines), 24).astype(np.float64)
    return np.asarray((raw + 0.5) * BEBOP_RANGE / 32768.0, dtype=np.float64)


def load(path: Path) -> DroneRecording:
    mb, ms = BEBOP_RE.match(path.stem), SOLO_RE.match(path.stem)
    if mb is not None:
        vehicle, code, data = "bebop2", mb.group(1), bebop_matrix(path.read_text(encoding="ascii"))
    elif ms is not None:
        vehicle, code = "solo", ms.group(1)
        data = pd.read_csv(path).to_numpy(dtype=np.float64)
    else:
        raise ValueError(f"Nombre no reconocido: {path.name}")
    signals: dict[str, Array] = {}
    for r, rotor in enumerate(ROTORS):
        for a, ax in enumerate(AXES):
            signals[f"imu{rotor}.{ax}"] = data[:, 6 * r + a]
    n = data.shape[0]
    t = {f"imu{rotor}": np.arange(n) / FS for rotor in ROTORS}
    faulty = {ROTORS[i]: FAULTS[vehicle][int(c)] for i, c in enumerate(code) if c != "0"}
    fault: dict[str, object] = {"rotors": list(faulty), "type_by_rotor": faulty, "code": code} if faulty else {}
    return DroneRecording(source="PADRE", vehicle=f"padre-{vehicle}", unit=f"{vehicle}_{code}", healthy=not faulty,
                          signals=signals, t=t, fs={f"imu{rotor}": FS for rotor in ROTORS}, fault=fault,
                          meta={"file": path.name, "units": {"acc": "g", "gyr": "dps"}})


def find_files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.csv") if BEBOP_RE.match(p.stem) or SOLO_RE.match(p.stem))
