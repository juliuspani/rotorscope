"""Paso 8: cargadores de drones (ficheros sintéticos con el formato de cada fuente) y partición por unidad."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
import scipy.io as sio

from rotorscope.io.drones import dronepropb, padre, segment_partition, split_units, uavfd


def test_split_units_never_mixes_a_flight() -> None:
    """Ningún vuelo/experimento puede tener segmentos en dos particiones (PROTOCOL_DRONES.md)."""
    units = [f"flight{i}" for i in range(13)]
    segs = [u for u in units for _ in range(50)]  # 50 segmentos por vuelo
    a = split_units(units, {"fit": 0.5, "cal": 0.25, "test": 0.25}, seed=3)
    parts = segment_partition(segs, a)
    by_unit: dict[str, set[str]] = {}
    for u, p in zip(segs, parts, strict=True):
        by_unit.setdefault(u, set()).add(p)
    assert all(len(p) == 1 for p in by_unit.values()) and set(by_unit) == set(units)
    assert set(a.values()) == {"fit", "cal", "test"}
    assert a == split_units(units, {"fit": 0.5, "cal": 0.25, "test": 0.25}, seed=3)  # determinista
    with pytest.raises(ValueError, match="sin partición"):
        segment_partition(["otro"], a)
    with pytest.raises(ValueError, match="sumar 1"):
        split_units(units, {"a": 0.5}, seed=0)


def test_padre_bebop_hex(tmp_path: Path) -> None:
    raw = np.array([[1000, -2000, 2048, 3277, -32768, 0] * 4, [0] * 24], dtype=">i2")
    p = tmp_path / "Bebop2_16g_1kdps_raw_1020.csv"
    p.write_text("\n".join(r.tobytes().hex() for r in raw) + "\n", encoding="ascii")
    r = padre.load(p)
    assert r.vehicle == "padre-bebop2" and not r.healthy and r.fault["rotors"] == ["A", "C"]
    assert r.fault["type_by_rotor"] == {"A": "chipped_edge", "C": "bent_tip"}
    assert r.signals["imuA.acc_z"][0] == pytest.approx(2048.5 * 16 / 32768)
    assert r.signals["imuD.gyr_y"][0] == pytest.approx(-32767.5 * 1000 / 32768)
    assert r.fs["imuB"] == 500.0 and len(r.signals) == 24


def test_padre_solo_range(tmp_path: Path) -> None:
    p = tmp_path / "Solo_ACCEL_16g_GYRO_2kdps_range_0000.csv"
    hdr = ",".join(f"{r}_{s}" for r in "ABCD" for s in ("aX", "aY", "aZ", "gX", "gY", "gZ"))
    p.write_text(hdr + "\n" + "\n".join(",".join(["0.5"] * 24) for _ in range(5)) + "\n", encoding="ascii")
    r = padre.load(p)
    assert r.healthy and r.unit == "solo_0000" and r.signals["imuC.gyr_x"].tolist() == [0.5] * 5


def test_uavfd_mat(tmp_path: Path) -> None:
    n = 400
    t = np.cumsum(np.full(n, 2600.0))
    imu = np.column_stack([np.arange(n), t, np.zeros(n), (np.ones((6, n)) * np.arange(6)[:, None]).T, np.zeros((n, 7))])
    esc = np.column_stack([np.arange(10), np.linspace(0, 1e6, 10), np.zeros(10), np.full(10, 5400.0),
                           np.zeros((10, 7))])
    imu_lab = np.array([["LineNo"], ["TimeUS"], ["I"], ["GyrX"], ["GyrY"], ["GyrZ"], ["AccX"], ["AccY"], ["AccZ"],
                        ["EG"], ["EA"], ["T"], ["GH"], ["AH"], ["GHz"], ["AHz"]], dtype=object)
    esc_lab = np.array([["LineNo"], ["TimeUS"], ["Instance"], ["RPM"], ["RawRPM"], ["Volt"], ["Curr"], ["Temp"],
                        ["CTot"], ["MotTemp"], ["Err"]], dtype=object)
    d = {"IMU_label": imu_lab, "ESC_label": esc_lab} | {f"IMU_{i}": imu for i in range(3)} | {
        f"ESC_{i}": esc for i in range(6)}
    sio.savemat(tmp_path / "FAULT_M3_10.mat", d)
    r = uavfd.load(tmp_path / "FAULT_M3_10.mat")
    assert r.fault == {"rotors": [3], "type": "chipped_blade", "severity_pct": 10} and not r.healthy
    assert r.fs["imu0"] == pytest.approx(1e6 / 2600) and r.signals["imu2.acc_y"][0] == 4.0
    assert r.motor_rpm["esc5"][1][0] == 5400.0


def test_dronepropb_mat(tmp_path: Path) -> None:
    acc = {"DATE": "25-Sep-2024", "samplingRate": np.uint16(10000), "t": np.arange(2000) / 1e4,
           "Vib_Data": np.ones(2000)}
    imu = {"t": np.arange(200) / 1e3, "Vib_Data": np.zeros((3, 200)), "samplingRate": np.uint16(1000)}
    sio.savemat(tmp_path / "F0_SV0_SP2_C1_R3.mat", {"AccData": acc, "IMUData": imu, "BatteryVolt": np.full(200, 16.)})
    r = dronepropb.load(tmp_path / "F0_SV0_SP2_C1_R3.mat")
    assert r.healthy and r.vehicle == "dronepropb-C1" and r.meta["speed_code"] == 2 and r.meta["repetition"] == "3"
    assert r.fs == {"piezo": 10000.0, "imu": 1000.0, "battery": 1000.0} and r.meta["codes_verified"] is False
    sio.savemat(tmp_path / "F2_SV3_SP1_C2.mat", {"AccData": acc})
    f = dronepropb.load(tmp_path / "F2_SV3_SP1_C2.mat")
    assert not f.healthy and f.fault["rotors"] == "unknown" and "imu" not in f.fs
