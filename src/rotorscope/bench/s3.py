"""S3: referencias completas, score revisado (C2), alarma por grabación calibrada (C3), severidad ordinal,
source-only XGBoost y re-evaluación NO independiente de S2 con la regla de armónicos del eje (C1). PROTOCOL.md §S3.

Solo `run_final` toca Ottawa (llamado desde bench.final, que comprueba el protocolo). `detection` es genérico y se usa
también en desarrollo (CWRU) y en los tests.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from rotorscope.bench import s2
from rotorscope.bench.baselines import METHODS_S3
from rotorscope.bench.evaluate import CONFIG as S1_CONFIG
from rotorscope.bench.evaluate import Unit, UnitResult, _boot, _cp, metrics, scenario_I, scenario_II
from rotorscope.bench.persist import split_windows, write_per_window
from rotorscope.conformal import min_p, recording_alarm
from rotorscope.identify import Policy
from rotorscope.io import ottawa
from rotorscope.stats import auroc, bootstrap_units, mcnemar_exact

CONFIG: dict[str, Any] = {
    "protocol": "PROTOCOL.md v3 (S3)",
    "seed": 20261118,
    "labels": ["developing", "faulty"],
    "methods": METHODS_S3,
    "primary": "combo",
    "reference": "rms",
    "alpha_op": 0.05,
    "alarm_k": 3,
    "alpha_rec": 0.10,          # C3: α de la alarma por grabación (escenario II)
    "alpha_win_rec": 0.05,      # C3: estadístico T = nº de ventanas de la grabación completa con p < 0,05
    "noninferiority_margin": 0.05,
    "n_boot": 2000,
    "shaft_k_max": 10,          # C1: armónicos k·f_eje con k = 1..10
    # C1: umbrales recalibrados SOLO con CWRU (results/dev/s3_calibration.json), antes de evaluar
    "c1_thresholds": {"any": {"z_min": 25.0, "m_min": 5.0}, "exclude": {"z_min": 25.0, "m_min": 5.0}},
    "confounded_bearings": [11, 12, 13, 14, 15],
}
NAMES = {"rotorscope": "Mahalanobis S1", "rms": "RMS relativo", "combo": "Bonferroni (RMS + Mahalanobis)",
         "kurtosis": "curtosis", "env_sk": "envolvente (banda por SK)", "env_fixed": "envolvente (banda fija)",
         "xgb_source": "XGBoost source-only"}


# ----------------------------------------------------------------------------------------------- detección
def calibrated_recording_alarm(res: list[UnitResult], alpha_win: float, alpha_rec: float) -> dict[str, Any]:
    """C3 (escenario II): T = nº de ventanas con p < alpha_win en la grabación COMPLETA. Para cada rodamiento u, el
    p-valor de grabación se calibra con los T de las grabaciones sanas completas de los DEMÁS rodamientos del grupo
    (cada uno evaluado como test con el mismo leave-one-out): p_rec = (1 + #{T_v ≥ T_u}) / (n + 1); alarma si
    p_rec ≤ alpha_rec."""
    labels = list(res[0].p_full)
    T = {r.id: {lab: int(np.sum(r.p_full[lab] < alpha_win)) for lab in labels} for r in res}
    per_unit: dict[str, dict[str, Any]] = {}
    for r in res:
        cal = np.array([T[v]["healthy"] for v in T if v != r.id])
        p_rec = {lab: float((1 + np.sum(cal >= T[r.id][lab])) / (len(cal) + 1)) for lab in labels}
        per_unit[r.id] = {"T_full": T[r.id], "p_rec": p_rec, "alarm_rec": {k: v <= alpha_rec for k, v in p_rec.items()},
                          "n_windows_full": {lab: len(r.p_full[lab]) for lab in labels}}
    n_cal = len(res) - 1
    out: dict[str, Any] = {"n_units": len(res), "n_cal_rec": n_cal, "p_min_rec": min_p(n_cal),
                           "alpha_rec": alpha_rec, "attainable": bool(min_p(n_cal) <= alpha_rec),
                           "unit_fpr": _cp(sum(u["alarm_rec"]["healthy"] for u in per_unit.values()), len(res))}
    for lab in labels:
        if lab != "healthy":
            out[f"detect_{lab}"] = _cp(sum(u["alarm_rec"][lab] for u in per_unit.values()), len(res))
    out["violation"] = bool(out["unit_fpr"]["lo"] > alpha_rec)
    out["_units"] = per_unit
    return out


def _medians(r: UnitResult) -> dict[str, float]:
    return {k: float(np.median(v)) for k, v in r.s.items()}


def severity(res: list[UnitResult]) -> dict[str, Any]:
    """Severidad ordinal: proporción de rodamientos con mediana(sano) < mediana(en desarrollo) < mediana(fallo) del
    score en el bloque de test. NO es una severidad calibrada."""
    ok = [(m := _medians(r))["healthy"] < m["developing"] < m["faulty"] for r in res]
    return _cp(sum(ok), len(ok)) | {"ordered_units": [r.id for r, o in zip(res, ok, strict=True) if o]}


def as_pscore(r: UnitResult) -> UnitResult:
    """Misma unidad con score = −log10(p conformal): todos los métodos pasan por la MISMA calibración y se saturan
    igual en la p mínima. Es la base del AUROC y la severidad PRINCIPALES de S3 (el combinado no tiene otro score)."""
    return UnitResult(r.id, r.p, {k: -np.log10(v) for k, v in r.p.items()}, r.n_cal, r.p_full)


def _alarms(scen: str, res: list[UnitResult], rec: dict[str, Any] | None, lab: str) -> list[bool]:
    if scen == "II" and rec is not None:
        return [rec["_units"][r.id]["alarm_rec"][lab] for r in res]
    return [recording_alarm(r.p[lab], CONFIG["alpha_op"], CONFIG["alarm_k"]) for r in res]


def paired(scen: str, ra: list[UnitResult], rb: list[UnitResult], rec_a: dict[str, Any] | None,
           rec_b: dict[str, Any] | None) -> dict[str, Any]:
    """Primario (a) frente a otro método (b), pareado por rodamiento: McNemar exacto sobre la alarma de grabación
    (I: ≥ 3 de 30 con α operativo; II: alarma calibrada C3) y bootstrap pareado de la diferencia de AUROC, sobre el
    p-valor (principal, auroc_diff_p) y sobre el score bruto (secundario, auroc_diff)."""
    assert [r.id for r in ra] == [r.id for r in rb]
    out: dict[str, Any] = {}
    for lab in CONFIG["labels"]:
        da, db = _alarms(scen, ra, rec_a, lab), _alarms(scen, rb, rec_b, lab)
        b = sum(x and not y for x, y in zip(da, db, strict=True))
        c = sum(y and not x for x, y in zip(da, db, strict=True))
        diffs = [auroc(x.s["healthy"], x.s[lab]) - auroc(y.s["healthy"], y.s[lab]) for x, y in zip(ra, rb, strict=True)]
        pa, pb = [as_pscore(x) for x in ra], [as_pscore(y) for y in rb]
        diffs_p = [auroc(x.s["healthy"], x.s[lab]) - auroc(y.s["healthy"], y.s[lab])
                   for x, y in zip(pa, pb, strict=True)]
        out[lab] = {"mcnemar_b": b, "mcnemar_c": c, "mcnemar_p": mcnemar_exact(b, c),
                    "auroc_diff_p": _boot(diffs_p, CONFIG["seed"]), "auroc_diff": _boot(diffs, CONFIG["seed"])}
    return out


def _round(a: Any, nd: int = 6) -> list[float]:
    return [round(float(v), nd) for v in np.asarray(a)]


def method_p_min(method: str, n_cal: int) -> float:
    """p mínima alcanzable por ventana: 1/(n_cal+1); con Bonferroni, 2/(n_cal+1)."""
    return min(1.0, (2.0 if method == "combo" else 1.0) * min_p(n_cal))


def unit_records(res: list[UnitResult], rec: dict[str, Any] | None, method: str) -> list[dict[str, Any]]:
    """Persistencia POR UNIDAD (decisión B): p-valores y scores de cada ventana de test, agregados, alarmas y AUROC,
    para poder reanalizar sin volver a evaluar."""
    out = []
    for r in res:
        meds = _medians(r)
        d: dict[str, Any] = {"unit": r.id, "n_cal": r.n_cal, "p_min": method_p_min(method, r.n_cal), "labels": {}}
        for lab, p in r.p.items():
            d["labels"][lab] = {
                "p": _round(p), "score": _round(r.s[lab]), "score_median": meds[lab],
                "p_median": float(np.median(p)), "p_min_observed": float(np.min(p)),
                "n_below": {str(a): int(np.sum(p < a)) for a in S1_CONFIG["alphas"]},
                "alarm_k3": {str(a): recording_alarm(p, a, CONFIG["alarm_k"]) for a in S1_CONFIG["alphas"]}}
        rp = as_pscore(r)
        mp = _medians(rp)
        d["auroc"] = {lab: auroc(r.s["healthy"], r.s[lab]) for lab in CONFIG["labels"]}
        d["auroc_p"] = {lab: auroc(rp.s["healthy"], rp.s[lab]) for lab in CONFIG["labels"]}
        d["severity_ordered"] = bool(meds["healthy"] < meds["developing"] < meds["faulty"])
        d["severity_ordered_p"] = bool(mp["healthy"] < mp["developing"] < mp["faulty"])
        if rec is not None:
            d |= rec["_units"][r.id]
        out.append(d)
    return out


def detection(units: list[Unit], methods: list[str]) -> dict[str, Any]:
    """Escenarios I y II para cada método, con la MISMA línea base, calibración, ventanas y unidades."""
    out: dict[str, Any] = {}
    for scen in ("I", "II"):
        res = {m: (scenario_I(units, m) if scen == "I" else scenario_II(units, m, full=True)) for m in methods}
        if not res[methods[0]]:
            out[scen] = {"skipped": "unidades insuficientes por grupo"}
            continue
        rec: dict[str, dict[str, Any] | None] = {
            m: (calibrated_recording_alarm(r, CONFIG["alpha_win_rec"], CONFIG["alpha_rec"]) if scen == "II" else None)
            for m, r in res.items()}
        block: dict[str, Any] = {"unit_ids": [r.id for r in res[methods[0]]], "methods": {}, "paired": {},
                                 "units": {}}
        for m, r in res.items():
            mm = metrics(r, CONFIG["labels"], "faulty")
            mm["p_min"] = method_p_min(m, mm["n_cal_min"])
            for a, row in mm["by_alpha"].items():  # alcanzable si la p mínima del MÉTODO queda por debajo de α
                row["validity"]["attainable"] = bool(mm["p_min"] < float(a))
            rp = [as_pscore(x) for x in r]
            mm["severity"] = severity(r)
            mm["severity_p"] = severity(rp)
            mm["auroc_p"] = {lab: _boot([auroc(x.s["healthy"], x.s[lab]) for x in rp], CONFIG["seed"])
                             for lab in CONFIG["labels"]}
            rm = rec[m]
            if rm is not None:
                mm["recording_alarm_c3"] = {k: v for k, v in rm.items() if k != "_units"}
            block["methods"][m] = mm
            block["units"][m] = unit_records(r, rm, m)
        prim = CONFIG["primary"] if CONFIG["primary"] in res else methods[0]
        for m in methods:
            if m != prim:
                block["paired"][m] = paired(scen, res[prim], res[m], rec[prim], rec[m])
        out[scen] = block
    return out


# ----------------------------------------------------------------------------------------------- identificación
def identification_c1(units: list[Unit], ottawa_root: Path) -> dict[str, Any]:
    """Re-evaluación de S2 con la regla C1 (NO independiente: la regla se motivó al ver los errores de S2)."""
    out: dict[str, Any] = {}
    for rule, th in CONFIG["c1_thresholds"].items():
        policy = Policy(th["z_min"], th["m_min"], overlap_rule=rule)
        rows, evs, fss = s2.ottawa_rows(units, ottawa_root, policy, CONFIG["shaft_k_max"])
        i_main, i_conf = s2.split_main(rows)
        geoms = ottawa.GEOMETRIES
        out[rule] = {"policy": th,
                     "main": s2.summarize([rows[i] for i in i_main], [evs[i] for i in i_main],
                                          [fss[i] for i in i_main], geoms, policy),
                     "confounded": s2.summarize([rows[i] for i in i_conf], [evs[i] for i in i_conf],
                                                [fss[i] for i in i_conf], geoms, policy),
                     "rows": rows}
    return out


def _acc(us: Any, key: str) -> float:
    return float(np.mean([r[key] == r["truth"] for u in us for r in u]))


def _acc_boot(rows: list[dict[str, Any]], key: str) -> dict[str, float]:
    units = s2._by_unit(rows)
    point, lo, hi = bootstrap_units(units, lambda us: _acc(us, key), n_boot=CONFIG["n_boot"], seed=CONFIG["seed"])
    return {"point": point, "lo": lo, "hi": hi, "n_units": len(units)}


def identification_xgb(units: list[Unit], model: Any, s2_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """XGBoost source-only en las clases comunes (pista interna y externa: rodamientos 1–10), por mayoría de ventanas
    de la grabación completa, frente a la identificación física de S2 en las MISMAS grabaciones."""
    from rotorscope.source_only import predict_recording

    rows = []
    for u in units:
        truth = ottawa.BEARING_FAULT[int(u.id.split("-")[1])]
        if truth not in ("inner", "outer"):
            continue
        for lab in CONFIG["labels"]:
            pred = predict_recording(model, u.tests[lab].tf9)
            rows.append({"unit": u.id, "state": lab, "truth": truth, "pred": pred})
    ids = {r["unit"] for r in rows}
    s2_sub = [r for r in s2_rows if r["unit"] in ids]
    by_key = {(r["unit"], r["state"]): r for r in s2_sub}
    for r in rows:
        ref = by_key[(r["unit"], r["state"])]
        r["s2_pred"], r["s2_always"] = ref["pred"], ref["always"]
    cov_s2 = [r for r in s2_sub if r["pred"] != "ABSTAIN"]
    units_rows = s2._by_unit(rows)
    diff = bootstrap_units(units_rows, lambda us: _acc(us, "pred") - _acc(us, "s2_always"),
                           n_boot=CONFIG["n_boot"], seed=CONFIG["seed"])
    return {"n_units": len(units_rows), "n_recordings": len(rows),
            "xgb_accuracy": _acc_boot(rows, "pred"),
            "xgb_pred_counts": {c: sum(r["pred"] == c for r in rows) for c in ("normal", "inner", "outer")},
            "s2_always_accuracy": _acc_boot(rows, "s2_always"),
            "s2_coverage": len(cov_s2) / len(s2_sub),
            "s2_precision_k_n": [sum(r["pred"] == r["truth"] for r in cov_s2), len(cov_s2)],
            "xgb_minus_s2_always": {"point": diff[0], "lo": diff[1], "hi": diff[2]},
            "rows": rows}


# ----------------------------------------------------------------------------------------------- veredicto
def verdict(det: dict[str, Any]) -> tuple[str, list[str]]:
    """PROTOCOL.md §S3. GO si, en el análisis principal: (a) el score combinado no tiene violaciones de validez por
    ventana en I ni en II (α alcanzables); (b) la alarma por grabación calibrada (C3) del combinado no viola su FPR
    por unidad (límite inferior de Clopper-Pearson ≤ α_rec) y α_rec es alcanzable; (c) ΔAUROC(combinado − RMS)
    sobre p-valores en 'fallo', escenario II, con límite inferior ≥ −0,05; (d) detección de 'fallo' con C3 del
    combinado ≥ la del RMS (punto). En otro caso, REVISAR."""
    p, ref = CONFIG["primary"], CONFIG["reference"]
    reasons, ok = [], True
    for scen in ("I", "II"):
        for a, row in det[scen]["methods"][p]["by_alpha"].items():
            v = row["validity"]
            if v["attainable"] and v["violation"]:
                ok = False
                reasons.append(f"{scen}: violación de validez con α = {a} (FPR {_ci(v)})")
    c3 = det["II"]["methods"][p]["recording_alarm_c3"]
    fpr = c3["unit_fpr"]
    reasons.append(f"C3: FPR por unidad = {fpr['k']}/{fpr['n']} [{fpr['lo']:.3f}, {fpr['hi']:.3f}], "
                   f"p mínima alcanzable = {c3['p_min_rec']:.3f} (α_rec = {c3['alpha_rec']})")
    if not c3["attainable"] or c3["violation"]:
        ok = False
        reasons.append("C3: α_rec no alcanzable o violación del FPR por unidad")
    d = det["II"]["paired"][ref]["faulty"]["auroc_diff_p"]
    reasons.append(f"ΔAUROC sobre p-valores (combinado − RMS), II, 'fallo' = {_ci(d)}")
    if not (np.isfinite(d["lo"]) and d["lo"] >= -CONFIG["noninferiority_margin"]):
        ok = False
        reasons.append("ΔAUROC: el límite inferior queda por debajo de −0,05 (no se demuestra no inferioridad)")
    dp = c3["detect_faulty"]["k"]
    dr = det["II"]["methods"][ref]["recording_alarm_c3"]["detect_faulty"]["k"]
    reasons.append(f"C3: detección de 'fallo' combinado {dp}/{c3['n_units']} frente a RMS {dr}/{c3['n_units']}")
    if dp < dr:
        ok = False
        reasons.append("C3: el combinado detecta menos 'fallo' que el RMS")
    return ("GO" if ok else "REVISAR"), reasons


# ----------------------------------------------------------------------------------------------- informe
def _ci(d: dict[str, float], key: str = "mean") -> str:
    return f"{d[key]:.3f} [{d['lo']:.3f}, {d['hi']:.3f}]"


def _cpf(d: dict[str, Any]) -> str:
    return f"{d['k']}/{d['n']} = {d['rate']:.2f} [{d['lo']:.2f}, {d['hi']:.2f}]"


def detection_tables(det: dict[str, Any], title: str) -> list[str]:
    L = [f"### {title}", ""]
    for scen, name in (("I", "intra-unidad (escenario I)"), ("II", "entre unidades (escenario II)")):
        if "methods" not in det.get(scen, {}):
            L += [f"Escenario {scen}: omitido ({det.get(scen, {}).get('skipped', '—')}).", ""]
            continue
        b = det[scen]
        n = len(b["unit_ids"])
        rule = "≥ 3 de 30 ventanas con p < 0,05" if scen == "I" else "calibrada por grabación (C3, α_rec = 0,10)"
        L += [f"**Detección · {name}** · n = {n} rodamientos · alarma de grabación: {rule}", "",
              "| método | p mínima (ventana) | FPR ventana α=0,05 | FPR ventana α=0,10 | FPR por unidad | "
              "detección 'en desarrollo' | detección 'fallo' | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) | "
              "ΔAUROC p (combinado − método) | McNemar 'fallo' (b/c, p) |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for m, mm in b["methods"].items():
            ba = mm["by_alpha"]
            v05, v10 = ba["0.05"]["validity"], ba["0.1"]["validity"]
            f05 = _ci(v05) if v05["attainable"] else "no alcanzable"
            f10 = _ci(v10) if v10["attainable"] else "no alcanzable"
            if scen == "II":
                c3 = mm["recording_alarm_c3"]
                ufpr, dd, df = _cpf(c3["unit_fpr"]), _cpf(c3["detect_developing"]), _cpf(c3["detect_faulty"])
            else:
                ufpr, dd, df = (_cpf(ba["0.05"][k]) for k in ("unit_fpr", "detect_developing", "detect_faulty"))
            pr = b["paired"].get(m)
            dau = "—" if pr is None else _ci(pr["faulty"]["auroc_diff_p"])
            pf = pr["faulty"] if pr is not None else None
            mc = "—" if pf is None else f"{pf['mcnemar_b']}/{pf['mcnemar_c']}, {pf['mcnemar_p']:.3f}"
            L.append(f"| {NAMES[m]} | {mm['p_min']:.4f} | {f05} | {f10} | {ufpr} | {dd} | {df} | "
                     f"{_ci(mm['auroc_p']['faulty'])} | {_ci(mm['auroc_faulty'])} | {dau} | {mc} |")
        L += ["", "AUROC (p-valor): score = −log10 p conformal, la MISMA calibración para todos (principal; se satura "
              "en la p mínima). AUROC (score): score bruto (secundario; el combinado no tiene score bruto). "
              "ΔAUROC p positivo: el combinado es mejor. McNemar: b = el combinado alarma y el otro no; c = al revés.",
              ""]
        if scen == "II":
            c3 = b["methods"][CONFIG["primary"]]["recording_alarm_c3"]
            L += [f"C3: cada rodamiento se calibra con las grabaciones sanas completas de los otros "
                  f"{c3['n_cal_rec']} → p mínima alcanzable por grabación = {c3['p_min_rec']:.3f}.", ""]
        L += [f"**Severidad ordinal · {name}** (proporción de rodamientos con mediana sano < en desarrollo < fallo; "
              "NO es una severidad calibrada)", "", "| método | sobre el p-valor (principal) | sobre el score |",
              "|---|---|---|"]
        L += [f"| {NAMES[m]} | {_cpf(mm['severity_p'])} | {_cpf(mm['severity'])} |" for m, mm in b["methods"].items()]
        L.append("")
    return L


def identification_tables(c1: dict[str, Any], xgb: dict[str, Any], s2_main: dict[str, Any]) -> list[str]:
    L = ["### Identificación (Ottawa, rodamientos 1–10 y 16–20; alarma S1)", "",
         "| política | cobertura | precisión condicionada | 'siempre diagnosticar' | abstenciones por motivo |",
         "|---|---|---|---|---|"]

    def row(name: str, m: dict[str, Any]) -> str:
        reasons = ", ".join(f"{k} = {v}" for k, v in m["abstentions_by_reason"].items() if v)
        prec = "— (nada diagnosticado)" if not np.isfinite(m["precision"]["point"]) else _ci(m["precision"], "point")
        return (f"| {name} | {_ci(m['coverage'], 'point')} | {prec} | {_ci(m['always_precision'], 'point')} | "
                f"{reasons or '—'} |")

    L.append(row("S2 original (PROTOCOL_v2, publicado)", s2_main))
    L.append(row("S2 + C1 'any' (principal) — **no independiente**", c1["any"]["main"]))
    L.append(row("S2 + C1 'exclude' (secundaria) — **no independiente**", c1["exclude"]["main"]))
    x = xgb
    L += ["", f"**XGBoost source-only** (entrenado en CWRU; clases comunes normal / interna / externa; "
          f"rodamientos 1–10, n = {x['n_units']} rodamientos, {x['n_recordings']} grabaciones):", "",
          f"- exactitud (sin abstención): {_ci(x['xgb_accuracy'], 'point')}; predicciones: {x['xgb_pred_counts']}",
          f"- S2 'siempre diagnosticar' en las mismas grabaciones: {_ci(x['s2_always_accuracy'], 'point')}",
          f"- diferencia pareada (XGBoost − S2 siempre): {_ci(x['xgb_minus_s2_always'], 'point')}",
          f"- S2 con abstención en las mismas grabaciones: cobertura {x['s2_coverage']:.2f}, aciertos "
          f"{x['s2_precision_k_n'][0]}/{x['s2_precision_k_n'][1]}", ""]
    return L


def report(det: dict[str, Any], det_conf: dict[str, Any], c1: dict[str, Any], xgb: dict[str, Any],
           s2_main: dict[str, Any], v: tuple[str, list[str]], commit: str, src_info: dict[str, Any],
           figs: dict[str, str]) -> str:
    L = ["# Rotorscope · S3 — Referencias, score revisado, alarma calibrada, severidad y source-only (Ottawa)",
         "",
         f"Protocolo: `PROTOCOL.md` v3 (§S3), commit `{commit}`. IC 95 %: bootstrap por rodamiento (2000 réplicas, "
         f"semilla {CONFIG['seed']}) o Clopper-Pearson para proporciones de rodamientos.", "",
         f"## Veredicto: **{v[0]}**", "", *[f"- {r}" for r in v[1]], "",
         "## Detección", "", *detection_tables(det, "Análisis principal (rodamientos 1–10 y 16–20)"),
         *detection_tables(det_conf, "Confundidos: bola 11–15 (sano a 400 N, fallo a 0 N), aparte"),
         "## Identificación", "",
         "La regla C1 (armónicos del eje) se motivó al ver los errores de S2 en Ottawa: su re-evaluación aquí "
         "**no es independiente**. La prueba independiente será Paderborn (Paso 4). El resultado original de S2 sigue "
         "publicado en `results/s2/`.", "",
         "Consecuencia calculable solo con la geometría (declarada en PROTOCOL_v3 antes de evaluar): con tolerancia "
         "2 % y k = 1..10, en Ottawa las líneas 1–3× de BPFO (3,05·f_eje) y de BSF (1,99·f_eje) caen todas sobre "
         "armónicos del eje, y de BPFI (4,95·f_eje) solo queda la 3×. Con la regla 'any' toda grabación de Ottawa se "
         "abstiene.", "",
         *identification_tables(c1, xgb, s2_main),
         "## Referencia source-only", "",
         f"Entrenada en CWRU (12 kHz; ventanas de 2048 muestras; {src_info['n_train']} ventanas: "
         f"{src_info['class_counts']}); exactitud en el propio entrenamiento {src_info['train_accuracy']:.3f} (no es "
         "evidencia). En Ottawa se aplica sin adaptar, sobre la señal remuestreada a 12 kHz y en las mismas "
         "ventanas de 0,1 s (1200 muestras) que el resto: la diferencia de longitud de ventana y de unidades del "
         "sensor forma parte del cambio de dominio que esta referencia mide.", "",
         "## Figuras", "", *[f"- `{k}` — {d}" for k, d in figs.items()], "",
         "## Qué NO demuestra este resultado", "",
         "- n = 15 rodamientos en el análisis principal (5 por tipo de fallo); los IC son anchos.",
         "- Validación de nivel 1–2 (bancos de laboratorio, fallos acelerados o sembrados), no industrial.",
         "- La garantía conformal es marginal y por ventana (o por grabación en C3) bajo intercambiabilidad entre "
         "rodamientos sanos; no dice nada por máquina ni bajo cambio de condiciones.",
         "- Los scores no son probabilidades; la severidad ordinal no es una severidad calibrada.",
         "- La re-evaluación de S2 con C1 no es independiente.", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------------------------- figuras
def figures(det: dict[str, Any], out: Path) -> dict[str, str]:
    from rotorscope.viz import s3_auroc_figure, s3_recording_alarm_figure, s3_severity_figure

    names = {m: NAMES[m] for m in det["I"]["methods"]}
    s3_auroc_figure({s: {m: det[s]["methods"][m]["auroc_p"]["faulty"] for m in names} for s in ("I", "II")}, names,
                    out / "fig_auroc.png")
    s3_recording_alarm_figure({m: det["II"]["methods"][m]["recording_alarm_c3"] for m in names}, names,
                              out / "fig_recording_alarm.png")
    s3_severity_figure({s: {m: det[s]["methods"][m]["severity_p"] for m in names} for s in ("I", "II")}, names,
                       out / "fig_severity.png")
    return {"fig_auroc.png": "AUROC 'fallo' sobre p-valores por método, escenarios I y II (análisis principal)",
            "fig_recording_alarm.png": "alarma por grabación calibrada (C3), escenario II: falsas alarmas y detección",
            "fig_severity.png": "severidad ordinal sobre p-valores por método, escenarios I y II"}


def _strip(d: Any) -> Any:
    if isinstance(d, dict):
        return {k: _strip(v) for k, v in d.items() if k != "_units"}
    return d


def run_final(units: list[Unit], ottawa_root: Path, out: Path, commit: str, model: Any,
              src_info: dict[str, Any]) -> tuple[str, list[str]]:
    conf_ids = {f"ottawa-{b:02d}" for b in CONFIG["confounded_bearings"]}
    main_units = [u for u in units if u.id not in conf_ids]
    conf_units = [u for u in units if u.id in conf_ids]
    det = detection(main_units, CONFIG["methods"])
    det_conf = detection(conf_units, CONFIG["methods"])
    c1 = identification_c1(units, ottawa_root)
    s2m = json.loads((out.parent / "s2" / "metrics.json").read_text(encoding="utf-8"))
    xgb = identification_xgb(units, model, s2m["rows"])
    v = verdict(det)
    out.mkdir(parents=True, exist_ok=True)
    (out / "git_hash.txt").write_text(commit + "\n")
    (out / "config.yaml").write_text(yaml.safe_dump({**CONFIG, "s1_config": S1_CONFIG, "source_only": src_info},
                                                    allow_unicode=True), encoding="utf-8")
    metrics_out = {"verdict": v[0], "reasons": v[1], "detection_main": _strip(det), "detection_confounded":
                   _strip(det_conf), "identification_c1": c1, "identification_xgb": xgb, "source_only": src_info}
    # Decisión 4 (Paso 4): lo que es por ventana va a per_window.parquet; metrics.json, agregados y por unidad
    metrics_out, per_window = split_windows(metrics_out)
    write_per_window(per_window, out / "per_window.parquet")
    (out / "metrics.json").write_text(json.dumps(metrics_out, indent=1, ensure_ascii=False, default=float),
                                      encoding="utf-8")
    figs = figures(det, out)
    (out / "report.md").write_text(report(det, det_conf, c1, xgb, s2m["main"], v, commit, src_info, figs),
                                   encoding="utf-8")
    return v


def train_source(cwru_root: Path) -> tuple[Any, dict[str, Any]]:
    """XGBoost source-only entrenado con TODO CWRU (normal, interna, externa) y la semilla del protocolo."""
    from rotorscope.io import cwru
    from rotorscope.source_only import CLASSES, XGB_PARAMS, train, training_set

    X, y = training_set(cwru.load_all(cwru_root))
    model = train(X, y, CONFIG["seed"])
    acc = float(np.mean(model.predict(X) == y))
    info = {"n_train": len(y), "class_counts": {c: int(np.sum(y == i)) for i, c in enumerate(CLASSES)},
            "train_accuracy": acc, "params": XGB_PARAMS, "seed": CONFIG["seed"]}
    return model, info
