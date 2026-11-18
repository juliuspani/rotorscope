import subprocess
from pathlib import Path

import pytest

from rotorscope.bench.final import ProtocolNotFrozen, check_protocol_committed


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=repo, check=True,
                   capture_output=True)


def test_refuses_untracked_dirty_and_accepts_committed(tmp_path: Path):
    _git(tmp_path, "init", "-q")
    (tmp_path / "PROTOCOL.md").write_text("v1\n")
    with pytest.raises(ProtocolNotFrozen):
        check_protocol_committed(tmp_path)  # sin versionar
    _git(tmp_path, "add", "PROTOCOL.md")
    _git(tmp_path, "commit", "-qm", "protocol")
    commit = check_protocol_committed(tmp_path)
    assert len(commit) == 40
    (tmp_path / "PROTOCOL.md").write_text("v1 cambiado\n")
    with pytest.raises(ProtocolNotFrozen):
        check_protocol_committed(tmp_path)  # cambios sin guardar
