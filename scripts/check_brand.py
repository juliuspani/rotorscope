"""Hoja de comprobación del símbolo final (docs/assets/brand/review/final-check.png): recorte ×4 de la chaveta,
render a 512/128/48 px con ranura, 48 y 32 px lisos, logo, y la chaveta de la última "o" a 24 y 32 px de altura x.
Uso: uv run --group brand python scripts/check_brand.py"""

from __future__ import annotations

import io
import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_brand as mb  # noqa: E402

from rotorscope.palette import THEMES  # noqa: E402


def png(svg: str, width: int) -> Any:
    import resvg_py
    from PIL import Image

    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=width)))).convert("RGBA")


def main() -> None:
    from PIL import Image, ImageDraw, ImageFont

    fb, _ = mb._font(mb.FONT, 400)
    lf = ImageFont.truetype(io.BytesIO(fb), 18)
    cx = (mb.GRID / 2 + 27 * math.sin(mb.ANGLE)) * 32
    cy = (mb.GRID / 2 - 27 * math.cos(mb.ANGLE)) * 32
    box = (int(cx) - 256, int(cy) - 256, int(cx) + 256, int(cy) + 256)
    cols = []
    for theme, pal in THEMES.items():
        im = Image.new("RGBA", (1180, 1500), pal["bg"])
        d = ImageDraw.Draw(im)
        full = mb.final_symbol(pal["text"], pal["brand"])
        plain = mb.final_symbol(pal["text"], pal["brand"], plain=True)
        im.alpha_composite(png(full, 2048).crop(box), (20, 40))
        d.text((20, 10), f"chaveta ×4 ({theme})", font=lf, fill=pal["text2"])
        im.alpha_composite(png(full, 512), (560, 40))
        d.text((560, 10), "512 px", font=lf, fill=pal["text2"])
        y = 590
        for i, (s, px, lab) in enumerate(((full, 128, "128 ranura"), (full, 48, "48 ranura"), (plain, 48, "48 liso"),
                                           (plain, 32, "32 liso"))):
            im.alpha_composite(png(s, px), (20 + i * 170, y + 30))
            d.text((20 + i * 170, y), lab, font=lf, fill=pal["text2"])
        z = png(full, 48).resize((192, 192), Image.Resampling.NEAREST)
        im.alpha_composite(z, (720, y + 30))
        z2 = png(plain, 48).resize((192, 192), Image.Resampling.NEAREST)
        im.alpha_composite(z2, (930, y + 30))
        d.text((720, y), "48 ranura / 48 liso, píxeles ×4", font=lf, fill=pal["text2"])
        y = 860
        logo = mb.logo_svg(pal["text"], pal["brand"])
        im.alpha_composite(png(logo, 1100), (20, y))
        y += 300
        _, font = mb._font(mb.FONT)
        xh = font["OS/2"].sxHeight
        lk = mb.lockup_paths()
        for xpx in (24, 32):
            w = int(lk.width * xpx / xh)
            im.alpha_composite(png(logo, w), (20, y))
            d.text((40 + w, y + 10), f"altura x = {xpx} px", font=lf, fill=pal["text2"])
            y += int((lk.y1 - lk.y0) * xpx / xh) + 30
        cols.append(im.crop((0, 0, 1180, y + 10)))
    h = max(c.height for c in cols)
    sheet = Image.new("RGB", (2360, h))
    for i, c in enumerate(cols):
        sheet.paste(c, (1180 * i, 0))
    out = mb.OUT / "review" / "final-check.png"
    out.parent.mkdir(exist_ok=True)
    sheet.save(out, optimize=True)
    print(out, f"{out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
