"""S9: ¿cuántos datos sanos necesita una máquina nueva? (PROTOCOL.md §S9, PROTOCOL_v7). Arranque en frío.

Solo `run_final` toca los datos (llamado desde bench.final). Se evalúa la API tal cual: `Baseline.from_stats` (lo
mismo que `Baseline.fit`) con los PRIMEROS datos sanos de cada máquina y `api.detection_p` + `recording_p` (lo mismo
que `diagnose`). Un punto de la rejilla es "no alcanzable" si la API no podría diagnosticar (n_cal por debajo del
mínimo o línea base imposible de ajustar).
"""

from __future__ import annotations

import json
import math
import os
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy import stats as sst

from rotorscope.api import Baseline, RotorscopeError, detection_p, n_cal_required, recording_p
from rotorscope.bench import s5
from rotorscope.dsp import Array
from rotorscope.features import WindowStats, raw_window_stats, subset
from rotorscope.io import ims, ottawa, paderborn
from rotorscope.stats import bootstrap_units

CONFIG: dict[str, Any] = {
    "protocol": "PROTOCOL.md §S9 (PROTOCOL_v7)",
    "seed": 20261124,
    "alpha": 0.05,
    "win_s": 0.1,
    "detectors": ["combo", "rms", "env_sk", "mahalanobis"],
    "primary": "combo",
    "n_boot": 2000,
    "ottawa": {"grid_s": [1, 2, 4, 6, 8], "test_s": [9.0, 10.0], "bearings": [*range(1, 11), *range(16, 21)]},
    "paderborn": {"grid_m": [1, 2, 3, 4, 6, 8, 10, 12, 14], "test_meas": [16, 20], "seconds_per_meas": 4.0,
                  "interference": [[16000.0, 1000.0]]},
    "ims": {"grid_h": [1, 2, 4, 8, 16], "stop_gap_h": 0.5, "healthy_phase": [0.10, 0.50], "event_k": 3,
            "event_m": 5, "refractory_h": 6.0, "maintained_gap_h": 24.0},
}
DET_ES = {"combo": "combinado (por defecto)", "rms": "RMS", "env_sk": "envolvente (SK)", "mahalanobis": "Mahalanobis"}
BANK_UNIT = {"Ottawa-I": "s", "Paderborn-C": "s", "IMS": "h"}


# ----------------------------------------------------------------------------------------------- núcleo (API)
def fit_or_reason(parts: list[WindowStats], fs: float, rpms: tuple[float, ...],
                  interference: list[tuple[float, float]]) -> Baseline | str:
    """La línea base que crearía la API con estos datos sanos, o el motivo por el que no se puede crear."""
    try:
        return Baseline.from_stats(parts, fs, rpms=rpms, win_s=CONFIG["win_s"], seed=CONFIG["seed"],
                                   interference=interference)
    except RotorscopeError:
        return "baseline_too_short"


def reachable(bl: Baseline | str, detector: str, alpha: float) -> bool:
    """¿Diagnosticaría la API con esta línea base y este detector? (mismas comprobaciones que `diagnose`)."""
    return (isinstance(bl, Baseline) and detector in bl.detectors
            and bl.n_cal >= n_cal_required(detector, alpha))


def decide(bl: Baseline, stats: WindowStats, detector: str) -> tuple[float, Array]:
    """p de la decisión (Rüger, como `diagnose`) y p por ventana."""
    wp, _ = detection_p(bl, stats, detector)
    return recording_p(wp), wp


def maintained_lead(event_t_h: list[float], end_h: float, gap_h: float) -> float:
    """Antelación con aviso mantenido (adenda de PROTOCOL_v5): racha final de eventos sin huecos > gap_h y con el
    último a ≤ gap_h del final. 0 si no hay aviso mantenido."""
    if not event_t_h or end_h - event_t_h[-1] > gap_h:
        return 0.0
    j = len(event_t_h) - 1
    while j > 0 and event_t_h[j] - event_t_h[j - 1] <= gap_h:
        j -= 1
    return float(end_h - event_t_h[j])


def operating_cum(t_h: Array, gap_h: float) -> Array:
    """Horas de funcionamiento acumuladas en cada snapshot (intervalos > gap_h = banco parado, no cuentan)."""
    d = np.diff(np.asarray(t_h, dtype=np.float64))
    return np.concatenate([[0.0], np.cumsum(np.where(d <= gap_h, d, 0.0))])


