"""S4: Paderborn — banco independiente, daños reales y artificiales, cambio de condiciones (PROTOCOL.md §S4).

Solo `run_final` toca Paderborn y Ottawa (llamado desde bench.final, que comprueba el protocolo). Las funciones de
evaluación son genéricas y se prueban con datos sintéticos.

Unidad independiente = el rodamiento. Una "medición" son ≈ 4 s (20 por rodamiento y condición). IC 95 % por bootstrap
jerárquico: rodamientos con reemplazo y, dentro de cada uno, mediciones con reemplazo.
"""

from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy import stats as sst

from rotorscope.bench import s2
from rotorscope.bench.baselines import METHODS_S3, score_sets
from rotorscope.bench.evaluate import bonferroni
from rotorscope.bench.persist import write_per_window
from rotorscope.conformal import min_p, p_values
from rotorscope.dsp import Array
from rotorscope.features import WindowStats, concat, raw_window_stats
from rotorscope.identify import Policy, always_diagnose, identify, is_clipped
from rotorscope.io import paderborn
from rotorscope.physics import evidence
from rotorscope.speed import SpeedEstimate, estimate_shaft_frequency
from rotorscope.stats import auroc, clopper_pearson, mcnemar_exact

CONFIG: dict[str, Any] = {
    "protocol": "PROTOCOL.md v4 (S4)",
    "seed": 20261118,
    "win_s": 0.1,
    "alphas": [0.01, 0.05, 0.10],
    "alpha_op": 0.05,
    "methods": METHODS_S3,
    "primary": "combo",
    "reference": "rms",
    "conditions": list(paderborn.CONDITIONS),
    "primary_condition": "N15_M07_F10",
    "baseline_bearings": ["K001"],
    "calibration_bearings": ["K002", "K003"],
    "test_healthy": ["K004", "K005", "K006"],
    "C_blocks": {"baseline": [1, 10], "calibration": [11, 15], "test": [16, 20]},
    "majority": 0.5,  # rodamiento detectado si alarma en ≥ 50 % de sus mediciones (secundario)
    "n_boot": 2000,
    "noninferiority_margin": 0.05,
    "min_detection_nogo": 0.50,
    "shaft_k_max": 10,
    "speed_rel_window": 0.05,
    "speed_seg_s": 1.0,
    "speed_boot": 200,
    # Umbrales de identificación recalibrados SOLO con CWRU (results/dev/s4_calibration.json), antes de evaluar
    "c1_thresholds": {"physical": {"z_min": 25.0, "m_min": 5.0}, "fixed2pct": {"z_min": 25.0, "m_min": 5.0}},
    "min_coverage": 0.30,
    "severity_methods": ["rms", "rotorscope"],
}
NAMES = {"combo3": "Rotorscope v5 (RMS + Mahalanobis + envolvente SK)",
         "rotorscope": "Mahalanobis S1", "rms": "RMS relativo", "combo": "Bonferroni (RMS + Mahalanobis)",
         "kurtosis": "curtosis", "env_sk": "envolvente (banda por SK)", "env_fixed": "envolvente (banda fija)",
         "xgb_source": "XGBoost source-only"}
GROUPS = {"artificial": list(paderborn.ARTIFICIAL), "real": list(paderborn.REAL)}


# ----------------------------------------------------------------------------------------------- mediciones
@dataclass
class Meas:
    code: str
    cond: str
    n: int
    stats: WindowStats
    meta: dict[str, Any]
    speed: SpeedEstimate | None = None
    env: tuple[Array, Array, tuple[float, float]] | None = None  # (frecuencias, amplitudes, banda)
    clipped: bool = False


_MODEL: Any = None


def _init_worker(model: Any) -> None:
    global _MODEL
    _MODEL = model
    np.seterr(all="ignore")


def process_measurement(path: str, with_envelope: bool) -> Meas:
    """Todo lo que se calcula una vez por medición: estadísticos por ventana (detección), f̂ y σ_f, y el espectro de
    envolvente de la medición completa (identificación; solo rodamientos dañados)."""
    from rotorscope.source_only import abnormality

    rec = paderborn.load(Path(path))
    f_reg = float(rec.meta["rpm"]) / 60.0  # type: ignore[arg-type]
    st = raw_window_stats(rec.signal, rec.fs, f_reg, CONFIG["win_s"])
    if _MODEL is not None:
        st.src_score = abnormality(_MODEL, st.tf9)
    est = estimate_shaft_frequency(rec.signal, rec.fs, f_reg, CONFIG["speed_rel_window"], CONFIG["speed_seg_s"],
                                   CONFIG["speed_boot"], CONFIG["seed"])
    env = s2.envelope_of(rec) if with_envelope else None
    meta = {k: v for k, v in rec.meta.items()}
    return Meas(str(rec.meta["code"]), str(rec.meta["condition"]), int(rec.meta["measurement"]),  # type: ignore[call-overload]
                st, meta, est, env, is_clipped(rec.signal, 1e-4))


def load_all(root: Path, model: Any, workers: int | None = None) -> dict[tuple[str, str, int], Meas]:
    files = paderborn.find_files(root)
    keys = sorted(k for k in files if k not in paderborn.UNREADABLE)
    # Un hilo de BLAS por proceso: con 11 procesos × 12 hilos OpenBLAS se quedaba sin memoria (16 GB). Los procesos
    # hijos heredan estas variables antes de importar numpy. Solo cambia el reparto del cálculo, no los resultados.
    for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[var] = "1"
    workers = workers or max(1, min(6, (os.cpu_count() or 2) - 1))
    with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(model,)) as ex:
        futs = {k: ex.submit(process_measurement, str(files[k]), k[0] not in paderborn.HEALTHY) for k in keys}
        return {k: f.result() for k, f in futs.items()}


# ----------------------------------------------------------------------------------------------- evaluación
@dataclass
class MeasResult:
    code: str
    cond: str
    n: int
    p_win: Array
    s_win: Array
    p_meas: float
    s_meas: float  # mediana del score de sus ventanas (NaN para el combinado: no tiene score bruto)


@dataclass
class ConfigResult:
    method: str
    n_cal_win: int
    n_cal_meas: int
    results: list[MeasResult] = field(default_factory=list)


def method_p_min(method: str, n_cal: int) -> float:
    return min(1.0, {"combo": 2.0, "combo3": 3.0}.get(method, 1.0) * min_p(n_cal))


