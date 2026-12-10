"""Informe HTML autocontenido de un diagnóstico, para cualquier persona (inglés por defecto, español con lang="es").

Orden: recuadro en lenguaje sencillo (alarma, estado, validez) → figura "¿Hay alarma?" → solo con alarma, figura
"¿Qué pieza falla?" y su tabla de evidencia → detalles técnicos → caja fija "Hipótesis y límites".
Figuras con la norma de CLAUDE.md. Nunca habla de probabilidad de fallo: el p-valor conformal no lo es.
"""

from __future__ import annotations

import base64
import datetime as dt
import io
import math
from html import escape
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from rotorscope import sheet  # noqa: E402
from rotorscope.api import BENCHMARK_URL, DETECTORS, RECORDING_FACTOR, Diagnosis  # noqa: E402

# Estilo hoja de ensayo (rotorscope.sheet). Regla de color: ámbar = frecuencias de fallo; rojo = alarma; gris = "no lo
# sé". Cada gráfica se dibuja dos veces: oscura para la pantalla y en blanco y negro para imprimir.
RULE = "v9 · ef83d82"  # regla de veredicto vigente (PROTOCOL_v9) y su commit (DECISIONS.md; lo comprueba un test)
DEFECT_STYLES = {"outer": "--", "inner": "-.", "ball": ":", "cage": (0, (6, 2, 1, 2, 1, 2))}  # todas en ámbar
DEFECT_KEY = {"outer": "BPFO", "inner": "BPFI", "ball": "BSF", "cage": "FTF"}
LANGS = ("en", "es")

