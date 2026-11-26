"""Comprueba README.md y docs/README.es.md: enlaces e imágenes locales existen, y cada número decimal fuera de los
bloques de código está en BENCHMARK.md (regla del Paso 11: ningún número que no esté en BENCHMARK.md).

Uso: uv run python scripts/check_readme.py      (sale con error si algo falla)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [ROOT / "README.md", ROOT / "docs" / "README.es.md"]
LINK = re.compile(r"""(?:\]\(|src="|srcset="|href=")([^)"#\s]+)""")
NUM = re.compile(r"(?<![\w.,/-])\d+[.,]\d+(?![\w.,/])")
# Cifras que no son resultados: versiones, intervalos de ventana y configuración (con su motivo).
NOT_RESULTS = {"3.11", "3.12", "0.1", "0,1", "1.2.0"}


def prose(text: str) -> str:
    """Texto sin bloques de código, sin código en línea, sin URLs y sin rutas de ficheros."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"https?://\S+", "", text)
    return re.sub(r"\]\([^)]*\)|(?:src|srcset|href)=\"[^\"]*\"", "", text)  # el texto alternativo sí se comprueba


def main() -> None:
    bench = set(NUM.findall((ROOT / "BENCHMARK.md").read_text(encoding="utf-8")))  # números exactos, no subcadenas
    errors: list[str] = []
    for f in FILES:
        text = f.read_text(encoding="utf-8")
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if not (f.parent / target).resolve().exists():
                errors.append(f"{f.name}: enlace o imagen rota → {target}")
        for n in NUM.findall(prose(text)):
            if n in NOT_RESULTS:
                continue
            comma = n.replace(".", ",")
            if comma not in bench and n not in bench:
                errors.append(f"{f.name}: el número {n} no está en BENCHMARK.md")
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print(f"OK: {', '.join(f.name for f in FILES)} — enlaces e imágenes locales existen y sus números están en "
          "BENCHMARK.md")


if __name__ == "__main__":
    main()
