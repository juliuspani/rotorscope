"""Figuras sueltas del README y la documentación (docs/assets/figures/), dentro de la hoja de ensayo.

Solo dibujan datos ya calculados en results/ (no reevalúan nada). Cada figura va en su hoja (marco, letra con la
chaveta, pregunta a la izquierda, línea de contexto y cajetín con logo: scripts/make_sheet.framed), en inglés (README
y documentación) y en español (README.es). Normas de CLAUDE.md: pregunta, contexto y "cómo leerla"; ejes "nombre claro
(técnico, %)"; leyenda en una línea sin caja fuera del área de datos. Las vistas B, C y D sueltas y la lámina A–D las
dibuja make_sheet.main().

- E · risk_coverage-{en,es}.png: riesgo-cobertura de la identificación con abstención (S2, Ottawa).
- F · s9_healthy_data-{en,es}.png: falsas alarmas frente a datos sanos de aprendizaje (S9).
- G · ims_run_to_failure-{en,es}.png: p-valor del combinado hasta el fallo, 4 rodamientos que fallan (S5).

Uso: uv run --group brand python scripts/make_figures.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import make_sheet  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from rotorscope import sheet  # noqa: E402
from rotorscope.stats import FalseAlarmCI, false_alarm_ci_v9  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
C = sheet.apply("dark")
plt.rcParams.update({"figure.dpi": 110})

TX: dict[str, dict[str, Any]] = {
    "en": {
        "dec": ".", "pct": "%",
        "rc_t": "Does saying “I don't know” reduce mistakes?",
        "rc_l": "Ottawa, main analysis ({u} bearings, {r} faulty recordings) · S2\n"
                "How to read it: lower = fewer mistakes; further right = answers more often",
        "rc_curve": "Asking for more or less evidence", "rc_rule": "Rotorscope's rule", "rc_always": "Always answer",
        "rc_x": "Faults where it dares to name the part (coverage, %)", "rc_y": "Wrong answers (risk, %)",
        "s9_t": "How much healthy data does a new machine need?",
        "s9_l": "First healthy data of each machine, 95% CI per machine (PROTOCOL_v9) · × = the detector cannot "
                "alarm with that much\n"
                "How to read it: near or below the line = keeps the promise; with < 10 machines there is no power to "
                "claim it",
        "s9_banks": {"Ottawa-I": "Ottawa (15 machines)", "Paderborn-C": "Paderborn (6 machines)",
                     "IMS": "IMS (8 machines)"},
        "s9_combo": "Combined (default)", "s9_rms": "RMS", "s9_cant": "Cannot alarm with so little data",
        "s9_prom": "The promise (α = 5%)", "s9_x": "Healthy data used to learn ({u})", "s": "seconds", "h": "hours",
        "s9_y": "Real false alarms on\nhealthy machines (FPR, %)",
        "ims_t": "Does it warn before the failure?",
        "ims_l": "IMS, 4 bearings that fail · combined detector, baseline = first 10% of each bearing · S5\n"
                 "How to read it: below the dashed line = alarm",
        "ims_cases": ["Test 1 · bearing 3 (inner race)", "Test 1 · bearing 4 (roller; first warning ambiguous)",
                      "Test 2 · bearing 1 (outer race)", "Test 3 · bearing 3 (outer race)"],
        "ims_warn": "Warning (≥ 3 of 5 below the limit)", "ims_limit": "Alarm limit (α = 5%)",
        "ims_x": "Hours before the end of the test", "ims_y": "Similarity to the healthy machine (conformal p-value)",
    },
    "es": {
        "dec": ",", "pct": " %",
        "rc_t": "¿Decir «no lo sé» reduce los errores?",
        "rc_l": "Ottawa, análisis principal ({u} rodamientos, {r} grabaciones con avería) · S2\n"
                "Cómo leerla: más abajo = menos errores; más a la derecha = contesta más veces",
        "rc_curve": "Exigiendo más o menos evidencia", "rc_rule": "Regla de Rotorscope",
        "rc_always": "Contestar siempre", "rc_x": "Averías en las que se atreve a decir la pieza (cobertura, %)",
        "rc_y": "Respuestas equivocadas (riesgo, %)",
        "s9_t": "¿Cuántos datos sanos necesita una máquina nueva?",
        "s9_l": "Primeros datos sanos de cada máquina, IC 95 % por máquina (PROTOCOL_v9) · × = el detector no puede "
                "dar alarma\n"
                "Cómo leerla: cerca o por debajo de la línea = cumple lo prometido; con < 10 máquinas no hay potencia "
                "para afirmarlo",
        "s9_banks": {"Ottawa-I": "Ottawa (15 máquinas)", "Paderborn-C": "Paderborn (6 máquinas)",
                     "IMS": "IMS (8 máquinas)"},
        "s9_combo": "Combinado (por defecto)", "s9_rms": "RMS", "s9_cant": "No puede alarmar con tan pocos datos",
        "s9_prom": "Lo prometido (α = 5 %)", "s9_x": "Datos sanos usados para aprender ({u})", "s": "segundos",
        "h": "horas", "s9_y": "Falsas alarmas reales en\nmáquinas sanas (FPR, %)",
        "ims_t": "¿Avisa antes del fallo?",
        "ims_l": "IMS, 4 rodamientos que fallan · detector combinado, línea base = primer 10 % de cada rodamiento "
                 "· S5\n"
                 "Cómo leerla: por debajo de la línea discontinua = alarma",
        "ims_cases": ["Ensayo 1 · rodamiento 3 (pista interior)",
                      "Ensayo 1 · rodamiento 4 (rodillo; primer aviso ambiguo)",
                      "Ensayo 2 · rodamiento 1 (pista exterior)", "Ensayo 3 · rodamiento 3 (pista exterior)"],
        "ims_warn": "Aviso (≥ 3 de 5 por debajo del límite)", "ims_limit": "Límite de alarma (α = 5 %)",
        "ims_x": "Horas que faltan para el final del ensayo",
        "ims_y": "Parecido a la máquina sana (p-valor conformal)",
    },
}


def load(step: str) -> dict[str, Any]:
    return json.loads((RES / step / "metrics.json").read_text(encoding="utf-8"))  # type: ignore[no-any-return]


def pct(lang: str, nd: int = 0) -> FuncFormatter:
    t = TX[lang]
    return FuncFormatter(lambda v, _p: f"{100 * v:.{nd}f}".replace(".", t["dec"]) + t["pct"])


def risk_coverage(lang: str) -> None:
    """E · Riesgo-cobertura de la identificación con abstención (S2, Ottawa, análisis principal)."""
    t, m = TX[lang], load("s2")["main"]
    sw = [s for s in m["risk_coverage"] if s["risk"] is not None and np.isfinite(s["risk"])]
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    sheet.data_axes(ax)
    ax.plot([s["coverage"] for s in sw], [s["risk"] for s in sw], color=C["ink2"], lw=1, marker=".", ms=3,
            label=t["rc_curve"])
    ax.plot([m["coverage"]["point"]], [1 - m["precision"]["point"]], "o", color=C["amber"], ms=9, label=t["rc_rule"])
    ax.plot([1.0], [1 - m["always_precision"]["point"]], "s", color=C["ink"], ms=8, mfc="none", label=t["rc_always"])
    ax.set_xlim(0, 1.05)
    ax.set_ylim(0, 1.05)
    ax.xaxis.set_major_formatter(pct(lang))
    ax.yaxis.set_major_formatter(pct(lang))
    ax.set_xlabel(t["rc_x"])
    ax.set_ylabel(t["rc_y"])
    sheet.legend_line(ax, 3)
    make_sheet.framed(fig, f"risk_coverage-{lang}", "E", t["rc_t"],
                      t["rc_l"].format(u=m["n_units"], r=m["n_recordings"]), lang, "2")


def ims(lang: str) -> None:
    """G · IMS hasta el fallo: p-valor del combinado por snapshot, 4 rodamientos que fallan (S5)."""
    t = TX[lang]
    d = pd.read_parquet(RES / "s5" / "per_snapshot.parquet")
    d = d[d.method == "combo3"]
    cases = [("1st_test", 3), ("1st_test", 4), ("2nd_test", 1), ("3rd_test", 3)]
    fig, axes = plt.subplots(4, 1, figsize=(9, 8.2), sharey=True)
    fig.subplots_adjust(top=0.9, bottom=0.07, left=0.12, right=0.98, hspace=0.55)
    for ax, (test, b), lab in zip(axes, cases, t["ims_cases"], strict=True):
        sheet.data_axes(ax)
        s = d[(d.test == test) & (d.bearing == b)].sort_values("hours_before_end")
        ax.plot(s.hours_before_end, s.p.clip(lower=1e-3), color=C["ink"], lw=0.5, alpha=0.85)
        ev = s[s.event]
        ax.plot(ev.hours_before_end, ev.p.clip(lower=1e-3), "x", color=C["red"], ms=4, mew=1.1, label=t["ims_warn"])
        ax.axhline(0.05, color=C["red"], ls=(0, (4, 3)), lw=0.9, label=t["ims_limit"])
        ax.set_yscale("log")
        sheet.data_axes(ax)
        ax.set_ylim(1e-3, 1.5)
        ax.invert_xaxis()
        ax.set_title(lab, fontsize=9.5, loc="left")
        ax.yaxis.set_major_formatter(FuncFormatter(
            lambda v, _p: f"{100 * v:.{1 if v < 0.01 else 0}f}".replace(".", t["dec"]) + t["pct"]))
    axes[0].legend(loc="lower left", bbox_to_anchor=(0.0, 1.35), ncol=2, frameon=False, fontsize=9)
    axes[-1].set_xlabel(t["ims_x"])
    fig.text(0.015, 0.47, t["ims_y"], rotation=90, va="center", fontsize=10)
    make_sheet.framed(fig, f"ims_run_to_failure-{lang}", "G", t["ims_t"], t["ims_l"], lang, "4")


def s9(lang: str) -> None:
    """F · Datos sanos necesarios (S9): FPR por decisión frente a datos de aprendizaje, combinado y RMS."""
    t, fa = TX[lang], load("s9")["false_alarms"]
    dec = pd.read_parquet(RES / "s9" / "per_decision.parquet")

    def v9(bank: str, det: str, g: float) -> FalseAlarmCI:  # IC de la regla vigente (PROTOCOL_v9), sin reevaluar
        d = dec[(dec.bank == bank) & (dec.detector == det) & (dec.grid == g) & (dec.item == "healthy")]
        u = d.groupby("unit").alarm
        return false_alarm_ci_v9(u.mean().astype(float).tolist(), u.size().tolist())

    banks = [("Ottawa-I", "s"), ("Paderborn-C", "s"), ("IMS", "h")]
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.4))
    fig.subplots_adjust(top=0.82, bottom=0.15, left=0.08, right=0.99, wspace=0.28)
    for ax, (bank, unit) in zip(axes, banks, strict=True):
        sheet.data_axes(ax)
        for det, col, name, dx in (("combo", C["ink"], t["s9_combo"], -0.02), ("rms", C["grey"], t["s9_rms"], 0.02)):
            pts = sorted((float(g), v) for g, v in fa[bank][det].items())
            ok = [(g, v) for g, v in pts if v["verdict"] != "no alcanzable"]
            if ok:
                g = np.array([p[0] for p in ok]) * (1 + dx)
                cis = [v9(bank, det, p[0]) for p in ok]
                y = np.array([c.point for c in cis])
                err = [y - np.array([c.lo for c in cis]), np.array([c.hi for c in cis]) - y]
                ax.errorbar(g, y, yerr=err, fmt="o-", color=col, capsize=3, ms=5, lw=1, label=name)
            nx = [p[0] for p in pts if p[1]["verdict"] == "no alcanzable"]
            ax.plot(np.array(nx) * (1 + dx), [-0.03] * len(nx), "x", color=col, ms=6, mew=1.5,
                    label=t["s9_cant"] if bank == "Ottawa-I" and det == "combo" else None)
        ax.axhline(0.05, color=C["ink2"], ls=(0, (4, 3)), lw=1, label=t["s9_prom"] if bank == "Ottawa-I" else None)
        ax.set_xscale("log")
        sheet.data_axes(ax)
        ax.set_ylim(-0.06, 1.0)
        ax.yaxis.set_major_formatter(pct(lang))
        ticks = sorted({float(g) for g in fa[bank]["combo"]})
        ax.set_xticks(ticks, [f"{v:g}" for v in ticks], fontsize=8)
        ax.set_title(t["s9_banks"][bank], fontsize=10, loc="left")
        ax.set_xlabel(t["s9_x"].format(u=t[unit]))
    axes[0].set_ylabel(t["s9_y"])
    handles, labels = [], []
    for ax in axes:
        for h, lb in zip(*ax.get_legend_handles_labels(), strict=True):
            if lb not in labels:
                handles.append(h)
                labels.append(lb)
    # leyenda en UNA línea, sin caja, encima de las tres gráficas (fuera del área de datos)
    fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(0.08, 0.9), ncol=len(labels), frameon=False,
               fontsize=9)
    make_sheet.framed(fig, f"s9_healthy_data-{lang}", "F", t["s9_t"], t["s9_l"], lang, "3")


def main() -> None:
    for lang in TX:
        risk_coverage(lang)
        s9(lang)
        ims(lang)


if __name__ == "__main__":
    main()
