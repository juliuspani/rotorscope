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

from rotorscope import palette  # noqa: E402
from rotorscope.dsp import Array, envelope_spectrum, max_sk_band  # noqa: E402
from rotorscope.io import Recording  # noqa: E402

# Paleta clara de rotorscope.palette. Regla de color: ámbar (BRAND) = marcadores de la marca y frecuencias de fallo;
# rojo (ALARM_RED) = alarma; gris = abstención; el resto, neutros (INK > GREY > LIGHT).
_P = palette.LIGHT
BRAND = _P["brand_line"]  # en figuras el ámbar marca líneas finas
INK = _P["text"]
ACCENT = INK  # serie principal: neutra (el color queda para la marca, el fallo y la alarma)
GREY = _P["text2"]
LIGHT = _P["line"]
ALARM_RED = _P["alarm"]
NEUTRALS = [INK, palette.DARK["line"], GREY, palette.DARK["text2"], LIGHT, "#E3E7EB"]
plt.rcParams.update({"figure.facecolor": _P["surface"], "axes.facecolor": _P["surface"], "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 150,
                     "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": LIGHT, "xtick.color": GREY,
                     "ytick.color": GREY, "axes.titlecolor": INK})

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
            ax.axvline(k * multiple * f_shaft, color=BRAND, ls="--", lw=1.1,
                       label=f"Huella de {name}, 1–3×" if k == 1 else None)
            ax.text(k * multiple * f_shaft, ax.get_ylim()[1] * 0.97, f" {k}×", color=BRAND, fontsize=8, va="top")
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
    ax.axhline(alpha, color=ALARM_RED, ls="--", lw=0.9, label=f"Límite de alarma (α = {_pct(alpha)})")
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
    ax.plot([0, lim], [0, lim], color=GREY, lw=0.8, ls="--", label="Real = prometido")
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
                            color=BRAND if di == 0 else GREY)
            ax.plot([], [], markers.get(gi, "o"), mfc="none", color=BRAND if di == 0 else GREY,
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
    ax.plot([cov_op], [risk_op], "o", color=BRAND, ms=8, label="Regla de Rotorscope (fijada con CWRU)")
    ax.plot([1.0], [risk_always], "s", color=INK, ms=7, mfc="none", label="Contestar siempre")
    ax.axvline(min_coverage, color=GREY, ls="--", lw=0.8)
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


def _bars(ax: Any, groups: dict[str, list[tuple[float, float, float]]], names: list[str], colors: dict[str, str],
          width: float = 0.38) -> None:
    """Barras agrupadas por método con IC (valor, lo, hi) en fracción; un grupo por serie."""
    x = np.arange(len(names))
    for i, (series, vals) in enumerate(groups.items()):
        v = np.array([t[0] for t in vals])
        lo = np.array([t[1] for t in vals])
        hi = np.array([t[2] for t in vals])
        off = (i - (len(groups) - 1) / 2) * width
        ax.bar(x + off, v, width * 0.95, color=colors[series], label=series)
        ax.errorbar(x + off, v, yerr=[np.clip(v - lo, 0, None), np.clip(hi - v, 0, None)], fmt="none",
                    ecolor=INK, capsize=2, lw=0.8)
    ax.set_xticks(x, names, rotation=25, ha="right", fontsize=8)
    ax.set_ylim(0, 1.05)
    ax.yaxis.set_major_formatter(PCT)


SCEN_SHORT = {"I": "Mismo rodamiento (escenario I)", "II": "Rodamiento nuevo (escenario II)"}


def s3_auroc_figure(data: dict[str, dict[str, dict[str, float]]], names: dict[str, str], out: Path) -> None:
    """data[escenario][método] = {mean, lo, hi} del AUROC 'fallo'."""
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    methods = list(names)
    groups = {SCEN_SHORT[s]: [(d[m]["mean"], d[m]["lo"], d[m]["hi"]) for m in methods] for s, d in data.items()}
    _bars(ax, groups, [names[m] for m in methods], {SCEN_SHORT["I"]: LIGHT, SCEN_SHORT["II"]: ACCENT})
    ax.axhline(0.5, color=GREY, ls=":", lw=0.8, label="Al azar (50 %)")
    ax.set_ylabel("Acierto al separar sano de averiado\n(AUROC sobre p-valores, %)")
    ax.set_title("¿Quién distingue mejor un rodamiento sano de uno averiado?\nOttawa, análisis principal · 'fallo' · "
                 "barras: IC 95 % por rodamiento", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    _save(fig, out)


def s3_recording_alarm_figure(data: dict[str, dict[str, Any]], names: dict[str, str], out: Path) -> None:
    """data[método] = bloque recording_alarm_c3 (unit_fpr, detect_developing, detect_faulty)."""
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    methods = list(names)
    series = {"Falsas alarmas en sanos (FPR por unidad)": "unit_fpr",
              "Avisa en 'en desarrollo' (detección)": "detect_developing",
              "Avisa en 'fallo' (detección)": "detect_faulty"}
    groups = {lab: [(data[m][k]["rate"], data[m][k]["lo"], data[m][k]["hi"]) for m in methods]
              for lab, k in series.items()}
    colors = dict(zip(series, [GREY, LIGHT, ACCENT], strict=True))
    _bars(ax, groups, [names[m] for m in methods], colors, width=0.27)
    a = next(iter(data.values()))["alpha_rec"]
    ax.axhline(a, color=GREY, ls="--", lw=0.8, label=f"Falsas alarmas prometidas, máximo (α = {_pct(a)})")
    ax.set_ylabel("Rodamientos con alarma\n(proporción, %)")
    ax.set_title("¿Avisa en la grabación correcta sin falsas alarmas?\nRodamiento nuevo (escenario II) · alarma "
                 "calibrada con grabaciones sanas completas\nBarras: IC 95 % Clopper-Pearson", fontsize=10)
    ax.legend(frameon=False, fontsize=7.5, loc="upper left", ncol=2)
    ax.set_ylim(0, 1.3)
    ax.set_yticks(np.linspace(0, 1, 6))
    _save(fig, out)


def s3_severity_figure(data: dict[str, dict[str, dict[str, Any]]], names: dict[str, str], out: Path) -> None:
    """data[escenario][método] = {rate, lo, hi} de la severidad ordinal."""
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    methods = list(names)
    groups = {SCEN_SHORT[s]: [(d[m]["rate"], d[m]["lo"], d[m]["hi"]) for m in methods] for s, d in data.items()}
    _bars(ax, groups, [names[m] for m in methods], {SCEN_SHORT["I"]: LIGHT, SCEN_SHORT["II"]: ACCENT})
    ax.set_ylabel("Rodamientos bien ordenados\n(sano < en desarrollo < fallo, %)")
    ax.set_title("¿Ordena bien sano < en desarrollo < fallo?\nMedido sobre p-valores (se saturan) · no es una "
                 "severidad calibrada · IC 95 % Clopper-Pearson", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_ylim(0, 1.2)
    ax.set_yticks(np.linspace(0, 1, 6))
    _save(fig, out)


# ----------------------------------------------------------------------------------------------- S4 (Paderborn)
def cond_es(cond: str) -> str:
    """N15_M07_F10 → '1500 rpm · 0,7 Nm · 1000 N' (velocidad, par de carga, fuerza radial)."""
    n, m, f = cond.split("_")
    return f"{int(n[1:]) * 100} rpm · {num(int(m[1:]) / 10)} Nm · {int(f[1:]) * 100} N"


def _cond_short(cond: str) -> str:
    """N15_M07_F10 → '1500/0,7/1000' (rpm/Nm/N)."""
    n, m, f = cond.split("_")
    return f"{int(n[1:]) * 100}/{num(int(m[1:]) / 10)}/{int(f[1:]) * 100}"


def s4_validity_figure(data: dict[str, dict[str, dict[str, Any]]], alpha: float, out: Path) -> None:
    """data[escenario][condición o par] = {mean, lo, hi, violation} del FPR por ventana con α. Escala logarítmica;
    los valores por debajo de 0,1 % se dibujan en 0,1 %."""
    floor = 1e-3
    labels, vals, colors = [], [], []
    for scen, d in data.items():
        for k, v in d.items():
            labels.append(f"{scen}  " + "  →  ".join(_cond_short(c) for c in k.split("->")))
            vals.append([max(floor, v[q]) for q in ("mean", "lo", "hi")])
            colors.append(INK if v.get("violation") else LIGHT)
    y = np.arange(len(labels))[::-1]
    arr = np.array(vals)
    fig, ax = plt.subplots(figsize=(9, 0.3 * len(labels) + 2.6))
    ax.errorbar(arr[:, 0], y, xerr=[arr[:, 0] - arr[:, 1], arr[:, 2] - arr[:, 0]], fmt="none", ecolor=LIGHT, lw=1.2)
    ax.scatter(arr[:, 0], y, c=colors, s=18, zorder=3)
    ax.axvline(alpha, color=GREY, ls="--", lw=0.8, label=f"Falsas alarmas prometidas, máximo (α = {_pct(alpha)})")
    ax.scatter([], [], c=INK, s=18, label="Promesa incumplida (todo el IC a la derecha de la línea)")
    ax.set_yticks(y, labels, fontsize=7.5)
    ax.set_xscale("log")
    ax.set_xlim(floor * 0.8, 1.0)
    ax.xaxis.set_major_formatter(PCT)
    ax.set_xlabel("Falsas alarmas reales en máquinas sanas (FPR por ventana, %, escala logarítmica)")
    ax.set_title("¿Se cumplen las falsas alarmas prometidas? Paderborn, score combinado\n"
                 "A = calibrado y probado en la misma condición · B = calibrado en una y probado en otra · "
                 "C = mismo rodamiento\nCondición = rpm/Nm/N · punto = estimación, barra = IC 95 % · "
                 "a la derecha de la línea = más de lo prometido", fontsize=9)
    ax.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(0.0, -0.09), ncol=2)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight")  # las etiquetas largas no caben con tight_layout
    plt.close(fig)


def s4_detection_figure(data: dict[str, dict[str, dict[str, float]]], names: dict[str, str], cond: str,
                        out: Path) -> None:
    """data[método] = {"artificial": {mean, lo, hi}, "real": {mean, lo, hi}} de la detección por medición."""
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    methods = list(names)
    groups = {"Daño artificial (sembrado)": [(data[m]["artificial"]["mean"], data[m]["artificial"]["lo"],
                                              data[m]["artificial"]["hi"]) for m in methods],
              "Daño real (ensayo de vida)": [(data[m]["real"]["mean"], data[m]["real"]["lo"], data[m]["real"]["hi"])
                                             for m in methods]}
    _bars(ax, groups, [names[m] for m in methods], {"Daño artificial (sembrado)": LIGHT,
                                                    "Daño real (ensayo de vida)": ACCENT})
    ax.set_ylabel("Mediciones con alarma\n(detección por medición, %)")
    ax.set_title(f"¿Detecta los daños? Paderborn, misma condición (escenario A)\n{cond_es(cond)} · alarma con "
                 "α = 5 % · barras: IC 95 % por rodamiento", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_ylim(0, 1.2)
    ax.set_yticks(np.linspace(0, 1, 6))
    _save(fig, out)


def s4_envelope_figure(env: tuple[Array, Array, tuple[float, float]], f_shaft: float, geom: Any, code: str,
                       cond: str, n: int, out: Path, f_max: float = 400.0) -> None:
    """Espectro de envolvente de una medición con f_eje estimada; marca BPFO 1–3× y los armónicos del eje."""
    from rotorscope.physics import defect_frequencies

    f, a, band = env
    sel = (f > 1) & (f <= f_max)
    fig, ax = plt.subplots(figsize=(8.5, 3.9))
    ax.plot(f[sel], a[sel], color=GREY, lw=0.7)
    _shaft_lines(ax, f_shaft, f_max)
    bpfo = defect_frequencies(geom, f_shaft)["BPFO"]
    for k in (1, 2, 3):
        ax.axvline(k * bpfo, color=BRAND, ls="--", lw=1.1, label="Huella de pista exterior (BPFO), 1–3×" if k == 1
                   else None)
        ax.text(k * bpfo, ax.get_ylim()[1] * 0.97, f" {k}×", color=BRAND, fontsize=8, va="top")
    ax.yaxis.set_major_formatter(COMMA)
    ax.set_xlabel(X_ENV)
    ax.set_ylabel(Y_ENV)
    ax.set_title(f"¿Qué pieza falla? Rodamiento {code} (Paderborn, daño real en pista exterior)\n{cond_es(cond)}, "
                 f"medición {n} · banda analizada {band[0]:.0f}–{band[1]:.0f} Hz\nEl eje gira {num(f_shaft, 2)} veces "
                 "por segundo (f_eje estimada del espectro)", fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    _save(fig, out)



def s5_timeline_figure(failing: list[dict[str, Any]], snaps: Any, alpha: float, test_es: dict[str, str],
                       fail_es: dict[str, str], out: Path) -> None:
    """IMS: para cada rodamiento que falla, score de Mahalanobis (mediana del snapshot) y p-valor del combinado de 3
    detectores por snapshot en el tiempo hasta el final del ensayo, con los eventos de alarma del combinado."""
    n = len(failing)
    fig, axes = plt.subplots(n, 2, figsize=(12, 2.7 * n + 1.2), squeeze=False)
    for i, b in enumerate(failing):
        sel = (snaps["test"] == b["test"]) & (snaps["bearing"] == b["bearing"])
        d_s = snaps[sel & (snaps["method"] == "rotorscope")]
        d_p = snaps[sel & (snaps["method"] == "combo3")]
        x_s, x_p = -d_s["hours_before_end"].to_numpy(), -d_p["hours_before_end"].to_numpy()
        ev = d_p["event"].to_numpy(dtype=bool)
        name = f"{test_es[b['test']]} · rodamiento {b['bearing']} ({fail_es[b['failed']]})"
        ax = axes[i, 0]
        ax.plot(x_s, d_s["median_score"].to_numpy(), color=GREY, lw=0.6)
        ax.set_yscale("log")
        ax.set_ylabel("Cuánto se aparta de la\nmáquina sana (score de\nMahalanobis, log)", fontsize=8)
        ax.set_title(name, fontsize=9, loc="left")
        ax = axes[i, 1]
        ax.plot(x_p, d_p["p"].to_numpy(), color=ACCENT, lw=0.6, label="p-valor de cada snapshot")
        ax.axhline(alpha, color=ALARM_RED, ls="--", lw=0.8, label=f"Límite de alarma (α = {_pct(alpha)})")
        ax.scatter(x_p[ev], np.full(ev.sum(), 1.6), marker="v", color=ALARM_RED, s=22, zorder=4,
                   label="Evento de alarma (≥ 3 de 5 snapshots)")
        ax.set_yscale("log")
        ax.set_ylim(top=2.5)
        ax.yaxis.set_major_formatter(PCT)
        ax.set_ylabel("Parecido a la máquina sana\n(p-valor conformal)", fontsize=8)
        ax.set_title(name, fontsize=9, loc="left")
        for a in axes[i]:
            a.axvline(0, color=GREY, lw=1.2, label="Final del ensayo" if a is ax else None)
            a.xaxis.set_major_formatter(COMMA)
            a.set_xlabel("Horas hasta el final del ensayo (h)", fontsize=8)
        if i == 0:
            ax.legend(frameon=True, framealpha=0.9, edgecolor="none", fontsize=7, loc="lower left")
    fig.suptitle("¿Avisa antes del fallo? IMS (NASA), 4 rodamientos que fallan al final de su ensayo\n"
                 "Línea base = primer 10 % de cada rodamiento (no se dibuja) · izquierda: score · derecha: Rotorscope "
                 "v5 (RMS + Mahalanobis + envolvente)\nPor debajo de la línea discontinua = snapshot en alarma · "
                 "triángulos = eventos de alarma · línea roja = final del ensayo", fontsize=10)
    _save(fig, out)


def s5_lead_time_figure(failing: list[dict[str, Any]], names: dict[str, str], methods: list[str],
                        test_es: dict[str, str], fail_es: dict[str, str], out: Path) -> None:
    """Antelación (horas entre el primer evento y el final del ensayo) por método y rodamiento que falla."""
    fig, ax = plt.subplots(figsize=(9, 4.4))
    w = 0.8 / len(methods)
    colors = NEUTRALS
    x = np.arange(len(failing))
    for j, m in enumerate(methods):
        v = [b["methods"][m]["lead_time_h"] for b in failing]
        ax.bar(x + (j - (len(methods) - 1) / 2) * w, v, w, color=colors[j % len(colors)], label=names[m])
    ax.set_xticks(x, [f"{test_es[b['test']]}\nrodamiento {b['bearing']}\n({fail_es[b['failed']]})" for b in failing],
                  fontsize=8)
    ax.yaxis.set_major_formatter(COMMA)
    ax.set_ylabel("Horas de aviso antes del final\n(antelación del primer evento, h)")
    ax.set_title("¿Con cuánta antelación avisa? IMS (NASA), rodamientos que fallan\nPrimer evento de alarma (≥ 3 de 5 "
                 "snapshots con p < 5 %) · sin barra = no avisa\nMás alto = avisa antes (un aviso muy temprano puede "
                 "ser falso: ver todos los eventos en report.md)", fontsize=10)
    ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
