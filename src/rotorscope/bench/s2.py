"""S2: identificación del defecto con abstención (PROTOCOL.md §S2, PROTOCOL_v2).

- `calibrate_cwru`: elige z_min y m_min SOLO con CWRU (desarrollo).
- `run_final`: evaluación en Ottawa (solo se llama desde bench.final, que comprueba el protocolo).
"""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from rotorscope.bench.evaluate import CONFIG as S1_CONFIG
from rotorscope.bench.evaluate import scenario_I
from rotorscope.conformal import recording_alarm
from rotorscope.dsp import Array, envelope_spectrum, max_sk_band
from rotorscope.identify import ABSTAIN, REASONS, Policy, always_diagnose, identify, is_clipped
from rotorscope.io import Recording, cwru, ottawa
from rotorscope.physics import BearingGeometry, DefectEvidence, evidence
from rotorscope.stats import bootstrap_units

CONFIG: dict[str, Any] = {
    "protocol": "PROTOCOL.md v2 (S2)",
    "seed": 20261118,
    "z_min": 25.0,  # fijado con CWRU (results/dev/s2_calibration.json), antes de evaluar en Ottawa
    "m_min": 5.0,
    "n_boot": 2000,
    "tol": 0.02,
    "f_max_env": 1000.0,
    "z_grid": [float(z) for z in np.arange(1.0, 60.01, 0.5)],
    "m_grid": [0.0, 1.0, 2.0, 5.0, 10.0, 15.0, 20.0, 30.0],
    "cwru_min_precision": 0.90,
    "min_coverage": 0.30,
    "sweep_z": [float(z) for z in np.arange(0.0, 150.01, 0.5)],
    "confounded_bearings": [11, 12, 13, 14, 15],
    "states": ["developing", "faulty"],
}


@dataclass
class RecEvidence:
    freqs: Array
    spec: Array
    band: tuple[float, float]
    by_geom: dict[str, dict[str, DefectEvidence]]
    clipped: bool


def envelope_of(rec: Recording) -> tuple[Array, Array, tuple[float, float]]:
    """Espectro de envolvente de la grabación COMPLETA en la banda de máxima SK, hasta f_max_env."""
    band = max_sk_band(rec.signal, rec.fs)
    f, a = envelope_spectrum(rec.signal, rec.fs, band)
    sel = f <= CONFIG["f_max_env"]
    return f[sel], a[sel], band


def recording_evidence(rec: Recording, geoms: dict[str, BearingGeometry], policy_clip: float,
                       shaft_k_max: int = 0, f_shaft: float | None = None,
                       sigma_f: float | None = None) -> RecEvidence:
    """Espectro de envolvente de la grabación COMPLETA en la banda de máxima SK, y evidencia con cada geometría.
    Por defecto f_eje = velocidad registrada; PROTOCOL_v4 pasa f_eje estimada y σ_f (tolerancia física de C1)."""
    rpm = rec.meta["rpm"]
    assert isinstance(rpm, float)
    fsh = rpm / 60.0 if f_shaft is None else f_shaft
    f, a, band = envelope_of(rec)
    ev = {name: evidence(a, f, fsh, g, CONFIG["tol"], shaft_k_max, sigma_f) for name, g in geoms.items()}
    return RecEvidence(f, a, band, ev, is_clipped(rec.signal, policy_clip))


def _row(uid: str, state: str, truth: str, alarm: bool, rpm: float, fs: float, re_: RecEvidence,
         geoms: dict[str, BearingGeometry], policy: Policy) -> dict[str, Any]:
    d = identify(re_.by_geom, geoms, policy, alarm=alarm, rpm=rpm, fs=fs, clipped=re_.clipped)
    return {"unit": uid, "state": state, "truth": truth, "alarm": alarm, "rpm": rpm, "pred": d.defect,
            "reasons": d.reasons, "always": always_diagnose(re_.by_geom),
            "scores": {g: {k: round(v, 3) for k, v in r} for g, r in d.ranking.items()},
            "band": [round(b) for b in re_.band]}


