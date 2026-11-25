"""Identidad de Rotorscope: símbolo "keyphasor" y wordmark, en SVG limpio (docs/assets/brand/).

Idea única: la marca de referencia del eje (keyphasor), la muesca que el sensor ve una vez por vuelta. Símbolo = anillo
grueso (rotor visto de frente) con una muesca ámbar en el borde exterior, a la 1 en punto (30° desde las 12).
Geometría exacta sobre una rejilla de 64 (o 16 para la versión small): el anillo y la muesca son trazados separados
que encajan sin solaparse (arcos y rectas calculados, no booleanas aproximadas).

Wordmark "rotorscope": texto convertido a trazados con fontTools (instancia de peso 500 de la fuente variable),
posiciones con HarfBuzz (kerning de la fuente) + tracking −1,2 % + ajustes de kerning a mano. Las "o" se sustituyen
por anillos construidos (círculos exactos; corrección óptica: diámetro = altura real de la "o" de la fuente, con su
desbordamiento sobre la altura x). Solo la última "o" lleva la muesca ámbar del símbolo.

Uso: uv run --group brand python scripts/make_brand.py      (escribe los SVG; preview y PNG: scripts/make_brand_art.py)
"""

from __future__ import annotations

import io
import math
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "assets" / "brand"
FONTS = OUT / "fonts"
ANGLE = math.radians(30.0)  # la 1 en punto
WEIGHT = 500
TRACKING = -0.012  # em
FONT_FILES = {"geist": "Geist-wght.ttf", "inter-tight": "InterTight-wght.ttf", "space-grotesk": "SpaceGrotesk-wght.ttf"}
# Kerning a mano (milésimas de em, sobre lo que da HarfBuzz), revisado a ojo en renders de 1260 px de ancho.
KERN = {
    "geist": {("r", "o"): -28, ("o", "r"): -4, ("t", "o"): -6, ("r", "s"): -10, ("s", "c"): 4, ("o", "p"): -12},
    "inter-tight": {("r", "o"): -30, ("o", "r"): -6, ("t", "o"): -8, ("r", "s"): -12, ("s", "c"): 4, ("o", "p"): -12},
    "space-grotesk": {("r", "o"): -24, ("o", "r"): -2, ("t", "o"): -6, ("r", "s"): -10, ("s", "c"): 2, ("o", "p"): -10},
}


@dataclass(frozen=True)
class Notch:
    """Muesca a la 1 en punto: ancho tangencial `w` y profundidad radial desde el borde exterior (`depth` ≥ t =
    atraviesa el anillo)."""

    w: float
    depth: float


@dataclass(frozen=True)
class Variant:
    name: str
    r: float  # radio exterior
    t: float  # grosor del anillo
    notch: Notch


GRID = 64.0
VARIANTS = {
    "a": Variant("a · anillo fino, muesca pasante", 30.0, 8.0, Notch(8.0, 8.0)),
    "b": Variant("b · anillo medio, muesca de chavetero", 30.0, 11.0, Notch(9.0, 6.0)),
    "c": Variant("c · anillo grueso, muesca pasante estrecha", 30.0, 14.0, Notch(7.0, 14.0)),
}
SMALL = Variant("small · 16–32 px", 7.5, 3.5, Notch(4.25, 3.5))  # rejilla de 16


