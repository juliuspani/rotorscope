"""Informe HTML autocontenido de un diagnóstico, para cualquier persona (inglés por defecto, español con lang="es").

Orden: recuadro en lenguaje sencillo (alarma, estado, validez) → figura "¿Hay alarma?" → solo con alarma, figura
"¿Qué pieza falla?" y su tabla de evidencia → detalles técnicos → caja fija "Hipótesis y límites".
Figuras con la norma de CLAUDE.md. Nunca habla de probabilidad de fallo: el p-valor conformal no lo es.
"""

from __future__ import annotations

import base64
import io
from html import escape
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from rotorscope import palette  # noqa: E402
from rotorscope.api import Diagnosis  # noqa: E402

# Paleta clara (rotorscope.palette). Regla de color: ámbar = frecuencias de fallo; rojo = alarma; gris = abstención.
_P = palette.LIGHT
BRAND, RED, INK, GREY, LINE = _P["brand_line"], _P["alarm"], _P["text"], _P["text2"], _P["line"]
DEFECT_STYLES = {"outer": "--", "inner": "-.", "ball": ":", "cage": (0, (6, 2, 1, 2, 1, 2))}  # todas en ámbar
DEFECT_KEY = {"outer": "BPFO", "inner": "BPFI", "ball": "BSF", "cage": "FTF"}
LANGS = ("en", "es")

