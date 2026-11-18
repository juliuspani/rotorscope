"""p-valores conformales (split conformal, una cola: score alto = anómalo).

Garantía: si los scores de calibración y el de test son intercambiables, P(p ≤ α) ≤ α (marginal, por ventana).
No dice nada por grabación, por máquina ni bajo cambio de condiciones.
"""

from __future__ import annotations

import numpy as np

from rotorscope.dsp import Array


def p_values(cal_scores: Array, test_scores: Array) -> Array:
    """p = (1 + #{s_cal ≥ s}) / (n_cal + 1)."""
    cal = np.sort(np.asarray(cal_scores, dtype=np.float64))
    n_ge = len(cal) - np.searchsorted(cal, np.asarray(test_scores, dtype=np.float64), side="left")
    return np.asarray((1.0 + n_ge) / (len(cal) + 1.0), dtype=np.float64)


def min_p(n_cal: int) -> float:
    """p-valor mínimo alcanzable: con n_cal calibraciones no se puede alarmar a α < 1/(n_cal+1)."""
    return 1.0 / (n_cal + 1.0)


def time_blocks(n_windows: int, win_s: float, blocks: dict[str, tuple[float, float]]) -> dict[str, slice]:
    """Calibración por bloques temporales contiguos: segundos [a, b) → índices de ventana."""
    out = {}
    for name, (a, b) in blocks.items():
        i0, i1 = int(round(a / win_s)), int(round(b / win_s))
        if i1 > n_windows:
            raise ValueError(f"Bloque {name} [{a}, {b}) s excede la grabación ({n_windows} ventanas)")
        out[name] = slice(i0, i1)
    return out


def recording_alarm(p: Array, alpha: float, k: int = 3) -> bool:
    """Alarma de grabación: al menos k ventanas con p < α."""
    return int(np.sum(np.asarray(p) < alpha)) >= k
