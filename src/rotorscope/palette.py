"""Paleta de Rotorscope (decisión de Julián, Paso 11): grafito frío + un único color de marca (ámbar).

Regla de color: ámbar = marcadores de la marca y frecuencias de fallo; rojo = alarma; gris = abstención ("no lo sé").
Nada más lleva color. La versión clara oscurece el ámbar y el gris para cumplir el contraste WCAG AA
(texto ≥ 4,5:1, elementos gráficos ≥ 3:1); lo comprueba tests/test_palette.py.
"""

from __future__ import annotations

DARK = {
    "bg": "#111418",  # base grafito frío
    "surface": "#1B2026",
    "line": "#3A424C",
    "text": "#E8EBEF",
    "text2": "#9AA3AD",
    "brand": "#F2A900",  # ámbar: único color de marca
    "alarm": "#E5484D",
    "abstain": "#9AA3AD",
}
LIGHT = {
    "bg": "#F6F7F9",
    "surface": "#FFFFFF",
    "line": "#C9CFD6",
    "text": "#111418",
    "text2": "#5B6470",
    "brand": "#B07800",  # ámbar oscurecido: #F2A900 sobre blanco da 2,0:1 (< 3:1)
    "alarm": "#D13438",
    "abstain": "#5B6470",
}
THEMES = {"dark": DARK, "light": LIGHT}


def luminance(hex_color: str) -> float:
    """Luminancia relativa WCAG 2.x de un color #RRGGBB."""
    c = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    """Contraste WCAG entre dos colores (1–21)."""
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)
