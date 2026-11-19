"""S5: IMS — antelación de la alarma y falsas alarmas en el tiempo (PROTOCOL.md §S5, configuración PROTOCOL_v5).

Solo `run_final` toca IMS (llamado desde bench.final, que comprueba el protocolo). Las funciones de evaluación son
genéricas y se prueban con datos sintéticos.

Modo principal: línea base de la PROPIA máquina. Para cada rodamiento de cada ensayo: primer 10 % de sus snapshots =
línea base (primera mitad ajusta, segunda mitad calibra, por bloques contiguos). Ventanas de 0,1 s dentro de cada
snapshot de 1 s. p-valor por ventana (conformal); p-valor del snapshot = min(1, 2·p₍₅₎), con p₍₅₎ el 5.º menor de
sus 10 p-valores de ventana (mezcla por cuantiles: válida con cualquier dependencia entre ventanas).
Evento de alarma = ≥ 3 de 5 snapshots consecutivos con p < α; periodo refractario de 6 h.
"""

from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy import stats as sst

from rotorscope.bench.baselines import score_sets
from rotorscope.conformal import p_values
from rotorscope.dsp import Array
from rotorscope.features import WindowStats, allowed_bands, candidate_bands, concat, raw_window_stats, select_band
from rotorscope.io import ims

CONFIG: dict[str, Any] = {
    "protocol": "PROTOCOL.md v5 (S5)",
    "seed": 20261118,
    "win_s": 0.1,
    "alpha": 0.05,
    "alphas_validity": [0.01, 0.05, 0.10],
    "baseline_frac": 0.10,
    "healthy_phase": [0.10, 0.50],
    "event_k": 3,
    "event_m": 5,
    "refractory_h": 6.0,
    "stop_gap_h": 0.5,  # un hueco > 30 min entre snapshots = banco parado (Readme: se reanuda al día siguiente)
    "snapshot_rank": 5,  # p del snapshot = min(1, (n_win / rank)·p_(rank)) = 2·p_(5) con 10 ventanas
    "n_cal_min": 59,  # combinado de 3 detectores por ventana: n_cal ≥ 3/α − 1
    "interference_bands": [],  # IMS: no hay inversor ni interferencia documentada (DATA.md §5)
    "primary": "combo3",
    "base_methods": ["rms", "rotorscope", "env_sk", "kurtosis"],
    "methods": ["combo3", "rms", "kurtosis", "env_sk", "combo2", "rotorscope"],
    "n_boot": 2000,
}
NAMES = {"combo3": "Rotorscope v5 (Bonferroni RMS + Mahalanobis + envolvente SK)", "rms": "RMS",
         "kurtosis": "curtosis", "env_sk": "envolvente (banda por SK)",
         "combo2": "Bonferroni RMS + Mahalanobis (S3/S4)", "rotorscope": "Mahalanobis S1"}
TEST_ES = {"1st_test": "Ensayo 1", "2nd_test": "Ensayo 2", "3rd_test": "Ensayo 3",
           "3rd_test_full": "Ensayo 3 (6324 ficheros)"}
FULL3 = "3rd_test_full"  # sensibilidad: ensayo 3 con todos los ficheros del archivo (no solo los del Readme)
FAIL_ES = {"inner": "pista interior", "outer": "pista exterior", "roller": "rodillo"}


# ----------------------------------------------------------------------------------------------- reglas puras
def snapshot_p(p_win: Array, rank: int) -> float:
    """p-valor del snapshot a partir de los p-valores de sus ventanas: min(1, (K/r)·p₍ᵣ₎). Válido con cualquier
    dependencia: si p₍ᵣ₎ ≤ t, al menos r de los K p-valores son ≤ t, y por Markov P(#{p ≤ t} ≥ r) ≤ K·t / r."""
    p = np.sort(np.asarray(p_win, dtype=np.float64))
    return float(min(1.0, len(p) / rank * p[rank - 1]))


def bonferroni_k(*ps: Array) -> Array:
    """Bonferroni de k p-valores (PROTOCOL_v5 d): min(1, k·min(p₁…p_k)). Válido con cualquier dependencia."""
    return np.asarray(np.minimum(1.0, len(ps) * np.min(np.vstack(ps), axis=0)), dtype=np.float64)


