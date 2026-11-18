"""Banco de DESARROLLO en CWRU (nunca toca Ottawa). Uso: uv run python -m rotorscope.bench.dev [--step s2] [--replot]"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.table import Table

from rotorscope.bench.evaluate import CONFIG, make_unit, run_all
from rotorscope.io import cwru
from rotorscope.viz import envelope_spectrum_figure

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results" / "dev"


def main_s2() -> None:
    """Calibración de z_min y m_min de la identificación (S2) SOLO con CWRU → results/dev/s2_calibration.json."""
    from rotorscope.bench.s2 import calibrate_cwru

    res = calibrate_cwru(ROOT / "data" / "cwru")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "s2_calibration.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    c = res["chosen"]
    print(f"[S2 dev] {res['rule']}: z_min = {c['z_min']}, m_min = {c['m_min']} → cobertura {c['coverage']:.3f}, "
          f"precisión {c['precision']:.3f} (n = {res['n_recordings']} grabaciones CWRU)")


def main_s3() -> None:
    """S3 en CWRU (desarrollo): entrena el source-only, recalibra z_min/m_min con la regla C1 y comprueba que la
    detección de S3 funciona (en CWRU el XGBoost se evalúa sobre sus propios datos: solo es una prueba de código)."""
    from rotorscope.bench import s3
    from rotorscope.bench.s2 import calibrate_cwru

    model, info = s3.train_source(ROOT / "data" / "cwru")
    cal = {rule: calibrate_cwru(ROOT / "data" / "cwru", s3.CONFIG["shaft_k_max"], rule) for rule in ("any", "exclude")}
    for rule, c in cal.items():
        ch = c["chosen"]
        print(f"[S3 dev] C1 '{rule}': z_min = {ch['z_min']}, m_min = {ch['m_min']} → cobertura {ch['coverage']:.3f}, "
              f"precisión {ch['precision']:.3f}")
    recs = cwru.load_all(ROOT / "data" / "cwru")
    units = []
    for hp in range(4):
        h = next(r for r in recs if r.meta["load_hp"] == hp and r.meta["state"] == "healthy")
        if len(h.signal) < 10 * h.fs:
            continue
        tests = {"developing": next(r for r in recs if r.meta["bearing_id"] == f"cwru-OR007-{hp}hp"),
                 "faulty": next(r for r in recs if r.meta["bearing_id"] == f"cwru-OR021-{hp}hp")}
        units.append(make_unit(f"cwru-{hp}hp", "cwru", h, tests, source_model=model))
    det = s3.detection(units, s3.CONFIG["methods"])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "s3_calibration.json").write_text(json.dumps(
        {"source_only": info, "c1": {r: {k: v for k, v in c.items() if k != "grid"} for r, c in cal.items()}},
        indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    (OUT / "s3_dev.json").write_text(json.dumps(s3._strip(det), indent=1, ensure_ascii=False, default=float),
                                     encoding="utf-8")
    for scen in ("I", "II"):
        for m, mm in det[scen]["methods"].items():
            print(f"[S3 dev] {scen} {m}: AUROC fallo {mm['auroc_faulty']['mean']:.3f}, severidad "
                  f"{mm['severity']['k']}/{mm['severity']['n']}")
    print(f"[S3 dev] source-only: {info['class_counts']}, exactitud de entrenamiento {info['train_accuracy']:.3f}")


def main_s4() -> None:
    """S4 en CWRU (desarrollo): valida el estimador de f_eje y recalibra z_min/m_min con la regla C1 revisada
    (tolerancia física, principal) y con el 2 % fijo (transparencia), ambas con f_eje estimada y regla "any"."""
    from rotorscope.bench import s4
    from rotorscope.bench.s2 import calibrate_cwru

    recs = cwru.load_all(ROOT / "data" / "cwru")
    rows = s4.speed_rows(recs)
    sv = {**s4.speed_summary(rows), "rows": rows}
    a, r = sv["abs_err_hz"], sv["rel_err"]
    print(f"[S4 dev] f̂ en CWRU (n = {sv['n']}): error abs. mediana {a['median']:.4f} Hz, p90 {a['p90']:.4f}, máx "
          f"{a['max']:.4f} (relativo: mediana {100 * r['median']:.3f} %, máx {100 * r['max']:.3f} %); σ_f mediana "
          f"{sv['sigma_f_median']:.4f} Hz; |error| ≤ 3σ_f en {100 * sv['frac_within_3sigma']:.0f} %; "
          f"máximo en el borde: {sv['n_at_edge']}")
    k = s4.CONFIG["shaft_k_max"]
    cal = {"physical": calibrate_cwru(ROOT / "data" / "cwru", k, "any", estimated_speed=True,
                                      seed=s4.CONFIG["seed"])}
    cal["fixed2pct"] = calibrate_cwru(ROOT / "data" / "cwru", k, "any", estimated_speed=True, seed=s4.CONFIG["seed"],
                                      physical=False)
    for rule, c in cal.items():
        ch = c["chosen"]
        print(f"[S4 dev] C1 '{rule}': z_min = {ch['z_min']}, m_min = {ch['m_min']} → cobertura {ch['coverage']:.3f}, "
              f"precisión {ch['precision']:.3f} ({c['rule']})")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "s4_calibration.json").write_text(json.dumps(
        {"speed_validation_cwru": sv,
         "c1": {r: {k2: v for k2, v in c.items() if k2 != "grid"} for r, c in cal.items()}},
        indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(f"→ {OUT / 's4_calibration.json'}")


def dev_figure(recs: list[Any]) -> None:
    or021 = next(r for r in recs if r.meta["bearing_id"] == "cwru-OR021-0hp")
    envelope_spectrum_figure(or021, cwru.DEFECT_MULTIPLES["BPFO"], "pista exterior (BPFO)",
                             "¿Qué pieza falla? Rodamiento CWRU OR021 (0 HP, defecto en pista exterior; geometría "
                             "verificada)", OUT / "dev_envelope_or021.png")


def main() -> None:
    if "--replot" in sys.argv:  # solo presentación: rehace la figura de dev sin reevaluar
        dev_figure(cwru.load_all(ROOT / "data" / "cwru"))
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s4":
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        main_s4()
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s3":
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        main_s3()
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s2":
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        main_s2()
        return
    recs = cwru.load_all(ROOT / "data" / "cwru")
    labels = [c for c in cwru.FILES if c != "normal"]
    units = []
    for hp in range(4):
        h = next(r for r in recs if r.meta["load_hp"] == hp and r.meta["state"] == "healthy")
        if len(h.signal) < 10 * h.fs:  # 97.mat (0 HP) solo dura ~5 s a 48 kHz: no cabe el esquema 0–10 s
            print(f"[dev] se omite {h.meta['file']}: {len(h.signal) / h.fs:.1f} s < 10 s")
            continue
        tests = {str(r.meta["bearing_id"]).split("-")[1]: r for r in recs
                 if r.meta["load_hp"] == hp and r.meta["state"] == "fault"}
        units.append(make_unit(f"cwru-{hp}hp", "cwru", h, {k: tests[k] for k in labels}))
    res = run_all(units, labels, fault_label="OR021")
    OUT.mkdir(parents=True, exist_ok=True)
    clean = {k: {kk: vv for kk, vv in v.items() if kk != "_raw"} for k, v in res.items()}
    (OUT / "metrics.json").write_text(json.dumps({"config": CONFIG, "results": clean}, indent=1, default=str))
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    con = Console(legacy_windows=False, width=180)
    for scen in ("I", "II"):
        if "methods" not in res[scen]:
            continue
        t = Table(title=f"CWRU dev · escenario {scen} · n unidades = {res[scen]['methods']['rotorscope']['n_units']}")
        for c in ["método", "FPR α=.05", "FPR α=.10", "p_min", *[f"det {lab}" for lab in labels]]:
            t.add_column(c)
        for m, mm in res[scen]["methods"].items():
            ba = mm["by_alpha"]
            t.add_row(m, f"{ba['0.05']['validity']['mean']:.3f}", f"{ba['0.1']['validity']['mean']:.3f}",
                      f"{mm['p_min']:.3f}", *[f"{ba['0.05'][f'detect_{lab}']['k']}/{ba['0.05'][f'detect_{lab}']['n']}"
                                               for lab in labels])
        con.print(t)
    dev_figure(recs)
    print(f"→ {OUT}")


if __name__ == "__main__":
    main()