T: dict[str, dict[str, Any]] = {
    "en": {
        "title": "Rotorscope report", "date": "Date", "version": "Version", "detector": "Detector",
        "rule": "Verdict rule", "summary": "Summary", "alarm": "Alarm", "yes": "YES", "no": "NO",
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
            "envelope_range": "the 3rd harmonic of a defect frequency is above the 1000 Hz analysed (fast shaft)",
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
            "low_calibration": "Few calibration windows ({n}; {need} is the minimum to be able to alarm at all, "
                               "and below twice that): to raise an alarm, half of the windows must look less healthy "
                               "than almost the whole baseline. A longer healthy baseline makes the alarm more "
                               "sensitive.",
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
        "min_p": "With {n} calibration windows, the smallest p-value this baseline can give is {p} (= {f} × {k} / "
                 "({n} + 1)). The p-value can never go below it, so a p-value equal to {p} is the strongest signal "
                 "this "
                 "baseline can give, not a weak one. A longer healthy baseline lowers this floor.",
        "details": "Technical details",
        "d": {"detector": "Detector", "p": "Conformal p-value of the measurement", "alpha": "Alarm limit α",
              "ncal": "Calibration windows (minimum for this detector and α)", "fs": "Sampling rate",
              "meas": "Measurement (asset_id · speed · load · duration)",
              "base": "Baseline (asset_id · speed · load · fit windows)", "band": "Envelope band of the detector",
              "fshaft": "Shaft frequency estimated from the signal", "hash": "Baseline data (SHA-256)",
              "minp": "Smallest possible p-value with this baseline",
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
        "footer": "Generated by Rotorscope {v}. Open source; where each detector was tested: {url}",
    },
    "es": {
        "title": "Informe de Rotorscope", "date": "Fecha", "version": "Versión", "detector": "Detector",
        "rule": "Regla de veredicto", "summary": "Resumen", "alarm": "Alarma", "yes": "SÍ", "no": "NO",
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
            "envelope_range": "el 3.er armónico de una frecuencia de defecto pasa de los 1000 Hz analizados "
                              "(eje rápido)",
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
            "low_calibration": "Pocas ventanas de calibración ({n}; {need} es el mínimo para poder dar alarma, y "
                               "hay menos del doble): para dar alarma, la mitad de las ventanas tiene que parecer "
                               "menos sana que casi toda la línea base. Una "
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
        "min_p": "Con {n} ventanas de calibración, el p-valor más pequeño que puede dar esta línea base es {p} "
                 "(= {f} × {k} / ({n} + 1)). El p-valor nunca baja de ahí, así que un p-valor igual a {p} es la señal "
                 "más fuerte que puede dar esta línea base, no una débil. Una línea base sana más larga baja este "
                 "suelo.",
        "details": "Detalles técnicos",
        "d": {"detector": "Detector", "p": "p-valor conformal de la medición", "alpha": "Límite de alarma α",
              "ncal": "Ventanas de calibración (mínimo para este detector y α)", "fs": "Frecuencia de muestreo",
              "meas": "Medición (asset_id · velocidad · carga · duración)",
              "base": "Línea base (asset_id · velocidad · carga · ventanas de ajuste)",
              "band": "Banda de envolvente del detector", "fshaft": "Frecuencia del eje estimada de la señal",
              "hash": "Datos de la línea base (SHA-256)", "minp": "p-valor mínimo posible con esta línea base",
              "version": "Versión de Rotorscope"},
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
        "footer": "Generado por Rotorscope {v}. Código abierto; dónde se probó cada detector: {url}",
    },
}


def fmt(x: float, lang: str, nd: int = 1) -> str:
    s = f"{x:.{nd}f}"
    return s.replace(".", ",") if lang == "es" else s


def _score_cell(score: float | None, lang: str) -> str:
    """Score de evidencia o "—" si no hay (None, o NaN en un JSON antiguo): nunca "nan" (ISSUES 44)."""
    return "—" if score is None or not math.isfinite(score) else fmt(float(score), lang)


def pct(p: float, lang: str) -> str:
    """Porcentaje con 2 cifras significativas (coma decimal y espacio antes de % en español)."""
    v = f"{p * 100:.2g}" if p * 100 < 10 else f"{p * 100:.0f}"
    if "e" in v:
        v = f"{p * 100:.4f}".rstrip("0")
    return v.replace(".", ",") + " %" if lang == "es" else v + " %"


def _png(fig: Any) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _head(fig: Any, title: str, subtitle: str) -> None:
    """Pregunta (rotulación técnica) y subtítulo (monoespaciada) arriba a la izquierda de la gráfica."""
    fig.text(0.012, 0.965, title, fontsize=14, va="top")
    fig.text(0.012, 0.865, subtitle, fontsize=8.2, family=sheet.MONO, color=plt.rcParams["axes.edgecolor"],
             va="top", linespacing=1.4)


def _who(d: Diagnosis, lang: str) -> str:
    return str(d.measurement.get("asset_id") or T[lang]["who_default"])


def alarm_figure(d: Diagnosis, lang: str, theme: str = "dark") -> str:
    """"¿Hay alarma?": p-valor conformal por ventana (escala log, %) con el límite α y el p de la medición."""
    t = T[lang]
    p = np.asarray(d.window_p, dtype=np.float64)
    x = (np.arange(len(p)) + 0.5) * d.window_s
    with matplotlib.rc_context():
        c = sheet.apply(theme)
        fig = plt.figure(figsize=(8.4, 4.2), dpi=130)
        ax = fig.add_axes((0.11, 0.15, 0.86, 0.5))
        sheet.data_axes(ax)
        below = p < d.alpha
        if (~below).any():
            ax.plot(x[~below], p[~below], "o", ms=3, color=c["grey"],
                    label=t["l_win"].format(win=fmt(d.window_s, lang)))
        if below.any():
            ax.plot(x[below], p[below], "o", ms=3.5, color=c["red"],
                    label=t["l_win_low"].format(win=fmt(d.window_s, lang)))
        ax.axhline(d.alpha, color=c["red"], lw=1.0, label=t["l_alpha"].format(a=pct(d.alpha, lang)))
        ax.axhline(d.p_value, color=c["ink"], lw=1.0, ls=(0, (4, 3)),
                   label=t["l_rec"].format(p=pct(d.p_value, lang)))
        ax.set_yscale("log")
        sheet.data_axes(ax)
        lo = 10.0 ** np.floor(np.log10(min(float(np.min(p)), d.p_value, d.alpha)) - 1e-9)
        ax.set_ylim(lo, 1.25)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _pos=None: pct(v, lang)))
        ax.set_xlabel(t["x_t"])
        ax.set_ylabel(t["y_p"].replace(" (", "\n("))
        sheet.legend_line(ax, 4, 8.5)
        _head(fig, t["q_alarm"].format(who=_who(d, lang)), t["sub_alarm"].format(
            det=t["detectors"][d.detector], win=fmt(d.window_s, lang), ncal=d.baseline["n_cal"]))
        return _png(fig)


