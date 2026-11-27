"""Example 02 — a new machine with your own CSV data (synthetic here; see README.md in this folder).

Usage: uv run python examples/02_new_machine/run.py [--out FOLDER]
Generates, with a fixed seed, the vibration of a "pump" (noise + shaft rotation; the faulty measurement adds
outer-race impacts), writes it as one-column CSV files and walks both paths: little healthy data (10 s →
--detector rms) and enough (30 s → default combined detector).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from rotorscope.io import cwru
from rotorscope.physics import defect_frequencies

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _run import cli  # noqa: E402

FS, RPM, SEED = 20000.0, 1500.0, 20261124
BEARING = "6205-2RS-SKF"  # from the catalogue (`rotorscope bearings`); with a cited source


def signal(seconds: float, rng: np.random.Generator, fault: bool = False) -> np.ndarray:
    t = np.arange(int(seconds * FS)) / FS
    x = rng.normal(0, 1, len(t)) + 0.3 * np.sin(2 * np.pi * RPM / 60 * t)
    if fault:  # impacts at the outer-race defect frequency, exciting a 6 kHz resonance
        bpfo = defect_frequencies(cwru.GEOMETRY, RPM / 60)["BPFO"]
        imp = np.zeros(len(t))
        imp[(np.arange(0, seconds, 1 / bpfo) * FS).astype(int)] = 1.0
        tt = np.arange(int(0.004 * FS)) / FS
        x += 4.0 * np.convolve(imp, np.exp(-tt * 1500) * np.sin(2 * np.pi * 6000 * tt))[: len(t)]
    return x


def write_csv(path: Path, x: np.ndarray) -> Path:
    np.savetxt(path, x, fmt="%.6f", header="vibration_g", comments="")
    return path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "out")
    out = ap.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    healthy = [write_csv(out / f"healthy_{i:02d}.csv", signal(10, rng)) for i in (1, 2, 3)]  # in time order
    ok = write_csv(out / "measurement_healthy.csv", signal(2, rng))
    bad = write_csv(out / "measurement_fault.csv", signal(2, rng, fault=True))
    machine = ["--fs", str(FS), "--rpm", str(RPM), "--asset-id", "pump-7"]

    print("=== Path A: only 10 s of healthy signal ===")
    txt = cli("fit-baseline", str(healthy[0]), *machine, "-o", str(out / "base-10s"))
    assert "--detector rms" in txt
    cli("diagnose", str(bad), "-b", str(out / "base-10s"), *machine, "-o", str(out / "x.json"), expect=2)
    cli("diagnose", str(bad), "-b", str(out / "base-10s"), *machine, "--bearing", BEARING, "--detector", "rms",
        "-o", str(out / "fault-rms.json"))
    a = json.loads((out / "fault-rms.json").read_text(encoding="utf-8"))
    assert a["alarm"] and "single_detector" in a["warnings"]

    print("=== Path B: 30 s of healthy signal (3 files) ===")
    txt = cli("fit-baseline", *map(str, healthy), *machine, "-o", str(out / "base-30s"))
    assert "--detector rms" not in txt
    cli("diagnose", str(ok), "-b", str(out / "base-30s"), *machine, "--bearing", BEARING,
        "-o", str(out / "healthy.json"))
    cli("diagnose", str(bad), "-b", str(out / "base-30s"), *machine, "--bearing", BEARING,
        "-o", str(out / "fault.json"), "--html", str(out / "report.html"))
    s, f = (json.loads((out / n).read_text(encoding="utf-8")) for n in ("healthy.json", "fault.json"))
    assert s["detector"] == f["detector"] == "combo" and "single_detector" not in f["warnings"]
    assert not s["alarm"] and f["alarm"]
    print(f"Healthy: alarm {s['alarm']} (p = {s['p_value']:.3g}) · faulty: alarm {f['alarm']} "
          f"(p = {f['p_value']:.3g}), part: {f['defect']}")


if __name__ == "__main__":
    main()
