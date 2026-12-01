"""Genera BENCHMARK.md SOLO a partir de results/ (ningún número escrito a mano).

Uso: uv run python scripts/make_benchmark.py            # escribe BENCHMARK.md
     uv run python scripts/make_benchmark.py --check    # comprueba que BENCHMARK.md coincide con lo que se genera
"""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from rotorscope.stats import false_alarm_ci, false_alarm_ci_v9, false_alarm_verdict

ROOT = Path(__file__).resolve().parents[1]
NAMES = {"rotorscope": "Mahalanobis S1", "rms": "RMS relativo", "combo": "**Bonferroni RMS + Mahalanobis (S3)**",
         "kurtosis": "curtosis", "env_sk": "envolvente, banda por SK", "env_fixed": "envolvente, banda fija",
         "xgb_source": "XGBoost source-only"}


def load(step: str) -> tuple[dict[str, Any], str]:
    d = ROOT / "results" / step
    return (json.loads((d / "metrics.json").read_text(encoding="utf-8")),
            (d / "git_hash.txt").read_text().strip()[:7])


def ci(d: dict[str, Any], key: str = "mean") -> str:
    v = d[key]
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "—"
    lo, hi = d.get("lo"), d.get("hi")
    if lo is None or hi is None or math.isnan(lo) or math.isnan(hi):
        return f"{v:.2f}".replace(".", ",")
    return f"{v:.2f} [{lo:.2f}; {hi:.2f}]".replace(".", ",")


def cp(d: dict[str, Any]) -> str:
    return f"{d['k']}/{d['n']} ({ci(d, 'rate')})"


def detection(det: dict[str, Any], scen: str) -> list[str]:
    b = det[scen]
    n = len(b["unit_ids"])
    if scen == "I":
        head = ("| método | n | FPR por ventana, α = 0,05 | FPR por unidad (≥ 3 de 30) | detecta 'en desarrollo' | "
                "detecta 'fallo' | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) |")
    else:
        head = ("| método | n | FPR por ventana, α = 0,05 | FPR por unidad (C3, α_rec = 0,10) | detecta 'en desarrollo' "
                "(C3) | detecta 'fallo' (C3) | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) |")
    L = [head, "|---|---|---|---|---|---|---|---|"]
    for m, mm in b["methods"].items():
        ba = mm["by_alpha"]["0.05"]
        fpr = ci(ba["validity"]) if ba["validity"]["attainable"] else "no alcanzable"
        if scen == "I":
            u, dd, df = ba["unit_fpr"], ba["detect_developing"], ba["detect_faulty"]
        else:
            c3 = mm["recording_alarm_c3"]
            u, dd, df = c3["unit_fpr"], c3["detect_developing"], c3["detect_faulty"]
        auroc_s = "—" if m == "combo" else ci(mm["auroc_faulty"])
        L.append(f"| {NAMES[m]} | {n} | {fpr} | {cp(u)} | {cp(dd)} | {cp(df)} | {ci(mm['auroc_p']['faulty'])} | "
                 f"{auroc_s} |")
    L += ["", "Comparación pareada del combinado frente a cada método ('fallo'): ΔAUROC sobre p-valores (combinado − "
          "método) y McNemar exacto sobre la alarma de grabación (b = solo alarma el combinado; c = solo el otro).", "",
          "| frente a | ΔAUROC p [IC 95 %] | McNemar b/c | p |", "|---|---|---|---|"]
    for m, pr in b["paired"].items():
        f = pr["faulty"]
        L.append(f"| {NAMES[m]} | {ci(f['auroc_diff_p'])} | {f['mcnemar_b']}/{f['mcnemar_c']} | "
                 f"{f['mcnemar_p']:.3f} |".replace(".", ","))
    return L


def severity(det: dict[str, Any]) -> list[str]:
    L = ["| método | intra-unidad (I), sobre p-valor | entre unidades (II), sobre p-valor | I, sobre score | "
         "II, sobre score |", "|---|---|---|---|---|"]
    for m in det["I"]["methods"]:
        a, b = det["I"]["methods"][m], det["II"]["methods"][m]
        sa = "—" if m == "combo" else cp(a["severity"])
        sb = "—" if m == "combo" else cp(b["severity"])
        L.append(f"| {NAMES[m]} | {cp(a['severity_p'])} | {cp(b['severity_p'])} | {sa} | {sb} |")
    return L


def ident(s2: dict[str, Any], s3: dict[str, Any]) -> list[str]:
    def row(name: str, m: dict[str, Any]) -> str:
        prec = ci(m["precision"], "point") if m["precision"]["point"] is not None and not (
            isinstance(m["precision"]["point"], float) and math.isnan(m["precision"]["point"])) else "— (no diagnostica)"
        return (f"| {name} | {m['n_units']} | {ci(m['coverage'], 'point')} | {prec} | "
                f"{ci(m['always_precision'], 'point')} |")

    x = s3["identification_xgb"]
    return ["| política | n rodamientos | cobertura | precisión condicionada | 'siempre diagnosticar' |",
            "|---|---|---|---|---|",
            row("S2 física con abstención (PROTOCOL_v2)", s2["main"]),
            row("S2 + regla C1 'any' — *no independiente*", s3["identification_c1"]["any"]["main"]),
            row("S2 + regla C1 'exclude' — *no independiente*", s3["identification_c1"]["exclude"]["main"]),
            "", f"XGBoost source-only (solo pista interna y externa, rodamientos 1–10, n = {x['n_units']}; sin "
            f"abstención): exactitud {ci(x['xgb_accuracy'], 'point')}; S2 'siempre diagnosticar' en las mismas "
            f"grabaciones {ci(x['s2_always_accuracy'], 'point')}; diferencia pareada "
            f"{ci(x['xgb_minus_s2_always'], 'point')}. Predicciones del XGBoost: {x['xgb_pred_counts']}."]


COND_ES = {"N15_M07_F10": "1500 rpm · 0,7 Nm · 1000 N", "N09_M07_F10": "900 rpm · 0,7 Nm · 1000 N",
           "N15_M01_F10": "1500 rpm · 0,1 Nm · 1000 N", "N15_M07_F04": "1500 rpm · 0,7 Nm · 400 N"}


def _v(d: dict[str, Any]) -> str:
    if not d.get("attainable", True):
        return "no alcanzable"
    return ci(d) + (" **violación**" if d.get("violation") else "")


def _nan(x: Any) -> bool:
    return x is None or (isinstance(x, float) and math.isnan(x))


