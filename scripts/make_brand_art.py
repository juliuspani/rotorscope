"""Sistema gráfico de Rotorscope: banner-dark/light.svg (README), social-preview.png (1280×640) y preview.png para
elegir variante (docs/assets/brand/).

Los dibujos son datos reales, no ilustraciones: espectros de envolvente calculados con la API (dsp.envelope_spectrum
en la banda de máxima curtosis espectral) sobre
- CWRU (desarrollo): OR021, IR021 y B021 a 0 HP (pista exterior, pista interior y bola), y el rodamiento sano;
- Ottawa, el recorte del repositorio (examples/data): rodamiento 1 sano y con fallo en la pista interior.
Líneas finas en neutros; los picos de avería (máximo a ±2 % de k·frecuencia de defecto, k = 1..3, con la geometría
verificada) en ámbar. En results/ no hay órbitas: ningún banco tiene sondas de proximidad X-Y, así que no se dibujan.

Uso: uv run --group brand python scripts/make_brand_art.py [--symbol a|b|c] [--font geist|inter-tight|space-grotesk]
(necesita data/cwru; ver scripts/get_data.py)
"""

from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_brand as mb  # noqa: E402

from rotorscope.palette import DARK, LIGHT, THEMES  # noqa: E402

ROOT = mb.ROOT
OUT = mb.OUT
TAGLINE = ["Rotating-machinery diagnostics that know their limits:",
           "alarms calibrated against the machine's own healthy history,",
           "physical evidence, explicit abstention."]
F_MAX = 420.0


# ---------------------------------------------------------------------------------------------------- datos
def spectra() -> list[dict[str, Any]]:
    """Espectros de envolvente reales normalizados (0–1) con los picos de avería marcados."""
    from rotorscope.dsp import envelope_spectrum, max_sk_band
    from rotorscope.io import cwru, ottawa
    from rotorscope.physics import defect_frequencies

    def one(x: np.ndarray, fs: float, f_sh: float, defect_hz: float | None, label: str) -> dict[str, Any]:
        f, a = envelope_spectrum(x, fs, max_sk_band(x, fs))
        sel = (f > 2) & (f <= F_MAX)
        f, a = f[sel], a[sel]
        a = a / np.percentile(a, 99.9)
        peaks = []
        if defect_hz is not None:
            for k in (1, 2, 3):
                w = np.flatnonzero((f > 0.98 * k * defect_hz) & (f < 1.02 * k * defect_hz))
                if w.size:
                    i = w[np.argmax(a[w])]
                    peaks.append((float(f[i]), float(min(a[i], 1.0))))
        return {"label": label, "f": f, "a": np.clip(a, 0, 1), "peaks": peaks}

    recs = {r.meta["bearing_id"]: r for r in cwru.load_all(ROOT / "data" / "cwru")}
    out = []
    for bid, key, lab in (("cwru-normal-0hp", None, "CWRU sano"), ("cwru-OR021-0hp", "BPFO", "CWRU pista exterior"),
                          ("cwru-IR021-0hp", "BPFI", "CWRU pista interior"), ("cwru-B021-0hp", "BSF", "CWRU bola")):
        r = recs[bid]
        f_sh = float(r.meta["rpm"]) / 60.0  # type: ignore[arg-type]
        out.append(one(r.signal, r.fs, f_sh, cwru.DEFECT_MULTIPLES[key] * f_sh if key else None, lab))
    meta = json.loads((ROOT / "examples" / "data" / "ottawa_meta.json").read_text(encoding="utf-8"))
    geom = ottawa.GEOMETRIES["6203ZZ"]
    for name, faulty, lab in (("ottawa_H_1_0.npy", False, "Ottawa sano"),
                              ("ottawa_I_1_2_2s.npy", True, "Ottawa pista interior")):
        x = np.load(ROOT / "examples" / "data" / name).astype(np.float64)
        f_sh = float(meta[name]["rpm"]) / 60.0
        out.append(one(x, float(meta[name]["fs"]), f_sh, defect_frequencies(geom, f_sh)["BPFI"] if faulty else None,
                       lab))
    return out


