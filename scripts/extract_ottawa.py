"""Extrae los .mat brutos del zip de Ottawa (Mendeley) a data/ottawa/UORED/ con rutas cortas.

Uso:  uv run python scripts/extract_ottawa.py

- Quita la carpeta raíz de nombre largo y acorta las subcarpetas (ver SHORT); solo extrae los .mat brutos
  (los .csv y .xlsx son duplicados; los espectrogramas no hacen falta).
- En Windows usa el prefijo \\\\?\\ para tolerar rutas largas.
- Escribe data/ottawa/UORED/name_map.json (ruta original → ruta corta) y añade los SHA-256 del zip y de los ficheros
  extraídos a data/MANIFEST.json y scripts/data_hashes.json.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "ottawa"
DEST = SRC / "UORED"
RAW_DIR = "3_MatLab_Raw_Data_Files (.mat)"
SHORT = {"1_Healthy": "healthy", "2_Inner_Race_Faults": "inner", "3_Outer_Race_Faults": "outer",
         "4_Ball_Faults": "ball", "5_Cage_Faults": "cage"}


def _long(p: Path) -> str:
    s = str(p.resolve())
    return "\\\\?\\" + s if os.name == "nt" and not s.startswith("\\\\?\\") else s


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(_long(path), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    zips = sorted(SRC.glob("*.zip"))
    if len(zips) != 1:
        print(f"Se esperaba un único .zip en {SRC}, hay {len(zips)}")
        return 1
    zpath = zips[0]
    name_map: dict[str, str] = {}
    with zipfile.ZipFile(zpath) as zf:
        for info in zf.infolist():
            parts = info.filename.split("/")
            if info.is_dir() or len(parts) != 4 or parts[1] != RAW_DIR or not parts[3].lower().endswith(".mat"):
                continue
            short = Path("raw_mat") / SHORT[parts[2]] / parts[3]
            out = DEST / short
            out.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, open(_long(out), "wb") as dst:
                shutil.copyfileobj(src, dst, 1 << 20)
            name_map["/".join(parts[1:])] = short.as_posix()
    (DEST / "name_map.json").write_text(json.dumps({"zip_root": "<carpeta raíz del zip, omitida>",
                                                    "files": dict(sorted(name_map.items()))}, indent=1))
    manifest_p = ROOT / "data" / "MANIFEST.json"
    hashes_p = ROOT / "scripts" / "data_hashes.json"
    manifest = json.loads(manifest_p.read_text()) if manifest_p.exists() else {}
    hashes = json.loads(hashes_p.read_text()) if hashes_p.exists() else {}
    entries = {"ottawa/UORED-VAFCLS.zip": zpath} | {f"ottawa/UORED/{s}": DEST / s for s in name_map.values()}
    for key, path in entries.items():
        h = sha256(path)
        manifest[key] = {"url": "https://doi.org/10.17632/y2px5tg92h", "bytes": path.stat().st_size, "sha256": h}
        hashes[key] = h
    manifest_p.write_text(json.dumps(dict(sorted(manifest.items())), indent=1))
    hashes_p.write_text(json.dumps(dict(sorted(hashes.items())), indent=1))
    print(f"Extraidos {len(name_map)} .mat -> {DEST}; SHA-256 de {len(entries)} ficheros registrados")
    return 0 if len(name_map) == 60 else 2


if __name__ == "__main__":
    sys.exit(main())
