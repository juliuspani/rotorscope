"""Scores: Rotorscope S1 y referencias, todas con la MISMA línea base, calibración y unidades."""

from __future__ import annotations

import numpy as np

from rotorscope.baseline import RobustBaseline
from rotorscope.dsp import Array
from rotorscope.features import WindowStats, protocol_features, select_band

METHODS = ["rotorscope", "rms", "kurtosis", "env_fixed"]  # S1 (no cambia)
# S3 (PROTOCOL_v3): "rms" = RMS relativo a la línea base (dividir por la mediana de la línea base no cambia el orden ni
# los p-valores); "combo" = Bonferroni de rotorscope y rms (se calcula en evaluate, no aquí).
METHODS_S3 = ["rotorscope", "rms", "combo", "kurtosis", "env_sk", "env_fixed", "xgb_source"]


def score_sets(method: str, base: WindowStats, sets: list[WindowStats], seed: int = 0,
               allowed: Array | None = None) -> list[Array]:
    """Ajusta con la línea base (si el método lo necesita) y puntúa cada conjunto. Score alto = anómalo.
    `allowed`: máscara de bandas de envolvente permitidas (PROTOCOL_v5 b); None = todas (S1–S4)."""
    if method == "rotorscope":
        rms_ref = float(np.median(base.rms))
        band = select_band(base, allowed)
        bl = RobustBaseline.fit(protocol_features(base, rms_ref, band), seed=seed)
        return [bl.score(protocol_features(s, rms_ref, band)) for s in sets]
    if method == "rms":
        return [s.rms for s in sets]
    if method == "kurtosis":
        return [s.kurtosis for s in sets]
    if method == "env_fixed":
        return [s.env_fixed for s in sets]
    if method == "env_sk":  # energía de envolvente en la banda de máxima curtosis espectral de la línea base
        band = select_band(base, allowed)
        return [s.band_env[:, band] for s in sets]
    if method == "xgb_source":
        return [s.src_score for s in sets]
    raise ValueError(method)
