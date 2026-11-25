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


def main() -> None:
    for theme in SUFFIX:
        use(theme)
        envelope()
        validity()
        risk_coverage()
        ims()
        s9()


if __name__ == "__main__":
    main()
