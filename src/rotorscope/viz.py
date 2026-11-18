"""Figuras con estilo sobrio: fondo blanco, un único color de acento, ejes legibles, 150 dpi."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from rotorscope.dsp import Array, band_envelope_stats, candidate_bands, envelope, envelope_spectrum, frame  # noqa: E402
from rotorscope.io import Recording  # noqa: E402

ACCENT = "#0E7C86"
GREY = "#555555"
plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 150})


def _max_sk_band(rec: Recording) -> tuple[float, float]:
    bands = candidate_bands(rec.fs)
    sk = [np.median(band_envelope_stats(frame(envelope(rec.signal, rec.fs, b), rec.fs, 0.1), rec.fs)[0])
          for b in bands]
    return bands[int(np.argmax(sk))]


def envelope_spectrum_figure(rec: Recording, multiple: float | None, name: str, title: str, out: Path,
                             f_max: float = 500.0) -> None:
    """Espectro de envolvente en la banda de máxima curtosis espectral; marca k·multiple·f_eje (k = 1..3).

    Si multiple es None (geometría no verificada), solo se marcan los armónicos de la velocidad de giro.
    """
    rpm = rec.meta["rpm"]
    assert isinstance(rpm, float)
    f_shaft = rpm / 60.0
    band = _max_sk_band(rec)
    f, a = envelope_spectrum(rec.signal, rec.fs, band)
    sel = (f > 1) & (f <= f_max)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(f[sel], a[sel], color=GREY, lw=0.7)
    if multiple is not None:
        for k in (1, 2, 3):
            ax.axvline(k * multiple * f_shaft, color=ACCENT, ls="--", lw=1)
            ax.text(k * multiple * f_shaft, ax.get_ylim()[1] * 0.95, f" {k}×{name}", color=ACCENT, fontsize=8)
    else:
        for k in range(1, int(f_max / f_shaft) + 1):
            ax.axvline(k * f_shaft, color=ACCENT, ls=":", lw=0.8)
        ax.text(0.99, 0.95, "geometría no verificada: solo armónicos de f_eje", transform=ax.transAxes,
                ha="right", va="top", color=ACCENT, fontsize=8)
    ax.set_xlabel("Frecuencia de la envolvente [Hz]")
    ax.set_ylabel("Amplitud")
    ax.set_title(f"{title}\nbanda {band[0]:.0f}–{band[1]:.0f} Hz · f_eje = {f_shaft:.2f} Hz", fontsize=10)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)


def pvalues_time_figure(p_h: Array, p_f: Array, win_s: float, t0: float, alpha: float, title: str,
                        out: Path) -> None:
    t = t0 + win_s * np.arange(len(p_h))
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.step(t, p_h, where="post", color=GREY, lw=1, label="sano (test)")
    ax.step(t, p_f, where="post", color=ACCENT, lw=1.3, label="fallo")
    ax.axhline(alpha, color="black", ls="--", lw=0.8)
    ax.text(t[-1], alpha, f" α = {alpha}", va="bottom", ha="right", fontsize=8)
    ax.set_yscale("log")
    ax.set_xlabel("Tiempo en la grabación [s]")
    ax.set_ylabel("p-valor conformal")
    ax.set_title(title, fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)


def fpr_vs_alpha_figure(rows: dict[str, list[tuple[float, float, float, float]]], p_min: dict[str, float],
                        out: Path) -> None:
    """rows[escenario] = [(α, media, lo, hi)]."""
    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    lim = 0.15
    ax.plot([0, lim], [0, lim], color="black", lw=0.8, ls="--", label="FPR = α")
    styles = {"I": ("o", ACCENT), "II": ("s", GREY)}
    for scen, r in rows.items():
        a, m, lo, hi = (np.array(v) for v in zip(*r, strict=True))
        mk, c = styles.get(scen, ("^", GREY))
        ax.errorbar(a + (0.002 if scen == "II" else 0), m, yerr=[m - lo, hi - m], fmt=mk, color=c, capsize=3,
                    label=f"escenario {scen} (p_min = {p_min[scen]:.3f})")
    ax.set_xlim(0, lim)
    ax.set_ylim(0, max(lim, ax.get_ylim()[1]))
    ax.set_xlabel("α")
    ax.set_ylabel("FPR por ventana, test sano")
    ax.set_title("Validez conformal (IC 95 % bootstrap por rodamiento)", fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)