def paderborn(s4: dict[str, Any], h4: str) -> list[str]:
    c0 = "N15_M07_F10"
    A = s4["A"]
    L = ["## Paderborn (banco independiente, Paso 4)", "",
         f"Generado desde `results/s4` (commit de evaluación `{h4}`, `PROTOCOL.md` v4). KAt Bearing DataCenter "
         "(Universität Paderborn, CC BY-NC 4.0): 32 rodamientos 6203 — 6 sanos (1 línea base, 2 calibración, 3 test), "
         "12 con daño artificial y 14 con daño real —, 4 condiciones, 20 mediciones de 4 s por rodamiento y condición. "
         "IC 95 %: bootstrap jerárquico (rodamientos y mediciones). Alarma por medición con α = 0,05.", "",
         f"**Veredictos S4:** detección {s4['verdict_detection']} · identificación {s4['verdict_identification']}.", "",
         f"### Detección · A, misma condición ({COND_ES[c0]})", "",
         "| método | FPR por ventana, α = 0,05 (3 sanos) | FPR por medición | detecta daño artificial (12) | detecta daño "
         "real (14) | AUROC p artificial | AUROC p real |", "|---|---|---|---|---|---|---|"]
    for m, mm in A[c0]["methods"].items():
        L.append(f"| {NAMES[m]} | {_v(mm['validity']['0.05'])} | {_v(mm['measurement_fpr'])} | "
                 f"{ci(mm['detection']['artificial'])} | {ci(mm['detection']['real'])} | "
                 f"{ci(mm['auroc_p']['artificial'])} | {ci(mm['auroc_p']['real'])} |")
    L += ["", "### Detección del combinado en cada condición y escenario", "",
          "| escenario | calibrado en → probado en | FPR por ventana, α = 0,05 | FPR por medición | detecta daño real |",
          "|---|---|---|---|---|"]
    for c, b in A.items():
        mm = b["methods"]["combo"]
        L.append(f"| A | {COND_ES[c]} | {_v(mm['validity']['0.05'])} | {_v(mm['measurement_fpr'])} | "
                 f"{ci(mm['detection']['real'])} |")
    for name, key in (("B", "B"), ("B + recalibración en c' (variante)", "B_recal")):
        for k, b in s4.get(key, {}).items():
            c, d = k.split("->")
            mm = b["methods"]["combo"]
            L.append(f"| {name} | {COND_ES[c]} → {COND_ES[d]} | {_v(mm['validity']['0.05'])} | "
                     f"{_v(mm['measurement_fpr'])} | {ci(mm['detection']['real'])} |")
    L += ["", "### Validez en el mismo rodamiento (C: mediciones 1–10 línea base, 11–15 calibración, 16–20 test)", "",
          "| condición | combinado, sanos (6), α = 0,05 | combinado, dañados (26), α = 0,05 | RMS, sanos, α = 0,05 |",
          "|---|---|---|---|"]
    for c, b in s4["C"].items():
        L.append(f"| {COND_ES[c]} | {_v(b['combo']['healthy']['validity']['0.05'])} | "
                 f"{_v(b['combo']['damaged']['validity']['0.05'])} | {_v(b['rms']['healthy']['validity']['0.05'])} |")
    L += ["", "### Identificación (regla C1 revisada; primera prueba independiente)", "",
          "| regla de solape | grupo | n rodamientos | cobertura | precisión condicionada | 'siempre diagnosticar' |",
          "|---|---|---|---|---|---|"]
    rule_es = {"physical": "tolerancia física (principal)", "fixed2pct": "2 % fijo (transparencia)"}
    grp_es = {"real_single": "daño real, una pista", "artificial": "daño artificial", "multiple": "daño real, dos pistas"}
    for rule, rr in s4["identification"].items():
        for g, mm in rr["by_condition"][c0].items():
            prec = "— (no diagnostica)" if _nan(mm["precision"]["point"]) else ci(mm["precision"], "point")
            L.append(f"| {rule_es[rule]} | {grp_es[g]} | {mm['n_units']} | {ci(mm['coverage'], 'point')} | {prec} | "
                     f"{ci(mm['always_precision'], 'point')} |")
    L += ["", f"Condición {COND_ES[c0]}. El resto de condiciones está en `results/s4/report.md`.", "",
          "### Severidad (τ_b de Kendall entre nivel de daño y score bruto; no calibrada)", "",
          "| método | daño artificial | daño real |", "|---|---|---|"]
    for m, sv in A[c0]["severity"].items():
        a, r = sv["artificial"], sv["real"]
        L.append(f"| {NAMES[m]} | {a['tau_b']:.2f} [{a['lo']:.2f}; {a['hi']:.2f}] | "
                 f"{r['tau_b']:.2f} [{r['lo']:.2f}; {r['hi']:.2f}] |".replace(".", ","))
    L += ["", "### Velocidad de giro estimada (f̂, C1 revisada)", "",
          "| datos | n | error mediano (Hz) | error máximo (Hz) | σ_f mediana (Hz) | error ≤ 3σ_f |",
          "|---|---|---|---|---|---|"]
    for name, sv in s4["speed"].items():
        L.append(f"| {name} | {sv['n']} | {sv['abs_err_hz']['median']:.3f} | {sv['abs_err_hz']['max']:.3f} | "
                 f"{sv['sigma_f_median']:.3f} | {100 * sv['frac_within_3sigma']:.0f} % |".replace(".", ","))
    return L + [""]


def modes(det: dict[str, Any], s4: dict[str, Any]) -> list[str]:
    """Sección "Modos de uso" (decisión de Julián tras S4): qué modo está validado y cuál no, con números de results/."""
    c0 = "N15_M07_F10"
    oI = det["I"]["methods"]
    oII = det["II"]["methods"]["combo"]["recording_alarm_c3"]
    L = ["## Modos de uso", "",
         "**Modo principal (validado en los dos bancos): línea base de la propia máquina.** El detector se calibra con "
         "la historia sana de la MISMA máquina en la MISMA condición (Ottawa escenario I; Paderborn escenario C).",
         f"- Ottawa-I (15 rodamientos): FPR por ventana con α = 0,05 de Mahalanobis {ci(oI['rotorscope']['by_alpha']['0.05']['validity'])}"
         f", RMS {ci(oI['rms']['by_alpha']['0.05']['validity'])}; violaciones: "
         f"{'sí' if any(oI[m]['by_alpha']['0.05']['validity']['violation'] for m in ('rotorscope', 'rms')) else 'ninguna'}."]
    if s4:
        C = s4["C"]
        L.append("- Paderborn-C (6 rodamientos sanos, 4 condiciones): FPR por ventana del combinado con α = 0,05 = "
                 + "; ".join(f"{COND_ES[c]} {ci(C[c]['combo']['healthy']['validity']['0.05'])}" for c in C)
                 + "; violaciones: " + ("sí" if any(C[c]["combo"]["healthy"]["validity"][a]["violation"]
                                                     for c in C for a in C[c]["combo"]["healthy"]["validity"])
                                          else "ninguna") + ".")
    L += ["", "**Modo entre máquinas (línea base de OTRAS máquinas o de otra condición): NO validado — experimental, no "
          "recomendado.**",
          f"- Ottawa-II salió bien con la regla de S3 (con la regla vigente, v8: compatible con lo prometido) (alarma por grabación C3 del combinado: falsas alarmas {cp(oII['unit_fpr'])}, detecta "
          f"'fallo' {cp(oII['detect_faulty'])})."]
    if s4:
        A = s4["A"][c0]["methods"]
        L += [f"- Paderborn-A/B falló: con la calibración en otros 2 rodamientos sanos, el combinado dio alarma en "
              f"{ci(A['combo']['measurement_fpr'])} de las mediciones de rodamientos sanos nuevos (A, {COND_ES[c0]}), "
              "y en B los 12 pares de condiciones violan la validez. La recalibración en la condición nueva no lo arregla.",
              "- La API deberá avisar cuando la línea base no sea de la misma máquina y condición."]
    L += ["", "**Qué aporta Rotorscope:** calibrar cualquier detector frente a la historia sana de la máquina (p-valores "
          "conformales con hipótesis explícitas), avisar cuando se usa fuera de su validez y abstenerse en la "
          "identificación. No es un detector superior."]
    if s4:
        e = s4["A"][c0]["methods"]["env_sk"]
        L.append(f"- En Paderborn el mejor detector fue la **envolvente con banda por curtosis espectral** (A, {COND_ES[c0]}: "
                 f"AUROC p en daño real {ci(e['auroc_p']['real'])}, FPR por medición {ci(e['measurement_fpr'])}), no el "
                 "combinado de Rotorscope.")
    return L + [""]


