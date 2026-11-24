"""Utilidad mínima de los ejemplos: ejecuta la CLI (`python -m rotorscope`) mostrando el comando y su salida."""

from __future__ import annotations

import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # Windows: la salida lleva α, ±, →


def cli(*args: str, expect: int = 0) -> str:
    """Ejecuta `rotorscope ARGS`; falla si el código de salida no es `expect`. Devuelve stdout + stderr."""
    print("$ rotorscope " + " ".join(args))
    r = subprocess.run([sys.executable, "-m", "rotorscope", *args], capture_output=True, text=True, encoding="utf-8")
    out = r.stdout + r.stderr
    print(out)
    if r.returncode != expect:
        raise SystemExit(f"Esperaba código {expect} y salió {r.returncode}")
    return out