def detect_events(t_h: Array, flags: Array, k: int, m: int, refractory_h: float) -> list[int]:
    """Índices de los snapshots en los que se dispara un evento: entre los últimos m snapshots (incluido el actual)
    hay ≥ k con p < α, y han pasado ≥ refractory_h horas desde el evento anterior. Si la condición sigue cumpliéndose
    al terminar el refractario, cuenta como un evento nuevo."""
    f = np.asarray(flags, dtype=bool)
    out: list[int] = []
    last = -np.inf
    for i in range(len(f)):
        if f[max(0, i - m + 1): i + 1].sum() >= k and t_h[i] - last >= refractory_h - 1e-9:
            out.append(i)
            last = float(t_h[i])
    return out


def garwood(k: int, exposure: float, conf: float = 0.95) -> tuple[float, float, float]:
    """Tasa de Poisson k/T con IC exacto de Garwood: [χ²(a/2; 2k)/2, χ²(1 − a/2; 2k + 2)/2] / T."""
    if exposure <= 0:
        return float("nan"), float("nan"), float("nan")
    a = 1 - conf
    lo = 0.0 if k == 0 else float(sst.chi2.ppf(a / 2, 2 * k) / 2)
    hi = float(sst.chi2.ppf(1 - a / 2, 2 * k + 2) / 2)
    return k / exposure, lo / exposure, hi / exposure


def operating_hours(t_h: Array, gap_h: float) -> float:
    """Horas de funcionamiento vigilado: suma de los intervalos entre snapshots consecutivos que no superan gap_h
    (un intervalo mayor es una parada del banco y no cuenta)."""
    d = np.diff(np.asarray(t_h, dtype=np.float64))
    return float(d[d <= gap_h].sum())


def split_indices(n: int, baseline_frac: float, phase: tuple[float, float]) -> dict[str, tuple[int, int]]:
    """Bloques por índice de snapshot: línea base = primer 10 % (ajuste = 1.ª mitad, calibración = 2.ª mitad),
    monitorización = resto; fase sana = [10 %, 50 %)."""
    n_base = int(np.floor(baseline_frac * n))
    n_fit = n_base // 2
    return {"fit": (0, n_fit), "cal": (n_fit, n_base), "monitor": (n_base, n),
            "healthy": (int(np.floor(phase[0] * n)), int(np.floor(phase[1] * n)))}


# ----------------------------------------------------------------------------------------------- evaluación
@dataclass
class BearingRun:
    test: str
    bearing: int
    times: list[datetime]
    stats: list[WindowStats]  # una por snapshot (10 ventanas cada una)


@dataclass
class BearingResult:
    test: str
    bearing: int
    failed: str | None
    idx: dict[str, tuple[int, int]]
    n_cal: int
    band: tuple[float, float]
    t_h: Array  # horas desde el inicio del ensayo, por snapshot de monitorización
    t_end_h: float
    p_win: dict[str, Array]  # método → (n_mon, n_win) p-valores por ventana
    p_snap: dict[str, Array]  # método → (n_mon,)
    score_snap: dict[str, Array]  # método base → mediana del score por snapshot (n_mon,)
    score_win: dict[str, tuple[Array, Array]] = field(default_factory=dict)  # método → (cal, monitor) por ventana
    events: dict[str, list[int]] = field(default_factory=dict)


