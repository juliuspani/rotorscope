"""Lámina "hoja de ensayo" del README (vistas A–D) y la vista C suelta, en inglés y español (Paso 12, aprobada).

Escribe en docs/assets/figures/: hoja-ensayo-{en,es}.svg/.png y vista-{b,c,d}-{en,es}.svg/.png (vistas sueltas).
`framed()` pone cualquier figura de matplotlib dentro de la misma hoja (la usa scripts/make_figures.py).
- Estilo: rotorscope.sheet (grafito, una rejilla muy tenue, leyendas en una línea sin caja encima de cada gráfica).
- Composición: las 4 áreas de datos con el mismo tamaño y alineadas; letra de vista en un recuadro con la chaveta del
  logo a escala (esquina superior derecha); una línea monoespaciada de datos bajo cada título; cajetín de una fila con
  el logo (a trazados, con su margen de protección de BRAND.md).
- Todo dato del cajetín y de las líneas de datos se lee de results/, DECISIONS.md y git (nada escrito a mano).
- El SVG lleva el texto y el logo a trazados; el PNG se rasteriza desde ese mismo SVG (resvg, grupo "brand").
Uso: uv run --group brand python scripts/make_sheet.py
"""

from __future__ import annotations

import datetime as dt
import io
import json
import re
import subprocess
import textwrap
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import resvg_py  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from matplotlib.ticker import FuncFormatter, NullLocator  # noqa: E402
from PIL import Image  # noqa: E402

from rotorscope import sheet  # noqa: E402
from rotorscope.stats import FalseAlarmCI, false_alarm_ci_v9, false_alarm_verdict  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
OUT = ROOT / "docs" / "assets" / "figures"
C = sheet.apply("dark")
ISO, MONO, LW = sheet.ISO, sheet.MONO, 0.6
DPI = 150
LOGO_K = 9 * 13.69737 / 992  # ancho de la chaveta del símbolo (k) en alturas del logo (logo-dark.svg)

TX: dict[str, dict[str, Any]] = {
    "en": {"titles": {"A": "What do you get?", "B": "Does it warn in time?", "C": "Which part is failing?",
                      "D": "Can you trust the alarms?"},
           "dec": ".", "pct": "%", "sheet": "sheet", "rule": "rule v9", "commit": "commit",
           "shaft": "Shaft rotation (1×, 2×, 3× ...)", "bpfo": "Outer race (BPFO), 1–3×",
           "env_x": "Repetitions per second (envelope frequency, Hz)",
           "env_y": "Strength of the repetition\n(amplitude)",
           "warn": "Warning (alarm)", "limit": "Alarm limit (α = 5%)", "hours": "Hours before the end of the test",
           "p": "Similarity to the healthy machine\n(conformal p-value, %)", "diag": "Real = promised",
           "ci": "{m} (95% CI)", "fa_x": "Promised false alarms, maximum (α, %)",
           "fa_y": "Real false alarms on\nhealthy machines (FPR, %)",
           "verdicts": {"cumple": "meets", "compatible con lo prometido": "compatible", "violación": "violation",
                        "potencia insuficiente": "low power", "no cumple (sin significación)": "does not meet"},
           "A": "Ottawa bearing 1 (example 01) · n = 1 · alarm {al}, part: {part} · v8 {h}",
           "B": "IMS · n = {n} bearings ({t} tests) · descriptive · §S5 {h}",
           "C": "CWRU OR021 · n = 1 · development data, no verdict · no test protocol",
           "D": "Ottawa-I · n = {n} · {v} (α = 5%) · v9 CI {h}", "yes": "yes", "no": "no", "idk": "I don't know"},
    "es": {"titles": {"A": "¿Qué obtienes?", "B": "¿Avisa a tiempo?", "C": "¿Qué pieza falla?",
                      "D": "¿Te puedes fiar de las alarmas?"},
           "dec": ",", "pct": " %", "sheet": "lámina", "rule": "regla v9", "commit": "commit",
           "shaft": "Giro del eje (1×, 2×, 3× ...)", "bpfo": "Pista exterior (BPFO), 1–3×",
           "env_x": "Repeticiones por segundo (frecuencia de la envolvente, Hz)",
           "env_y": "Fuerza de la repetición\n(amplitud)", "warn": "Aviso (alarma)",
           "limit": "Límite de alarma (α = 5 %)",
           "hours": "Horas que faltan para el final del ensayo",
           "p": "Parecido a la máquina sana\n(p-valor conformal, %)",
           "diag": "Real = prometido", "ci": "{m} (IC 95 %)", "fa_x": "Falsas alarmas prometidas, máximo (α, %)",
           "fa_y": "Falsas alarmas reales en\nmáquinas sanas (FPR, %)", "verdicts": {},
           "A": "Ottawa rod. 1 (ejemplo 01) · n = 1 · alarma {al}, pieza: {part} · v8 {h}",
           "B": "IMS · n = {n} rod. ({t} ensayos) · descriptivo · §S5 {h}",
           "C": "CWRU OR021 · n = 1 · desarrollo, sin veredicto · sin protocolo de test",
           "D": "Ottawa-I · n = {n} · {v} (α = 5 %) · IC v9 {h}", "yes": "sí", "no": "no", "idk": "no lo sé"},
}


