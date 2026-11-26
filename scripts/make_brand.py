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
SMALL = Variant("small · 16–32 px", 7.5, 3.5, Notch(3.25, 2.0))  # rejilla de 16; chavetero como b, anillo liso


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


# ------------------------------------------------------------------------- acabados del anillo b (Paso 11)
# Solo formas planas: bandas concéntricas exactas, todas cortadas por el mismo chavetero. Grosores en fracción del
# diámetro (D = 2R), así escalan con el símbolo. Por debajo de 48 px se usa el anillo liso (el detalle no se lee).
FINISHES = {
    "ranura": "ranura mecanizada: línea concéntrica fina separada por un hueco",
    "chaflan": "chaflán: banda exterior fina en otro tono",
    "doble-filo": "doble filo: filos finos en el borde exterior e interior, en otro tono",
}
GROOVE_BAND, GROOVE_GAP = 0.06, 0.013  # banda exterior (ranura) y hueco, × D
CHAMFER = 0.035  # × D
EDGE = 0.02  # × D
TONE = {"dark": "#B9C0C8", "light": "#48515C"}  # tono "algo distinto" del cuerpo (#E8EBEF / #111418)


def band_path(cx: float, cy: float, r1: float, r2: float, h: float, y_b: float) -> str:
    """Corona circular [r1, r2] menos la ranura del chavetero (|x| ≤ h, y ≥ y_b en el marco de la muesca).

    Tres casos exactos: la ranura atraviesa la corona (queda en C), le hace una muesca de fondo plano, o no la toca."""
    u = (math.sin(ANGLE), -math.cos(ANGLE))
    t = (math.cos(ANGLE), math.sin(ANGLE))

    def p(x: float, y: float) -> str:
        return f"{f(cx + x * t[0] + y * u[0])} {f(cy + x * t[1] + y * u[1])}"

    def circle(r: float, sweep: int) -> str:
        return (f"M{f(cx + r)} {f(cy)}A{f(r)} {f(r)} 0 1 {sweep} {f(cx - r)} {f(cy)}"
                f"A{f(r)} {f(r)} 0 1 {sweep} {f(cx + r)} {f(cy)}Z")

    y_o2 = math.sqrt(r2**2 - h**2)
    y_o1 = math.sqrt(r1**2 - h**2)
    if y_b >= y_o2:  # la ranura no llega a esta corona
        return circle(r2, 1) + circle(r1, 0)
    if y_b <= y_o1:  # la atraviesa: corona en C
        return (f"M{p(h, y_o2)}A{f(r2)} {f(r2)} 0 1 1 {p(-h, y_o2)}L{p(-h, y_o1)}"
                f"A{f(r1)} {f(r1)} 0 1 0 {p(h, y_o1)}Z")
    return f"M{p(h, y_o2)}A{f(r2)} {f(r2)} 0 1 1 {p(-h, y_o2)}L{p(-h, y_b)}L{p(h, y_b)}Z" + circle(r1, 0)


def finish_symbol(finish: str, theme: str, ink: str, amber: str, v: Variant | None = None) -> str:
    """Símbolo b con el acabado `finish` (o liso si finish == "liso"): trazado del cuerpo, del tono y de la muesca."""
    v = v or VARIANTS["b"]
    c = GRID / 2
    r_o, r_i, d = v.r, v.r - v.t, 2 * v.r
    h, y_b = v.notch.w / 2, v.r - v.notch.depth
    _, notch = ring_paths(c, c, v)
    body, tone = "", ""
    if finish == "liso":
        body = band_path(c, c, r_i, r_o, h, y_b)
    elif finish == "ranura":
        r_g2 = r_o - GROOVE_BAND * d
        r_g1 = r_g2 - GROOVE_GAP * d
        body = band_path(c, c, r_g2, r_o, h, y_b) + band_path(c, c, r_i, r_g1, h, y_b)
    elif finish == "chaflan":
        r_c = r_o - CHAMFER * d
        tone = band_path(c, c, r_c, r_o, h, y_b)
        body = band_path(c, c, r_i, r_c, h, y_b)
    elif finish == "doble-filo":
        e = EDGE * d
        tone = band_path(c, c, r_o - e, r_o, h, y_b) + band_path(c, c, r_i, r_i + e, h, y_b)
        body = band_path(c, c, r_i + e, r_o - e, h, y_b)
    else:
        raise ValueError(finish)
    paths = f'<path fill="{ink}" d="{body}"/>' + (f'<path fill="{TONE[theme]}" d="{tone}"/>' if tone else "")
    paths += f'<path fill="{amber}" d="{notch}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(GRID)} {f(GRID)}" role="img" '
            f'aria-label="Rotorscope"><title>Rotorscope</title>{paths}</svg>\n')