def evaluate(method: str, base: list[Meas], cal: list[Meas], tests: list[Meas],
             allowed: Array | None = None) -> ConfigResult:
    """Línea base = ventanas de `base`; calibración conformal por ventana = ventanas de `cal`; calibración por
    medición = mediana del score de cada medición de `cal`. p-valores por ventana y por medición de cada test.
    `allowed`: bandas de envolvente permitidas (PROTOCOL_v5 b); None = todas (S4)."""
    if method == "combo3":  # PROTOCOL_v5 d: Bonferroni de Mahalanobis, RMS relativo y env_sk
        parts = [evaluate(m, base, cal, tests, allowed) for m in ("rotorscope", "rms", "env_sk")]
        out = ConfigResult("combo3", parts[0].n_cal_win, parts[0].n_cal_meas)
        for group in zip(*(r.results for r in parts), strict=True):
            pw = np.minimum(1.0, 3.0 * np.min(np.vstack([g.p_win for g in group]), axis=0))
            pm = float(min(1.0, 3.0 * min(g.p_meas for g in group)))
            g0 = group[0]
            out.results.append(MeasResult(g0.code, g0.cond, g0.n, pw, -np.log10(pw), pm, float("nan")))
        return out
    if method == "combo":  # Bonferroni de Mahalanobis y RMS relativo, por ventana y por medición
        a, b = evaluate("rotorscope", base, cal, tests), evaluate("rms", base, cal, tests)
        out = ConfigResult("combo", a.n_cal_win, a.n_cal_meas)
        for ra, rb in zip(a.results, b.results, strict=True):
            pw = bonferroni(ra.p_win, rb.p_win)
            pm = float(min(1.0, 2.0 * min(ra.p_meas, rb.p_meas)))
            out.results.append(MeasResult(ra.code, ra.cond, ra.n, pw, -np.log10(pw), pm, float("nan")))
        return out
    sets = score_sets(method, concat([m.stats for m in base]), [m.stats for m in cal] + [m.stats for m in tests],
                      seed=CONFIG["seed"], allowed=allowed)
    s_cal, s_test = sets[: len(cal)], sets[len(cal):]
    cal_win = np.concatenate(s_cal)
    cal_meas = np.array([np.median(s) for s in s_cal])
    out = ConfigResult(method, len(cal_win), len(cal_meas))
    for m, s in zip(tests, s_test, strict=True):
        med = float(np.median(s))
        out.results.append(MeasResult(m.code, m.cond, m.n, p_values(cal_win, s), np.asarray(s, dtype=np.float64),
                                      float(p_values(cal_meas, np.array([med]))[0]), med))
    return out


def _sel(meas: dict[tuple[str, str, int], Meas], codes: list[str], cond: str,
         nrange: tuple[int, int] | None = None) -> list[Meas]:
    return [m for (c, k, n), m in sorted(meas.items()) if c in codes and k == cond
            and (nrange is None or nrange[0] <= n <= nrange[1])]


def _test_codes() -> list[str]:
    return list(CONFIG["test_healthy"]) + GROUPS["artificial"] + GROUPS["real"]


# ----------------------------------------------------------------------------------------------- bootstrap
_IDX_CACHE: dict[tuple[tuple[int, ...], int], list[tuple[Array, Array]]] = {}


def nested_indices(sizes: tuple[int, ...], seed: int) -> list[tuple[Array, Array]]:
    """Réplicas del bootstrap jerárquico: rodamientos con reemplazo y mediciones con reemplazo dentro de cada uno.
    Devuelve (índices sobre el vector aplanado, pesos 1/(G·n_g)) para la media de medias. Misma semilla y tamaños →
    mismas réplicas (comparaciones pareadas entre métodos)."""
    key = (sizes, seed)
    if key not in _IDX_CACHE:
        rng = np.random.default_rng(seed)
        off = np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(int)
        G = len(sizes)
        reps = []
        for _ in range(CONFIG["n_boot"]):
            gs = rng.integers(0, G, G)
            idx = np.concatenate([off[g] + rng.integers(0, sizes[g], sizes[g]) for g in gs])
            w = np.concatenate([np.full(sizes[g], 1.0 / (G * sizes[g])) for g in gs])
            reps.append((idx, w))
        _IDX_CACHE[key] = reps
    return _IDX_CACHE[key]


def mean_of_means(groups: list[Array]) -> dict[str, float]:
    """Media (por rodamiento) de la media por medición, con IC por bootstrap jerárquico."""
    groups = [np.asarray(g, dtype=np.float64) for g in groups if len(g)]
    if not groups:
        return {"mean": float("nan"), "lo": float("nan"), "hi": float("nan"), "n_units": 0}
    flat = np.concatenate(groups)
    reps = np.array([np.sum(flat[i] * w) for i, w in nested_indices(tuple(len(g) for g in groups), CONFIG["seed"])])
    point = float(np.mean([g.mean() for g in groups]))
    return {"mean": point, "lo": float(np.quantile(reps, 0.025)), "hi": float(np.quantile(reps, 0.975)),
            "n_units": len(groups), "n_meas": int(flat.size)}


def auroc_boot(neg: list[Array], pos: list[Array], neg2: list[Array] | None = None,
               pos2: list[Array] | None = None) -> dict[str, float]:
    """AUROC agrupado (sanos frente a dañados, por medición) con bootstrap jerárquico estratificado (rodamientos
    sanos y dañados por separado). Con neg2/pos2: diferencia pareada AUROC(1) − AUROC(2) con las MISMAS réplicas."""
    nf, pf = np.concatenate(neg), np.concatenate(pos)
    ri = nested_indices(tuple(len(g) for g in neg), CONFIG["seed"])
    rj = nested_indices(tuple(len(g) for g in pos), CONFIG["seed"] + 1)

    def stat(a: Array, b: Array) -> float:
        return auroc(a, b)

    if neg2 is None or pos2 is None:
        point = stat(nf, pf)
        reps = np.array([stat(nf[i], pf[j]) for (i, _), (j, _) in zip(ri, rj, strict=True)])
    else:
        nf2, pf2 = np.concatenate(neg2), np.concatenate(pos2)
        point = stat(nf, pf) - stat(nf2, pf2)
        reps = np.array([stat(nf[i], pf[j]) - stat(nf2[i], pf2[j]) for (i, _), (j, _) in zip(ri, rj, strict=True)])
    reps = reps[np.isfinite(reps)]
    if reps.size == 0:
        return {"mean": float(point), "lo": float("nan"), "hi": float("nan")}
    return {"mean": float(point), "lo": float(np.quantile(reps, 0.025)), "hi": float(np.quantile(reps, 0.975))}


def _cp(k: int, n: int) -> dict[str, float]:
    lo, hi = clopper_pearson(k, n)
    return {"k": k, "n": n, "rate": k / n if n else float("nan"), "lo": lo, "hi": hi}


