"""Estimador de la frecuencia del eje, tolerancia física de C1 (PROTOCOL_v4) y persistencia por ventana."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from rotorscope.bench.persist import merge_windows, read_per_window, split_windows, write_per_window
from rotorscope.physics import evidence, physical_tolerance, shaft_overlap, shaft_overlap_physical
from rotorscope.speed import estimate_shaft_frequency


def _tone(f: float, fs: float, dur: float, noise: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * fs)) / fs
    return np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) + noise * rng.normal(size=t.size)


@pytest.mark.parametrize(("f_true", "fs", "f_ref"), [(29.27, 12000.0, 29.5), (24.93, 64000.0, 25.0),
                                                     (14.96, 42000.0, 15.2)])
def test_estimate_recovers_known_speed(f_true: float, fs: float, f_ref: float) -> None:
    est = estimate_shaft_frequency(_tone(f_true, fs, 4.0, 1.0, 1), fs, f_ref, seed=3)
    assert abs(est.f_hat - f_true) < 0.02
    assert 0 < est.sigma_f < 0.1 and est.n_segments == 4 and not est.at_edge


def test_estimate_is_deterministic_and_sigma_grows_with_noise() -> None:
    x_lo, x_hi = _tone(25.0, 12000.0, 10.0, 0.5, 2), _tone(25.0, 12000.0, 10.0, 8.0, 2)
    a = estimate_shaft_frequency(x_lo, 12000.0, 25.3, seed=7)
    assert a == estimate_shaft_frequency(x_lo, 12000.0, 25.3, seed=7)
    assert estimate_shaft_frequency(x_hi, 12000.0, 25.3, seed=7).sigma_f > a.sigma_f


def test_search_is_limited_to_five_percent() -> None:
    """Un tono fuerte fuera de ±5 % no se elige; el máximo cae en el borde y se marca."""
    est = estimate_shaft_frequency(_tone(30.0, 12000.0, 4.0, 0.01, 0), 12000.0, 25.0, seed=0)
    assert 23.75 <= est.f_hat <= 26.25 and est.at_edge


def test_physical_tolerance_formula() -> None:
    assert physical_tolerance(1, 0.01, 0.25) == pytest.approx(0.5)  # domina 2·Δf_bin
    assert physical_tolerance(10, 0.05, 0.25) == pytest.approx(1.5)  # domina 3·k·σ_f
    # BSF de Paderborn a 1500 rpm: 2,036·25 = 50,9 Hz, a 0,9 Hz de 2·f_eje
    assert not shaft_overlap_physical(50.9, 25.0, 0.01, 0.25, 10)
    assert shaft_overlap(50.9, 25.0, 0.02, 10)  # con el 2 % fijo sí se solapa
    assert shaft_overlap_physical(50.9, 25.0, 0.2, 0.25, 10)  # con σ_f grande también


def test_evidence_uses_physical_rule_when_sigma_given() -> None:
    from rotorscope.io import paderborn

    freqs = np.arange(0, 1000, 0.25)
    spec = np.random.default_rng(0).random(freqs.size)
    ev_fixed = evidence(spec, freqs, 25.0, paderborn.GEOMETRY, 0.02, 10)
    ev_phys = evidence(spec, freqs, 25.0, paderborn.GEOMETRY, 0.02, 10, sigma_f=0.01)
    assert ev_fixed["ball"].n_usable == 0  # 2 %: las tres líneas de BSF caen sobre 2, 4 y 6·f_eje
    assert ev_phys["ball"].n_usable == 3
    assert ev_phys["outer"].n_usable == 3 and ev_phys["inner"].n_usable == 3


def test_per_window_roundtrip(tmp_path: Path) -> None:
    m = {"verdict": "X", "det": {"A": {"units": {"rms": [
        {"unit": "u1", "labels": {"healthy": {"p": [0.5, 0.25], "score": [1.0, 2.0], "p_median": 0.375}}}]}}}}
    new, df = split_windows(m)
    assert "p" not in new["det"]["A"]["units"]["rms"][0]["labels"]["healthy"]
    assert len(df) == 2 and set(df["method"]) == {"rms"}
    write_per_window(df, tmp_path / "pw.parquet")
    assert merge_windows(new, read_per_window(tmp_path / "pw.parquet")) == m