# ---------------------------------------------------------------------- símbolo FINAL (b + ranura, Paso 11)
# Elección de Julián: anillo b + acabado "ranura mecanizada" + Space Grotesk. La muesca es una CHAVETA encajada en su
# chavetero: lados paralelos y simétricos respecto al eje radial de la 1 en punto, cara exterior a ras del círculo
# exterior (el mismo arco), fondo plano y esquinas vivas en todas partes. El chavetero es más ancho y profundo que la
# chaveta por una holgura igual al hueco de la ranura, así se lee como una pieza encajada y no como un rectángulo
# encima; la ranura y la banda exterior se interrumpen en los lados del chavetero.
FINAL = VARIANTS["b"]
CLEARANCE = GROOVE_GAP  # holgura chaveta–chavetero = hueco de la ranura (× D)
PLAIN_BELOW_PX = 96  # por debajo, anillo liso. Julián pidió 48, pero a 48 px el hueco de la ranura mide 0,58 px y
# se empasta en gris (review/final-check.png); el trazo mínimo llega a 1 px a 82 px → umbral redondo de 96 px.
FONT = "space-grotesk"
WM_KEY = Notch(1.15, 0.75)  # chaveta de la última "o", en múltiplos del asta de la "o" (corrección óptica, ver abajo)
LOCKUP_GAP_K = 2.0  # separación símbolo–wordmark, en anchos de chaveta (k)
CLEAR_SPACE_K = 2.0  # margen de protección alrededor del logo, en k


def key_path(cx: float, cy: float, r_o: float, h: float, y_b: float) -> str:
    """Chaveta: |x| ≤ h, de y_b (fondo plano) al círculo exterior (cara a ras, mismo arco)."""
    u = (math.sin(ANGLE), -math.cos(ANGLE))
    t = (math.cos(ANGLE), math.sin(ANGLE))

    def p(x: float, y: float) -> str:
        return f"{f(cx + x * t[0] + y * u[0])} {f(cy + x * t[1] + y * u[1])}"

    y_o = math.sqrt(r_o**2 - h**2)
    return f"M{p(-h, y_o)}A{f(r_o)} {f(r_o)} 0 0 1 {p(h, y_o)}L{p(h, y_b)}L{p(-h, y_b)}Z"


def final_paths(plain: bool = False) -> tuple[str, str]:
    """(cuerpo, chaveta) del símbolo final en la rejilla de 64. plain=True: anillo liso para < 48 px."""
    c, v = GRID / 2, FINAL
    r_o, r_i, d = v.r, v.r - v.t, 2 * v.r
    h, y_b = v.notch.w / 2, v.r - v.notch.depth
    if plain:
        return band_path(c, c, r_i, r_o, h, y_b), key_path(c, c, r_o, h, y_b)
    g = CLEARANCE * d
    h_s, y_s = h + g, y_b - g  # chavetero = chaveta + holgura en los lados y en el fondo
    r_g2 = r_o - GROOVE_BAND * d
    r_g1 = r_g2 - GROOVE_GAP * d
    body = band_path(c, c, r_g2, r_o, h_s, y_s) + band_path(c, c, r_i, r_g1, h_s, y_s)
    return body, key_path(c, c, r_o, h, y_b)


def min_feature_px(size_px: float) -> float:
    """Trazo o hueco más fino del símbolo final (ranura, banda exterior, holgura) a `size_px` de lado."""
    d = 2 * FINAL.r
    return min(GROOVE_GAP * d, GROOVE_BAND * d, CLEARANCE * d) * size_px / GRID


