import numpy as np
from scipy import stats as sst

from rotorscope.conformal import min_p, p_values, recording_alarm, time_blocks
from rotorscope.stats import bootstrap_units


def test_coverage_iid_within_binomial_tolerance():
    rng = np.random.default_rng(1)
    alpha, n_rep, n_cal = 0.1, 4000, 99
    hits = 0
    for _ in range(n_rep):
        cal = rng.normal(size=n_cal)
        hits += int(p_values(cal, rng.normal(size=1))[0] <= alpha)
    # Marginalmente P(p ≤ α) = floor(α(n+1))/(n+1) = 0,10 exacto con n_cal = 99.
    lo, hi = sst.binom.ppf([0.0005, 0.9995], n_rep, alpha) / n_rep
    assert lo <= hits / n_rep <= hi


def test_validity_check_detects_strong_ar1_dependence():
    """Con AR(1) casi integrado (φ = 0,999, arranque en 0) la calibración temprana no representa el test tardío:
    el FPR por ventana (media por unidad, IC bootstrap por unidad) queda significativamente por encima de α."""
    rng = np.random.default_rng(2)
    alpha, fprs = 0.05, []
    for _ in range(30):
        e = rng.normal(size=1000)
        x = np.zeros(1000)
        for t in range(1, 1000):
            x[t] = 0.999 * x[t - 1] + e[t]
        s = np.abs(x)
        p = p_values(s[100:200], s[700:1000])
        fprs.append(float(np.mean(p < alpha)))
    _, lo, _ = bootstrap_units(fprs, lambda v: float(np.mean(v)), n_boot=2000, seed=0)
    assert lo > alpha


def test_validity_check_passes_iid():
    rng = np.random.default_rng(3)
    alpha, fprs = 0.05, []
    for _ in range(30):
        s = rng.normal(size=1000)
        fprs.append(float(np.mean(p_values(s[100:200], s[700:1000]) < alpha)))
    _, lo, _ = bootstrap_units(fprs, lambda v: float(np.mean(v)), n_boot=2000, seed=0)
    assert lo <= alpha


def test_pvalue_formula_and_helpers():
    cal = np.array([1.0, 2.0, 3.0, 4.0])
    np.testing.assert_allclose(p_values(cal, np.array([0.0, 2.0, 2.5, 9.0])), [1.0, 0.8, 0.6, 0.2])
    assert min_p(20) == 1 / 21
    b = time_blocks(100, 0.1, {"a": (0.0, 4.0), "b": (7.0, 10.0)})
    assert b["a"] == slice(0, 40) and b["b"] == slice(70, 100)
    assert recording_alarm(np.array([0.01, 0.02, 0.03, 0.5]), 0.05, 3)
    assert not recording_alarm(np.array([0.01, 0.02, 0.5]), 0.05, 3)
