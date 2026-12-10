"""Identificación del defecto con abstención explícita. Sin probabilidades: defecto + evidencia, o ABSTAIN + motivos."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from rotorscope.dsp import Array
from rotorscope.physics import BearingGeometry, DefectEvidence, defect_frequencies

ABSTAIN = "ABSTAIN"
REASONS = ("no_alarm", "rpm_missing", "geometry_unverified", "fs_insufficient", "clipping", "weak_evidence",
           "ambiguous", "geometry_ambiguous", "shaft_harmonic_overlap", "rpm_uncertain",
           "envelope_range")


@dataclass(frozen=True)
class Policy:
    z_min: float
    m_min: float
    clip_fraction: float = 1e-4  # fracción de muestras EXACTAMENTE en max|x| a partir de la cual hay clipping
    overlap_rule: str = "none"  # regla C1 (PROTOCOL_v3): "any" (principal) o "exclude" (secundaria)


@dataclass
class Diagnosis:
    defect: str
    reasons: list[str] = field(default_factory=list)
    ranking: dict[str, list[tuple[str, float]]] = field(default_factory=dict)  # geometría → [(defecto, score)]


def is_clipped(x: Array, frac: float) -> bool:
    """Clipping = meseta en el valor extremo: más de frac·N muestras exactamente iguales a max|x|."""
    a = np.abs(np.asarray(x))
    return bool(np.mean(a == a.max()) > frac)


def _rank(ev: dict[str, DefectEvidence], drop_unusable: bool = False) -> list[tuple[str, float]]:
    items = [(d, e.score if np.isfinite(e.score) else -np.inf) for d, e in ev.items()
             if not (drop_unusable and e.n_usable == 0)]
    return sorted(items, key=lambda t: t[1], reverse=True)


def identify(evidence_by_geom: dict[str, dict[str, DefectEvidence]], geoms: dict[str, BearingGeometry],
             policy: Policy, *, alarm: bool, rpm: float | None, fs: float, clipped: bool,
             rpm_uncertain: bool = False) -> Diagnosis:
    """Aplica la política. Con varias geometrías candidatas solo diagnostica si TODAS superan los umbrales y
    coinciden en el defecto; si alguna supera los umbrales pero no hay acuerdo → geometry_ambiguous.

    Regla C1 (PROTOCOL_v3): con overlap_rule="any", si algún defecto se queda sin líneas utilizables (todas
    confundidas con armónicos del eje) → shaft_harmonic_overlap. Con "exclude", esos defectos salen del ranking y solo
    se abstiene por ese motivo si no queda ninguno."""
    reasons: list[str] = []
    if not alarm:
        reasons.append("no_alarm")
    if rpm is None or not np.isfinite(rpm):
        reasons.append("rpm_missing")
    if not geoms or any(not g.verified for g in geoms.values()):
        reasons.append("geometry_unverified")
    if rpm is not None and np.isfinite(rpm) and geoms:
        bpfi = max(defect_frequencies(g, rpm / 60.0)["BPFI"] for g in geoms.values())
        if fs / 2 < 3 * bpfi:
            reasons.append("fs_insufficient")
    if clipped:
        reasons.append("clipping")
    if rpm_uncertain:  # Paso 7: la incertidumbre de la velocidad solapa bandas de defectos o del eje
        reasons.append("rpm_uncertain")
    unusable = any(e.n_usable == 0 for ev in evidence_by_geom.values() for e in ev.values())
    if policy.overlap_rule == "any" and unusable:
        reasons.append("shaft_harmonic_overlap")
    ranking = {name: _rank(ev, policy.overlap_rule == "exclude") for name, ev in evidence_by_geom.items()}
    if policy.overlap_rule == "exclude" and any(not r for r in ranking.values()):
        reasons.append("shaft_harmonic_overlap")
        return Diagnosis(ABSTAIN, reasons, ranking)
    passing: dict[str, str] = {}
    weak = ambiguous = False
    for name, r in ranking.items():
        d1, s1 = r[0]
        s2 = r[1][1] if len(r) > 1 else -np.inf
        if s1 < policy.z_min:
            weak = True
        elif s1 - s2 < policy.m_min:
            ambiguous = True
        else:
            passing[name] = d1
    if not passing:
        reasons += ["weak_evidence"] * weak + ["ambiguous"] * ambiguous
    elif len(passing) < len(ranking) or len(set(passing.values())) > 1:
        reasons.append("geometry_ambiguous")
    if reasons:
        return Diagnosis(ABSTAIN, reasons, ranking)
    return Diagnosis(next(iter(passing.values())), [], ranking)


def _mean_ignoring_nan(values: list[float]) -> float:
    """Como np.nanmean, pero NaN sin RuntimeWarning cuando todos son NaN (ISSUES 20)."""
    arr = np.asarray(values, dtype=np.float64)
    arr = arr[~np.isnan(arr)]
    return float(arr.mean()) if arr.size else float("nan")


def always_diagnose(evidence_by_geom: dict[str, dict[str, DefectEvidence]]) -> str:
    """Referencia sin abstención: el defecto con mayor score medio entre geometrías."""
    defects = list(next(iter(evidence_by_geom.values())))
    mean = {d: _mean_ignoring_nan([ev[d].score for ev in evidence_by_geom.values()]) for d in defects}
    return max(defects, key=lambda d: mean[d] if np.isfinite(mean[d]) else -np.inf)