def final_symbol(ink: str, amber: str, plain: bool = False) -> str:
    body, key = final_paths(plain)
    return svg(GRID, GRID, ink, amber, body, key)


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


def wordmark_paths(key: str, notch_variant: Variant, optical: bool = False,
                   ) -> tuple[str, str, float, float, float, float]:
    """(trazado neutro, trazado ámbar, ancho, alto, altura x, línea base) del wordmark en unidades de la fuente.

    optical=True (wordmark final): la chaveta de la última "o" NO es el chavetero del símbolo escalado (0,82 × 0,55
    asta), sino WM_KEY = 1,15 × 0,75 asta: con la "o" a 24–32 px de altura x el asta mide unos 4–5 px, y la chaveta
    escalada se quedaría en ~2 px de profundidad (se empasta); agrandada se lee como en el símbolo. Sin holgura: a ese
    tamaño sería subpíxel."""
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
            notch = (Notch(WM_KEY.w * stroke, WM_KEY.depth * stroke) if optical else
                     Notch(notch_variant.notch.w * stroke / notch_variant.t,
                           notch_variant.notch.depth * stroke / notch_variant.t))
            v = Variant("o", r, stroke, notch)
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


# ------------------------------------------------------------------------------------------------- lockup
@dataclass(frozen=True)
class Lockup:
    """Logo final en unidades de la fuente: símbolo + wordmark con las reglas de BRAND.md."""

    body: str  # cuerpo del símbolo + letras (neutro)
    amber: str  # chaveta del símbolo + chaveta de la última "o"
    width: float
    y0: float  # caja de tinta: y mínima…
    y1: float  # …y máxima
    k: float  # ancho de la chaveta del símbolo (unidad de las reglas)
    baseline: float
    x_height: float
    sym_size: float  # diámetro exterior del símbolo


def lockup_paths(plain_symbol: bool = False) -> Lockup:
    """Reglas del lockup (BRAND.md):
    1. alineación óptica: el AGUJERO del anillo mide lo mismo que la "o" del wordmark (altura x + desbordamiento) y
       comparte su centro, así el anillo apoya en la línea base y la altura x como una "o" grande;
    2. separación símbolo–primera letra (tinta) = LOCKUP_GAP_K · k, con k = ancho de la chaveta del símbolo;
    3. margen de protección = CLEAR_SPACE_K · k alrededor de la caja de tinta (lo dibuja BRAND.md)."""
    _, font = _font(FONT)
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    (_ox0, oy0, _ox1, oy1), *_ = _contour_boxes(gs, cmap[ord("o")])
    r_lsb = _contour_boxes(gs, cmap[ord("r")])[0][0]
    neutral, amber, w_wm, h_wm, xh, base = wordmark_paths(FONT, FINAL, optical=True)
    d_o = oy1 - oy0
    s = (d_o / 2) / (FINAL.r - FINAL.t)  # rejilla → unidades de la fuente
    cy = base - (oy0 + d_o / 2)  # centro de la "o" (y hacia abajo)
    k = FINAL.notch.w * s
    size = 2 * FINAL.r * s
    off = (GRID / 2 - FINAL.r) * s  # margen de la rejilla alrededor del anillo
    body_s, key_s = final_paths(plain_symbol)
    g_sym = f'<g transform="translate({f(-off)} {f(cy - GRID / 2 * s)}) scale({s:.5f})">'
    x_wm = size + LOCKUP_GAP_K * k - r_lsb
    y0, y1 = min(0.0, cy - size / 2), max(h_wm, cy + size / 2)
    body = (f'{g_sym}<path d="{body_s}"/></g><g transform="translate({f(x_wm)} 0)"><path d="{neutral}"/></g>')
    amb = f'{g_sym}<path d="{key_s}"/></g><g transform="translate({f(x_wm)} 0)"><path d="{amber}"/></g>'
    return Lockup(body, amb, x_wm + w_wm, y0, y1, k, base, float(xh), size)


