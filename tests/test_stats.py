import numpy as np
import pytest

from rotorscope.stats import (
    COMPATIBLE,
    FAILS,
    LOW_POWER,
    MEETS,
    VIOLATION,
    auroc,
    clopper_pearson,
    false_alarm_ci,
    false_alarm_verdict,
    mcnemar_exact,
)


def test_clopper_pearson_reference_values():
    lo, hi = clopper_pearson(0, 10)
    assert lo == 0.0 and abs(hi - 0.30850) < 1e-4
    lo, hi = clopper_pearson(5, 10)
    assert abs(lo - 0.18709) < 1e-4 and abs(hi - 0.81291) < 1e-4
    lo, hi = clopper_pearson(20, 20)
    assert abs(lo - 0.83157) < 1e-4 and hi == 1.0


def test_mcnemar_exact_reference_values():
    assert abs(mcnemar_exact(1, 8) - 0.0390625) < 1e-9  # 2·P(X ≤ 1 | n = 9)
    assert mcnemar_exact(0, 0) == 1.0
    assert mcnemar_exact(3, 3) == 1.0


def test_bootstrap_undefined_statistic_gives_nan_ci():
    from rotorscope.stats import bootstrap_units

    point, lo, hi = bootstrap_units([1, 2, 3], lambda u: float("nan"), n_boot=50)
    assert np.isnan(point) and np.isnan(lo) and np.isnan(hi)


def test_auroc():
    assert auroc(np.array([0.0, 1.0]), np.array([2.0, 3.0])) == 1.0
    assert auroc(np.array([1.0, 1.0]), np.array([1.0])) == 0.5


def test_false_alarm_verdict_five_levels():
    a = 0.05
    assert false_alarm_verdict(0.30, 0.06, 0.50, 20, a) == VIOLATION
    assert false_alarm_verdict(0.30, 0.06, 0.50, 3, a) == VIOLATION  # la violación va primero
    assert false_alarm_verdict(0.02, 0.00, 0.05, 9, a) == LOW_POWER  # < 10 unidades
    assert false_alarm_verdict(0.12, 0.00, 0.30, 20, a) == FAILS  # punto > 2α, ≥ 10 unidades, sin violación
    assert false_alarm_verdict(0.12, 0.00, 0.30, 8, a) == LOW_POWER  # con < 10 unidades manda la potencia
    assert false_alarm_verdict(0.03, 0.01, 0.10, 15, a) == MEETS  # hi = 2α exacto: cumple
    assert false_alarm_verdict(0.04, 0.00, 0.11, 15, a) == COMPATIBLE


def test_false_alarm_ci_methods():
    # 0 de 15 con una decisión por unidad (S9 Ottawa): Clopper-Pearson, límite superior 21,8 % → compatible
    ci = false_alarm_ci([0.0] * 15, [1] * 15)
    assert ci.method == "clopper-pearson" and ci.lo == 0.0 and ci.hi == pytest.approx(0.2180, abs=1e-4)
    assert false_alarm_verdict(ci.point, ci.lo, ci.hi, ci.n_units, 0.05) == COMPATIBLE
    # varias decisiones por unidad y todas a 0: bootstrap degenerado [0; 0] → Clopper-Pearson
    ci = false_alarm_ci([0.0] * 12, [5] * 12)
    assert ci.method == "clopper-pearson" and ci.hi == pytest.approx(clopper_pearson(0, 12)[1])
    # varias decisiones con variación: bootstrap de unidades
    rates = [0.0] * 10 + [0.2, 0.4]
    ci = false_alarm_ci(rates, [5] * 12, n_boot=500, seed=1)
    assert ci.method == "bootstrap" and ci.lo < ci.point < ci.hi
    with pytest.raises(ValueError):
        false_alarm_ci([0.0], [1, 1])


# ---------------------------------------------------------------- PROTOCOL_v9 a)
def test_kl_bounds_match_clopper_pearson_at_zero() -> None:
    from rotorscope.stats import clopper_pearson, kl_bounds
    for n in (3, 6, 15):
        lo, hi = kl_bounds(0.0, n)
        assert lo == 0.0
        assert abs(hi - clopper_pearson(0, n)[1]) < 1e-6  # 1 − 0,025^(1/n): sin salto entre 0 y > 0


def test_v9_is_continuous_and_covers_the_mean() -> None:
    """Issue 26: one unit with a few false alarms must not shrink the upper bound (v8 went 45,9 % → 2,5 %)."""
    from rotorscope.stats import false_alarm_ci_v9
    zero = false_alarm_ci_v9([0.0] * 6, [30] * 6)
    one = false_alarm_ci_v9([0.0] * 5 + [1 / 30], [30] * 6)
    assert one.hi >= zero.hi > 0.45
    assert one.lo <= one.point <= one.hi and one.method == "kl-hoeffding"


def test_v9_equal_nonzero_rates_no_spurious_violation() -> None:
    """Issue 28: 12 units all at exactly 5 % → v8 used CP(12/12) = [0,735; 1] (a spurious 'violación')."""
    from rotorscope.stats import false_alarm_ci_v9, false_alarm_verdict
    ci = false_alarm_ci_v9([0.05] * 12, [40] * 12)
    assert ci.lo < 0.05 < ci.hi
    assert false_alarm_verdict(ci.point, ci.lo, ci.hi, ci.n_units, 0.05) != "violación"


def test_v9_bernoulli_units_use_clopper_pearson() -> None:
    from rotorscope.stats import clopper_pearson, false_alarm_ci_v9
    ci = false_alarm_ci_v9([0.0] * 14 + [1.0], [1] * 15)
    assert ci.method == "clopper-pearson" and (ci.lo, ci.hi) == clopper_pearson(1, 15)


def test_v9_rejects_bad_input() -> None:
    from rotorscope.stats import false_alarm_ci_v9
    with pytest.raises(ValueError):
        false_alarm_ci_v9([0.1, 1.2], [5, 5])
