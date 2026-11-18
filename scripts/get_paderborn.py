"""Descarga reproducible de Paderborn (KAt Bearing DataCenter, Universität Paderborn) a data/paderborn/.

Uso:  uv run python scripts/get_paderborn.py [--codes K001 KA01 ...] [--no-extract]

- Fuente oficial, sin registro: https://groups.uni-paderborn.de/kat/BearingDataCenter/ (un .rar por rodamiento).
- Descarga a data/paderborn/raw/<código>.rar, calcula el SHA-256 y lo registra en data/MANIFEST.json; si
  scripts/data_hashes.json ya tiene el hash, lo verifica, y si no lo tiene, lo añade.
- Extrae cada .rar en su propia carpeta data/paderborn/<código>/ con el tar de Windows (libarchive, lee RAR).
  No se ejecuta nada de lo extraído: solo se leen los .mat con scipy.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DEST = DATA / "paderborn"
EXPECTED = ROOT / "scripts" / "data_hashes.json"
BASE_URL = "https://groups.uni-paderborn.de/kat/BearingDataCenter/"
# Listado del servidor (consultado el 2026-11-18): 6 sanos, 12 con daño artificial, 14 con daño real.
CODES = ["K001", "K002", "K003", "K004", "K005", "K006",
         "KA01", "KA03", "KA04", "KA05", "KA06", "KA07", "KA08", "KA09", "KA15", "KA16", "KA22", "KA30",
         "KB23", "KB24", "KB27",
         "KI01", "KI03", "KI04", "KI05", "KI07", "KI08", "KI14", "KI16", "KI17", "KI18", "KI21"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with requests.get(url, stream=True, timeout=300) as r:
        r.raise_for_status()
        with tmp.open("wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    tmp.replace(dest)


def _tar() -> str:
    win = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tar.exe"
    if win.exists():
        return str(win)
    for name in ("bsdtar", "unar"):
        if shutil.which(name):
            return name
    raise SystemExit("Hace falta un extractor de RAR (tar de Windows 11, bsdtar o unar)")


def extract(rar: Path, out: Path) -> None:
    if out.exists() and any(out.rglob("*.mat")):
        return
    out.mkdir(parents=True, exist_ok=True)
    tool = _tar()
    cmd = [tool, "-xf", str(rar), "-C", str(out)] if "tar" in Path(tool).name else [tool, "-o", str(out), str(rar)]
    subprocess.run(cmd, check=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--codes", nargs="*", default=CODES)
    ap.add_argument("--no-extract", action="store_true")
    args = ap.parse_args()
    mpath = DATA / "MANIFEST.json"
    manifest = json.loads(mpath.read_text()) if mpath.exists() else {}
    expected = json.loads(EXPECTED.read_text()) if EXPECTED.exists() else {}
    bad = []
    for code in args.codes:
        rar = DEST / "raw" / f"{code}.rar"
        download(BASE_URL + rar.name, rar)
        key = f"paderborn/raw/{rar.name}"
        h = sha256(rar)
        manifest[key] = {"url": BASE_URL + rar.name, "bytes": rar.stat().st_size, "sha256": h}
        if key in expected and expected[key] != h:
            bad.append(key)
        expected.setdefault(key, h)
        if not args.no_extract:
            extract(rar, DEST / code)
        n = len(list((DEST / code).rglob("*.mat"))) if (DEST / code).exists() else 0
        print(f"[Paderborn] {code}: {rar.stat().st_size / 1e6:.0f} MB, {n} .mat", flush=True)
    readme = DEST / "readme_versions.txt"
    download(BASE_URL + readme.name, readme)
    mpath.write_text(json.dumps(dict(sorted(manifest.items())), indent=1))
    EXPECTED.write_text(json.dumps(dict(sorted(expected.items())), indent=1) + "\n")
    print(f"Verificación SHA-256: {len(bad)} distintos {bad[:5]}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
