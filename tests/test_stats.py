import numpy as np

from rotorscope.stats import auroc, clopper_pearson, mcnemar_exact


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
