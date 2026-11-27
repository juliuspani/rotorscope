"""S7: velocidad de giro estimada a partir de la nominal y su impacto en la identificación (PROTOCOL.md §S7).

Solo `run_final` toca los datos (llamado desde bench.final). Por grabación: velocidad estimada con el estimador de un
pico en ±5 % de la velocidad NOMINAL (PROTOCOL_v6 a) frente a la conocida; y, en las grabaciones con defecto,
identificación con la velocidad conocida ("real") frente a la estimada ("estimated", con la regla rpm_uncertain;
"estimated_no_rule", sin ella).
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from rotorscope.dsp import Array, envelope_spectrum, max_sk_band
from rotorscope.features import allowed_bands
from rotorscope.identify import ABSTAIN, REASONS, Policy, identify, is_clipped
from rotorscope.io import Recording, cwru, ottawa, paderborn
from rotorscope.physics import BearingGeometry, evidence, rpm_uncertain
from rotorscope.speed import estimate_shaft_frequency
from rotorscope.stats import bootstrap_units

CONFIG: dict[str, Any] = {
    "protocol": "PROTOCOL.md §S7",
    "seed": 20261118,
    "rel_window": 0.05,  # búsqueda de f̂ en ±5 % de la velocidad nominal
    "seg_s": 1.0,
    "speed_boot": 200,
    "large_rel": 0.01,  # error grande: |f̂ − f| > 1 % de f (otro pico dentro de la ventana)
    "nominal_rpm": {"CWRU": "documentación de CWRU por carga (1797/1772/1750/1730)", "Ottawa": 1750.0,
                    "Paderborn": "la de cada condición (N15 = 1500, N09 = 900)"},
    "z_min": 25.0,
    "m_min": 5.0,
    "tol": 0.02,
    "shaft_k_max": 10,
    "f_max_env": 1000.0,
    "clip_fraction": 1e-4,
    "paderborn_interference": [[16000.0, 1000.0]],
    "ottawa_main_excluded": [11, 12, 13, 14, 15],  # carga confundida con el fallo (S2/S3)
    "n_boot": 2000,
    "arms": ["real", "estimated", "estimated_no_rule"],
}
SOURCES = ("CWRU", "Ottawa", "Paderborn")


def _speed_row(source: str, unit: str, rec_id: str, x: Array, fs: float, f_true: float, f_nom: float
               ) -> tuple[dict[str, Any], Any]:
    c = CONFIG
    e = estimate_shaft_frequency(x, fs, f_nom, c["rel_window"], c["seg_s"], c["speed_boot"], c["seed"])
    err = abs(e.f_hat - f_true)
    row = {"source": source, "unit": unit, "id": rec_id, "f_true": f_true, "f_nominal": f_nom, "f_hat": e.f_hat,
           "sigma_f": e.sigma_f, "abs_err": err, "rel_err": err / f_true, "large": bool(err > c["large_rel"] * f_true),
           "within_3sigma": bool(err <= 3 * e.sigma_f), "at_edge": e.at_edge, "n_segments": e.n_segments,
           "nominal_off_rel": f_nom / f_true - 1.0}
    return row, e


def _id_rows(source: str, unit: str, rec_id: str, x: Array, fs: float, truth: str,
             geoms: dict[str, BearingGeometry], f_true: float, sigma_true: float, est: Any,
             mask: Array | None) -> list[dict[str, Any]]:
    c = CONFIG
    band = max_sk_band(x, fs, allowed=mask)
    f, a = envelope_spectrum(x, fs, band)
    sel = f <= c["f_max_env"]
    f, a = f[sel], a[sel]
    df_bin = float(f[1] - f[0])
    clipped = is_clipped(x, c["clip_fraction"])
    policy = Policy(c["z_min"], c["m_min"], c["clip_fraction"], overlap_rule="any")
    rows = []
    for arm in c["arms"]:
        fsh, sig = (f_true, sigma_true) if arm == "real" else (est.f_hat, est.sigma_f)
        ev = {n: evidence(a, f, fsh, g, c["tol"], c["shaft_k_max"], sig) for n, g in geoms.items()}
        unc = arm != "estimated_no_rule" and ((arm == "estimated" and est.at_edge)
                                              or any(rpm_uncertain(g, fsh, sig, df_bin, c["shaft_k_max"])
                                                     for g in geoms.values()))
        d = identify(ev, geoms, policy, alarm=True, rpm=fsh * 60.0, fs=fs, clipped=clipped, rpm_uncertain=unc)
        rows.append({"source": source, "unit": unit, "id": rec_id, "arm": arm, "truth": truth, "pred": d.defect,
                     "reasons": list(dict.fromkeys(d.reasons)), "f_used": fsh, "sigma_used": sig,
                     "band": [round(b) for b in band]})
    return rows


def process(source: str, path: str, extra: tuple[str, int]) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    """Una grabación: fila de velocidad (si la velocidad es conocida) y filas de identificación (si tiene defecto)."""
    np.seterr(all="ignore")
    rec: Recording
    if source == "CWRU":
        cls, hp = extra
        rec = cwru.load(Path(path), cls, hp)
        known = rec.meta["rpm_source"] == "file"
        f_true = float(rec.meta["rpm"]) / 60.0  # type: ignore[arg-type]
        f_nom = cwru.NOMINAL_RPM[hp] / 60.0
        unit, rid = str(rec.meta["bearing_id"]), str(rec.meta["file"])
        truth = str(rec.meta["fault_type"])
        geoms = {"cwru": cwru.GEOMETRY}
        sigma_true, mask = 0.0, None
        with_id = rec.meta["state"] == "fault"
    elif source == "Ottawa":
        rec = ottawa.load(Path(path))
        known = rec.meta["rpm_source"] == "speed_channel"
        f_true = float(rec.meta["rpm"]) / 60.0  # type: ignore[arg-type]
        f_nom = ottawa.NOMINAL_RPM / 60.0
        unit, rid = str(rec.meta["bearing_id"]), str(rec.meta["file"])
        truth = str(rec.meta["fault_type"])
        geoms = dict(ottawa.GEOMETRIES)
        sigma_true, mask = 0.0, None
        with_id = (rec.meta["state"] != "healthy" and int(rec.meta["bearing"]) not in CONFIG["ottawa_main_excluded"])  # type: ignore[call-overload]
    else:
        rec = paderborn.load(Path(path))
        known = rec.meta["rpm_source"] == "speed_channel"
        f_true = float(rec.meta["rpm_registered"]) / 60.0  # type: ignore[arg-type]
        f_nom = float(rec.meta["rpm_nominal"]) / 60.0  # type: ignore[arg-type]
        code = str(rec.meta["code"])
        unit, rid = code, f"{code}/{rec.meta['condition']}/{rec.meta['measurement']}"
        truth = str(rec.meta["component"])
        geoms = {"6203": paderborn.geometry(code)}
        sigma_true = float(rec.meta["rpm_std"]) / 60.0  # type: ignore[arg-type]
        mask = allowed_bands(paderborn.FS, [tuple(b) for b in CONFIG["paderborn_interference"]])
        with_id = code not in paderborn.HEALTHY and truth != "multiple"
    if not known:  # el error solo se mide donde la velocidad es conocida
        return None, []
    row, est = _speed_row(source, unit, rid, rec.signal, rec.fs, f_true, f_nom)
    ids = (_id_rows(source, unit, rid, rec.signal, rec.fs, truth, geoms, f_true, sigma_true, est, mask)
           if with_id else [])
    return row, ids


def jobs(root: Path) -> list[tuple[str, str, tuple[str, int]]]:
    out: list[tuple[str, str, tuple[str, int]]] = []
    for cls, nums in cwru.FILES.items():
        for hp, n in enumerate(nums):
            out.append(("CWRU", str(root / "cwru" / f"{n}.mat"), (cls, hp)))
    for _, p in sorted(ottawa.find_files(root / "ottawa").items()):
        out.append(("Ottawa", str(p), ("", 0)))
    files = paderborn.find_files(root / "paderborn")
    for k in sorted(files):
        if k not in paderborn.UNREADABLE:
            out.append(("Paderborn", str(files[k]), ("", 0)))
    return out


def run_all(items: list[tuple[str, str, tuple[str, int]]], workers: int | None = None
            ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[var] = "1"
    workers = workers or max(1, min(6, (os.cpu_count() or 2) - 1))
    speed: list[dict[str, Any]] = []
    ids: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for row, rr in ex.map(process, *zip(*items, strict=True), chunksize=4):
            if row is not None:
                speed.append(row)
            ids += rr
    return speed, ids


# ----------------------------------------------------------------------------------------------- resumen
def _units(rows: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    by: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by.setdefault(r["unit"], []).append(r)
    return list(by.values())


def _boot(units: list[list[dict[str, Any]]], fn: Callable[[list[dict[str, Any]]], float]) -> dict[str, float]:
    def stat(us: Sequence[object]) -> float:
        return fn([r for u in us for r in u])  # type: ignore[attr-defined]

    point, lo, hi = bootstrap_units(units, stat, CONFIG["n_boot"], CONFIG["seed"])
    return {"point": point, "lo": lo, "hi": hi, "n_units": len(units)}


def _unit_mean(rows: list[dict[str, Any]], key: str) -> float:
    """Media por unidad y luego entre unidades (cada unidad pesa lo mismo)."""
    return float(np.mean([np.mean([r[key] for r in u]) for u in _units(rows)]))


def speed_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    us = _units(rows)
    err = np.array([r["abs_err"] for r in rows])
    return {"n_recordings": len(rows), "n_units": len(us),
            "abs_err_hz": {"median": float(np.median(err)), "p90": float(np.quantile(err, 0.9)),
                           "max": float(err.max())},
            "median_abs_err_hz": _boot(us, lambda rs: float(np.median([r["abs_err"] for r in rs]))),
            "rel_err_median": float(np.median([r["rel_err"] for r in rows])),
            "large_rate": _boot(us, lambda rs: _unit_mean(rs, "large")),
            "n_large": int(sum(r["large"] for r in rows)),
            "nominal_off_rel": {"min": float(min(r["nominal_off_rel"] for r in rows)),
                                "max": float(max(r["nominal_off_rel"] for r in rows))},
            "within_3sigma": _boot(us, lambda rs: _unit_mean(rs, "within_3sigma")),
            "sigma_f_median": float(np.nanmedian([r["sigma_f"] for r in rows])),
            "n_at_edge": int(sum(r["at_edge"] for r in rows))}


def _cov(rs: list[dict[str, Any]]) -> float:
    return float(np.mean([r["pred"] != ABSTAIN for r in rs])) if rs else float("nan")


def _prec(rs: list[dict[str, Any]]) -> float:
    cov = [r for r in rs if r["pred"] != ABSTAIN]
    return float(np.mean([r["pred"] == r["truth"] for r in cov])) if cov else float("nan")


def id_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for arm in CONFIG["arms"]:
        rs = [r for r in rows if r["arm"] == arm]
        us = _units(rs)
        out[arm] = {"n_recordings": len(rs), "n_units": len(us), "coverage": _boot(us, _cov),
                    "precision": _boot(us, _prec),
                    "abstentions_by_reason": {k: sum(k in r["reasons"] for r in rs) for k in REASONS}}
    paired = [[r for r in u if r["arm"] in ("real", "estimated")] for u in _units(rows)]

    def diff(fn: Callable[[list[dict[str, Any]]], float]) -> Callable[[list[dict[str, Any]]], float]:
        return lambda rs: (fn([r for r in rs if r["arm"] == "estimated"]) - fn([r for r in rs if r["arm"] == "real"]))

    out["estimated_minus_real"] = {"coverage": _boot(paired, diff(_cov)), "precision": _boot(paired, diff(_prec))}
    return out


def summarize(speed: list[dict[str, Any]], ids: list[dict[str, Any]]) -> dict[str, Any]:
    return {"speed": {s: speed_summary([r for r in speed if r["source"] == s]) for s in SOURCES
                      if any(r["source"] == s for r in speed)},
            "identification": {s: id_summary([r for r in ids if r["source"] == s]) for s in SOURCES
                               if any(r["source"] == s for r in ids)}}


# ----------------------------------------------------------------------------------------------- informe
def _num(x: float, nd: int = 2) -> str:
    return "—" if x is None or not np.isfinite(x) else f"{x:.{nd}f}".replace(".", ",")


def _ci(d: dict[str, float], nd: int = 2) -> str:
    return f"{_num(d['point'], nd)} [{_num(d['lo'], nd)}; {_num(d['hi'], nd)}]"


ARM_ES = {"real": "velocidad conocida", "estimated": "velocidad estimada (con rpm_uncertain)",
          "estimated_no_rule": "velocidad estimada, sin la regla rpm_uncertain"}
TRUTH_ES = {"CWRU": "registrada en el fichero (desarrollo)", "Ottawa": "registrada en el fichero",
            "Paderborn": "canal de velocidad medido (mediana)"}


def report(res: dict[str, Any], commit: str) -> str:
    L = ["# Rotorscope · S7 — Velocidad de giro estimada a partir de la nominal", "",
         f"Protocolo: `PROTOCOL.md` §S7 (PROTOCOL_v6 a), commit `{commit}`. Estimador de un pico de PROTOCOL_v4: máximo "
         "del espectro de potencia medio en ±5 % de la velocidad NOMINAL (CWRU: la de su documentación por carga; "
         "Ottawa: 1750 rpm; Paderborn: la de cada condición), con interpolación parabólica; σ_f por bootstrap de "
         "segmentos de 1 s. El error se mide SOLO donde la velocidad es conocida. IC 95 % por bootstrap de unidades "
         f"(CWRU: grabación; Ottawa y Paderborn: rodamiento; {CONFIG['n_boot']} réplicas, semilla {CONFIG['seed']}). "
         "Error grande = |f̂ − f| > 1 % de f. **Descriptivo, sin regla GO/NO-GO.**", "",
         "## Error de la velocidad estimada, por fuente", "",
         "| fuente (velocidad de referencia) | grabaciones / unidades | desvío de la nominal frente a la real | error absoluto mediano, Hz [IC] | p90 / máx., Hz | errores grandes (> 1 %): n · media por unidad [IC] | |error| ≤ 3σ_f [IC] | σ_f mediana, Hz | máximo en el borde |",
         "|---|---|---|---|---|---|---|---|---|"]
    for s, v in res["speed"].items():
        ab, off = v["abs_err_hz"], v["nominal_off_rel"]
        L.append(f"| {s} ({TRUTH_ES[s]}) | {v['n_recordings']} / {v['n_units']} | {_num(100 * off['min'], 1)} % a "
                 f"{_num(100 * off['max'], 1)} % | {_ci(v['median_abs_err_hz'], 3)} | {_num(ab['p90'], 3)} / "
                 f"{_num(ab['max'], 2)} | {v['n_large']} · {_ci(v['large_rate'])} | {_ci(v['within_3sigma'])} | "
                 f"{_num(v['sigma_f_median'], 3)} | {v['n_at_edge']} |")
    L += ["", "## Identificación con velocidad conocida frente a estimada", "",
          "Grabaciones con defecto, con la alarma supuesta (para aislar el efecto de la velocidad). Política del Paso 4 "
          "(regla C1 física 'any', z_min 25, m_min 5) más la regla rpm_uncertain (también en el brazo 'conocida', con "
          "su σ_f; el máximo en el borde solo existe en el estimado).", "",
          "| fuente | brazo | grabaciones / unidades | cobertura [IC] | precisión condicionada [IC] | abstenciones por motivo |",
          "|---|---|---|---|---|---|"]
    for s, v in res["identification"].items():
        for arm in CONFIG["arms"]:
            a = v[arm]
            reasons = {k: n for k, n in a["abstentions_by_reason"].items() if n}
            L.append(f"| {s} | {ARM_ES[arm]} | {a['n_recordings']} / {a['n_units']} | {_ci(a['coverage'])} | "
                     f"{_ci(a['precision'])} | {json.dumps(reasons, ensure_ascii=False)} |")
        d = v["estimated_minus_real"]
        L.append(f"| {s} | diferencia pareada (estimada − conocida) | | {_ci(d['coverage'])} | {_ci(d['precision'])} | |")
    L += ["", "## Límites", "",
          "- Ottawa: la velocidad de referencia es la registrada en el fichero; en S4 se vio que en algunos rodamientos "
          "difiere de la que muestra el espectro (hasta 0,68 Hz), así que parte del 'error' puede ser de la referencia.",
          "- CWRU es el conjunto de desarrollo (con él se fijaron z_min y m_min); su identificación no es independiente.",
          "- Paderborn: 4 s por medición → solo 4 segmentos para el bootstrap de σ_f.",
          "- Con la velocidad conocida en CWRU y Ottawa se usa σ_f = 0 (no hay medida de su fluctuación).",
          "- La identificación supone alarma en todas las grabaciones con defecto: no mide la detección.", "",
          "Por grabación: `speed_rows.parquet` e `identification_rows.parquet`; por unidad: `per_unit.parquet`.", ""]
    return "\n".join(L)


def per_unit(speed: list[dict[str, Any]], ids: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for u in _units(speed):
        r0 = u[0]
        idu = [r for r in ids if r["unit"] == r0["unit"] and r["source"] == r0["source"]]
        rec = {"source": r0["source"], "unit": r0["unit"], "n_recordings": len(u),
               "median_abs_err_hz": float(np.median([r["abs_err"] for r in u])),
               "large_rate": float(np.mean([r["large"] for r in u])),
               "median_sigma_f": float(np.nanmedian([r["sigma_f"] for r in u]))}
        for arm in CONFIG["arms"]:
            ra = [r for r in idu if r["arm"] == arm]
            rec[f"coverage_{arm}"] = _cov(ra)
            rec[f"precision_{arm}"] = _prec(ra)
        rows.append(rec)
    return pd.DataFrame(rows)


def figure(speed: list[dict[str, Any]], out: Path) -> None:
    """Error relativo de la velocidad estimada por banco: caja (mediana y cuartiles) con los atípicos en puntos
    pequeños y transparentes (Paderborn tiene 2559 grabaciones: una nube de puntos no se leería)."""
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    from rotorscope import sheet
    from rotorscope.viz import GREY, INK, _save

    fig, ax = plt.subplots(figsize=(8, 4.6))
    data = [np.array([max(r["rel_err"], 1e-5) for r in speed if r["source"] == s]) * 100 for s in SOURCES]
    keep = [i for i, d in enumerate(data) if len(d)]
    ax.boxplot([data[i] for i in keep], positions=keep, widths=0.45, whis=1.5,
               medianprops={"color": INK, "lw": 2}, boxprops={"color": GREY}, whiskerprops={"color": GREY},
               capprops={"color": GREY},
               flierprops={"marker": "o", "ms": 2, "mfc": GREY, "mec": "none", "alpha": 0.35})
    ax.plot([], [], color=INK, lw=2, label="Mediana (caja: 50 % central; puntos: atípicos)")
    ax.axhline(CONFIG["large_rel"] * 100, color=INK, ls="--", lw=1.2, label="Error grande (1 %)")
    ax.set_yscale("log")
    sheet.data_axes(ax)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _p=None: f"{v:g}".replace(".", ",") + " %"))
    ax.set_xticks(range(len(SOURCES)), [f"{s} (n = {len(data[i])})\n({TRUTH_ES[s]})" for i, s in enumerate(SOURCES)],
                  fontsize=9, fontfamily=sheet.ISO)  # nombres, no números: rotulación técnica (más estrecha)
    ax.set_ylabel("Error de la velocidad estimada\n(|f_est − f_real| / f_real, %)")
    ax.set_xlabel("Banco (velocidad de referencia)")
    ax.set_title("¿Acierta la velocidad estimada a partir de la nominal?\nBúsqueda en ±5 % de la velocidad de placa "
                 "· por encima de la línea discontinua = error grande", fontsize=10, pad=30)
    sheet.legend_line(ax, 2, 8.5)
    _save(fig, out)


def replot(out: Path) -> None:
    """Solo presentación: rehace la figura desde speed_rows.parquet sin evaluar; comprueba que metrics.json y
    report.md no cambian."""
    import hashlib

    def digest(f: str) -> str:
        return hashlib.sha256((out / f).read_bytes()).hexdigest()

    before = (digest("metrics.json"), digest("report.md"))
    figure(pd.read_parquet(out / "speed_rows.parquet").to_dict("records"), out / "fig_speed_error.png")
    if (digest("metrics.json"), digest("report.md")) != before:
        raise SystemExit("metrics.json o report.md cambiaron: no debería")


def run_final(speed: list[dict[str, Any]], ids: list[dict[str, Any]], out: Path, commit: str,
              audit: dict[str, Any]) -> dict[str, Any]:
    res = summarize(speed, ids)
    out.mkdir(parents=True, exist_ok=True)
    (out / "git_hash.txt").write_text(commit + "\n")
    (out / "config.yaml").write_text(yaml.safe_dump(CONFIG, allow_unicode=True), encoding="utf-8")
    (out / "data_versions.json").write_text(json.dumps(audit, indent=1, ensure_ascii=False), encoding="utf-8")
    pd.DataFrame(speed).to_parquet(out / "speed_rows.parquet", compression="zstd", index=False)
    pd.DataFrame([{**r, "reasons": json.dumps(r["reasons"]), "band": json.dumps(r["band"])} for r in ids]
                 ).to_parquet(out / "identification_rows.parquet", compression="zstd", index=False)
    per_unit(speed, ids).to_parquet(out / "per_unit.parquet", compression="zstd", index=False)
    (out / "metrics.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    figure(speed, out / "fig_speed_error.png")
    (out / "report.md").write_text(report(res, commit), encoding="utf-8")
    return res
