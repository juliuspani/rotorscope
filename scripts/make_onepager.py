"""PDF del one-pager (docs/presentation/one-pager{,.es}.md) con el estilo "hoja de ensayo" para papel.

Markdown → HTML autocontenido (fuentes osifont e IBM Plex Mono incrustadas, logo a trazados, tema de impresión en
blanco y negro con la chaveta ámbar) → PDF con Edge/Chrome sin interfaz. Solo presentación: las cifras son las del
Markdown, que `scripts/check_readme.py` comprueba contra BENCHMARK.md.

Uso: uv run --group docs python scripts/make_onepager.py [--browser RUTA]
"""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

import markdown

from rotorscope import sheet

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "docs" / "presentation"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CSS = """
@page{size:A4;margin:9mm 11mm}
*{box-sizing:border-box}
html,body{background:#fff;color:#000;margin:0}
body{font:8.2pt/1.36 "IBM Plex Mono",ui-monospace,monospace}
main{border:.6pt solid #000;padding:6mm 7mm 4mm}
.hd{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:.6pt solid #000;
padding-bottom:3mm;margin-bottom:3mm}.hd svg{height:8mm;width:auto;display:block}
.hd .meta{text-align:right;font-size:7.5pt;color:#333}
h1,h2{font-family:"osifont",sans-serif;font-weight:400;letter-spacing:.03em}
h1{font-size:15pt;margin:0 0 1mm}
h2{font-size:10.5pt;margin:2.6mm 0 1mm;display:flex;align-items:center;gap:2.5mm}
h2::before{content:"";flex:none;width:4mm;height:4mm;border:.6pt solid #000;
background:linear-gradient(#B07800,#B07800) no-repeat right .55mm top 0/.6mm .4mm border-box}
p{margin:0 0 1.4mm}ul,ol{margin:0 0 1.4mm;padding-left:5mm}li{margin:.4mm 0}
table{border-collapse:collapse;width:100%;font-size:7.9pt;margin:0 0 1.4mm}
th,td{border:.5pt solid #000;padding:1mm 1.8mm;text-align:left;vertical-align:top}
th{font-family:"osifont",sans-serif;font-weight:400;font-size:8.4pt}
code{font-size:7.9pt}a{color:#000}
.cajetin{width:auto;margin:3mm 0 0 auto;font-size:7.2pt}.cajetin th{font-size:6.8pt;text-transform:uppercase}
"""


def html(md_path: Path, lang: str) -> str:
    text = md_path.read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=["tables"])
    title = re.search(r"^# (.+)$", text, re.M)
    sheet_label = "sheet" if lang == "en" else "lámina"
    cells = [("Rotorscope", "v0.1.0"), (sheet_label, "one-pager"), ("MIT", "github.com/juliuspani/rotorscope")]
    caj = ('<table class="cajetin"><tr>' + "".join(f"<th>{k}</th>" for k, _ in cells) + "</tr><tr>"
           + "".join(f"<td>{v}</td>" for _, v in cells) + "</tr></table>")
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{title.group(1) if title else ""}'
            f"</title><style>{sheet.font_face_css()}{CSS}</style></head><body><main>"
            f'<div class="hd"><div>{sheet.logo_svg("print")}</div><div class="meta">v0.1.0 · 2026-12-01</div></div>'
            f"{body}{caj}</main></body></html>")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--browser", default=EDGE)
    args = ap.parse_args()
    for md_name, lang, pdf_name in (("one-pager.md", "en", "one-pager.pdf"), ("one-pager.es.md", "es",
                                                                                "one-pager.es.pdf")):
        tmp = DIR / f"_{lang}.html"
        tmp.write_text(html(DIR / md_name, lang), encoding="utf-8")
        out = DIR / pdf_name
        subprocess.run([args.browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", tmp.as_uri()], check=True, capture_output=True)
        tmp.unlink()
        pages = len(re.findall(rb"/Type\s*/Page[^s]", out.read_bytes()))
        print(f"{out.relative_to(ROOT)}: {out.stat().st_size // 1024} KB, {pages} página(s)")


if __name__ == "__main__":
    main()
