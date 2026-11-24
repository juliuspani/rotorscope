"""Datos de drones (Paso 8, experimental): estructura común y partición por unidad.

La unidad independiente es el vuelo (UAV-FD, PADRE) o el experimento (DronePropB), nunca el segmento: toda partición
se hace por unidad (`split_units`) y los segmentos heredan la partición de su unidad (`segment_partition`).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

Array = NDArray[np.float64]


@dataclass
class DroneRecording:
    """Un vuelo o experimento.

    signals: canal ("grupo.eje", p. ej. "imu0.acc_x") → serie; t: grupo → tiempos (s) de sus muestras;
    fs: grupo → frecuencia de muestreo nominal (Hz; en UAV-FD, la mediana de 1/Δt, porque el muestreo es irregular);
    motor_rpm: motor → (t, rpm) si la velocidad se mide (vacío si no); fault: rotor(es), tipo y severidad (vacío si
    sano). Lo que no documenta la fuente lleva un "*_verified": False en meta."""

    source: str
    vehicle: str
    unit: str
    healthy: bool
    signals: dict[str, Array]
    t: dict[str, Array]
    fs: dict[str, float]
    fault: dict[str, object] = field(default_factory=dict)
    motor_rpm: dict[str, tuple[Array, Array]] = field(default_factory=dict)
    meta: dict[str, object] = field(default_factory=dict)


def split_units(units: Sequence[str], parts: dict[str, float], seed: int) -> dict[str, str]:
    """Asigna cada unidad (vuelo o experimento) a UNA partición, con las fracciones dadas (suman 1).

    Reparto determinista: se barajan las unidades con la semilla y se cortan por las fracciones acumuladas."""
    if not np.isclose(sum(parts.values()), 1.0):
        raise ValueError("las fracciones deben sumar 1")
    uniq = sorted(set(units))
    order = np.random.default_rng(seed).permutation(len(uniq))
    cuts = np.round(np.cumsum(list(parts.values())) * len(uniq)).astype(int)
    out: dict[str, str] = {}
    start = 0
    for name, stop in zip(parts, cuts, strict=True):
        for i in order[start:stop]:
            out[uniq[i]] = name
        start = int(stop)
    return out


def segment_partition(segment_units: Sequence[str], assignment: dict[str, str]) -> list[str]:
    """Partición de cada segmento = la de su unidad. Error si algún segmento es de una unidad sin asignar."""
    missing = sorted(set(segment_units) - set(assignment))
    if missing:
        raise ValueError(f"segmentos de unidades sin partición: {missing[:5]}")
    return [assignment[u] for u in segment_units]