def evaluate_bearing(run: BearingRun, failed: str | None, fs: float) -> BearingResult:
    n = len(run.stats)
    idx = split_indices(n, CONFIG["baseline_frac"], tuple(CONFIG["healthy_phase"]))  # type: ignore[arg-type]
    f0, f1 = idx["fit"]
    c0, c1 = idx["cal"]
    m0, m1 = idx["monitor"]
    allowed = allowed_bands(fs, CONFIG["interference_bands"])
    base = concat(run.stats[f0:f1])
    sets = run.stats[c0:c1] + run.stats[m0:m1]
    t0 = run.times[0]
    t_h = np.array([(t - t0).total_seconds() / 3600 for t in run.times[m0:m1]])
    n_win = run.stats[m0].rms.shape[0]
    p_win: dict[str, Array] = {}
    score_snap: dict[str, Array] = {}
    score_win: dict[str, tuple[Array, Array]] = {}
    n_cal = 0
    for m in CONFIG["base_methods"]:
        s = score_sets(m, base, sets, seed=CONFIG["seed"], allowed=allowed)
        cal = np.concatenate(s[: c1 - c0])
        mon = s[c1 - c0:]
        n_cal = len(cal)
        p_win[m] = np.vstack([p_values(cal, si) for si in mon])
        score_snap[m] = np.array([np.median(si) for si in mon])
        score_win[m] = (cal, np.vstack(mon))
    p_win["combo3"] = bonferroni_k(p_win["rms"].ravel(), p_win["rotorscope"].ravel(),
                                   p_win["env_sk"].ravel()).reshape(-1, n_win)
    p_win["combo2"] = bonferroni_k(p_win["rms"].ravel(), p_win["rotorscope"].ravel()).reshape(-1, n_win)
    p_snap = {m: np.array([snapshot_p(r, CONFIG["snapshot_rank"]) for r in pw]) for m, pw in p_win.items()}
    events = {m: detect_events(t_h, ps < CONFIG["alpha"], CONFIG["event_k"], CONFIG["event_m"],
                               CONFIG["refractory_h"]) for m, ps in p_snap.items()}
    band = candidate_bands(fs)[select_band(base, allowed)]
    return BearingResult(run.test, run.bearing, failed, idx, n_cal, band, t_h,
                         (run.times[-1] - t0).total_seconds() / 3600, p_win, p_snap, score_snap, score_win, events)


def p_min_snapshot(method: str, n_cal: int, n_win: int = 10) -> float:
    k = {"combo3": 3, "combo2": 2}.get(method, 1)
    return min(1.0, n_win / CONFIG["snapshot_rank"] * k / (n_cal + 1))


def summarize(results: list[BearingResult]) -> dict[str, Any]:
    """Antelación (rodamientos que fallan), falsas alarmas por hora (fase sana de los que no fallan, Garwood) y
    validez descriptiva por ventana y por snapshot en esa fase."""
    rng_seed = CONFIG["seed"]
    per_bearing: list[dict[str, Any]] = []
    for r in results:
        m0 = r.idx["monitor"][0]
        h0, h1 = r.idx["healthy"]
        rec: dict[str, Any] = {"test": r.test, "bearing": r.bearing, "failed": r.failed,
                               "n_snapshots": r.idx["monitor"][1], "idx": r.idx, "n_cal_windows": r.n_cal,
                               "band_env_sk_Hz": list(r.band), "duration_h": r.t_end_h,
                               "healthy_exposure_h": operating_hours(r.t_h[h0 - m0: h1 - m0 + 1],
                                                                     CONFIG["stop_gap_h"]),
                               "healthy_calendar_h": float(r.t_h[h1 - m0] - r.t_h[h0 - m0]), "methods": {}}
        for m in CONFIG["methods"]:
            ev = r.events[m]
            ev_h = [float(r.t_end_h - r.t_h[i]) for i in ev]
            ev_op = [operating_hours(r.t_h[i:], CONFIG["stop_gap_h"]) for i in ev]
            in_phase = [i for i in ev if h0 - m0 <= i < h1 - m0]
            ph = slice(h0 - m0, h1 - m0)
            rec["methods"][m] = {
                "p_min_snapshot": p_min_snapshot(m, r.n_cal),
                "events_hours_before_end": ev_h,
                "events_time_frac": [float(r.t_h[i] / r.t_end_h) for i in ev],
                "lead_time_h": ev_h[0] if ev_h else 0.0,
                "lead_time_operating_h": ev_op[0] if ev_op else 0.0,
                "first_event_time_frac": float(r.t_h[ev[0]] / r.t_end_h) if ev else None,
                "n_events_healthy_phase": len(in_phase),
                "fpr_snapshot_healthy": float(np.mean(r.p_snap[m][ph] < CONFIG["alpha"])),
                "fpr_window_healthy": {str(a): float(np.mean(r.p_win[m][ph] < a)) for a in CONFIG["alphas_validity"]},
                "frac_alarm_snapshots_last_10pct": float(np.mean(
                    r.p_snap[m][int(np.floor(0.9 * r.idx["monitor"][1])) - m0:] < CONFIG["alpha"])),
            }
        per_bearing.append(rec)
    healthy = [b for b in per_bearing if b["failed"] is None]
    failing = [b for b in per_bearing if b["failed"] is not None]
    agg: dict[str, Any] = {}
    for m in CONFIG["methods"]:
        k = sum(b["methods"][m]["n_events_healthy_phase"] for b in healthy)
        T = sum(b["healthy_exposure_h"] for b in healthy)
        rate, lo, hi = garwood(k, T)
        Tc = sum(b["healthy_calendar_h"] for b in healthy)
        by_test = {}
        for t in ims.TESTS:
            hb = [b for b in healthy if b["test"] == t]
            kt, Tt = sum(b["methods"][m]["n_events_healthy_phase"] for b in hb), sum(b["healthy_exposure_h"] for b in hb)
            by_test[t] = dict(zip(("rate", "lo", "hi"), garwood(kt, Tt), strict=True)) | {"k": kt, "T_h": Tt}
        fpr_snap = [b["methods"][m]["fpr_snapshot_healthy"] for b in healthy]
        validity = {}
        for a in CONFIG["alphas_validity"]:
            vals = [b["methods"][m]["fpr_window_healthy"][str(a)] for b in healthy]
            validity[str(a)] = _boot_mean(vals, rng_seed) | {"violation_flag": _boot_mean(vals, rng_seed)["lo"] > a}
        agg[m] = {"false_alarms": {"k": k, "T_h": T, "rate_per_h": rate, "lo": lo, "hi": hi,
                                   "per_100h": rate * 100, "lo_100h": lo * 100, "hi_100h": hi * 100, "by_test": by_test,
                                   "T_calendar_h": Tc,
                                   "per_100h_calendar": dict(zip(("rate", "lo", "hi"),
                                                                 (100 * x for x in garwood(k, Tc)), strict=True))},
                  "fpr_snapshot_healthy": _boot_mean(fpr_snap, rng_seed) | {
                      "violation_flag": _boot_mean(fpr_snap, rng_seed)["lo"] > CONFIG["alpha"]},
                  "fpr_window_healthy": validity,
                  "lead_time_h": {f"{b['test']}/B{b['bearing']}": b["methods"][m]["lead_time_h"] for b in failing},
                  "failing_detected": sum(1 for b in failing if b["methods"][m]["events_hours_before_end"]),
                  "n_failing": len(failing)}
    return {"per_bearing": per_bearing, "aggregate": agg}


