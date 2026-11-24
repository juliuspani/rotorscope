"""Ejemplo 02 — una máquina nueva con datos propios en CSV (sintéticos; ver README.md de esta carpeta).

Uso: uv run python examples/02_new_machine/run.py [--out CARPETA]
Genera con semilla fija la vibración de una "bomba" (ruido + giro del eje; la medición con fallo añade impactos en la
pista exterior), la escribe en CSV de una columna y recorre los dos caminos: pocos datos sanos (10 s → --detector rms)
y suficientes (30 s → detector combinado por defecto).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from rotorscope.io import cwru
from rotorscope.physics import defect_frequencies

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _run import cli  # noqa: E402

FS, RPM, SEED = 20000.0, 1500.0, 20261124
BEARING = "6205-2RS-SKF"  # del catálogo (`rotorscope bearings`); con fuente citada


def signal(seconds: float, rng: np.random.Generator, fault: bool = False) -> np.ndarray:
    t = np.arange(int(seconds * FS)) / FS
    x = rng.normal(0, 1, len(t)) + 0.3 * np.sin(2 * np.pi * RPM / 60 * t)
    if fault:  # impactos a la frecuencia de defecto de la pista exterior que excitan una resonancia de 6 kHz
        bpfo = defect_frequencies(cwru.GEOMETRY, RPM / 60)["BPFO"]
        imp = np.zeros(len(t))
        imp[(np.arange(0, seconds, 1 / bpfo) * FS).astype(int)] = 1.0
        tt = np.arange(int(0.004 * FS)) / FS
        x += 4.0 * np.convolve(imp, np.exp(-tt * 1500) * np.sin(2 * np.pi * 6000 * tt))[: len(t)]
    return x


def write_csv(path: Path, x: np.ndarray) -> Path:
    np.savetxt(path, x, fmt="%.6f", header="vibracion_g", comments="")
    return path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "out")
    out = ap.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    sanos = [write_csv(out / f"sano_{i:02d}.csv", signal(10, rng)) for i in (1, 2, 3)]  # en orden temporal
    sana = write_csv(out / "medida_sana.csv", signal(2, rng))
    fallo = write_csv(out / "medida_fallo.csv", signal(2, rng, fault=True))
    machine = ["--fs", str(FS), "--rpm", str(RPM), "--asset-id", "bomba-7"]

    print("=== Camino A: solo 10 s sanos ===")
    txt = cli("fit-baseline", str(sanos[0]), *machine, "-o", str(out / "base-10s"))
    assert "--detector rms" in txt
    cli("diagnose", str(fallo), "-b", str(out / "base-10s"), *machine, "-o", str(out / "x.json"), expect=2)
    cli("diagnose", str(fallo), "-b", str(out / "base-10s"), *machine, "--bearing", BEARING, "--detector", "rms",
        "-o", str(out / "fallo-rms.json"))
    a = json.loads((out / "fallo-rms.json").read_text(encoding="utf-8"))
    assert a["alarm"] and "single_detector" in a["warnings"]

    print("=== Camino B: 30 s sanos (3 ficheros) ===")
    txt = cli("fit-baseline", *map(str, sanos), *machine, "-o", str(out / "base-30s"))
    assert "--detector rms" not in txt
    cli("diagnose", str(sana), "-b", str(out / "base-30s"), *machine, "--bearing", BEARING,
        "-o", str(out / "sana.json"))
    cli("diagnose", str(fallo), "-b", str(out / "base-30s"), *machine, "--bearing", BEARING,
        "-o", str(out / "fallo.json"), "--html", str(out / "informe.html"), "--lang", "es")
    s, f = (json.loads((out / n).read_text(encoding="utf-8")) for n in ("sana.json", "fallo.json"))
    assert s["detector"] == f["detector"] == "combo" and "single_detector" not in f["warnings"]
    assert not s["alarm"] and f["alarm"]
    print(f"Sana: alarma {s['alarm']} (p = {s['p_value']:.3g}) · con fallo: alarma {f['alarm']} "
          f"(p = {f['p_value']:.3g}), pieza: {f['defect']}")


if __name__ == "__main__":
    main()
