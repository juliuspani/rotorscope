"""Ejemplo 01 — de un fichero de Ottawa a un informe HTML (ver README.md de esta carpeta).

Uso: uv run python examples/01_quickstart/run.py [--out CARPETA]
Datos: recorte de Ottawa UORED-VAFCLS (CC BY 4.0) en examples/data/ (atribución en examples/data/ATTRIBUTION.md).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
sys.path.insert(0, str(HERE.parent))
from _run import cli  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "out")
    out = ap.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    meta = json.loads((DATA / "ottawa_meta.json").read_text(encoding="utf-8"))["ottawa_H_1_0.npy"]
    fs, rpm, load = str(meta["fs"]), str(meta["rpm"]), str(meta["load_N"])

    # 1. Línea base sana: 10 s del rodamiento 1 de Ottawa
    txt = cli("fit-baseline", str(DATA / "ottawa_H_1_0.npy"), "--fs", fs, "--rpm", rpm, "--load", load,
              "--asset-id", "ottawa-01", "-o", str(out / "baseline-ottawa-01"))
    assert "--detector rms" in txt  # 10 s no llegan al combinado (24 s): la CLI sugiere RMS, no lo cambia sola

    # 2. Con el detector por defecto, diagnose se niega y explica por qué
    common = [str(DATA / "ottawa_I_1_2_2s.npy"), "-b", str(out / "baseline-ottawa-01"), "--fs", fs, "--rpm", rpm,
              "--load", load, "--asset-id", "ottawa-01", "--bearing", "6203ZZ", "--bearing", "FAFNIR_203KD"]
    cli("diagnose", *common, "-o", str(out / "no.json"), expect=2)

    # 3. Con --detector rms (elegido a mano): alarma, informe HTML en español
    cli("diagnose", *common, "--detector", "rms", "-o", str(out / "diagnosis.json"),
        "--html", str(out / "informe.html"), "--lang", "es")
    d = json.loads((out / "diagnosis.json").read_text(encoding="utf-8"))
    assert d["detector"] == "rms" and "single_detector" in d["warnings"]
    assert (out / "informe.html").stat().st_size > 10_000
    print(f"Informe: {out / 'informe.html'}  (alarma: {d['alarm']}, p = {d['p_value']:.3g}, estado: {d['state']})")


if __name__ == "__main__":
    main()
