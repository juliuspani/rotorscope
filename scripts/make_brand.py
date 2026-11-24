"""Genera la identidad visual de Rotorscope en docs/assets/brand/ (SVG, sin dependencias).

Marca: rotor estilizado (anillo + 3 palas + buje) unido a una forma de onda amortiguada (la vibración que se mide).
Acento único #22D3EE; versiones para fondo claro y oscuro; wordmark en tipografía del sistema.
Uso: uv run python scripts/make_brand.py
"""

from __future__ import annotations

import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets" / "brand"
ACCENT = "#22D3EE"
INK = {"light": "#0F172A", "dark": "#E2E8F0"}  # trazo neutro sobre fondo claro / oscuro
FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"


def wave() -> str:
    """Oscilación amortiguada que sale del anillo del rotor: un impacto y su respuesta."""
    pts = []
    x0, x1 = 60.0, 118.0
    for i in range(0, 117):
        x = x0 + (x1 - x0) * i / 116
        t = (x - 66.0) / (x1 - 66.0)
        y = 32.0 if x < 66 else 32.0 - 15.0 * math.exp(-4.2 * t) * math.sin(2 * math.pi * 4.5 * t)
        pts.append(f"{x:.2f} {y:.2f}")
    return "M" + " L".join(pts)


def mark(ink: str) -> str:
    blade = "M32 27 C35.5 21 38.5 14 34 8.5 C29.5 11.5 28 19.5 32 27 Z"
    blades = "".join(f'<path d="{blade}" fill="{ink}" transform="rotate({a} 32 32)"/>' for a in (0, 120, 240))
    return (f'<circle cx="32" cy="32" r="27" fill="none" stroke="{ink}" stroke-width="3"/>{blades}'
            f'<circle cx="32" cy="32" r="5" fill="{ACCENT}"/>'
            f'<path d="{wave()}" fill="none" stroke="{ACCENT}" stroke-width="3" stroke-linecap="round" '
            'stroke-linejoin="round"/>')


def svg(w: int, h: int, body: str, title: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{title}"><title>{title}</title>{body}</svg>\n')


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for bg, ink in INK.items():  # "light" = para fondo claro; "dark" = para fondo oscuro
        (OUT / f"mark-{bg}.svg").write_text(svg(122, 64, mark(ink), "Rotorscope"), encoding="utf-8")
        word = (f'<text x="136" y="44" font-family="{FONT}" font-size="34" font-weight="600" letter-spacing="0.5" '
                f'fill="{ink}">Rotorscope</text>')
        (OUT / f"logo-{bg}.svg").write_text(svg(330, 64, mark(ink) + word, "Rotorscope"), encoding="utf-8")
    print("\n".join(sorted(p.name for p in OUT.glob("*.svg"))))


if __name__ == "__main__":
    main()