T: dict[str, dict[str, Any]] = {
    "en": {
        "title": "Rotorscope report", "summary": "Summary", "alarm": "Alarm", "yes": "YES", "no": "NO",
        "state": "State", "validity": "Validity",
        "healthy": "Healthy (no alarm): the measurement cannot be told apart from the machine's healthy baseline "
                   "with α = {a}.",
        "fault": "Fault in the {part} (physical evidence in the envelope spectrum).",
        "unknown": "I don't know which part is failing: {why}.",
        "parts": {"outer": "outer race", "inner": "inner race", "ball": "ball", "cage": "cage"},
        "legend_parts": {"outer": "Outer race", "inner": "Inner race", "ball": "Ball", "cage": "Cage"},
        "verified": "Verified: same machine (asset_id) and same speed/load range as the baseline.",
        "unverifiable": "Validity not verifiable: {why}.",
        "not_validated": "Cross-machine mode: not validated. {why}.",
        "banner": "Warning — cross-machine mode: not validated. The baseline is from another machine or another "
                  "operating condition, so the alarm has no calibrated error rate here.",
        "issues": {
            "other_machine": "the baseline is from another machine (asset_id {b_asset} ≠ {m_asset})",
            "speed_outside": "the speed ({m_rpm} rpm) is outside the baseline range ± 5 % ({b_rpm} rpm)",
            "load_outside": "the load ({m_load}) is outside the baseline range ± 5 % ({b_load})",
            "asset_id_missing": "there is no asset_id in the baseline or in the measurement",
            "speed_missing": "there is no speed (rpm) in the baseline or in the measurement",
            "load_not_compared": "the load was not compared (unknown in the baseline or in the measurement)",
        },
        "reasons": {
            "rpm_missing": "the shaft speed is unknown (give --rpm)",
            "geometry_unverified": "the bearing dimensions are unknown or unverified (give --bearing)",
            "fs_insufficient": "the sampling rate is too low for this bearing's repetition rates",
            "clipping": "the signal is saturated (clipped)",
            "weak_evidence": "no part leaves a clear enough mark",
            "ambiguous": "two parts leave similar marks",
            "geometry_ambiguous": "the possible bearing models do not agree",
            "shaft_harmonic_overlap": "the parts' repetition rates coincide with the shaft rotation, so they cannot "
                                      "be told apart",
            "rpm_uncertain": "the speed is too uncertain to separate the parts' repetition rates",
        },
        "warnings": {
            "rpm_from_baseline": "The measurement has no speed: the baseline speed was used for the shaft-harmonic "
                                 "feature of the Mahalanobis detector.",
            "speed_estimate_at_edge": "The speed estimated from the signal fell at the edge of its ±5 % search "
                                      "window: the identification may be unreliable.",
            "rpm_nominal_experimental": "EXPERIMENTAL: speed estimated from the nominal — validated only on CWRU; "
                                        "on other rigs it often failed (see BENCHMARK §S7).",
            "speed_estimate_near_edge": "The speed estimated from the nominal fell in the outer 10 % of its ±5 % "
                                        "search window: the part is not identified (rpm_uncertain).",
            "rpm_from_nominal": "No measured speed: estimated speed {r} ± {sd} rpm, from the nominal {nom} rpm "
                                "(single-peak estimator within ±5 % of the nominal).",
            "single_detector": "Reduced detector ({det}): a single detector instead of the default combination. It "
                               "needs less healthy data (8 s were enough on Ottawa), but the evidence is limited: one "
                               "rig only, 0 false alarms out of 15 machines, which does not rule out up to 22 % "
                               "(see BENCHMARK §S9).",
            "low_calibration": "Few calibration windows ({n} for a minimum of {need}): to raise an alarm, half of "
                               "the windows must look less healthy than almost the whole baseline. A longer healthy "
                               "baseline makes the alarm more sensitive.",
        },
        "detectors": {"combo": "combined (RMS + Mahalanobis + envelope SK, PROTOCOL_v5)",
                      "rms": "RMS (vibration level)", "mahalanobis": "Mahalanobis (6 features)",
                      "env_sk": "envelope energy (band chosen by spectral kurtosis)"},
        "q_alarm": "Is there an alarm? {who}",
        "sub_alarm": "Detector: {det} · each dot = one {win} s window compared with the healthy baseline\n"
                     "({ncal} calibration windows) · below the red line = alarm",
        "y_p": "Similarity to the healthy machine (conformal p-value, %)",
        "x_t": "Time in the measurement (s)",
        "l_alpha": "Alarm limit (α = {a})", "l_rec": "Whole measurement (p = {p})", "l_win": "Windows of {win} s",
        "l_win_low": "Windows below the limit",
        "q_part": "Which part is failing? {who}",
        "sub_part": "Envelope spectrum of the whole measurement (band {band} kHz) · each part repeats at its own "
                    "rate:\nlook for peaks on its dashed lines (1×, 2×, 3×) · bearing: {geom}",
        "x_env": "Repetitions per second (envelope frequency, Hz)",
        "y_env": "Strength of the repetition (amplitude)", "shaft": "Shaft rotation",
        "who_default": "measurement",
        "evidence": "Evidence for each part", "ev_part": "Part",
        "ev_score": "Strength of its mark (evidence score, z)", "ev_lines": "Lines usable (of 3)",
        "ev_note": "The score is the mean height of the part's peaks over the local noise floor (robust z). It is "
                   "not a probability. A part is named only if its score ≥ {z} and beats the next one by ≥ {m}.",
        "no_ev": "No evidence computed: {why}.",
        "details": "Technical details",
        "d": {"detector": "Detector", "p": "Conformal p-value of the measurement", "alpha": "Alarm limit α",
              "ncal": "Calibration windows (minimum for this detector and α)", "fs": "Sampling rate",
              "meas": "Measurement (asset_id · speed · load · duration)",
              "base": "Baseline (asset_id · speed · load · fit windows)", "band": "Envelope band of the detector",
              "fshaft": "Shaft frequency estimated from the signal", "hash": "Baseline data (SHA-256)",
              "version": "Rotorscope version"},
        "unknown_v": "unknown", "est_rpm": "{r} ± {sd} rpm (estimated from the nominal {nom})",
        "limits": "Assumptions and limits",
        "limit_items": [
            "The alarm compares this measurement with the healthy baseline of the same machine. Its false-alarm rate "
            "is controlled only if the healthy windows of the baseline and of this measurement are interchangeable "
            "(exchangeable): same machine, same operating condition, same sensor and mounting.",
            "Guarantee: with α = 5 %, at most about 5 % of healthy windows fall below the alarm limit, on average "
            "over many windows (marginal, per window). It says nothing per machine, per hour or after a change of "
            "conditions. The whole-measurement p-value (2 × the window p-value at the middle rank) is conservative.",
            "A low p-value means “this does not look like the healthy baseline”. It is not the chance that the "
            "machine will fail and it does not measure severity. Scores are not chances either.",
            "The part is identified with physics (bearing defect frequencies in the envelope spectrum). It answers "
            "“I don't know” when the speed, the bearing geometry or the evidence are not good enough. Thresholds "
            "were set on CWRU; on Paderborn it answered in 6 % of cases (13 of 13 correct); on Ottawa it almost "
            "always abstains because the defect lines coincide with the shaft rotation.",
            "Validated only on laboratory test rigs (CWRU, Ottawa, Paderborn, IMS), not on industrial equipment.",
            "Using a baseline from another machine or condition is experimental: on Ottawa it was only compatible "
            "with the promise (1 of 15 healthy bearings with a false alarm, CI 0–32 %) and it failed on Paderborn.",
        ],
        "footer": "Generated by Rotorscope {v}. Open source; see BENCHMARK.md for where each detector was tested.",
    },
    "es": {
        "title": "Informe de Rotorscope", "summary": "Resumen", "alarm": "Alarma", "yes": "SÍ", "no": "NO",
        "state": "Estado", "validity": "Validez",
        "healthy": "Sano (sin alarma): la medición no se distingue de la línea base sana de la máquina con "
                   "α = {a}.",
        "fault": "Avería en {part} (evidencia física en el espectro de la envolvente).",
        "unknown": "No lo sé: {why}.",
        "parts": {"outer": "la pista exterior", "inner": "la pista interior", "ball": "una bola",
                  "cage": "la jaula"},
        "legend_parts": {"outer": "Pista exterior", "inner": "Pista interior", "ball": "Bola", "cage": "Jaula"},
        "verified": "Verificada: misma máquina (asset_id) y misma velocidad/carga que la línea base.",
        "unverifiable": "Validez no verificable: {why}.",
        "not_validated": "Modo entre máquinas: no validado. {why}.",
        "banner": "Aviso — modo entre máquinas: no validado. La línea base es de otra máquina o de otra condición "
                  "de funcionamiento; aquí la alarma no tiene una tasa de error calibrada.",
        "issues": {
            "other_machine": "la línea base es de otra máquina (asset_id {b_asset} ≠ {m_asset})",
            "speed_outside": "la velocidad ({m_rpm} rpm) está fuera del rango de la línea base ± 5 % ({b_rpm} rpm)",
            "load_outside": "la carga ({m_load}) está fuera del rango de la línea base ± 5 % ({b_load})",
            "asset_id_missing": "falta el asset_id en la línea base o en la medición",
            "speed_missing": "falta la velocidad (rpm) en la línea base o en la medición",
            "load_not_compared": "la carga no se ha comparado (no se conoce en la línea base o en la medición)",
        },
        "reasons": {
            "rpm_missing": "falta la velocidad de giro (indica --rpm)",
            "geometry_unverified": "no se conocen, o no están verificadas, las medidas del rodamiento (indica "
                                   "--bearing)",
            "fs_insufficient": "la grabación es demasiado lenta para las frecuencias de este rodamiento",
            "clipping": "la señal está saturada",
            "weak_evidence": "ninguna pieza deja una huella lo bastante clara",
            "ambiguous": "dos piezas dejan huellas parecidas",
            "geometry_ambiguous": "los modelos posibles de rodamiento no coinciden",
            "shaft_harmonic_overlap": "las frecuencias de las piezas coinciden con el giro del eje y no se pueden "
                                      "distinguir",
            "rpm_uncertain": "la velocidad es demasiado incierta para separar las frecuencias de las piezas",
        },
        "warnings": {
            "rpm_from_baseline": "La medición no trae velocidad: se usó la de la línea base para la feature de "
                                 "armónicos del eje del detector Mahalanobis.",
            "speed_estimate_at_edge": "La velocidad estimada de la señal cayó en el borde de su ventana de búsqueda "
                                      "(± 5 %): la identificación puede no ser fiable.",
            "rpm_nominal_experimental": "EXPERIMENTAL: velocidad estimada a partir de la nominal — validado solo "
                                        "en CWRU; en otros bancos falló con frecuencia (ver BENCHMARK §S7).",
            "speed_estimate_near_edge": "La velocidad estimada a partir de la nominal cayó en el 10 % exterior de "
                                        "su ventana de ±5 %: no se identifica la pieza (rpm_uncertain).",
            "rpm_from_nominal": "Sin velocidad medida: velocidad estimada {r} ± {sd} rpm, a partir de la nominal "
                                "{nom} rpm (estimador de un pico en ±5 % de la nominal).",
            "single_detector": "Detector reducido ({det}): un solo detector en lugar del combinado por defecto. "
                               "Necesita menos datos sanos (en Ottawa bastaron 8 s), pero la evidencia es limitada: un "
                               "solo banco, 0 falsas alarmas en 15 máquinas, que no descarta hasta un 22 % (ver "
                               "BENCHMARK §S9).",
            "low_calibration": "Pocas ventanas de calibración ({n} para un mínimo de {need}): para dar alarma, la "
                               "mitad de las ventanas tiene que parecer menos sana que casi toda la línea base. Una "
                               "línea base sana más larga hace la alarma más sensible.",
        },
        "detectors": {"combo": "combinado (RMS + Mahalanobis + envolvente SK, PROTOCOL_v5)",
                      "rms": "RMS (nivel de vibración)", "mahalanobis": "Mahalanobis (6 features)",
                      "env_sk": "energía de la envolvente (banda por curtosis espectral)"},
        "q_alarm": "¿Hay alarma? {who}",
        "sub_alarm": "Detector: {det} · cada punto = una ventana de {win} s comparada con la línea base sana\n"
                     "({ncal} ventanas de calibración) · por debajo de la línea roja = alarma",
        "y_p": "Parecido a la máquina sana (p-valor conformal, %)",
        "x_t": "Tiempo dentro de la medición (s)",
        "l_alpha": "Límite de alarma (α = {a})", "l_rec": "Medición completa (p = {p})",
        "l_win": "Ventanas de {win} s",
        "l_win_low": "Ventanas por debajo del límite",
        "q_part": "¿Qué pieza falla? {who}",
        "sub_part": "Espectro de la envolvente de toda la medición (banda {band} kHz) · cada pieza se repite a su "
                    "ritmo:\nbusca picos sobre sus líneas discontinuas (1×, 2×, 3×) · rodamiento: {geom}",
        "x_env": "Repeticiones por segundo (frecuencia de la envolvente, Hz)",
        "y_env": "Fuerza de la repetición (amplitud)", "shaft": "Giro del eje",
        "who_default": "medición",
        "evidence": "Evidencia de cada pieza", "ev_part": "Pieza",
        "ev_score": "Fuerza de su huella (score de evidencia, z)", "ev_lines": "Líneas utilizables (de 3)",
        "ev_note": "El score es la altura media de los picos de la pieza sobre el ruido de su entorno (z robusto). No "
                   "es una probabilidad. Solo se nombra una pieza si su score ≥ {z} y supera a la siguiente en ≥ {m}.",
        "no_ev": "Sin evidencia calculada: {why}.",
        "details": "Detalles técnicos",
        "d": {"detector": "Detector", "p": "p-valor conformal de la medición", "alpha": "Límite de alarma α",
              "ncal": "Ventanas de calibración (mínimo para este detector y α)", "fs": "Frecuencia de muestreo",
              "meas": "Medición (asset_id · velocidad · carga · duración)",
              "base": "Línea base (asset_id · velocidad · carga · ventanas de ajuste)",
              "band": "Banda de envolvente del detector", "fshaft": "Frecuencia del eje estimada de la señal",
              "hash": "Datos de la línea base (SHA-256)", "version": "Versión de Rotorscope"},
        "unknown_v": "desconocido", "est_rpm": "{r} ± {sd} rpm (estimada a partir de la nominal {nom})",
        "limits": "Hipótesis y límites",
        "limit_items": [
            "La alarma compara esta medición con la línea base sana de la misma máquina. Su tasa de falsas alarmas "
            "solo está controlada si las ventanas sanas de la línea base y las de esta medición son intercambiables: "
            "misma máquina, misma condición de funcionamiento, mismo sensor y montaje.",
            "Garantía: con α = 5 %, como mucho alrededor del 5 % de las ventanas sanas cae por debajo del límite de "
            "alarma, en promedio sobre muchas ventanas (marginal, por ventana). No dice nada por máquina, por hora ni "
            "tras un cambio de condiciones. El p-valor de la medición completa (2 × el p-valor de ventana de rango "
            "central) es conservador.",
            "Un p-valor bajo significa «esto no se parece a la línea base sana». No es la posibilidad de que la "
            "máquina se rompa ni mide la gravedad. Los scores tampoco lo son.",
            "La pieza se identifica con física (frecuencias de defecto del rodamiento en el espectro de la "
            "envolvente). Contesta «no lo sé» cuando la velocidad, las medidas del rodamiento o la evidencia no son "
            "suficientes. Los umbrales se fijaron con CWRU; en Paderborn contestó en el 6 % de los casos (13 de 13 "
            "bien); en Ottawa casi siempre se abstiene porque las líneas de defecto coinciden con el giro del eje.",
            "Validado solo en bancos de ensayo de laboratorio (CWRU, Ottawa, Paderborn, IMS), no en equipos "
            "industriales.",
            "Usar una línea base de otra máquina o condición es experimental: en Ottawa solo fue compatible con lo "
            "prometido (1 de 15 rodamientos sanos con falsa alarma, IC 0–32 %) y en Paderborn falló.",
        ],
        "footer": "Generado por Rotorscope {v}. Código abierto; en BENCHMARK.md consta dónde se probó cada detector.",
    },
}


