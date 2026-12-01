"""Estadística por unidad: bootstrap de unidades, Clopper-Pearson, McNemar exacto, AUROC y el veredicto de las falsas
alarmas (regla 10 de CLAUDE.md, PROTOCOL_v8 a)."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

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


# ------------------------------------------------------------------------- falsas alarmas (PROTOCOL_v8 a)
VIOLATION = "violación"
LOW_POWER = "potencia insuficiente"
MEETS = "cumple"
COMPATIBLE = "compatible con lo prometido"
FAILS = "no cumple (sin significación)"
MIN_UNITS = 10


@dataclass(frozen=True)
class FalseAlarmCI:
    """FPR medio entre unidades con su IC 95 % por unidad y el método del IC ("bootstrap" o "clopper-pearson")."""

    point: float
    lo: float
    hi: float
    n_units: int
    method: str


def false_alarm_ci(rates: Sequence[float], decisions: Sequence[int], n_boot: int = 2000, seed: int = 0,
                   conf: float = 0.95) -> FalseAlarmCI:
    """Per-unit CI of the FPR (PROTOCOL_v8 a).

    rates: FPR of each healthy unit (share of its healthy decisions with an alarm); decisions: number of decisions of
    each unit. Bootstrap over units by default; Clopper-Pearson over units (k = units with at least one false alarm)
    if each unit contributes ≤ 1 decision or if the bootstrap is degenerate (lo = hi)."""
    r = [float(v) for v in rates]
    if len(r) != len(decisions) or not r:
        raise ValueError("rates and decisions must have the same length (> 0).")
    n = len(r)
    point = float(np.mean(r))
    k = sum(v > 0 for v in r)
    if max(decisions) <= 1:
        lo, hi = clopper_pearson(k, n, conf)
        return FalseAlarmCI(point, lo, hi, n, "clopper-pearson")
    _, lo, hi = bootstrap_units(r, lambda us: float(np.mean(us)), n_boot, seed, conf)  # type: ignore[arg-type]
    if lo == hi:
        lo, hi = clopper_pearson(k, n, conf)
        return FalseAlarmCI(point, lo, hi, n, "clopper-pearson")
    return FalseAlarmCI(point, lo, hi, n, "bootstrap")


def false_alarm_verdict(point: float, lo: float, hi: float, n_units: int, alpha: float) -> str:
    """Rule 10 in five levels (PROTOCOL_v8 a and its addendum), in this order: violation (lo > α); insufficient power
    (< 10 units); does not meet, not significant (point > 2α); meets (hi ≤ 2α); compatible with the promise
    (hi > 2α). Returns the Spanish label used in the scientific records ("violación", "potencia insuficiente",
    "no cumple (sin significación)", "cumple", "compatible con lo prometido")."""
    if lo > alpha:
        return VIOLATION
    if n_units < MIN_UNITS:
        return LOW_POWER
    if point > 2 * alpha:
        return FAILS
    return MEETS if hi <= 2 * alpha else COMPATIBLE


# ------------------------------------------------------------------------- PROTOCOL_v9 a): IC de Chernoff-Hoeffding
def _kl(a: float, q: float) -> float:
    """KL(Bernoulli(a) ‖ Bernoulli(q)), con 0·ln 0 = 0."""
    eps = 1e-300
    out = 0.0
    if a > 0:
        out += a * np.log(a / max(q, eps))
    if a < 1:
        out += (1 - a) * np.log((1 - a) / max(1 - q, eps))
    return float(out)


def kl_bounds(mean: float, n: int, conf: float = 0.95) -> tuple[float, float]:
    """Two-sided Chernoff-Hoeffding (KL form) interval for the mean of n independent variables in [0, 1]
    (Hoeffding 1963, th. 1): {q : n·KL(mean ‖ q) ≤ ln(2/(1 − conf))} on each side, solved by bisection.
    Valid in finite samples for any distribution on [0, 1]; equals Clopper-Pearson at mean = 0 or 1."""
    if n <= 0:
        return (float("nan"), float("nan"))
    m = min(max(float(mean), 0.0), 1.0)
    level = float(np.log(2.0 / (1.0 - conf))) / n

    def solve(lo: float, hi: float, upper: bool) -> float:
        for _ in range(200):  # bisección: tolerancia ≪ 1e-9
            mid = 0.5 * (lo + hi)
            inside = _kl(m, mid) <= level
            if upper:
                lo, hi = (mid, hi) if inside else (lo, mid)
            else:
                lo, hi = (lo, mid) if inside else (mid, hi)
        return hi if upper else lo

    up = 1.0 if m >= 1.0 or _kl(m, 1.0 - 1e-15) <= level else solve(m, 1.0, True)
    dn = 0.0 if m <= 0.0 or _kl(m, 1e-15) <= level else solve(0.0, m, False)
    return dn, up


def false_alarm_ci_v9(rates: Sequence[float], decisions: Sequence[int], conf: float = 0.95) -> FalseAlarmCI:
    """Per-unit CI of the FPR, PROTOCOL_v9 a): Clopper-Pearson on k = Σ rates if every unit contributes ≤ 1 decision;
    otherwise the Chernoff-Hoeffding (KL) interval for the mean of the per-unit rates. Point = mean of the rates."""
    r = [float(v) for v in rates]
    if len(r) != len(decisions) or not r:
        raise ValueError("rates and decisions must have the same length (> 0).")
    if any(not 0.0 <= v <= 1.0 for v in r):
        raise ValueError("per-unit rates must lie in [0, 1].")
    n = len(r)
    point = float(np.mean(r))
    if max(decisions) <= 1:
        lo, hi = clopper_pearson(int(round(sum(r))), n, conf)
        return FalseAlarmCI(point, lo, hi, n, "clopper-pearson")
    lo, hi = kl_bounds(point, n, conf)
    return FalseAlarmCI(point, lo, hi, n, "kl-hoeffding")