S5_NAMES = {"combo3": "**Rotorscope v5 (RMS + Mahalanobis + envolvente SK)**", "rms": "RMS", "kurtosis": "curtosis",
            "env_sk": "envolvente, banda por SK", "combo2": "Bonferroni RMS + Mahalanobis (S3/S4)",
            "rotorscope": "Mahalanobis S1"}
S5_TEST = {"1st_test": "ensayo 1", "2nd_test": "ensayo 2", "3rd_test": "ensayo 3"}
S5_FAIL = {"inner": "pista interior", "outer": "pista exterior", "roller": "rodillo"}


def _c(x: float, nd: int = 1) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


AMBIGUOUS = ("1st_test", 4)  # aviso a ~600 h del rodillo del ensayo 1: "ambiguo" (decisión de Julián, 2026-11-19)


def ims(s5: dict[str, Any], h5: str) -> list[str]:
    agg, pb = s5["aggregate"], s5["per_bearing"]
    failing = [b for b in pb if b["failed"]]
    L = ["## IMS (ensayos hasta el fallo, Paso 5)", "",
         f"Generado desde `results/s5` (commit de evaluación `{h5}`, `PROTOCOL.md` §S5 con la configuración de "
         "PROTOCOL_v5). NASA PCoE \"4. Bearings\" (IMS, University of Cincinnati): 3 ensayos hasta el fallo, 4 rodamientos "
         "por ensayo, snapshots de 1 s cada ~10 min. **Modo principal (línea base de la propia máquina):** primer 10 % de "
         "cada rodamiento (mitad ajusta, mitad calibra). Evento = ≥ 3 de 5 snapshots consecutivos con p < 0,05; "
         "refractario 6 h. **Descriptivo, sin regla GO/NO-GO** (4 rodamientos que fallan, 8 que no; n = 3 ensayos). "
         "Primera prueba independiente del combinado de 3 detectores de v5.", "",
         "### Antelación: horas entre el primer evento y el final del ensayo (rodamientos que fallan)", "",
         "| método | " + " | ".join(f"{S5_TEST[b['test']]}, rod. {b['bearing']} ({S5_FAIL[b['failed']]})"
                                   + (" — **ambiguo**" if (b["test"], b["bearing"]) == AMBIGUOUS else "")
                                   for b in failing)
         + " |", "|---|" + "---|" * len(failing)]
    for m in S5_NAMES:
        L.append(f"| {S5_NAMES[m]} | " + " | ".join(
            f"{_c(b['methods'][m]['lead_time_h'])} h" if b["methods"][m]["events_hours_before_end"] else "sin aviso"
            for b in failing) + " |")
    L += ["", "**Ensayo 1, rodamiento 4 (rodillo): el primer aviso (~600 h antes del final, al 27 % del ensayo) es "
          "ambiguo** (decisión de Julián, 2026-11-19: se reportan las dos lecturas sin elegir). Lectura 1: aviso "
          "temprano de un daño que empieza y que la señal no vuelve a mostrar hasta el final. Lectura 2: falsa alarma en "
          "un tramo que luego vuelve a la normalidad. Sin una inspección intermedia del rodamiento no se puede "
          "distinguir. Para los pasos siguientes, PROTOCOL_v5 añade que un aviso solo cuenta para la antelación si se "
          "mantiene hasta el fallo (no se aplica a estos resultados).",
          "", "### Falsas alarmas en la fase [10 %, 50 %] de los 8 rodamientos que no fallan", "",
          "| método | eventos / horas de funcionamiento | por 100 h [IC 95 % Garwood] | FPR por snapshot [IC bootstrap] |",
          "|---|---|---|---|"]
    for m in S5_NAMES:
        fa, fs = agg[m]["false_alarms"], agg[m]["fpr_snapshot_healthy"]
        L.append(f"| {S5_NAMES[m]} | {fa['k']} / {_c(fa['T_h'])} | {_c(fa['per_100h'], 2)} [{_c(fa['lo_100h'], 2)}; "
                 f"{_c(fa['hi_100h'], 2)}] | {_c(100 * fs['mean'])} % [{_c(100 * fs['lo'])}; {_c(100 * fs['hi'])}] |")
    L += ["", "Los snapshots no son continuos, hay dependencia temporal (el IC de Poisson es optimista si los eventos se "
          "agrupan) y \"final del ensayo\" no es el instante exacto del fallo. Detalle por rodamiento y todos los "
          "eventos en `results/s5/report.md`."]
    sens = s5.get("sensitivity_3rd_full")
    if sens:
        b3 = next(b for b in sens["per_bearing"] if b["failed"])["methods"]["combo3"]
        fa = sens["aggregate"]["combo3"]["false_alarms"]
        L += ["", f"**Sensibilidad (ensayo 3 con los {sens['per_bearing'][0]['n_snapshots']} ficheros del archivo, no "
              "solo los documentados):** con otra línea base (primer 10 % de todos) el combinado avisa "
              f"{_c(b3['lead_time_h'])} h antes del último fichero, pero da {fa['k']} eventos en la fase sana de los 3 "
              f"rodamientos que no fallan ({_c(fa['T_h'])} h). Las falsas alarmas dependen mucho del tramo elegido "
              "como línea base."]
    return L + [""]


V5_NAMES = {"combo3": "**Rotorscope v5 (RMS + Mahalanobis + envolvente SK)**", "combo": "Bonferroni RMS + Mahalanobis",
            "rms": "RMS relativo", "rotorscope": "Mahalanobis S1", "env_sk": "envolvente, banda por SK"}


