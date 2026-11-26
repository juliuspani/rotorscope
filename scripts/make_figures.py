"""Figuras finales del README y la documentación (docs/assets/figures/), con la identidad visual de Rotorscope.

Solo dibuja datos ya calculados en results/ (no reevalúa nada), salvo el espectro de envolvente, que se calcula con
el mismo código de la API sobre el fichero de DESARROLLO de CWRU que ya usa results/dev (OR021, 0 HP). Normas de
figuras de CLAUDE.md: título-pregunta, subtítulo con el contexto, ejes "nombre claro (técnico, %)", coma decimal.

Paleta de rotorscope.palette, versión oscura (`nombre.png`) y clara (`nombre-light.png`). Regla de color: ámbar =
marcadores de la marca y frecuencias de fallo; rojo = alarma; gris = abstención; el resto, neutros.

Uso: uv run python scripts/make_figures.py            (el espectro necesita data/cwru; si falta, se omite)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from rotorscope.palette import THEMES  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
OUT = ROOT / "docs" / "assets" / "figures"
P: dict[str, str] = dict(THEMES["dark"])
SUFFIX = {"dark": "", "light": "-light"}
THEME = "dark"


def use(theme: str) -> None:
    """Activa la versión `theme` de la paleta para las figuras siguientes."""
    global THEME
    THEME = theme
    P.update(THEMES[theme])
    plt.rcParams.update({
        "figure.facecolor": P["bg"], "axes.facecolor": P["bg"], "savefig.facecolor": P["bg"],
        "axes.edgecolor": P["line"], "axes.labelcolor": P["text"], "xtick.color": P["text2"],
        "ytick.color": P["text2"], "text.color": P["text"], "axes.grid": True, "grid.color": P["line"],
        "grid.linewidth": 0.6, "grid.alpha": 0.6, "axes.spines.top": False, "axes.spines.right": False,
        "font.size": 10, "legend.frameon": False, "figure.dpi": 110, "savefig.dpi": 110,
    })


def num(x: float, nd: int = 1) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


PCT = FuncFormatter(lambda v, _p: f"{num(100 * v, 0)} %")


def title(fig: Any, q: str, sub: str) -> None:
    fig.text(0.012, 0.975, q, fontsize=14, fontweight="bold", va="top")
    fig.text(0.012, 0.915, sub, fontsize=9.5, color=P["text2"], va="top")


def save(fig: Any, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    name = name.replace(".png", f"{SUFFIX[THEME]}.png")
    fig.savefig(OUT / name)
    plt.close(fig)
    print(f"{name}: {(OUT / name).stat().st_size / 1024:.0f} KB")


def load(step: str) -> dict[str, Any]:
    return json.loads((RES / step / "metrics.json").read_text(encoding="utf-8"))  # type: ignore[no-any-return]


# ---------------------------------------------------------------------------------------------------- figuras
def envelope() -> None:
    """Espectro de envolvente con BPFO 1–3× (CWRU OR021, 0 HP: datos de desarrollo, geometría verificada)."""
    from rotorscope.dsp import envelope_spectrum, max_sk_band
    from rotorscope.io import cwru

    root = ROOT / "data" / "cwru"
    if not root.exists():
        print("envelope: falta data/cwru (scripts/get_data.py); se omite")
        return
    rec = next(r for r in cwru.load_all(root) if r.meta["bearing_id"] == "cwru-OR021-0hp")
    f_sh = float(rec.meta["rpm"]) / 60.0  # type: ignore[arg-type]
    band = max_sk_band(rec.signal, rec.fs)
    f, a = envelope_spectrum(rec.signal, rec.fs, band)
    f_max = 360.0
    sel = (f > 1) & (f <= f_max)
    fig, ax = plt.subplots(figsize=(9, 4.4))
    fig.subplots_adjust(top=0.80, bottom=0.13, left=0.08, right=0.98)
    for k in range(1, int(f_max / f_sh) + 1):
        ax.axvline(k * f_sh, color=P["text2"], ls=":", lw=0.8, zorder=1, label="Giro del eje" if k == 1 else None)
    bpfo = cwru.DEFECT_MULTIPLES["BPFO"] * f_sh
    for k in (1, 2, 3):
        ax.axvline(k * bpfo, color=P["brand"], ls="--", lw=1, alpha=0.6, zorder=1,
                   label="Huella de la pista exterior (BPFO), 1–3×" if k == 1 else None)
    ax.plot(f[sel], a[sel], color=P["text"], lw=0.7, zorder=2)
    for k in (1, 2, 3):  # pico más alto a ±2 % de k·BPFO (la misma tolerancia que la identificación)
        w = (f > k * bpfo * 0.98) & (f < k * bpfo * 1.02)
        i = np.flatnonzero(w)[np.argmax(a[w])]
        ax.plot(f[i], a[i], "o", color=P["brand"], ms=7, zorder=3, label="Pico encontrado" if k == 1 else None)
    ax.set_xlabel("Repeticiones por segundo (frecuencia de la envolvente, Hz)")
    ax.set_ylabel("Fuerza de la repetición (amplitud)")
    ax.legend(loc="upper right", fontsize=9)
    title(fig, "¿Qué pieza falla? Rodamiento CWRU OR021, pista exterior",
          f"Datos de desarrollo (CWRU, 0 HP, geometría verificada) · banda {num(band[0] / 1000)}–{num(band[1] / 1000)} "
          f"kHz · el eje gira {num(f_sh)} veces por segundo\n"
          "Cómo leerla: los picos que caen en las líneas discontinuas son la huella de la pista exterior")
    save(fig, "envelope_bpfo.png")


def validity() -> None:
    """Falsas alarmas prometidas frente a reales (S3, Ottawa, mismo rodamiento, n = 15)."""
    det = load("s3")["detection_main"]["I"]["methods"]
    names = {"rotorscope": "Mahalanobis", "rms": "RMS"}
    fig, ax = plt.subplots(figsize=(6.6, 5.4))
    fig.subplots_adjust(top=0.80, bottom=0.13, left=0.15, right=0.97)
    ax.plot([0, 0.11], [0, 0.11], color=P["text2"], ls="--", lw=1, label="Real = prometido")
    for (m, lab), col, dx in zip(names.items(), (P["text"], P["text2"]), (-0.0012, 0.0012), strict=True):
        pts = [(float(a), v["validity"]) for a, v in det[m]["by_alpha"].items() if v["validity"]["attainable"]]
        x = np.array([p[0] for p in pts]) + dx
        y = np.array([p[1]["mean"] for p in pts])
        err = [y - np.array([p[1]["lo"] for p in pts]), np.array([p[1]["hi"] for p in pts]) - y]
        ax.errorbar(x, y, yerr=err, fmt="o", color=col, capsize=3, ms=6, label=lab)
    ax.set_xlim(0, 0.11)
    ax.set_ylim(0, 0.11)
    ax.xaxis.set_major_formatter(PCT)
    ax.yaxis.set_major_formatter(PCT)
    ax.set_xlabel("Falsas alarmas prometidas, máximo (α, %)")
    ax.set_ylabel("Falsas alarmas reales en máquinas sanas (FPR, %)")
    ax.legend(loc="upper left", fontsize=9)
    title(fig, "¿Cumple lo prometido en máquinas sanas?",
          "Ottawa, mismo rodamiento (15 rodamientos), por ventana, IC 95 % por rodamiento\n"
          "Cómo leerla: por debajo de la línea = menos falsas alarmas de las prometidas")
    save(fig, "validity_fpr_vs_alpha.png")


def risk_coverage() -> None:
    """Riesgo-cobertura de la identificación con abstención (S2, Ottawa, análisis principal)."""
    m = load("s2")["main"]
    sw = [s for s in m["risk_coverage"] if s["risk"] is not None and np.isfinite(s["risk"])]
    fig, ax = plt.subplots(figsize=(6.6, 5.4))
    fig.subplots_adjust(top=0.80, bottom=0.13, left=0.15, right=0.97)
    ax.plot([s["coverage"] for s in sw], [s["risk"] for s in sw], color=P["text2"], lw=1, marker=".", ms=3,
            label="Exigiendo más o menos evidencia")
    ax.plot([m["coverage"]["point"]], [1 - m["precision"]["point"]], "o", color=P["brand"], ms=9,
            label="Regla de Rotorscope")
    ax.plot([1.0], [1 - m["always_precision"]["point"]], "s", color=P["text"], ms=8, mfc="none",
            label="Contestar siempre")
    ax.set_xlim(0, 1.05)
    ax.set_ylim(0, 1.05)
    ax.xaxis.set_major_formatter(PCT)
    ax.yaxis.set_major_formatter(PCT)
    ax.set_xlabel("Averías en las que se atreve a decir la pieza (cobertura, %)")
    ax.set_ylabel("Respuestas equivocadas (riesgo, %)")
    ax.legend(loc="lower right", fontsize=9)
    title(fig, "¿Decir «no lo sé» reduce los errores?",
          f"Ottawa, análisis principal ({m['n_units']} rodamientos, {m['n_recordings']} grabaciones con avería)\n"
          "Cómo leerla: más abajo = menos errores; más a la derecha = contesta más veces")
    save(fig, "risk_coverage.png")


def ims() -> None:
    """IMS hasta el fallo: p-valor del combinado por snapshot, 4 rodamientos que fallan (S5)."""
    d = pd.read_parquet(RES / "s5" / "per_snapshot.parquet")
    d = d[d.method == "combo3"]
    cases = [("1st_test", 3, "Ensayo 1 · rodamiento 3 (pista interior)"), ("1st_test", 4, "Ensayo 1 · rodamiento 4 "
             "(rodillo; primer aviso ambiguo)"), ("2nd_test", 1, "Ensayo 2 · rodamiento 1 (pista exterior)"),
             ("3rd_test", 3, "Ensayo 3 · rodamiento 3 (pista exterior)")]
    fig, axes = plt.subplots(4, 1, figsize=(9, 8.2), sharey=True)
    fig.subplots_adjust(top=0.87, bottom=0.07, left=0.11, right=0.98, hspace=0.55)
    for ax, (test, b, lab) in zip(axes, cases, strict=True):
        s = d[(d.test == test) & (d.bearing == b)].sort_values("hours_before_end")
        ax.plot(s.hours_before_end, s.p.clip(lower=1e-3), color=P["text"], lw=0.5, alpha=0.8)
        ev = s[s.event]
        ax.plot(ev.hours_before_end, ev.p.clip(lower=1e-3), "o", color=P["alarm"], ms=3.5,
                label="Aviso (≥ 3 de 5 por debajo del límite)")
        ax.axhline(0.05, color=P["alarm"], ls="--", lw=0.9, label="Límite de alarma (α = 5 %)")
        ax.set_yscale("log")
        ax.set_ylim(1e-3, 1.5)
        ax.invert_xaxis()
        ax.set_title(lab, fontsize=9.5, loc="left", color=P["text"])
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _p: f"{num(100 * v, 1 if v < 0.01 else 0)} %"))
    axes[0].legend(loc="lower left", fontsize=8.5)
    axes[-1].set_xlabel("Horas que faltan para el final del ensayo")
    fig.text(0.015, 0.47, "Parecido a la máquina sana (p-valor conformal)", rotation=90, va="center", fontsize=10)
    title(fig, "¿Avisa antes del fallo? IMS, 4 rodamientos que fallan",
          "Detector combinado, línea base = primer 10 % de cada rodamiento · por debajo de la línea = alarma")
    save(fig, "ims_run_to_failure.png")


def s9() -> None:
    """Datos sanos necesarios (S9): FPR por decisión frente a datos de aprendizaje, combinado y RMS."""
    fa = load("s9")["false_alarms"]
    banks = [("Ottawa-I", "s", "Ottawa (15 máquinas)"), ("Paderborn-C", "s", "Paderborn (6 máquinas)"),
             ("IMS", "h", "IMS (8 máquinas)")]
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.4))
    fig.subplots_adjust(top=0.76, bottom=0.15, left=0.07, right=0.99, wspace=0.28)
    for ax, (bank, unit, lab) in zip(axes, banks, strict=True):
        for det, col, name, dx in (("combo", P["text"], "Combinado (por defecto)", -0.02),
                                    ("rms", P["text2"], "RMS", 0.02)):
            pts = sorted((float(g), v) for g, v in fa[bank][det].items())
            ok = [(g, v) for g, v in pts if v["verdict"] != "no alcanzable"]
            if ok:
                g = np.array([p[0] for p in ok]) * (1 + dx)
                y = np.array([p[1]["fpr"]["point"] for p in ok])
                err = [y - np.array([p[1]["fpr"]["lo"] for p in ok]), np.array([p[1]["fpr"]["hi"] for p in ok]) - y]
                ax.errorbar(g, y, yerr=err, fmt="o-", color=col, capsize=3, ms=5, lw=1, label=name)
            nx = [p[0] for p in pts if p[1]["verdict"] == "no alcanzable"]
            ax.plot(np.array(nx) * (1 + dx), [-0.03] * len(nx), "x", color=col, ms=6, mew=1.5,
                    label="No puede alarmar con tan pocos datos" if bank == "Ottawa-I" and det == "combo" else None)
        ax.axhline(0.05, color=P["text2"], ls="--", lw=1,
                   label="Lo prometido (α = 5 %)" if bank == "Ottawa-I" else None)
        ax.set_xscale("log")
        ax.set_ylim(-0.06, 1.0)
        ax.yaxis.set_major_formatter(PCT)
        ticks = sorted({float(g) for g in fa[bank]["combo"]})
        ax.set_xticks(ticks, [num(t, 0) for t in ticks], fontsize=8)
        ax.minorticks_off()
        ax.set_title(lab, fontsize=10, loc="left")
        ax.set_xlabel(f"Datos sanos usados para aprender ({'segundos' if unit == 's' else 'horas'})")
    axes[0].set_ylabel("Falsas alarmas reales en máquinas sanas (FPR, %)")
    handles, labels = [], []
    for ax in axes:
        for h, lb in zip(*ax.get_legend_handles_labels(), strict=True):
            if lb not in labels:
                handles.append(h)
                labels.append(lb)
    axes[2].legend(handles, labels, loc="upper right", fontsize=8.5)
    title(fig, "¿Cuántos datos sanos necesita una máquina nueva?",
          "Primeros datos sanos de cada máquina, IC 95 % por máquina · las × marcan cantidades con las que el detector "
          "no puede dar alarma\n"
          "Cómo leerla: cerca o por debajo de la línea = cumple lo prometido; con < 10 máquinas no hay potencia para "
          "afirmarlo")
    save(fig, "s9_healthy_data.png")


# ------------------------------------------------------------ cuadrícula 2×2 del README (poco texto, letra grande)
GRID_DIR = OUT / "grid"
GRID_PX = (960, 720)  # mismo tamaño y relación de aspecto (4:3) para las cuatro celdas
GL = {
    "en": {"p": "Similarity to the\nhealthy machine\n(conformal p-value, %)",
           "hours": "Hours before the end of the test",
           "warn": "Warning (alarm)", "limit": "Alarm limit (α = 5%)", "env_x": "Repetitions per second\n(envelope "
           "frequency, Hz)", "env_y": "Strength of the repetition\n(amplitude)", "shaft": "Shaft rotation",
           "bpfo": "Outer race (BPFO), 1–3×", "fa_x": "Promised false alarms, maximum (α, %)",
           "fa_y": "Real false alarms on\nhealthy machines (FPR, %)", "diag": "Real = promised", "dec": "."},
    "es": {"p": "Parecido a la\nmáquina sana\n(p-valor conformal, %)",
           "hours": "Horas que faltan para el final del ensayo",
           "warn": "Aviso (alarma)", "limit": "Límite de alarma (α = 5 %)", "env_x": "Repeticiones por segundo\n"
           "(frecuencia de la envolvente, Hz)", "env_y": "Fuerza de la repetición\n(amplitud)", "shaft": "Giro del eje",
           "bpfo": "Pista exterior (BPFO), 1–3×", "fa_x": "Falsas alarmas prometidas, máximo (α, %)",
           "fa_y": "Falsas alarmas reales en\nmáquinas sanas (FPR, %)", "diag": "Real = prometido", "dec": ","},
}


def _grid_fig() -> tuple[Any, Any]:
    fig, ax = plt.subplots(figsize=(GRID_PX[0] / 120, GRID_PX[1] / 120), dpi=120)
    fig.subplots_adjust(left=0.22, right=0.96, top=0.95, bottom=0.26)
    ax.tick_params(labelsize=21, length=6, width=1.2)
    ax.locator_params(axis="x", nbins=4)
    return fig, ax


def _grid_save(fig: Any, name: str, lang: str) -> None:
    GRID_DIR.mkdir(parents=True, exist_ok=True)
    out = GRID_DIR / f"{name}-{THEME}-{lang}.png"
    fig.savefig(out, dpi=120)
    plt.close(fig)
    print(f"grid/{out.name}: {out.stat().st_size / 1024:.0f} KB")


def _pct_l(lang: str, nd: int = 0) -> FuncFormatter:
    sep = GL[lang]["dec"]
    unit = "%" if lang == "en" else " %"
    return FuncFormatter(lambda v, _p: ("0" if v <= 0 else f"{100 * v:.{nd if v >= 0.01 else 1}f}".replace(".", sep))
                         + unit)


def grid_ims(lang: str) -> None:
    """¿Avisa a tiempo? IMS, ensayo 2, rodamiento 1 (pista exterior): p-valor del combinado hasta el final (S5)."""
    t = GL[lang]
    d = pd.read_parquet(RES / "s5" / "per_snapshot.parquet")
    s = d[(d.method == "combo3") & (d.test == "2nd_test") & (d.bearing == 1)].sort_values("hours_before_end")
    fig, ax = _grid_fig()
    ax.plot(s.hours_before_end, s.p.clip(lower=1e-3), color=P["text2"], lw=1.2)
    ev = s[s.event]
    ax.plot(ev.hours_before_end, ev.p.clip(lower=1e-3), "o", color=P["alarm"], ms=9, label=t["warn"])
    ax.axhline(0.05, color=P["alarm"], ls="--", lw=1.2, label=t["limit"])
    ax.set_yscale("log")
    ax.set_ylim(5e-3, 1.5)
    ax.invert_xaxis()
    ax.yaxis.set_major_formatter(_pct_l(lang))
    ax.set_xlabel(t["hours"], fontsize=21)
    ax.set_ylabel(t["p"], fontsize=21)
    fig.subplots_adjust(top=0.86, left=0.27, bottom=0.2)
    fig.legend(loc="upper center", ncol=2, fontsize=19, markerscale=1.3, frameon=False)
    _grid_save(fig, "ims", lang)


def grid_envelope(lang: str) -> None:
    """¿Qué pieza falla? CWRU OR021 (desarrollo): picos en BPFO 1–3× (mismo cálculo que envelope())."""
    from rotorscope.dsp import envelope_spectrum, max_sk_band
    from rotorscope.io import cwru

    t = GL[lang]
    rec = next(r for r in cwru.load_all(ROOT / "data" / "cwru") if r.meta["bearing_id"] == "cwru-OR021-0hp")
    f_sh = float(rec.meta["rpm"]) / 60.0  # type: ignore[arg-type]
    f, a = envelope_spectrum(rec.signal, rec.fs, max_sk_band(rec.signal, rec.fs))
    sel = (f > 1) & (f <= 360)
    fig, ax = _grid_fig()
    for k in range(1, int(360 / f_sh) + 1):
        ax.axvline(k * f_sh, color=P["line"], ls=":", lw=1, zorder=1, label=t["shaft"] if k == 1 else None)
    ax.plot(f[sel], a[sel], color=P["text2"], lw=1.1, zorder=2)
    bpfo = cwru.DEFECT_MULTIPLES["BPFO"] * f_sh
    for k in (1, 2, 3):
        w = (f > k * bpfo * 0.98) & (f < k * bpfo * 1.02)
        i = np.flatnonzero(w)[np.argmax(a[w])]
        ax.plot(f[i], a[i], "o", color=P["brand"], ms=15, zorder=3, label=t["bpfo"] if k == 1 else None)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _p: f"{v:g}".replace(".", GL[lang]["dec"])))
    ax.set_xlabel(t["env_x"], fontsize=21)
    ax.set_ylabel(t["env_y"], fontsize=21)
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.8), fontsize=20)
    _grid_save(fig, "envelope", lang)


def grid_validity(lang: str) -> None:
    """¿Te puedes fiar de las alarmas? S3, Ottawa mismo rodamiento (15): FPR real frente a α (Mahalanobis y RMS)."""
    t = GL[lang]
    det = load("s3")["detection_main"]["I"]["methods"]
    fig, ax = _grid_fig()
    ax.plot([0, 0.11], [0, 0.11], color=P["text2"], ls="--", lw=1.2, label=t["diag"])
    for (m, lab), col, dx in zip({"rotorscope": "Mahalanobis", "rms": "RMS"}.items(), (P["text"], P["text2"]),
                                 (-0.0015, 0.0015), strict=True):
        pts = [(float(a), v["validity"]) for a, v in det[m]["by_alpha"].items() if v["validity"]["attainable"]]
        x = np.array([q[0] for q in pts]) + dx
        y = np.array([q[1]["mean"] for q in pts])
        err = [y - np.array([q[1]["lo"] for q in pts]), np.array([q[1]["hi"] for q in pts]) - y]
        ax.errorbar(x, y, yerr=err, fmt="o", color=col, capsize=7, ms=12, lw=2.5, label=lab)
    ax.set_xlim(0, 0.11)
    ax.set_ylim(0, 0.11)
    ax.xaxis.set_major_formatter(_pct_l(lang))
    ax.yaxis.set_major_formatter(_pct_l(lang))
    ax.set_xlabel(t["fa_x"], fontsize=21)
    ax.set_ylabel(t["fa_y"], fontsize=21)
    ax.legend(loc="upper left", fontsize=20)
    _grid_save(fig, "false_alarms", lang)


def grid_report(lang: str) -> None:
    """¿Qué obtienes? Captura real del informe HTML (ejemplo 01), recortada a 4:3 sobre una tarjeta del tema."""
    import json
    import shutil
    import subprocess
    import tempfile

    import numpy as np
    from PIL import Image

    from rotorscope import Baseline, diagnose
    from rotorscope.cli import bearing_from
    from rotorscope.report import render_html

    browser = shutil.which("msedge") or shutil.which("chrome") or shutil.which("chromium") or (
            "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
    data = ROOT / "examples" / "data"
    meta = json.loads((data / "ottawa_meta.json").read_text(encoding="utf-8"))["ottawa_H_1_0.npy"]
    kw = {"rpm": meta["rpm"], "load": meta["load_N"], "asset_id": "ottawa-01"}
    base = Baseline.fit(np.load(data / "ottawa_H_1_0.npy").astype(float), meta["fs"], **kw)  # ejemplo 01, tal cual
    d = diagnose(np.load(data / "ottawa_I_1_2_2s.npy").astype(float), meta["fs"], base, detector="rms",
                 bearing=[bearing_from("6203ZZ"), bearing_from("FAFNIR_203KD")], **kw)
    w, h = GRID_PX
    pad = 24
    with tempfile.TemporaryDirectory() as td:
        html, shot_png = Path(td) / "report.html", Path(td) / "shot.png"
        html.write_text(render_html(d, lang), encoding="utf-8")
        cw, ch = (w - 2 * pad) // 2, (h - 2 * pad) // 2  # ventana estrecha a densidad 2: letra grande, como en un móvil
        args = ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                f"--window-size={cw},{ch}", f"--screenshot={shot_png}", html.as_uri()]
        subprocess.run([browser, *args], check=True, capture_output=True)
        shot = Image.open(shot_png).convert("RGB").resize((w - 2 * pad, h - 2 * pad), Image.Resampling.LANCZOS)
    card = Image.new("RGB", (w, h), P["bg"])
    card.paste(shot, (pad, pad))
    GRID_DIR.mkdir(parents=True, exist_ok=True)
    out = GRID_DIR / f"report-{THEME}-{lang}.png"
    card.convert("P", palette=Image.Palette.ADAPTIVE, colors=192).save(out, optimize=True)
    print(f"grid/{out.name}: {out.stat().st_size / 1024:.0f} KB")


def main() -> None:
    for theme in SUFFIX:
        use(theme)
        envelope()
        validity()
        risk_coverage()
        ims()
        s9()
        for lang in GL:
            grid_report(lang)
            grid_ims(lang)
            grid_envelope(lang)
            grid_validity(lang)


if __name__ == "__main__":
    main()
