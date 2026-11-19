"""Anexo S4_v5: Paderborn con PROTOCOL_v5 (NO independiente; PROTOCOL.md §S4_v5).

Novedades de v5 evaluadas aquí: (a) variante leave-one-healthy-bearing-out (LOHO) de Paderborn-A; (b) exclusión de la
banda del inversor (16 kHz ± 1 kHz) en la elección de banda de envolvente (detección e identificación); (c) velocidad
medida (mediana y desviación típica del canal `speed`) en la identificación; (d) combinado de 3 detectores.
Solo `run_final` toca Paderborn (llamado desde bench.final). Reutiliza la evaluación y las métricas de S4.
"""

from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from rotorscope.bench import s4
from rotorscope.bench.persist import write_per_window
from rotorscope.dsp import Array, candidate_bands, envelope_spectrum, max_sk_band
from rotorscope.features import allowed_bands, raw_window_stats
from rotorscope.identify import is_clipped
from rotorscope.io import paderborn
from rotorscope.speed import SpeedEstimate
from rotorscope.viz import cond_es

CONFIG: dict[str, Any] = {
    "protocol": "PROTOCOL.md §S4_v5 (anexo, no independiente; configuración PROTOCOL_v5)",
    "seed": 20261118,
    "win_s": 0.1,
    "alpha_op": 0.05,
    "interference_bands": [[16000.0, 1000.0]],  # Lessmeier et al. 2016, §4.1: conmutación del inversor a 16 kHz
    "methods": ["combo3", "combo", "rms", "rotorscope", "env_sk"],
    "primary": "combo3",
    "per_window_methods": ["rms", "rotorscope", "env_sk"],  # los combinados se obtienen con su fórmula
    "loho_baseline_pos": [1, 3],  # posiciones (0..4) de los otros 5 sanos, ordenados por código
    "loho_calibration_pos": [0, 2, 4],
    "id_majority_folds": 4,  # medición dañada "en alarma" para la identificación si combo3 alarma en ≥ 4 de 6 pliegues
    "f_max_env": 1000.0,
}


def allowed() -> Array:
    return allowed_bands(paderborn.FS, [tuple(b) for b in CONFIG["interference_bands"]])


def process_measurement(path: str, with_envelope: bool) -> s4.Meas:
    """Estadísticos por ventana (detección, con la velocidad registrada como en S4), velocidad medida (f = mediana/60,
    σ = desviación típica/60) y espectro de envolvente en la banda de máxima SK entre las permitidas."""
    np.seterr(all="ignore")
    rec = paderborn.load(Path(path))
    f_reg = float(rec.meta["rpm"]) / 60.0  # type: ignore[arg-type]
    st = raw_window_stats(rec.signal, rec.fs, f_reg, CONFIG["win_s"])
    f_meas = float(rec.meta["rpm_registered"]) / 60.0  # type: ignore[arg-type]
    sigma = float(rec.meta["rpm_std"]) / 60.0  # type: ignore[arg-type]
    speed = SpeedEstimate(f_meas, sigma, float(rec.meta["rpm_nominal"]) / 60.0, 0, False)  # type: ignore[arg-type]
    env = None
    if with_envelope:
        band = max_sk_band(rec.signal, rec.fs, allowed=allowed())
        f, a = envelope_spectrum(rec.signal, rec.fs, band)
        sel = f <= CONFIG["f_max_env"]
        env = (f[sel], a[sel], band)
    meta = {k: v for k, v in rec.meta.items()}
    return s4.Meas(str(rec.meta["code"]), str(rec.meta["condition"]), int(rec.meta["measurement"]),  # type: ignore[call-overload]
                   st, meta, speed, env, is_clipped(rec.signal, 1e-4))


def load_all(root: Path, workers: int | None = None) -> dict[tuple[str, str, int], s4.Meas]:
    files = paderborn.find_files(root)
    keys = sorted(k for k in files if k not in paderborn.UNREADABLE)
    for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[var] = "1"
    workers = workers or max(1, min(6, (os.cpu_count() or 2) - 1))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {k: ex.submit(process_measurement, str(files[k]), k[0] not in paderborn.HEALTHY) for k in keys}
        return {k: f.result() for k, f in futs.items()}