# --------------------------------------------------------------------------- datos leídos de results/ y DECISIONS
def protocol_commit(label: str) -> str:
    """Hash corto del commit de un protocolo, leído de la tabla de DECISIONS.md (fila que empieza por `label`)."""
    for line in (ROOT / "DECISIONS.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) >= 3 and cells[1].startswith(label):
            return re.sub(r"[`\s]", "", cells[2])[:7]
    raise SystemExit(f"DECISIONS.md: no encuentro el protocolo '{label}'")


def example_diagnosis() -> Any:
    """El diagnóstico del ejemplo 01 (los mismos datos y opciones que el quickstart)."""
    from rotorscope import Baseline, diagnose
    from rotorscope.cli import bearing_from

    data = ROOT / "examples" / "data"
    meta = json.loads((data / "ottawa_meta.json").read_text(encoding="utf-8"))["ottawa_H_1_0.npy"]
    kw = {"rpm": meta["rpm"], "load": meta["load_N"], "asset_id": "ottawa-01"}
    base = Baseline.fit(np.load(data / "ottawa_H_1_0.npy").astype(float), meta["fs"], **kw)
    return diagnose(np.load(data / "ottawa_I_1_2_2s.npy").astype(float), meta["fs"], base, detector="rms",
                    bearing=[bearing_from("6203ZZ"), bearing_from("FAFNIR_203KD")], **kw)


def ottawa_i_v9(method: str, alpha: float) -> FalseAlarmCI:
    """IC por unidad de PROTOCOL_v9 (la regla vigente) de las falsas alarmas por ventana de Ottawa-I, desde las tasas
    por rodamiento de results/s3/per_window.parquet (sin reevaluar)."""
    w = pd.read_parquet(RES / "s3" / "per_window.parquet")
    d = w[(w.section == "detection_main") & (w.scenario == "I") & (w.method == method) & (w.label == "healthy")]
    g = d.groupby("unit", observed=True).p
    return false_alarm_ci_v9(g.apply(lambda p: float(np.mean(p < alpha))).tolist(), g.size().tolist())


def view_lines(d: Any, lang: str) -> dict[str, str]:
    """Una línea por vista: banco · n · veredicto (regla vigente) · protocolo + hash."""
    tx = TX[lang]
    s3 = json.loads((RES / "s3" / "metrics.json").read_text(encoding="utf-8"))["detection_main"]["I"]["methods"]
    ver = []
    for key, name in (("rotorscope", "Mahalanobis"), ("rms", "RMS")):
        c9 = ottawa_i_v9(key, 0.05)
        verdict = false_alarm_verdict(c9.point, c9.lo, c9.hi, c9.n_units, 0.05)
        ver.append(f"{name} {tx['verdicts'].get(verdict, verdict)}")
    s5 = json.loads((RES / "s5" / "metrics.json").read_text(encoding="utf-8"))
    return {
        "A": tx["A"].format(al=tx["yes"] if d.alarm else tx["no"], h=protocol_commit("PROTOCOL_v8 (veredicto"),
                            part=tx["idk"] if d.defect == "ABSTAIN" else d.defect),
        "B": tx["B"].format(n=len(s5["per_bearing"]), t=len({b["test"] for b in s5["per_bearing"]}),
                            h=protocol_commit("PROTOCOL.md §S5")),
        "C": tx["C"],
        "D": tx["D"].format(n=s3["rotorscope"]["by_alpha"]["0.05"]["validity"]["n_units"], v=", ".join(ver),
                            h=protocol_commit("PROTOCOL_v9")),
    }


# ---------------------------------------------------------------------------------------------------- dibujo
def inch_line(fig: Any, x0: float, y0: float, x1: float, y1: float, lw: float = LW) -> None:
    W, H = fig.get_size_inches()
    fig.add_artist(plt.Line2D([x0 / W, x1 / W], [y0 / H, y1 / H], transform=fig.transFigure, color=C["ink"], lw=lw,
                              solid_capstyle="butt"))


def inch_rect(fig: Any, x: float, y: float, w: float, h: float, lw: float = LW, **kw: Any) -> None:
    W, H = fig.get_size_inches()
    fig.add_artist(Rectangle((x / W, y / H), w / W, h / H, transform=fig.transFigure, lw=lw, joinstyle="miter",
                             **({"fill": False, "ec": C["ink"]} | kw)))


def inch_text(fig: Any, x: float, y: float, s: str, **kw: Any) -> Any:
    W, H = fig.get_size_inches()
    return fig.text(x / W, y / H, s, **kw)


def frame(fig: Any, m: float) -> None:
    """Marco de hoja con línea fina y marcas de recorte en las cuatro esquinas (fuera del marco)."""
    W, H = fig.get_size_inches()
    inch_rect(fig, m, m, W - 2 * m, H - 2 * m, LW * 1.3)
    g, L = 0.06, 0.18
    for cx, sx in ((m, -1), (W - m, 1)):
        for cy, sy in ((m, -1), (H - m, 1)):
            inch_line(fig, cx + sx * g, cy, cx + sx * (g + L), cy)
            inch_line(fig, cx, cy + sy * g, cx, cy + sy * (g + L))


def letter_box(fig: Any, x: float, y: float, s: float, letter: str) -> None:
    """Recuadro de la letra de vista (arriba-izquierda en x, y) con la chaveta del logo a escala, arriba a la derecha:
    ancho 9/60 y fondo 6/60 del lado, a ras del borde superior, que queda interrumpido por ella."""
    inch_rect(fig, x, y - s, s, s, LW * 1.5)
    kw, kd = sheet.KEY_W * s, sheet.KEY_D * s
    inch_rect(fig, x + s - sheet.KEY_INSET * s - kw, y - kd, kw, kd + 0.012, lw=0, fill=True, fc=C["amber"],
              ec="none")
    inch_text(fig, x + s / 2, y - s / 2, letter, ha="center", va="center", fontsize=13.5)


def title_block(fig: Any, right: float, bottom: float, lang: str, sheet_no: str) -> tuple[float, float, float]:
    """Cajetín de UNA fila (esquina inferior derecha). La 1.ª celda es el hueco del logo: devuelve (x, y, alto) del
    logo, que save() inserta a trazados. Margen de protección del logo = 2k (BRAND.md), k = ancho de su chaveta."""
    tx, h = TX[lang], 0.32
    logo_h = h / (1 + 4 * LOGO_K)
    logo_w = logo_h * 6218.99 / 992
    head = git("rev-parse", "--short=7", "HEAD")
    cells = [f"{tx['sheet']} {sheet_no}", dt.date.today().isoformat(),
             f"{tx['rule']} · {protocol_commit('PROTOCOL_v9')}", f"{tx['commit']} {head}"]
    widths = [logo_w + 4 * LOGO_K * logo_h, 0.95, 1.05, 1.55, 1.3]
    x = right - sum(widths)
    inch_rect(fig, x, bottom, sum(widths), h)
    logo = (x + 2 * LOGO_K * logo_h, bottom + 2 * LOGO_K * logo_h, logo_h)
    xx = x + widths[0]
    for s, w in zip(cells, widths[1:], strict=True):
        inch_line(fig, xx, bottom, xx, bottom + h)
        inch_text(fig, xx + 0.09, bottom + h / 2, s, ha="left", va="center", fontsize=8.4, family=MONO,
                  color=C["ink2"])
        xx += w
    return logo


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def fmt_pct(lang: str) -> FuncFormatter:
    tx = TX[lang]
    return FuncFormatter(lambda v, _p: f"{100 * v:g}".replace(".", tx["dec"]) + tx["pct"])


# ---------------------------------------------------------------------------------------------------- vistas
def view_envelope(ax: Any, lang: str) -> None:
    from rotorscope.dsp import envelope_spectrum, max_sk_band
    from rotorscope.io import cwru

    tx = TX[lang]
    rec = next(r for r in cwru.load_all(ROOT / "data" / "cwru") if r.meta["bearing_id"] == "cwru-OR021-0hp")
    f_sh = float(rec.meta["rpm"]) / 60.0  # type: ignore[arg-type]
    f, a = envelope_spectrum(rec.signal, rec.fs, max_sk_band(rec.signal, rec.fs))
    sel = (f > 1) & (f <= 360)
    sheet.data_axes(ax)
    for k in range(1, int(360 / f_sh) + 1):
        ax.axvline(k * f_sh, color=C["shaft"], ls=(0, (1, 3)), lw=0.8, zorder=0, label=tx["shaft"] if k == 1 else None)
    ax.plot(f[sel], a[sel], color=C["ink"], lw=0.6, zorder=2)
    bpfo = cwru.DEFECT_MULTIPLES["BPFO"] * f_sh
    top = float(a[sel].max())
    for k in (1, 2, 3):
        w = (f > k * bpfo * 0.98) & (f < k * bpfo * 1.02)
        i = np.flatnonzero(w)[np.argmax(a[w])]
        ax.plot(f[i], a[i] + 0.035 * top, marker="v", color=C["amber"], ms=6, ls="none", zorder=3,
                label=tx["bpfo"] if k == 1 else None)
        lab = f"1× BPFO {f[i]:.1f} Hz".replace(".", tx["dec"]) if k == 1 else f"{k}×"
        ax.annotate(lab, (f[i], a[i] + 0.035 * top), xytext=(0, 7), textcoords="offset points", ha="center",
                    va="bottom", fontsize=8.5, family=MONO, color=C["amber"], zorder=4)
    ax.set_xlim(0, 360)
    ax.set_ylim(0, top * 1.2)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _p: f"{v:g}".replace(".", tx["dec"])))
    ax.set_xlabel(tx["env_x"])
    ax.set_ylabel(tx["env_y"])
    sheet.legend_line(ax, 2)