def fmt(x: float, lang: str, nd: int = 1) -> str:
    s = f"{x:.{nd}f}"
    return s.replace(".", ",") if lang == "es" else s


def pct(p: float, lang: str) -> str:
    """Porcentaje con 2 cifras significativas (coma decimal y espacio antes de % en español)."""
    v = f"{p * 100:.2g}" if p * 100 < 10 else f"{p * 100:.0f}"
    if "e" in v:
        v = f"{p * 100:.4f}".rstrip("0")
    return v.replace(".", ",") + " %" if lang == "es" else v + " %"


def _png(fig: Any) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _who(d: Diagnosis, lang: str) -> str:
    return str(d.measurement.get("asset_id") or T[lang]["who_default"])


def alarm_figure(d: Diagnosis, lang: str) -> str:
    """"¿Hay alarma?": p-valor conformal por ventana (escala log, %) con el límite α y el p de la medición."""
    t = T[lang]
    p = np.asarray(d.window_p, dtype=np.float64)
    x = (np.arange(len(p)) + 0.5) * d.window_s
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    below = p < d.alpha
    if (~below).any():
        ax.scatter(x[~below], p[~below], s=10, color=GREY, alpha=0.75, label=t["l_win"].format(
            win=fmt(d.window_s, lang)))
    if below.any():
        ax.scatter(x[below], p[below], s=12, color=RED, alpha=0.85, label=t["l_win_low"].format(
            win=fmt(d.window_s, lang)))
    ax.axhline(d.alpha, color=RED, lw=1.4, label=t["l_alpha"].format(a=pct(d.alpha, lang)))
    ax.axhline(d.p_value, color=INK, lw=1.6, ls="--", label=t["l_rec"].format(p=pct(d.p_value, lang)))
    ax.set_yscale("log")
    lo = 10.0 ** np.floor(np.log10(min(float(np.min(p)), d.p_value, d.alpha)) - 1e-9)
    ax.set_ylim(lo, 1.25)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _pos=None: pct(v, lang)))
    ax.set_xlabel(t["x_t"])
    ax.set_ylabel(t["y_p"])
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title(t["q_alarm"].format(who=_who(d, lang)), loc="left", fontsize=13, fontweight="bold", pad=34)
    ax.text(0, 1.02, t["sub_alarm"].format(det=t["detectors"][d.detector], win=fmt(d.window_s, lang),
                                           ncal=d.baseline["n_cal"]),
            transform=ax.transAxes, fontsize=8.5, color=GREY, va="bottom")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=4, frameon=False, fontsize=8.5)
    return _png(fig)


