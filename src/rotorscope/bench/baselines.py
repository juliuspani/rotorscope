"""Scores: Rotorscope S1 y referencias, todas con la MISMA línea base, calibración y unidades."""

from __future__ import annotations

import numpy as np

from rotorscope.baseline import RobustBaseline
from rotorscope.dsp import Array
from rotorscope.features import WindowStats, protocol_features, select_band

METHODS = ["rotorscope", "rms", "kurtosis", "env_fixed"]


def score_sets(method: str, base: WindowStats, sets: list[WindowStats], seed: int = 0) -> list[Array]:
    """Ajusta con la línea base (si el método lo necesita) y puntúa cada conjunto. Score alto = anómalo."""
    if method == "rotorscope":
        rms_ref = float(np.median(base.rms))
        band = select_band(base)
        bl = RobustBaseline.fit(protocol_features(base, rms_ref, band), seed=seed)
        return [bl.score(protocol_features(s, rms_ref, band)) for s in sets]
    if method == "rms":
        return [s.rms for s in sets]
    if method == "kurtosis":
        return [s.kurtosis for s in sets]
    if method == "env_fixed":
        return [s.env_fixed for s in sets]
    raise ValueError(method)
