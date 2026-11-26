"""Contraste WCAG AA de la paleta en sus dos versiones (texto ≥ 4,5:1; elementos gráficos ≥ 3:1)."""

import pytest

from rotorscope.palette import THEMES, contrast


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_contrast_aa(theme: str) -> None:
    p = THEMES[theme]
    for bg in (p["bg"], p["surface"]):
        assert contrast(p["text"], bg) >= 4.5
        assert contrast(p["text2"], bg) >= 4.5
        for graphic in ("brand", "brand_line", "alarm", "abstain"):
            assert contrast(p[graphic], bg) >= 3.0, (theme, graphic)


def test_light_brand_is_vivid_but_graphic_safe() -> None:
    from rotorscope.palette import LIGHT, luminance

    assert luminance(LIGHT["brand"]) > luminance(LIGHT["brand_line"])  # el del símbolo es el más claro (vivo)
    assert contrast(LIGHT["brand"], LIGHT["bg"]) >= 3.0  # WCAG 1.4.11: elementos gráficos
    assert contrast(LIGHT["brand_line"], LIGHT["surface"]) < 4.5  # documentado: no apto para texto normal


def test_contrast_reference_values() -> None:
    assert contrast("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert contrast("#F2A900", "#FFFFFF") < 3.0  # por eso la versión clara usa otro ámbar