def component_figure(d: Diagnosis, lang: str) -> str | None:
    """"¿Qué pieza falla?": espectro de la envolvente con las líneas de cada defecto (primera geometría)."""
    if d.envelope is None or not d.defect_frequencies or d.f_shaft is None:
        return None
    t = T[lang]
    f = np.asarray(d.envelope["freqs"], dtype=np.float64)
    a = np.asarray(d.envelope["amplitude"], dtype=np.float64)
    geom, freqs = next(iter(d.defect_frequencies.items()))
    xmax = min(float(f[-1]), 1.12 * 3 * max(freqs.values()))
    sel = (f >= 1.0) & (f <= xmax)
    fig, ax = plt.subplots(figsize=(8.4, 4.1))
    ax.plot(f[sel], a[sel], color=GREY, lw=0.7)
    for k in range(1, int(xmax / d.f_shaft) + 1):
        ax.axvline(k * d.f_shaft, color=LINE, lw=0.8, ls=":", label=t["shaft"] if k == 1 else None)
    for part, key in DEFECT_KEY.items():
        strong = d.defect == part
        for h in (1, 2, 3):
            if h * freqs[key] <= xmax:
                ax.axvline(h * freqs[key], color=BRAND, lw=2.0 if strong else 1.0, ls=DEFECT_STYLES[part],
                           alpha=0.95 if strong else 0.7,
                           label=f"{t['legend_parts'][part]} ({key})" if h == 1 else None)
    ax.set_xlim(0, xmax)
    ax.set_xlabel(t["x_env"])
    ax.set_ylabel(t["y_env"])
    ax.spines[["top", "right"]].set_visible(False)
    band = "–".join(fmt(b / 1000, lang) for b in d.envelope["band"])
    ax.set_title(t["q_part"].format(who=_who(d, lang)), loc="left", fontsize=13, fontweight="bold", pad=34)
    ax.text(0, 1.02, t["sub_part"].format(band=band, geom=geom), transform=ax.transAxes, fontsize=8.5, color=GREY,
            va="bottom")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=5, frameon=False, fontsize=8.5)
    return _png(fig)