def view_ims(ax: Any, lang: str) -> None:
    tx = TX[lang]
    d = pd.read_parquet(RES / "s5" / "per_snapshot.parquet")
    s = d[(d.method == "combo3") & (d.test == "2nd_test") & (d.bearing == 1)].sort_values("hours_before_end")
    sheet.data_axes(ax)
    ax.plot(s.hours_before_end, s.p.clip(lower=1e-3), color=C["ink"], lw=0.7)
    ev = s[s.event]
    ax.plot(ev.hours_before_end, ev.p.clip(lower=1e-3), "x", color=C["red"], ms=5, mew=1.3, label=tx["warn"])
    ax.axhline(0.05, color=C["red"], ls=(0, (4, 3)), lw=0.9, label=tx["limit"])
    ax.set_yscale("log")
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_ylim(5e-3, 1.5)
    ax.invert_xaxis()
    ax.yaxis.set_major_formatter(fmt_pct(lang))
    ax.set_xlabel(tx["hours"])
    ax.set_ylabel(tx["p"])
    sheet.legend_line(ax, 2)


def view_validity(ax: Any, lang: str) -> None:
    tx = TX[lang]
    det = json.loads((RES / "s3" / "metrics.json").read_text(encoding="utf-8"))["detection_main"]["I"]["methods"]
    sheet.data_axes(ax)
    ax.plot([0, 0.11], [0, 0.11], color=C["grey"], ls=(0, (4, 3)), lw=0.9, label=tx["diag"])
    for (m, lab), mk, dx in zip({"rotorscope": "Mahalanobis", "rms": "RMS"}.items(), ("o", "s"), (-0.0015, 0.0015),
                                strict=True):
        cis = [(float(a), ottawa_i_v9(m, float(a))) for a, v in det[m]["by_alpha"].items()
               if v["validity"]["attainable"]]  # IC de la regla vigente (PROTOCOL_v9)
        x = np.array([q[0] for q in cis]) + dx
        y = np.array([q[1].point for q in cis])
        err = [y - np.array([q[1].lo for q in cis]), np.array([q[1].hi for q in cis]) - y]
        ax.errorbar(x, y, yerr=err, fmt=mk, color=C["ink"], mfc=C["bg"] if mk == "s" else C["ink"], capsize=3,
                    ms=5, lw=0.9, label=tx["ci"].format(m=lab))
    ax.set_xlim(0, 0.11)
    ax.set_ylim(0, 0.42)
    ax.set_xticks([0.02, 0.04, 0.06, 0.08, 0.10])
    ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4])
    ax.xaxis.set_major_formatter(fmt_pct(lang))
    ax.yaxis.set_major_formatter(fmt_pct(lang))
    ax.set_xlabel(tx["fa_x"])
    ax.set_ylabel(tx["fa_y"])
    sheet.legend_line(ax, 3)