def component_figure(d: Diagnosis, lang: str, theme: str = "dark") -> str | None:
    """"¿Qué pieza falla?": espectro de la envolvente con las líneas de cada defecto (primera geometría)."""
    if d.envelope is None or not d.defect_frequencies or d.f_shaft is None:
        return None
    t = T[lang]
    f = np.asarray(d.envelope["freqs"], dtype=np.float64)
    a = np.asarray(d.envelope["amplitude"], dtype=np.float64)
    geom, freqs = next(iter(d.defect_frequencies.items()))
    xmax = min(float(f[-1]), 1.12 * 3 * max(freqs.values()))
    sel = (f >= 1.0) & (f <= xmax)
    with matplotlib.rc_context():
        c = sheet.apply(theme)
        fig = plt.figure(figsize=(8.4, 4.4), dpi=130)
        ax = fig.add_axes((0.11, 0.15, 0.86, 0.5))
        sheet.data_axes(ax)
        for k in range(1, int(xmax / d.f_shaft) + 1):
            ax.axvline(k * d.f_shaft, color=c["shaft"], lw=0.8, ls=(0, (1, 3)), zorder=0,
                       label=t["shaft"] if k == 1 else None)
        ax.plot(f[sel], a[sel], color=c["ink"], lw=0.6, zorder=2)
        for part, key in DEFECT_KEY.items():
            strong = d.defect == part
            for h in (1, 2, 3):
                if h * freqs[key] <= xmax:
                    ax.axvline(h * freqs[key], color=c["amber"], lw=1.6 if strong else 0.8, ls=DEFECT_STYLES[part],
                               alpha=0.95 if strong else 0.75, zorder=1,
                               label=f"{t['legend_parts'][part]} ({key})" if h == 1 else None)
        ax.set_xlim(0, xmax)
        ax.set_xlabel(t["x_env"])
        ax.set_ylabel(t["y_env"].replace(" (", "\n("))
        sheet.legend_line(ax, 5, 8.5)
        band = "–".join(fmt(b / 1000, lang) for b in d.envelope["band"])
        _head(fig, t["q_part"].format(who=_who(d, lang)), t["sub_part"].format(band=band, geom=geom))
        return _png(fig)


def _figure(d: Diagnosis, lang: str, alt: str, fn: Any) -> str | None:
    """Gráfica para pantalla (hoja oscura) y para imprimir (blanco y negro); el CSS enseña la que toca."""
    scr = fn(d, lang, "dark")
    if scr is None:
        return None
    prt = fn(d, lang, "print")
    return (f'<figure><img class="scr" alt="{escape(alt)}" src="data:image/png;base64,{scr}">'
            f'<img class="prt" alt="{escape(alt)}" src="data:image/png;base64,{prt}"></figure>')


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


