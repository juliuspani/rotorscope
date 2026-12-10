"""Geometría de rodamientos, frecuencias de defecto y evidencia física en el espectro de envolvente."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from rotorscope.dsp import Array

DEFECT_OF = {"BPFO": "outer", "BPFI": "inner", "BSF": "ball", "FTF": "cage"}
HARMONICS = (1, 2, 3)
FLOOR_HALF_WIDTH = 0.10  # suelo local: ±10 % alrededor de cada armónico
SHAFT_EXCLUSION_HZ = 0.5  # los picos a ±0,5 Hz de un armónico del eje no cuentan como evidencia de defecto


@dataclass(frozen=True)
class BearingGeometry:
    name: str
    n_balls: int
    d_ball: float
    d_pitch: float
    contact_angle_deg: float
    source: str
    verified: bool


def defect_frequencies(geom: BearingGeometry, f_shaft: float) -> dict[str, float]:
    """BPFO, BPFI, BSF (giro de la bola) y FTF en Hz."""
    r = geom.d_ball / geom.d_pitch * np.cos(np.deg2rad(geom.contact_angle_deg))
    return {
        "BPFO": geom.n_balls / 2 * (1 - r) * f_shaft,
        "BPFI": geom.n_balls / 2 * (1 + r) * f_shaft,
        "BSF": geom.d_pitch / (2 * geom.d_ball) * (1 - r**2) * f_shaft,
        "FTF": 0.5 * (1 - r) * f_shaft,
    }


@dataclass
class Peak:
    label: str
    f_expected: float
    f_found: float
    amplitude: float
    z: float
    usable: bool = True  # False si la línea se confunde con un armónico del eje (regla C1, PROTOCOL_v3)


@dataclass
class DefectEvidence:
    defect: str
    score: float
    peaks: list[Peak] = field(default_factory=list)
    sidebands: list[Peak] = field(default_factory=list)
    n_usable: int = len(HARMONICS)


def shaft_overlap(f_line: float, f_shaft: float, tol: float, k_max: int) -> bool:
    """Regla C1 (PROTOCOL_v3): la ventana de búsqueda ±tol·f_line contiene algún armónico k·f_eje (k = 1..k_max)."""
    return any(abs(f_line - k * f_shaft) <= tol * f_line for k in range(1, k_max + 1))


def physical_tolerance(k: int, sigma_f: float, df_bin: float) -> float:
    """Regla C1 revisada (PROTOCOL_v4, b): tol_k = max(2·Δf_bin, 3·k·σ_f) para el armónico k del eje."""
    return max(2.0 * df_bin, 3.0 * k * sigma_f)


def shaft_overlap_physical(f_line: float, f_shaft: float, sigma_f: float, df_bin: float, k_max: int) -> bool:
    """Regla C1 revisada: la línea está a ≤ tol_k de algún armónico k·f_eje (k = 1..k_max)."""
    return any(abs(f_line - k * f_shaft) <= physical_tolerance(k, sigma_f, df_bin) for k in range(1, k_max + 1))


def _peak_z(freqs: Array, spec: Array, target: float, tol: float, f_shaft: float, label: str) -> Peak:
    """Mayor pico en ±tol·target (excluyendo ±0,5 Hz alrededor de los armónicos del eje) frente al suelo local
    (mediana y MAD de los bins en ±10 % del objetivo, fuera de la ventana de búsqueda)."""
    near_shaft = np.abs(freqs - np.round(freqs / f_shaft) * f_shaft) <= SHAFT_EXCLUSION_HZ
    dist = np.abs(freqs - target)
    win = (dist <= tol * target) & ~near_shaft
    ring = (dist <= FLOOR_HALF_WIDTH * target) & (dist > tol * target)
    if not win.any() or ring.sum() < 5:
        return Peak(label, target, float("nan"), float("nan"), float("nan"))
    i = np.flatnonzero(win)[np.argmax(spec[win])]
    floor = spec[ring]
    med = float(np.median(floor))
    mad = float(np.median(np.abs(floor - med))) * 1.4826
    z = (float(spec[i]) - med) / mad if mad > 0 else float("nan")
    return Peak(label, target, float(freqs[i]), float(spec[i]), z)


def evidence(env_spectrum: Array, freqs: Array, f_shaft: float, geom: BearingGeometry,
             tol: float = 0.02, shaft_k_max: int = 0, sigma_f: float | None = None) -> dict[str, DefectEvidence]:
    """Evidencia por defecto: score = media de los z de los armónicos 1–3 de su frecuencia característica.

    Con shaft_k_max > 0 (regla C1, PROTOCOL_v3) las líneas cuya ventana de búsqueda contiene un armónico k·f_eje
    (k = 1..shaft_k_max) no cuentan: el score es la media de los z de las líneas utilizables (NaN si no queda ninguna).
    Con sigma_f (regla C1 revisada, PROTOCOL_v4) el solape se decide con la tolerancia física
    tol_k = max(2·Δf_bin, 3·k·σ_f) en lugar del ±tol·f_line fijo; Δf_bin = resolución de ``freqs``.
    Bandas laterales (se calculan y se guardan en `sidebands`, pero ni entran en el score ni se muestran;
    ISSUES 5): BPFI ± f_eje y BSF ± FTF en el primer armónico.
    """
    f = defect_frequencies(geom, f_shaft)
    out: dict[str, DefectEvidence] = {}
    for name, defect in DEFECT_OF.items():
        peaks = [_peak_z(freqs, env_spectrum, k * f[name], tol, f_shaft, f"{k}×{name}") for k in HARMONICS]
        df_bin = float(freqs[1] - freqs[0])
        for p in peaks:
            if shaft_k_max <= 0:
                continue
            if sigma_f is None:
                p.usable = not shaft_overlap(p.f_expected, f_shaft, tol, shaft_k_max)
            else:
                p.usable = not shaft_overlap_physical(p.f_expected, f_shaft, sigma_f, df_bin, shaft_k_max)
        zs = [p.z for p in peaks if p.usable]
        score = float(np.mean(zs)) if zs and np.all(np.isfinite(zs)) else float("nan")
        side: list[Peak] = []
        if name in ("BPFI", "BSF"):
            delta = f_shaft if name == "BPFI" else f["FTF"]
            side = [_peak_z(freqs, env_spectrum, f[name] + s * delta, tol, f_shaft, f"{name}{'+' if s > 0 else '-'}")
                    for s in (-1, 1)]
        out[defect] = DefectEvidence(defect, score, peaks, side, len(zs))
    return out


def rpm_uncertain(geom: BearingGeometry, f_shaft: float, sigma_f: float, df_bin: float, shaft_k_max: int = 10) -> bool:
    """Paso 7 (PROTOCOL.md §S7): con la incertidumbre σ_f de la velocidad, ¿se solapan las bandas de dos defectos
    distintos, o de un defecto y un armónico del eje?

    Banda de una línea que está en h·f_eje (h = k·múltiplo del defecto, o k para el armónico k del eje):
    h·f̂ ± tol, con tol = max(2·Δf_bin, 3·h·σ_f) (tolerancia física de PROTOCOL_v4). Solo cuenta un solape que aparece
    POR la incertidumbre: los pares que ya se solapan con σ_f = 0 son coincidencias geométricas (de eso se ocupa
    shaft_harmonic_overlap). σ_f no finito → True."""
    if not np.isfinite(sigma_f):
        return True
    mult = defect_frequencies(geom, 1.0)
    lines = [(name, k * mult[name]) for name in DEFECT_OF for k in HARMONICS]
    shaft = [("shaft", float(k)) for k in range(1, shaft_k_max + 1)]

    def overlap(a: float, b: float, s: float) -> bool:
        return abs(a - b) * f_shaft <= max(2 * df_bin, 3 * a * s) + max(2 * df_bin, 3 * b * s)

    for i, (na, ha) in enumerate(lines):
        for nb, hb in lines[i + 1 :] + shaft:
            if na != nb and overlap(ha, hb, sigma_f) and not overlap(ha, hb, 0.0):
                return True
    return False
