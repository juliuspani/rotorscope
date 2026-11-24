"""DronePropB (Mendeley Data 10.17632/xkvfjmm8zg, CC BY 4.0): ensayos en tierra de drones comerciales con hélices
defectuosas (KFUPM, 2024). Sin artículo de datos localizado (2026-11-24).

Cada .mat: AccData (acelerómetro piezo, 1 eje, `samplingRate` = 10 000 Hz), IMUData (3 ejes, 1000 Hz; falta en
F0_SV0_SP0_C4_*) y BatteryVolt (1000 Hz). Nombre F{f}_SV{s}_SP{p}_C{c}[_R{r}]. La descripción de Mendeley nombra
cuatro factores (dron, tipo de fallo, severidad y velocidad); la correspondencia F = tipo (0 = sano), SV = severidad,
SP = velocidad y C = dron se INFIERE del patrón de nombres: codes_verified=False hasta tener la documentación. No se
dice qué rotor tiene la hélice defectuosa ni se mide la velocidad del motor.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import scipy.io as sio

from rotorscope.io.drones import Array, DroneRecording

NAME_RE = re.compile(r"^F(\d)_SV(\d)_SP(\d)_C(\d)(?:_R(\d))?$")


def load(path: Path) -> DroneRecording:
    mm = NAME_RE.match(path.stem)
    if mm is None:
        raise ValueError(f"Nombre no reconocido: {path.name}")
    f, sv, sp, c = (int(mm.group(i)) for i in range(1, 5))
    m = sio.loadmat(path, squeeze_me=True, struct_as_record=False)
    acc = m["AccData"]
    fs_p = float(acc.samplingRate)
    signals: dict[str, Array] = {"piezo.acc": np.asarray(acc.Vib_Data, dtype=np.float64).ravel()}
    t: dict[str, Array] = {"piezo": np.arange(len(signals["piezo.acc"])) / fs_p}
    fs = {"piezo": fs_p}
    if "IMUData" in m:
        imu = m["IMUData"]
        v = np.atleast_2d(np.asarray(imu.Vib_Data, dtype=np.float64))
        for i, ax in enumerate(("x", "y", "z")):
            signals[f"imu.acc_{ax}"] = v[i]
        fs["imu"] = float(imu.samplingRate)
        t["imu"] = np.arange(v.shape[1]) / fs["imu"]
        signals["battery.volt"] = np.asarray(m["BatteryVolt"], dtype=np.float64).ravel()
        t["battery"], fs["battery"] = t["imu"], fs["imu"]
    fault: dict[str, object] = {} if f == 0 else {"type_code": f, "severity_code": sv, "rotors": "unknown"}
    return DroneRecording(source="DronePropB", vehicle=f"dronepropb-C{c}", unit=path.stem, healthy=f == 0,
                          signals=signals, t=t, fs=fs, fault=fault,
                          meta={"file": path.name, "speed_code": sp, "repetition": mm.group(5),
                                "codes_verified": False, "date": str(acc.DATE)})


def find_files(root: Path) -> list[Path]:
    return sorted(p for p in root.glob("*.mat") if NAME_RE.match(p.stem))
