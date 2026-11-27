"""Estilo "hoja de ensayo" de Rotorscope (decisión de Julián, 2026-11-26): figuras, lámina del README e informe HTML.

Hoja grafito plana (la misma en los dos temas de GitHub: es un documento), una sola rejilla muy tenue, acero claro
para las curvas, ámbar solo para frecuencias de avería y la chaveta, rojo para la alarma, gris para "no lo sé".
Rotulación técnica ISO 3098 (osifont, LGPL-3 con excepción de fuente) para títulos y ejes; IBM Plex Mono (OFL) para
datos. Versión "print": blanco y negro (la chaveta del logo, en ámbar oscuro #B07800). Leyendas sin caja.
Las fuentes y los logos van en el paquete (rotorscope/assets) con sus licencias.
"""

from __future__ import annotations

import base64
from importlib import resources
from typing import Any

import matplotlib
from matplotlib import font_manager
from matplotlib.ticker import NullLocator

ASSETS = resources.files("rotorscope") / "assets"
FONT_FILES = {"osifont": "osifont-lgpl3fe.ttf", "IBM Plex Mono": "IBMPlexMono-Regular.ttf"}
ISO = "osifont"  # rotulación técnica (ISO 3098)
MONO = ["IBM Plex Mono", "osifont", "DejaVu Sans Mono"]  # datos; reservas para α y otros glifos que falten

THEMES: dict[str, dict[str, str]] = {
    "dark": {"bg": "#111418", "ink": "#C9CED4", "ink2": "#9AA3AD", "amber": "#F2A900", "red": "#E5484D",
             "grey": "#7D8691", "dim": "#4A525C", "grid": "#1D2228", "shaft": "#2C333B"},
    "print": {"bg": "#FFFFFF", "ink": "#000000", "ink2": "#444444", "amber": "#000000", "red": "#000000",
              "grey": "#777777", "dim": "#999999", "grid": "#E6E6E6", "shaft": "#BBBBBB"},
}
PRINT_AMBER = "#B07800"  # ámbar oscuro: solo la chaveta del logo en papel

# Chaveta del logo (9 × 6 sobre un anillo de Ø 60, rejilla de 64), a escala del lado de un recuadro de letra
KEY_W, KEY_D = 9 / 60, 6 / 60
KEY_INSET = 0.14  # distancia de la chaveta a la esquina, en lados del recuadro

_registered = False


def register_fonts() -> None:
    global _registered
    if not _registered:
        for f in FONT_FILES.values():
            with resources.as_file(ASSETS / "fonts" / f) as p:
                font_manager.fontManager.addfont(str(p))
        _registered = True


def apply(theme: str = "dark") -> dict[str, str]:
    """Pone matplotlib con el estilo de hoja y devuelve los colores del tema."""
    register_fonts()
    c = THEMES[theme]
    matplotlib.rcParams.update({
        # DejaVu Sans: reserva para los glifos que osifont no tiene (−, …)
        "font.family": [ISO, "DejaVu Sans"], "font.size": 10.5, "text.color": c["ink"], "axes.edgecolor": c["ink2"],
        "axes.linewidth": 0.6, "axes.labelcolor": c["ink"], "axes.titlecolor": c["ink"], "xtick.color": c["ink2"],
        "ytick.color": c["ink2"], "xtick.labelcolor": c["ink"], "ytick.labelcolor": c["ink"], "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5, "axes.facecolor": c["bg"], "figure.facecolor": c["bg"], "savefig.facecolor": c["bg"],
        "legend.frameon": False, "legend.fontsize": 9, "svg.fonttype": "path", "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": True, "grid.color": c["grid"], "grid.linewidth": 0.6,
        "axes.axisbelow": True, "xtick.major.size": 3, "ytick.major.size": 3, "xtick.minor.visible": False,
        "ytick.minor.visible": False, "axes.labelsize": 10.5, "axes.titlesize": 12, "axes.titlelocation": "left",
    })
    return c


def data_axes(ax: Any) -> None:
    """Una sola rejilla (la mayor); sin marcas menores; números en monoespaciada."""
    ax.grid(True, which="major")
    ax.grid(False, which="minor")
    ax.xaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_minor_locator(NullLocator())
    ax.tick_params(which="major", labelfontfamily=MONO)


def legend_line(ax: Any, ncol: int, fontsize: float = 9) -> None:
    """Leyenda en UNA línea, sin caja, encima de la gráfica (nunca dentro del área de datos)."""
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 1.02), ncol=ncol, fontsize=fontsize, handlelength=1.8,
              columnspacing=1.4, borderaxespad=0.0, frameon=False)


def logo_svg(theme: str = "dark") -> str:
    """Logo completo (símbolo + wordmark, a trazados). 'print': tinta negra y la chaveta en ámbar oscuro."""
    if theme == "dark":
        return (ASSETS / "logo-dark.svg").read_text(encoding="utf-8")
    return ((ASSETS / "logo-light.svg").read_text(encoding="utf-8")
            .replace('fill="#111418"', 'fill="#000000"').replace('fill="#BD8200"', f'fill="{PRINT_AMBER}"'))


def font_face_css() -> str:
    """@font-face con las dos fuentes incrustadas en base64 (el informe HTML no carga nada de fuera)."""
    out = []
    for family, f in FONT_FILES.items():
        data = base64.b64encode((ASSETS / "fonts" / f).read_bytes()).decode("ascii")
        out.append(f'@font-face{{font-family:"{family}";src:url(data:font/ttf;base64,{data}) format("truetype")}}')
    return "".join(out)