# ----------------------------------------------------------------------------------------------- métricas
def _by_code(res: ConfigResult) -> dict[str, list[MeasResult]]:
    out: dict[str, list[MeasResult]] = {}
    for r in res.results:
        out.setdefault(r.code, []).append(r)
    return out


def config_metrics(res: ConfigResult, with_detection: bool = True,
                   null_codes: list[str] | None = None, per_bearing: bool = True) -> dict[str, Any]:
    """Validez por ventana (α = 0,01; 0,05; 0,10), FPR por medición, detección por medición (artificial y real),
    AUROC por medición y resumen por rodamiento. La validez se mide en `null_codes` (por defecto, los sanos)."""
    a_op = CONFIG["alpha_op"]
    by = _by_code(res)
    healthy = [c for c in by if c in (null_codes if null_codes is not None else paderborn.HEALTHY)]
    out: dict[str, Any] = {"method": res.method, "n_cal_windows": res.n_cal_win, "n_cal_measurements": res.n_cal_meas,
                           "p_min_window": method_p_min(res.method, res.n_cal_win),
                           "p_min_measurement": method_p_min(res.method, res.n_cal_meas), "validity": {}}
    for a in CONFIG["alphas"]:
        v = mean_of_means([np.array([np.mean(r.p_win < a) for r in by[c]]) for c in healthy])
        v["attainable"] = bool(out["p_min_window"] < a)
        v["violation"] = bool(v["attainable"] and v["lo"] > a)
        out["validity"][str(a)] = v
    if not with_detection:
        if per_bearing:
            out["per_bearing"] = {c: {"fpr_window_0.05": float(np.mean([np.mean(r.p_win < a_op) for r in by[c]])),
                                      "n_meas": len(by[c])} for c in by}
        return out
    alarm = {c: np.array([r.p_meas < a_op for r in by[c]], dtype=float) for c in by}
    mf = mean_of_means([alarm[c] for c in healthy])
    mf["attainable"] = bool(out["p_min_measurement"] < a_op)
    mf["violation"] = bool(mf["attainable"] and mf["lo"] > a_op)
    out["measurement_fpr"] = mf
    out["detection"], out["auroc_p"], out["auroc_score"], out["majority"] = {}, {}, {}, {}
    neg_p = [-np.log10([r.p_meas for r in by[c]]) for c in healthy]
    neg_s = [np.array([r.s_meas for r in by[c]]) for c in healthy]
    for g, codes in GROUPS.items():
        cs = [c for c in codes if c in by]
        out["detection"][g] = mean_of_means([alarm[c] for c in cs])
        out["majority"][g] = _cp(sum(alarm[c].mean() >= CONFIG["majority"] for c in cs), len(cs))
        out["auroc_p"][g] = auroc_boot(neg_p, [-np.log10([r.p_meas for r in by[c]]) for c in cs])
        out["auroc_score"][g] = (auroc_boot(neg_s, [np.array([r.s_meas for r in by[c]]) for c in cs])
                                 if res.method not in ("combo", "combo3") else None)
    out["majority"]["healthy"] = _cp(sum(alarm[c].mean() >= CONFIG["majority"] for c in healthy), len(healthy))
    if not per_bearing:
        return out
    out["per_bearing"] = {c: {"alarm_rate": float(alarm[c].mean()), "n_meas": len(by[c]),
                              "fpr_window_0.05": float(np.mean([np.mean(r.p_win < a_op) for r in by[c]])),
                              "median_score": float(np.median([r.s_meas for r in by[c]])),
                              "median_p_meas": float(np.median([r.p_meas for r in by[c]]))} for c in by}
    return out


def paired(prim: ConfigResult, other: ConfigResult) -> dict[str, Any]:
    """Primario frente a otro método en la MISMA configuración: ΔAUROC sobre −log10 p por medición (bootstrap
    jerárquico pareado) y McNemar exacto sobre la detección por mayoría de cada rodamiento dañado."""
    a_op = CONFIG["alpha_op"]
    pa, pb = _by_code(prim), _by_code(other)
    healthy = [c for c in pa if c in paderborn.HEALTHY]
    out: dict[str, Any] = {}
    for g, codes in GROUPS.items():
        cs = [c for c in codes if c in pa]

        def neglog(d: dict[str, list[MeasResult]], cc: list[str]) -> list[Array]:
            return [-np.log10([r.p_meas for r in d[c]]) for c in cc]

        d = auroc_boot(neglog(pa, healthy), neglog(pa, cs), neglog(pb, healthy), neglog(pb, cs))
        da = [np.mean([r.p_meas < a_op for r in pa[c]]) >= CONFIG["majority"] for c in cs]
        db = [np.mean([r.p_meas < a_op for r in pb[c]]) >= CONFIG["majority"] for c in cs]
        b = sum(x and not y for x, y in zip(da, db, strict=True))
        c_ = sum(y and not x for x, y in zip(da, db, strict=True))
        out[g] = {"auroc_diff_p": d, "mcnemar_b": b, "mcnemar_c": c_, "mcnemar_p": mcnemar_exact(b, c_)}
    return out


def severity(res: ConfigResult) -> dict[str, Any]:
    """Decisión 2 de Julián: severidad sobre el score CONTINUO bruto. τ_b de Kendall entre el nivel de extensión del
    daño (0 = sano de test; 1–3 según las tablas 4 y 5) y la mediana del score de las mediciones de cada rodamiento;
    IC por bootstrap de rodamientos. NO es una severidad calibrada."""
    by = _by_code(res)
    rng_seed = CONFIG["seed"]
    out: dict[str, Any] = {}
    for g, codes in GROUPS.items():
        cs = [c for c in CONFIG["test_healthy"] + codes if c in by]
        lvl = np.array([int(paderborn.bearing_info(c)["level"]) for c in cs])  # type: ignore[call-overload]
        med = np.array([np.median([r.s_meas for r in by[c]]) for c in cs])
        tau = float(sst.kendalltau(lvl, med).statistic)
        rng = np.random.default_rng(rng_seed)
        reps = []
        for _ in range(CONFIG["n_boot"]):
            i = rng.integers(0, len(cs), len(cs))
            if len(set(lvl[i])) > 1:
                reps.append(sst.kendalltau(lvl[i], med[i]).statistic)
        r = np.array(reps, dtype=float)
        r = r[np.isfinite(r)]
        out[g] = {"tau_b": tau, "lo": float(np.quantile(r, 0.025)), "hi": float(np.quantile(r, 0.975)),
                  "n_bearings": len(cs), "levels": dict(zip(cs, lvl.tolist(), strict=True)),
                  "median_score": dict(zip(cs, med.tolist(), strict=True))}
    return out


