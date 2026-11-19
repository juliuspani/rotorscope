"""Paso 7, desarrollo (SOLO CWRU): ¿se puede estimar la velocidad del eje SIN referencia (sin tacómetro ni nominal)?

Reproduce los dos intentos honestos que fallaron (CLAUDE.md, regla 8 → BLOQUEADO) y la comparación con referencia
nominal ±5 %. Escribe results/dev/s7_blind_speed.json. Semilla 20261118.

  uv run python scripts/dev_s7_blind_speed.py

Intento 1 (PROTOCOL_v5 c, sin referencia): f̂ = argmax en 5–100 Hz de Σ_{k=1..5} log P(k·f).
Intento 2: espectro blanqueado (log P menos su mediana móvil de 4 Hz) y peine con TODOS los armónicos k·f ≤ 500 Hz,
con un umbral τ por diente (τ = 0; 0,5; 1).
Con referencia (velocidad nominal de CWRU ± 5 %): v5 c (armónicos 1×–5×) frente a v4 (un pico; el estimador actual).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import signal as sps
from scipy.ndimage import median_filter

from rotorscope.io import cwru
from rotorscope.speed import FS_WORK, _segment_power, estimate_shaft_frequency

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261118
F_RANGE = (5.0, 100.0)


def _spectrum(x: np.ndarray, fs: float) -> tuple[np.ndarray, np.ndarray]:
    q = max(1, int(fs // FS_WORK))
    xd = np.asarray(sps.resample_poly(x, 1, q), dtype=np.float64) if q > 1 else x
    freqs, spec = _segment_power(xd, fs / q, 1.0)
    return freqs, np.log(spec.mean(axis=0) + 1e-300)


def attempt1(x: np.ndarray, fs: float, f_range: tuple[float, float] = F_RANGE) -> float:
    freqs, lp = _spectrum(x, fs)
    grid = np.arange(f_range[0], f_range[1], freqs[1] - freqs[0])
    score = np.sum([np.interp(k * grid, freqs, lp) for k in range(1, 6)], axis=0)
    return float(grid[int(np.argmax(score))])


def attempt2(x: np.ndarray, fs: float, tau: float, f_top: float = 500.0, med_hz: float = 4.0) -> float:
    freqs, lp = _spectrum(x, fs)
    df = freqs[1] - freqs[0]
    white = lp - median_filter(lp, size=int(med_hz / df) | 1, mode="nearest")
    grid = np.arange(F_RANGE[0], F_RANGE[1], df)
    score = [np.sum(np.interp(np.arange(1, int(f_top // f) + 1) * f, freqs, white) - tau) for f in grid]
    return float(grid[int(np.argmax(score))])


def _summary(err: list[float], f_true: list[float]) -> dict[str, float]:
    e, t = np.array(err), np.array(f_true)
    return {"median_abs_err_hz": float(np.median(e)), "p90_abs_err_hz": float(np.quantile(e, 0.9)),
            "max_abs_err_hz": float(e.max()), "n_gross_over_5pct": int(np.sum(e > 0.05 * t)), "n": len(e)}


def main() -> None:
    recs = [r for r in cwru.load_all(ROOT / "data" / "cwru") if r.meta["rpm_source"] == "file"]
    truth = [float(r.meta["rpm"]) / 60.0 for r in recs]  # type: ignore[arg-type]
    out: dict[str, object] = {"n_recordings": len(recs), "seed": SEED}
    out["attempt1_v5c_blind"] = _summary([abs(attempt1(r.signal, r.fs) - t) for r, t in zip(recs, truth, strict=True)],
                                         truth)
    for tau in (0.0, 0.5, 1.0):
        out[f"attempt2_whitened_comb_tau{tau}"] = _summary(
            [abs(attempt2(r.signal, r.fs, tau) - t) for r, t in zip(recs, truth, strict=True)], truth)
    nominal = [cwru.NOMINAL_RPM[int(r.meta["load_hp"])] / 60.0 for r in recs]  # type: ignore[call-overload]
    out["nominal_pm5pct_v5c_harmonics"] = _summary(
        [abs(attempt1(r.signal, r.fs, (0.95 * f, 1.05 * f)) - t) for r, t, f in zip(recs, truth, nominal, strict=True)],
        truth)
    out["nominal_pm5pct_v4_single_peak"] = _summary(
        [abs(estimate_shaft_frequency(r.signal, r.fs, f, seed=SEED).f_hat - t)
         for r, t, f in zip(recs, truth, nominal, strict=True)], truth)
    dst = ROOT / "results" / "dev" / "s7_blind_speed.json"
    dst.write_text(json.dumps(out, indent=1), encoding="utf-8")
    for k, v in out.items():
        print(k, v)
    print(f"-> {dst}")


if __name__ == "__main__":
    main()
