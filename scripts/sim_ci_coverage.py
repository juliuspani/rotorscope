"""PROTOCOL_v9 b): simulación de la cobertura de los IC por unidad de las falsas alarmas (v8, t y v9).

Datos sintéticos agrupados por unidad con FPR real conocida μ y dependencia temporal entre ventanas (AR(1) latente).
Escribe results/v9_sim/{config.yaml, metrics.json, report.md, fig_coverage.png, git_hash.txt}.

Uso: uv run python scripts/sim_ci_coverage.py            (≈ unos minutos; semilla fija)
     uv run python scripts/sim_ci_coverage.py --replot   (solo la figura, desde metrics.json)
"""

from __future__ import annotations

import json
import subprocess
import sys
from functools import cache
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats as sst

from rotorscope.stats import clopper_pearson, kl_bounds

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "v9_sim"
SEED = 20261201
R = 2000  # réplicas por celda
B = 1000  # réplicas bootstrap del método v8 en la simulación
NS = (3, 6, 8, 10, 15, 20)
MS = (30, 300)
MUS = (0.05, 0.10)
RHOS = (0.0, 0.9)
DISTS = ("H", "B", "M")  # igual para todas · Beta(κ = 20) · mezcla 10 % a 0,30
KAPPA, BAD_SHARE, BAD_P = 20.0, 0.10, 0.30
CRITERION = 0.94
METHODS = {"v8": "v8: bootstrap percentil (+ Clopper-Pearson si sale degenerado)",
           "t": "intervalo t sobre medias por unidad (referencia)",
           "v9": "v9: Chernoff–Hoeffding (KL)"}


def unit_rates(rng: np.random.Generator, n: int, m: int, mu: float, rho: float, dist: str) -> np.ndarray:
    """(R, n) tasas de falsas alarmas por unidad."""
    if dist == "H":
        p = np.full((R, n), mu)
    elif dist == "B":
        p = rng.beta(mu * KAPPA, (1 - mu) * KAPPA, size=(R, n))
    else:
        low = (mu - BAD_SHARE * BAD_P) / (1 - BAD_SHARE)
        p = np.where(rng.random((R, n)) < BAD_SHARE, BAD_P, low)
    thr = sst.norm.isf(np.clip(p, 1e-12, 1 - 1e-12))  # alarma si z > Φ⁻¹(1 − p)
    z = rng.standard_normal((R, n))
    hits = (z > thr).astype(np.int32)
    s = np.sqrt(1 - rho * rho)
    for _ in range(m - 1):
        z = rho * z + s * rng.standard_normal((R, n))
        hits += z > thr
    return np.asarray(hits / m, dtype=np.float64)