def _row(bank: str, unit: str, grid: float, n_learn: int, n_cal: int, det: str, item: str, item_id: str,
         p: float, wp: Array, t_h: float = float("nan")) -> dict[str, Any]:
    a = CONFIG["alpha"]
    return {"bank": bank, "unit": unit, "grid": float(grid), "n_learn_win": n_learn, "n_cal": n_cal, "detector": det,
            "item": item, "item_id": item_id, "p": p, "alarm": bool(p < a), "n_win": len(wp),
            "n_win_alarm": int(np.sum(wp < a)), "t_h": t_h}


# ----------------------------------------------------------------------------------------------- Ottawa-I
@dataclass
class OttawaUnit:
    bearing: int
    healthy: WindowStats  # 0–10 s completos
    rpm: float
    tests: dict[str, WindowStats]  # "healthy" / "developing" / "faulty" → ventanas [9, 10) s


def ottawa_units(root: Path) -> list[OttawaUnit]:
    files = ottawa.find_files(root)
    t0, t1 = CONFIG["ottawa"]["test_s"]
    out = []
    for b in CONFIG["ottawa"]["bearings"]:
        recs = {s: ottawa.load(files[(b, s)]) for s in range(3)}
        h = recs[0]
        st = raw_window_stats(h.signal, h.fs, float(h.meta["rpm"]) / 60.0, CONFIG["win_s"])  # type: ignore[arg-type]
        i0, i1 = int(round(t0 / CONFIG["win_s"])), int(round(t1 / CONFIG["win_s"]))
        tests = {"healthy": subset(st, slice(i0, i1))}
        for s, name in ((1, "developing"), (2, "faulty")):
            r = recs[s]
            seg = r.signal[int(t0 * r.fs): int(t1 * r.fs)]
            tests[name] = raw_window_stats(seg, r.fs, float(r.meta["rpm"]) / 60.0, CONFIG["win_s"])  # type: ignore[arg-type]
        out.append(OttawaUnit(b, st, float(h.meta["rpm"]), tests))  # type: ignore[arg-type]
    return out


