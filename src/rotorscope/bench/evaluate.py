"""Motor de evaluación del protocolo S1 (compartido por bench.dev y bench.final).

Una "unidad" es un rodamiento físico: su grabación sana completa y sus grabaciones de test etiquetadas.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from rotorscope.bench.baselines import METHODS, score_sets
from rotorscope.conformal import min_p, p_values, recording_alarm, time_blocks
from rotorscope.dsp import Array
from rotorscope.features import WindowStats, concat, raw_window_stats, subset
from rotorscope.io import Recording
from rotorscope.stats import auroc, bootstrap_units, clopper_pearson, mcnemar_exact

CONFIG: dict[str, Any] = {
    "protocol": "PROTOCOL.md v1 (S1)",
    "seed": 20261118,
    "win_s": 0.1,
    "blocks_I": {"baseline": (0.0, 4.0), "calibration": (4.0, 6.0), "test": (7.0, 10.0)},
    "test_block": (7.0, 10.0),
    "alphas": [0.01, 0.05, 0.10],
    "alpha_operational": 0.05,
    "alarm_k": 3,
    "n_boot": 2000,
}


@dataclass
class Unit:
    id: str
    group: str
    healthy: WindowStats
    tests: dict[str, WindowStats]
    meta: dict[str, object] = field(default_factory=dict)


@dataclass
class UnitResult:
    id: str
    p: dict[str, Array]       # "healthy" + etiquetas de test
    s: dict[str, Array]       # scores
    n_cal: int
    p_full: dict[str, Array] = field(default_factory=dict)  # p-valores de las grabaciones COMPLETAS (solo escenario II)


def _stats(r: Recording) -> WindowStats:
    rpm = r.meta["rpm"]
    assert isinstance(rpm, float)
    return raw_window_stats(r.signal, r.fs, rpm / 60.0, CONFIG["win_s"])


def make_unit(uid: str, group: str, healthy: Recording, tests: dict[str, Recording],
              source_model: Any = None) -> Unit:
    """Con source_model (XGBoost source-only) rellena src_score = 1 − P(normal) en cada ventana."""
    u = Unit(uid, group, _stats(healthy), {k: _stats(r) for k, r in tests.items()}, dict(healthy.meta))
    if source_model is not None:
        from rotorscope.source_only import abnormality

        for st in (u.healthy, *u.tests.values()):
            st.src_score = abnormality(source_model, st.tf9)
    return u


def _test_slice(st: WindowStats) -> WindowStats:
    sl = time_blocks(len(st.rms), CONFIG["win_s"], {"t": CONFIG["test_block"]})["t"]
    return subset(st, sl)


def bonferroni(p1: Array, p2: Array) -> Array:
    """Combinación válida bajo cualquier dependencia: p = min(1, 2·min(p1, p2))."""
    return np.asarray(np.minimum(1.0, 2.0 * np.minimum(p1, p2)), dtype=np.float64)


def _evaluate(method: str, base: WindowStats, cal: WindowStats, u: Unit, full: bool = False) -> UnitResult:
    """p-valores conformales del bloque de test (7–10 s) de cada grabación; con full=True, también de las grabaciones
    completas (solo cuando la unidad no participa en la línea base ni en la calibración: escenario II)."""
    if method == "combo":  # PROTOCOL_v3 C2b: Bonferroni de Mahalanobis (rotorscope) y RMS relativo
        a, b = _evaluate("rotorscope", base, cal, u, full), _evaluate("rms", base, cal, u, full)
        p = {k: bonferroni(a.p[k], b.p[k]) for k in a.p}
        pf = {k: bonferroni(a.p_full[k], b.p_full[k]) for k in a.p_full}
        return UnitResult(u.id, p, {k: -np.log10(v) for k, v in p.items()}, a.n_cal, pf)
    labels = ["healthy", *u.tests]
    tests = [_test_slice(u.healthy), *(_test_slice(u.tests[k]) for k in u.tests)]
    fulls = [u.healthy, *u.tests.values()] if full else []
    s_cal, *s_rest = score_sets(method, base, [cal, *tests, *fulls], seed=CONFIG["seed"])
    s_tests, s_full = s_rest[: len(tests)], s_rest[len(tests):]
    return UnitResult(u.id, {k: p_values(s_cal, s) for k, s in zip(labels, s_tests, strict=True)},
                      dict(zip(labels, s_tests, strict=True)), len(s_cal),
                      {k: p_values(s_cal, s) for k, s in zip(labels, s_full, strict=True)} if full else {})


def scenario_I(units: list[Unit], method: str) -> list[UnitResult]:
    out = []
    for u in units:
        b = time_blocks(len(u.healthy.rms), CONFIG["win_s"], CONFIG["blocks_I"])
        out.append(_evaluate(method, subset(u.healthy, b["baseline"]), subset(u.healthy, b["calibration"]), u))
    return out


def scenario_II(units: list[Unit], method: str, full: bool = False) -> list[UnitResult]:
    """Leave-one-bearing-out dentro de cada grupo; los demás se reparten (orden por id) línea base / calibración."""
    out = []
    for u in units:
        others = sorted((v for v in units if v.group == u.group and v.id != u.id), key=lambda v: v.id)
        if len(others) < 2:
            continue
        base = concat([v.healthy for v in others[0::2]])
        cal = concat([v.healthy for v in others[1::2]])
        out.append(_evaluate(method, base, cal, u, full))
    return out


def _cp(k: int, n: int) -> dict[str, float]:
    lo, hi = clopper_pearson(k, n)
    return {"k": k, "n": n, "rate": k / n if n else float("nan"), "lo": lo, "hi": hi}


def _boot(vals: list[float], seed: int) -> dict[str, float]:
    point, lo, hi = bootstrap_units(vals, lambda v: float(np.nanmean(np.asarray(v, dtype=float))),
                                    n_boot=CONFIG["n_boot"], seed=seed)
    return {"mean": point, "lo": lo, "hi": hi, "n_units": len(vals)}


def metrics(res: list[UnitResult], labels: list[str], fault_label: str) -> dict[str, Any]:
    seed = CONFIG["seed"]
    k = CONFIG["alarm_k"]
    out: dict[str, Any] = {"n_units": len(res), "n_cal_min": min(r.n_cal for r in res),
                           "p_min": min_p(min(r.n_cal for r in res)), "by_alpha": {}}
    for a in CONFIG["alphas"]:
        fpr_units = [float(np.mean(r.p["healthy"] < a)) for r in res]
        v = _boot(fpr_units, seed)
        v["violation"] = bool(v["lo"] > a)
        v["attainable"] = bool(out["p_min"] < a)
        row: dict[str, Any] = {"validity": v,
                               "unit_fpr": _cp(sum(recording_alarm(r.p["healthy"], a, k) for r in res), len(res))}
        for lab in labels:
            row[f"detect_{lab}"] = _cp(sum(recording_alarm(r.p[lab], a, k) for r in res), len(res))
        out["by_alpha"][str(a)] = row
    for lab in labels:
        out[f"auroc_{lab}"] = _boot([auroc(r.s["healthy"], r.s[lab]) for r in res], seed)
    out["fault_label"] = fault_label
    return out


def paired(res_a: list[UnitResult], res_b: list[UnitResult], labels: list[str]) -> dict[str, Any]:
    """Rotorscope (a) frente a una referencia (b): McNemar exacto por unidad y bootstrap pareado del AUROC."""
    a_op, k = CONFIG["alpha_operational"], CONFIG["alarm_k"]
    assert [r.id for r in res_a] == [r.id for r in res_b]
    out: dict[str, Any] = {}
    for lab in labels:
        da = [recording_alarm(r.p[lab], a_op, k) for r in res_a]
        db = [recording_alarm(r.p[lab], a_op, k) for r in res_b]
        b = sum(x and not y for x, y in zip(da, db, strict=True))
        c = sum(y and not x for x, y in zip(da, db, strict=True))
        diffs = [auroc(ra.s["healthy"], ra.s[lab]) - auroc(rb.s["healthy"], rb.s[lab])
                 for ra, rb in zip(res_a, res_b, strict=True)]
        out[lab] = {"mcnemar_b": b, "mcnemar_c": c, "mcnemar_p": mcnemar_exact(b, c),
                    "auroc_diff": _boot(diffs, CONFIG["seed"])}
    return out


def run_all(units: list[Unit], labels: list[str], fault_label: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for scen, fn in (("I", scenario_I), ("II", scenario_II)):
        res = {m: fn(units, m) for m in METHODS}
        if not res["rotorscope"]:
            out[scen] = {"skipped": "unidades insuficientes por grupo"}
            continue
        out[scen] = {"methods": {m: metrics(r, labels, fault_label) for m, r in res.items()},
                     "paired": {m: paired(res["rotorscope"], r, labels) for m, r in res.items() if m != "rotorscope"},
                     "unit_ids": [r.id for r in res["rotorscope"]],
                     "_raw": res}
    return out