# Hoja de ensayo: grafito plano en pantalla (en los dos temas: es un documento) y blanco y negro al imprimir.
# Esquinas vivas, líneas finas, rotulación técnica (osifont) para títulos y monoespaciada (IBM Plex Mono) para datos.
# Chaveta: la del logo (9 × 6 sobre Ø 60) a escala del recuadro de cada título de sección.
CSS = """
:root{--bg:#111418;--ink:#C9CED4;--muted:#9AA3AD;--line:#3A424C;--red:#E5484D;--amber:#F2A900;color-scheme:dark}
*{box-sizing:border-box;border-radius:0!important;box-shadow:none!important}
html,body{background:var(--bg);color:var(--ink);margin:0}
body{font:13.5px/1.55 "IBM Plex Mono",ui-monospace,Consolas,monospace}
main{max-width:920px;margin:20px auto;padding:20px 26px 18px;border:1px solid var(--ink)}
h1,h2,.box th,table.t th,.cajetin th,.big{font-family:"osifont","Segoe UI",sans-serif;font-weight:400;
letter-spacing:.03em}
.hd{display:flex;justify-content:space-between;align-items:flex-end;padding-bottom:10px;margin-bottom:18px;
border-bottom:1px solid var(--ink)}.hd .logo svg{height:30px;width:auto;display:block}
.hd .meta{text-align:right;color:var(--muted);font-size:12px;line-height:1.5}
h1{font-size:27px;margin:0 0 2px}.sub{color:var(--muted);margin:0 0 16px}
h2{font-size:19px;margin:26px 0 10px;display:flex;align-items:center;gap:10px}
h2::before{content:"";flex:none;width:20px;height:20px;border:1px solid var(--ink);
background:linear-gradient(var(--amber),var(--amber)) no-repeat right 2.8px top 0/3px 2px border-box}
.box{border:1px solid var(--ink);padding:0}.box.alarm{border-color:var(--red)}
.box table{width:100%;border-collapse:collapse}
.box th{width:130px;padding:9px 12px;color:var(--muted);font-size:15px;text-align:left;vertical-align:top;
border-right:1px solid var(--line)}.box td{padding:9px 12px}.box tr+tr{border-top:1px solid var(--line)}
.big{font-size:28px;letter-spacing:.08em}.yes{color:var(--red)}.no{color:var(--ink)}
.banner{border:1px solid var(--red);color:var(--ink);padding:8px 12px;margin:0 0 16px}
.note,.warn{color:var(--muted)}.warn{font-size:13px;margin:8px 0 0}.note{font-size:12.5px}
figure{margin:16px 0}figure img{width:100%;height:auto;border:1px solid var(--line);display:block}
figure img.prt,.logo.prt{display:none}
table.t{border-collapse:collapse;width:100%;font-size:13px}table.t th,table.t td{border:1px solid var(--line);
padding:5px 8px;text-align:left;vertical-align:top}table.t th{color:var(--muted)}
.limits{border:1px solid var(--line);padding:4px 18px}.limits li{margin:8px 0}
.cajetin{border-collapse:collapse;margin:18px 0 0 auto;font-size:12px}
.cajetin th,.cajetin td{border:1px solid var(--ink);padding:4px 9px;text-align:left;vertical-align:top}
.cajetin th{color:var(--muted);font-size:11px;text-transform:uppercase}
footer{color:var(--muted);font-size:12px;margin-top:18px}
.mono{font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:12.5px}
@media print{
:root{--bg:#fff;--ink:#000;--muted:#333;--line:#000;--red:#000;--amber:#B07800;color-scheme:light}
main{border:.5pt solid #000;margin:0;max-width:none}.yes{font-weight:700;text-decoration:underline}
figure img.scr,.logo.scr{display:none}figure img.prt,.logo.prt{display:block}figure{break-inside:avoid}
h2{break-after:avoid}
}
"""


def min_p_value(d: Diagnosis) -> float:
    """ISSUES 42: smallest p-value the measurement can have with this baseline and detector:
    RECORDING_FACTOR · k / (n_cal + 1), k = number of combined detectors (Bonferroni)."""
    return min(1.0, RECORDING_FACTOR * len(DETECTORS[d.detector]) / (int(d.baseline["n_cal"]) + 1))


