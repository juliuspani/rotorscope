"""Paso 7: regla rpm_uncertain y estimador de un pico con velocidad nominal desviada (señales sintéticas)."""

from __future__ import annotations

import numpy as np
import pytest

from rotorscope.identify import Policy, identify
from rotorscope.io import cwru, paderborn
from rotorscope.physics import rpm_uncertain
from rotorscope.speed import estimate_shaft_frequency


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


def shaft_signal(f0: float, fs: float, seconds: float, noise: float, seed: int) -> np.ndarray:
    t = np.arange(int(seconds * fs)) / fs
    harm = sum(a * np.sin(2 * np.pi * k * f0 * t + k) for k, a in enumerate([1.0, 0.5, 0.3], start=1))
    return np.asarray(harm + np.random.default_rng(seed).normal(0, noise, len(t)))


@pytest.mark.parametrize(("f0", "fs", "seconds", "dev"), [(29.3, 12000.0, 10.0, 0.03), (29.3, 12000.0, 10.0, -0.03),
                                                         (15.0, 64000.0, 4.0, 0.03), (30.3, 42000.0, 10.0, -0.03)])
def test_single_peak_with_nominal_off_by_3pct(f0: float, fs: float, seconds: float, dev: float) -> None:
    e = estimate_shaft_frequency(shaft_signal(f0, fs, seconds, 2.0, 1), fs, f0 * (1 + dev), seed=0)
    assert abs(e.f_hat - f0) < 0.02 and not e.at_edge and e.sigma_f < 0.05


def test_single_peak_outside_window_is_flagged() -> None:
    e = estimate_shaft_frequency(shaft_signal(29.3, 12000.0, 4.0, 0.5, 2), 12000.0, 29.3 * 1.10, seed=0)
    assert e.at_edge  # nominal desviada un 10 %: la velocidad real queda fuera de ±5 % → en el borde (rpm_uncertain)


def test_in_outer_band() -> None:
    from rotorscope.speed import in_outer_band

    assert not in_outer_band(30.0, 30.0) and not in_outer_band(30.0 * 1.044, 30.0)
    assert in_outer_band(30.0 * 1.046, 30.0) and in_outer_band(30.0 * 0.954, 30.0) and in_outer_band(31.5, 30.0)


@pytest.mark.parametrize("real_off", [0.047, -0.047, 0.08, -0.08])
def test_api_abstains_when_real_speed_near_or_outside_window(real_off: float) -> None:
    """Adenda POST-HOC de PROTOCOL_v6: la velocidad real está en el 10 % exterior (±4,7 %) o fuera (±8 %) de la ventana
    alrededor de la nominal → f̂ cae en el 10 % exterior → ABSTAIN(rpm_uncertain), aunque la evidencia sea clara."""
    from test_api import FS, GEOM, RPM, faulty, healthy

    from rotorscope import Baseline, diagnose

    nominal = RPM / (1 + real_off)  # la real (RPM) queda desviada real_off respecto a la nominal
    base = Baseline.fit([healthy(15, 1), healthy(15, 2)], FS, rpm=RPM, asset_id="m1")
    d = diagnose(faulty(4, 9), FS, base, rpm_nominal=nominal, asset_id="m1", bearing=GEOM)
    assert d.alarm and d.defect == "ABSTAIN" and "rpm_uncertain" in d.abstain_reasons
    assert "rpm_nominal_experimental" in d.warnings and d.measurement["rpm_estimate_status"] == "experimental"
    ok = diagnose(faulty(4, 9), FS, base, rpm_nominal=RPM / 1.03, asset_id="m1", bearing=GEOM)
    assert ok.defect == "outer" and "speed_estimate_near_edge" not in ok.warnings