# ----------------------------------------------------------------------------------------------- escenarios
def scenario_A(meas: dict[tuple[str, str, int], Meas], methods: list[str]) -> dict[str, dict[str, ConfigResult]]:
    out: dict[str, dict[str, ConfigResult]] = {}
    for c in CONFIG["conditions"]:
        base, cal = _sel(meas, CONFIG["baseline_bearings"], c), _sel(meas, CONFIG["calibration_bearings"], c)
        tests = _sel(meas, _test_codes(), c)
        out[c] = {m: evaluate(m, base, cal, tests) for m in methods}
    return out


def scenario_B(meas: dict[tuple[str, str, int], Meas], methods: list[str],
               recal: bool = False, pairs: list[tuple[str, str]] | None = None) -> dict[str, dict[str, ConfigResult]]:
    """Calibración en c, test en c' ≠ c. Con recal=True (VARIANTE "calibración por condición conocida"): línea base
    en c y calibración conformal con los sanos de calibración en c'."""
    out: dict[str, dict[str, ConfigResult]] = {}
    pairs = pairs or [(c, d) for c in CONFIG["conditions"] for d in CONFIG["conditions"] if d != c]
    for c, d in pairs:
        base = _sel(meas, CONFIG["baseline_bearings"], c)
        cal = _sel(meas, CONFIG["calibration_bearings"], d if recal else c)
        tests = _sel(meas, _test_codes(), d)
        out[f"{c}->{d}"] = {m: evaluate(m, base, cal, tests) for m in methods}
    return out


def scenario_C(meas: dict[tuple[str, str, int], Meas], methods: list[str],
               allowed: Array | None = None) -> dict[str, dict[str, ConfigResult]]:
    """Intra-rodamiento por bloques temporales de mediciones consecutivas (1–10 línea base, 11–15 calibración,
    16–20 test), en cada rodamiento y condición. Solo validez por ventana."""
    b = CONFIG["C_blocks"]
    out: dict[str, dict[str, ConfigResult]] = {}
    for c in CONFIG["conditions"]:
        out[c] = {}
        for m in methods:
            agg = ConfigResult(m, 0, 0)
            for code in paderborn.ALL_CODES:
                base, cal = _sel(meas, [code], c, tuple(b["baseline"])), _sel(meas, [code], c, tuple(b["calibration"]))
                tests = _sel(meas, [code], c, tuple(b["test"]))
                if not (base and cal and tests):
                    continue
                r = evaluate(m, base, cal, tests, allowed)
                agg.n_cal_win = r.n_cal_win if agg.n_cal_win == 0 else min(agg.n_cal_win, r.n_cal_win)
                agg.results += r.results
            out[c][m] = agg
    return out


def scenario_C_metrics(res: ConfigResult) -> dict[str, Any]:
    """Validez de C por separado en sanos (principal) y dañados (estacionariedad, secundaria)."""
    damaged = GROUPS["artificial"] + GROUPS["real"]
    return {"healthy": config_metrics(res, False, paderborn.HEALTHY), "damaged": config_metrics(res, False, damaged)}


# ----------------------------------------------------------------------------------------------- identificación
def identification(meas: dict[tuple[str, str, int], Meas], alarms: dict[tuple[str, str, int], bool]
                   ) -> dict[str, Any]:
    """Política del Paso 2 con la regla C1 revisada (PROTOCOL_v4): f_eje = f̂, solape con la tolerancia física
    ("physical", principal, regla "any") y con el 2 % fijo ("fixed2pct", transparencia, regla "any")."""
    out: dict[str, Any] = {}
    for rule, th in CONFIG["c1_thresholds"].items():
        policy = Policy(th["z_min"], th["m_min"], overlap_rule="any")
        rows, evs, fss, geos = [], [], [], []
        for key, m in sorted(meas.items()):
            if m.env is None or m.speed is None:
                continue
            f, a, band = m.env
            sig = m.speed.sigma_f if rule == "physical" else None
            geoms = {"6203": paderborn.geometry(m.code)}
            ev = {g: evidence(a, f, m.speed.f_hat, geo, s2.CONFIG["tol"], CONFIG["shaft_k_max"], sig)
                  for g, geo in geoms.items()}
            re_ = s2.RecEvidence(f, a, band, ev, m.clipped)
            rpm = m.speed.f_hat * 60.0
            d = identify(ev, geoms, policy, alarm=alarms[key], rpm=rpm, fs=paderborn.FS, clipped=m.clipped)
            info = paderborn.bearing_info(m.code)
            rows.append({"unit": m.code, "state": f"{m.cond}#{m.n:02d}", "cond": m.cond, "truth": info["component"],
                         "damage": info["damage"], "alarm": alarms[key], "rpm": rpm, "pred": d.defect,
                         "reasons": d.reasons, "always": always_diagnose(ev),
                         "scores": {g: {k: round(v, 3) for k, v in r} for g, r in d.ranking.items()},
                         "n_usable": {k: e.n_usable for k, e in ev["6203"].items()},
                         "band": [round(b) for b in band]})
            evs.append(re_)
            fss.append(paderborn.FS)
            geos.append(geoms)
        res: dict[str, Any] = {"policy": th, "by_condition": {}}
        for c in CONFIG["conditions"]:
            res["by_condition"][c] = {}
            for g in ("real_single", "artificial", "multiple"):
                idx = [i for i, r in enumerate(rows) if r["cond"] == c and _id_group(r) == g]
                if not idx:
                    continue
                summ = summarize_id([rows[i] for i in idx], [evs[i] for i in idx], [fss[i] for i in idx],
                                    [geos[i] for i in idx], policy)
                res["by_condition"][c][g] = summ
        res["rows"] = rows  # se guardan en identification_rows.parquet, no en metrics.json
        out[rule] = res
    return out