def view_report(ax: Any, d: Any, lang: str) -> None:
    """El informe compuesto en limpio (no una captura): alarma, estado y validez, con los textos reales del informe.
    Ocupa el mismo alto que las demás vistas y queda centrado con el mismo aire arriba y abajo."""
    from rotorscope.report import T, _reasons

    t = T[lang]
    state = t["unknown"].format(why=_reasons(d, lang)) if d.state == "unknown" else (
        t["fault"].format(part=t["parts"][d.defect]) if d.state == "fault" else t["healthy"].format(a="5 %"))
    validity = t["verified"] if d.validity == "verified" else t[d.validity].format(why="")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig = ax.figure
    pos = ax.get_position()
    w_in, h_in = pos.width * fig.get_size_inches()[0], pos.height * fig.get_size_inches()[1]
    size, col = 9.0, 0.2
    chars = int((1 - col - 0.04) * w_in / (0.6 * size / 72))
    lh = size * 1.2 * 1.35 / 72 / h_in  # alto real de una línea (matplotlib: 1,2 × tamaño × linespacing)
    st, va = textwrap.wrap(state, chars), textwrap.wrap(validity, chars)
    pad = 0.04
    rows_h = [0.12, 0.2, 2 * pad + len(st) * lh, 2 * pad + len(va) * lh]  # cabecera, alarma, estado, validez
    top = 0.5 + sum(rows_h) / 2  # centrado vertical
    assert sum(rows_h) <= 1.0, "la vista A no cabe: acorta el texto"
    y = [top]
    for r in rows_h:
        y.append(y[-1] - r)
    kw = {"color": C["ink2"], "lw": LW * 0.8, "clip_on": False}
    ax.add_patch(Rectangle((0, y[-1]), 1, top - y[-1], fill=False, ec=C["ink2"], lw=LW, joinstyle="miter",
                           clip_on=False))
    ax.text(0.03, (y[0] + y[1]) / 2, f"{t['title'].upper()} · {d.measurement['asset_id']}", fontsize=8.8,
            color=C["ink2"], va="center")
    for lab, y0 in zip((t["alarm"], t["state"], t["validity"]), y[1:4], strict=True):
        ax.plot([0, 1], [y0, y0], **kw)
        ax.text(0.03, y0 - pad, lab, fontsize=10.5, color=C["ink2"], va="top")
    ax.plot([col - 0.03, col - 0.03], [y[-1], y[1]], **kw)
    ax.text(col, (y[1] + y[2]) / 2, t["yes"] if d.alarm else t["no"], fontsize=20,
            color=C["red"] if d.alarm else C["ink"], va="center")
    for lines, y0 in ((st, y[2]), (va, y[3])):
        ax.text(col, y0 - pad, "\n".join(lines), fontsize=size, family=MONO, va="top", linespacing=1.35)


