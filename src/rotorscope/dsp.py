"""Procesado de señal: ventanas, espectro, envolvente (Hilbert), curtosis espectral por bandas."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray
from scipy import signal as sps

Array = NDArray[np.float64]


def frame(x: Array, fs: float, win_s: float) -> Array:
    """Ventanas sin solape de win_s segundos. Descarta la cola incompleta. Forma (n_ventanas, L)."""
    n = int(round(win_s * fs))
    k = len(x) // n
    return np.asarray(x[: k * n], dtype=np.float64).reshape(k, n)


def amplitude_spectrum(x: Array, fs: float, nfft: int | None = None) -> tuple[Array, Array]:
    """Espectro de amplitud de un solo lado con ventana de Hann (amplitud de una senoide ≈ su pico)."""
    x = np.asarray(x, dtype=np.float64) - np.mean(x)
    w = np.hanning(len(x))
    nfft = nfft or len(x)
    spec = np.abs(np.fft.rfft(x * w, n=nfft)) * 2.0 / np.sum(w)
    return np.asarray(np.fft.rfftfreq(nfft, 1.0 / fs), dtype=np.float64), np.asarray(spec, dtype=np.float64)


def bandpass(x: Array, fs: float, band: tuple[float, float], order: int = 4) -> Array:
    lo, hi = band
    sos = sps.butter(order, [lo, min(hi, 0.99 * fs / 2)], btype="bandpass", fs=fs, output="sos")
    return np.asarray(sps.sosfiltfilt(sos, x), dtype=np.float64)


def envelope(x: Array, fs: float, band: tuple[float, float] | None = None) -> Array:
    """Envolvente |señal analítica| (Hilbert), opcionalmente tras un filtro paso banda."""
    xb = bandpass(x, fs, band) if band is not None else np.asarray(x, dtype=np.float64) - np.mean(x)
    return np.asarray(np.abs(sps.hilbert(xb)), dtype=np.float64)


def envelope_spectrum(x: Array, fs: float, band: tuple[float, float] | None = None) -> tuple[Array, Array]:
    """Espectro de amplitud de la envolvente (sin su media)."""
    return amplitude_spectrum(envelope(x, fs, band), fs)


def candidate_bands(fs: float, n_bands: int = 8, f_lo: float = 500.0) -> list[tuple[float, float]]:
    """Bandas contiguas de igual anchura entre f_lo y 0,9·fs/2 (regla fija, sin mirar datos)."""
    edges = np.linspace(f_lo, 0.9 * fs / 2, n_bands + 1)
    return [(float(a), float(b)) for a, b in zip(edges[:-1], edges[1:], strict=True)]


def band_envelope_stats(env: Array, fs: float, mod_band: tuple[float, float] = (5.0, 500.0)) -> tuple[Array, Array]:
    """Para una matriz de envolventes por ventana (n, L) devuelve (curtosis espectral, energía de modulación).

    - Curtosis espectral de la banda: E|z|^4 / (E|z|^2)^2 − 2 (≈ 0 para ruido gaussiano, > 0 si hay impulsos).
    - Energía de modulación: potencia del espectro de e/mean(e) − 1 en mod_band (adimensional).
    """
    m2 = np.mean(env**2, axis=1)
    m4 = np.mean(env**4, axis=1)
    sk = m4 / m2**2 - 2.0
    en = env / np.mean(env, axis=1, keepdims=True) - 1.0
    spec = np.abs(np.fft.rfft(en, axis=1)) ** 2 / env.shape[1] ** 2
    f = np.fft.rfftfreq(env.shape[1], 1.0 / fs)
    sel = (f >= mod_band[0]) & (f <= mod_band[1])
    return sk, 2.0 * np.sum(spec[:, sel], axis=1)


def defect_multiples(n_balls: int, d_ball: float, d_pitch: float, contact_deg: float = 0.0) -> dict[str, float]:
    """Frecuencias de defecto como múltiplos de la velocidad del eje (fórmulas cinemáticas clásicas)."""
    r = d_ball / d_pitch * np.cos(np.deg2rad(contact_deg))
    return {
        "BPFO": n_balls / 2 * (1 - r),
        "BPFI": n_balls / 2 * (1 + r),
        "FTF": 0.5 * (1 - r),
        "BSF": d_pitch / (2 * d_ball) * (1 - r**2),
    }


def max_sk_band(x: Array, fs: float, frame_s: float = 0.1,
                allowed: Array | None = None) -> tuple[float, float]:
    """Banda candidata con mayor curtosis espectral mediana (tramas de frame_s s). Regla sin etiquetas.
    `allowed`: máscara de bandas permitidas (PROTOCOL_v5 b); None = todas."""
    bands = candidate_bands(fs)
    ok = np.ones(len(bands), dtype=bool) if allowed is None else np.asarray(allowed, dtype=bool)
    sk = [float(np.median(band_envelope_stats(frame(envelope(x, fs, b), fs, frame_s), fs)[0])) if ok[i] else -np.inf
          for i, b in enumerate(bands)]
    return bands[int(np.argmax(sk))]
