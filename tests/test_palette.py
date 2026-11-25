"""Contraste WCAG AA de la paleta en sus dos versiones (texto ≥ 4,5:1; elementos gráficos ≥ 3:1)."""

import pytest

from rotorscope.palette import THEMES, contrast


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_contrast_aa(theme: str) -> None:
    p = THEMES[theme]
    for bg in (p["bg"], p["surface"]):
        assert contrast(p["text"], bg) >= 4.5
        assert contrast(p["text2"], bg) >= 4.5
        for graphic in ("brand", "alarm", "abstain"):
            assert contrast(p[graphic], bg) >= 3.0, (theme, graphic)


def test_contrast_reference_values() -> None:
    assert contrast("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert contrast("#F2A900", "#FFFFFF") < 3.0  # por eso la versión clara usa otro ámbar
