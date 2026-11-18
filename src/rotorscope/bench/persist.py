"""Persistencia de resultados (decisión 4 de Julián, Paso 4): los valores POR VENTANA van a
results/<paso>/per_window.parquet (comprimido); metrics.json conserva solo agregados y resultados por unidad.

En metrics.json, cada unidad de detección guarda en ``labels[lab]`` las listas ``p`` y ``score`` de sus ventanas.
``split_windows`` las saca a una tabla larga (una fila por ventana) y ``merge_windows`` las devuelve a su sitio.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pandas as pd

WINDOW_KEYS = ("p", "score")
COLUMNS = ["section", "scenario", "method", "unit", "label", "window", "p", "score"]


def _iter_units(metrics: dict[str, Any]) -> Any:
    """(section, scenario, method, registro de unidad) para cada bloque de detección con ``units``."""
    for section, block in metrics.items():
        if not isinstance(block, dict):
            continue
        for scen, sb in block.items():
            if isinstance(sb, dict) and isinstance(sb.get("units"), dict):
                for method, recs in sb["units"].items():
                    for rec in recs:
                        yield section, scen, method, rec


def split_windows(metrics: dict[str, Any]) -> tuple[dict[str, Any], pd.DataFrame]:
    """Devuelve (copia de metrics sin las listas por ventana, tabla larga por ventana)."""
    out = copy.deepcopy(metrics)
    rows: list[dict[str, Any]] = []
    for section, scen, method, rec in _iter_units(out):
        for lab, d in rec["labels"].items():
            if not all(k in d for k in WINDOW_KEYS):
                continue
            p, s = d.pop("p"), d.pop("score")
            if len(p) != len(s):
                raise ValueError(f"{section}/{scen}/{method}/{rec['unit']}/{lab}: p y score de distinta longitud")
            rows += [{"section": section, "scenario": scen, "method": method, "unit": rec["unit"], "label": lab,
                      "window": i, "p": float(pi), "score": float(si)}
                     for i, (pi, si) in enumerate(zip(p, s, strict=True))]
    df = pd.DataFrame(rows, columns=COLUMNS)
    for c in ("section", "scenario", "method", "unit", "label"):
        df[c] = df[c].astype("category")
    df["window"] = df["window"].astype("int32")
    return out, df


def merge_windows(metrics: dict[str, Any], df: pd.DataFrame) -> dict[str, Any]:
    """Inversa de split_windows: vuelve a poner p y score en cada unidad (para reanalizar)."""
    out = copy.deepcopy(metrics)
    groups = {k: g.sort_values("window") for k, g in df.groupby(["section", "scenario", "method", "unit", "label"],
                                                                 observed=True)}
    for section, scen, method, rec in _iter_units(out):
        for lab, d in rec["labels"].items():
            g = groups.get((section, scen, method, rec["unit"], lab))
            if g is not None:
                d["p"], d["score"] = g["p"].tolist(), g["score"].tolist()
    return out


def write_per_window(df: pd.DataFrame, path: Path) -> None:
    df.to_parquet(path, compression="zstd", index=False)


def read_per_window(path: Path) -> pd.DataFrame:
    return pd.read_parquet(path)