def _range(v: list[float], lang: str) -> str:
    if not v:
        return str(T[lang]["unknown_v"])
    lo, hi = min(v), max(v)
    return fmt(lo, lang, 0) if lo == hi else f"{fmt(lo, lang, 0)}–{fmt(hi, lang, 0)}"


def _issues(d: Diagnosis, lang: str, keep: set[str] | None = None) -> str:
    t = T[lang]
    m, b = d.measurement, d.baseline
    vals = {"b_asset": b["asset_id"], "m_asset": m["asset_id"], "m_rpm": fmt(m["rpm"] or 0, lang, 0),
            "b_rpm": _range(b["rpm"], lang), "m_load": fmt(m["load"] or 0, lang, 0), "b_load": _range(b["load"], lang)}
    items = [i for i in d.validity_issues if keep is None or i in keep]
    text = "; ".join(t["issues"][i].format(**vals) for i in items)
    return text[:1].upper() + text[1:]


def _reasons(d: Diagnosis, lang: str) -> str:
    return "; ".join(T[lang]["reasons"].get(r, r) for r in d.abstain_reasons if r != "no_alarm")


def _row(k: str, v: str) -> str:
    return f"<tr><th>{escape(k)}</th><td>{escape(v)}</td></tr>"


CSS = """
:root{--accent:#5B6470;--red:#D13438;--ok:#111418;--warn:#111418;--ink:#111418;--muted:#5B6470;--line:#C9CFD6;
--bg:#FFFFFF;--soft:#F6F7F9}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:920px;margin:0 auto;padding:28px 16px 40px}
h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:30px 0 10px}.sub{color:var(--muted);margin:0 0 18px}
.box{border:1px solid var(--line);border-left:6px solid var(--accent);border-radius:8px;padding:6px 18px;
background:var(--soft)}.box.alarm{border-left-color:var(--red)}
.box table{width:100%;border-collapse:collapse}.box th{width:120px;text-align:left;vertical-align:top;
padding:10px 0;color:var(--muted);font-weight:600}.box td{padding:10px 0}.box tr+tr{border-top:1px solid var(--line)}
.big{font-size:24px;font-weight:800;letter-spacing:.5px}.yes{color:var(--red)}.no{color:var(--ok)}
.banner{border:1px solid var(--ink);background:var(--soft);color:var(--ink);border-radius:8px;padding:10px 14px;
margin:0 0 16px;font-weight:600}.note{color:var(--muted);font-size:13px}
.warn{color:var(--warn);font-size:13.5px;margin:8px 0 0}
figure{margin:18px 0}figure img{width:100%;height:auto;border:1px solid var(--line);border-radius:6px}
table.t{width:100%;border-collapse:collapse;font-size:14px}table.t th,table.t td{border-bottom:1px solid var(--line);
padding:6px 8px;text-align:left;vertical-align:top}table.t th{color:var(--muted);font-weight:600}
.limits{border:1px solid var(--line);border-radius:8px;padding:4px 18px;background:var(--soft)}
.limits li{margin:8px 0}footer{color:var(--muted);font-size:12.5px;margin-top:26px}
.mono{font-family:ui-monospace,Consolas,monospace;font-size:12.5px}
"""


