"""Figuras con estilo sobrio: fondo blanco, un único color de acento, 150 dpi.

Norma de legibilidad (CLAUDE.md, "Figuras"): título en forma de pregunta; cada eje con el nombre claro primero y el
técnico entre paréntesis; porcentajes cuando aplique; leyendas en lenguaje sencillo.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from rotorscope.dsp import Array, envelope_spectrum, max_sk_band  # noqa: E402
from rotorscope.io import Recording  # noqa: E402

ACCENT = "#0E7C86"
GREY = "#555555"
LIGHT = "#BBBBBB"
plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 150})

DEFECT_ES = {"outer": "pista exterior", "inner": "pista interior", "ball": "bola", "cage": "jaula",
             "ABSTAIN": "no lo sé (se abstiene)"}
REASON_ES = {"no_alarm": "no hay alarma", "rpm_missing": "falta la velocidad de giro",
             "geometry_unverified": "medidas del rodamiento sin verificar",
             "fs_insufficient": "grabación demasiado lenta", "clipping": "señal saturada",
             "weak_evidence": "huella demasiado débil", "ambiguous": "dos piezas igual de probables",
             "geometry_ambiguous": "las dos medidas posibles del rodamiento no coinciden"}
STATE_ES = {"healthy": "sano", "developing": "en desarrollo", "faulty": "fallo"}
SHAFT_LABEL = "Giro del eje (1×, 2×, … f_eje)"
X_ENV = "Repeticiones por segundo (frecuencia de la envolvente, Hz)"
Y_ENV = "Fuerza de la repetición (amplitud)"


def num(x: float, nd: int = 1) -> str:
    """Número con coma decimal (español)."""
    return f"{x:.{nd}f}".replace(".", ",")


def _pct(x: float, _pos: Any = None) -> str:
    return f"{x * 100:.3g}".replace(".", ",") + " %"


PCT = FuncFormatter(_pct)
COMMA = FuncFormatter(lambda x, _pos=None: f"{x:g}".replace(".", ","))


def reasons_es(reasons: list[str]) -> str:
    """Motivos de abstención: nombre claro primero y el técnico entre paréntesis."""
    return "; ".join(f"{REASON_ES.get(r, r)} ({r})" for r in reasons)


def _save(fig: Any, out: Path) -> None:
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)


def _shaft_lines(ax: Any, f_shaft: float, f_max: float) -> None:
    for k in range(1, int(f_max / f_shaft) + 1):
        ax.axvline(k * f_shaft, color=LIGHT, ls=":", lw=0.8, label=SHAFT_LABEL if k == 1 else None)


def envelope_spectrum_figure(rec: Recording, multiple: float | None, name: str, title: str, out: Path,
                             f_max: float = 500.0) -> None:
    """Espectro de envolvente en la banda de máxima curtosis espectral; marca k·multiple·f_eje (k = 1..3) con la
    etiqueta `name` (p. ej. "pista exterior (BPFO)") y los armónicos del eje.

    Si multiple es None (geometría no verificada), solo se marcan los armónicos de la velocidad de giro.
    """
    rpm = rec.meta["rpm"]
    assert isinstance(rpm, float)
    f_shaft = rpm / 60.0
    band = max_sk_band(rec.signal, rec.fs)
    f, a = envelope_spectrum(rec.signal, rec.fs, band)
    sel = (f > 1) & (f <= f_max)
    fig, ax = plt.subplots(figsize=(8.5, 3.9))
    ax.plot(f[sel], a[sel], color=GREY, lw=0.7)
    _shaft_lines(ax, f_shaft, f_max)
    if multiple is not None:
        for k in (1, 2, 3):
            ax.axvline(k * multiple * f_shaft, color=ACCENT, ls="--", lw=1.1,
                       label=f"Huella de {name}, 1–3×" if k == 1 else None)
            ax.text(k * multiple * f_shaft, ax.get_ylim()[1] * 0.97, f" {k}×", color=ACCENT, fontsize=8, va="top")
    else:
        ax.text(0.99, 0.80, "Geometría no verificada: solo se marca el giro del eje", transform=ax.transAxes,
                ha="right", va="top", color=GREY, fontsize=8)
    ax.yaxis.set_major_formatter(COMMA)
    ax.set_xlabel(X_ENV)
    ax.set_ylabel(Y_ENV)
    ax.set_title(f"{title}\nBanda analizada {band[0]:.0f}–{band[1]:.0f} Hz · el eje gira {num(f_shaft)} veces "
                 f"por segundo (f_eje)", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    _save(fig, out)


def pvalues_time_figure(p_h: Array, p_f: Array, win_s: float, t0: float, alpha: float, title: str,
                        subtitle: str, out: Path) -> None:
    t = t0 + win_s * np.arange(len(p_h))
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.step(t, p_h, where="post", color=GREY, lw=1, label="Rodamiento sano (test)")
    ax.step(t, p_f, where="post", color=ACCENT, lw=1.3, label="Rodamiento con fallo")
    ax.axhline(alpha, color="black", ls="--", lw=0.9, label=f"Límite de alarma (α = {_pct(alpha)})")
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(PCT)
    ax.xaxis.set_major_formatter(COMMA)
    ax.set_xlabel("Segundos de grabación (tiempo, s)")
    ax.set_ylabel("Parecido a la máquina sana\n(p-valor conformal)")
    ax.set_title(f"{title}\n{subtitle}", fontsize=10)
    ax.legend(frameon=True, framealpha=0.9, edgecolor="none", fontsize=8, loc="center right")
    _save(fig, out)


SCENARIO_ES = {"I": "Calibrado con el mismo rodamiento (escenario I)",
               "II": "Calibrado con otros rodamientos (escenario II)"}


def fpr_vs_alpha_figure(rows: dict[str, list[tuple[float, float, float, float]]], out: Path) -> None:
    """rows[escenario] = [(α, media, lo, hi)] (fracciones; se dibujan en %)."""
    fig, ax = plt.subplots(figsize=(6.2, 4.8))
    lim = 0.15
    ax.plot([0, lim], [0, lim], color="black", lw=0.8, ls="--", label="Real = prometido")
    styles = {"I": ("o", ACCENT), "II": ("s", GREY)}
    for scen, r in rows.items():
        a, m, lo, hi = (np.array(v) for v in zip(*r, strict=True))
        mk, c = styles.get(scen, ("^", GREY))
        ax.errorbar(a + (0.002 if scen == "II" else 0), m, yerr=[m - lo, hi - m], fmt=mk, color=c, capsize=3,
                    label=SCENARIO_ES.get(scen, scen))
    ax.set_xlim(0, lim)
    ax.set_ylim(0, max(lim, ax.get_ylim()[1]))
    ax.xaxis.set_major_formatter(PCT)
    ax.yaxis.set_major_formatter(PCT)
    ax.set_xlabel("Falsas alarmas prometidas, máximo (α, %)")
    ax.set_ylabel("Falsas alarmas reales en máquinas sanas (FPR, %)")
    ax.set_title("¿Cumple su promesa de falsas alarmas?\nPor debajo de la diagonal = cumple · barras: IC 95 % "
                 "por rodamiento", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    _save(fig, out)


def identification_figure(freqs: Array, spec: Array, by_geom: dict[str, Any], defects: list[str], f_shaft: float,
                          title: str, out: Path, f_max: float = 500.0) -> None:
    """Espectro de envolvente con los picos usados como evidencia (armónicos 1–3) de cada defecto mostrado y
    geometría candidata; los armónicos del eje, en gris punteado."""
    sel = (freqs > 1) & (freqs <= f_max)
    fig, ax = plt.subplots(figsize=(8.5, 4.0))
    ax.plot(freqs[sel], spec[sel], color=GREY, lw=0.6)
    _shaft_lines(ax, f_shaft, f_max)
    markers = {0: "v", 1: "^"}
    for gi, (gname, ev) in enumerate(by_geom.items()):
        for di, d in enumerate(defects):
            e = ev[d]
            for p in e.peaks:
                if np.isfinite(p.f_found) and p.f_found <= f_max:
                    ax.plot(p.f_found, p.amplitude, markers.get(gi, "o"), ms=6, mfc="none",
                            color=ACCENT if di == 0 else "black")
            ax.plot([], [], markers.get(gi, "o"), mfc="none", color=ACCENT if di == 0 else "black",
                    label=f"Huella de {DEFECT_ES.get(d, d)} · {gname} · evidencia {num(e.score)} (score z)")
    ax.yaxis.set_major_formatter(COMMA)
    ax.set_xlabel(X_ENV)
    ax.set_ylabel(Y_ENV)
    ax.set_title(title, fontsize=9.5)
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    _save(fig, out)


def risk_coverage_figure(sweep: list[dict[str, float]], cov_op: float, risk_op: float, risk_always: float,
                         out: Path, min_coverage: float = 0.3) -> None:
    c = np.array([s["coverage"] for s in sweep])
    r = np.array([s["risk"] for s in sweep])
    ok = np.isfinite(r)
    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    ax.plot(c[ok], r[ok], color=GREY, lw=1, marker=".", ms=3,
            label="Exigiendo más o menos evidencia (barrido de z_min)")
    ax.plot([cov_op], [risk_op], "o", color=ACCENT, ms=8, label="Regla de Rotorscope (fijada con CWRU)")
    ax.plot([1.0], [risk_always], "s", color="black", ms=7, mfc="none", label="Contestar siempre")
    ax.axvline(min_coverage, color="black", ls="--", lw=0.8)
    ax.set_xlim(0, 1.05)
    ax.set_ylim(0, 1.05)
    ax.text(min_coverage + 0.01, 1.02, f"Mínimo exigido: {_pct(min_coverage)}", fontsize=8, va="top")
    ax.xaxis.set_major_formatter(PCT)
    ax.yaxis.set_major_formatter(PCT)
    ax.set_xlabel("Averías en las que se atreve a decir la pieza (cobertura, %)")
    ax.set_ylabel("Respuestas equivocadas (riesgo, %)")
    ax.set_title("¿Decir 'no lo sé' reduce los errores?\nOttawa, análisis principal · más abajo = menos errores",
                 fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    _save(fig, out)
