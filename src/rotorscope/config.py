"""Configuración de usuario (`rotorscope.toml`), validada con una dataclass.

Ejemplo (todas las claves son opcionales; las que faltan toman el valor por defecto):

    [rotorscope]
    alpha = 0.05       # límite de alarma del p-valor conformal
    window_s = 0.1     # duración de cada ventana (s)
    z_min = 25.0       # identificación: evidencia mínima (fijada con CWRU, PROTOCOL_v4)
    m_min = 5.0        # identificación: margen mínimo sobre el segundo defecto
    detector = "combo" # combo | rms | mahalanobis | env_sk
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, fields
from pathlib import Path

from rotorscope.api import DETECTORS, RotorscopeError


@dataclass(frozen=True)
class Config:
    alpha: float = 0.05
    window_s: float = 0.1
    z_min: float = 25.0
    m_min: float = 5.0
    detector: str = "combo"

    def __post_init__(self) -> None:
        if not 0 < self.alpha < 1:
            raise RotorscopeError(f"alpha = {self.alpha}: it must be between 0 and 1 (e.g. 0.05).")
        if not 0 < self.window_s <= 10:
            raise RotorscopeError(f"window_s = {self.window_s}: it must be between 0 and 10 s (e.g. 0.1).")
        if self.z_min <= 0 or self.m_min < 0:
            raise RotorscopeError(f"z_min = {self.z_min} and m_min = {self.m_min}: need z_min > 0, m_min ≥ 0.")
        if self.detector not in DETECTORS:
            raise RotorscopeError(f"detector = '{self.detector}': options {', '.join(DETECTORS)}.")

    @classmethod
    def from_toml(cls, path: str | Path) -> Config:
        p = Path(path)
        if not p.exists():
            raise RotorscopeError(f"The configuration file '{p}' does not exist.")
        try:
            data = tomllib.loads(p.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as e:
            raise RotorscopeError(f"{p}: invalid TOML ({e}).") from e
        table = data.get("rotorscope", data)
        allowed = {f.name: f.type for f in fields(cls)}
        unknown = set(table) - set(allowed)
        if unknown:
            raise RotorscopeError(f"{p}: unknown keys {sorted(unknown)}; valid: {sorted(allowed)}.")
        for k, v in table.items():
            ok = isinstance(v, str) if k == "detector" else isinstance(v, int | float) and not isinstance(v, bool)
            if not ok:
                raise RotorscopeError(f"{p}: '{k}' has an invalid type ({v!r}).")
        kw = {k: (v if k == "detector" else float(v)) for k, v in table.items()}
        return cls(**kw)  # type: ignore[arg-type]
