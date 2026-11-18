"""Cargadores de datos → (signal, fs, meta)."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray


@dataclass
class Recording:
    signal: NDArray[np.float64]
    fs: float
    meta: dict[str, object] = field(default_factory=dict)  # bearing_id, model, state, fault_type, rpm, ...