def f(x: float) -> str:
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def ring_paths(cx: float, cy: float, v: Variant, notched: bool = True) -> tuple[str, str]:
    """(trazado neutro del anillo, trazado ámbar de la muesca). Sin muesca: anillo completo y "" (y hacia abajo)."""
    r_o, r_i = v.r, v.r - v.t
    if not notched:
        return (f"M{f(cx + r_o)} {f(cy)}A{f(r_o)} {f(r_o)} 0 1 1 {f(cx - r_o)} {f(cy)}"
                f"A{f(r_o)} {f(r_o)} 0 1 1 {f(cx + r_o)} {f(cy)}Z"
                f"M{f(cx + r_i)} {f(cy)}A{f(r_i)} {f(r_i)} 0 1 0 {f(cx - r_i)} {f(cy)}"
                f"A{f(r_i)} {f(r_i)} 0 1 0 {f(cx + r_i)} {f(cy)}Z", "")
    u = (math.sin(ANGLE), -math.cos(ANGLE))  # radial hacia fuera
    t = (math.cos(ANGLE), math.sin(ANGLE))  # tangencial, sentido horario

    def p(x: float, y: float) -> str:  # x tangencial, y radial
        return f"{f(cx + x * t[0] + y * u[0])} {f(cy + x * t[1] + y * u[1])}"

    h = v.notch.w / 2
    y_o = math.sqrt(r_o**2 - h**2)
    if v.notch.depth >= v.t:  # pasante: el anillo queda en C
        y_i = math.sqrt(r_i**2 - h**2)
        ring = (f"M{p(h, y_o)}A{f(r_o)} {f(r_o)} 0 1 1 {p(-h, y_o)}L{p(-h, y_i)}"
                f"A{f(r_i)} {f(r_i)} 0 1 0 {p(h, y_i)}Z")
        amber = (f"M{p(-h, y_o)}A{f(r_o)} {f(r_o)} 0 0 1 {p(h, y_o)}L{p(h, y_i)}"
                 f"A{f(r_i)} {f(r_i)} 0 0 0 {p(-h, y_i)}Z")
        return ring, amber
    y_b = r_o - v.notch.depth  # chavetero: fondo plano dentro del anillo
    ring = (f"M{p(h, y_o)}A{f(r_o)} {f(r_o)} 0 1 1 {p(-h, y_o)}L{p(-h, y_b)}L{p(h, y_b)}Z"
            f"M{f(cx + r_i)} {f(cy)}A{f(r_i)} {f(r_i)} 0 1 0 {f(cx - r_i)} {f(cy)}"
            f"A{f(r_i)} {f(r_i)} 0 1 0 {f(cx + r_i)} {f(cy)}Z")
    amber = f"M{p(-h, y_o)}A{f(r_o)} {f(r_o)} 0 0 1 {p(h, y_o)}L{p(h, y_b)}L{p(-h, y_b)}Z"
    return ring, amber


def svg(w: float, h: float, ink: str, amber: str, neutral_d: str, amber_d: str, title: str = "Rotorscope") -> str:
    """SVG mínimo (sin metadatos): un trazado neutro y uno ámbar."""
    body = f'<path fill="{ink}" d="{neutral_d}"/>' + (f'<path fill="{amber}" d="{amber_d}"/>' if amber_d else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}" role="img" aria-label="{title}">'
            f"<title>{title}</title>{body}</svg>\n")


def symbol(v: Variant, ink: str, amber: str, grid: float = GRID) -> str:
    ring, notch = ring_paths(grid / 2, grid / 2, v)
    return svg(grid, grid, ink, amber, ring, notch)


# ------------------------------------------------------------------------------------------------- wordmark
@cache
def _font(key: str, weight: int = WEIGHT) -> tuple[bytes, Any]:
    """Instancia estática (peso `weight`) de la fuente variable: (bytes del TTF, TTFont)."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    font = instantiateVariableFont(TTFont(FONTS / FONT_FILES[key]), {"wght": weight})
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue(), font


def _contour_boxes(glyphset: object, name: str) -> list[tuple[float, float, float, float]]:
    from fontTools.pens.recordingPen import DecomposingRecordingPen

    pen = DecomposingRecordingPen(glyphset)
    glyphset[name].draw(pen)  # type: ignore[index]
    boxes, pts = [], []
    for op, args in pen.value:
        pts += [a for a in args if a is not None]
        if op in ("closePath", "endPath"):
            xs, ys = [q[0] for q in pts], [q[1] for q in pts]
            boxes.append((min(xs), min(ys), max(xs), max(ys)))
            pts = []
    return sorted(boxes, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]), reverse=True)


def _advances(data: bytes, text: str) -> list[int]:
    """Avances con el kerning de la fuente (HarfBuzz)."""
    import uharfbuzz as hb

    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb.Font(hb.Face(data)), buf, {"kern": True, "liga": False})
    return [p.x_advance for p in buf.glyph_positions]


def text_paths(key: str, text: str, weight: int = 400) -> tuple[str, float, float]:
    """Texto convertido a trazados (unidades de la fuente, línea base en y = 0, y hacia abajo).
    Devuelve (d, ancho, unidades por em)."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen

    data, font = _font(key, weight)
    gs, cmap = font.getGlyphSet(), font.getBestCmap()  # type: ignore[attr-defined]
    pen = SVGPathPen(gs)
    x = 0.0
    for ch, a in zip(text, _advances(data, text), strict=True):
        gs[cmap[ord(ch)]].draw(TransformPen(pen, (1, 0, 0, -1, x, 0)))
        x += a
    return pen.getCommands(), x, float(font["head"].unitsPerEm)  # type: ignore[index]


