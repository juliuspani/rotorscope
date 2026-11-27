"""Example 01 — from an Ottawa file to an HTML report (see README.md in this folder).

Usage: uv run python examples/01_quickstart/run.py [--out FOLDER]
Data: excerpt of Ottawa UORED-VAFCLS (CC BY 4.0) in examples/data/ (attribution in examples/data/ATTRIBUTION.md).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
sys.path.insert(0, str(HERE.parent))
from _run import cli  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "out")
    out = ap.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    meta = json.loads((DATA / "ottawa_meta.json").read_text(encoding="utf-8"))["ottawa_H_1_0.npy"]
    fs, rpm, load = str(meta["fs"]), str(meta["rpm"]), str(meta["load_N"])

    # 1. Healthy baseline: 10 s of Ottawa bearing 1
    txt = cli("fit-baseline", str(DATA / "ottawa_H_1_0.npy"), "--fs", fs, "--rpm", rpm, "--load", load,
              "--asset-id", "ottawa-01", "-o", str(out / "baseline-ottawa-01"))
    assert "--detector rms" in txt  # 10 s < the 24 s of the combined detector: the CLI suggests RMS, never switches

    # 2. With the default detector, diagnose refuses and explains why
    common = [str(DATA / "ottawa_I_1_2_2s.npy"), "-b", str(out / "baseline-ottawa-01"), "--fs", fs, "--rpm", rpm,
              "--load", load, "--asset-id", "ottawa-01", "--bearing", "6203ZZ", "--bearing", "FAFNIR_203KD"]
    cli("diagnose", *common, "-o", str(out / "no.json"), expect=2)

    # 3. With --detector rms (chosen by hand): alarm and HTML report
    cli("diagnose", *common, "--detector", "rms", "-o", str(out / "diagnosis.json"),
        "--html", str(out / "report.html"))
    d = json.loads((out / "diagnosis.json").read_text(encoding="utf-8"))
    assert d["detector"] == "rms" and "single_detector" in d["warnings"]
    assert (out / "report.html").stat().st_size > 10_000
    print(f"Report: {out / 'report.html'}  (alarm: {d['alarm']}, p = {d['p_value']:.3g}, state: {d['state']})")


if __name__ == "__main__":
    main()