# --------------------------------------------------------------------------------------------- composición
def ridges(sp: list[dict[str, Any]], x0: float, y0: float, w: float, h: float, pal: dict[str, str]) -> str:
    """Espectros apilados (líneas finas neutras) con los picos de avería en ámbar."""
    n = len(sp)
    step = h / (n + 1.2)
    amp = step * 1.5
    parts = []
    for j, s in enumerate(sp):
        base = y0 + step * (j + 1.6)
        bins = np.minimum((s["f"] / F_MAX * 700).astype(int), 699)  # máximo por columna: picos nítidos, SVG ligero
        top = np.zeros(700)
        np.maximum.at(top, bins, s["a"])
        xs = x0 + (np.arange(700) + 0.5) / 700 * w
        ys = base - top * amp
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in zip(xs, ys, strict=True))
        parts.append(f'<path d="{d}" fill="none" stroke="{pal["text2"]}" stroke-opacity="0.5" stroke-width="0.8" '
                     'stroke-linejoin="round"/>')
        for fp, ap in s["peaks"]:
            xp, yp = x0 + fp / F_MAX * w, base - ap * amp
            parts.append(f'<path d="M{xp:.1f} {base:.1f}V{yp:.1f}" stroke="{pal["brand"]}" stroke-width="1.6"/>'
                         f'<circle cx="{xp:.1f}" cy="{yp:.1f}" r="2.6" fill="{pal["brand"]}"/>')
    return "".join(parts)


def lockup(pal: dict[str, str], variant: str, font: str, size: float, x: float, y: float) -> tuple[str, float]:
    """Símbolo + wordmark; `size` = diámetro del símbolo; (x, y) = esquina superior izquierda. Devuelve (svg, ancho)."""
    v = mb.VARIANTS[variant]
    ring, notch = mb.ring_paths(mb.GRID / 2, mb.GRID / 2, v)
    k_sym = size / (2 * v.r)
    off = mb.GRID / 2 - v.r
    sym = (f'<g transform="translate({x - off * k_sym:.2f} {y - off * k_sym:.2f}) scale({k_sym:.4f})">'
           f'<path fill="{pal["text"]}" d="{ring}"/><path fill="{pal["brand"]}" d="{notch}"/></g>')
    neutral, amber, w_wm, _h, xh, base = mb.wordmark_paths(font, mb.VARIANTS[variant])
    k = 0.56 * size / xh
    wx = x + size * 1.28
    wy = y + size / 2 + xh * k / 2 - base * k  # el centro de la altura x, al centro del símbolo
    wm = (f'<g transform="translate({wx:.2f} {wy:.2f}) scale({k:.5f})"><path fill="{pal["text"]}" d="{neutral}"/>'
          f'<path fill="{pal["brand"]}" d="{amber}"/></g>')
    return sym + wm, size * 1.28 + w_wm * k


def text_block(lines: list[str], font: str, px: float, x: float, y: float, color: str, lead: float = 1.45) -> str:
    out = []
    for i, line in enumerate(lines):
        d, _w, upem = mb.text_paths(font, line, 400)
        k = px / upem
        out.append(f'<g transform="translate({x:.1f} {y + i * px * lead:.1f}) scale({k:.5f})">'
                   f'<path fill="{color}" d="{d}"/></g>')
    return "".join(out)


def canvas(w: int, h: int, pal: dict[str, str], body: str, title: str) -> str:
    grid = "".join(f'<path d="M0 {y}H{w}" stroke="{pal["line"]}" stroke-opacity="0.35" stroke-width="1"/>'
                   for y in range(40, h, 40))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
            f'<title>{title}</title><rect width="{w}" height="{h}" fill="{pal["bg"]}"/>{grid}{body}</svg>\n')


def banner(sp: list[dict[str, Any]], pal: dict[str, str], variant: str, font: str) -> str:
    w, h = 1280, 320
    lk, _ = lockup(pal, variant, font, 64, 56, 70)
    tag = text_block(TAGLINE, font, 17, 58, 196, pal["text2"])
    return canvas(w, h, pal, ridges(sp, 640, 18, 600, h - 30, pal) + lk + tag, "Rotorscope")


def social(sp: list[dict[str, Any]], pal: dict[str, str], variant: str, font: str) -> str:
    w, h = 1280, 640
    lk, _ = lockup(pal, variant, font, 96, 80, 96)
    tag = text_block(TAGLINE, font, 26, 82, 262, pal["text2"])
    return canvas(w, h, pal, ridges(sp, 80, 400, 1120, 230, pal) + lk + tag, "Rotorscope")


