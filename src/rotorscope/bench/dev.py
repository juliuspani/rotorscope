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


def dev_figure(recs: list[Any]) -> None:
    or021 = next(r for r in recs if r.meta["bearing_id"] == "cwru-OR021-0hp")
    envelope_spectrum_figure(or021, cwru.DEFECT_MULTIPLES["BPFO"], "pista exterior (BPFO)",
                             "¿Qué pieza falla? Rodamiento CWRU OR021 (0 HP, defecto en pista exterior; geometría "
                             "verificada)", OUT / "dev_envelope_or021.png")


def main() -> None:
    if "--replot" in sys.argv:  # solo presentación: rehace la figura de dev sin reevaluar
        dev_figure(cwru.load_all(ROOT / "data" / "cwru"))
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
