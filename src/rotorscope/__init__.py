"""Rotorscope: diagnóstico de maquinaria rotativa por vibración (alarmas calibradas, evidencia física, abstención).

API pública: `Baseline.fit`, `diagnose`, `Diagnosis`, `render_html`. CLI: `rotorscope --help`.
"""

__version__ = "0.1.0"

from rotorscope.api import (  # noqa: E402
    DETECTORS,
    Baseline,
    Diagnosis,
    RotorscopeError,
    Validity,
    check_validity,
    diagnose,
    n_cal_required,
)
from rotorscope.physics import BearingGeometry  # noqa: E402

__all__ = ["DETECTORS", "Baseline", "BearingGeometry", "Diagnosis", "RotorscopeError", "Validity", "__version__",
           "check_validity", "diagnose", "main", "n_cal_required"]


def main() -> None:
    from rotorscope.cli import app

    app()