def eval_ottawa(units: list[OttawaUnit]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    rows, win_rows, status = [], [], []
    for u in units:
        for T in CONFIG["ottawa"]["grid_s"]:
            n_learn = int(round(T / CONFIG["win_s"]))
            bl = fit_or_reason([subset(u.healthy, slice(0, n_learn))], ottawa.FS, (u.rpm,), [])
            for det in CONFIG["detectors"]:
                ok = reachable(bl, det, CONFIG["alpha"])
                n_cal = bl.n_cal if isinstance(bl, Baseline) else 0
                status.append({"bank": "Ottawa-I", "unit": f"ottawa-{u.bearing:02d}", "grid": float(T), "detector": det,
                               "reachable": ok, "n_learn_win": n_learn, "n_cal": n_cal,
                               "reason": "" if ok else (bl if isinstance(bl, str) else "n_cal_below_api_minimum")})
                if not ok:
                    continue
                assert isinstance(bl, Baseline)
                for item, st in u.tests.items():
                    p, wp = decide(bl, st, det)
                    rows.append(_row("Ottawa-I", f"ottawa-{u.bearing:02d}", T, n_learn, n_cal, det, item, item, p, wp))
                    win_rows += [{"bank": "Ottawa-I", "unit": f"ottawa-{u.bearing:02d}", "grid": float(T),
                                  "detector": det, "item": item, "window": i, "p": float(v)} for i, v in enumerate(wp)]
    return rows, win_rows, status


# ----------------------------------------------------------------------------------------------- Paderborn-C
def _pb_stats(path: str) -> tuple[WindowStats, float]:
    np.seterr(all="ignore")
    rec = paderborn.load(Path(path))
    rpm = float(rec.meta["rpm"])  # type: ignore[arg-type]
    return raw_window_stats(rec.signal, rec.fs, rpm / 60.0, CONFIG["win_s"]), rpm


PbKey = tuple[str, str, int]


def paderborn_data(root: Path, workers: int | None = None) -> tuple[dict[PbKey, tuple[WindowStats, float]],
                                                                     list[PbKey]]:
    files = paderborn.find_files(root)
    keys = [(c, cond, n) for c in paderborn.HEALTHY for cond in paderborn.CONDITIONS for n in range(1, 21)]
    missing = [k for k in keys if k not in files or k in paderborn.UNREADABLE]
    todo = [k for k in keys if k not in missing]
    for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[var] = "1"
    with ProcessPoolExecutor(max_workers=workers or max(1, min(6, (os.cpu_count() or 2) - 1))) as ex:
        res = list(ex.map(_pb_stats, [str(files[k]) for k in todo], chunksize=4))
    return dict(zip(todo, res, strict=True)), missing


def eval_paderborn(data: dict[tuple[str, str, int], tuple[WindowStats, float]]
                   ) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    c = CONFIG["paderborn"]
    interf = [(float(f), float(m)) for f, m in c["interference"]]
    rows, win_rows, status = [], [], []
    t0, t1 = c["test_meas"]
    for code in paderborn.HEALTHY:
        for cond in paderborn.CONDITIONS:
            for m in c["grid_m"]:
                learn = [data[(code, cond, n)] for n in range(1, m + 1) if (code, cond, n) in data]
                parts = [s for s, _ in learn]
                n_learn = sum(len(s.rms) for s in parts)
                bl = fit_or_reason(parts, paderborn.FS, tuple(r for _, r in learn), interf) if parts \
                    else "baseline_too_short"
                grid_s = m * c["seconds_per_meas"]
                for det in CONFIG["detectors"]:
                    ok = reachable(bl, det, CONFIG["alpha"])
                    n_cal = bl.n_cal if isinstance(bl, Baseline) else 0
                    status.append({"bank": "Paderborn-C", "unit": code, "cond": cond, "grid": grid_s, "detector": det,
                                   "reachable": ok, "n_learn_win": n_learn, "n_cal": n_cal,
                                   "reason": "" if ok else (bl if isinstance(bl, str) else "n_cal_below_api_minimum")})
                    if not ok:
                        continue
                    assert isinstance(bl, Baseline)
                    for n in range(t0, t1 + 1):
                        if (code, cond, n) not in data:
                            continue
                        p, wp = decide(bl, data[(code, cond, n)][0], det)
                        rows.append(_row("Paderborn-C", code, grid_s, n_learn, n_cal, det, "healthy",
                                         f"{cond}/{n}", p, wp))
                        win_rows += [{"bank": "Paderborn-C", "unit": code, "grid": grid_s, "detector": det,
                                      "item": f"{cond}/{n}", "window": i, "p": float(v)} for i, v in enumerate(wp)]
    return rows, win_rows, status


# ----------------------------------------------------------------------------------------------- IMS
def ims_runs(root: Path) -> list[s5.BearingRun]:
    out = []
    for r in s5.load_runs(root):
        n = ims.README_N_FILES[r.test]
        out.append(s5.BearingRun(r.test, r.bearing, r.times[:n], r.stats[:n]))
    return out


def eval_ims(runs: list[s5.BearingRun]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    c = CONFIG["ims"]
    rows, status, bearing_rows = [], [], []
    for r in runs:
        unit = f"{r.test}/B{r.bearing}"
        failed = ims.FAILED[r.test].get(r.bearing)
        n = len(r.stats)
        t_h = np.array([(t - r.times[0]).total_seconds() / 3600 for t in r.times])
        op = operating_cum(t_h, c["stop_gap_h"])
        h0, h1 = (int(math.floor(f * n)) for f in c["healthy_phase"])
        for T in c["grid_h"]:
            n_learn_snap = int(np.sum(op < T))
            enough = n_learn_snap <= h0
            bl = fit_or_reason(r.stats[:n_learn_snap], ims.FS, (ims.RPM,) * n_learn_snap, []) if enough \
                else "no_data_before_10pct"
            n_learn = sum(len(s.rms) for s in r.stats[:n_learn_snap])
            mon = list(range(n_learn_snap, n))
            for det in CONFIG["detectors"]:
                ok = reachable(bl, det, CONFIG["alpha"])
                n_cal = bl.n_cal if isinstance(bl, Baseline) else 0
                status.append({"bank": "IMS", "unit": unit, "grid": float(T), "detector": det, "reachable": ok,
                               "n_learn_win": n_learn, "n_learn_snapshots": n_learn_snap, "n_cal": n_cal,
                               "failed": failed or "",
                               "reason": "" if ok else (bl if isinstance(bl, str) else "n_cal_below_api_minimum")})
                if not ok:
                    continue
                assert isinstance(bl, Baseline)
                ps, flags = [], []
                for i in mon:
                    p, wp = decide(bl, r.stats[i], det)
                    ps.append(p)
                    flags.append(p < CONFIG["alpha"])
                    if not failed and h0 <= i < h1:
                        rows.append(_row("IMS", unit, T, n_learn, n_cal, det, "healthy", str(i), p, wp, float(t_h[i])))
                t_mon = t_h[n_learn_snap:]
                ev = s5.detect_events(t_mon, np.array(flags), c["event_k"], c["event_m"], c["refractory_h"])
                ev_t = [float(t_mon[i]) for i in ev]
                end = float(t_h[-1])
                phase_ev = [i for i in ev if h0 <= n_learn_snap + i < h1]
                bearing_rows.append({
                    "unit": unit, "test": r.test, "bearing": r.bearing, "failed": failed or "", "grid": float(T),
                    "detector": det, "n_cal": n_cal, "n_learn_snapshots": n_learn_snap,
                    "n_events": len(ev), "events_h_before_end": [round(end - t, 2) for t in ev_t],
                    "lead_maintained_h": maintained_lead(ev_t, end, c["maintained_gap_h"]) if failed else float("nan"),
                    "lead_first_h": (end - ev_t[0]) if (failed and ev_t) else (0.0 if failed else float("nan")),
                    "time_to_first_alarm_op_h": (float(op[n_learn_snap + ev[0]] - op[n_learn_snap - 1]) if ev
                                                 else float("nan")),
                    "phase_events": len(phase_ev) if not failed else 0,
                    "phase_exposure_op_h": s5.operating_hours(t_h[h0:h1], c["stop_gap_h"]) if not failed else 0.0,
                    "phase_fpr": float(np.mean(np.array(flags)[h0 - n_learn_snap:h1 - n_learn_snap]))
                    if not failed else float("nan")})
    return rows, status, bearing_rows


# ----------------------------------------------------------------------------------------------- resumen
def verdict(point: float, lo: float, n_units: int, alpha: float) -> str:
    """Regla 10 (CLAUDE.md, PROTOCOL_v6 b)."""
    if lo > alpha:
        return "violación"
    if point <= 2 * alpha and n_units >= 10:
        return "cumple"
    return "potencia insuficiente"


def _boot_mean(vals: list[float]) -> dict[str, float]:
    point, lo, hi = bootstrap_units(vals, lambda us: float(np.mean(us)), CONFIG["n_boot"], CONFIG["seed"])  # type: ignore[arg-type]
    return {"point": point, "lo": lo, "hi": hi, "n_units": len(vals)}


def _cp(k: int, n: int) -> dict[str, float]:
    lo = 0.0 if k == 0 else float(sst.beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(sst.beta.ppf(0.975, k + 1, n - k))
    return {"k": k, "n": n, "rate": k / n if n else float("nan"), "lo": lo, "hi": hi}


def false_alarm_summary(dec: pd.DataFrame, status: pd.DataFrame) -> dict[str, Any]:
    """Por banco, detector y punto de la rejilla: FPR por decisión (media por unidad) con IC y veredicto."""
    a = CONFIG["alpha"]
    out: dict[str, Any] = {}
    for (bank, det), st in status.groupby(["bank", "detector"]):
        grid_out = {}
        for g, sg in st.groupby("grid"):
            units = sorted(set(sg.loc[sg.reachable, "unit"]))
            if bank == "IMS":
                units = [u for u in units if not sg.loc[sg.unit == u, "failed"].iloc[0]]
            d = dec[(dec.bank == bank) & (dec.detector == det) & (dec.grid == g) & (dec.item == "healthy")]
            if not units or d.empty:
                grid_out[str(g)] = {"verdict": "no alcanzable", "n_units": 0,
                                    "n_cal": [int(sg.n_cal.min()), int(sg.n_cal.max())],
                                    "reasons": sorted(set(sg.reason) - {""})}
                continue
            per_u = d.groupby("unit").agg(fpr=("alarm", "mean"), wa=("n_win_alarm", "sum"), w=("n_win", "sum"))
            fpr = _boot_mean([float(v) for v in per_u.fpr])
            fpr_w = _boot_mean([float(v) for v in per_u.wa / per_u.w])
            grid_out[str(g)] = {"verdict": verdict(fpr["point"], fpr["lo"], len(per_u), a), "fpr": fpr,
                                "fpr_window": fpr_w, "n_units": fpr["n_units"],
                                "n_units_unreachable": int(sg.unit.nunique() - len(set(sg.loc[sg.reachable, "unit"]))),
                                "n_cal": [int(sg.loc[sg.reachable, "n_cal"].min()),
                                          int(sg.loc[sg.reachable, "n_cal"].max())],
                                "n_learn_win": [int(sg.n_learn_win.min()), int(sg.n_learn_win.max())]}
        out.setdefault(bank, {})[det] = grid_out
    return out


def main_result(fa: dict[str, Any]) -> dict[str, Any]:
    """Cantidad mínima de la rejilla con "cumple"; si no, por qué no se alcanza (PROTOCOL §S9)."""
    out: dict[str, Any] = {}
    for bank, dets in fa.items():
        for det, grid in dets.items():
            pts = sorted(grid.items(), key=lambda kv: float(kv[0]))
            ok = [float(g) for g, v in pts if v["verdict"] == "cumple"]
            reach = [v for _, v in pts if v["verdict"] != "no alcanzable"]
            if ok:
                res = {"status": "cumple", "min_grid": min(ok)}
            elif not reach:
                res = {"status": "no alcanzable"}
            elif any(v["n_units"] >= 10 for v in reach):
                res = {"status": "no se alcanza en la rejilla"}
            else:
                res = {"status": "potencia insuficiente"}
            out.setdefault(bank, {})[det] = {**res, "unit": BANK_UNIT[bank]}
    return out


def ottawa_detection(dec: pd.DataFrame) -> dict[str, Any]:
    d = dec[dec.bank == "Ottawa-I"]
    out: dict[str, Any] = {}
    for det, dd in d.groupby("detector"):
        top = dd.grid.max()
        res = {}
        for g, dg in dd.groupby("grid"):
            r: dict[str, Any] = {}
            for item in ("developing", "faulty"):
                x = dg[dg.item == item].set_index("unit").alarm
                r[item] = _cp(int(x.sum()), len(x))
                xt = dd[(dd.grid == top) & (dd.item == item)].set_index("unit").alarm
                common = sorted(set(x.index) & set(xt.index))
                diffs = [float(x[u]) - float(xt[u]) for u in common]
                r[f"{item}_minus_top"] = _boot_mean(diffs) if diffs else None
            res[str(g)] = r
        out[str(det)] = {"top_grid": float(top), "by_grid": res}
    return out


def ims_summary(br: pd.DataFrame) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for (det, g), d in br.groupby(["detector", "grid"]):
        f = d[d.failed != ""]
        nf = d[d.failed == ""]
        k, T = int(nf.phase_events.sum()), float(nf.phase_exposure_op_h.sum())
        rate = s5.garwood(k, T)
        out.setdefault(str(det), {})[str(g)] = {
            "lead_maintained_h": {u: float(v) for u, v in zip(f.unit, f.lead_maintained_h, strict=True)},
            "lead_maintained_median_h": float(np.median(f.lead_maintained_h)) if len(f) else float("nan"),
            "lead_first_h": {u: float(v) for u, v in zip(f.unit, f.lead_first_h, strict=True)},
            "n_failing_with_maintained_warning": int((f.lead_maintained_h > 0).sum()), "n_failing": len(f),
            "false_events_per_100h": {"k": k, "T_h": T, "rate": 100 * rate[0], "lo": 100 * rate[1],
                                      "hi": 100 * rate[2]},
            "time_to_first_alarm_op_h": {u: (None if np.isnan(v) else float(v))
                                         for u, v in zip(d.unit, d.time_to_first_alarm_op_h, strict=True)}}
    return out


# ----------------------------------------------------------------------------------------------- informe
def _pct(d: dict[str, float]) -> str:
    def f(x: float) -> str:
        return "—" if x is None or not np.isfinite(x) else f"{100 * x:.1f}".replace(".", ",")
    return f"{f(d['point'])} % [{f(d['lo'])}; {f(d['hi'])}]"


def _g(x: float) -> str:
    return f"{x:g}".replace(".", ",")


def report(res: dict[str, Any], commit: str, missing: list[Any]) -> str:
    L = ["# Rotorscope · S9 — ¿Cuántos datos sanos necesita una máquina nueva?", "",
         f"Protocolo: `PROTOCOL.md` §S9 (PROTOCOL_v7), commit `{commit}`. API tal cual (línea base con los PRIMEROS "
         "datos sanos, mitad ajusta y mitad calibra; decisión = p de Rüger < α = 5 %). FPR = decisiones sanas con "
         "alarma, media por unidad, IC 95 % por bootstrap de unidades (2000 réplicas, semilla 20261124). Regla 10: "
         "cumple solo sin violación, con valor puntual ≤ 10 % y ≥ 10 unidades. **Descriptivo, sin GO/NO-GO.**", "",
         "## Resultado principal: cantidad mínima con la que se cumple la regla 10", "",
         "| banco | " + " | ".join(DET_ES[d] for d in CONFIG["detectors"]) + " |",
         "|---|" + "---|" * len(CONFIG["detectors"])]
    for bank, dets in res["main"].items():
        cells = []
        for d in CONFIG["detectors"]:
            m = dets[d]
            cells.append(f"**{_g(m['min_grid'])} {m['unit']}**" if m["status"] == "cumple" else m["status"])
        L.append(f"| {bank} | " + " | ".join(cells) + " |")
    L += ["", "## Falsas alarmas por cantidad de datos sanos", ""]
    for bank, dets in res["false_alarms"].items():
        L += [f"### {bank} (unidad de la rejilla: {BANK_UNIT[bank]})", "",
              "| detector | aprendizaje | ventanas de calibración | unidades | FPR por decisión [IC] | "
              "FPR por ventana [IC] | veredicto |", "|---|---|---|---|---|---|---|"]
        for d in CONFIG["detectors"]:
            for g, v in sorted(dets[d].items(), key=lambda kv: float(kv[0])):
                nc = v["n_cal"]
                nc_s = str(nc[0]) if nc[0] == nc[1] else f"{nc[0]}–{nc[1]}"
                if v["verdict"] == "no alcanzable":
                    L.append(f"| {DET_ES[d]} | {_g(float(g))} {BANK_UNIT[bank]} | {nc_s} | — | — | — | no alcanzable "
                             f"({', '.join(v['reasons'])}) |")
                else:
                    L.append(f"| {DET_ES[d]} | {_g(float(g))} {BANK_UNIT[bank]} | {nc_s} | {v['n_units']} | "
                             f"{_pct(v['fpr'])} | {_pct(v['fpr_window'])} | {v['verdict']} |")
        L.append("")
    L += ["## Detección", "", "### Ottawa-I: rodamientos con alarma (tramo 9–10 s)", "",
          "| detector | aprendizaje | 'en desarrollo' | 'fallo' | 'fallo' frente al máximo de la rejilla [IC] |",
          "|---|---|---|---|---|"]
    for d, v in res["ottawa_detection"].items():
        for g, r in sorted(v["by_grid"].items(), key=lambda kv: float(kv[0])):
            dv, fl = r["developing"], r["faulty"]
            diff = r["faulty_minus_top"]
            L.append(f"| {DET_ES[d]} | {_g(float(g))} s | {dv['k']}/{dv['n']} | {fl['k']}/{fl['n']} | "
                     f"{_pct(diff) if diff else '—'} |")
    if not res["ottawa_detection"]:
        L.append("| — | ningún punto alcanzable | | | |")
    L += ["", "### IMS: antelación del aviso mantenido (4 rodamientos que fallan) y falsas alarmas por 100 h", "",
          "| detector | aprendizaje | antelación mantenida por rodamiento (h) | con aviso mantenido | falsas alarmas "
          "por 100 h en la fase sana [IC Garwood] |", "|---|---|---|---|---|"]
    for d, v in res["ims"].items():
        for g, r in sorted(v.items(), key=lambda kv: float(kv[0])):
            leads = ", ".join(f"{u}: {_g(round(x, 1))}" for u, x in r["lead_maintained_h"].items())
            fe = r["false_events_per_100h"]
            L.append(f"| {DET_ES[d]} | {_g(float(g))} h | {leads} | {r['n_failing_with_maintained_warning']}/"
                     f"{r['n_failing']} | {_g(round(fe['rate'], 2))} [{_g(round(fe['lo'], 2))}; "
                     f"{_g(round(fe['hi'], 2))}] ({fe['k']} en {_g(round(fe['T_h'], 1))} h) |")
    L += ["", "## Límites", "",
          "- Paderborn-C (6 sanos) e IMS (8 que no fallan) no pueden llegar a 'cumple' por la regla 10 "
          "(< 10 unidades): declarado antes de ejecutar.",
          "- Ottawa: una sola grabación sana de 10 s por rodamiento; el combinado necesitaría 24 s (no alcanzable).",
          "- Paderborn: se supone que la numeración de las mediciones es el orden temporal. Sin detección (los dañados "
          "no tienen historia sana).",
          "- IMS: snapshots de 1 s cada 10 min; los 4 rodamientos de un ensayo no son independientes.",
          f"- Mediciones de Paderborn omitidas (ilegibles o ausentes): {len(missing)}.", "",
          "Por unidad: `per_unit.parquet`; por decisión: `per_decision.parquet`; por ventana: `per_window.parquet`; "
          "IMS por rodamiento: `ims_bearings.parquet`; estado de cada punto: `status.parquet`.", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------------------------- figuras
def figures(res: dict[str, Any], out: Path) -> None:
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    from rotorscope.viz import ACCENT, GREY, LIGHT, NEUTRALS, _save

    def num(v: float, _p: object = None) -> str:
        return f"{v:g}".replace(".", ",")

    pct = FuncFormatter(lambda v, _p=None: num(v) + " %" if v >= 0 else "")
    a = 100 * CONFIG["alpha"]
    styles = {"combo": (ACCENT, "o", "Combinado (por defecto)"), "rms": (GREY, "s", "RMS")}
    fig, axes = plt.subplots(1, 3, figsize=(13, 6.0))
    for ax, bank in zip(axes, ("Ottawa-I", "Paderborn-C", "IMS"), strict=True):
        dets = res["false_alarms"].get(bank, {})
        grid = sorted({float(g) for d in dets.values() for g in d})
        for det, (col, mk, lab) in styles.items():
            pts = sorted(dets.get(det, {}).items(), key=lambda kv: float(kv[0]))
            ok = [(float(g), v) for g, v in pts if v["verdict"] != "no alcanzable"]
            if ok:
                xs = [g for g, _ in ok]
                ys = [100 * v["fpr"]["point"] for _, v in ok]
                ax.errorbar(xs, ys, yerr=[[y - 100 * v["fpr"]["lo"] for y, (_, v) in zip(ys, ok, strict=True)],
                                          [100 * v["fpr"]["hi"] - y for y, (_, v) in zip(ys, ok, strict=True)]],
                            color=col, marker=mk, capsize=3, label=lab)
            nx = [float(g) for g, v in pts if v["verdict"] == "no alcanzable"]
            if nx:
                ax.scatter(nx, [0] * len(nx), marker="x", color=col, s=45, zorder=3,
                           label=f"{lab}: no alcanzable (faltan datos sanos para el mínimo de la API)")
        ax.axhline(a, color=GREY, ls="--", lw=1.2, label="Lo prometido (α = 5 %)")
        ax.set_xscale("log", base=2)
        ax.set_xticks(grid)
        ax.set_xticklabels([num(g) for g in grid])
        ax.minorticks_off()
        ax.yaxis.set_major_formatter(pct)
        ax.set_ylim(bottom=-2 if bank != "Ottawa-I" else -0.5)
        ax.set_xlabel("Datos sanos usados para aprender\n(" + ("horas de funcionamiento" if bank == "IMS"
                                                                 else "segundos de señal") + ")")
        n = max((v.get("n_units", 0) for d in dets.values() for v in d.values()), default=0)
        ax.set_title(f"{bank} ({n} máquinas sanas)", fontsize=10)
    axes[0].set_ylabel("Falsas alarmas reales en máquinas sanas (FPR, %)")
    seen: dict[str, Any] = {}
    for ax in axes:
        for h, lab in zip(*ax.get_legend_handles_labels(), strict=True):
            seen.setdefault(lab, h)
    fig.suptitle("¿Cuántos datos sanos necesita una máquina nueva?\nPrimeros datos sanos de cada máquina · por encima "
                 "de la línea discontinua = más falsas alarmas de las prometidas · barras = IC 95 % por máquina",
                 fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.8))
    # leyenda en una línea (o dos si no cabe), sin caja, encima de las gráficas: fuera del área de datos
    fig.legend(list(seen.values()), list(seen), loc="lower left", ncol=3, frameon=False, fontsize=8.5,
               bbox_to_anchor=(0.01, 0.8))
    fig.savefig(out / "fig_false_alarms.png")  # sin _save: su tight_layout quitaría el sitio de la leyenda
    plt.close(fig)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [1, 1.4]})
    od = res["ottawa_detection"]
    dets_o = [d for d in ("rms", "mahalanobis", "env_sk") if d in od]
    names = {"rms": "RMS", "mahalanobis": "Mahalanobis", "env_sk": "Envolvente (SK)"}
    for j, (item, lab, col) in enumerate((("developing", "En desarrollo", LIGHT), ("faulty", "Fallo", GREY))):
        vals = [100 * od[d]["by_grid"][str(od[d]["top_grid"])][item]["rate"] for d in dets_o]
        a1.bar(np.arange(len(dets_o)) + (j - 0.5) * 0.38, vals, width=0.36, color=col, label=lab)
    a1.set_xticks(range(len(dets_o)), [names[d] for d in dets_o])
    a1.yaxis.set_major_formatter(pct)
    a1.set_ylim(0, 125)
    a1.set_yticks(range(0, 101, 20))
    a1.set_ylabel("Rodamientos con alarma (detección, %)")
    a1.set_title("Ottawa-I con 8 s de señal sana (único punto alcanzable;\nel combinado no llega al mínimo)",
                 fontsize=10)
    a1.legend(frameon=False, fontsize=8.5, loc="lower left", ncol=2, bbox_to_anchor=(0.0, 1.0))
    a1.set_title(a1.get_title(), fontsize=10, pad=24)
    im = res["ims"].get("combo", {})
    grid_h = sorted(float(g) for g in im)
    units = sorted({u for r in im.values() for u in r["lead_maintained_h"]})
    tes = {"1st_test": "Ensayo 1", "2nd_test": "Ensayo 2", "3rd_test": "Ensayo 3"}
    for k, u in enumerate(units):
        ys = [im[str(g)]["lead_maintained_h"].get(u, float("nan")) for g in grid_h]
        t, b = u.split("/")
        a2.plot(grid_h, ys, marker="os^D"[k % 4], color=NEUTRALS[k % len(NEUTRALS)],  # sin colores de alarma
                label=f"{tes.get(t, t)}, rodamiento {b[1:]}")
    a2.set_xscale("log", base=2)
    a2.set_xticks(grid_h)
    a2.set_xticklabels([num(g) for g in grid_h])
    a2.minorticks_off()
    a2.set_xlabel("Datos sanos usados para aprender (horas de funcionamiento)")
    a2.set_ylabel("Aviso antes del final del ensayo\n(antelación mantenida, horas)")
    a2.set_title("IMS, combinado: una línea por rodamiento que falla\n(sin punto = aún no alcanzable; 0 = sin aviso "
                 "mantenido)\nEnsayo 1: los rodamientos 3 y 4 coinciden", fontsize=10)
    a2.legend(frameon=False, fontsize=8.5, loc="center left", bbox_to_anchor=(1.01, 0.5))
    fig.suptitle("¿Se pierde detección con menos datos sanos?\nPrimeros datos sanos de cada máquina · más alto = "
                 "mejor", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    _save(fig, out / "fig_detection.png")


def replot(out: Path) -> None:
    """Solo presentación: rehace las figuras desde metrics.json sin evaluar; comprueba que metrics.json y report.md
    no cambian."""
    import hashlib

    def digest() -> tuple[str, str]:
        return tuple(hashlib.sha256((out / f).read_bytes()).hexdigest() for f in ("metrics.json", "report.md"))  # type: ignore[return-value]

    before = digest()
    figures(json.loads((out / "metrics.json").read_text(encoding="utf-8")), out)
    if digest() != before:
        raise SystemExit("metrics.json o report.md cambiaron: no debería")


# ----------------------------------------------------------------------------------------------- ejecución
def summarize(dec: pd.DataFrame, status: pd.DataFrame, br: pd.DataFrame) -> dict[str, Any]:
    fa = false_alarm_summary(dec, status)
    return {"false_alarms": fa, "main": main_result(fa), "ottawa_detection": ottawa_detection(dec),
            "ims": ims_summary(br) if not br.empty else {}}


def run_final(root: Path, out: Path, commit: str, log: Callable[[str], None] = print) -> dict[str, Any]:
    np.seterr(all="ignore")
    rows: list[dict[str, Any]] = []
    wins: list[dict[str, Any]] = []
    status: list[dict[str, Any]] = []
    r1, w1, s1 = eval_ottawa(ottawa_units(root / "ottawa"))
    log(f"[S9] Ottawa: {len(r1)} decisiones")
    pdata, missing = paderborn_data(root / "paderborn")
    r2, w2, s2 = eval_paderborn(pdata)
    log(f"[S9] Paderborn: {len(r2)} decisiones; omitidas {len(missing)}")
    r3, s3, br = eval_ims(ims_runs(root / "ims"))
    log(f"[S9] IMS: {len(r3)} decisiones sanas")
    rows, wins, status = r1 + r2 + r3, w1 + w2, s1 + s2 + s3
    dec, st, bdf = pd.DataFrame(rows), pd.DataFrame(status), pd.DataFrame(br)
    res = summarize(dec, st, bdf)
    res["paderborn_missing"] = [list(k) for k in missing]
    out.mkdir(parents=True, exist_ok=True)
    (out / "git_hash.txt").write_text(commit + "\n")
    (out / "config.yaml").write_text(yaml.safe_dump(CONFIG, allow_unicode=True), encoding="utf-8")
    dec.to_parquet(out / "per_decision.parquet", compression="zstd", index=False)
    pd.DataFrame(wins).to_parquet(out / "per_window.parquet", compression="zstd", index=False)
    st.to_parquet(out / "status.parquet", compression="zstd", index=False)
    bdf.assign(events_h_before_end=bdf.events_h_before_end.map(json.dumps)).to_parquet(
        out / "ims_bearings.parquet", compression="zstd", index=False)
    (dec[dec.item == "healthy"].groupby(["bank", "unit", "detector", "grid"])
     .agg(fpr=("alarm", "mean"), n_decisions=("alarm", "size"), n_win_alarm=("n_win_alarm", "sum"),
          n_win=("n_win", "sum")).reset_index().to_parquet(out / "per_unit.parquet", compression="zstd", index=False))
    (out / "metrics.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    figures(res, out)
    (out / "report.md").write_text(report(res, commit, missing), encoding="utf-8")
    return res
