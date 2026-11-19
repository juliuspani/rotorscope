"""Paso 7: velocidad sin tacómetro (estimate_speed) y abstención rpm_uncertain, con señales de velocidad conocida."""

from __future__ import annotations

import numpy as np
import pytest

from rotorscope.identify import Policy, identify
from rotorscope.io import cwru, paderborn
from rotorscope.physics import rpm_uncertain
from rotorscope.speed import estimate_speed


def shaft_signal(f0: float, fs: float, seconds: float, noise: float, seed: int) -> np.ndarray:
    t = np.arange(int(seconds * fs)) / fs
    rng = np.random.default_rng(seed)
    harm = sum(a * np.sin(2 * np.pi * k * f0 * t + k) for k, a in zip(range(1, 6), [1, 0.5, 0.3, 0.2, 0.1],
                                                                        strict=True))
    return np.asarray(harm + rng.normal(0, noise, len(t)))


@pytest.mark.parametrize(("f0", "fs", "seconds"), [(29.3, 12000.0, 10.0), (15.0, 64000.0, 4.0), (24.97, 42000.0, 10.0),
                                                   (61.7, 20000.0, 5.0)])
def test_estimate_speed_known(f0: float, fs: float, seconds: float) -> None:
    e = estimate_speed(shaft_signal(f0, fs, seconds, 2.0, 1), fs)
    assert abs(e.f_hat - f0) < 0.05 and not e.at_edge
    assert e.sigma_f < 0.05 and e.n_segments == int(seconds)
    assert e.f_hat == estimate_speed(shaft_signal(f0, fs, seconds, 2.0, 1), fs).f_hat  # determinista


def test_estimate_speed_uncertainty_grows_with_noise() -> None:
    lo = estimate_speed(shaft_signal(29.3, 12000.0, 10.0, 1.0, 2), 12000.0)
    hi = estimate_speed(shaft_signal(29.3, 12000.0, 10.0, 60.0, 2), 12000.0)
    assert hi.sigma_f > lo.sigma_f
    one = estimate_speed(shaft_signal(29.3, 12000.0, 1.0, 1.0, 2), 12000.0)
    assert one.n_segments == 1 and np.isnan(one.sigma_f)
    edge = estimate_speed(shaft_signal(29.3, 12000.0, 4.0, 1.0, 2), 12000.0, f_range=(5.0, 20.0))
    assert edge.at_edge or abs(edge.f_hat - 29.3 / 2) < 0.1  # fuera de rango: borde o subarmónico, nunca 29,3
    with pytest.raises(ValueError):
        estimate_speed(shaft_signal(29.3, 12000.0, 2.0, 1.0, 2), 12000.0, f_range=(5.0, 300.0))


def test_rpm_uncertain_rule() -> None:
    g = cwru.GEOMETRY
    assert not rpm_uncertain(g, 30.0, 0.0, 0.25)
    assert rpm_uncertain(g, 30.0, 0.5, 0.25)
    assert rpm_uncertain(g, 30.0, float("nan"), 0.25)
    # FAG: BSF ≈ 1,997·f_eje cae sobre 2·f_eje ya con σ = 0 → coincidencia geométrica, no cuenta como rpm_uncertain
    assert not rpm_uncertain(paderborn.GEOMETRY_FAG, 25.0, 1e-6, 0.25)
    assert not rpm_uncertain(paderborn.GEOMETRY, 25.0, 0.01, 0.25)
    assert rpm_uncertain(paderborn.GEOMETRY, 25.0, 0.2, 0.25)


def test_identify_reason() -> None:
    d = identify({}, {"g": cwru.GEOMETRY}, Policy(25.0, 5.0), alarm=True, rpm=1800.0, fs=12000.0, clipped=False,
                 rpm_uncertain=True)
    assert d.defect == "ABSTAIN" and "rpm_uncertain" in d.reasons