def render_html(d: Diagnosis, lang: str = "en") -> str:
    """Informe HTML autocontenido (figuras embebidas en base64; sin recursos externos)."""
    if lang not in LANGS:
        raise ValueError(f"Idioma '{lang}' no soportado: {', '.join(LANGS)}")
    t = T[lang]
    alarm_txt = f'<span class="big {"yes" if d.alarm else "no"}">{t["yes"] if d.alarm else t["no"]}</span>'
    if d.state == "healthy":
        state = t["healthy"].format(a=pct(d.alpha, lang))
    elif d.state == "fault":
        state = t["fault"].format(part=t["parts"][d.defect])
    else:
        state = t["unknown"].format(why=_reasons(d, lang))
    if d.validity == "verified":
        validity = t["verified"]
        if "load_not_compared" in d.validity_issues:
            validity += " " + _issues(d, lang, {"load_not_compared"}) + "."
    else:
        validity = t[d.validity].format(why=_issues(d, lang))
    m0 = d.measurement
    wv = {"n": d.baseline["n_cal"], "need": d.config["n_cal_required"], "det": t["detectors"][d.detector],
          **{k: (fmt(m0[f], lang, 0) if m0.get(f) is not None else "—")
             for k, f in (("r", "rpm_estimated"), ("sd", "rpm_estimated_sigma"), ("nom", "rpm_nominal"))}}
    warn = "".join(f'<p class="warn">⚠ {escape(t["warnings"][w].format(**wv))}</p>' for w in d.warnings
                   if w in t["warnings"])
    parts = [
        f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(t["title"])}</title>'
        f"<style>{CSS}</style></head><body><main>",
        f"<h1>{escape(t['title'])}</h1><p class=\"sub\">{escape(_who(d, lang))}</p>",
    ]
    if "cross_machine" in d.warnings:
        parts.append(f'<div class="banner">⚠ {escape(t["banner"])}</div>')
    parts.append(f'<section class="box{" alarm" if d.alarm else ""}"><table>'
                 f'<tr><th>{escape(t["alarm"])}</th><td>{alarm_txt}</td></tr>'
                 f'<tr><th>{escape(t["state"])}</th><td>{escape(state)}</td></tr>'
                 f'<tr><th>{escape(t["validity"])}</th><td>{escape(validity)}{warn}</td></tr></table></section>')
    parts.append(f'<figure><img alt="{escape(t["q_alarm"].format(who=_who(d, lang)))}" '
                 f'src="data:image/png;base64,{alarm_figure(d, lang)}"></figure>')
    if d.alarm:
        comp = component_figure(d, lang)
        if comp is not None:
            parts.append(f'<figure><img alt="{escape(t["q_part"].format(who=_who(d, lang)))}" '
                         f'src="data:image/png;base64,{comp}"></figure>')
        parts.append(f"<h2>{escape(t['evidence'])}</h2>")
        if d.evidence:
            for geom, ev in d.evidence.items():
                rows = "".join(
                    f"<tr><td>{escape(t['legend_parts'][part])}</td><td>"
                    f"{'—' if e['score'] is None else fmt(float(e['score']), lang)}</td><td>{e['n_usable']}</td></tr>"
                    for part, e in ev.items())
                parts.append(f'<p class="note">{escape(geom)}</p><table class="t"><tr><th>{escape(t["ev_part"])}</th>'
                             f'<th>{escape(t["ev_score"])}</th><th>{escape(t["ev_lines"])}</th></tr>{rows}</table>')
            note = t["ev_note"].format(z=fmt(d.config["z_min"], lang, 0), m=fmt(d.config["m_min"], lang, 0))
            parts.append(f'<p class="note">{escape(note)}</p>')
        else:
            parts.append(f'<p class="note">{escape(t["no_ev"].format(why=_reasons(d, lang)))}</p>')
    m, b, td = d.measurement, d.baseline, t["d"]
    unk = t["unknown_v"]
    rpm_txt = (f"{fmt(m['rpm'], lang, 0)} rpm" if m["rpm"] else
               t["est_rpm"].format(**wv) if m.get("rpm_estimated") is not None else unk)
    meas = " · ".join([str(m["asset_id"] or unk), rpm_txt,
                       fmt(m["load"], lang, 0) if m["load"] is not None else unk, f"{fmt(m['seconds'], lang)} s"])
    base = " · ".join([str(b["asset_id"] or unk), f"{_range(b['rpm'], lang)} rpm" if b["rpm"] else unk,
                       _range(b["load"], lang), str(b["n_fit"])])
    fshaft = (f"{fmt(d.f_shaft, lang, 2)} Hz ± {fmt(d.sigma_f or 0, lang, 2)}" if d.f_shaft is not None else "—")
    detail = [(td["detector"], t["detectors"][d.detector]), (td["p"], pct(d.p_value, lang)),
            (td["alpha"], pct(d.alpha, lang)), (td["ncal"], f"{b['n_cal']} ({d.config['n_cal_required']})"),
            (td["fs"], f"{fmt(m['fs'], lang, 0)} Hz"), (td["meas"], meas), (td["base"], base),
            (td["band"], "–".join(fmt(x / 1000, lang) for x in b["band"]) + " kHz"), (td["fshaft"], fshaft),
            (td["hash"], b["data_sha256"][:16] + "…"), (td["version"], d.version)]
    parts.append(f"<h2>{escape(t['details'])}</h2><table class=\"t\">{''.join(_row(k, v) for k, v in detail)}</table>")
    items = "".join(f"<li>{escape(x)}</li>" for x in t["limit_items"])
    parts.append(f'<h2>{escape(t["limits"])}</h2><section class="limits"><ul>{items}</ul></section>')
    parts.append(f"<footer>{escape(t['footer'].format(v=d.version))}</footer></main></body></html>")
    return "".join(parts)