def _boot_mean(vals: list[float], seed: int) -> dict[str, float]:
    """Media por unidad (rodamiento) con IC por bootstrap de rodamientos."""
    v = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    reps = np.array([v[rng.integers(0, len(v), len(v))].mean() for _ in range(CONFIG["n_boot"])])
    return {"mean": float(v.mean()), "lo": float(np.quantile(reps, 0.025)), "hi": float(np.quantile(reps, 0.975)),
            "n": len(v)}


# ----------------------------------------------------------------------------------------------- carga (IMS)
def _process_snapshot(args: tuple[str, str]) -> list[WindowStats]:
    path, test = args
    x = ims.read_snapshot(Path(path))
    if x.shape[1] != ims.N_CHANNELS[test]:
        raise ValueError(f"{path}: {x.shape[1]} canales")
    f_shaft = ims.RPM / 60.0
    return [raw_window_stats(x[:, ims.CHANNEL[test][b]], ims.FS, f_shaft, CONFIG["win_s"]) for b in (1, 2, 3, 4)]


def _init_worker() -> None:
    np.seterr(all="ignore")


def load_runs(root: Path, workers: int | None = None) -> list[BearingRun]:
    files = ims.find_files(root)
    for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[var] = "1"
    workers = workers or max(1, min(6, (os.cpu_count() or 2) - 1))
    runs: list[BearingRun] = []
    with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker) as ex:
        for t in ims.TESTS:
            stats = list(ex.map(_process_snapshot, [(str(p), t) for p in files[t]], chunksize=16))
            times = [ims.timestamp(p.name) for p in files[t]]
            for j, b in enumerate((1, 2, 3, 4)):
                runs.append(BearingRun(t, b, times, [s[j] for s in stats]))
            print(f"[S5] {t}: {len(files[t])} snapshots procesados", flush=True)
    return runs