DRAW = {"B": view_ims, "C": view_envelope, "D": view_validity}
HEAD = 0.95  # letra + pregunta + línea de datos + leyenda (pulgadas)
AX_L, AX_R, AX_B = 1.05, 0.12, 0.7  # márgenes del área de datos dentro de la celda (eje y, derecha, eje x)


def cell(fig: Any, x: float, y: float, w: float, h: float, key: str, line: str, d: Any, lang: str) -> Any:
    """Vista: letra, pregunta, línea de datos y área de datos con márgenes fijos. (x, y): arriba-izq."""
    W, H = fig.get_size_inches()
    s = 0.32
    letter_box(fig, x, y, s, key)
    inch_text(fig, x + s + 0.14, y - s / 2, TX[lang]["titles"][key], ha="left", va="center", fontsize=14)
    t = inch_text(fig, x + s + 0.14, y - s - 0.17, line, ha="left", va="center", fontsize=9.2, family=MONO,
                  color=C["ink2"])
    left = x + s + 0.14 if key == "A" else x + AX_L  # A no tiene eje y: se alinea con su título y usa el ancho
    bot = 0.0 if key == "A" else AX_B  # A ocupa el alto entero de la vista (las demás, más la banda de su eje x)
    ax = fig.add_axes((left / W, (y - h + bot) / H, (x + w - AX_R - left) / W, (h - HEAD - bot) / H))
    if key == "A":
        view_report(ax, d, lang)
    else:
        DRAW[key](ax, lang)
    return t