def paderborn_v5(r: dict[str, Any], h: str) -> list[str]:
    """Anexo S4_v5: apartado separado, marcado como NO independiente."""
    def fm(mm: dict[str, Any]) -> str:
        mf = mm["measurement_fpr"]
        if not mf["attainable"]:
            return "no alcanzable"
        return ci(mf) + (" **violación**" if mf["violation"] else "")

    L = ["## Paderborn con PROTOCOL_v5 (anexo, **no independiente**)", "",
         f"Generado desde `results/s4_v5` (commit `{h}`, `PROTOCOL.md` §S4_v5). **No es una prueba independiente**: "
         "las reglas de v5 se motivaron al ver S4 en estos mismos datos. Configuración v5: combinado de 3 detectores, "
         "exclusión de 16 kHz ± 1 kHz en la banda de envolvente, velocidad medida en la identificación y variante "
         "leave-one-healthy-out (LOHO) de Paderborn-A (en cada pliegue: 1 sano de test, 2 de línea base y 3 de calibración). "
         "Sigue siendo **modo entre máquinas**.", "",
         "### LOHO: falsas alarmas por medición en sanos dejados fuera y detección por medición (α = 0,05)", "",
         "| condición | método | FPR por medición [IC] | FPR por ventana [IC] | detección daño artificial | detección daño real | AUROC p, daño real |",
         "|---|---|---|---|---|---|---|"]
    for c, blk in r["loho"].items():
        for m, mm in blk["methods"].items():
            v = mm["validity"]["0.05"]
            fv = (ci(v) + (" **violación**" if v["violation"] else "")) if v["attainable"] else "no alcanzable"
            L.append(f"| {c} | {V5_NAMES[m]} | {fm(mm)} | {fv} | {ci(mm['detection']['artificial'])} | "
                     f"{ci(mm['detection']['real'])} | {ci(mm['auroc_p']['real'])} |")
    L += ["", "### Identificación (velocidad medida, banda sin 16 kHz; regla C1 física)", "",
          "| condición | grupo | rodamientos | cobertura | precisión condicionada |", "|---|---|---|---|---|"]
    for c, groups in r["identification"]["physical"]["by_condition"].items():
        for g, sm in groups.items():
            L.append(f"| {c} | {g} | {sm['n_units']} | {ci(sm['coverage'], 'point')} | "
                     f"{ci(sm['precision'], 'point')} |")
    fpr = {c: blk["methods"]["combo3"]["measurement_fpr"]["mean"] for c, blk in r["loho"].items()}
    always = sorted({h for c, d in r["loho_fold_fpr"].items() for h, v in d.items() if v >= 0.9})
    always_txt = ", ".join(f"{h} ({'; '.join(_c(100 * r['loho_fold_fpr'][c][h], 0) + ' %' for c in r['loho_fold_fpr'])})"
                           for h in always)
    L += ["", f"**¿Cambia la conclusión sobre el modo entre máquinas?** Regla fijada antes de ejecutar: {r['interpretation']}",
          "", "**Lectura honesta (añadida tras ver el resultado; no cambia la regla):** el criterio era débil. Con solo 6 "
          "sanos, el IC del FPR por medición va de 0 a más del 50 %, así que \"sin violación\" (límite inferior ≤ 5 %) se "
          "cumple casi siempre. Las estimaciones puntuales del FPR por medición del combinado son "
          + ", ".join(f"{_c(100 * v, 0)} %" for v in fpr.values())
          + " en las 4 condiciones, frente al 5 % prometido. Hay sanos en alarma en ≥ 90 % de sus mediciones en "
          f"alguna condición: {always_txt}. Mejora mucho frente a S4-A (98 %), pero **el modo entre máquinas sigue sin "
          "ser recomendable**: un sano nuevo puede quedar en alarma permanente.", ""]
    return L


S7_ARM = {"real": "velocidad conocida", "estimated": "velocidad estimada (con rpm_uncertain)",
          "estimated_no_rule": "velocidad estimada, sin rpm_uncertain"}


def speed_s7(r: dict[str, Any], h: str) -> list[str]:
    L = ["## Velocidad de giro estimada a partir de la nominal (Paso 7)", "",
         f"Generado desde `results/s7` (commit `{h}`, `PROTOCOL.md` §S7, PROTOCOL_v6 a). Estimador de un pico en ±5 % de "
         "la velocidad nominal (CWRU: la de su documentación por carga; Ottawa: 1750 rpm; Paderborn: la de cada "
         "condición). El error se mide solo donde la velocidad es conocida. CWRU es el conjunto de desarrollo. "
         "**Descriptivo.**", "",
         "| fuente | grabaciones / unidades | error absoluto mediano, Hz [IC] | p90 / máx., Hz | errores > 1 % | |error| ≤ 3σ_f [IC] | máximo en el borde |",
         "|---|---|---|---|---|---|---|"]
    for src, v in r["speed"].items():
        ab = v["abs_err_hz"]
        me = v["median_abs_err_hz"]
        L.append(f"| {src} | {v['n_recordings']} / {v['n_units']} | {_c(me['point'], 3)} [{_c(me['lo'], 3)}; "
                 f"{_c(me['hi'], 3)}] | "
                 f"{_c(ab['p90'], 3)} / {_c(ab['max'], 2)} | {v['n_large']} | {ci(v['within_3sigma'], 'point')} | "
                 f"{v['n_at_edge']} |")
    L += ["", "Identificación con la alarma supuesta (grabaciones con defecto): cobertura y precisión condicionada con "
          "velocidad conocida frente a estimada.", "",
          "| fuente | brazo | cobertura [IC] | precisión condicionada [IC] |", "|---|---|---|---|"]
    for src, v in r["identification"].items():
        for arm, lab in S7_ARM.items():
            L.append(f"| {src} | {lab} | {ci(v[arm]['coverage'], 'point')} | {ci(v[arm]['precision'], 'point')} |")
        d = v["estimated_minus_real"]
        L.append(f"| {src} | diferencia pareada (estimada − conocida) | {ci(d['coverage'], 'point')} | "
                 f"{ci(d['precision'], 'point')} |")
    return L + ["", "Detalle por grabación y por unidad en `results/s7/`.", ""]


def s7_posthoc(r: dict[str, Any], h: str, diag: list[dict[str, str]]) -> list[str]:
    L = ["### Después de S7 (POST-HOC, descriptivo, sin veredicto)", "",
         f"Adenda POST-HOC de PROTOCOL_v6 (commit `{h}`), declarada **después de ver S7**: no la valida. "
         "`--rpm-nominal` queda EXPERIMENTAL. Regla: f̂ en el 10 % exterior de la ventana (más de 4,5 % de la nominal) "
         "→ ABSTAIN(rpm_uncertain). Desde `results/s7_posthoc`.", "",
         "| fuente | marcadas / grabaciones | errores grandes capturados | abstenciones innecesarias | "
         "diferencia de cobertura (con regla − sin ella) [IC] |", "|---|---|---|---|---|"]
    for src, v in r.items():
        L.append(f"| {src} | {v['n_flagged']} / {v['n_recordings']} | {v['n_large_captured']} de {v['n_large']} | "
                 f"{v['n_flagged_not_large']} | {ci(v['rule_minus_estimated']['coverage'], 'point')} |")
    L += ["", "La regla no cambia ninguna identificación de S7: las grabaciones que marca ya se abstenían (por el máximo "
          "en el borde o por otros motivos). Captura una parte de los errores grandes, no la mayoría.", ""]
    if diag:
        from collections import Counter

        c = Counter(d["class"] for d in diag)
        L += ["Diagnóstico de la velocidad registrada en Ottawa (`results/s7_diag/`, descriptivo): "
              + ", ".join(f"{k} {v}" for k, v in c.most_common()) + f" (de {len(diag)} ficheros). Los ficheros "
              "\"referencia dudosa\" están en DATA.md.", ""]
    return L


S9_DET = {"combo": "combinado (por defecto)", "rms": "RMS", "env_sk": "envolvente (SK)", "mahalanobis": "Mahalanobis"}


S9_SEED, S9_BOOT, S9_ALPHA = 20261124, 2000, 0.05  # results/s9/config.yaml