# ----------------------------------------------------------------------------------------------------- PNG
def png(svg_text: str, width: int) -> Any:
    import resvg_py
    from PIL import Image

    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg_text, width=width)))).convert("RGBA")


def preview(sp: list[dict[str, Any]], variant: str, font: str) -> None:
    """Hoja para elegir: las 3 variantes del símbolo (y su render a 16/32/128 px), la versión small, el wordmark con
    las 3 fuentes, el banner, la social preview y una figura con la paleta; en fondo oscuro y claro."""
    from PIL import Image, ImageDraw, ImageFont

    col_w = 1240
    font_bytes, _ = mb._font("space-grotesk", 400)

    def label_font(px: int) -> Any:
        return ImageFont.truetype(io.BytesIO(font_bytes), px)

    cols = []
    for theme in ("dark", "light"):
        pal = THEMES[theme]
        im = Image.new("RGBA", (col_w, 2600), pal["bg"])
        d = ImageDraw.Draw(im)
        y = 30

        def label(text: str, yy: float, px: int = 22, color: str = pal["text2"], draw: Any = d) -> None:
            draw.text((40, yy), text, font=label_font(px), fill=color)

        label(f"Rotorscope · identidad · fondo {'oscuro' if theme == 'dark' else 'claro'}", y, 28, pal["text"])
        y += 60
        label("Símbolo: 3 variantes (render con resvg a 200, 128, 32 y 16 px)", y)
        y += 40
        for i, v in enumerate(mb.VARIANTS.values()):
            x = 40 + i * 400
            s = mb.symbol(v, pal["text"], pal["brand"])
            im.alpha_composite(png(s, 200), (x, int(y)))
            im.alpha_composite(png(s, 128), (x + 215, int(y)))
            im.alpha_composite(png(s, 32), (x + 215, int(y) + 140))
            im.alpha_composite(png(s, 16), (x + 260, int(y) + 148))
            d.text((x, y + 215), v.name, font=label_font(17), fill=pal["text2"])
        y += 260
        small = mb.symbol(mb.SMALL, pal["text"], pal["brand"], 16.0)
        label("Versión small (rejilla de 16) a 32 y 16 px:", y + 6, 18)
        im.alpha_composite(png(small, 32), (440, int(y)))
        im.alpha_composite(png(small, 16), (490, int(y) + 8))
        y += 70
        label(f"Wordmark (peso 500, a trazados; la última «o» con la muesca de la variante {variant})", y)
        y += 40
        for key in mb.FONT_FILES:
            s, *_ = mb.wordmark(key, mb.VARIANTS[variant], pal["text"], pal["brand"])
            wm = png(s, 620)
            im.alpha_composite(wm, (40, int(y)))
            d.text((700, y + wm.height / 2 - 12), key + ("  ← recomendada" if key == font else ""),
                   font=label_font(20), fill=pal["text2"])
            y += wm.height + 30
        label(f"Banner del README (variante {variant}, {font})", y)
        y += 40
        b = png(banner(sp, pal, variant, font), 1160)
        im.alpha_composite(b, (40, int(y)))
        y += b.height + 30
        label("Social preview (1280 × 640)", y)
        y += 40
        so = png(social(sp, pal, variant, font), 580)
        im.alpha_composite(so, (40, int(y)))
        fig = Image.open(ROOT / "docs" / "assets" / "figures" /
                         f"validity_fpr_vs_alpha{'' if theme == 'dark' else '-light'}.png").convert("RGBA")
        fig.thumbnail((560, 460))
        im.alpha_composite(fig, (640, int(y)))
        d.text((640, y - 40), "Figura con la paleta nueva", font=label_font(22), fill=pal["text2"])
        y += max(so.height, fig.height) + 40
        cols.append(im.crop((0, 0, col_w, int(y))))
    h = max(c.height for c in cols)
    sheet = Image.new("RGB", (col_w * 2, h), DARK["bg"])
    sheet.paste(cols[0], (0, 0))
    sheet.paste(Image.new("RGB", (col_w, h), LIGHT["bg"]), (col_w, 0))
    sheet.paste(cols[1], (col_w, 0))
    sheet.save(OUT / "preview.png", optimize=True)


