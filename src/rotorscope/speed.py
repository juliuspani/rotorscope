"""Frecuencia del eje estimada del espectro (PROTOCOL_v4, regla C1 revisada, apartado a).

f̂ = pico máximo del espectro de potencia medio (segmentos de 1 s, Hann, relleno de ceros) dentro de ±5 % de la
velocidad de referencia (nominal o registrada), refinado con interpolación parabólica sobre log-potencia.
σ_f = desviación típica de f̂ al re-muestrear los segmentos con reemplazo (bootstrap de segmentos).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import signal as sps

from rotorscope.dsp import Array

FS_WORK = 2000.0  # se baja la señal a ~2 kHz: la línea 1x está por debajo de 100 Hz
PAD = 16  # relleno de ceros: nfft = 16·L


@dataclass(frozen=True)
class SpeedEstimate:
    f_hat: float
    sigma_f: float
    f_ref: float
    n_segments: int
    at_edge: bool  # el máximo cayó en el borde de la ventana de ±5 % (estimación poco fiable)


def _segment_power(x: Array, fs: float, seg_s: float) -> tuple[Array, Array]:
    """Espectro de potencia (Hann, relleno ×PAD) de cada segmento de seg_s s sin solape. Forma (n_seg, n_freq)."""
    n = int(round(seg_s * fs))
    k = len(x) // n
    if k < 1:
        raise ValueError("señal más corta que un segmento")
    segs = x[: k * n].reshape(k, n)
    segs = segs - segs.mean(axis=1, keepdims=True)
    w = np.hanning(n)
    spec = np.abs(np.fft.rfft(segs * w, n=PAD * n, axis=1)) ** 2
    return np.asarray(np.fft.rfftfreq(PAD * n, 1.0 / fs), dtype=np.float64), np.asarray(spec, dtype=np.float64)


def _peak(freqs: Array, power: Array, lo: float, hi: float) -> tuple[float, bool]:
    sel = np.flatnonzero((freqs >= lo) & (freqs <= hi))
    i = int(sel[np.argmax(power[sel])])
    edge = i in (int(sel[0]), int(sel[-1]))
    if not edge and 0 < i < len(power) - 1:  # en el borde no hay pico: sin interpolar
        a, b, c = np.log(power[i - 1 : i + 2] + 1e-300)
        den = a - 2 * b + c
        delta = 0.5 * (a - c) / den if den < 0 else 0.0
        delta = float(np.clip(delta, -0.5, 0.5))
    else:
        delta = 0.0
    return float(freqs[i] + delta * (freqs[1] - freqs[0])), edge


def estimate_shaft_frequency(x: Array, fs: float, f_ref: float, rel_window: float = 0.05, seg_s: float = 1.0,
                             n_boot: int = 200, seed: int = 0) -> SpeedEstimate:
    """f̂ y σ_f (Hz) a partir de la señal de vibración x muestreada a fs, buscando en f_ref·(1 ± rel_window)."""
    q = max(1, int(fs // FS_WORK))
    xd = np.asarray(sps.resample_poly(np.asarray(x, dtype=np.float64), 1, q), dtype=np.float64) if q > 1 else x
    fsd = fs / q
    freqs, spec = _segment_power(xd, fsd, seg_s)
    lo, hi = f_ref * (1 - rel_window), f_ref * (1 + rel_window)
    f_hat, edge = _peak(freqs, spec.mean(axis=0), lo, hi)
    rng = np.random.default_rng(seed)
    k = spec.shape[0]
    boots = [_peak(freqs, spec[rng.integers(0, k, k)].mean(axis=0), lo, hi)[0] for _ in range(n_boot)]
    return SpeedEstimate(f_hat, float(np.std(boots, ddof=1)) if k > 1 else float("nan"), f_ref, k, edge)


def _harmonic_peak(freqs: Array, logp: Array, grid: Array, n_harm: int) -> tuple[float, bool]:
    """argmax en `grid` de Σ_{k=1..n_harm} log P(k·f), con interpolación parabólica de esa suma."""
    score = np.sum([np.interp(k * grid, freqs, logp) for k in range(1, n_harm + 1)], axis=0)
    i = int(np.argmax(score))
    edge = i in (0, len(grid) - 1)
    delta = 0.0
    if not edge:
        a, b, c = score[i - 1 : i + 2]
        den = a - 2 * b + c
        delta = float(np.clip(0.5 * (a - c) / den, -0.5, 0.5)) if den < 0 else 0.0
    return float(grid[i] + delta * (grid[1] - grid[0])), edge


def estimate_speed(x: Array, fs: float, f_range: tuple[float, float] = (5.0, 100.0), n_harm: int = 5,
                   seg_s: float = 1.0, n_boot: int = 200, seed: int = 0) -> SpeedEstimate:
    """Velocidad del eje (Hz) SIN tacómetro (Paso 7; estimador de varios armónicos de PROTOCOL_v5 c).

    f̂ = argmax en f_range de Σ_{k=1..n_harm} log P(k·f), con P el espectro de potencia medio de segmentos de seg_s s
    (señal bajada a ≈ 2 kHz, Hann, relleno ×16), refinado con interpolación parabólica. σ_f = desviación típica de f̂
    en n_boot réplicas bootstrap de los segmentos (NaN con un solo segmento). at_edge = el máximo cayó en un extremo
    de f_range. f_ref = NaN (no hay referencia)."""
    if n_harm * f_range[1] >= FS_WORK / 2:
        raise ValueError(f"n_harm·f_max = {n_harm * f_range[1]} Hz supera la mitad de la frecuencia de trabajo")
    q = max(1, int(fs // FS_WORK))
    xd = np.asarray(sps.resample_poly(np.asarray(x, dtype=np.float64), 1, q), dtype=np.float64) if q > 1 else x
    freqs, spec = _segment_power(xd, fs / q, seg_s)
    df = freqs[1] - freqs[0]
    grid = np.arange(f_range[0], f_range[1] + df / 2, df)
    f_hat, edge = _harmonic_peak(freqs, np.log(spec.mean(axis=0) + 1e-300), grid, n_harm)
    k = spec.shape[0]
    if k < 2:
        return SpeedEstimate(f_hat, float("nan"), float("nan"), k, edge)
    rng = np.random.default_rng(seed)
    boots = [_harmonic_peak(freqs, np.log(spec[rng.integers(0, k, k)].mean(axis=0) + 1e-300), grid, n_harm)[0]
             for _ in range(n_boot)]
    return SpeedEstimate(f_hat, float(np.std(boots, ddof=1)), float("nan"), k, edge)
