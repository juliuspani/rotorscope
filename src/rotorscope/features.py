"""Features por ventana del protocolo S1.

Se calculan en dos fases:
1. `raw_window_stats`: magnitudes por ventana que NO dependen de la línea base (se calculan una vez por grabación).
2. `protocol_features`: transforma esas magnitudes con la línea base (RMS relativo, banda elegida con la línea base).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import signal as sps
from scipy import stats as sst

from rotorscope.dsp import Array, amplitude_spectrum, band_envelope_stats, bandpass, candidate_bands, frame

FIXED_ENV_BAND = (2000.0, 5000.0)  # banda fija de la referencia "energía de envolvente" (válida con fs ≥ 12 kHz)
N_HARMONICS = 5
HARMONIC_TOL_HZ = 5.0

FEATURE_NAMES = ["log_rms_rel", "log_kurtosis", "log_crest", "max_spectral_kurtosis", "log_env_energy_sel",
                 "log_harmonic_fraction"]


@dataclass
class WindowStats:
    """Magnitudes por ventana (cada array tiene longitud n_ventanas; las de banda, forma (n, n_bandas))."""

    rms: Array
    kurtosis: Array
    crest: Array
    band_sk: Array
    band_env: Array
    harmonic_fraction: Array
    env_fixed: Array


def _band_env_matrix(x: Array, fs: float, band: tuple[float, float], win_s: float) -> Array:
    xb = bandpass(x, fs, band)
    return frame(np.abs(sps.hilbert(xb)), fs, win_s)


def raw_window_stats(x: Array, fs: float, f_shaft: float, win_s: float) -> WindowStats:
    w = frame(x, fs, win_s)
    wc = w - w.mean(axis=1, keepdims=True)
    rms = np.sqrt(np.mean(wc**2, axis=1))
    kurt = sst.kurtosis(wc, axis=1, fisher=False)
    crest = np.max(np.abs(wc), axis=1) / rms
    bands = candidate_bands(fs)
    sks, envs = [], []
    for b in bands:
        sk, en = band_envelope_stats(_band_env_matrix(x, fs, b, win_s), fs)
        sks.append(sk)
        envs.append(en)
    _, env_fixed = band_envelope_stats(_band_env_matrix(x, fs, FIXED_ENV_BAND, win_s), fs)
    nfft = int(fs)  # rejilla de 1 Hz
    harm = np.empty(len(w))
    for i, wi in enumerate(w):
        f, a = amplitude_spectrum(wi, fs, nfft=max(nfft, len(wi)))
        p = a**2
        tot = p[(f >= 10.0) & (f <= (N_HARMONICS + 0.5) * f_shaft)].sum()
        on = np.zeros_like(f, dtype=bool)
        for k in range(1, N_HARMONICS + 1):
            on |= np.abs(f - k * f_shaft) <= HARMONIC_TOL_HZ
        harm[i] = p[on].sum() / tot
    return WindowStats(rms, kurt, crest, np.stack(sks, 1), np.stack(envs, 1), harm, env_fixed)


def select_band(baseline: WindowStats) -> int:
    """Banda de envolvente elegida con la línea base: la de mayor curtosis espectral mediana (sin etiquetas)."""
    return int(np.argmax(np.median(baseline.band_sk, axis=0)))


def subset(s: WindowStats, idx: Array | slice) -> WindowStats:
    return WindowStats(*(getattr(s, f)[idx] for f in WindowStats.__dataclass_fields__))


def concat(parts: list[WindowStats]) -> WindowStats:
    return WindowStats(*(np.concatenate([getattr(p, f) for p in parts]) for f in WindowStats.__dataclass_fields__))


def protocol_features(s: WindowStats, rms_ref: float, band: int) -> Array:
    """Matriz (n, 6) de features adimensionales; columnas en FEATURE_NAMES."""
    eps = 1e-12
    return np.column_stack([
        np.log(s.rms / rms_ref),
        np.log(s.kurtosis),
        np.log(s.crest),
        np.max(s.band_sk, axis=1),
        np.log(s.band_env[:, band] + eps),
        np.log(s.harmonic_fraction + eps),
    ])