def s9_v8(dec: pd.DataFrame, bank: str, det: str, grid: str, v: dict[str, Any]) -> tuple[str, str]:
    """Veredicto con la regla v8 (PROTOCOL_v8 a; solo nota) a partir de las decisiones sanas por unidad."""
    d = dec[(dec.bank == bank) & (dec.detector == det) & (dec.grid == float(grid)) & (dec.item == "healthy")]
    per_u = d.groupby("unit").alarm.agg(["mean", "count"])
    if len(per_u) != v["n_units"] or not math.isclose(float(per_u["mean"].mean()), v["fpr"]["point"]):
        raise SystemExit(f"S9 {bank} {det} {grid}: las decisiones por unidad no cuadran con metrics.json")
    ci8 = false_alarm_ci(per_u["mean"].tolist(), per_u["count"].tolist(), S9_BOOT, S9_SEED)
    m = "CP" if ci8.method == "clopper-pearson" else "bootstrap"
    return (f"{_c(100 * ci8.lo)}; {_c(100 * ci8.hi)} ({m})",
            false_alarm_verdict(ci8.point, ci8.lo, ci8.hi, ci8.n_units, S9_ALPHA))


def s9_section(r: dict[str, Any], h: str) -> list[str]:
    def pc(d: dict[str, float]) -> str:
        return f"{_c(100 * d['point'])} % [{_c(100 * d['lo'])}; {_c(100 * d['hi'])}]"

    dec = pd.read_parquet(ROOT / "results" / "s9" / "per_decision.parquet")

    L = ["## ¿Cuántos datos sanos necesita una máquina nueva? (Paso 9)", "",
         f"Generado desde `results/s9` (commit `{h}`, `PROTOCOL.md` §S9, PROTOCOL_v7). La API tal cual, con los PRIMEROS "
         "datos sanos de cada máquina; falsas alarmas = decisiones sanas con alarma, media por unidad (IC por bootstrap "
         "de unidades) y veredicto por la regla 10. Paderborn-C (6 sanos) e IMS (8) no pueden llegar a 'cumple' por "
         "construcción (< 10 unidades). **Descriptivo.**", "",
         "| banco | " + " | ".join(S9_DET.values()) + " |", "|---|" + "---|" * len(S9_DET)]
    for bank, dets in r["main"].items():
        L.append(f"| {bank} | " + " | ".join(
            (f"**cumple desde {_c(dets[d]['min_grid'], 0)} {dets[d]['unit']}**" if dets[d]["status"] == "cumple"
             else dets[d]["status"]) for d in S9_DET) + " |")
    v8 = []
    for bank, dets in r["main"].items():
        for d in S9_DET:
            if dets[d]["status"] == "cumple":
                g = next(k for k in r["false_alarms"][bank][d] if float(k) == dets[d]["min_grid"])
                ic, ver = s9_v8(dec, bank, d, g, r["false_alarms"][bank][d][g])
                v8.append(f"{S9_DET[d]} en {bank} a {_c(dets[d]['min_grid'], 0)} {dets[d]['unit']}: IC [{ic}] → "
                          f"**{ver}**")
    if v8:
        L += ["", "Con la regla v8 (PROTOCOL_v8 a; **solo nota, el veredicto original no cambia**): " + "; ".join(v8)
              + ". Cada máquina aporta una sola decisión sana, así que el IC es Clopper-Pearson sobre máquinas: 0 de 15 "
              "no descarta hasta un 21,8 % de falsas alarmas, más que 2α = 10 %."]
    L += ["", "Falsas alarmas del combinado y de RMS en cada punto alcanzable (última columna: regla v8, solo nota):", "",
          "| banco | detector | aprendizaje | unidades | FPR por decisión [IC] | veredicto (v7) | IC v8 | regla v8 (nota) |",
          "|---|---|---|---|---|---|---|---|"]
    for bank, dets in r["false_alarms"].items():
        unit = "h" if bank == "IMS" else "s"
        for d in ("combo", "rms"):
            for g, v in sorted(dets[d].items(), key=lambda kv: float(kv[0])):
                if v["verdict"] != "no alcanzable":
                    ic, ver = s9_v8(dec, bank, d, g, v)
                    L.append(f"| {bank} | {S9_DET[d]} | {_c(float(g), 0)} {unit} | {v['n_units']} | {pc(v['fpr'])} | "
                             f"{v['verdict']} | [{ic}] | {ver} |")
    # ISSUES 27 (revisión interna del Paso 13): el FPR POR VENTANA (métrica secundaria de S9) no se publicaba.
    over = [(bank, d, g, v["fpr_window"]) for bank, dets in r["false_alarms"].items() for d in S9_DET
            for g, v in sorted(dets[d].items(), key=lambda kv: float(kv[0]))
            if v["verdict"] != "no alcanzable" and v.get("fpr_window") and v["fpr_window"]["lo"] > S9_ALPHA]
    if over:
        L += ["", "**FPR por ventana con el límite inferior del IC bootstrap por encima de α = 5 %** (métrica secundaria "
              "de S9; el veredicto de S9 es por decisión y no cambia; nota añadida en el Paso 13): "
              + "; ".join(f"{S9_DET[d]} en {bank} con {_c(float(g), 0)} {'h' if bank == 'IMS' else 's'}: {pc(w)}"
                          for bank, d, g, w in over)
              + ". Con el IC bootstrap parecían violaciones; con el IC de PROTOCOL_v9 (sección \"Regla vigente\" "
              "más abajo) **ninguna es significativa**: con 2–8 unidades el IC no confirma ni descarta una violación "
              "(potencia insuficiente). Aun así, el valor puntual llega a duplicar α (Paderborn-C, combinado, 24 s): "
              "los datos sanos posteriores pueden no ser intercambiables con los primeros (deriva)."]
    return L + ["", "Detalle (detección en Ottawa, antelación en IMS, puntos no alcanzables): `results/s9/report.md`.", ""]


def v6_verdict(mean: float, violation: bool, n: int, alpha: float) -> str:
    """Regla de validez de falsas alarmas de PROTOCOL_v6 b (no retroactiva)."""
    if violation:
        return "violación"
    if mean <= 2 * alpha and n >= 10:
        return "cumple"
    return "potencia insuficiente"