def fit_all(fig: Any, texts: list[Any], max_w: float) -> None:
    """La misma letra para todas las líneas de datos: la mayor con la que caben todas en max_w pulgadas."""
    r = fig.canvas.get_renderer()
    while max(t.get_window_extent(r).width for t in texts) / fig.dpi > max_w and texts[0].get_fontsize() > 6:
        for t in texts:
            t.set_fontsize(t.get_fontsize() - 0.2)


def lamina(d: Any, lang: str) -> None:
    lines = view_lines(d, lang)
    W, H, m, pad, gap = 12.8, 9.4, 0.3, 0.5, 0.5
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    frame(fig, m)
    x0, top, bottom = m + pad, H - m - pad, m + 0.22 + 0.32 + 0.3
    cw, ch = (W - 2 * (m + pad) - gap) / 2, (top - bottom - gap) / 2
    texts = [cell(fig, x0 + i * (cw + gap), top - j * (ch + gap), cw, ch, k, lines[k], d, lang)
             for k, (i, j) in {"A": (0, 0), "B": (1, 0), "C": (0, 1), "D": (1, 1)}.items()]
    fit_all(fig, texts, cw - 0.5)
    logo = title_block(fig, W - m - 0.22, m + 0.22, lang, "1")
    save(fig, f"hoja-ensayo-{lang}", logo)


def vista(d: Any, lang: str, key: str) -> None:
    """Una vista de la lámina, suelta (lámina 1B, 1C o 1D)."""
    W, H, m, pad = 10.0, 6.2, 0.3, 0.5
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    frame(fig, m)
    cell(fig, m + pad, H - m - pad, W - 2 * (m + pad), H - 2 * (m + pad) - 0.55, key, view_lines(d, lang)[key], d,
         lang)
    logo = title_block(fig, W - m - 0.22, m + 0.22, lang, f"1{key}")
    save(fig, f"vista-{key.lower()}-{lang}", logo)


