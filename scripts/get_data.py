"""Descarga reproducible de los datos de Rotorscope a data/ con SHA-256.

Uso:  uv run python scripts/get_data.py [--only cwru|ottawa]

- CWRU: ficheros .mat públicos del Bearing Data Center (12 kHz, drive end).
- Ottawa UORED-VAFCLS: Mendeley Data (DOI 10.17632/y2px5tg92h). Se intenta la API pública; si falla, se imprimen
  instrucciones de descarga manual y el script sigue con el resto.

Escribe data/MANIFEST.json (fichero → url, bytes, sha256). Si existe scripts/data_hashes.json, verifica los hashes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
EXPECTED = ROOT / "scripts" / "data_hashes.json"

CWRU_URL = "https://engineering.case.edu/sites/default/files/{n}.mat"
# Números de fichero del CWRU Bearing Data Center (12k Drive End Bearing Fault Data y Normal Baseline Data).
# Orden de cada lista: cargas 0, 1, 2, 3 HP. OR = pista externa centrada en las 6:00.
CWRU_FILES: dict[str, list[int]] = {
    "normal": [97, 98, 99, 100],
    "IR007": [105, 106, 107, 108],
    "B007": [118, 119, 120, 121],
    "OR007": [130, 131, 132, 133],
    "IR014": [169, 170, 171, 172],
    "B014": [185, 186, 187, 188],
    "OR014": [197, 198, 199, 200],
    "IR021": [209, 210, 211, 212],
    "B021": [222, 223, 224, 225],
    "OR021": [234, 235, 236, 237],
}

OTTAWA_ID = "y2px5tg92h"
OTTAWA_API = "https://data.mendeley.com/public-api/datasets/" + OTTAWA_ID
OTTAWA_MANUAL = f"""
[Ottawa] Descarga manual (la API de Mendeley no respondió):
  1. Abre https://data.mendeley.com/datasets/{OTTAWA_ID} (versión más reciente).
  2. Pulsa "Download All" (zip) y guárdalo como data/ottawa/ottawa.zip
  3. Descomprime en data/ottawa/ de modo que existan los ficheros brutos H-1-0, I-1-1, ..., C-20-2 (.mat o .csv).
  4. Vuelve a ejecutar:  uv run python scripts/get_data.py --only ottawa   (solo calcula y registra los SHA-256).
"""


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
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with tmp.open("wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    tmp.replace(dest)


def get_cwru(manifest: dict[str, dict[str, object]]) -> bool:
    ok = True
    for cls, nums in CWRU_FILES.items():
        for n in nums:
            url = CWRU_URL.format(n=n)
            dest = DATA / "cwru" / f"{n}.mat"
            try:
                download(url, dest)
            except requests.RequestException as e:
                print(f"[CWRU] ERROR {url}: {e}")
                ok = False
                continue
            manifest[f"cwru/{n}.mat"] = {"url": url, "class": cls, "bytes": dest.stat().st_size,
                                         "sha256": sha256(dest)}
    print(f"[CWRU] {sum(k.startswith('cwru/') for k in manifest)} ficheros")
    return ok


def _mendeley_files(version: int | None) -> list[dict[str, object]]:
    """Lista recursiva de ficheros vía la API pública de Mendeley Data."""
    params = {"folder_id": "root"}
    if version is not None:
        params["version"] = str(version)
    out: list[dict[str, object]] = []
    r = requests.get(OTTAWA_API + "/files", params=params, timeout=60)
    r.raise_for_status()
    listing = r.json()
    if not isinstance(listing, list):  # Mendeley responde 200 con {"error": 400} (visto el 2026-11-26, Paso 12)
        raise ValueError(f"respuesta inesperada de Mendeley: {str(listing)[:80]}")
    out.extend(listing)
    r = requests.get(OTTAWA_API + "/folders/" + str(version or ""), timeout=60)
    if r.ok:
        for folder in r.json():
            r2 = requests.get(OTTAWA_API + "/files", params={**params, "folder_id": folder["id"]}, timeout=60)
            r2.raise_for_status()
            for f in r2.json():
                f["folder"] = folder.get("name", "")
                out.append(f)
    return out


def get_ottawa(manifest: dict[str, dict[str, object]]) -> bool:
    root = DATA / "ottawa"
    try:
        files = _mendeley_files(None)
        for f in files:
            details = f["content_details"]
            assert isinstance(details, dict)
            name = str(f["filename"])
            dest = root / str(f.get("folder", "")) / name
            download(str(details["download_url"]), dest)
    except (requests.RequestException, KeyError, TypeError, ValueError, AssertionError) as e:
        print(f"[Ottawa] API no disponible: {e}")
        print(OTTAWA_MANUAL)
    found = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".mat", ".csv", ".zip"})
    for p in found:
        manifest[p.relative_to(DATA).as_posix()] = {"url": f"https://doi.org/10.17632/{OTTAWA_ID}",
                                                    "bytes": p.stat().st_size, "sha256": sha256(p)}
    print(f"[Ottawa] {len(found)} ficheros locales")
    return bool(found)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["cwru", "ottawa"])
    args = ap.parse_args()
    DATA.mkdir(exist_ok=True)
    mpath = DATA / "MANIFEST.json"
    manifest: dict[str, dict[str, object]] = json.loads(mpath.read_text()) if mpath.exists() else {}
    status = {}
    if args.only in (None, "cwru"):
        status["cwru"] = get_cwru(manifest)
    if args.only in (None, "ottawa"):
        status["ottawa"] = get_ottawa(manifest)
    mpath.write_text(json.dumps(dict(sorted(manifest.items())), indent=1))
    if EXPECTED.exists():
        expected = json.loads(EXPECTED.read_text())
        bad = [k for k, h in expected.items() if k in manifest and manifest[k]["sha256"] != h]
        missing = [k for k in expected if k not in manifest]
        print(f"Verificación SHA-256: {len(bad)} distintos, {len(missing)} ausentes")
        if bad:
            print("  distintos:", bad[:10])
            return 1
    print("Estado:", status)
    return 0 if all(status.values()) else 2


if __name__ == "__main__":
    sys.exit(main())