def _coverage_precision(rows: list[dict[str, Any]]) -> tuple[float, float]:
    n = len(rows)
    covered = [r for r in rows if r["pred"] != ABSTAIN]
    cov = len(covered) / n if n else float("nan")
    prec = sum(r["pred"] == r["truth"] for r in covered) / len(covered) if covered else float("nan")
    return cov, prec


def _apply(rows: list[dict[str, Any]], evs: list[RecEvidence], geoms: dict[str, BearingGeometry],
           policy: Policy, fs: list[float]) -> list[dict[str, Any]]:
    return [_row(r["unit"], r["state"], r["truth"], r["alarm"], r["rpm"], f, e, geoms, policy)
            for r, e, f in zip(rows, evs, fs, strict=True)]


# ----------------------------------------------------------------------------------------------- CWRU (desarrollo)
def calibrate_cwru(root: Path, shaft_k_max: int = 0, overlap_rule: str = "none",
                   estimated_speed: bool = False, seed: int = 20261118, physical: bool = True) -> dict[str, Any]:
    """Regla fijada de antemano: máxima cobertura con precisión ≥ 0,90 en CWRU; empate → mayor z_min y m_min.
    Si ningún par llega a 0,90: el de mayor precisión con cobertura ≥ 0,30. Con shaft_k_max/overlap_rule se calibra
    la variante con la regla C1 (PROTOCOL_v3). Con estimated_speed (PROTOCOL_v4) f_eje = f̂ del espectro y el solape
    se decide con la tolerancia física (σ_f por bootstrap de segmentos); con physical=False, con el 2 % fijo."""
    from rotorscope.speed import estimate_shaft_frequency

    geoms = {"cwru": cwru.GEOMETRY}
    recs = [r for r in cwru.load_all(root) if r.meta["state"] == "fault"]
    if estimated_speed:
        ests = [estimate_shaft_frequency(r.signal, r.fs, float(r.meta["rpm"]) / 60.0, seed=seed)  # type: ignore[arg-type]
                for r in recs]
        evs = [recording_evidence(r, geoms, 1e-4, shaft_k_max, e.f_hat, e.sigma_f if physical else None)
               for r, e in zip(recs, ests, strict=True)]
    else:
        evs = [recording_evidence(r, geoms, 1e-4, shaft_k_max) for r in recs]
    base = [{"unit": str(r.meta["bearing_id"]), "state": "fault", "truth": str(r.meta["fault_type"]), "alarm": True,
             "rpm": float(r.meta["rpm"]), } for r in recs]  # type: ignore[arg-type]
    fs = [r.fs for r in recs]
    grid = []
    for z in CONFIG["z_grid"]:
        for m in CONFIG["m_grid"]:
            cov, prec = _coverage_precision(_apply(base, evs, geoms, Policy(z, m, overlap_rule=overlap_rule), fs))
            grid.append({"z_min": z, "m_min": m, "coverage": cov, "precision": prec})
    ok = [g for g in grid if np.isfinite(g["precision"]) and g["precision"] >= CONFIG["cwru_min_precision"]]
    if ok:
        best = max(ok, key=lambda g: (g["coverage"], g["z_min"], g["m_min"]))
        rule = "máx. cobertura con precisión ≥ 0,90"
    else:
        ok = [g for g in grid if g["coverage"] >= CONFIG["min_coverage"] and np.isfinite(g["precision"])]
        best = max(ok, key=lambda g: (g["precision"], g["z_min"], g["m_min"]))
        rule = "ningún par con precisión ≥ 0,90 → máx. precisión con cobertura ≥ 0,30"
    rows = _apply(base, evs, geoms, Policy(best["z_min"], best["m_min"], overlap_rule=overlap_rule), fs)
    return {"chosen": best, "rule": rule, "n_recordings": len(rows), "grid": grid,
            "rows": [{k: r[k] for k in ("unit", "truth", "pred", "reasons", "always")} for r in rows]}


