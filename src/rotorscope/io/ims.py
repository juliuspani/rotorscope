"""IMS — ensayos de rodamientos hasta el fallo (NASA PCoE "4. Bearings"; IMS, University of Cincinnati).

Conjunto de TEST del Paso 5: solo lo carga bench.final. Fuente, condiciones y rodamientos que fallan: DATA.md §5 y el
documento "Readme Document for IMS Bearing Data" incluido en la descarga.

- Banco: un eje a 2000 rpm (constante) con 4 rodamientos Rexnord ZA-2115 (doble hilera), carga radial de 6000 lb en
  los rodamientos 2 y 3. Acelerómetros PCB 353B33; tarjeta NI DAQ 6062E.
- Cada fichero = un "snapshot" de 1 s (20 480 muestras a 20 kHz), texto separado por tabuladores, una columna por
  canal. El nombre del fichero es la fecha y hora de la grabación: AAAA.MM.DD.hh.mm.ss.
- Ensayo 1: 8 canales (dos por rodamiento: 1-2, 3-4, 5-6, 7-8). Ensayos 2 y 3: 4 canales (uno por rodamiento).
"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from rotorscope.io import Recording

FS = 20000.0
RPM = 2000.0  # velocidad nominal documentada (constante); no hay canal de velocidad
NAME_RE = re.compile(r"^(\d{4})\.(\d{2})\.(\d{2})\.(\d{2})\.(\d{2})\.(\d{2})$")
TESTS = ["1st_test", "2nd_test", "3rd_test"]
N_CHANNELS = {"1st_test": 8, "2nd_test": 4, "3rd_test": 4}
# Canal usado para cada rodamiento (columna, base 0). Ensayo 1: el PRIMERO de los dos canales de cada rodamiento
# (PROTOCOL.md §S5); ensayos 2 y 3: el único canal.
CHANNEL = {"1st_test": {1: 0, 2: 2, 3: 4, 4: 6}, "2nd_test": {1: 0, 2: 1, 3: 2, 4: 3},
           "3rd_test": {1: 0, 2: 1, 3: 2, 4: 3}}
# Recuento y final de cada ensayo según el Readme oficial. En el ensayo 3 el archivo trae 6324 ficheros (hasta el
# 2004-04-18 02:42:55): los 4448 del Readme son exactamente los primeros, hasta su final documentado (DATA.md §5).
README_N_FILES = {"1st_test": 2156, "2nd_test": 984, "3rd_test": 4448}
README_END = {"1st_test": "2003.11.25.23.39.56", "2nd_test": "2004.02.19.06.22.39", "3rd_test": "2004.04.04.19.01.57"}
# Rodamientos que fallan al final de cada ensayo según el Readme oficial (DATA.md §5).
FAILED = {"1st_test": {3: "inner", 4: "roller"}, "2nd_test": {1: "outer"}, "3rd_test": {3: "outer"}}


def timestamp(name: str) -> datetime:
    m = NAME_RE.match(name)
    if not m:
        raise ValueError(f"Nombre de snapshot IMS no válido: {name}")
    y, mo, d, h, mi, se = (int(g) for g in m.groups())
    return datetime(y, mo, d, h, mi, se)


def find_files(root: Path) -> dict[str, list[Path]]:
    """Snapshots de cada ensayo, en orden temporal. Busca recursivamente bajo root/tests/<ensayo>/ (el .rar del ensayo
    3 se extrae en una carpeta con otro nombre, por eso se busca por el nombre del archivo comprimido)."""
    out: dict[str, list[Path]] = {}
    for t in TESTS:
        d = root / "tests" / t
        files = [p for p in d.rglob("*") if p.is_file() and NAME_RE.match(p.name)] if d.exists() else []
        out[t] = sorted(files, key=lambda p: timestamp(p.name))
    return out


def documented(files: list[Path], test: str) -> list[Path]:
    """Los ficheros del rango documentado en el Readme (los primeros README_N_FILES); comprueba que el último coincide
    con el final documentado."""
    n = README_N_FILES[test]
    if len(files) < n or files[n - 1].name != README_END[test]:
        raise ValueError(f"{test}: el fichero n.º {n} no es el final documentado {README_END[test]}")
    return files[:n]


def read_snapshot(path: Path) -> np.ndarray:
    """Matriz (n_muestras, n_canales) de float64."""
    return np.asarray(pd.read_csv(path, sep="\t", header=None, dtype=np.float64).to_numpy(), dtype=np.float64)


def load(path: Path, test: str, bearing: int) -> Recording:
    x = read_snapshot(path)
    if x.shape[1] != N_CHANNELS[test]:
        raise ValueError(f"{path.name}: {x.shape[1]} canales (se esperaban {N_CHANNELS[test]} en {test})")
    return Recording(x[:, CHANNEL[test][bearing]].copy(), FS,
                     {"test": test, "bearing": bearing, "file": path.name, "time": timestamp(path.name).isoformat(),
                      "rpm": RPM, "rpm_source": "nominal (Readme IMS)", "n": x.shape[0]})
