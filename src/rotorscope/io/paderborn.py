"""Paderborn — KAt Bearing DataCenter (Universität Paderborn). Conjunto de TEST del Paso 4: solo lo carga bench.final.

Fuente y documentación (ver DATA.md §3):
- Descarga oficial sin registro: https://groups.uni-paderborn.de/kat/BearingDataCenter/ (un .rar por rodamiento).
- Lessmeier, Kimotho, Zimmer y Sextro, "Condition Monitoring of Bearing Damage in Electromechanical Drive Systems by
  Using Motor Current Signals of Electric Motors: A Benchmark Data Set for Data-Driven Classification", PHM Society
  European Conference 2016 (tablas 4, 5, 6 y 7). Licencia: CC BY-NC 4.0 (uso académico no comercial, con cita).
- Ficheros "{condición}_{código}_{n}.mat", n = 1..20 mediciones de ≈ 4 s por condición. Variable = nombre del fichero,
  struct con Y = canales: force, phase_current_1/2, speed (rpm, 4 kHz), temp_2_bearing_module, torque,
  vibration_1 (aceleración del alojamiento, 64 kHz). Hoja de datos por rodamiento ({código}.pdf) con la geometría.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import scipy.io as sio

from rotorscope.io import Recording
from rotorscope.physics import BearingGeometry

FS = 64000.0
CONDITIONS = {  # PHME 2016, tabla 6: velocidad (rpm), par de carga (Nm), fuerza radial (N)
    "N15_M07_F10": (1500.0, 0.7, 1000.0),
    "N09_M07_F10": (900.0, 0.7, 1000.0),
    "N15_M01_F10": (1500.0, 0.1, 1000.0),
    "N15_M07_F04": (1500.0, 0.7, 400.0),
}
NAME_RE = re.compile(r"^(N\d\d_M\d\d_F\d\d)_(K[0-9AIB]\d{2,3})_(\d{1,2})$")

HEALTHY = ["K001", "K002", "K003", "K004", "K005", "K006"]
# Daño artificial (tabla 4): código → (componente, nivel de extensión, método)
ARTIFICIAL = {
    "KA01": ("outer", 1, "EDM"), "KA03": ("outer", 2, "electric engraver"), "KA05": ("outer", 1, "electric engraver"),
    "KA06": ("outer", 2, "electric engraver"), "KA07": ("outer", 1, "drilling"), "KA08": ("outer", 2, "drilling"),
    "KA09": ("outer", 2, "drilling"), "KI01": ("inner", 1, "EDM"), "KI03": ("inner", 1, "electric engraver"),
    "KI05": ("inner", 1, "electric engraver"), "KI07": ("inner", 2, "electric engraver"),
    "KI08": ("inner", 2, "electric engraver"),
}
# Daño real por ensayo de vida acelerado (tabla 5): código → (componente, nivel, modo). "multiple" = KB (IR y OR).
REAL = {
    "KA04": ("outer", 1, "fatigue: pitting"), "KA15": ("outer", 1, "plastic deform.: indentations"),
    "KA16": ("outer", 2, "fatigue: pitting"), "KA22": ("outer", 1, "fatigue: pitting"),
    "KA30": ("outer", 1, "plastic deform.: indentations"), "KB23": ("multiple", 2, "fatigue: pitting, IR (+OR)"),
    "KB24": ("multiple", 3, "fatigue: pitting, IR (+OR)"), "KB27": ("multiple", 1, "plastic deform.: OR + IR"),
    "KI04": ("inner", 1, "fatigue: pitting"), "KI14": ("inner", 1, "fatigue: pitting"),
    "KI16": ("inner", 3, "fatigue: pitting"), "KI17": ("inner", 1, "fatigue: pitting"),
    "KI18": ("inner", 2, "fatigue: pitting"), "KI21": ("inner", 1, "fatigue: pitting"),
}
ALL_CODES = HEALTHY + list(ARTIFICIAL) + list(REAL)
# Auditoría (scripts/audit_paderborn.py, 2026-11-18): este fichero no se puede leer (scipy: "Expecting matrix here").
UNREADABLE = {("KA08", "N15_M01_F10", 2)}


def bearing_info(code: str) -> dict[str, object]:
    """Clase del rodamiento según la documentación oficial: sano / artificial / real, componente y nivel."""
    if code in HEALTHY:
        return {"damage": "healthy", "component": "none", "level": 0, "mode": "-"}
    if code in ARTIFICIAL:
        comp, lvl, mode = ARTIFICIAL[code]
        return {"damage": "artificial", "component": comp, "level": lvl, "mode": mode}
    if code in REAL:
        comp, lvl, mode = REAL[code]
        return {"damage": "real", "component": comp, "level": lvl, "mode": mode}
    raise KeyError(f"Código de rodamiento no documentado: {code}")


def _channel(Y: np.ndarray, name: str) -> np.ndarray:
    for i in range(Y.shape[1]):
        if str(np.ravel(Y[0, i]["Name"])[0]) == name:
            return np.asarray(Y[0, i]["Data"], dtype=np.float64).ravel()
    raise KeyError(f"Canal {name} no encontrado")


def load(path: Path) -> Recording:
    """Vibración (64 kHz) de una medición; rpm = mediana del canal de velocidad (se registra también la nominal)."""
    m = NAME_RE.match(path.stem)
    if m is None:
        raise ValueError(f"Nombre no reconocido: {path.name}")
    cond, code, n = m.group(1), m.group(2), int(m.group(3))
    mat = sio.loadmat(path)
    keys = [k for k in mat if not k.startswith("__")]
    if len(keys) != 1:
        raise ValueError(f"{path.name}: se esperaba una variable, hay {keys}")
    s = mat[keys[0]][0, 0]
    Y = s["Y"]
    x = _channel(Y, "vibration_1")
    speed = _channel(Y, "speed")
    rpm_nominal = CONDITIONS[cond][0]
    rpm_reg = float(np.median(speed))
    rpm_ok = abs(rpm_reg - rpm_nominal) <= 0.05 * rpm_nominal
    meta: dict[str, object] = {
        "bearing_id": f"paderborn-{code}", "code": code, "condition": cond, "measurement": n,
        **bearing_info(code), "rpm": rpm_reg if rpm_ok else rpm_nominal,
        "rpm_source": "speed_channel" if rpm_ok else "nominal", "rpm_registered": rpm_reg, "rpm_nominal": rpm_nominal,
        "rpm_std": float(np.std(speed)),  # fluctuación de la velocidad medida (PROTOCOL_v5 c)
        "torque_Nm": float(np.median(_channel(Y, "torque"))), "force_N": float(np.median(_channel(Y, "force"))),
        "variable": keys[0], "file": path.name, "n_samples": len(x),
    }
    return Recording(x, FS, meta)


def find_files(root: Path) -> dict[tuple[str, str, int], Path]:
    """(código, condición, nº de medición) → fichero."""
    out: dict[tuple[str, str, int], Path] = {}
    for p in sorted(root.rglob("*.mat")):
        m = NAME_RE.match(p.stem)
        if m:
            out[(m.group(2), m.group(1), int(m.group(3)))] = p
    return out


# Geometría: hoja de datos de CADA rodamiento ({código}.pdf, incluida en su .rar). Auditadas las 32 (DATA.md §3):
# todas 6203, 8 elementos rodantes de 6,75 mm y ángulo nominal 0°; diámetro primitivo 29,05 mm (IBU y MTK) o 28,55 mm
# (FAG: KA04, KA15, KB24, KB27, KI16, KI21).
FAG = {"KA04", "KA15", "KB24", "KB27", "KI16", "KI21"}
_SOURCE = ("Hoja de datos del rodamiento en el KAt Bearing DataCenter ({código}.pdf dentro de {código}.rar, "
           "https://groups.uni-paderborn.de/kat/BearingDataCenter/): 'Number of rolling elements 8', 'Rolling element "
           "diameter 6.75 mm', 'Nominal pressure angle 0', 'Pitch circle diameter {dm} mm'.")
GEOMETRY = BearingGeometry(name="6203 IBU/MTK (hojas de datos de Paderborn)", n_balls=8, d_ball=6.75, d_pitch=29.05,
                           contact_angle_deg=0.0, source=_SOURCE.replace("{dm}", "29.05"), verified=True)
GEOMETRY_FAG = BearingGeometry(name="6203 FAG (hojas de datos de Paderborn)", n_balls=8, d_ball=6.75, d_pitch=28.55,
                               contact_angle_deg=0.0, source=_SOURCE.replace("{dm}", "28.55"), verified=True)


def geometry(code: str) -> BearingGeometry:
    """Geometría verificada del rodamiento `code` según su hoja de datos."""
    if code not in ALL_CODES:
        raise KeyError(code)
    return GEOMETRY_FAG if code in FAG else GEOMETRY
