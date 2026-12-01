"""API pública, validez, n_cal, informe HTML, configuración, lectura de ficheros y CLI (señales sintéticas)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import scipy.io as sio
from scipy.io import wavfile
from typer.testing import CliRunner

from rotorscope import Baseline, Diagnosis, RotorscopeError, check_validity, diagnose, n_cal_required
from rotorscope.api import REDUCED_HINT, recording_p, reduced_hint
from rotorscope.cli import app, bearing_from
from rotorscope.config import Config
from rotorscope.io import cwru
from rotorscope.io.files import read_signal
from rotorscope.physics import defect_frequencies
from rotorscope.report import pct, render_html

FS = 20000.0
RPM = 1800.0
GEOM = cwru.GEOMETRY


def healthy(seconds: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.arange(int(seconds * FS)) / FS
    return rng.normal(0, 1, len(t)) + 0.3 * np.sin(2 * np.pi * RPM / 60 * t)


def faulty(seconds: float, seed: int) -> np.ndarray:
    """Impactos en la pista exterior (BPFO) que excitan una resonancia de 6 kHz."""
    x = healthy(seconds, seed)
    bpfo = defect_frequencies(GEOM, RPM / 60)["BPFO"]
    n = len(x)
    imp = np.zeros(n)
    imp[(np.arange(0, seconds, 1 / bpfo) * FS).astype(int)] = 1.0
    tt = np.arange(int(0.004 * FS)) / FS
    ring = np.exp(-tt * 1500) * np.sin(2 * np.pi * 6000 * tt)
    return x + 4.0 * np.convolve(imp, ring)[:n]


@pytest.fixture(scope="module")
def base() -> Baseline:
    return Baseline.fit([healthy(15, 1), healthy(15, 2)], FS, rpm=RPM, load=400.0, asset_id="m1")


def test_n_cal_required_and_recording_p() -> None:
    assert n_cal_required("combo", 0.05) == 120
    assert n_cal_required("rms", 0.05) == 40
    assert n_cal_required("combo", 0.01) == 600
    assert recording_p(np.array([0.01] * 5 + [0.5] * 5)) == pytest.approx(0.02)
    assert recording_p(np.array([0.3, 0.6, 0.9])) == pytest.approx(1.0)  # 2·0,6 truncado a 1


def test_fit_baseline(base: Baseline) -> None:
    assert base.n_fit == 150 and base.n_cal == 150
    assert base.detectors == ["combo", "rms", "mahalanobis", "env_sk"]
    assert base.rpms == (RPM, RPM) and base.asset_id == "m1"


def test_healthy_and_faulty(base: Baseline) -> None:
    h = diagnose(healthy(2, 9), FS, base, rpm=RPM, load=400.0, asset_id="m1", bearing=GEOM)
    assert not h.alarm and h.state == "healthy" and h.validity == "verified"
    assert h.abstain_reasons == ["no_alarm"] and h.envelope is None
    f = diagnose(faulty(2, 9), FS, base, rpm=RPM, load=400.0, asset_id="m1", bearing=GEOM)
    assert f.alarm and f.p_value < 0.05
    assert f.defect == "outer" and f.state == "fault"
    assert f.f_shaft == pytest.approx(RPM / 60, abs=0.2)
    again = diagnose(faulty(2, 9), FS, base, rpm=RPM, load=400.0, asset_id="m1", bearing=GEOM)
    assert again.to_dict() == f.to_dict()  # determinista


def test_abstains_without_geometry_or_rpm(base: Baseline) -> None:
    d = diagnose(faulty(2, 9), FS, base, rpm=RPM, asset_id="m1")
    assert d.alarm and d.state == "unknown" and "geometry_unverified" in d.abstain_reasons
    d2 = diagnose(faulty(2, 9), FS, base, asset_id="m1", bearing=GEOM, detector="rms")
    assert d2.alarm and "rpm_missing" in d2.abstain_reasons and d2.validity == "unverifiable"


def test_rpm_nominal(base: Baseline) -> None:
    """Paso 7: con la velocidad de placa desviada un 3 %, se estima la real en ±5 % y se identifica igual."""
    d = diagnose(faulty(2, 9), FS, base, rpm_nominal=1.03 * RPM, load=400.0, asset_id="m1", bearing=GEOM)
    assert d.alarm and "rpm_from_nominal" in d.warnings
    assert abs(d.measurement["rpm_estimated"] - RPM) < 6 and d.measurement["rpm_nominal"] == pytest.approx(1.03 * RPM)
    assert d.defect == "outer" and d.validity == "verified"  # validez con la velocidad estimada
    assert "a partir de la nominal" in render_html(d, "es") and "from the nominal" in render_html(d, "en")
    none = diagnose(faulty(2, 9), FS, base, asset_id="m1", bearing=GEOM)
    assert none.alarm and "rpm_missing" in none.abstain_reasons and none.measurement["rpm_estimated"] is None
    with pytest.raises(RotorscopeError, match="rpm_nominal"):
        diagnose(faulty(2, 9), FS, base, rpm_nominal=-5.0)


def test_validity(base: Baseline) -> None:
    assert check_validity(base, FS, "m1", 1850.0, 410.0).status == "verified"
    v = check_validity(base, FS, "m2", RPM, 400.0)
    assert v.status == "not_validated" and "other_machine" in v.issues
    assert check_validity(base, FS, "m1", 1900.0, 400.0).issues == ("speed_outside",)  # > 1800·1,05
    assert check_validity(base, FS, "m1", RPM, 600.0).issues == ("load_outside",)
    u = check_validity(base, FS, None, None, None)
    assert u.status == "unverifiable" and {"asset_id_missing", "speed_missing"} <= set(u.issues)
    assert check_validity(base, FS, "m1", RPM, None).status == "verified"  # carga: solo nota
    with pytest.raises(RotorscopeError, match="fs"):
        check_validity(base, 2 * FS, "m1", RPM, 400.0)
    d = diagnose(healthy(2, 3), FS, base, rpm=RPM, asset_id="m2")
    assert "cross_machine" in d.warnings


def test_n_cal_error_and_detector_errors() -> None:
    small = Baseline.fit(healthy(10, 4), FS, rpm=RPM, asset_id="m1")
    with pytest.raises(RotorscopeError, match="at least 120"):
        diagnose(healthy(2, 5), FS, small, rpm=RPM, asset_id="m1")
    d = diagnose(healthy(2, 5), FS, small, rpm=RPM, asset_id="m1", detector="rms")
    assert "low_calibration" in d.warnings
    no_rpm = Baseline.fit(healthy(10, 4), FS)
    assert no_rpm.detectors == ["rms", "env_sk"]
    with pytest.raises(RotorscopeError, match="--rpm"):
        diagnose(healthy(2, 5), FS, no_rpm, detector="mahalanobis")
    with pytest.raises(RotorscopeError, match="Unknown detector"):
        diagnose(healthy(2, 5), FS, small, detector="xgb")
    with pytest.raises(RotorscopeError, match="1 s"):
        diagnose(healthy(0.5, 5), FS, small, rpm=RPM, detector="rms")
    with pytest.raises(RotorscopeError, match="fs"):
        Baseline.fit(healthy(10, 4), 1000.0)
    with pytest.raises(RotorscopeError, match="windows"):
        Baseline.fit(healthy(1, 4), FS, rpm=RPM)


def test_save_load_roundtrip(base: Baseline, tmp_path: Path) -> None:
    base.save(tmp_path / "b")
    b2 = Baseline.load(tmp_path / "b")
    x = faulty(2, 7)
    assert diagnose(x, FS, b2, rpm=RPM, asset_id="m1").to_dict() == diagnose(x, FS, base, rpm=RPM,
                                                                             asset_id="m1").to_dict()
    with pytest.raises(RotorscopeError, match="fit-baseline"):
        Baseline.load(tmp_path / "missing")


def test_report_html(base: Baseline, tmp_path: Path) -> None:
    f = diagnose(faulty(2, 9), FS, base, rpm=RPM, load=400.0, asset_id="m1", bearing=GEOM)
    f2 = Diagnosis.from_json(f.to_json(tmp_path / "d.json"))
    assert f2.to_dict() == f.to_dict()
    en, es = render_html(f2, "en"), render_html(f2, "es")
    assert "YES" in en and "Outer race" in en and "Assumptions and limits" in en
    assert "SÍ" in es and "Avería en la pista exterior" in es and "Hipótesis y límites" in es
    assert en.count('<img class="scr"') == 2  # con alarma: "¿hay alarma?" y "¿qué pieza falla?" (+ impresión)
    assert en.count('<img class="prt"') == 2
    for html in (en, es):
        low = html.lower()
        assert "probability of failure" not in low and "probabilidad de fallo" not in low
        assert "failure probability" not in low and "<script" not in low
    h = diagnose(healthy(2, 3), FS, base, rpm=RPM, asset_id="m2")
    hh = render_html(h, "es")
    assert hh.count('<img class="scr"') == 1 and "Modo entre máquinas: no validado" in hh
    u = render_html(diagnose(healthy(2, 3), FS, base, detector="rms"), "es")
    assert "Validez no verificable" in u
    assert pct(0.0392, "es") == "3,9 %" and pct(0.05, "en") == "5 %"
    with pytest.raises(ValueError):
        render_html(h, "fr")


def test_config(tmp_path: Path) -> None:
    p = tmp_path / "rotorscope.toml"
    p.write_text('[rotorscope]\nalpha = 0.1\ndetector = "rms"\n', encoding="utf-8")
    c = Config.from_toml(p)
    assert c.alpha == 0.1 and c.detector == "rms" and c.window_s == 0.1
    p.write_text("[rotorscope]\nalfa = 0.1\n", encoding="utf-8")
    with pytest.raises(RotorscopeError, match="unknown keys"):
        Config.from_toml(p)
    p.write_text('alpha = "x"\n', encoding="utf-8")
    with pytest.raises(RotorscopeError, match="invalid type"):
        Config.from_toml(p)
    with pytest.raises(RotorscopeError):
        Config(alpha=1.5)
    with pytest.raises(RotorscopeError):
        Config.from_toml(tmp_path / "none.toml")


def test_read_signal(tmp_path: Path) -> None:
    x = healthy(0.2, 1)
    np.save(tmp_path / "a.npy", x)
    assert np.allclose(read_signal(tmp_path / "a.npy", FS)[0], x)
    with pytest.raises(RotorscopeError, match="--fs"):
        read_signal(tmp_path / "a.npy")
    wavfile.write(tmp_path / "a.wav", 8000, x.astype(np.float32))
    y, rate = read_signal(tmp_path / "a.wav")
    assert rate == 8000 and len(y) == len(x)
    with pytest.raises(RotorscopeError, match="WAV"):
        read_signal(tmp_path / "a.wav", fs=9000)
    sio.savemat(tmp_path / "m.mat", {"data": np.column_stack([x, 2 * x])})
    with pytest.raises(RotorscopeError, match="--channel"):
        read_signal(tmp_path / "m.mat", FS)
    assert np.allclose(read_signal(tmp_path / "m.mat", FS, channel=1)[0], 2 * x)
    with pytest.raises(RotorscopeError, match="does not exist"):
        read_signal(tmp_path / "m.mat", FS, channel=5)
    (tmp_path / "c.csv").write_text("acc\n" + "\n".join(map(str, x)), encoding="utf-8")
    assert np.allclose(read_signal(tmp_path / "c.csv", FS)[0], x)
    (tmp_path / "bad.txt").write_text("1", encoding="utf-8")
    with pytest.raises(RotorscopeError, match="not supported"):
        read_signal(tmp_path / "bad.txt", FS)


def test_bearing_json(tmp_path: Path) -> None:
    p = tmp_path / "g.json"
    p.write_text(json.dumps({"n_balls": 9, "d_ball": 7.9, "d_pitch": 39.0, "verified": True}), encoding="utf-8")
    assert bearing_from(str(p)).verified is False  # sin fuente no se verifica (regla 6)
    assert bearing_from("6203ZZ").verified
    with pytest.raises(RotorscopeError, match="catalogue"):
        bearing_from("nope")


def test_cli(tmp_path: Path) -> None:
    runner = CliRunner()
    np.save(tmp_path / "h.npy", healthy(30, 1))
    np.save(tmp_path / "f.npy", faulty(2, 9))
    r = runner.invoke(app, ["fit-baseline", str(tmp_path / "h.npy"), "--fs", str(FS), "--rpm", str(RPM),
                            "--asset-id", "m1", "-o", str(tmp_path / "b")])
    assert r.exit_code == 0, r.output
    assert "combo" in r.output and (tmp_path / "b.npz").exists()
    r = runner.invoke(app, ["diagnose", str(tmp_path / "f.npy"), "-b", str(tmp_path / "b"), "--fs", str(FS),
                            "--rpm", str(RPM), "--asset-id", "m1", "--bearing", "6205-2RS-SKF",
                            "-o", str(tmp_path / "d.json"), "--html", str(tmp_path / "r.html")])
    assert r.exit_code == 0, r.output
    assert "Alarm: YES" in r.output and (tmp_path / "r.html").exists()
    r = runner.invoke(app, ["report", str(tmp_path / "d.json"), "-o", str(tmp_path / "r_es.html"), "--lang", "es"])
    assert r.exit_code == 0 and "Hipótesis y límites" in (tmp_path / "r_es.html").read_text(encoding="utf-8")
    r = runner.invoke(app, ["diagnose", str(tmp_path / "f.npy"), "-b", str(tmp_path / "b")])
    assert r.exit_code == 2 and "--fs" in r.output
    assert runner.invoke(app, ["bearings"]).exit_code == 0
    assert runner.invoke(app, ["report", str(tmp_path / "nada.json")]).exit_code == 2


def test_reduced_detector_hint_and_warning(base: Baseline, tmp_path: Path) -> None:
    """PROTOCOL_v8 b: se sugiere --detector rms cuando el combinado no llega y RMS sí; nunca se cambia solo."""
    small = Baseline.fit(healthy(10, 4), FS, rpm=RPM, asset_id="m1")  # 50 ventanas de calibración: RMS sí, combo no
    assert reduced_hint(small, "combo", 0.05) == REDUCED_HINT
    with pytest.raises(RotorscopeError) as e:
        diagnose(healthy(2, 5), FS, small, rpm=RPM, asset_id="m1")  # por defecto: error, no cambia a RMS
    assert REDUCED_HINT in str(e.value) and "at least 120" in str(e.value)
    d = diagnose(faulty(2, 5), FS, small, rpm=RPM, asset_id="m1", detector="rms", bearing=GEOM)
    assert d.detector == "rms" and "single_detector" in d.warnings
    html = render_html(d, "es")
    assert "Detector reducido" in html and "RMS (nivel de vibración)" in html and "BENCHMARK §S9" in html
    assert "Reduced detector" in render_html(d, "en")
    # con el combinado y datos suficientes: sin aviso ni sugerencia
    assert reduced_hint(base, "combo", 0.05) is None
    assert "single_detector" not in diagnose(healthy(2, 6), FS, base, rpm=RPM, asset_id="m1").warnings
    # si ni RMS llega (25 ventanas de calibración < 40), no se sugiere RMS
    tiny = Baseline.fit(healthy(5, 4), FS, rpm=RPM, asset_id="m1")
    assert reduced_hint(tiny, "combo", 0.05) is None
    with pytest.raises(RotorscopeError) as e:
        diagnose(healthy(2, 5), FS, tiny, rpm=RPM, asset_id="m1")
    assert "--detector rms" not in str(e.value)


def test_cli_reduced_detector(tmp_path: Path) -> None:
    runner = CliRunner()
    np.save(tmp_path / "h.npy", healthy(10, 1))
    np.save(tmp_path / "f.npy", faulty(2, 9))
    r = runner.invoke(app, ["fit-baseline", str(tmp_path / "h.npy"), "--fs", str(FS), "--rpm", str(RPM),
                            "--asset-id", "m1", "-o", str(tmp_path / "b")])
    assert r.exit_code == 0 and REDUCED_HINT in r.output and "never switched automatically" in r.output
    common = [str(tmp_path / "f.npy"), "-b", str(tmp_path / "b"), "--fs", str(FS), "--rpm", str(RPM),
              "--asset-id", "m1", "-o", str(tmp_path / "d.json")]
    r = runner.invoke(app, ["diagnose", *common])
    assert r.exit_code == 2 and REDUCED_HINT in r.output and not (tmp_path / "d.json").exists()
    r = runner.invoke(app, ["diagnose", *common, "--detector", "rms", "--html", str(tmp_path / "r.html")])
    assert r.exit_code == 0, r.output
    assert "detector rms" in r.output and "Reduced detector (rms)" in r.output
    assert "Reduced detector" in (tmp_path / "r.html").read_text(encoding="utf-8")


def test_flat_signal_is_a_channel_fault(base: Baseline) -> None:
    """ISSUES 23: a dead sensor (constant signal) must not raise a machine alarm."""
    with pytest.raises(RotorscopeError, match="constant"):
        diagnose(np.zeros(int(4 * FS)), FS, base, rpm=RPM)
    with pytest.raises(RotorscopeError, match="constant"):
        Baseline.fit([np.full(int(10 * FS), 0.5)], FS, rpm=RPM)


def test_very_slow_shaft_gives_clear_error() -> None:
    """ISSUES 24: at 60 rpm the Mahalanobis features are not finite; a RotorscopeError, not a sklearn traceback."""
    with pytest.raises(RotorscopeError, match="not finite"):
        Baseline.fit([healthy(40, 3)], FS, rpm=60)


def test_csv_decimal_comma_hint(tmp_path: Path) -> None:
    """ISSUES 25: a decimal-comma CSV is read as two columns; the error says why."""
    p = tmp_path / "coma.csv"
    p.write_text("\n".join(f"0,{i % 97:03d}" for i in range(5000)))
    with pytest.raises(RotorscopeError, match="decimal comma"):
        read_signal(p, fs=12000)


def test_negative_rpm_in_diagnose(base: Baseline) -> None:
    """ISSUES 58: diagnose validated rpm_nominal but not rpm (numpy traceback with --rpm -1819)."""
    for bad in (-1819.0, 0.0):
        with pytest.raises(RotorscopeError, match="positive measured speed"):
            diagnose(healthy(4, 9), FS, base, rpm=bad)


def test_semicolon_csv_says_why(tmp_path: Path) -> None:
    """ISSUES 59: a European CSV (';' and decimal comma) gave a pandas traceback or an unhelpful message."""
    p = tmp_path / "eu.csv"
    p.write_text("\n".join(f"{i / 1000:.4f};{(i % 7) / 10:.2f}".replace(".", ",") for i in range(3000)))
    with pytest.raises(RotorscopeError, match="decimal comma"):
        read_signal(p, fs=12000)


def test_degenerate_windows_give_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    """ISSUES 60: choosing the time column (--channel 0) of a CSV ended in sklearn's "covariance matrix ... equal to
    0"; any such failure of the robust fit is now an actionable RotorscopeError."""
    import rotorscope.api as api

    def boom(*a: object, **k: object) -> None:
        raise ValueError("The covariance matrix of the support data is equal to 0")

    monkeypatch.setattr(api.RobustBaseline, "fit", boom)
    with pytest.raises(RotorscopeError, match="--channel"):
        Baseline.fit([healthy(15, 5)], FS, rpm=RPM)


