"""Cargador de Paderborn sobre ficheros sintéticos con la estructura documentada (sin datos reales)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
import scipy.io as sio

from rotorscope.io import paderborn
from rotorscope.physics import defect_frequencies

CHANNELS = ["force", "phase_current_1", "phase_current_2", "speed", "temp_2_bearing_module", "torque", "vibration_1"]


def _write(path: Path, rpm: float = 1499.6, n: int = 256823, order: list[str] | None = None) -> np.ndarray:
    rng = np.random.default_rng(0)
    vib = rng.normal(size=n)
    data = {"force": np.full(16008, 1000.0), "phase_current_1": rng.normal(size=n),
            "phase_current_2": rng.normal(size=n),
            "speed": np.full(16008, rpm), "temp_2_bearing_module": np.full(5, 46.0), "torque": np.full(16008, 0.7),
            "vibration_1": vib}
    names = order or CHANNELS
    Y = np.empty((1, len(names)), dtype=[("Name", "O"), ("Data", "O"), ("Raster", "O")])
    for i, nm in enumerate(names):
        Y[0, i] = (np.array([nm]), data[nm].reshape(1, -1), np.array(["HostService"]))
    s = np.empty((1, 1), dtype=[("Info", "O"), ("X", "O"), ("Y", "O"), ("Description", "O")])
    s[0, 0] = (np.zeros((1, 1)), np.zeros((1, 1)), Y, np.zeros((1, 1)))
    sio.savemat(path, {path.stem: s})
    return vib


def test_load_reads_vibration_speed_and_metadata(tmp_path: Path) -> None:
    p = tmp_path / "N15_M07_F10_KA04_3.mat"
    vib = _write(p)
    r = paderborn.load(p)
    assert r.fs == 64000.0
    np.testing.assert_allclose(r.signal, vib)
    m = r.meta
    assert (m["code"], m["condition"], m["measurement"]) == ("KA04", "N15_M07_F10", 3)
    assert (m["damage"], m["component"], m["level"]) == ("real", "outer", 1)
    assert m["rpm"] == pytest.approx(1499.6) and m["rpm_source"] == "speed_channel"
    assert m["torque_Nm"] == pytest.approx(0.7) and m["force_N"] == pytest.approx(1000.0)


def test_channel_order_does_not_matter_and_bad_speed_falls_back(tmp_path: Path) -> None:
    p = tmp_path / "N09_M07_F10_K002_20.mat"
    _write(p, rpm=0.0, order=list(reversed(CHANNELS)))
    r = paderborn.load(p)
    assert r.meta["rpm"] == 900.0 and r.meta["rpm_source"] == "nominal"
    assert r.meta["damage"] == "healthy"


def test_find_files_and_bad_names(tmp_path: Path) -> None:
    sub = tmp_path / "KI16" / "KI16"
    sub.mkdir(parents=True)
    _write(sub / "N15_M01_F10_KI16_1.mat", n=1000)
    (sub / "KI16.pdf").write_bytes(b"%PDF")
    files = paderborn.find_files(tmp_path)
    assert list(files) == [("KI16", "N15_M01_F10", 1)]
    with pytest.raises(ValueError):
        paderborn.load(tmp_path / "otro_nombre.mat")


def test_codes_match_official_tables() -> None:
    assert len(paderborn.HEALTHY) == 6 and len(paderborn.ARTIFICIAL) == 12 and len(paderborn.REAL) == 14
    assert len(set(paderborn.ALL_CODES)) == 32
    assert all(paderborn.bearing_info(c)["damage"] == "artificial" for c in paderborn.ARTIFICIAL)
    assert {paderborn.bearing_info(c)["component"] for c in ("KB23", "KB24", "KB27")} == {"multiple"}
    with pytest.raises(KeyError):
        paderborn.bearing_info("KA02")


def test_geometry_defect_multiples() -> None:
    """6203 de las hojas de datos: 8 × 6,75 mm, 0°; primitivo 29,05 mm (IBU, MTK) o 28,55 mm (FAG)."""
    f = defect_frequencies(paderborn.geometry("K001"), 1.0)
    assert f["BPFO"] == pytest.approx(3.0706, abs=1e-3)
    assert f["BPFI"] == pytest.approx(4.9294, abs=1e-3)
    assert f["BSF"] == pytest.approx(2.0357, abs=1e-3)
    assert f["FTF"] == pytest.approx(0.3838, abs=1e-3)
    g = defect_frequencies(paderborn.geometry("KI16"), 1.0)  # FAG: BSF ≈ 2·f_eje
    assert g["BSF"] == pytest.approx(1.9966, abs=1e-3) and g["BPFO"] == pytest.approx(3.0543, abs=1e-3)
    assert paderborn.geometry("KI16").d_pitch == 28.55 and paderborn.geometry("KA01").d_pitch == 29.05
    assert all(paderborn.geometry(c).verified for c in paderborn.ALL_CODES)
    with pytest.raises(KeyError):
        paderborn.geometry("KX99")
