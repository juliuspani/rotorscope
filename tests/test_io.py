from pathlib import Path

import numpy as np
import pytest
import scipy.io as sio

from rotorscope.io import cwru, ottawa


def test_ottawa_names_and_columns(tmp_path: Path):
    n = 42000
    # Formato real: variable con el nombre del fichero; velocidad y carga como escalar en la fila 0.
    data = np.column_stack([np.random.default_rng(0).normal(size=n), np.zeros(n), np.zeros(n), np.zeros(n),
                            np.zeros(n)])
    data[0, 2], data[0, 3] = 1748.0, 400.0
    for name in ["H_6_0", "O_6_1", "O-6-2"]:  # guion bajo (real) y guion (artículo)
        sio.savemat(tmp_path / f"{name}.mat", {name.replace("-", "_"): data})
    files = ottawa.find_files(tmp_path)
    assert set(files) == {(6, 0), (6, 1), (6, 2)}
    h, f = ottawa.load(files[(6, 0)]), ottawa.load(files[(6, 2)])
    assert h.fs == 42000.0 and len(h.signal) == n
    assert h.meta["state"] == "healthy" and h.meta["fault_type"] == "none"
    assert f.meta["state"] == "faulty" and f.meta["fault_type"] == "outer"
    assert f.meta["rpm"] == 1748.0 and f.meta["rpm_source"] == "speed_channel" and f.meta["load_N"] == 400.0
    assert f.meta["model"] == "unknown" and f.meta["model_verified"] is False


def test_ottawa_rejects_bad_name(tmp_path: Path):
    p = tmp_path / "X-1-0.mat"
    sio.savemat(p, {"x": np.zeros((10, 5))})
    with pytest.raises(ValueError):
        ottawa.load(p)


def test_cwru_variable_selection_and_normal_resampling(tmp_path: Path):
    # 99.mat real contiene también X098_*: el cargador debe usar la variable de su número.
    sio.savemat(tmp_path / "99.mat", {"X098_DE_time": np.zeros((4800, 1)), "X099_DE_time": np.ones((4800, 1))})
    r = cwru.load(tmp_path / "99.mat", "normal", 2)
    assert len(r.signal) == 1200 and np.allclose(r.signal[100:-100], 1.0)  # 48 kHz → 12 kHz
    assert r.meta["rpm"] == 1750.0 and r.meta["rpm_source"] == "nominal"
    sio.savemat(tmp_path / "130.mat", {"X130_DE_time": np.zeros((1200, 1)), "X130RPM": np.array([[1797]])})
    r = cwru.load(tmp_path / "130.mat", "OR007", 0)
    assert r.meta["fault_type"] == "outer" and r.meta["rpm"] == 1797.0 and len(r.signal) == 1200