# ----------------------------------------------------------------------------------------------- salidas
def per_window_table(results: list[BearingResult]) -> pd.DataFrame:
    """Una fila por ventana de calibración y de monitorización de los 4 detectores base (score y p). Los combinados
    se obtienen con su fórmula (bonferroni_k) a partir de estos p. p de las ventanas de calibración = NaN."""
    frames = []
    for r in results:
        n_mon, n_win = r.p_win["rms"].shape
        snap = np.repeat(np.arange(r.idx["monitor"][0], r.idx["monitor"][1]), n_win)
        win = np.tile(np.arange(n_win), n_mon)
        for m in CONFIG["base_methods"]:
            sc_mon = r.score_win[m][1].ravel()
            frames.append(pd.DataFrame({"test": r.test, "bearing": r.bearing, "method": m, "role": "monitor",
                                        "snapshot": snap, "window": win, "p": r.p_win[m].ravel(),
                                        "score": sc_mon.astype(np.float32)}))
            cal = r.score_win[m][0]
            c0, c1 = r.idx["cal"]
            frames.append(pd.DataFrame({"test": r.test, "bearing": r.bearing, "method": m, "role": "calibration",
                                        "snapshot": np.repeat(np.arange(c0, c1), n_win)[: len(cal)],
                                        "window": np.tile(np.arange(n_win), c1 - c0)[: len(cal)],
                                        "p": np.nan, "score": cal.astype(np.float32)}))
    df = pd.concat(frames, ignore_index=True)
    for c in ("test", "method", "role"):
        df[c] = df[c].astype("category")
    df["bearing"] = df["bearing"].astype("int8")
    df["snapshot"] = df["snapshot"].astype("int16")
    df["window"] = df["window"].astype("int8")
    return df


def per_snapshot_table(results: list[BearingResult], runs: dict[tuple[str, int], BearingRun]) -> pd.DataFrame:
    rows = []
    for r in results:
        times = runs[(r.test, r.bearing)].times[r.idx["monitor"][0]:]
        for m in CONFIG["methods"]:
            rows.append(pd.DataFrame({
                "test": r.test, "bearing": r.bearing, "method": m,
                "snapshot": np.arange(r.idx["monitor"][0], r.idx["monitor"][1]), "time": times,
                "hours_from_start": r.t_h, "hours_before_end": r.t_end_h - r.t_h, "p": r.p_snap[m],
                "median_score": r.score_snap.get(m, np.full(len(r.t_h), np.nan)),
                "event": np.isin(np.arange(len(r.t_h)), r.events[m])}))
    df = pd.concat(rows, ignore_index=True)
    for c in ("test", "method"):
        df[c] = df[c].astype("category")
    return df


