"""Estadística por unidad: bootstrap de unidades, Clopper-Pearson, McNemar exacto, AUROC."""

from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np
from scipy import stats as sst

from rotorscope.dsp import Array


def clopper_pearson(k: int, n: int, conf: float = 0.95) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    a = (1 - conf) / 2
    lo = 0.0 if k == 0 else float(sst.beta.ppf(a, k, n - k + 1))
    hi = 1.0 if k == n else float(sst.beta.ppf(1 - a, k + 1, n - k))
    return lo, hi


def mcnemar_exact(b: int, c: int) -> float:
    """p-valor bilateral exacto. b, c = pares discordantes (A sí / B no, A no / B sí)."""
    n = b + c
    if n == 0:
        return 1.0
    return float(min(1.0, 2.0 * sst.binom.cdf(min(b, c), n, 0.5)))


def bootstrap_units(
    units: Sequence[object], stat: Callable[[Sequence[object]], float], n_boot: int = 2000, seed: int = 0,
    conf: float = 0.95,
) -> tuple[float, float, float]:
    """Estimación puntual e IC percentil re-muestreando UNIDADES con reemplazo."""
    rng = np.random.default_rng(seed)
    point = stat(units)
    n = len(units)
    reps = np.array([stat([units[i] for i in rng.integers(0, n, n)]) for _ in range(n_boot)])
    reps = reps[np.isfinite(reps)]
    if reps.size == 0:  # el estadístico no está definido en ninguna réplica (p. ej. precisión sin diagnósticos)
        return float(point), float("nan"), float("nan")
    a = (1 - conf) / 2
    return float(point), float(np.quantile(reps, a)), float(np.quantile(reps, 1 - a))


def auroc(neg: Array, pos: Array) -> float:
    """P(score_pos > score_neg) + 0,5·P(empate) (Mann-Whitney)."""
    neg, pos = np.asarray(neg), np.asarray(pos)
    if len(neg) == 0 or len(pos) == 0:
        return float("nan")
    r = sst.rankdata(np.concatenate([neg, pos]))
    return float((r[len(neg):].sum() - len(pos) * (len(pos) + 1) / 2) / (len(neg) * len(pos)))