def preview_finishes(font: str) -> None:
    """Hoja de acabados del anillo b: cada acabado a 512 y 128 px, la validación a 48 px (con detalle) y 32 px (anillo
    liso), un recorte ×4 de la muesca (render vectorial a 2048 px) y el wordmark; en fondo oscuro y claro."""
    from PIL import Image, ImageDraw, ImageFont

    font_bytes, _ = mb._font("space-grotesk", 400)

    def lf(px: int) -> Any:
        return ImageFont.truetype(io.BytesIO(font_bytes), px)

    # zona de la muesca: centro a r = 27 sobre la dirección de la 1 en punto (rejilla de 64) → ×32 a 2048 px
    cx = (mb.GRID / 2 + 27 * np.sin(mb.ANGLE)) * 32
    cy = (mb.GRID / 2 - 27 * np.cos(mb.ANGLE)) * 32
    box = (int(cx) - 256, int(cy) - 256, int(cx) + 256, int(cy) + 256)
    width, row_h = 1900, 600
    blocks = []
    for theme in ("dark", "light"):
        pal = THEMES[theme]
        im = Image.new("RGBA", (width, 80 + row_h * len(mb.FINISHES)), pal["bg"])
        d = ImageDraw.Draw(im)
        d.text((30, 24), f"Acabados del anillo b · fondo {'oscuro' if theme == 'dark' else 'claro'} · wordmark {font}",
               font=lf(28), fill=pal["text"])
        plain = mb.finish_symbol("liso", theme, pal["text"], pal["brand"])
        wm_svg, *_ = mb.wordmark(font, mb.VARIANTS["b"], pal["text"], pal["brand"])
        wm = png(wm_svg, 520)
        for i, (key, desc) in enumerate(mb.FINISHES.items()):
            y = 80 + i * row_h
            s = mb.finish_symbol(key, theme, pal["text"], pal["brand"])
            d.text((30, y), f"{i + 1}. {desc}", font=lf(22), fill=pal["text"])
            im.alpha_composite(png(s, 512), (30, y + 40))
            im.alpha_composite(png(s, 128), (575, y + 40))
            im.alpha_composite(png(s, 48), (575, y + 200))
            im.alpha_composite(png(plain, 32), (640, y + 208))
            for txt, yy in (("128 px", y + 172), ("48 px (con detalle)", y + 255), ("32 px (liso)", y + 275)):
                d.text((575, yy), txt, font=lf(15), fill=pal["text2"])
            zoom = png(s, 2048).crop(box)
            im.alpha_composite(zoom, (790, y + 40))
            d.rectangle((790, y + 40, 1301, y + 551), outline=pal["line"])
            d.text((790, y + 558), "muesca ×4 (render vectorial a 2048 px)", font=lf(15), fill=pal["text2"])
            im.alpha_composite(wm, (1350, int(y + 40 + 256 - wm.height / 2)))
        blocks.append(im)
    sheet = Image.new("RGB", (width, sum(b.height for b in blocks)))
    yy = 0
    for b in blocks:
        sheet.paste(b, (0, yy))
        yy += b.height
    sheet.save(OUT / "preview-acabados.png", optimize=True)
    print(f"preview-acabados.png: {(OUT / 'preview-acabados.png').stat().st_size / 1024:.0f} KB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", default="b", choices=list(mb.VARIANTS))
    ap.add_argument("--font", default="space-grotesk", choices=list(mb.FONT_FILES))
    ap.add_argument("--finishes", action="store_true", help="Solo la hoja de acabados del anillo b.")
    a = ap.parse_args()
    if a.finishes:
        preview_finishes(a.font)
        return
    sp = spectra()
    for theme, pal in THEMES.items():
        (OUT / f"banner-{theme}.svg").write_text(banner(sp, pal, a.symbol, a.font), encoding="utf-8")
    png(social(sp, DARK, a.symbol, a.font), 1280).convert("RGB").save(OUT / "social-preview.png", optimize=True)
    preview(sp, a.symbol, a.font)
    for f in sorted(OUT.glob("*.*")):
        print(f"{f.name}: {f.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