def _f(x: float, nd: int = 1) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def report(summary: dict[str, Any], commit: str, audit: dict[str, Any]) -> str:
    agg, pb = summary["aggregate"], summary["per_bearing"]
    failing = [b for b in pb if b["failed"]]
    healthy = [b for b in pb if not b["failed"]]
    L = ["# Rotorscope · S5 — IMS (ensayos hasta el fallo; NASA PCoE / IMS, University of Cincinnati)", "",
         f"Protocolo: `PROTOCOL.md` §S5 (configuración de detección PROTOCOL_v5) congelado en el commit `{commit}`. "
         "**Modo principal: línea base de la propia máquina.** Primera prueba independiente de las novedades de v5 "
         "(combinado de 3 detectores; exclusión de bandas configurable: en IMS no hay inversor documentado, no se "
         "excluye ninguna banda).", "",
         "**Sin regla GO/NO-GO (descriptivo, declarado antes de evaluar):** n = 3 ensayos, 4 rodamientos que fallan y 8 "
         "que no fallan.", "",
         "## Datos", "",
         "| ensayo | snapshots | inicio → final | duración (h) | línea base (snapshots: ajuste + calibración) | "
         "ventanas de calibración | rodamientos que fallan (Readme) |", "|---|---|---|---|---|---|---|"]
    for t in ims.TESTS:
        a = audit["tests"][t]
        b0 = next(b for b in pb if b["test"] == t)
        fit, cal = b0["idx"]["fit"], b0["idx"]["cal"]
        fl = ", ".join(f"rodamiento {k} ({FAIL_ES[v]})" for k, v in ims.FAILED[t].items())
        L.append(f"| {TEST_ES[t]} | {a['n_files']} | {a['first']} → {a['last']} | {_f(a['duration_h'])} | "
                 f"{cal[1]} ({fit[1] - fit[0]} + {cal[1] - cal[0]}) | {b0['n_cal_windows']} | {fl} |")
    L += ["", "## Antelación (rodamientos que fallan): horas entre el primer evento de alarma y el final del ensayo", "",
          "Evento = ≥ 3 de 5 snapshots consecutivos con p < 0,05; refractario 6 h. 0 = ningún evento. Horas de reloj; "
          "entre paréntesis, horas de funcionamiento (sin paradas) y momento del primer evento como % de la duración "
          "del ensayo.", "",
          "| método | " + " | ".join(f"{TEST_ES[b['test']]} · rod. {b['bearing']} ({FAIL_ES[b['failed']]})"
                                    for b in failing) + " | con algún evento |", "|---|" + "---|" * (len(failing) + 1)]
    for m in CONFIG["methods"]:
        cells = []
        for b in failing:
            mm = b["methods"][m]
            cells.append(f"{_f(mm['lead_time_h'])} h ({_f(mm['lead_time_operating_h'])} h de funcionamiento; "
                         f"{_f(100 * mm['first_event_time_frac'], 0)} %)"
                         if mm["events_hours_before_end"] else "0 (sin evento)")
        L.append(f"| {NAMES[m]} | " + " | ".join(cells) + f" | {agg[m]['failing_detected']}/{agg[m]['n_failing']} |")
    L += ["", "Todos los eventos de los rodamientos que fallan (horas antes del final), para ver si el primero es "
          "aislado:", ""]
    for b in failing:
        for m in ("combo3", "rms", "kurtosis", "env_sk"):
            ev = b["methods"][m]["events_hours_before_end"]
            s = ", ".join(_f(h) for h in ev[:25]) + (f", … ({len(ev)} en total)" if len(ev) > 25 else "")
            L.append(f"- {TEST_ES[b['test']]} · rod. {b['bearing']} · {NAMES[m]}: {s or 'ninguno'}")
    L += ["", "## Falsas alarmas: eventos por hora en la fase [10 %, 50 %] de los rodamientos que NO fallan", "",
          "IC 95 % de Poisson exacto (Garwood). Exposición principal = horas de funcionamiento vigilado en esa fase "
          "(intervalos entre snapshots ≤ 30 min; las paradas no cuentan); secundaria = horas de reloj. Los snapshots "
          "duran 1 s cada ~10 min: no es vigilancia continua.", "",
          "| método | eventos / horas de funcionamiento | por 100 h [IC 95 %] | por 100 h de reloj [IC 95 %] | ensayo 1 | ensayo 2 | ensayo 3 |",
          "|---|---|---|---|---|---|---|"]
    for m in CONFIG["methods"]:
        fa = agg[m]["false_alarms"]
        bt = fa["by_test"]
        L.append(f"| {NAMES[m]} | {fa['k']} / {_f(fa['T_h'])} | {_f(fa['per_100h'], 2)} [{_f(fa['lo_100h'], 2)}; "
                 f"{_f(fa['hi_100h'], 2)}] | {_f(fa['per_100h_calendar']['rate'], 2)} [{_f(fa['per_100h_calendar']['lo'], 2)}; "
                 f"{_f(fa['per_100h_calendar']['hi'], 2)}] | " + " | ".join(
                     f"{bt[t]['k']}/{_f(bt[t]['T_h'], 0)} h" for t in ims.TESTS) + " |")
    L += ["", "### Validez descriptiva en esa fase (media por rodamiento, IC por bootstrap de los 8 rodamientos)", "",
          "| método | FPR por snapshot (α = 0,05) | FPR por ventana α = 0,01 | α = 0,05 | α = 0,10 |", "|---|---|---|---|---|"]
    for m in CONFIG["methods"]:
        fs_ = agg[m]["fpr_snapshot_healthy"]
        cells = [f"{_f(100 * fs_['mean'], 1)} % [{_f(100 * fs_['lo'], 1)}; {_f(100 * fs_['hi'], 1)}]"
                 + (" (límite inferior > α)" if fs_["violation_flag"] else "")]
        for a in CONFIG["alphas_validity"]:
            v = agg[m]["fpr_window_healthy"][str(a)]
            cells.append(f"{_f(100 * v['mean'], 1)} % [{_f(100 * v['lo'], 1)}; {_f(100 * v['hi'], 1)}]"
                         + (" (límite inferior > α)" if v["violation_flag"] else ""))
        L.append(f"| {NAMES[m]} | " + " | ".join(cells) + " |")
    L += ["", "### Por rodamiento (combinado de 3 detectores)", "",
          "| ensayo | rodamiento | falla | banda env-SK (Hz) | eventos en fase sana / horas | FPR snapshot fase sana | "
          "% snapshots con alarma en el último 10 % |", "|---|---|---|---|---|---|---|"]
    for b in pb:
        mm = b["methods"]["combo3"]
        L.append(f"| {TEST_ES[b['test']]} | {b['bearing']} | {FAIL_ES.get(b['failed'] or '', 'no')} | "
                 f"{b['band_env_sk_Hz'][0]:.0f}–{b['band_env_sk_Hz'][1]:.0f} | {mm['n_events_healthy_phase']} / "
                 f"{_f(b['healthy_exposure_h'])} | {_f(100 * mm['fpr_snapshot_healthy'], 1)} % | "
                 f"{_f(100 * mm['frac_alarm_snapshots_last_10pct'], 0)} % |")
    L += ["", f"Rodamientos que no fallan en el análisis de falsas alarmas: {len(healthy)}.", ""]
    sens = summary.get("sensitivity_3rd_full")
    if sens:
        a3 = audit["tests"][FULL3]
        L += [f"## Sensibilidad (declarada antes de evaluar): ensayo 3 con los {a3['n_files']} ficheros del archivo", "",
              f"El Readme describe {audit['tests']['3rd_test']['n_files']} ficheros hasta "
              f"{audit['tests']['3rd_test']['last']}; el archivo descargado trae {a3['n_files']} hasta {a3['last']} "
              "(los documentados son exactamente los primeros). Aquí se repite el ensayo 3 con todos los ficheros: "
              f"línea base = primer 10 % de los {a3['n_files']}, final del ensayo = último fichero. No sustituye al "
              "análisis principal.", "",
              "| método | antelación rod. 3 (pista exterior) | eventos en fase sana de los rod. 1, 2 y 4 / horas de funcionamiento |",
              "|---|---|---|"]
        b3 = next(b for b in sens["per_bearing"] if b["failed"])
        for m in CONFIG["methods"]:
            mm = b3["methods"][m]
            fa = sens["aggregate"][m]["false_alarms"]
            L.append(f"| {NAMES[m]} | " + (f"{_f(mm['lead_time_h'])} h ({_f(100 * mm['first_event_time_frac'], 0)} %)"
                                          if mm["events_hours_before_end"] else "0 (sin evento)")
                     + f" | {fa['k']} / {_f(fa['T_h'])} |")
        L.append("")
    L += [
          "## Figuras", "",
          "- `fig_timeline.png` — score y p-valor del combinado en el tiempo hasta el final del ensayo, para los 4 "
          "rodamientos que fallan, con los eventos de alarma y el final del ensayo.",
          "- `fig_lead_time.png` — antelación por método y rodamiento.", "",
          "## Qué NO demuestra este resultado", "",
          "- n = 3 ensayos del MISMO banco (nivel 1 de validación) y solo 4 rodamientos que fallan: la antelación es "
          "anecdótica por rodamiento, no una estimación con IC.",
          "- Los snapshots duran 1 s cada ~10 min (5 min al principio del ensayo 1): no es una vigilancia continua, y "
          "\"consecutivos\" significa consecutivos en la lista de ficheros aunque haya huecos de tiempo.",
          "- Hay dependencia temporal entre snapshots: el IC de Poisson de las falsas alarmas supone eventos "
          "independientes, y es optimista si se agrupan.",
          "- La garantía conformal es marginal, por ventana (y por snapshot con la mezcla por cuantiles), y solo bajo "
          "intercambiabilidad entre la calibración (primer 10 %) y lo que viene después. Un rodamiento que cambia "
          "lentamente sin fallar (rodaje, temperatura) rompe esa hipótesis: una falsa alarma puede ser un cambio real "
          "que no es un fallo.",
          "- \"Final del ensayo\" no es el momento exacto del fallo: el Readme solo dice que al final del ensayo "
          "había un defecto en esos rodamientos. La antelación mide cuánto antes del final del ensayo se avisa.",
          "- Los rodamientos \"que no fallan\" no se inspeccionaron uno a uno según el Readme: que no se cite un "
          "defecto no garantiza que estén perfectos.",
          "- Los scores no son probabilidades de fallo.", ""]
    return "\n".join(L)