def summarize_id(rows: list[dict[str, Any]], evs: list[Any], fss: list[float],
                 geos: list[dict[str, Any]], policy: Policy) -> dict[str, Any]:
    """Métricas de S2 (las mismas que s2.summarize) con la geometría de CADA rodamiento: cobertura, precisión
    condicionada, 'siempre diagnosticar' y su diferencia pareada (IC por bootstrap de rodamientos), abstenciones por
    motivo, matriz de confusión y curva riesgo-cobertura (barrido de z_min)."""
    import dataclasses

    from rotorscope.bench.s2 import _boot, _by_unit, _coverage_precision
    from rotorscope.identify import REASONS

    def always_ok(rs: list[dict[str, Any]]) -> float:
        return float(np.mean([r["always"] == r["truth"] for r in rs]))

    units = _by_unit(rows)
    labels = ["inner", "outer", "ball", "cage"]
    out: dict[str, Any] = {
        "n_recordings": len(rows), "n_units": len(units),
        "coverage": _boot(units, lambda rs: _coverage_precision(rs)[0]),
        "precision": _boot(units, lambda rs: _coverage_precision(rs)[1]),
        "always_precision": _boot(units, always_ok),
        "precision_minus_always": _boot(units, lambda rs: _coverage_precision(rs)[1] - always_ok(rs)),
        "abstentions_by_reason": {k: sum(k in r["reasons"] for r in rows) for k in REASONS},
        "n_abstained": sum(r["pred"] == "ABSTAIN" for r in rows),
        "confusion_non_abstained": {t: {q: sum(r["truth"] == t and r["pred"] == q for r in rows) for q in labels}
                                    for t in sorted({r["truth"] for r in rows})},
        "geometries": sorted({g["6203"].name for g in geos})}
    sweep = []
    for z in s2.CONFIG["sweep_z"]:
        pol = dataclasses.replace(policy, z_min=z)
        rr = [{"truth": r["truth"], "pred": identify(e.by_geom, g, pol, alarm=r["alarm"], rpm=r["rpm"], fs=f,
                                                     clipped=e.clipped).defect}
              for r, e, g, f in zip(rows, evs, geos, fss, strict=True)]
        c, p = _coverage_precision(rr)
        sweep.append({"z_min": z, "coverage": c, "risk": 1 - p if np.isfinite(p) else float("nan")})
    out["risk_coverage"] = sweep
    return out


def _id_group(r: dict[str, Any]) -> str:
    if r["truth"] == "multiple":
        return "multiple"
    return "real_single" if r["damage"] == "real" else "artificial"


# ----------------------------------------------------------------------------------------------- velocidad
def speed_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    err = np.array([r["abs_err"] for r in rows])
    rel = np.array([r["abs_err"] / r["f_ref"] for r in rows])
    return {"n": len(rows), "abs_err_hz": {"median": float(np.median(err)), "p90": float(np.quantile(err, 0.9)),
                                           "max": float(err.max())},
            "rel_err": {"median": float(np.median(rel)), "p90": float(np.quantile(rel, 0.9)), "max": float(rel.max())},
            "sigma_f_median": float(np.median([r["sigma_f"] for r in rows])),
            "frac_within_3sigma": float(np.mean([r["abs_err"] <= 3 * r["sigma_f"] for r in rows])),
            "n_at_edge": int(sum(r["at_edge"] for r in rows))}


def speed_rows(recs: list[Any]) -> list[dict[str, Any]]:
    out = []
    for r in recs:
        f_ref = float(r.meta["rpm"]) / 60.0
        e = estimate_shaft_frequency(r.signal, r.fs, f_ref, CONFIG["speed_rel_window"], CONFIG["speed_seg_s"],
                                     CONFIG["speed_boot"], CONFIG["seed"])
        out.append({"id": str(r.meta.get("bearing_id")) + "/" + str(r.meta.get("state", r.meta.get("file"))),
                    "f_ref": f_ref, "f_hat": e.f_hat, "sigma_f": e.sigma_f, "abs_err": abs(e.f_hat - f_ref),
                    "at_edge": e.at_edge, "rpm_source": str(r.meta.get("rpm_source"))})
    return out


# ----------------------------------------------------------------------------------------------- veredictos
def verdict_detection(A: dict[str, Any], C: dict[str, Any]) -> tuple[str, list[str]]:
    """PROTOCOL.md §S4. NO-GO si el combinado viola la validez por ventana en C (sanos, mismo rodamiento) o si su
    detección de daños reales en A (condición principal) es < 0,50. GO si además: (1) A sin violaciones del combinado
    (validez por ventana en α alcanzables y FPR por medición) en ninguna condición; (2) C sin violaciones en sanos; (3)
    en A, condición principal, daños reales: detección del combinado ≥ RMS (punto) y ΔAUROC p (combinado − RMS) con
    límite inferior ≥ −0,05. En otro caso, REVISAR."""
    p, ref, c0 = CONFIG["primary"], CONFIG["reference"], CONFIG["primary_condition"]
    reasons: list[str] = []
    viol_C = [f"{c} α={a}" for c in CONFIG["conditions"] for a, v in C[c][p]["healthy"]["validity"].items()
              if v["violation"]]
    det = A[c0]["methods"][p]["detection"]["real"]
    reasons.append(f"C (mismo rodamiento, sanos): violaciones del combinado = {viol_C or 'ninguna'}")
    reasons.append(f"A ({c0}): detección por medición de daños reales, combinado = {_ci(det)}")
    if viol_C or det["mean"] < CONFIG["min_detection_nogo"]:
        return "NO-GO", reasons
    ok = True
    viol_A = []
    for c in CONFIG["conditions"]:
        mm = A[c]["methods"][p]
        viol_A += [f"{c} ventana α={a}" for a, v in mm["validity"].items() if v["violation"]]
        if mm["measurement_fpr"]["violation"]:
            viol_A.append(f"{c} FPR por medición")
    reasons.append(f"A: violaciones del combinado = {viol_A or 'ninguna'}")
    ok &= not viol_A
    dr = A[c0]["methods"][ref]["detection"]["real"]
    reasons.append(f"A ({c0}): detección daños reales, RMS = {_ci(dr)}")
    if det["mean"] < dr["mean"]:
        ok = False
        reasons.append("el combinado detecta menos daños reales que el RMS")
    d = A[c0]["paired"][ref]["real"]["auroc_diff_p"]
    reasons.append(f"A ({c0}): ΔAUROC p (combinado − RMS), daños reales = {_ci(d)}")
    if not (np.isfinite(d["lo"]) and d["lo"] >= -CONFIG["noninferiority_margin"]):
        ok = False
        reasons.append("ΔAUROC: el límite inferior queda por debajo de −0,05")
    return ("GO" if ok else "REVISAR"), reasons


def verdict_identification(ident: dict[str, Any]) -> tuple[str, list[str]]:
    """Regla del Paso 2 sobre los daños reales de un solo componente (KA/KI reales), condición principal, regla C1
    revisada (tolerancia física, "any")."""
    m = ident["physical"]["by_condition"][CONFIG["primary_condition"]]["real_single"]
    return s2.verdict(m)


# ----------------------------------------------------------------------------------------------- informe
def _ci(d: dict[str, Any] | None, key: str = "mean") -> str:
    if d is None:
        return "—"
    v = d[key]
    if v is None or not np.isfinite(v):
        return "—"
    lo, hi = d.get("lo", float("nan")), d.get("hi", float("nan"))
    return f"{v:.3f} [{lo:.3f}, {hi:.3f}]"


