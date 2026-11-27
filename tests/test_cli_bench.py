"""`rotorscope bench`: solo desde un clon con los datos y el extra `bench` (ISSUES 10); mensajes claros si no."""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from rotorscope import cli


def _out(r: object) -> str:
    return str(getattr(r, "output", "")) + str(getattr(r, "stderr", "") or "")


def test_bench_unknown_mode() -> None:
    r = CliRunner().invoke(cli.app, ["bench", "nope"])
    assert r.exit_code != 0 and "use 'dev' or 'final'" in _out(r)


def test_bench_outside_a_clone_points_to_repro(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(cli, "_repo_root", lambda: tmp_path)  # sin PROTOCOL.md: como instalado desde el wheel
    r = CliRunner().invoke(cli.app, ["bench", "final", "--step", "s9"])
    out = _out(r)
    assert r.exit_code != 0 and "not supported from the installed package" in out and "REPRO.md" in out


def test_repo_root_is_the_clone() -> None:
    assert (cli._repo_root() / "PROTOCOL.md").exists()