def ci_v8(rng: np.random.Generator, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    n = x.shape[1]
    lo, hi = np.empty(R), np.empty(R)
    for a in range(0, R, 100):
        xb = x[a:a + 100]
        idx = rng.integers(0, n, size=(xb.shape[0], B, n))
        means = np.take_along_axis(xb[:, None, :].repeat(B, axis=1), idx, axis=2).mean(axis=2)
        lo[a:a + 100], hi[a:a + 100] = np.quantile(means, 0.025, axis=1), np.quantile(means, 0.975, axis=1)
    for i in np.flatnonzero(lo == hi):  # recurso de v8: Clopper-Pearson sobre unidades (k = unidades con alarma)
        lo[i], hi[i] = clopper_pearson(int((x[i] > 0).sum()), n)
    return lo, hi


def ci_t(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    n = x.shape[1]
    half = sst.t.ppf(0.975, n - 1) * x.std(axis=1, ddof=1) / np.sqrt(n)
    mean = x.mean(axis=1)
    return np.clip(mean - half, 0, 1), np.clip(mean + half, 0, 1)


@cache
def _kl(mean_key: int, n: int, m: int) -> tuple[float, float]:
    return kl_bounds(mean_key / (n * m), n)  # la media es k/(n·m) exacta: se cachea por k


def ci_v9(x: np.ndarray, m: int) -> tuple[np.ndarray, np.ndarray]:
    n = x.shape[1]
    keys = np.rint(x.sum(axis=1) * m).astype(int)
    b = np.array([_kl(int(k), n, m) for k in keys])
    return b[:, 0], b[:, 1]


def run() -> dict[str, Any]:
    rng = np.random.default_rng(SEED)
    cells = []
    for dist, mu, m, rho, n in product(DISTS, MUS, MS, RHOS, NS):
        x = unit_rates(rng, n, m, mu, rho, dist)
        row: dict[str, Any] = {"dist": dist, "mu": mu, "m": m, "rho": rho, "n": n}
        for name, (lo, hi) in (("v8", ci_v8(rng, x)), ("t", ci_t(x)), ("v9", ci_v9(x, m))):
            row[name] = {"coverage": float(np.mean((lo <= mu) & (mu <= hi))),
                         "upper_coverage": float(np.mean(mu <= hi)), "width": float(np.mean(hi - lo)),
                         "mean_hi": float(np.mean(hi))}
        cells.append(row)
        print(f"{dist} μ={mu} m={m} ρ={rho} n={n}: " + " · ".join(f"{k} {row[k]['coverage']:.3f}" for k in METHODS),
              flush=True)
    worst = {k: min(c[k]["coverage"] for c in cells) for k in METHODS}
    return {"seed": SEED, "R": R, "B_v8": B, "criterion": CRITERION, "cells": cells, "worst_coverage": worst,
            "v9_passes": worst["v9"] >= CRITERION}


def pct(x: float, nd: int = 1) -> str:
    return f"{100 * x:.{nd}f}".replace(".", ",")


def report(r: dict[str, Any], h: str) -> str:
    L = ["# Simulación de la cobertura de los IC por unidad (PROTOCOL_v9 b)", "",
         f"Commit `{h}`. Semilla {r['seed']}; {r['R']} réplicas por celda; bootstrap v8 con {r['B_v8']} réplicas. "
         "Datos sintéticos: n unidades, m ventanas por unidad, FPR real μ; tasa por unidad igual (H), Beta con "
         f"concentración {KAPPA:g} (B) o mezcla con el {pct(BAD_SHARE, 0)} % de unidades a {pct(BAD_P, 0)} % (M); "
         "dependencia temporal AR(1) latente con ρ. Cobertura = P(lo ≤ μ ≤ hi); cobertura del límite superior = "
         "P(μ ≤ hi), la que importa para \"cumple\".", "",
         f"**Criterio fijado de antemano:** v9 se aplica si su cobertura bilateral es ≥ {pct(CRITERION, 0)} % en todas "
         f"las celdas. **Resultado: {'CUMPLE' if r['v9_passes'] else 'NO CUMPLE → BLOQUEADO'}** (peor celda de v9: "
         f"{pct(r['worst_coverage']['v9'])} %).", "",
         "## Peor cobertura bilateral por método y n (todas las celdas)", "",
         "| método | " + " | ".join(f"n = {n}" for n in NS) + " |", "|---|" + "---|" * len(NS)]
    for k, lab in METHODS.items():
        L.append(f"| {lab} | " + " | ".join(
            pct(min(c[k]["coverage"] for c in r["cells"] if c["n"] == n)) + " %" for n in NS) + " |")
    L += ["", "## Peor cobertura del límite superior por método y n", "",
          "| método | " + " | ".join(f"n = {n}" for n in NS) + " |", "|---|" + "---|" * len(NS)]
    for k, lab in METHODS.items():
        L.append(f"| {lab} | " + " | ".join(
            pct(min(c[k]["upper_coverage"] for c in r["cells"] if c["n"] == n)) + " %" for n in NS) + " |")
    L += ["", "## Todas las celdas", "",
          "| tasas | μ | m | ρ | n | cobertura v8 | t | v9 | sup. v8 | sup. t | sup. v9 | anchura v8 | anchura v9 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in r["cells"]:
        L.append(f"| {c['dist']} | {pct(c['mu'], 0)} % | {c['m']} | {str(c['rho']).replace('.', ',')} | {c['n']} | "
                 + " | ".join(pct(c[k]["coverage"]) for k in METHODS) + " | "
                 + " | ".join(pct(c[k]["upper_coverage"]) for k in METHODS) + " | "
                 + f"{pct(c['v8']['width'])} | {pct(c['v9']['width'])} |")
    L += ["", "Lectura: v9 es más ancho (sobre todo con pocas unidades) a cambio de no prometer de más. Los IC v8 y t "
          "pierden cobertura cuando unas pocas unidades son malas (M) o con pocas unidades: es el fallo que motivó "
          "PROTOCOL_v9.", ""]
    return "\n".join(L)


def figure(r: dict[str, Any]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from rotorscope import sheet
    c = sheet.apply("dark")
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    styles = {"v8": (c["grey"], "--", "Regla anterior (v8: bootstrap)"),
              "t": (c["dim"], ":", "Intervalo t (referencia)"),
              "v9": (c["ink"], "-", "Regla de Rotorscope (v9)")}
    for k, (col, ls, lab) in styles.items():
        ax.plot(NS, [min(x[k]["coverage"] for x in r["cells"] if x["n"] == n) for n in NS], color=col, ls=ls,
                lw=1.6, marker="o", ms=4, label=lab)
    ax.axhline(0.95, color=c["red"], ls="--", lw=0.9, label="Lo prometido (95 %)")
    ax.set_ylim(0, 1.02)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _p: f"{100 * v:.0f} %"))
    ax.set_xticks(NS)
    ax.set_xlabel("Máquinas sanas en la prueba (unidades, n)")
    ax.set_ylabel("Veces que el intervalo acierta (cobertura, %)")
    ax.set_title("¿Acierta el margen de error con pocas máquinas?\nPeor caso de 24 escenarios simulados con FPR "
                 "conocida; por debajo de la línea roja = promete de más", fontsize=10.5, pad=30)
    sheet.data_axes(ax)
    sheet.legend_line(ax, ncol=4, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(OUT / "fig_coverage.png", dpi=150)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    h = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if "--replot" in sys.argv:
        figure(json.loads((OUT / "metrics.json").read_text(encoding="utf-8")))
        return
    r = run()
    (OUT / "metrics.json").write_text(json.dumps(r, indent=1), encoding="utf-8")
    (OUT / "config.yaml").write_text(
        f"seed: {SEED}\nR: {R}\nB_v8: {B}\nn: {list(NS)}\nm: {list(MS)}\nmu: {list(MUS)}\nrho: {list(RHOS)}\n"
        f"dists: {list(DISTS)}\nkappa: {KAPPA}\nbad_share: {BAD_SHARE}\nbad_p: {BAD_P}\ncriterion: {CRITERION}\n",
        encoding="utf-8")
    (OUT / "git_hash.txt").write_text(h + "\n", encoding="utf-8")
    (OUT / "report.md").write_text(report(r, h[:7]), encoding="utf-8")
    figure(r)
    print(f"v9 cumple el criterio: {r['v9_passes']} (peor cobertura {r['worst_coverage']})")


if __name__ == "__main__":
    main()