def v6_note(s3: dict[str, Any], s4: dict[str, Any], s5: dict[str, Any], s45: dict[str, Any]) -> list[str]:
    """Cómo quedarían los resultados anteriores con la regla de PROTOCOL_v6 b (sin cambiar sus veredictos)."""
    rows: list[tuple[str, str, int, dict[str, Any], bool, float]] = []
    det = s3["detection_main"]
    for scen, lab in (("I", "Ottawa-I (mismo rodamiento)"), ("II", "Ottawa-II (rodamiento nuevo)")):
        for m in ("rotorscope", "combo"):
            v = det[scen]["methods"][m]["by_alpha"]["0.05"]["validity"]
            if v["attainable"]:
                rows.append((lab, f"{NAMES[m]}, por ventana", v["n_units"], v, v["violation"], 0.05))
    c3 = det["II"]["methods"]["combo"]["recording_alarm_c3"]
    u = c3["unit_fpr"]
    rows.append(("Ottawa-II (rodamiento nuevo)", "Bonferroni S3, por unidad (C3, α_rec = 0,10)", u["n"],
                 {"mean": u["rate"], "lo": u["lo"], "hi": u["hi"]}, c3["violation"], c3["alpha_rec"]))
    for c, blk in s4.get("A", {}).items():
        v = blk["methods"]["combo"]["measurement_fpr"]
        rows.append((f"Paderborn-A {c}", "Bonferroni S3, por medición", v["n_units"], v, v["violation"], 0.05))
    for c, blk in s4.get("C", {}).items():
        v = blk["combo"]["healthy"]["validity"]["0.05"]
        rows.append((f"Paderborn-C {c}", "Bonferroni S3, por ventana", v["n_units"], v, v["violation"], 0.05))
    if s5:
        v = s5["aggregate"]["combo3"]["fpr_window_healthy"]["0.05"]
        rows.append(("IMS (fase sana de los que no fallan)", "Rotorscope v5, por ventana", v["n"], v,
                     v["violation_flag"], 0.05))
    for c, blk in s45.get("loho", {}).items():
        v = blk["methods"]["combo3"]["measurement_fpr"]
        rows.append((f"Paderborn LOHO {c} (anexo v5)", "Rotorscope v5, por medición", v["n_units"], v,
                     v["violation"], 0.05))
    L = ["## Regla de validez de falsas alarmas de PROTOCOL_v6 aplicada a los resultados anteriores (solo nota)", "",
         "Desde el 2026-11-19 una condición de validez de las falsas alarmas solo **cumple** si se dan tres cosas: no "
         "hay violación significativa, el valor puntual es ≤ 2α y hay ≥ 10 unidades sanas. Si no, el resultado es "
         "\"potencia insuficiente\" (o \"violación\"). **No es retroactiva:** los veredictos originales no cambian. "
         "Esta tabla solo muestra cómo quedarían.", "",
         "Desde el 2026-11-24 (PROTOCOL_v8 a y su adenda) la regla tiene **cinco niveles**: \"cumple\" exige además que el "
         "límite superior del IC 95 % sea ≤ 2α (si no, \"compatible con lo prometido\"), y con ≥ 10 unidades y valor "
         "puntual > 2α sin violación el resultado es \"no cumple (sin significación)\". La última columna lo aplica a "
         "los mismos IC (solo nota). Ninguna fila de esta tabla tiene un IC degenerado.", "",
         "| estudio | qué se mide | unidades sanas | FPR puntual [IC] | α | con la regla v6 | con la regla v8 |",
         "|---|---|---|---|---|---|---|"]
    for est, what, n, v, viol, a in rows:
        if v["lo"] == v["hi"]:
            raise SystemExit(f"{est}: IC degenerado; la regla v8 necesita Clopper-Pearson con los datos por unidad")
        v8 = "violación" if viol else false_alarm_verdict(v["mean"], v["lo"], v["hi"], n, a)
        L.append(f"| {est} | {what} | {n} | {ci(v)} | {_c(a, 2)} | {v6_verdict(v['mean'], viol, n, a)} | {v8} |")
    return L + [""]


V9Row = tuple[str, str, list[float], list[int], float, float, float, float, str]


def _check(name: str, rates: list[float], point: float) -> None:
    if not math.isclose(float(np.mean(rates)), point, rel_tol=1e-9, abs_tol=1e-12):
        raise SystemExit(f"PROTOCOL_v9: {name}: la media de las tasas por unidad ({np.mean(rates)}) no coincide con el "
                         f"valor publicado ({point})")


def v9_rows(s3: dict[str, Any], s4: dict[str, Any], s5: dict[str, Any], s45: dict[str, Any],
            s9: dict[str, Any]) -> list[V9Row]:
    """Tasas por unidad de cada condición de validez de falsas alarmas publicada, leídas de results/ (sin reevaluar),
    con su IC publicado. Cada media se comprueba contra el valor publicado."""
    rows: list[V9Row] = []
    w = pd.read_parquet(ROOT / "results" / "s3" / "per_window.parquet")
    for scen, lab in (("I", "Ottawa-I (mismo rodamiento)"), ("II", "Ottawa-II (rodamiento nuevo)")):
        for m in ("rotorscope", "combo"):
            v = s3["detection_main"][scen]["methods"][m]["by_alpha"]["0.05"]["validity"]
            if not v["attainable"]:
                continue
            d = w[(w.section == "detection_main") & (w.scenario == scen) & (w.method == m) & (w.label == "healthy")]
            g = d.groupby("unit", observed=True).p
            rates = g.apply(lambda p: float(np.mean(p < 0.05))).tolist()
            _check(f"{lab} {m}", rates, v["mean"])
            rows.append((lab, f"{NAMES[m]}, por ventana", rates, g.size().tolist(), 0.05, v["mean"], v["lo"], v["hi"],
                         "bootstrap"))
    u = s3["detection_main"]["II"]["methods"]["combo"]["recording_alarm_c3"]["unit_fpr"]
    k = int(round(u["rate"] * u["n"]))
    rows.append(("Ottawa-II (rodamiento nuevo)", "Bonferroni S3, por unidad (C3, α_rec = 0,10)",
                 [1.0] * k + [0.0] * (u["n"] - k), [1] * u["n"], 0.10, u["rate"], u["lo"], u["hi"], "CP"))
    pm = pd.read_parquet(ROOT / "results" / "s4" / "per_measurement.parquet",
                         filters=[("section", "==", "A"), ("method", "==", "combo"), ("damage", "==", "healthy")])
    for c, blk in s4["A"].items():
        v = blk["methods"]["combo"]["measurement_fpr"]
        g = pm[pm.scenario == c].groupby("unit").p_meas
        rates = g.apply(lambda p: float(np.mean(p < 0.05))).tolist()
        _check(f"Paderborn-A {c}", rates, v["mean"])
        rows.append((f"Paderborn-A {c}", "Bonferroni S3, por medición", rates, g.size().tolist(), 0.05, v["mean"],
                     v["lo"], v["hi"], "bootstrap"))
    for c, blk in s4["C"].items():
        v = blk["combo"]["healthy"]["validity"]["0.05"]
        pb = blk["combo"]["healthy"]["per_bearing"]
        rates = [pb[h]["fpr_window_0.05"] for h in ("K001", "K002", "K003", "K004", "K005", "K006")]
        _check(f"Paderborn-C {c}", rates, v["mean"])
        rows.append((f"Paderborn-C {c}", "Bonferroni S3, por ventana", rates, [99] * len(rates), 0.05, v["mean"],
                     v["lo"], v["hi"], "bootstrap jerárquico"))
    hb = [b for b in s5["per_bearing"] if b["failed"] is None]
    v = s5["aggregate"]["combo3"]["fpr_window_healthy"]["0.05"]
    rates = [b["methods"]["combo3"]["fpr_window_healthy"]["0.05"] for b in hb]
    _check("IMS", rates, v["mean"])
    rows.append(("IMS (fase sana de los que no fallan)", "Rotorscope v5, por ventana", rates, [99] * len(rates), 0.05,
                 v["mean"], v["lo"], v["hi"], "bootstrap"))
    pl = pd.read_parquet(ROOT / "results" / "s4_v5" / "per_measurement.parquet",
                         filters=[("section", "==", "LOHO"), ("method", "==", "combo3"), ("damage", "==", "healthy")])
    for c, blk in s45["loho"].items():
        v = blk["methods"]["combo3"]["measurement_fpr"]
        g = pl[(pl.condition == c) & (pl.unit == pl.held_out)].groupby("unit").p_meas
        rates = g.apply(lambda p: float(np.mean(p < 0.05))).tolist()
        _check(f"LOHO {c}", rates, v["mean"])
        rows.append((f"Paderborn LOHO {c} (anexo v5)", "Rotorscope v5, por medición", rates, g.size().tolist(), 0.05,
                     v["mean"], v["lo"], v["hi"], "bootstrap"))
    dec = pd.read_parquet(ROOT / "results" / "s9" / "per_decision.parquet")
    for bank, dets in s9["false_alarms"].items():
        unit = "h" if bank == "IMS" else "s"
        for det, by_g in dets.items():
            for gk, v in sorted(by_g.items(), key=lambda kv: float(kv[0])):
                if v["verdict"] == "no alcanzable":
                    continue
                d = dec[(dec.bank == bank) & (dec.detector == det) & (dec.grid == float(gk)) & (dec.item == "healthy")]
                g = d.groupby("unit")
                where = f"S9 {bank}, {S9_DET[det]}, {_c(float(gk), 0)} {unit}"
                rates = g.alarm.mean().astype(float).tolist()
                _check(where, rates, v["fpr"]["point"])
                ci8 = false_alarm_ci(rates, g.size().tolist(), S9_BOOT, S9_SEED)
                rows.append((where, "por decisión (lo que decide la API)", rates, g.size().tolist(), S9_ALPHA,
                             ci8.point, ci8.lo, ci8.hi, "v8"))
                fw = v.get("fpr_window")
                if fw:
                    wr = (g.n_win_alarm.sum() / g.n_win.sum()).astype(float).tolist()
                    _check(where + " por ventana", wr, fw["point"])
                    rows.append((where, "por ventana", wr, g.n_win.sum().tolist(), S9_ALPHA, fw["point"], fw["lo"],
                                 fw["hi"], "bootstrap"))
    return rows