def test_fit_baseline_warns_when_no_detector_can_alarm(tmp_path: Path) -> None:
    """ISSUES 42: 3 s of healthy signal gave a baseline that can never alarm, saved with exit 0 and no warning."""
    from rotorscope.api import baseline_cannot_alarm
    x = tmp_path / "short.npy"
    np.save(x, healthy(3, 11))
    res = CliRunner().invoke(app, ["fit-baseline", str(x), "--fs", str(FS), "--rpm", str(RPM), "-o",
                                   str(tmp_path / "b")])
    assert res.exit_code == 0
    assert "no detector can raise an alarm" in res.output and "more" in res.output
    assert baseline_cannot_alarm(Baseline.load(tmp_path / "b"), 0.05) is not None


def test_no_warning_when_some_detector_can_alarm(base: Baseline) -> None:
    from rotorscope.api import baseline_cannot_alarm
    assert baseline_cannot_alarm(base, 0.05) is None


def test_fast_shaft_abstains_with_envelope_range(base: Baseline) -> None:
    """ISSUES 35: if 3×BPFI is above the 1000 Hz envelope spectrum, the inner-race score was NaN with no reason.
    At 3600 rpm with the CWRU geometry, 3×BPFI ≈ 813 Hz (inside); at 4200 rpm ≈ 949 Hz (> 0,98·1000: abstain)."""
    fast = Baseline.fit([healthy(15, 21), healthy(15, 22)], FS, rpm=4200.0, asset_id="m1")
    d = diagnose(faulty(4, 23), FS, fast, rpm=4200.0, bearing=GEOM, asset_id="m1", detector="rms")
    assert d.alarm and d.state == "unknown" and "envelope_range" in d.abstain_reasons
    slow = diagnose(faulty(4, 23), FS, base, rpm=RPM, bearing=GEOM, asset_id="m1", detector="rms")
    assert "envelope_range" not in slow.abstain_reasons


def test_report_explains_min_p(base: Baseline, tmp_path: Path) -> None:
    """ISSUES 42: the report says, in plain words, the smallest p-value the baseline can give (2·k/(n_cal + 1))."""
    from rotorscope.report import min_p_value
    d = diagnose(faulty(4, 31), FS, base, rpm=RPM, asset_id="m1", detector="rms")
    expected = 2 * 1 / (base.n_cal + 1)
    assert abs(min_p_value(d) - expected) < 1e-12
    assert d.p_value >= expected - 1e-12  # the floor is real: no p-value below it
    html = render_html(d, "en")
    assert "smallest p-value this baseline can give" in html and f"{base.n_cal} calibration windows" in html
    assert "el p-valor más pequeño que puede dar esta línea base" in render_html(d, "es")
