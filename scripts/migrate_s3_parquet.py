"""Migra results/s3 al formato de la decisión 4 (Paso 4) SIN reevaluar.

Uso:  uv run python scripts/migrate_s3_parquet.py

1. Lee results/s3/metrics.json (con p y score de cada ventana dentro de cada unidad).
2. Escribe results/s3/per_window.parquet (zstd) y un metrics.json sin las listas por ventana.
3. Comprueba que:
   - todo lo que queda en metrics.json es idéntico al original (agregados y resultados por unidad);
   - los agregados por unidad recalculados desde el parquet (mediana del score y de p, p mínima observada, nº de
     ventanas bajo cada α, alarma ≥ 3 de 30, AUROC por unidad) coinciden con los guardados;
   - merge(parquet, metrics nuevo) reproduce exactamente el metrics.json original.
   Si algo no coincide, no escribe nada.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from rotorscope.bench.persist import merge_windows, read_per_window, split_windows, write_per_window
from rotorscope.stats import auroc

ROOT = Path(__file__).resolve().parents[1]
S3 = ROOT / "results" / "s3"
ALPHAS = ("0.01", "0.05", "0.1")
TOL = 1e-5


def check_aggregates(metrics: dict, df) -> int:  # type: ignore[no-untyped-def]
    n_checked = 0
    g = {k: v.sort_values("window") for k, v in df.groupby(["section", "scenario", "method", "unit", "label"],
                                                           observed=True)}
    for section in ("detection_main", "detection_confounded"):
        for scen, sb in metrics[section].items():
            for method, recs in sb.get("units", {}).items():
                for rec in recs:
                    win = {lab: g[(section, scen, method, rec["unit"], lab)] for lab in rec["labels"]}
                    for lab, d in rec["labels"].items():
                        p, s = win[lab]["p"].to_numpy(), win[lab]["score"].to_numpy()
                        assert abs(np.median(s) - d["score_median"]) <= TOL * max(1.0, abs(d["score_median"])), (
                            section, scen, method, rec["unit"], lab, "score_median")
                        assert abs(np.median(p) - d["p_median"]) <= TOL, "p_median"
                        assert abs(np.min(p) - d["p_min_observed"]) <= TOL, "p_min_observed"
                        for a in ALPHAS:
                            assert int(np.sum(p < float(a))) == d["n_below"][a], ("n_below", a)
                            assert (int(np.sum(p < float(a))) >= 3) == d["alarm_k3"][a], ("alarm_k3", a)
                        n_checked += 1
                    L = rec["labels"]
                    for lab in ("developing", "faulty"):
                        a_s = auroc(win["healthy"]["score"].to_numpy(), win[lab]["score"].to_numpy())
                        a_p = auroc(-np.log10(win["healthy"]["p"].to_numpy()), -np.log10(win[lab]["p"].to_numpy()))
                        # 1) parquet = JSON original, exactamente
                        assert a_s == auroc(np.array(L["healthy"]["score"]), np.array(L[lab]["score"])), "auroc json"
                        assert abs(a_p - rec["auroc_p"][lab]) <= 1e-9, ("auroc_p", lab)
                        # 2) frente al AUROC guardado (calculado ANTES de redondear a 6 decimales en S3)
                        d = abs(a_s - rec["auroc"][lab])
                        if d > 1e-9:
                            ROUNDING_GAPS.append((section, scen, method, rec["unit"], lab, round(d, 4)))
    return n_checked


ROUNDING_GAPS: list[tuple[str, str, str, str, str, float]] = []


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    path = S3 / "metrics.json"
    orig = json.loads(path.read_text(encoding="utf-8"))
    if (S3 / "per_window.parquet").exists():
        print("results/s3/per_window.parquet ya existe: nada que migrar")
        return 0
    new, df = split_windows(orig)
    n = check_aggregates(orig, df)
    if ROUNDING_GAPS:
        methods = {g[2] for g in ROUNDING_GAPS}
        print(f"Aviso (preexistente en S3, no de la migración): {len(ROUNDING_GAPS)} AUROC por unidad no se reproducen "
              f"desde los scores guardados con 6 decimales (métodos {sorted(methods)}; diferencia máx. "
              f"{max(g[5] for g in ROUNDING_GAPS)}). El parquet de pasos nuevos guarda float64 sin redondear.")
        if methods != {"xgb_source"} or max(g[5] for g in ROUNDING_GAPS) > 0.02:
            print("ERROR: desajuste fuera de lo esperado")
            return 1
    tmp = S3 / "per_window.parquet.tmp"
    write_per_window(df, tmp)
    back = read_per_window(tmp)
    if json.dumps(merge_windows(new, back), sort_keys=True) != json.dumps(orig, sort_keys=True):
        tmp.unlink()
        print("ERROR: merge(parquet, metrics nuevo) no reproduce el metrics.json original")
        return 1
    tmp.replace(S3 / "per_window.parquet")
    path.write_text(json.dumps(new, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(f"OK: {len(df)} ventanas → per_window.parquet ({(S3 / 'per_window.parquet').stat().st_size / 1e3:.0f} kB); "
          f"{n} agregados por unidad y etiqueta comprobados; metrics.json {path.stat().st_size / 1e3:.0f} kB; "
          "merge reproduce el original exactamente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