def figures(summary: dict[str, Any], snaps: pd.DataFrame, out: Path) -> None:
    from rotorscope.viz import s5_lead_time_figure, s5_timeline_figure

    failing = [b for b in summary["per_bearing"] if b["failed"]]
    s5_timeline_figure(failing, snaps, CONFIG["alpha"], TEST_ES, FAIL_ES, out / "fig_timeline.png")
    s5_lead_time_figure(failing, NAMES, ["combo3", "rms", "kurtosis", "env_sk"], TEST_ES, FAIL_ES,
                        out / "fig_lead_time.png")


def run_final(root: Path, out: Path, commit: str, data_files: dict[str, Any]) -> dict[str, Any]:
    allf = ims.find_files(root)
    files = {t: ims.documented(allf[t], t) for t in ims.TESTS} | {FULL3: allf["3rd_test"]}
    audit: dict[str, Any] = {"tests": {}}
    for t in [*ims.TESTS, FULL3]:
        ts = [ims.timestamp(p.name) for p in files[t]]
        gaps = np.array([(b - a).total_seconds() / 60 for a, b in zip(ts[:-1], ts[1:], strict=True)])
        audit["tests"][t] = {"n_files": len(ts), "first": ts[0].isoformat(sep=" "), "last": ts[-1].isoformat(sep=" "),
                             "duration_h": (ts[-1] - ts[0]).total_seconds() / 3600,
                             "interval_min_median": float(np.median(gaps)), "interval_min_max": float(np.max(gaps))}
    runs_all = load_runs(root)  # ensayo 3 con todos sus ficheros; el rango documentado es su prefijo
    runs: list[BearingRun] = []
    for r in runs_all:
        n = ims.README_N_FILES[r.test]
        runs.append(BearingRun(r.test, r.bearing, r.times[:n], r.stats[:n]))
        if r.test == "3rd_test":
            runs.append(BearingRun(FULL3, r.bearing, r.times, r.stats))
    by_key = {(r.test, r.bearing): r for r in runs}
    results = []
    for r in runs:
        res = evaluate_bearing(r, ims.FAILED[r.test.replace("_full", "")].get(r.bearing), ims.FS)
        if res.n_cal < CONFIG["n_cal_min"] or p_min_snapshot("combo3", res.n_cal) >= CONFIG["alpha"]:
            raise SystemExit(f"{r.test}/B{r.bearing}: n_cal = {res.n_cal} (mínimo {CONFIG['n_cal_min']}; p_snap "
                             f"mínima del combinado {p_min_snapshot('combo3', res.n_cal):.3f}) (PROTOCOL §S5): para")
        results.append(res)
    summary = summarize([r for r in results if r.test != FULL3])
    summary["sensitivity_3rd_full"] = summarize([r for r in results if r.test == FULL3])
    out.mkdir(parents=True, exist_ok=True)
    (out / "git_hash.txt").write_text(commit + "\n")
    (out / "config.yaml").write_text(yaml.safe_dump({**CONFIG, "channel": ims.CHANNEL, "failed": ims.FAILED,
                                                     "fs": ims.FS, "rpm": ims.RPM}, allow_unicode=True))
    (out / "data_versions.json").write_text(json.dumps({"files": data_files, "audit": audit}, indent=1))
    (out / "metrics.json").write_text(json.dumps({"audit": audit, **summary}, indent=1, default=str), encoding="utf-8")
    per_window_table([r for r in results if r.test != FULL3]).to_parquet(out / "per_window.parquet", compression="zstd", index=False)
    snaps = per_snapshot_table(results, by_key)
    snaps.to_parquet(out / "per_snapshot.parquet", compression="zstd", index=False)
    figures(summary, snaps, out)
    (out / "report.md").write_text(report(summary, commit, audit), encoding="utf-8")
    return summary