def logo_svg(ink: str, amber: str, plain: bool = False) -> str:
    """Logo final; plain=True para usarlo con el símbolo por debajo de PLAIN_BELOW_PX."""
    lk = lockup_paths(plain)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {f(lk.y0)} {f(lk.width)} {f(lk.y1 - lk.y0)}" '
            f'role="img" aria-label="Rotorscope"><title>Rotorscope</title><g fill="{ink}">{lk.body}</g>'
            f'<g fill="{amber}">{lk.amber}</g></svg>\n')


def rules_svg() -> str:
    """Diagrama de las tres reglas del lockup (fondo claro), para BRAND.md."""
    from rotorscope.palette import LIGHT as P

    lk = lockup_paths()
    k, m = lk.k, CLEAR_SPACE_K * lk.k
    pad = 2.6 * k  # sitio para las etiquetas fuera del margen de protección
    x0, y0 = -m - pad * 0.3, lk.y0 - m - pad
    w, h = lk.width + 2 * m + pad * 0.3 + 6 * k, (lk.y1 - lk.y0) + 2 * m + pad + 4.6 * k
    sw = k * 0.06

    def label(txt: str, x: float, y: float, size: float = 0.9) -> str:
        d, _w, upem = text_paths(FONT, txt, 400)
        sc = size * k / upem
        return f'<g transform="translate({f(x)} {f(y)}) scale({sc:.5f})"><path fill="{P["text2"]}" d="{d}"/></g>'

    def line(xa: float, ya: float, xb: float, yb: float, color: str, dash: bool = True) -> str:
        da = f' stroke-dasharray="{f(k * 0.3)} {f(k * 0.2)}"' if dash else ""
        return (f'<path d="M{f(xa)} {f(ya)}L{f(xb)} {f(yb)}" stroke="{color}" stroke-width="{f(sw)}" '
                f'fill="none"{da}/>')

    base, top_x = lk.baseline, lk.baseline - lk.x_height
    sym_r = lk.sym_size
    first_ink = lk.sym_size + LOCKUP_GAP_K * k
    g = [f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(w)}" height="{f(h)}" fill="{P["bg"]}"/>',
         # 3. margen de protección
         f'<rect x="{f(-m)}" y="{f(lk.y0 - m)}" width="{f(lk.width + 2 * m)}" height="{f(lk.y1 - lk.y0 + 2 * m)}" '
         f'fill="none" stroke="{P["text2"]}" stroke-width="{f(sw)}" stroke-dasharray="{f(k * 0.3)} {f(k * 0.2)}"/>',
         label(f"3 · margen de protección = {CLEAR_SPACE_K:g}k", -m, lk.y0 - m - 0.5 * k),
         # 1. alineación: línea base y altura x
         line(-m, base, lk.width + m, base, P["text"]), line(-m, top_x, lk.width + m, top_x, P["text"]),
         label("línea base", lk.width + m + 0.3 * k, base + 0.3 * k, 0.75),
         label("altura x", lk.width + m + 0.3 * k, top_x + 0.3 * k, 0.75),
         f'<g fill="{P["text"]}">{lk.body}</g><g fill="{P["brand"]}">{lk.amber}</g>',
         # 2. separación símbolo–wordmark
         line(sym_r, lk.y1 + 0.7 * k, first_ink, lk.y1 + 0.7 * k, P["text"], dash=False),
         line(sym_r, lk.y1 + 0.3 * k, sym_r, lk.y1 + 1.1 * k, P["text"], dash=False),
         line(first_ink, lk.y1 + 0.3 * k, first_ink, lk.y1 + 1.1 * k, P["text"], dash=False),
         label(f"2 · separación = {LOCKUP_GAP_K:g}k", first_ink + 0.4 * k, lk.y1 + 1.0 * k, 0.75),
         # unidad k: ancho de la chaveta
         f'<rect x="{f(-m)}" y="{f(lk.y1 + m + 1.0 * k)}" width="{f(k)}" height="{f(k * 0.5)}" fill="{P["brand"]}"/>',
         label("k = ancho de la chaveta del símbolo", -m + 1.4 * k, lk.y1 + m + 1.55 * k),
         label("1 · el agujero del anillo = la «o»: apoya en la línea base y llega a la altura x",
               first_ink, lk.y0 - m - 1.6 * k)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f(x0)} {f(y0)} {f(w)} {f(h)}" role="img" '
            f'aria-label="Reglas del logo de Rotorscope"><title>Reglas del logo de Rotorscope</title>'
            f'{"".join(g)}</svg>\n')


