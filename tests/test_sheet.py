"""Estilo hoja de ensayo: fuentes y logo empaquetados, regla del informe y versiones de pantalla e impresión."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from rotorscope import Baseline, diagnose, sheet
from rotorscope.report import RULE, render_html

ROOT = Path(__file__).resolve().parents[1]
FS = 12000.0


def test_rule_matches_decisions() -> None:
    """El commit de la regla de veredicto del informe es el de DECISIONS.md (PROTOCOL_v8, adenda)."""
    row = next(line for line in (ROOT / "DECISIONS.md").read_text(encoding="utf-8").splitlines()
               if "| PROTOCOL_v8, adenda" in line)
    commit = re.search(r"`([0-9a-f]{40})`", row)
    assert commit is not None and RULE.endswith(commit.group(1)[:7])


def test_fonts_and_logo_are_packaged() -> None:
    css = sheet.font_face_css()
    assert css.count("@font-face") == 2 and "osifont" in css and "IBM Plex Mono" in css
    assert "#F2A900" in sheet.logo_svg("dark")
    prt = sheet.logo_svg("print")
    assert sheet.PRINT_AMBER in prt and "#BD8200" not in prt and "#111418" not in prt


def test_apply_returns_theme_colors() -> None:
    assert sheet.apply("print")["bg"] == "#FFFFFF"
    assert sheet.apply("dark")["bg"] == "#111418"


def test_report_has_screen_and_print_versions() -> None:
    rng = np.random.default_rng(0)
    base = Baseline.fit(rng.normal(size=int(30 * FS)), FS, rpm=1800, asset_id="m1")
    d = diagnose(rng.normal(size=int(2 * FS)) * 3, FS, base, rpm=1800, asset_id="m1", detector="rms")
    html = render_html(d, "es")
    assert html.count('class="scr"') == html.count('class="prt"') >= 1
    assert 'class="logo scr"' in html and 'class="logo prt"' in html and 'class="cajetin"' in html
    assert RULE in html and "@media print" in html
    assert not re.search(r'(src|href)="https?://', html)  # autocontenido: nada se carga de fuera