def detection_table(block: dict[str, Any], title: str) -> list[str]:
    L = [f"#### {title}", "",
         "| método | p mín. ventana / medición | FPR ventana α=0,05 | FPR por medición (α=0,05) | detección artificial | "
         "detección real | AUROC p artificial | AUROC p real | AUROC score real |", "|---|---|---|---|---|---|---|---|---|"]
    for m, mm in block["methods"].items():
        v = mm["validity"]["0.05"]
        fv = (_ci(v) + (" **VIOLACIÓN**" if v["violation"] else "")) if v["attainable"] else "no alcanzable"
        mf = mm["measurement_fpr"]
        fm = (_ci(mf) + (" **VIOLACIÓN**" if mf["violation"] else "")) if mf["attainable"] else "no alcanzable"
        L.append(f"| {NAMES[m]} | {mm['p_min_window']:.4f} / {mm['p_min_measurement']:.4f} | {fv} | {fm} | "
                 f"{_ci(mm['detection']['artificial'])} | {_ci(mm['detection']['real'])} | "
                 f"{_ci(mm['auroc_p']['artificial'])} | {_ci(mm['auroc_p']['real'])} | {_ci(mm['auroc_score']['real'])} |")
    L.append("")
    return L


def report(res: dict[str, Any], vd: tuple[str, list[str]], vi: tuple[str, list[str]], commit: str,
           figs: dict[str, str]) -> str:
    c0 = CONFIG["primary_condition"]
    A, B, C, Bv = res["A"], res["B"], res["C"], res.get("B_recal", {})
    L = ["# Rotorscope · S4 — Paderborn (banco independiente, daños reales y artificiales, cambio de condiciones)", "",
         f"Protocolo: `PROTOCOL.md` v4 (§S4), commit `{commit}`. Datos: KAt Bearing DataCenter (Universität "
         "Paderborn, CC BY-NC 4.0), 32 rodamientos 6203 (6 sanos, 12 con daño artificial, 14 con daño real), 4 "
         "condiciones, 20 mediciones de ≈ 4 s por rodamiento y condición; vibración a 64 kHz. Unidad independiente = "
         "rodamiento. IC 95 %: bootstrap jerárquico (rodamientos y, dentro, mediciones; "
         f"{CONFIG['n_boot']} réplicas, semilla {CONFIG['seed']}) o Clopper-Pearson. Línea base {CONFIG['baseline_bearings']}, calibración conformal "
         f"{CONFIG['calibration_bearings']}, sanos de test {CONFIG['test_healthy']}.", "",
         f"## Veredicto de detección: **{vd[0]}**", "", *[f"- {r}" for r in vd[1]], "",
         f"## Veredicto de identificación: **{vi[0]}**", "", *[f"- {r}" for r in vi[1]], "",
         "## Detección", "",
         "Alarma por medición: p-valor conformal de la medición (mediana del score de sus 40 ventanas) frente a las 40 "
         "mediciones sanas de calibración < 0,05. El combinado (Bonferroni) tiene p mínima 2/41 = 0,049: alcanzable. "
         "Validez por ventana: FPR de las ventanas de los sanos de test (3 rodamientos: IC muy anchos).", "",
         "### A — misma condición (calibración y test en c)", ""]
    for c in CONFIG["conditions"]:
        L += detection_table(A[c], f"A · {c}" + (" (condición principal)" if c == c0 else ""))
    L += ["#### A · comparación pareada del combinado (condición principal)", "",
          "| frente a | ΔAUROC p artificial | ΔAUROC p real | McNemar real (b/c, p) |", "|---|---|---|---|"]
    for m, pr in A[c0]["paired"].items():
        L.append(f"| {NAMES[m]} | {_ci(pr['artificial']['auroc_diff_p'])} | {_ci(pr['real']['auroc_diff_p'])} | "
                 f"{pr['real']['mcnemar_b']}/{pr['real']['mcnemar_c']}, {pr['real']['mcnemar_p']:.3f} |")
    L += ["", "McNemar sobre la detección por mayoría (≥ 50 % de las mediciones) de cada rodamiento dañado.", "",
          "### B — condición distinta (calibración en c, test en c')", "",
          "FPR por ventana con α = 0,05 y FPR por medición de los sanos de test, y detección de daños reales, del "
          "combinado y del RMS:", "",
          "| c → c' | combinado: FPR ventana | combinado: FPR medición | combinado: detección real | RMS: FPR ventana | "
          "RMS: FPR medición | RMS: detección real |", "|---|---|---|---|---|---|---|"]
    for k, blk in B.items():
        cm, rm = blk["methods"][CONFIG["primary"]], blk["methods"][CONFIG["reference"]]

        def fv(mm: dict[str, Any]) -> str:
            v = mm["validity"]["0.05"]
            return _ci(v) + (" **V**" if v["violation"] else "")

        def fm(mm: dict[str, Any]) -> str:
            v = mm["measurement_fpr"]
            return _ci(v) + (" **V**" if v["violation"] else "")

        L.append(f"| {k} | {fv(cm)} | {fm(cm)} | {_ci(cm['detection']['real'])} | {fv(rm)} | {fm(rm)} | "
                 f"{_ci(rm['detection']['real'])} |")
    L += ["", "**V** = violación (límite inferior del IC > α).", ""]
    nviol = sum(any(v["violation"] for v in blk["methods"][CONFIG["primary"]]["validity"].values())
                or blk["methods"][CONFIG["primary"]]["measurement_fpr"]["violation"] for blk in B.values())
    L += [f"Pares c → c' con alguna violación del combinado: {nviol}/{len(B)}.", ""]
    if Bv:
        L += ["### Variante (adicional, no sustituye a B): calibración por condición conocida", "",
              "Mismo modelo de línea base (c) y calibración conformal con los sanos de calibración en c'. Solo en los "
              "pares de B con violación del combinado.", "",
              "| c → c' | combinado: FPR ventana | combinado: FPR medición | combinado: detección real | RMS: FPR "
              "medición | RMS: detección real |", "|---|---|---|---|---|---|"]
        for k, blk in Bv.items():
            cm, rm = blk["methods"][CONFIG["primary"]], blk["methods"][CONFIG["reference"]]
            L.append(f"| {k} | {_ci(cm['validity']['0.05'])}{' **V**' if cm['validity']['0.05']['violation'] else ''}"
                     f" | {_ci(cm['measurement_fpr'])}{' **V**' if cm['measurement_fpr']['violation'] else ''} | "
                     f"{_ci(cm['detection']['real'])} | {_ci(rm['measurement_fpr'])} | {_ci(rm['detection']['real'])} |")
        L.append("")
    L += ["### C — mismo rodamiento, bloques temporales de mediciones (1–10 línea base, 11–15 calibración, 16–20 test)",
          "", "Solo validez por ventana (todas las mediciones de test se comparan con su propio rodamiento). Sanos = "
          "principal; dañados = estacionariedad (secundario).", "",
          "| condición | método | sanos: FPR α=0,01 | sanos: FPR α=0,05 | sanos: FPR α=0,10 | dañados: FPR α=0,05 |",
          "|---|---|---|---|---|---|"]
    for c in CONFIG["conditions"]:
        for m in (CONFIG["primary"], CONFIG["reference"], "rotorscope"):
            h, d = C[c][m]["healthy"]["validity"], C[c][m]["damaged"]["validity"]

            def cell(v: dict[str, Any]) -> str:
                if not v["attainable"]:
                    return "no alcanzable"
                return _ci(v) + (" **V**" if v["violation"] else "")

            L.append(f"| {c} | {NAMES[m]} | {cell(h['0.01'])} | {cell(h['0.05'])} | {cell(h['0.1'])} | "
                     f"{cell(d['0.05'])} |")
    L += ["", "## Severidad (decisión 2: score continuo bruto, pre-registrada)", "",
          "τ_b de Kendall entre el nivel de extensión del daño (0 = sano de test, 1–3 según la documentación) y la "
          "mediana del score de cada rodamiento, escenario A. **No es una severidad calibrada.**", "",
          "| condición | método | artificial (n) | real (n) |", "|---|---|---|---|"]
    for c in CONFIG["conditions"]:
        for m, sv in A[c]["severity"].items():
            L.append(f"| {c} | {NAMES[m]} | {sv['artificial']['tau_b']:.3f} [{sv['artificial']['lo']:.3f}, "
                     f"{sv['artificial']['hi']:.3f}] ({sv['artificial']['n_bearings']}) | {sv['real']['tau_b']:.3f} "
                     f"[{sv['real']['lo']:.3f}, {sv['real']['hi']:.3f}] ({sv['real']['n_bearings']}) |")
    L += ["", "## Identificación (Paso 2 con la regla C1 revisada; primera prueba independiente)", "",
          "Alarma de entrada = combinado, escenario A, por medición. f_eje = f̂ estimada del espectro; solape "
          "defecto–armónico del eje con tol_k = max(2·Δf_bin, 3·k·σ_f) ('physical', principal) y con el 2 % fijo "
          "('fixed2pct', transparencia), ambas con la regla 'any'. Geometría: hojas de datos de Paderborn (6203). "
          "KB (daño en las dos pistas) aparte: no tiene una única verdad.", "",
          "| regla | condición | grupo | n rod. | cobertura | precisión condicionada | 'siempre diagnosticar' | "
          "diferencia pareada | abstenciones por motivo |", "|---|---|---|---|---|---|---|---|---|"]
    for rule, rr in res["identification"].items():
        for c, gs in rr["by_condition"].items():
            for g, mm in gs.items():
                reasons = ", ".join(f"{k} = {v}" for k, v in mm["abstentions_by_reason"].items() if v) or "—"
                L.append(f"| {rule} | {c} | {g} | {mm['n_units']} | {_ci(mm['coverage'], 'point')} | "
                         f"{_ci(mm['precision'], 'point')} | {_ci(mm['always_precision'], 'point')} | "
                         f"{_ci(mm['precision_minus_always'], 'point')} | {reasons} |")
    sv_ = res["speed"]
    L += ["", "## Frecuencia del eje estimada (C1 revisada, a)", "",
          "Pico máximo en ±5 % de la velocidad registrada, interpolación parabólica; σ_f por bootstrap de segmentos de "
          "1 s. Validación SOLO en CWRU y Ottawa (velocidad conocida); en Paderborn, descriptivo.", "",
          "| datos | n | error abs. mediana (Hz) | p90 | máx. | error relativo mediano | σ_f mediana (Hz) | "
          "|error| ≤ 3σ_f | máximo en el borde |", "|---|---|---|---|---|---|---|---|---|"]
    for name, s in sv_.items():
        a, r = s["abs_err_hz"], s["rel_err"]
        L.append(f"| {name} | {s['n']} | {a['median']:.4f} | {a['p90']:.4f} | {a['max']:.4f} | "
                 f"{100 * r['median']:.3f} % | {s['sigma_f_median']:.4f} | {100 * s['frac_within_3sigma']:.0f} % | "
                 f"{s['n_at_edge']} |")
    L += ["", "## Figuras", "", *[f"- `{k}` — {d}" for k, d in figs.items()], "",
          "## Qué NO demuestra este resultado", "",
          "- Validación de nivel 2 (otro banco de laboratorio), no industrial. Daños artificiales sembrados y daños "
          "reales de ensayos de vida acelerados.",
          "- Solo hay 6 rodamientos sanos: 1 para la línea base, 2 para la calibración y 3 para el test. La validez se "
          "mide con 3 rodamientos sanos: los IC son muy anchos y 'sin violación' no prueba la garantía.",
          "- Los rodamientos con daño artificial no se rodaron antes de medir (hoja de datos) y los sanos sí: parte de "
          "la diferencia puede deberse al rodaje, no al daño.",
          "- La garantía conformal es marginal (por ventana o por medición) y solo bajo intercambiabilidad; no dice nada "
          "por máquina ni bajo cambio de condiciones (escenario B).",
          "- La regla C1 revisada se motivó con Ottawa (S2/S3); Paderborn es su primera prueba independiente, una sola.",
          "- Los scores no son probabilidades; la severidad es ordinal y no calibrada.", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------------------------- figuras
def figures(res: dict[str, Any], meas_example: Meas | None, out: Path) -> dict[str, str]:
    from rotorscope.viz import s4_detection_figure, s4_envelope_figure, s4_validity_figure

    p = CONFIG["primary"]
    s4_validity_figure({"A": {c: res["A"][c]["methods"][p]["validity"]["0.05"] for c in CONFIG["conditions"]},
                        "B": {k: b["methods"][p]["validity"]["0.05"] for k, b in res["B"].items()},
                        "C": {c: res["C"][c][p]["healthy"]["validity"]["0.05"] for c in CONFIG["conditions"]}},
                       CONFIG["alpha_op"], out / "fig_validity_ABC.png")
    c0 = CONFIG["primary_condition"]
    s4_detection_figure({m: res["A"][c0]["methods"][m]["detection"] for m in CONFIG["methods"]},
                        {m: NAMES[m] for m in CONFIG["methods"]}, c0, out / "fig_detection_A.png")
    figs = {"fig_validity_ABC.png": "falsas alarmas por ventana del combinado (α = 5 %) en A, B y C",
            "fig_detection_A.png": f"detección por medición de daños artificiales y reales, escenario A, {c0}"}
    if meas_example is not None and meas_example.env is not None and meas_example.speed is not None:
        s4_envelope_figure(meas_example.env, meas_example.speed.f_hat, paderborn.geometry(meas_example.code),
                           meas_example.code,
                           meas_example.cond, meas_example.n, out / "fig_envelope_real_outer.png")
        figs["fig_envelope_real_outer.png"] = (f"espectro de envolvente de {meas_example.code} (daño real en pista "
                                               f"exterior), {meas_example.cond}, medición {meas_example.n}")
    return figs


# ----------------------------------------------------------------------------------------------- ejecución
def _blocks(cfgs: dict[str, dict[str, ConfigResult]], with_paired: bool, with_severity: bool) -> dict[str, Any]:
    """Métricas de cada configuración. El resumen por rodamiento solo se guarda en A (en B y en la variante está en
    per_measurement.parquet)."""
    out: dict[str, Any] = {}
    for k, by_m in cfgs.items():
        blk: dict[str, Any] = {"methods": {m: config_metrics(r, per_bearing=with_paired) for m, r in by_m.items()}}
        if with_paired:
            prim = by_m[CONFIG["primary"]]
            blk["paired"] = {m: paired(prim, r) for m, r in by_m.items() if m != CONFIG["primary"]}
        if with_severity:
            blk["severity"] = {m: severity(by_m[m]) for m in CONFIG["severity_methods"]}
        out[k] = blk
    return out


def _window_frame(section: str, cfgs: dict[str, dict[str, ConfigResult]]) -> pd.DataFrame:
    parts = []
    for k, by_m in cfgs.items():
        for m, r in by_m.items():
            for mr in r.results:
                nw = len(mr.p_win)
                parts.append(pd.DataFrame({"section": section, "scenario": k, "method": m, "unit": mr.code,
                                           "label": f"{mr.cond}#{mr.n:02d}", "window": np.arange(nw, dtype=np.int32),
                                           "p": mr.p_win, "score": mr.s_win}))
    return pd.concat(parts, ignore_index=True)


def _meas_frame(section: str, cfgs: dict[str, dict[str, ConfigResult]]) -> pd.DataFrame:
    rows = []
    for k, by_m in cfgs.items():
        for m, r in by_m.items():
            for mr in r.results:
                info = paderborn.bearing_info(mr.code)
                rows.append({"section": section, "scenario": k, "method": m, "unit": mr.code,
                             "damage": info["damage"], "component": info["component"], "level": info["level"],
                             "condition": mr.cond, "measurement": mr.n, "p_meas": mr.p_meas, "s_meas": mr.s_meas,
                             "frac_win_p_below_0.05": float(np.mean(mr.p_win < 0.05))})
    return pd.DataFrame(rows)


def _cat(df: pd.DataFrame) -> pd.DataFrame:
    for c in df.columns:
        if df[c].dtype == object:
            df[c] = df[c].astype("category")
    return df


def run_final(meas: dict[tuple[str, str, int], Meas], speed: dict[str, Any], out: Path, commit: str,
              src_info: dict[str, Any], audit: dict[str, Any]) -> tuple[tuple[str, list[str]], tuple[str, list[str]]]:
    methods = CONFIG["methods"]
    A_raw = scenario_A(meas, methods)
    B_raw = scenario_B(meas, methods)
    C_raw = scenario_C(meas, methods)
    res: dict[str, Any] = {"A": _blocks(A_raw, True, True), "B": _blocks(B_raw, False, False),
                           "C": {c: {m: scenario_C_metrics(r) for m, r in by_m.items()} for c, by_m in C_raw.items()}}
    p = CONFIG["primary"]
    viol_pairs = [k for k, b in res["B"].items()
                  if any(v["violation"] for v in b["methods"][p]["validity"].values())
                  or b["methods"][p]["measurement_fpr"]["violation"]]
    Bv_raw: dict[str, dict[str, ConfigResult]] = {}
    if viol_pairs:
        Bv_raw = scenario_B(meas, methods, recal=True, pairs=[tuple(k.split("->")) for k in viol_pairs])
        res["B_recal"] = _blocks(Bv_raw, False, False)
    alarms = {(r.code, r.cond, r.n): bool(r.p_meas < CONFIG["alpha_op"])
              for c, by_m in A_raw.items() for r in by_m[p].results}
    res["identification"] = identification(meas, alarms)
    res["speed"] = speed
    vd = verdict_detection(res["A"], res["C"])
    vi = verdict_identification(res["identification"])
    out.mkdir(parents=True, exist_ok=True)
    (out / "git_hash.txt").write_text(commit + "\n")
    (out / "config.yaml").write_text(yaml.safe_dump({**CONFIG, "source_only": src_info}, allow_unicode=True),
                                     encoding="utf-8")
    (out / "data_versions.json").write_text(json.dumps(audit, indent=1, ensure_ascii=False, default=float),
                                            encoding="utf-8")
    write_per_window(_cat(pd.concat([_window_frame("A", A_raw), _window_frame("C", C_raw)], ignore_index=True)),
                     out / "per_window.parquet")
    meas_df = pd.concat([_meas_frame(s, d) for s, d in (("A", A_raw), ("B", B_raw), ("B_recal", Bv_raw)) if d],
                        ignore_index=True)
    _cat(meas_df).to_parquet(out / "per_measurement.parquet", compression="zstd", index=False)
    id_rows = [{"rule": rule, **{k: (json.dumps(v) if isinstance(v, dict | list) else v) for k, v in r.items()}}
               for rule, rr in res["identification"].items() for r in rr.pop("rows")]
    _cat(pd.DataFrame(id_rows)).to_parquet(out / "identification_rows.parquet", compression="zstd", index=False)
    metrics_out = {"verdict_detection": vd[0], "reasons_detection": vd[1], "verdict_identification": vi[0],
                   "reasons_identification": vi[1], **res}
    (out / "metrics.json").write_text(json.dumps(metrics_out, indent=1, ensure_ascii=False, default=float),
                                      encoding="utf-8")
    example = next((m for (c, k, n), m in sorted(meas.items())
                    if c == "KA04" and k == CONFIG["primary_condition"] and n == 1), None)
    figs = figures(res, example, out)
    (out / "report.md").write_text(report(res, vd, vi, commit, figs), encoding="utf-8")
    return vd, vi