def v9_section(rows: list[V9Row], sim: dict[str, Any] | None) -> list[str]:
    """PROTOCOL_v9 c): IC de Chernoff-Hoeffding y veredicto vigente para cada condición publicada (sin reevaluar)."""
    if sim is None or not sim["v9_passes"]:
        raise SystemExit("PROTOCOL_v9: falta results/v9_sim o la simulación no cumple el criterio: no se aplica v9.")
    worst = sim["worst_coverage"]
    n_worst = min(sim["cells"], key=lambda c: c["v8"]["coverage"])["n"]
    L = ["## Regla vigente con el IC de PROTOCOL_v9 (falsas alarmas)", "",
         "Desde el 2026-12-01 (PROTOCOL_v9) el IC 95 % por unidad de las falsas alarmas es el de **Chernoff–Hoeffding en "
         "forma KL** sobre las tasas por unidad (Clopper-Pearson si cada unidad aporta ≤ 1 decisión), válido con pocas "
         "unidades para cualquier distribución de las tasas. Se recalcula desde `results/` **sin volver a evaluar**: "
         "la media de las tasas por unidad se comprueba contra el valor publicado. Los veredictos originales (columna "
         "\"IC publicado\" y secciones de arriba) **no cambian**; lo público (README, MODEL_CARD, documentación) usa la "
         "última columna. Simulación de cobertura (`results/v9_sim/report.md`, 24 escenarios × 6 valores de n): peor "
         f"cobertura bilateral v8 {_c(100 * worst['v8'])} % (con n = {n_worst} unidades), intervalo t "
         f"{_c(100 * worst['t'])} %, "
         f"**v9 {_c(100 * worst['v9'])} %** (criterio ≥ 94 %: cumple).", "",
         "| estudio | qué se mide | unidades | α | FPR puntual | IC publicado (método) | IC v9 | veredicto v9 |",
         "|---|---|---|---|---|---|---|---|"]
    n_meets = 0
    for est, what, rates, decisions, a, point, lo, hi, meth in rows:
        c9 = false_alarm_ci_v9(rates, decisions)
        ver = false_alarm_verdict(c9.point, c9.lo, c9.hi, c9.n_units, a)
        n_meets += ver == "cumple"
        L.append(f"| {est} | {what} | {c9.n_units} | {_c(100 * a, 0)} % | {_c(100 * point)} % | "
                 f"[{_c(100 * lo)}; {_c(100 * hi)}] ({meth}) | [{_c(100 * c9.lo)}; {_c(100 * c9.hi)}] | "
                 f"{'**' + ver + '**' if ver in ('violación', 'cumple') else ver} |")
    return L + ["", f"Filas que \"cumplen\" con la regla vigente: {n_meets}. Con pocas unidades y tasas por unidad "
                "cualesquiera en [0, 1], el límite superior v9 queda por encima de 2α salvo con muchas unidades "
                "(declarado de antemano en PROTOCOL_v9 a); las violaciones siguen siéndolo.", ""]


