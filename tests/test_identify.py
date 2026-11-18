from dataclasses import replace

import numpy as np
import pytest

from rotorscope.dsp import envelope_spectrum
from rotorscope.identify import ABSTAIN, Policy, always_diagnose, identify, is_clipped
from rotorscope.io import cwru, ottawa
from rotorscope.physics import DefectEvidence, defect_frequencies, evidence

GEOM = ottawa.GEOMETRIES["6203ZZ"]
POLICY = Policy(z_min=25.0, m_min=5.0)


def _ev(scores: dict[str, float]) -> dict[str, DefectEvidence]:
    return {d: DefectEvidence(d, s) for d, s in scores.items()}


STRONG = _ev({"outer": 60.0, "inner": 10.0, "ball": 5.0, "cage": 2.0})
OK_KW = {"alarm": True, "rpm": 1800.0, "fs": 42000.0, "clipped": False}


def test_defect_frequencies_match_cwru_published_multiples():
    f = defect_frequencies(cwru.GEOMETRY, 1.0)
    assert abs(f["BPFO"] - 3.5848) < 1e-3 and abs(f["BPFI"] - 5.4152) < 1e-3 and abs(f["FTF"] - 0.39828) < 1e-3
    assert abs(2 * f["BSF"] - 4.7135) < 1e-3


def test_evidence_finds_synthetic_bpfo():
    fs, f_shaft, dur = 12000.0, 30.0, 10.0
    bpfo = defect_frequencies(GEOM, f_shaft)["BPFO"]
    t = np.arange(int(fs * dur)) / fs
    rng = np.random.default_rng(0)
    x = 0.3 * rng.normal(size=t.size) + 0.2 * np.sin(2 * np.pi * f_shaft * t)
    for t0 in np.arange(0, dur, 1 / bpfo):  # impactos que excitan una resonancia a 3 kHz
        i = int(t0 * fs)
        n = min(120, t.size - i)
        x[i:i + n] += np.exp(-np.arange(n) / 20) * np.sin(2 * np.pi * 3000 * np.arange(n) / fs)
    f, a = envelope_spectrum(x, fs, (2000.0, 4000.0))
    ev = evidence(a, f, f_shaft, GEOM)
    ranked = sorted(ev, key=lambda d: ev[d].score, reverse=True)
    assert ranked[0] == "outer"
    assert ev["outer"].score > 25 and ev["outer"].score - ev[ranked[1]].score > 5
    assert all(abs(p.f_found - p.f_expected) <= 0.02 * p.f_expected for p in ev["outer"].peaks)


def test_diagnoses_when_all_conditions_hold():
    d = identify({"a": STRONG}, {"a": GEOM}, POLICY, **OK_KW)
    assert d.defect == "outer" and d.reasons == []


@pytest.mark.parametrize(("kw", "reason"), [
    ({"alarm": False}, "no_alarm"),
    ({"rpm": None}, "rpm_missing"),
    ({"fs": 100.0}, "fs_insufficient"),
    ({"clipped": True}, "clipping"),
])
def test_each_context_reason_abstains(kw, reason):
    d = identify({"a": STRONG}, {"a": GEOM}, POLICY, **{**OK_KW, **kw})
    assert d.defect == ABSTAIN and reason in d.reasons


def test_weak_and_ambiguous_evidence():
    weak = _ev({"outer": 20.0, "inner": 3.0, "ball": 1.0, "cage": 0.0})
    amb = _ev({"outer": 60.0, "inner": 57.0, "ball": 1.0, "cage": 0.0})
    assert identify({"a": weak}, {"a": GEOM}, POLICY, **OK_KW).reasons == ["weak_evidence"]
    assert identify({"a": amb}, {"a": GEOM}, POLICY, **OK_KW).reasons == ["ambiguous"]


def test_geometry_ambiguous_when_candidates_disagree_or_one_fails():
    other = _ev({"inner": 60.0, "outer": 10.0, "ball": 5.0, "cage": 2.0})
    weak = _ev({"outer": 20.0, "inner": 3.0, "ball": 1.0, "cage": 0.0})
    geoms = {"a": GEOM, "b": ottawa.GEOMETRIES["FAFNIR_203KD"]}
    assert identify({"a": STRONG, "b": other}, geoms, POLICY, **OK_KW).reasons == ["geometry_ambiguous"]
    assert identify({"a": STRONG, "b": weak}, geoms, POLICY, **OK_KW).reasons == ["geometry_ambiguous"]
    assert identify({"a": STRONG, "b": STRONG}, geoms, POLICY, **OK_KW).defect == "outer"


def test_unverified_geometry_never_diagnoses():
    unverified = replace(GEOM, verified=False)
    for scores in (STRONG, _ev({"cage": 500.0, "inner": 0.0, "outer": 0.0, "ball": 0.0})):
        d = identify({"a": scores}, {"a": unverified}, Policy(0.0, 0.0), **OK_KW)
        assert d.defect == ABSTAIN and "geometry_unverified" in d.reasons


def test_clipping_detector_and_always_diagnose():
    x = np.sin(np.linspace(0, 200, 20000))
    assert not is_clipped(x, 1e-4)
    assert is_clipped(np.clip(x, -0.5, 0.5), 1e-4)
    assert always_diagnose({"a": STRONG, "b": _ev({"outer": 0.0, "inner": 40.0, "ball": 0.0, "cage": 0.0})}) == "outer"
