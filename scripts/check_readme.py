"""Comprueba README.md y docs/README.es.md: enlaces e imágenes locales existen, y cada número decimal fuera de los
bloques de código está en BENCHMARK.md (regla del Paso 11: ningún número que no esté en BENCHMARK.md).

Uso: uv run python scripts/check_readme.py      (sale con error si algo falla)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [ROOT / "README.md", ROOT / "docs" / "README.es.md", *sorted((ROOT / "docs" / "presentation").glob("*.md"))]
LINK = re.compile(r"""(?:\]\(|src="|srcset="|href=")([^)"#\s]+)""")
NUM = re.compile(r"(?<![\w.,/-])\d+[.,]\d+(?![\w.,/])")
# Cifras que no son resultados: versiones, intervalos de ventana y configuración (con su motivo).
NOT_RESULTS = {"3.11", "3.12", "0.1", "0,1", "1.2.0"}
IMG = re.compile(r"<img[^>]*>", re.S)
MD_IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
MAX_IMG_KB = 500  # Paso 14: imágenes del README < 500 KB (salvo el GIF de la demo)


def prose(text: str) -> str:
    """Texto sin bloques de código, sin código en línea, sin URLs y sin rutas de ficheros."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"https?://\S+", "", text)
    return re.sub(r"\]\([^)]*\)|(?:src|srcset|href)=\"[^\"]*\"", "", text)  # el texto alternativo sí se comprueba


REPO_BLOB = "https://github.com/juliuspani/rotorscope/blob/main/"
REPO_PREFIXES = (REPO_BLOB, "https://github.com/juliuspani/rotorscope/tree/main/",
                 "https://raw.githubusercontent.com/juliuspani/rotorscope/main/")


def repo_path(target: str) -> Path | None:
    """Fichero local al que apunta un enlace absoluto a este repositorio (rama main), o None si no lo es (ISSUES 14)."""
    for prefix in REPO_PREFIXES:
        if target.startswith(prefix):
            return ROOT / target[len(prefix):]
    return None


def main() -> None:
    bench = set(NUM.findall((ROOT / "BENCHMARK.md").read_text(encoding="utf-8")))  # números exactos, no subcadenas
    errors: list[str] = []
    for f in FILES:
        text = f.read_text(encoding="utf-8")
        for target in LINK.findall(text):
            own = repo_path(target)
            if own is not None:
                if not own.exists():
                    errors.append(f"{f.name}: enlace o imagen rota → {target}")
                continue
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if f == ROOT / "README.md":  # es la descripción del paquete: en PyPI un enlace relativo no funciona
                errors.append(f"{f.name}: enlace relativo (en PyPI no funciona; usa {REPO_BLOB}…) → {target}")
            if not (f.parent / target).resolve().exists():
                errors.append(f"{f.name}: enlace o imagen rota → {target}")
        imgs = [(re.search(r'alt="([^"]*)"', tag), re.search(r'src="([^"]+)"', tag)) for tag in IMG.findall(text)]
        imgs += [(alt, src) for alt, src in ((m, m) for m in MD_IMG.finditer(text))]
        for alt, src in imgs:
            alt_txt = alt.group(1) if alt is not None else ""
            path = src.group(2 if src.re is MD_IMG else 1) if src is not None else ""
            if not alt_txt.strip():
                errors.append(f"{f.name}: imagen sin texto alternativo → {path or '?'}")
            own = repo_path(path)
            local = own if own is not None else f.parent / path
            if path and (own is not None or not path.startswith("http")) and local.exists() \
                    and local.suffix.lower() != ".gif":
                kb = local.stat().st_size / 1024
                if kb >= MAX_IMG_KB:
                    errors.append(f"{f.name}: imagen de {kb:.0f} KB (≥ {MAX_IMG_KB} KB) → {path}")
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
          "BENCHMARK.md; imágenes < 500 KB (salvo el GIF) y con texto alternativo")


if __name__ == "__main__":
    main()