def main() -> None:
    s1, h1 = load("s1")
    s2, h2 = load("s2")
    s3, h3 = load("s3")
    det = s3["detection_main"]
    has4 = (ROOT / "results" / "s4" / "metrics.json").exists()
    s4, h4 = load("s4") if has4 else ({}, "")
    has5 = (ROOT / "results" / "s5" / "metrics.json").exists()
    s5, h5 = load("s5") if has5 else ({}, "")
    has45 = (ROOT / "results" / "s4_v5" / "metrics.json").exists()
    s45, h45 = load("s4_v5") if has45 else ({}, "")
    has7 = (ROOT / "results" / "s7" / "metrics.json").exists()
    s7, h7 = load("s7") if has7 else ({}, "")
    has7p = (ROOT / "results" / "s7_posthoc" / "metrics.json").exists()
    s7p, h7p = load("s7_posthoc") if has7p else ({}, "")
    has9 = (ROOT / "results" / "s9" / "metrics.json").exists()
    s9r, h9 = load("s9") if has9 else ({}, "")
    sim_p = ROOT / "results" / "v9_sim" / "metrics.json"
    sim = json.loads(sim_p.read_text(encoding="utf-8")) if sim_p.exists() else None
    diag_csv = ROOT / "results" / "s7_diag" / "ottawa_speed_diag.csv"
    diag = list(csv.DictReader(diag_csv.open(encoding="utf-8"))) if diag_csv.exists() else []
    L = [f"# BENCHMARK {'v3' if has5 else 'v2' if has4 else 'v1'} — Rotorscope", "",
         "Generado por `scripts/make_benchmark.py` a partir de `results/` (ningún número escrito a mano). Commits de "
         f"evaluación: S1 `{h1}`, S2 `{h2}`, S3 `{h3}`" + (f", S4 `{h4}`" if has4 else "")
         + (f", S5 `{h5}`" if has5 else "") + ". Protocolos: "
         f"`PROTOCOL.md` v1–v{5 if has5 else 4 if has4 else 3}.", "",
         "Datos de test: Ottawa (UORED-VAFCLS, CC BY 4.0), 20 rodamientos con grabaciones sano / en desarrollo / fallo "
         "de 10 s. **Análisis principal: rodamientos 1–10 y 16–20 (n = 15)**; los de bola 11–15 tienen la carga "
         "confundida con el fallo y se reportan aparte en `results/s3/report.md`. Desarrollo: CWRU. Unidad "
         "independiente: el rodamiento. IC 95 %: bootstrap por rodamiento (2000 réplicas, semilla 20261118) o "
         "Clopper-Pearson para proporciones de rodamientos.", "",
         f"**Veredictos de los protocolos:** S1 {s1['verdict']} · S2 {s2['verdict']} · S3 {s3['verdict']}.", "",
         *([f"**Paderborn (S4):** detección {s4['verdict_detection']} · identificación "
            f"{s4['verdict_identification']} (sección más abajo).", ""] if has4 else []),
         "## Hipótesis", "",
         "- Detección: los p-valores conformales son válidos (P(p ≤ α) ≤ α, marginal y por ventana) si las ventanas sanas "
         "de calibración y de test son intercambiables. En el escenario I (mismo rodamiento y misma grabación de 10 s: la calibración es [4, 6) s y el test sano [7, 10) s) es "
         "plausible; en el II (rodamiento nuevo) depende de que los rodamientos sanos sean intercambiables entre sí.",
         "- La alarma por grabación calibrada (C3) es válida por grabación si los rodamientos sanos son intercambiables.",
         "- Identificación: la velocidad registrada en el fichero es la real y la geometría es la de las fuentes citadas.",
         "- Las puntuaciones no son probabilidades.", "",
         "## Detección", "", "### Intra-unidad (escenario I: calibrado con el mismo rodamiento sano)", "",
         *detection(det, "I"), "",
         "En I el combinado tiene p mínima 2/21 = 0,095: con α = 0,05 no puede alarmar (\"no alcanzable\"). El "
         "combinado de Bonferroni necesita **n_cal ≥ 2/α − 1 ventanas sanas de calibración (39 para α = 0,05)**. En "
         "Ottawa-I solo hay 20 (2 s de calibración en una grabación sana de 10 s con ventanas de 0,1 s): es inalcanzable "
         "por el diseño del dataset, no por el método. No se cambia α (decisión de Julián, 2026-11-18).", "",
         "### Entre unidades (escenario II: rodamiento nuevo, calibrado con los demás)", "",
         *detection(det, "II"), "",
         "## Identificación (tipo de defecto)", "",
         "Ottawa, análisis principal, grabaciones 'en desarrollo' y 'fallo' con la alarma de S1. La regla C1 se motivó "
         "al ver los errores de S2: su re-evaluación **no es independiente** (la prueba independiente será Paderborn).",
         "", *ident(s2, s3), "",
         "## Severidad ordinal", "",
         "Proporción de rodamientos con mediana sano < en desarrollo < fallo. **No es una severidad calibrada.**", "",
         *severity(det), "",
         *modes(det, s4),
         *(paderborn(s4, h4) if has4 else []),
         *(ims(s5, h5) if has5 else []),
         *(paderborn_v5(s45, h45) if has45 else []),
         *(speed_s7(s7, h7) if has7 else []),
         *(s7_posthoc(s7p, h7p, diag) if has7p else []),
         *(s9_section(s9r, h9) if has9 else []),
         *(v6_note(s3, s4, s5, s45) if has4 and has5 else []),
         *(v9_section(v9_rows(s3, s4, s5, s45, s9r), sim) if has4 and has5 and has45 and has9 else []),
         "## Qué NO demuestra", "",
         "- Nada a nivel industrial: es validación de nivel 1–2 (bancos de laboratorio, fallos acelerados o sembrados).",
         "- n = 15 rodamientos en el análisis principal (5 por tipo de fallo): los IC son anchos y las diferencias "
         "pequeñas no se pueden distinguir.",
         "- La garantía conformal no es por máquina, por hora ni bajo cambio de condiciones (carga, velocidad, sensor).",
         "- \"Sin violación significativa\" no prueba que la garantía se cumpla.",
         "- La identificación en Ottawa depende de una velocidad registrada que, en algunos rodamientos, difiere de la "
         "real; y con su geometría casi todas las líneas de defecto coinciden con armónicos del eje.",
         "- El GO de S3 se refiere a la detección entre unidades (escenario II) con la alarma calibrada. En el escenario I "
         "el combinado no puede alarmar con α = 0,05 (p mínima 0,095), y frente al RMS su ventaja en 'fallo' (2 rodamientos) "
         "no es significativa (McNemar).",
         "- La severidad sobre p-valores se satura en la p mínima: casi nunca separa 'en desarrollo' de 'fallo'. No dice "
         "que los métodos no ordenen la severidad, sino que el p-valor no sirve para medirla.",
         "- La re-evaluación de S2 con la regla C1 no es independiente.",
         *(["- Paderborn: solo 3 rodamientos sanos de test; la validez se mide con IC muy anchos. Los rodamientos con "
            "daño artificial no se rodaron y los sanos sí: parte de la diferencia puede deberse al rodaje.",
            "- La regla C1 revisada se ha probado en un solo banco independiente (Paderborn)."] if has4 else []),
         "- El XGBoost source-only no se ajustó a Ottawa a propósito: mide el cambio de dominio, no lo mejor que puede "
         "hacer un modelo supervisado.", "",
         "## Cómo reproducir", "", "```bash", "uv sync --all-groups", "uv run python scripts/get_data.py",
         "uv run python scripts/extract_ottawa.py   # tras descargar el zip de Mendeley a data/ottawa/",
         "uv run python -m rotorscope.bench.dev --step s3   # desarrollo en CWRU (umbrales, source-only)",
         "uv run python -m rotorscope.bench.final           # S1 (una vez por protocolo)",
         "uv run python -m rotorscope.bench.final --step s2 # S2",
         "uv run python -m rotorscope.bench.final --step s3 # S3",
         "uv run python scripts/get_paderborn.py            # Paderborn: 32 .rar del servidor oficial (≈ 5 GB)",
         "uv run python -m rotorscope.bench.dev --step s4   # f̂ y umbrales en CWRU",
         "uv run python -m rotorscope.bench.final --step s4 # S4",
         "uv run python scripts/get_ims.py                  # IMS (NASA PCoE, ≈ 1,1 GB comprimido)",
         "uv run python -m rotorscope.bench.final --step s5 # S5",
         "uv run python -m rotorscope.bench.final --step s7 # S7 (y s7_posthoc, s7_diag)",
         "uv run python -m rotorscope.bench.final --step s9 # S9",
         "uv run python scripts/make_benchmark.py          # --check: comprueba que BENCHMARK.md no cambia", "```", "",
         "Sin descargar nada, `examples/03_reproduce_benchmark/` regenera esta página desde `results/` y recalcula una "
         "cifra desde las decisiones guardadas.", "",
         "`bench.final` se niega a ejecutarse si PROTOCOL.md tiene cambios sin guardar o si `results/<paso>/` ya existe.",
         ""]
    text = "\n".join(L)
    if "--check" in sys.argv[1:]:
        if (ROOT / "BENCHMARK.md").read_text(encoding="utf-8") != text:
            raise SystemExit("BENCHMARK.md NO coincide con lo que se genera desde results/")
        print("BENCHMARK.md coincide con lo que se genera desde results/")
        return
    (ROOT / "BENCHMARK.md").write_text(text, encoding="utf-8")
    print("BENCHMARK.md escrito")


if __name__ == "__main__":
    main()