def render_html(d: Diagnosis, lang: str = "en") -> str:
    """Informe HTML autocontenido (figuras embebidas en base64; sin recursos externos)."""
    if lang not in LANGS:
        raise ValueError(f"Language '{lang}' not supported: {', '.join(LANGS)}")
    t = T[lang]
    today = dt.date.today().isoformat()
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
        f"<style>{sheet.font_face_css()}{CSS}</style></head><body><main>",
        f'<header class="hd"><div><div class="logo scr">{sheet.logo_svg("dark")}</div>'
        f'<div class="logo prt">{sheet.logo_svg("print")}</div></div>'
        f'<div class="meta">{escape(_who(d, lang))}<br>{today}</div></header>',
        f"<h1>{escape(t['title'])}</h1><p class=\"sub\">{escape(_who(d, lang))}</p>",
    ]
    if "cross_machine" in d.warnings:
        parts.append(f'<div class="banner">⚠ {escape(t["banner"])}</div>')
    parts.append(f'<section class="box{" alarm" if d.alarm else ""}"><table>'
                 f'<tr><th>{escape(t["alarm"])}</th><td>{alarm_txt}</td></tr>'
                 f'<tr><th>{escape(t["state"])}</th><td>{escape(state)}</td></tr>'
                 f'<tr><th>{escape(t["validity"])}</th><td>{escape(validity)}{warn}</td></tr></table></section>')
    k = len(DETECTORS[d.detector])
    min_p_txt = t["min_p"].format(n=d.baseline["n_cal"], p=pct(min_p_value(d), lang), k=k,
                                  f=fmt(RECORDING_FACTOR, lang, 0))
    parts.append(f'<p class="note">{escape(min_p_txt)}</p>')
    parts.append(_figure(d, lang, t["q_alarm"].format(who=_who(d, lang)), alarm_figure) or "")
    if d.alarm:
        comp = _figure(d, lang, t["q_part"].format(who=_who(d, lang)), component_figure)
        if comp is not None:
            parts.append(comp)
        parts.append(f"<h2>{escape(t['evidence'])}</h2>")
        if d.evidence:
            for geom, ev in d.evidence.items():
                rows = "".join(
                    f"<tr><td>{escape(t['legend_parts'][part])}</td><td>"
                    f"{_score_cell(e['score'], lang)}</td><td>{e['n_usable']}</td></tr>"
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
            (td["alpha"], pct(d.alpha, lang)), (td["minp"], pct(min_p_value(d), lang)),
            (td["ncal"], f"{b['n_cal']} ({d.config['n_cal_required']})"),
            (td["fs"], f"{fmt(m['fs'], lang, 0)} Hz"), (td["meas"], meas), (td["base"], base),
            (td["band"], "–".join(fmt(x / 1000, lang) for x in b["band"]) + " kHz"), (td["fshaft"], fshaft),
            (td["hash"], b["data_sha256"][:16] + "…"), (td["version"], d.version)]
    parts.append(f"<h2>{escape(t['details'])}</h2><table class=\"t\">{''.join(_row(k, v) for k, v in detail)}</table>")
    items = "".join(f"<li>{escape(x)}</li>" for x in t["limit_items"])
    parts.append(f'<h2>{escape(t["limits"])}</h2><section class="limits"><ul>{items}</ul></section>')
    cells = [("asset_id", _who(d, lang)), (t["date"], today), (t["version"], f"Rotorscope {d.version}"),
             (t["detector"], d.detector), (t["rule"], RULE)]
    parts.append('<table class="cajetin"><tr>' + "".join(f"<th>{escape(k)}</th>" for k, _ in cells) + "</tr><tr>"
                 + "".join(f"<td>{escape(v)}</td>" for _, v in cells) + "</tr></table>")
    parts.append(f"<footer>{escape(t['footer'].format(v=d.version, url=BENCHMARK_URL))}</footer></main></body></html>")
    return "".join(parts)
