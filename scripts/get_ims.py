"""Descarga reproducible de IMS (NASA PCoE, "4. Bearings") a data/ims/.

Uso:  uv run python scripts/get_ims.py

- Fuente oficial: NASA Prognostics Data Repository (PCoE), entrada "4. Bearings", datos del Center for Intelligent
  Maintenance Systems (IMS), University of Cincinnati. Enlace de descarga de esa página (consultado el 2026-11-19):
  https://phm-datasets.s3.amazonaws.com/NASA/4.+Bearings.zip
- Descarga a data/ims/raw/, calcula el SHA-256 del zip y de cada archivo comprimido interno (IMS.7z y los tres .rar
  de los ensayos) y los registra en data/MANIFEST.json; si scripts/data_hashes.json ya tiene el hash, lo verifica, y si
  no, lo añade.
- Extrae con el tar de Windows (libarchive: lee zip, 7z y rar), cada archivo en su propia carpeta. No se ejecuta nada
  de lo extraído: solo se leen ficheros de texto con números.
"""

from __future__ import annotations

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
DEST = DATA / "ims"
EXPECTED = ROOT / "scripts" / "data_hashes.json"
URL = "https://phm-datasets.s3.amazonaws.com/NASA/4.+Bearings.zip"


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
    with requests.get(url, stream=True, timeout=600) as r:
        r.raise_for_status()
        with tmp.open("wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    tmp.replace(dest)


def _tar() -> str:
    win = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tar.exe"
    if win.exists():
        return str(win)
    if shutil.which("bsdtar"):
        return "bsdtar"
    raise SystemExit("Hace falta un extractor con libarchive (tar de Windows 11 o bsdtar)")


def extract(archive: Path, out: Path) -> None:
    if out.exists() and any(out.iterdir()):
        return
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([_tar(), "-xf", str(archive), "-C", str(out)], check=True)


def main() -> int:
    mpath = DATA / "MANIFEST.json"
    manifest = json.loads(mpath.read_text()) if mpath.exists() else {}
    expected = json.loads(EXPECTED.read_text()) if EXPECTED.exists() else {}
    bad: list[str] = []

    def register(path: Path, url: str) -> None:
        key = "ims/" + path.relative_to(DEST).as_posix()
        h = sha256(path)
        manifest[key] = {"url": url, "bytes": path.stat().st_size, "sha256": h}
        if key in expected and expected[key] != h:
            bad.append(key)
        expected.setdefault(key, h)
        print(f"[IMS] {key}: {path.stat().st_size / 1e6:.0f} MB, sha256 {h[:12]}…", flush=True)

    z = DEST / "raw" / "4_Bearings.zip"
    download(URL, z)
    register(z, URL)
    extract(z, DEST / "zip")
    sevens = sorted((DEST / "zip").rglob("*.7z"))
    if len(sevens) != 1:
        raise SystemExit(f"Se esperaba un .7z dentro del zip; hay {sevens}")
    register(sevens[0], URL + " → " + sevens[0].name)
    extract(sevens[0], DEST / "7z")
    rars = sorted((DEST / "7z").rglob("*.rar"))
    for rar in rars:
        register(rar, URL + " → " + sevens[0].name + " → " + rar.name)
        extract(rar, DEST / "tests" / rar.stem)
    for pdf in sorted(DEST.rglob("*.pdf")):
        register(pdf, URL + " → " + pdf.name)
    for d in sorted((DEST / "tests").iterdir()):
        files = [p for p in d.rglob("*") if p.is_file()]
        print(f"[IMS] {d.name}: {len(files)} ficheros", flush=True)
    mpath.write_text(json.dumps(dict(sorted(manifest.items())), indent=1))
    EXPECTED.write_text(json.dumps(dict(sorted(expected.items())), indent=1) + "\n")
    print(f"Verificación SHA-256: {len(bad)} distintos {bad[:5]}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