def loho_split(held_out: str) -> tuple[list[str], list[str]]:
    """PROTOCOL_v5 a: los otros 5 sanos ordenados por código; posiciones 1 y 3 → línea base, 0, 2 y 4 → calibración."""
    others = sorted(h for h in paderborn.HEALTHY if h != held_out)
    return ([others[i] for i in CONFIG["loho_baseline_pos"]], [others[i] for i in CONFIG["loho_calibration_pos"]])


def scenario_loho(meas: dict[tuple[str, str, int], s4.Meas], methods: list[str], mask: Array | None
                  ) -> tuple[dict[str, dict[str, s4.ConfigResult]], dict[tuple[str, str, str], s4.ConfigResult]]:
    """Por condición y método, un ConfigResult que concatena los 6 pliegues: cada sano aparece una vez (su pliegue) y
    cada dañado 6 veces (sus métricas por rodamiento son la media de los 6 pliegues). También por pliegue."""
    damaged = s4.GROUPS["artificial"] + s4.GROUPS["real"]
    agg: dict[str, dict[str, s4.ConfigResult]] = {}
    folds: dict[tuple[str, str, str], s4.ConfigResult] = {}
    for c in s4.CONFIG["conditions"]:
        agg[c] = {}
        for m in methods:
            tot = s4.ConfigResult(m, 0, 0)
            for h in paderborn.HEALTHY:
                b, k = loho_split(h)
                r = s4.evaluate(m, s4._sel(meas, b, c), s4._sel(meas, k, c), s4._sel(meas, [h, *damaged], c), mask)
                folds[(c, m, h)] = r
                tot.n_cal_win = r.n_cal_win if tot.n_cal_win == 0 else min(tot.n_cal_win, r.n_cal_win)
                tot.n_cal_meas = r.n_cal_meas if tot.n_cal_meas == 0 else min(tot.n_cal_meas, r.n_cal_meas)
                tot.results += r.results
            agg[c][m] = tot
    return agg, folds


def fold_fpr(folds: dict[tuple[str, str, str], s4.ConfigResult], method: str) -> dict[str, dict[str, float]]:
    """FPR por medición (α = 0,05) del sano dejado fuera en cada pliegue."""
    out: dict[str, dict[str, float]] = {}
    for (c, m, h), r in folds.items():
        if m == method:
            out.setdefault(c, {})[h] = float(np.mean([x.p_meas < CONFIG["alpha_op"] for x in r.results
                                                      if x.code == h]))
    return out


def id_alarms(folds: dict[tuple[str, str, str], s4.ConfigResult]) -> dict[tuple[str, str, int], bool]:
    """Medición dañada en alarma si combo3 alarma en ≥ id_majority_folds de los 6 pliegues."""
    count: dict[tuple[str, str, int], int] = {}
    for (_c, m, _h), r in folds.items():
        if m != CONFIG["primary"]:
            continue
        for x in r.results:
            if x.code not in paderborn.HEALTHY:
                key = (x.code, x.cond, x.n)
                count[key] = count.get(key, 0) + int(x.p_meas < CONFIG["alpha_op"])
    return {k: v >= CONFIG["id_majority_folds"] for k, v in count.items()}


def _fold_frame(folds: dict[tuple[str, str, str], s4.ConfigResult]) -> pd.DataFrame:
    rows = []
    for (c, m, h), r in folds.items():
        for x in r.results:
            info = paderborn.bearing_info(x.code)
            rows.append({"section": "LOHO", "condition": c, "method": m, "held_out": h, "unit": x.code,
                         "damage": info["damage"], "component": info["component"], "measurement": x.n,
                         "p_meas": x.p_meas, "s_meas": x.s_meas, "frac_win_p_below_0.05": float(np.mean(x.p_win < 0.05))})
    return pd.DataFrame(rows)