def wordmark(key: str, notch_variant: Variant, ink: str, amber: str) -> tuple[str, float, float, float]:
    """SVG del wordmark en unidades de la fuente (y hacia abajo, línea base en y = ascendente).
    Devuelve (svg, ancho, alto, altura x)."""
    neutral, amber_d, width, height, x_height, _ = wordmark_paths(key, notch_variant)
    return svg(width, height, ink, amber, neutral, amber_d), width, height, x_height


def wordmark_paths(key: str, notch_variant: Variant) -> tuple[str, str, float, float, float, float]:
    """(trazado neutro, trazado ámbar, ancho, alto, altura x, línea base) del wordmark en unidades de la fuente."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen

    data, font = _font(key)
    upem = font["head"].unitsPerEm  # type: ignore[index]
    gs = font.getGlyphSet()  # type: ignore[attr-defined]
    cmap = font.getBestCmap()  # type: ignore[attr-defined]
    text = "rotorscope"
    adv = _advances(data, text)
    o_name = cmap[ord("o")]
    (ox0, oy0, ox1, oy1), (ix0, iy0, ix1, iy1) = _contour_boxes(gs, o_name)[:2]
    d_o = oy1 - oy0  # diámetro = altura real de la "o" (con desbordamiento sobre la altura x)
    stroke = ((ox1 - ox0) - (ix1 - ix0) + (oy1 - oy0) - (iy1 - iy0)) / 4  # media de las astas horizontal y vertical
    lsb, o_adv = ox0, gs[o_name].width
    rsb = o_adv - ox1
    x_height = font["OS/2"].sxHeight  # type: ignore[index]
    asc = max(oy1, font["OS/2"].sCapHeight)  # type: ignore[index]
    baseline = asc
    neutral: list[str] = []
    amber_d = ""
    x = 0.0
    last_o = text.rindex("o")
    kern = KERN[key]
    for i, ch in enumerate(text):
        if ch == "o":
            r = d_o / 2
            cx, cy = x + lsb + r, baseline - (oy0 + r)
            v = Variant("o", r, stroke, Notch(notch_variant.notch.w * stroke / notch_variant.t,
                                               notch_variant.notch.depth * stroke / notch_variant.t))
            ring, nd = ring_paths(cx, cy, v, notched=(i == last_o))
            neutral.append(ring)
            amber_d = nd or amber_d
            step = lsb + d_o + rsb + (adv[i] - o_adv)  # conserva el kerning de HarfBuzz del par
        else:
            pen = SVGPathPen(gs)
            gs[cmap[ord(ch)]].draw(TransformPen(pen, (1, 0, 0, -1, x, baseline)))
            neutral.append(pen.getCommands())
            step = adv[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        x += step + TRACKING * upem + kern.get((ch, nxt), 0) * upem / 1000
    width = x - TRACKING * upem
    height = baseline - min(0.0, font["OS/2"].sTypoDescender)  # type: ignore[index]
    return "".join(neutral), amber_d, width, height, float(x_height), baseline


def main() -> None:
    from rotorscope.palette import DARK, LIGHT

    OUT.mkdir(parents=True, exist_ok=True)
    for old in [*OUT.glob("logo-*.svg"), *OUT.glob("mark-*.svg")]:  # identidad anterior (descartada)
        old.unlink()
    for theme, pal in (("dark", DARK), ("light", LIGHT)):
        for k, v in VARIANTS.items():
            (OUT / f"symbol-{k}-{theme}.svg").write_text(symbol(v, pal["text"], pal["brand"]), encoding="utf-8")
        (OUT / f"symbol-small-{theme}.svg").write_text(symbol(SMALL, pal["text"], pal["brand"], 16.0),
                                                       encoding="utf-8")
        for key in FONT_FILES:
            s, *_ = wordmark(key, VARIANTS["a"], pal["text"], pal["brand"])
            (OUT / f"wordmark-{key}-{theme}.svg").write_text(s, encoding="utf-8")
    print("\n".join(sorted(p.name for p in OUT.glob("*.svg"))))


if __name__ == "__main__":
    main()
