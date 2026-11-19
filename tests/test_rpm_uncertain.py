"""Paso 7 (parte no bloqueada): regla rpm_uncertain con geometrías y velocidades conocidas."""

from __future__ import annotations

from rotorscope.identify import Policy, identify
from rotorscope.io import cwru, paderborn
from rotorscope.physics import rpm_uncertain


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