def _window_frame(folds: dict[tuple[str, str, str], s4.ConfigResult]) -> pd.DataFrame:
    parts = []
    for (c, m, h), r in folds.items():
        if m not in CONFIG["per_window_methods"]:
            continue
        for x in r.results:
            nw = len(x.p_win)
            parts.append(pd.DataFrame({"section": "LOHO", "scenario": c, "held_out": h, "method": m, "unit": x.code,
                                       "label": f"{x.cond}#{x.n:02d}", "window": np.arange(nw, dtype=np.int32),
                                       "p": x.p_win, "score": x.s_win}))
    return pd.concat(parts, ignore_index=True)


def report(res: dict[str, Any], commit: str) -> str:
    p = CONFIG["primary"]
    L = ["# Rotorscope · Anexo S4_v5 — Paderborn con PROTOCOL_v5 (**NO independiente**)", "",
         f"Protocolo: `PROTOCOL.md` §S4_v5 (configuración PROTOCOL_v5), commit `{commit}`. **No es una prueba "
         "independiente**: las reglas de v5 se motivaron al ver los resultados de S4 en estos mismos datos. "
         "Configuración: combinado de 3 detectores (RMS + Mahalanobis + envolvente SK), exclusión de 16 kHz ± 1 kHz en "
         "la banda de envolvente, velocidad medida en la identificación y variante leave-one-healthy-out (LOHO) de "
         "Paderborn-A: en cada pliegue, 1 sano de test, 2 de línea base y 3 de calibración (60 mediciones). Sigue "
         "siendo **modo entre máquinas**.", "",
         "## LOHO (escenario A con un sano dejado fuera; 6 pliegues por condición)", ""]
    for c in s4.CONFIG["conditions"]:
        L += s4.detection_table(res["loho"][c], f"{c} ({cond_es(c)})")
        fp = res["loho_fold_fpr"][c]
        L += ["FPR por medición del combinado en cada sano dejado fuera: "
              + ", ".join(f"{h} {v:.2f}" for h, v in fp.items()), ""]
    L += ["## C con la configuración v5 (mismo rodamiento: validez por ventana)", "",
          "| condición | método | FPR por ventana α=0,05 en sanos | violación |", "|---|---|---|---|"]
    for c, by_m in res["C"].items():
        for m, mm in by_m.items():
            v = mm["healthy"]["validity"]["0.05"]
            L.append(f"| {c} | {s4.NAMES[m]} | {s4._ci(v) if v['attainable'] else 'no alcanzable'} | "
                     f"{'**sí**' if v['violation'] else 'no'} |")
    L += ["", "## Identificación (velocidad medida, banda sin 16 kHz, regla C1 física 'any', z_min 25, m_min 5)", "",
          f"Medición dañada en alarma si el combinado alarma en ≥ {CONFIG['id_majority_folds']} de los 6 pliegues LOHO.",
          "", "| condición | grupo | n rodamientos | cobertura | precisión condicionada | abstenciones por motivo |",
          "|---|---|---|---|---|---|"]
    for c, groups in res["identification"]["physical"]["by_condition"].items():
        for g, sm in groups.items():
            reasons = {k: v for k, v in sm["abstentions_by_reason"].items() if v}
            L.append(f"| {c} | {g} | {sm['n_units']} | {s4._ci(sm['coverage'], 'point')} | {s4._ci(sm['precision'], 'point')} | "
                     f"{json.dumps(reasons, ensure_ascii=False)} |")
    L += ["", "## ¿Cambia la conclusión de que el modo entre máquinas no es recomendable?", "",
          res["interpretation"], "",
          f"Detalle por medición y pliegue: `per_measurement.parquet`; por ventana (detectores base): "
          f"`per_window.parquet`; identificación: `identification_rows.parquet`. Primario: {s4.NAMES[p]}.", ""]
    return "\n".join(L)


