"""Demo de terminal (docs/assets/demo/): `rotorscope fit-baseline` + `rotorscope diagnose` con el recorte de Ottawa
del ejemplo 01, y captura del informe HTML que produce.

No había asciinema, agg ni VHS en la máquina de desarrollo, así que este script:
1. ejecuta los comandos de verdad (`python -m rotorscope` = la CLI `rotorscope`) y guarda su salida con los tiempos
   reales en formato asciicast v2 (`demo.cast`, reproducible con `asciinema play`);
2. dibuja esa misma salida como GIF animado y PNG final con Pillow (fuente DejaVu Sans Mono de matplotlib). Las esperas
   largas se recortan a 1,5 s para el GIF; el texto no se toca.
3. con --report, hace una captura del informe HTML (Edge/Chrome sin interfaz) → `report_en.png`.

Uso: uv run python scripts/make_demo.py [--report RUTA_AL_NAVEGADOR]
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

from rotorscope.palette import DARK

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "assets" / "demo"
def _rgb(h: str) -> tuple[int, int, int]:
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


BG, INK, MUTED, LINE = (_rgb(DARK[k]) for k in ("bg", "text", "text2", "line"))  # paleta oscura de Rotorscope
COLS, FONT_PX, PAD, LINE_H = 104, 15, 18, 20
DATA = "examples/data"
COMMANDS = [
    ["fit-baseline", f"{DATA}/ottawa_H_1_0.npy", "--fs", "42000", "--rpm", "1819", "--load", "400",
     "--asset-id", "ottawa-01", "-o", "{tmp}/base"],
    ["diagnose", f"{DATA}/ottawa_I_1_2_2s.npy", "-b", "{tmp}/base", "--fs", "42000", "--rpm", "1819", "--load",
     "400", "--asset-id", "ottawa-01", "--bearing", "6203ZZ", "--bearing", "FAFNIR_203KD", "--detector", "rms",
     "-o", "{tmp}/diagnosis.json", "--html", "{tmp}/report.html"],
]


def record(tmp: Path) -> list[tuple[float, str]]:
    """Ejecuta los comandos y devuelve eventos (segundos desde el inicio, texto) como en asciicast v2."""
    events: list[tuple[float, str]] = []
    t0 = time.perf_counter()
    for cmd in COMMANDS:
        args = [a.replace("{tmp}", str(tmp)) for a in cmd]
        shown = " ".join(a.replace("{tmp}/", "") for a in cmd)
        events.append((time.perf_counter() - t0, f"$ rotorscope {shown}\r\n"))
        r = subprocess.run([sys.executable, "-m", "rotorscope", *args], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8")
        out = (r.stdout + r.stderr).replace(str(tmp) + "\\", "").replace(str(tmp) + "/", "")
        if r.returncode != 0:
            raise SystemExit(out)
        events.append((time.perf_counter() - t0, out.replace("\n", "\r\n")))
    return events


def write_cast(events: list[tuple[float, str]]) -> None:
    head = {"version": 2, "width": COLS, "height": 30, "title": "Rotorscope demo (Ottawa, example 01)",
            "env": {"SHELL": "bash", "TERM": "xterm-256color"}}
    lines = [json.dumps(head)] + [json.dumps([round(t, 3), "o", s], ensure_ascii=False) for t, s in events]
    (OUT / "demo.cast").write_text("\n".join(lines) + "\n", encoding="utf-8")


def render(events: list[tuple[float, str]]) -> None:
    font_path = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSansMono.ttf"
    font = ImageFont.truetype(str(font_path), FONT_PX)
    lines: list[tuple[str, tuple[int, int, int]]] = []
    frames: list[tuple[list[tuple[str, tuple[int, int, int]]], float]] = []
    prev_t = 0.0
    for t, text in events:
        for raw in text.replace("\r\n", "\n").rstrip("\n").split("\n"):
            color = INK if raw.startswith("$ ") else MUTED if raw.startswith(("→", "  ")) else INK
            wrapped = textwrap.wrap(raw, COLS, subsequent_indent="    ") or [""]
            lines += [(w, color) for w in wrapped]
        frames.append((list(lines), min(1.5, max(0.6, t - prev_t))))
        prev_t = t
    n_rows = len(lines)
    w, h = 2 * PAD + int(font.getlength("M") * COLS), 2 * PAD + LINE_H * n_rows + 34
    imgs = []
    for shown, _ in frames:
        im = Image.new("RGB", (w, h), BG)
        d = ImageDraw.Draw(im)
        for i in range(3):  # botones de ventana en neutro (sin colores fuera de la paleta)
            d.ellipse((PAD + 22 * i, 12, PAD + 22 * i + 11, 23), fill=LINE)
        for i, (s, col) in enumerate(shown):
            d.text((PAD, PAD + 22 + LINE_H * i), s, font=font, fill=col)
        imgs.append(im)
    durations = [int(1000 * dur) for _, dur in frames]
    durations[-1] = 6000
    pal = [im.convert("P", palette=Image.Palette.ADAPTIVE, colors=16) for im in imgs]
    pal[0].save(OUT / "demo.gif", save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True)
    imgs[-1].save(OUT / "demo.png", optimize=True)


def report_shot(browser: str, html: Path) -> None:
    tmp_png = html.with_suffix(".png")
    subprocess.run([browser, "--headless=new",
                    "--disable-gpu", "--hide-scrollbars", "--window-size=1000,1500",
                    f"--screenshot={tmp_png}", html.as_uri()], check=True, capture_output=True)
    im = Image.open(tmp_png).convert("RGB")
    im.convert("P", palette=Image.Palette.ADAPTIVE, colors=128).save(OUT / "report_en.png", optimize=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", help="Ruta a Edge/Chrome para capturar el informe HTML.")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        events = record(tmp)
        write_cast(events)
        render(events)
        if a.report:
            report_shot(a.report, Path(shutil.copy(tmp / "report.html", tmp / "report_en.html")))
    for f in sorted(OUT.iterdir()):
        print(f"{f.name}: {f.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