def _trim(img: np.ndarray, pad: int = 12) -> np.ndarray:
    """Recorta el margen del color de fondo alrededor de una imagen (deja `pad` píxeles)."""
    diff = np.abs(img.astype(int) - img[0, 0].astype(int)).sum(axis=2) > 24
    rows, cols = np.flatnonzero(diff.any(axis=1)), np.flatnonzero(diff.any(axis=0))
    return img[max(rows[0] - pad, 0):rows[-1] + pad, max(cols[0] - pad, 0):cols[-1] + pad]


def framed(body: Any, name: str, key: str, title: str, line: str, lang: str, sheet_no: str) -> None:
    """Hoja de una sola vista con una figura ya dibujada como cuerpo: marco, letra con chaveta, pregunta (`title`),
    línea de datos (`line`, una o dos líneas) y cajetín con logo. El cuerpo se rasteriza a doble resolución."""
    buf = io.BytesIO()
    body.savefig(buf, format="png", dpi=2 * DPI)
    plt.close(body)
    img = _trim(np.asarray(Image.open(buf).convert("RGB")))
    W, m, pad, s = 10.0, 0.3, 0.5, 0.32
    n_lines = line.count("\n") + 1
    head = s + 0.25 + 0.2 * n_lines
    bw = W - 2 * (m + pad)
    bh = bw * img.shape[0] / img.shape[1]
    H = m + pad + head + bh + 0.3 + 0.32 + 0.22 + m
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    frame(fig, m)
    x, y = m + pad, H - m - pad
    letter_box(fig, x, y, s, key)
    inch_text(fig, x + s + 0.14, y - s / 2, title, ha="left", va="center", fontsize=14)
    t = inch_text(fig, x + s + 0.14, y - s - 0.1, line, ha="left", va="top", fontsize=9.2, family=MONO,
                  color=C["ink2"], linespacing=1.45)
    fit_all(fig, [t], bw - s - 0.2)
    ax = fig.add_axes((x / W, (y - head - bh) / H, bw / W, bh / H))
    ax.imshow(img, interpolation="lanczos")
    ax.axis("off")
    logo = title_block(fig, W - m - 0.22, m + 0.22, lang, sheet_no)
    save(fig, name, logo, keep_svg=False)


def save(fig: Any, name: str, logo: tuple[float, float, float], keep_svg: bool = True) -> None:
    """SVG de matplotlib + logo a trazados en el hueco del cajetín; el PNG se rasteriza desde ese SVG.
    keep_svg=False: solo el PNG (hojas con un cuerpo ya rasterizado, ver framed())."""
    OUT.mkdir(parents=True, exist_ok=True)
    W, H = fig.get_size_inches()
    svg_p = OUT / f"{name}.svg"
    fig.savefig(svg_p, format="svg", metadata={"Date": None})
    plt.close(fig)
    x, y, h = logo
    src = sheet.logo_svg("dark")
    inner = re.sub(r"^.*?<title>[^<]*</title>", "", src, flags=re.S).rsplit("</svg>", 1)[0]
    scale = h * 72 / 992  # el SVG de matplotlib está en puntos (72 por pulgada), con el origen arriba a la izquierda
    group = f'<g transform="translate({x * 72:.3f} {(H - y - h) * 72:.3f}) scale({scale:.6f})">{inner}</g>'
    svg = svg_p.read_text(encoding="utf-8").replace("</svg>", group + "</svg>")
    svg_p.write_text(svg, encoding="utf-8")
    raster = re.sub(r'(width|height)="([\d.]+)pt"', r'\1="\2"', svg, count=2)  # resvg no acepta "pt"
    png = bytes(resvg_py.svg_to_bytes(svg_string=raster, width=int(W * DPI)))
    (OUT / f"{name}.png").write_bytes(png)
    if not keep_svg:
        svg_p.unlink()
    svg_kb = f" · svg {svg_p.stat().st_size / 1024:.0f} KB" if keep_svg else ""
    print(f"{name}: png {len(png) / 1024:.0f} KB{svg_kb}")


def main() -> None:
    d = example_diagnosis()
    for lang in TX:
        lamina(d, lang)
        for key in "BCD":
            vista(d, lang, key)


if __name__ == "__main__":
    main()
