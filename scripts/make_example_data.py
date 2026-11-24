"""Recorte de Ottawa para examples/01_quickstart (CC BY 4.0, con atribución en examples/data/ATTRIBUTION.md).

No es una evaluación (PROTOCOL_v8 c): solo copia la columna de vibración de dos ficheros, sin calcular nada.
- H_1_0 (sano, rodamiento 1): los 10 s completos → línea base.
- I_1_2 (pista interior, "fallo", rodamiento 1): los 2 primeros segundos → medición.
Se guardan en float32 (≈ 1,7 MB y 0,3 MB) con un JSON de metadatos (fs, velocidad, carga y SHA-256 del .mat de origen).

Uso: uv run python scripts/make_example_data.py   (necesita data/ottawa/ extraído, ver DATA.md)
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from rotorscope.io import ottawa

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "ottawa" / "UORED" / "raw_mat"
OUT = ROOT / "examples" / "data"
FILES = {"ottawa_H_1_0.npy": (SRC / "healthy" / "H_1_0.mat", 10.0),
         "ottawa_I_1_2_2s.npy": (SRC / "inner" / "I_1_2.mat", 2.0)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}
    for name, (path, seconds) in FILES.items():
        rec = ottawa.load(path)
        x = rec.signal[: int(seconds * rec.fs)].astype(np.float32)
        np.save(OUT / name, x)
        meta[name] = {"source_file": path.name, "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                      "column": "vibration (0)", "seconds": seconds, "fs": rec.fs, "dtype": "float32",
                      "rpm": rec.meta["rpm"], "load_N": rec.meta["load_N"], "state": rec.meta["state"]}
    (OUT / "ottawa_meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