def favicon_svg() -> str:
    """Favicon: versión small (anillo liso, rejilla de 16), con colores para pestaña clara y oscura."""
    from rotorscope.palette import DARK, LIGHT

    ring, key = ring_paths(8, 8, SMALL)
    css = (f".b{{fill:{LIGHT['text']}}}.k{{fill:{LIGHT['brand']}}}"
           f"@media (prefers-color-scheme:dark){{.b{{fill:{DARK['text']}}}.k{{fill:{DARK['brand']}}}}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><style>{css}</style>'
            f'<path class="b" d="{ring}"/><path class="k" d="{key}"/></svg>\n')


def write_favicons() -> None:
    import resvg_py
    from PIL import Image

    from rotorscope.palette import DARK, LIGHT

    (OUT / "favicon.svg").write_text(favicon_svg(), encoding="utf-8")
    small = symbol(SMALL, LIGHT["text"], LIGHT["brand"], 16.0)  # pestañas claras (lo más común)

    def render(s: str, px: int) -> Any:
        return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s, width=px)))).convert("RGBA")

    for px in (16, 32):
        render(small, px).save(OUT / f"favicon-{px}.png")
    render(small, 48).save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    touch = Image.new("RGBA", (180, 180), DARK["bg"])  # iOS: icono sobre grafito, símbolo con ranura (≥ 48 px)
    touch.alpha_composite(render(final_symbol(DARK["text"], DARK["brand"]), 132), (24, 24))
    touch.convert("RGB").save(OUT / "apple-touch-icon.png")


def main() -> None:
    from rotorscope.palette import DARK, LIGHT

    OUT.mkdir(parents=True, exist_ok=True)
    obsolete = [*OUT.glob("symbol-[abc]-*.svg"), *OUT.glob("wordmark-*-*.svg")]  # variantes ya decididas
    for old in obsolete:
        old.unlink()
    assert min_feature_px(128) >= 1.0, f"a 128 px un trazo de la ranura mide {min_feature_px(128):.2f} px"
    for theme, pal in (("dark", DARK), ("light", LIGHT)):
        (OUT / f"symbol-{theme}.svg").write_text(final_symbol(pal["text"], pal["brand"]), encoding="utf-8")
        (OUT / f"symbol-plain-{theme}.svg").write_text(final_symbol(pal["text"], pal["brand"], plain=True),
                                                       encoding="utf-8")
        (OUT / f"symbol-small-{theme}.svg").write_text(symbol(SMALL, pal["text"], pal["brand"], 16.0),
                                                       encoding="utf-8")
        neutral, amber, w, h, *_ = wordmark_paths(FONT, FINAL, optical=True)
        (OUT / f"wordmark-{theme}.svg").write_text(svg(w, h, pal["text"], pal["brand"], neutral, amber),
                                                   encoding="utf-8")
        (OUT / f"logo-{theme}.svg").write_text(logo_svg(pal["text"], pal["brand"]), encoding="utf-8")
        (OUT / f"logo-plain-{theme}.svg").write_text(logo_svg(pal["text"], pal["brand"], plain=True), encoding="utf-8")
    write_favicons()
    (OUT / "lockup-rules.svg").write_text(rules_svg(), encoding="utf-8")
    assert min_feature_px(PLAIN_BELOW_PX) >= 1.0
    print(f"trazo mínimo de la ranura: {min_feature_px(128):.2f} px a 128 px, {min_feature_px(PLAIN_BELOW_PX):.2f} px "
          f"a {PLAIN_BELOW_PX} px (umbral), {min_feature_px(48):.2f} px a 48 px (por eso, liso)")
    print("\n".join(sorted(p.name for p in OUT.iterdir() if p.is_file())))


if __name__ == "__main__":
    main()