def interpretation(res: dict[str, Any]) -> str:
    """Regla fijada en §S4_v5 antes de evaluar: la conclusión solo cambiaría si, en las 4 condiciones, el combinado no
    muestra violación del FPR por medición ni de la validez por ventana (α = 0,05) y detecta ≥ 0,50 del daño real."""
    p = CONFIG["primary"]
    ok = []
    for c in s4.CONFIG["conditions"]:
        mm = res["loho"][c]["methods"][p]
        mf, v = mm["measurement_fpr"], mm["validity"]["0.05"]
        ok.append(mf["attainable"] and not mf["violation"] and not v["violation"]
                  and mm["detection"]["real"]["mean"] >= 0.5)
    if all(ok):
        return ("Se cumplen las condiciones fijadas en §S4_v5 en las 4 condiciones. Como el anexo no es independiente, "
                "esto **no** convierte el modo entre máquinas en recomendable: solo justifica una prueba independiente "
                "de la variante LOHO.")
    return (f"No se cumplen las condiciones fijadas en §S4_v5 ({sum(ok)} de 4 condiciones las cumplen): **la "
            "conclusión no cambia**; el modo entre máquinas sigue siendo experimental y no recomendado.")


def write_report(out: Path) -> None:
    """Solo presentación: rehace report.md desde metrics.json y git_hash.txt, sin evaluar nada; comprueba que
    metrics.json no cambia (la primera ejecución guardó las métricas y falló al escribir el informe)."""
    import hashlib

    mpath = out / "metrics.json"
    before = hashlib.sha256(mpath.read_bytes()).hexdigest()
    res = json.loads(mpath.read_text(encoding="utf-8"))
    commit = (out / "git_hash.txt").read_text().strip()
    (out / "report.md").write_text(report(res, commit), encoding="utf-8")
    if hashlib.sha256(mpath.read_bytes()).hexdigest() != before:
        raise SystemExit("metrics.json cambió: no debería")


def run_final(meas: dict[tuple[str, str, int], s4.Meas], out: Path, commit: str, audit: dict[str, Any]) -> str:
    mask = allowed()
    methods = CONFIG["methods"]
    loho_raw, folds = scenario_loho(meas, methods, mask)
    C_raw = s4.scenario_C(meas, methods, mask)
    res: dict[str, Any] = {
        "loho": {c: {"methods": {m: s4.config_metrics(r) for m, r in by_m.items()},
                     "paired": {m: s4.paired(by_m[CONFIG["primary"]], r) for m, r in by_m.items()
                                if m != CONFIG["primary"]}} for c, by_m in loho_raw.items()},
        "loho_fold_fpr": fold_fpr(folds, CONFIG["primary"]),
        "C": {c: {m: s4.scenario_C_metrics(r) for m, r in by_m.items()} for c, by_m in C_raw.items()},
        "allowed_bands": [list(b) for b, ok in zip(candidate_bands(paderborn.FS), mask, strict=True) if ok],
    }
    res["identification"] = s4.identification(meas, id_alarms(folds))
    res["interpretation"] = interpretation(res)
    out.mkdir(parents=True, exist_ok=True)
    (out / "git_hash.txt").write_text(commit + "\n")
    (out / "config.yaml").write_text(yaml.safe_dump({**CONFIG, "s4_config": s4.CONFIG}, allow_unicode=True),
                                     encoding="utf-8")
    (out / "data_versions.json").write_text(json.dumps(audit, indent=1, ensure_ascii=False, default=float),
                                            encoding="utf-8")
    write_per_window(s4._cat(_window_frame(folds)), out / "per_window.parquet")
    s4._cat(_fold_frame(folds)).to_parquet(out / "per_measurement.parquet", compression="zstd", index=False)
    id_rows = [{"rule": rule, **{k: (json.dumps(v) if isinstance(v, dict | list) else v) for k, v in r.items()}}
               for rule, rr in res["identification"].items() for r in rr.pop("rows")]
    s4._cat(pd.DataFrame(id_rows)).to_parquet(out / "identification_rows.parquet", compression="zstd", index=False)
    (out / "metrics.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    (out / "report.md").write_text(report(res, commit), encoding="utf-8")
    return str(res["interpretation"])
