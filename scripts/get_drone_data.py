"""Descarga y verifica los datos de drones del Paso 8 en data/drones/ (no versionado). Uso:
uv run python scripts/get_drone_data.py

- UAV-FD: Zenodo 7648996, todos los ficheros salvo la tabla de features (MD5 de Zenodo).
- PADRE: GitHub AeroLabPUT/UAV_measurement_data en el commit fijado; Raw_data del Bebop 2, Raw_data y Range_data del
  Solo y un Range_data del Bebop (para verificar la conversión). Hash de blob de git.
- DronePropB: Mendeley xkvfjmm8zg v1, los 111 .mat (SHA-256 de Mendeley).
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1] / "data" / "drones"
PADRE_SHA = "0613a4faec3bf627eddef74ed7e48e1eb7f0a659"
HEADERS = {"User-Agent": "rotorscope-data-fetch"}


def fetch(url: str, dest: Path, algo: str, digest: str) -> None:
    def ok() -> bool:
        if algo == "gitblob":
            b = dest.read_bytes()
            return hashlib.sha1(f"blob {len(b)}\0".encode() + b).hexdigest() == digest
        return hashlib.new(algo, dest.read_bytes()).hexdigest() == digest

    if dest.exists() and ok():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, headers=HEADERS, stream=True, timeout=600) as r:
        r.raise_for_status()
        with dest.open("wb") as fh:
            for chunk in r.iter_content(1 << 20):
                fh.write(chunk)
    if not ok():
        raise SystemExit(f"hash incorrecto: {dest}")
    print("ok", dest.relative_to(ROOT))


def main() -> None:
    rec = requests.get("https://zenodo.org/api/records/7648996", headers=HEADERS, timeout=60).json()
    for f in rec["files"]:
        if f["key"] != "data_feature_Table_zoh.mat":
            fetch(f["links"]["self"], ROOT / "uavfd" / f["key"], "md5", f["checksum"].split(":")[1])
    tree = requests.get(f"https://api.github.com/repos/AeroLabPUT/UAV_measurement_data/git/trees/{PADRE_SHA}"
                        "?recursive=1", headers=HEADERS, timeout=60).json()["tree"]
    for e in tree:
        p = e["path"]
        want = (p.endswith(".csv") and ("/Raw_data/" in p or p.startswith("3DR_Solo/Range_data/"))) or p.endswith(
            "Bebop2_16g_1kdps_range_0000.csv")
        if e["type"] == "blob" and want:
            fetch(f"https://raw.githubusercontent.com/AeroLabPUT/UAV_measurement_data/{PADRE_SHA}/{p}",
                  ROOT / "padre" / p, "gitblob", e["sha"])
    d = requests.get("https://data.mendeley.com/public-api/datasets/xkvfjmm8zg", headers=HEADERS, timeout=60).json()
    for f in d["files"]:
        c = f["content_details"]
        fetch(c["download_url"], ROOT / "dronepropb" / f["filename"], "sha256", c["sha256_hash"])


if __name__ == "__main__":
    main()