# ----------------------------------------------------------------------------------------------- Ottawa (final)
def _by_unit(rows: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    units: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        units.setdefault(r["unit"], []).append(r)
    return list(units.values())


def _flat(units: Any) -> list[dict[str, Any]]:
    return [r for u in units for r in u]


def _boot(units: list[list[dict[str, Any]]], fn: Any) -> dict[str, float]:
    point, lo, hi = bootstrap_units(units, lambda us: fn(_flat(us)), n_boot=CONFIG["n_boot"], seed=CONFIG["seed"])
    return {"point": point, "lo": lo, "hi": hi, "n_units": len(units)}


def summarize(rows: list[dict[str, Any]], evs: list[RecEvidence], fs: list[float],
              geoms: dict[str, BearingGeometry], policy: Policy) -> dict[str, Any]:
    units = _by_unit(rows)
    cov = _boot(units, lambda rs: _coverage_precision(rs)[0])
    prec = _boot(units, lambda rs: _coverage_precision(rs)[1])
    always = _boot(units, lambda rs: float(np.mean([r["always"] == r["truth"] for r in rs])))
    diff = _boot(units, lambda rs: _coverage_precision(rs)[1] - float(np.mean([r["always"] == r["truth"]
                                                                                for r in rs])))
    reasons = {k: sum(k in r["reasons"] for r in rows) for k in REASONS}
    labels = ["inner", "outer", "ball", "cage"]
    confusion = {t: {p: sum(r["truth"] == t and r["pred"] == p for r in rows) for p in labels} for t in labels}
    sweep = []
    for z in CONFIG["sweep_z"]:
        c, p = _coverage_precision(_apply(rows, evs, geoms, dataclasses.replace(policy, z_min=z), fs))
        sweep.append({"z_min": z, "coverage": c, "risk": 1 - p if np.isfinite(p) else float("nan")})
    by_state = {s: dict(zip(("coverage", "precision"),
                            _coverage_precision([r for r in rows if r["state"] == s]), strict=True))
                for s in CONFIG["states"]}
    return {"n_recordings": len(rows), "n_units": len(units), "coverage": cov, "precision": prec,
            "always_precision": always, "precision_minus_always": diff, "abstentions_by_reason": reasons,
            "n_abstained": sum(r["pred"] == ABSTAIN for r in rows), "confusion_non_abstained": confusion,
            "by_state": by_state, "risk_coverage": sweep}


def verdict(main: dict[str, Any]) -> tuple[str, list[str]]:
    """PROTOCOL.md §S2: GO si cobertura ≥ 0,30, precisión > 'siempre diagnosticar' (punto) y el IC 95 % pareado de
    la diferencia tiene límite inferior ≥ 0. En otro caso, REVISAR."""
    cov, prec, alw, diff = (main[k] for k in ("coverage", "precision", "always_precision", "precision_minus_always"))
    reasons = [f"cobertura = {cov['point']:.3f} [{cov['lo']:.3f}, {cov['hi']:.3f}] (mínimo 0,30)",
               f"precisión condicionada = {prec['point']:.3f} [{prec['lo']:.3f}, {prec['hi']:.3f}]",
               f"'siempre diagnosticar' = {alw['point']:.3f} [{alw['lo']:.3f}, {alw['hi']:.3f}]",
               f"diferencia pareada = {diff['point']:.3f} [{diff['lo']:.3f}, {diff['hi']:.3f}]"]
    if not np.isfinite(cov["point"]) or cov["point"] < CONFIG["min_coverage"]:
        return "REVISAR", [*reasons, "cobertura operativa < 0,30: la política no es válida"]
    if np.isfinite(diff["point"]) and diff["point"] > 0 and diff["lo"] >= 0:
        return "GO", reasons
    return "REVISAR", [*reasons, "la precisión condicionada no supera a 'siempre diagnosticar' con IC ≥ 0"]


def _fmt(d: dict[str, float]) -> str:
    return f"{d['point']:.3f} [{d['lo']:.3f}, {d['hi']:.3f}]"


def _state_line(m: dict[str, Any]) -> str:
    parts = []
    for s, d in m["by_state"].items():
        p = f"{d['precision']:.2f}" if np.isfinite(d["precision"]) else "— (nada diagnosticado)"
        parts.append(f"{s}: cobertura {d['coverage']:.2f}, precisión {p}")
    return "Por estado: " + "; ".join(parts)


def report(main: dict[str, Any], conf: dict[str, Any], v: tuple[str, list[str]], commit: str,
           rows_main: list[dict[str, Any]], rows_conf: list[dict[str, Any]], figs: dict[str, str]) -> str:
    L = ["# Rotorscope · S2 — Identificación con abstención en Ottawa (test)", "",
         f"Protocolo: `PROTOCOL.md` v2 (§S2), commit `{commit}`. Política operativa fijada con CWRU: z_min = "
         f"{CONFIG['z_min']}, m_min = {CONFIG['m_min']}. Espectro de envolvente de la grabación completa (10 s, "
         "resolución 0,1 Hz) en la banda de máxima curtosis espectral. Evidencia con las DOS geometrías candidatas "
         "(6203ZZ, catálogo NSK; FAFNIR 203KD, artículo del dataset); solo se diagnostica si ambas coinciden. "
         f"IC 95 %: bootstrap por rodamiento ({CONFIG['n_boot']} réplicas, semilla {CONFIG['seed']}).", "",
         f"## Veredicto: **{v[0]}**", "", *[f"- {r}" for r in v[1]], ""]
    sections = (("Análisis principal (rodamientos 1–10 y 16–20)", main, rows_main),
                ("Confundidos: rodamientos de bola 11–15 (sano a 400 N, fallo a 0 N)", conf, rows_conf))
    for title, m, rows in sections:
        reasons = ", ".join(f"{k} = {n}" for k, n in m["abstentions_by_reason"].items() if n) or "ninguno"
        L += [f"## {title}", "",
              f"n = {m['n_units']} rodamientos, {m['n_recordings']} grabaciones ('en desarrollo' + 'fallo'). "
              "El n por clase es pequeño (5 rodamientos por tipo de fallo): dilo al leer cualquier cifra.", "",
              "| métrica | valor [IC 95 %] |", "|---|---|",
              f"| cobertura | {_fmt(m['coverage'])} |", f"| precisión condicionada | {_fmt(m['precision'])} |",
              f"| precisión 'siempre diagnosticar' (cobertura 1) | {_fmt(m['always_precision'])} |",
              f"| diferencia pareada (política − siempre) | {_fmt(m['precision_minus_always'])} |", "",
              _state_line(m), "",
              f"Abstenciones: {m['n_abstained']}/{m['n_recordings']}. Por motivo (una grabación puede tener varios): "
              f"{reasons}.", "",
              "Matriz de confusión de lo NO abstenido (filas = verdad, columnas = diagnóstico):", "",
              "| verdad / diagnóstico | inner | outer | ball | cage |", "|---|---|---|---|---|"]
        for t, row in m["confusion_non_abstained"].items():
            L.append(f"| {t} | " + " | ".join(str(row[p]) for p in ("inner", "outer", "ball", "cage")) + " |")
        L += ["", "<details><summary>Detalle por grabación</summary>", "",
              "| rodamiento | estado | verdad | alarma S1 | diagnóstico | motivos | siempre | banda Hz |",
              "|---|---|---|---|---|---|---|---|"]
        for r in rows:
            L.append(f"| {r['unit']} | {r['state']} | {r['truth']} | {'sí' if r['alarm'] else 'no'} | {r['pred']} | "
                     f"{', '.join(r['reasons']) or '—'} | {r['always']} | {r['band'][0]}–{r['band'][1]} |")
        L += ["", "</details>", ""]
    L += ["## Figuras", "", *[f"- `{f}` — {d}" for f, d in figs.items()], "",
          "## Qué NO demuestra este resultado", "",
          "- n = 15 rodamientos (5 por tipo de fallo) en el análisis principal: los IC son anchos y la precisión por "
          "clase no se puede estimar con fiabilidad.",
          "- Las dos geometrías candidatas son casi idénticas (BPFO 3,053 frente a 3,050 × f_eje) porque la del FAFNIR "
          "203KD sale del artículo del dataset, no de un catálogo: la regla de las dos geometrías apenas protege "
          "frente a un modelo de rodamiento mal asignado.",
          "- Los umbrales se fijaron en CWRU (defectos sembrados por electroerosión, otro banco, 4 cargas de los "
          "mismos rodamientos). Esto es validación de nivel 1–2, no industrial.",
          "- Los scores son z frente al suelo local del espectro de envolvente; no son probabilidades.",
          "- Los fallos de Ottawa se aceleraron y el estado 'fallo' es severo.", ""]
    return "\n".join(L)


def ottawa_rows(units: list[Any], ottawa_root: Path, policy: Policy,
                shaft_k_max: int = 0) -> tuple[list[dict[str, Any]], list[RecEvidence], list[float]]:
    """Ottawa: alarma S1 (escenario I, α = 0,05, detector congelado) → evidencia con las dos geometrías →
    identificación, para los 20 rodamientos (en desarrollo y fallo)."""
    geoms = ottawa.GEOMETRIES
    s1 = {r.id: r for r in scenario_I(units, "rotorscope")}
    a_op, k = S1_CONFIG["alpha_operational"], S1_CONFIG["alarm_k"]
    files = ottawa.find_files(ottawa_root)
    rows, evs, fss = [], [], []
    for b in range(1, 21):
        uid = f"ottawa-{b:02d}"
        for s, state in ((1, "developing"), (2, "faulty")):
            rec = ottawa.load(files[(b, s)])
            re_ = recording_evidence(rec, geoms, policy.clip_fraction, shaft_k_max)
            alarm = recording_alarm(s1[uid].p[state], a_op, k)
            rpm = rec.meta["rpm"]
            assert isinstance(rpm, float)
            rows.append(_row(uid, state, ottawa.BEARING_FAULT[b], alarm, rpm, rec.fs, re_, geoms, policy))
            evs.append(re_)
            fss.append(rec.fs)
    return rows, evs, fss


def split_main(rows: list[dict[str, Any]]) -> tuple[list[int], list[int]]:
    """Índices del análisis principal y de los confundidos (bola 11–15)."""
    conf_ids = {f"ottawa-{b:02d}" for b in CONFIG["confounded_bearings"]}
    return ([i for i, r in enumerate(rows) if r["unit"] not in conf_ids],
            [i for i, r in enumerate(rows) if r["unit"] in conf_ids])


def run_final(units: list[Any], ottawa_root: Path, out: Path, commit: str) -> tuple[str, list[str]]:
    """Ottawa: alarma S1 (escenario I, α = 0,05, detector congelado) → evidencia con las dos geometrías →
    identificación. Escribe results/s2/."""
    geoms = ottawa.GEOMETRIES
    policy = Policy(CONFIG["z_min"], CONFIG["m_min"])
    rows, evs, fss = ottawa_rows(units, ottawa_root, policy)
    idx_main, idx_conf = split_main(rows)

    def pick(idx: list[int]) -> tuple[list[dict[str, Any]], list[RecEvidence], list[float]]:
        return [rows[i] for i in idx], [evs[i] for i in idx], [fss[i] for i in idx]

    main = summarize(*pick(idx_main), geoms, policy)
    conf = summarize(*pick(idx_conf), geoms, policy)
    v = verdict(main)
    out.mkdir(parents=True, exist_ok=True)
    (out / "git_hash.txt").write_text(commit + "\n")
    cfg = {k_: v_ for k_, v_ in CONFIG.items() if k_ not in ("z_grid", "m_grid", "sweep_z")}
    cfg["geometries"] = {n: dict(g.__dict__) for n, g in geoms.items()}
    (out / "config.yaml").write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")
    (out / "metrics.json").write_text(json.dumps({"verdict": v[0], "reasons": v[1], "main": main, "confounded": conf,
                                                  "rows": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
    figs = figures(main, rows, idx_main, lambda i: evs[i], out)
    (out / "report.md").write_text(report(main, conf, v, commit, [rows[i] for i in idx_main],
                                          [rows[i] for i in idx_conf], figs), encoding="utf-8")
    return v


def figures(main: dict[str, Any], rows: list[dict[str, Any]], idx_main: list[int],
            ev_of: Callable[[int], RecEvidence], out: Path) -> dict[str, str]:
    """Curva riesgo-cobertura y tres casos (acierto, abstención, error): el primero de cada tipo por orden de
    rodamiento y estado (regla fijada en PROTOCOL.md). Devuelve {fichero: descripción}."""
    from rotorscope.viz import DEFECT_ES, STATE_ES, identification_figure, reasons_es, risk_coverage_figure

    figs = {"fig_risk_coverage.png": "curva riesgo-cobertura (barrido de z_min con m_min fijo), análisis principal"}
    risk_coverage_figure(main["risk_coverage"], main["coverage"]["point"], 1 - main["precision"]["point"],
                         1 - main["always_precision"]["point"], out / "fig_risk_coverage.png", CONFIG["min_coverage"])
    cases: dict[str, Callable[[dict[str, Any]], bool]] = {
        "hit": lambda r: r["pred"] == r["truth"], "abstention": lambda r: r["pred"] == ABSTAIN,
        "error": lambda r: r["pred"] not in (ABSTAIN, r["truth"])}
    for name, cond in cases.items():
        i = next((j for j in idx_main if cond(rows[j])), None)
        if i is None:
            figs[f"fig_{name}.png"] = "no hay ningún caso de este tipo (figura no generada)"
            continue
        r = rows[i]
        shown = [r["pred"]] if r["pred"] != ABSTAIN else list(r["scores"]["6203ZZ"])[:2]
        desc = (f"{r['unit']} · {r['state']} · verdad: {r['truth']} · diagnóstico: {r['pred']}"
                + (f" ({', '.join(r['reasons'])})" if r["reasons"] else ""))
        title = (f"¿Qué pieza falla? Rodamiento {int(r['unit'].split('-')[1])} (Ottawa, "
                 f"{STATE_ES[r['state']]})\nAvería real: {DEFECT_ES[r['truth']]} · Rotorscope dice: "
                 f"{DEFECT_ES[r['pred']]}" + (f"\nMotivo: {reasons_es(r['reasons'])}" if r["reasons"] else ""))
        ev = ev_of(i)
        identification_figure(ev.freqs, ev.spec, ev.by_geom, shown, r["rpm"] / 60.0, title,
                              out / f"fig_{name}.png")
        figs[f"fig_{name}.png"] = desc
    return figs


def replot(ottawa_root: Path, out: Path) -> None:
    """Solo presentación: rehace las figuras de results/s2 desde metrics.json. Los espectros de los tres casos se
    recalculan (deterministas) y sus puntuaciones se comprueban contra metrics.json."""
    m = json.loads((out / "metrics.json").read_text(encoding="utf-8"))
    rows = m["rows"]
    conf_ids = {f"ottawa-{b:02d}" for b in CONFIG["confounded_bearings"]}
    idx_main = [i for i, r in enumerate(rows) if r["unit"] not in conf_ids]
    files = ottawa.find_files(ottawa_root)
    policy = Policy(CONFIG["z_min"], CONFIG["m_min"])

    def ev_of(i: int) -> RecEvidence:
        r = rows[i]
        rec = ottawa.load(files[(int(r["unit"].split("-")[1]), 1 if r["state"] == "developing" else 2)])
        ev = recording_evidence(rec, ottawa.GEOMETRIES, policy.clip_fraction)
        for g, sc in r["scores"].items():
            for d, v in sc.items():
                assert abs(round(ev.by_geom[g][d].score, 3) - v) < 1e-6, f"{r['unit']} {g} {d}: no coincide"
        return ev

    figures(m["main"], rows, idx_main, ev_of, out)
