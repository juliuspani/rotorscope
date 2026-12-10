"""Correcciones de la v0.1.1 (congelación: solo arreglos). Cada test cita su entrada de ISSUES.md."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import warnings
from pathlib import Path

import pytest

from rotorscope import api, cli, report
from rotorscope.identify import always_diagnose
from rotorscope.io import ottawa
from rotorscope.physics import DefectEvidence

ROOT = Path(__file__).resolve().parents[1]


def _ev(scores: dict[str, float]) -> dict[str, DefectEvidence]:
    return {d: DefectEvidence(d, s) for d, s in scores.items()}


def test_always_diagnose_all_nan_has_no_runtime_warning() -> None:  # ISSUES 20
    nan = float("nan")
    ev = {"a": _ev({"outer": nan, "inner": 5.0}), "b": _ev({"outer": nan, "inner": 7.0})}
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert always_diagnose(ev) == "inner"


def test_non_finite_evidence_is_null_and_shown_as_dash() -> None:  # ISSUES 44
    assert api._finite(float("nan")) is None and api._finite(float("inf")) is None and api._finite(2.5) == 2.5
    assert report._score_cell(None, "en") == "—" and report._score_cell(float("nan"), "es") == "—"
    assert report._score_cell(12.34, "es") == "12,3"


def test_bearing_names_ignore_case() -> None:  # ISSUES 45
    assert cli.bearing_from("6203zz") == ottawa.GEOMETRIES["6203ZZ"]
    assert cli.bearing_from("fafnir_203kd") == ottawa.GEOMETRIES["FAFNIR_203KD"]


def test_overwrite_is_announced(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:  # ISSUES 45
    old, new = tmp_path / "old.json", tmp_path / "new.json"
    old.write_text("{}", encoding="utf-8")
    cli._warn_overwrite(old, new)
    err = capsys.readouterr().err
    assert f"overwriting {old}" in err and str(new) not in err


def test_wheel_users_get_absolute_benchmark_links() -> None:  # ISSUES 62
    url = "https://github.com/juliuspani/rotorscope/blob/main/BENCHMARK.md"
    assert api.BENCHMARK_URL == url and url in api.REDUCED_HINT and url in cli.DETECTOR_HELP
    for lang in report.LANGS:
        assert "{url}" in report.T[lang]["footer"]


def test_readme_links_are_absolute_for_pypi() -> None:  # ISSUES 14
    spec = importlib.util.spec_from_file_location("check_readme", ROOT / "scripts" / "check_readme.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.repo_path("https://raw.githubusercontent.com/juliuspani/rotorscope/main/LICENSE") == ROOT / "LICENSE"
    assert mod.repo_path("https://example.org/x") is None
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    relative = [t for t in mod.LINK.findall(text) if not t.startswith(("http://", "https://", "mailto:"))]
    assert relative == []


def test_python_dash_m_rotorscope() -> None:  # ISSUES 15
    r = subprocess.run([sys.executable, "-m", "rotorscope", "--help"], capture_output=True, text=True, check=False,
                       encoding="utf-8")
    assert r.returncode == 0 and "fit-baseline" in r.stdout
