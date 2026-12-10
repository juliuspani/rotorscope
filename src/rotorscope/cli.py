"""CLI de Rotorscope: fit-baseline, diagnose, report, bearings y bench (`rotorscope --help`, examples/quickstart.md)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Annotated

import typer

from rotorscope.api import (
    BENCHMARK_URL,
    DETECTORS,
    Baseline,
    Diagnosis,
    RotorscopeError,
    baseline_cannot_alarm,
    diagnose,
    n_cal_required,
    reduced_hint,
)
from rotorscope.config import Config
from rotorscope.io.files import read_signal
from rotorscope.physics import BearingGeometry

app = typer.Typer(help="Rotorscope: calibrated vibration alarms for rotating machinery, with physical evidence and "
                       "explicit abstention. Scores are not probabilities.",
                  no_args_is_help=True, add_completion=False, pretty_exceptions_enable=False)

DETECTOR_HELP = ("Detector: combo (default; RMS + Mahalanobis + envelope-SK, PROTOCOL_v5: tested only on IMS, warned "
                 "on 3/4 failing bearings; 0.22 false alarms per 100 h with the S5 event rule, which the CLI does not "
                 "apply), rms (IMS: warned on 4/4; Ottawa-II: as good as the combination), mahalanobis (Ottawa-I: "
                 "best AUROC 0.99), env_sk (Paderborn-A, cross-machine: AUROC 0.94 on 3 healthy bearings; weak on "
                 "Ottawa and IMS). See " + BENCHMARK_URL + ".")

Fs = Annotated[float | None, typer.Option("--fs", help="Sampling rate in Hz (not needed for WAV).")]
Channel = Annotated[int | None, typer.Option("--channel", help="Column/channel with the vibration (0 = first).")]
Rpm = Annotated[float | None, typer.Option("--rpm", help="Measured shaft speed in rpm (tachometer).")]
RpmNominal = Annotated[float | None, typer.Option(
    "--rpm-nominal", help="EXPERIMENTAL (validated only on CWRU; on other rigs it often failed, see BENCHMARK §S7, "
                          + BENCHMARK_URL + "). "
                          "Nameplate or drive set-point speed in rpm. Without --rpm, the real speed is estimated from "
                          "the vibration within ±5 % of it. With neither, the part is not identified.")]
Load = Annotated[float | None, typer.Option("--load", help="Load (any unit, the same as the baseline).")]
Asset = Annotated[str | None, typer.Option("--asset-id", help="Machine identifier (same machine = same asset_id).")]
Cfg = Annotated[Path | None, typer.Option("--config", help="rotorscope.toml (alpha, window_s, z_min, m_min, "
                                                           "detector).")]


def _fail(e: Exception) -> typer.Exit:
    typer.echo(f"Error: {e}", err=True)
    return typer.Exit(2)


def _config(path: Path | None) -> Config:
    return Config.from_toml(path) if path is not None else Config()


def catalog() -> dict[str, BearingGeometry]:
    """Geometrías con fuente citada (las de los bancos usados en el proyecto)."""
    from rotorscope.io import cwru, ottawa, paderborn

    return {"6205-2RS-SKF": cwru.GEOMETRY, **ottawa.GEOMETRIES, "6203-IBU-MTK": paderborn.GEOMETRY,
            "6203-FAG": paderborn.GEOMETRY_FAG}


def bearing_from(spec: str) -> BearingGeometry:
    """Nombre del catálogo o fichero JSON {name, n_balls, d_ball, d_pitch, contact_angle_deg, source, verified}.
    Sin `source` la geometría queda verified=false (regla 6) y la identificación se abstiene."""
    cat = catalog()
    by_name = {k.casefold(): v for k, v in cat.items()}  # ISSUES 45: sin distinguir mayúsculas
    if spec.casefold() in by_name:
        return by_name[spec.casefold()]
    p = Path(spec)
    if not p.exists():
        raise RotorscopeError(f"--bearing '{spec}' is neither in the catalogue ({', '.join(cat)}) nor a JSON file. "
                              "See `rotorscope bearings`.")
    d = json.loads(p.read_text(encoding="utf-8"))
    missing = {"n_balls", "d_ball", "d_pitch"} - set(d)
    if missing:
        raise RotorscopeError(f"{p.name}: missing {sorted(missing)} (n_balls, d_ball and d_pitch in the same units).")
    source = str(d.get("source", "")).strip()
    return BearingGeometry(name=str(d.get("name", p.stem)), n_balls=int(d["n_balls"]), d_ball=float(d["d_ball"]),
                           d_pitch=float(d["d_pitch"]), contact_angle_deg=float(d.get("contact_angle_deg", 0.0)),
                           source=source or "no source", verified=bool(d.get("verified", False)) and bool(source))


def _band(spec: str) -> tuple[float, float]:
    try:
        f, m = (float(v) for v in spec.split(":"))
    except ValueError as e:
        raise RotorscopeError(f"--exclude-band '{spec}': use FREQUENCY:MARGIN in Hz, e.g. 16000:1000.") from e
    return f, m


@app.callback()
def _setup() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")  # type: ignore[union-attr]


@app.command("fit-baseline")
def fit_baseline(
    files: Annotated[list[Path], typer.Argument(help="Healthy recordings of the machine, in time order.")],
    out: Annotated[Path, typer.Option("-o", "--out", help="Output prefix: writes OUT.npz and OUT.json.")],
    fs: Fs = None, channel: Channel = None, rpm: Rpm = None, load: Load = None, asset_id: Asset = None,
    exclude_band: Annotated[list[str] | None, typer.Option(
        "--exclude-band", help="Interference to keep out of the envelope band, FREQ:MARGIN in Hz (repeatable). "
                               "Only with a documented source (e.g. an inverter's switching frequency).")] = None,
    config: Cfg = None,
) -> None:
    """Fit the healthy baseline of ONE machine in ONE operating condition."""
    try:
        cfg = _config(config)
        sigs, rate = [], None
        for f in files:
            x, r = read_signal(f, fs, channel)
            if rate is not None and r != rate:
                raise RotorscopeError(f"{f.name}: fs = {r:g} Hz, different from the previous files ({rate:g}).")
            sigs.append(x)
            rate = r
        assert rate is not None
        bl = Baseline.fit(sigs, rate, rpm=rpm, load=load, asset_id=asset_id, win_s=cfg.window_s,
                          interference=[_band(b) for b in exclude_band or []])
        _warn_overwrite(out.with_suffix(".npz"), out.with_suffix(".json"))
        npz, js = bl.save(out)
    except RotorscopeError as e:
        raise _fail(e) from None
    typer.echo(f"Baseline: {bl.n_fit} fit windows + {bl.n_cal} calibration windows of {bl.win_s:g} s · "
               f"envelope band {bl.band[0]:.0f}–{bl.band[1]:.0f} Hz · asset_id {bl.asset_id or 'unknown'}")
    for d in DETECTORS:
        need = n_cal_required(d, cfg.alpha)
        status = ("not available (needs --rpm)" if d not in bl.detectors else
                  "OK" if bl.n_cal >= need else f"cannot alarm: needs ≥ {need} calibration windows")
        typer.echo(f"  {d:<12} α = {cfg.alpha:g}: {status}")
    hint = reduced_hint(bl, cfg.detector, cfg.alpha)
    warning = baseline_cannot_alarm(bl, cfg.alpha)
    if warning:  # ISSUES 42
        typer.echo(f"Warning: {warning}", err=True)
    elif hint:
        typer.echo(f"Note: the default detector '{cfg.detector}' cannot alarm with this baseline; {hint}. "
                   "The detector is never switched automatically.")
    typer.echo(f"→ {npz} + {js.name}")


@app.command("diagnose")
def diagnose_cmd(
    file: Annotated[Path, typer.Argument(help="Measurement to diagnose (CSV, WAV, MAT or NPY).")],
    baseline: Annotated[Path, typer.Option("--baseline", "-b", help="Baseline prefix from fit-baseline.")],
    out: Annotated[Path, typer.Option("-o", "--out", help="Diagnosis JSON.")] = Path("diagnosis.json"),
    fs: Fs = None, channel: Channel = None, rpm: Rpm = None, load: Load = None, asset_id: Asset = None,
    rpm_nominal: RpmNominal = None,
    bearing: Annotated[list[str] | None, typer.Option(
        "--bearing", help="Bearing geometry: catalog name (`rotorscope bearings`) or JSON file. Repeat it if the "
                          "model is uncertain: then all candidates must agree.")] = None,
    detector: Annotated[str | None, typer.Option("--detector", help=DETECTOR_HELP)] = None,
    alpha: Annotated[float | None, typer.Option("--alpha", help="Alarm limit for the conformal p-value.")] = None,
    config: Cfg = None,
    html: Annotated[Path | None, typer.Option("--html", help="Also write the HTML report here.")] = None,
    lang: Annotated[str, typer.Option("--lang", help="Report language: en or es.")] = "en",
) -> None:
    """Compare a measurement with the healthy baseline: calibrated alarm and, if there is one, which part fails."""
    try:
        cfg = _config(config)
        bl = Baseline.load(baseline)
        x, rate = read_signal(file, fs, channel)
        geoms = [bearing_from(b) for b in bearing or []]
        d = diagnose(x, rate, bl, rpm=rpm, load=load, asset_id=asset_id, bearing=geoms or None,
                     detector=detector or cfg.detector, alpha=alpha if alpha is not None else cfg.alpha,
                     z_min=cfg.z_min, m_min=cfg.m_min, rpm_nominal=rpm_nominal)
        _warn_overwrite(out, *([html] if html is not None else []))
        d.to_json(out)
        if html is not None:
            _write_report(d, html, lang)
    except RotorscopeError as e:
        raise _fail(e) from None
    state = {"healthy": "healthy", "fault": f"fault in {d.defect}", "unknown": "I don't know ("
             + ", ".join(r for r in d.abstain_reasons) + ")"}[d.state]
    typer.echo(f"Alarm: {'YES' if d.alarm else 'NO'} (conformal p-value {d.p_value:.3g}, α = {d.alpha:g}, "
               f"detector {d.detector}) · state: {state} · validity: {d.validity}")
    if "single_detector" in d.warnings:
        typer.echo(f"Reduced detector ({d.detector}): limited evidence — 8 s of healthy signal were enough only on one "
                   "rig (Ottawa, 0 of 15 false alarms; does not rule out up to 22 %). "
                   f"See BENCHMARK §S9: {BENCHMARK_URL}")
    if d.measurement.get("rpm_estimated") is not None:
        m = d.measurement
        typer.echo(f"Estimated speed: {m['rpm_estimated']:.1f} ± {m['rpm_estimated_sigma']:.1f} rpm "
                   f"(from the nominal {m['rpm_nominal']:g} rpm)")
        typer.echo("EXPERIMENTAL: speed estimated from the nominal — validated only on CWRU; on other rigs it often "
                   f"failed (see BENCHMARK §S7: {BENCHMARK_URL}).")
    if "cross_machine" in d.warnings:
        typer.echo("WARNING: cross-machine mode: not validated (" + ", ".join(d.validity_issues) + ")")
        if "speed_outside" in d.validity_issues:
            typer.echo("If this is the same machine, check --rpm: it is outside the baseline's speed range.")
    typer.echo(f"→ {out}" + (f" + {html}" if html is not None else ""))


def _warn_overwrite(*paths: Path) -> None:
    """ISSUES 45: `-o` sobrescribe; se avisa (en stderr) en lugar de hacerlo en silencio."""
    for p in paths:
        if p.exists():
            typer.echo(f"Note: overwriting {p}", err=True)


def _write_report(d: Diagnosis, out: Path, lang: str) -> None:
    from rotorscope.report import LANGS, render_html

    if lang not in LANGS:
        raise RotorscopeError(f"--lang '{lang}': options {', '.join(LANGS)}.")
    out.write_text(render_html(d, lang), encoding="utf-8")


@app.command("report")
def report_cmd(
    diagnosis: Annotated[Path, typer.Argument(help="Diagnosis JSON from `rotorscope diagnose`.")],
    out: Annotated[Path, typer.Option("-o", "--out", help="HTML file.")] = Path("report.html"),
    lang: Annotated[str, typer.Option("--lang", help="Language: en (default) or es.")] = "en",
) -> None:
    """Render the self-contained HTML report of a diagnosis (does not recompute anything)."""
    try:
        if not diagnosis.exists():
            raise RotorscopeError(f"'{diagnosis}' does not exist: create it with `rotorscope diagnose`.")
        _warn_overwrite(out)
        _write_report(Diagnosis.from_json(diagnosis), out, lang)
    except RotorscopeError as e:
        raise _fail(e) from None
    typer.echo(f"→ {out}")


@app.command("bearings")
def bearings_cmd() -> None:
    """List the bearing geometries in the catalog, with their source."""
    for name, g in catalog().items():
        typer.echo(f"{name}: {g.n_balls} balls, d = {g.d_ball}, D_pitch = {g.d_pitch}, {g.contact_angle_deg}° · "
                   f"verified = {g.verified}\n    source: {g.source}")


REPRO_URL = "https://github.com/juliuspani/rotorscope/blob/main/REPRO.md"


def _repo_root() -> Path:
    """Raíz del clon (src/rotorscope/cli.py → ../..). Instalado desde el wheel, ahí no hay PROTOCOL.md."""
    return Path(__file__).resolve().parents[2]


@app.command("bench", context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def bench_cmd(ctx: typer.Context,
              mode: Annotated[str, typer.Argument(help="dev (CWRU) or final (test data; run once).")]) -> None:
    """Run the benchmark: `rotorscope bench dev --step s4` or `rotorscope bench final --replot`.

    Only from a clone of the repository, with the data and the `bench` extra (see REPRO.md); not from the wheel."""
    if mode not in ("dev", "final"):
        raise _fail(RotorscopeError(f"bench: unknown mode '{mode}'; use 'dev' or 'final'."))
    if not (_repo_root() / "PROTOCOL.md").exists():
        raise _fail(RotorscopeError(
            "`rotorscope bench` only runs from a clone of the repository, with its data and the `bench` extra "
            "(`uv sync --all-groups --extra bench`); it is not supported from the installed package. "
            f"See REPRO.md: {REPRO_URL}"))
    try:
        from rotorscope.bench import dev, final
    except ImportError as e:
        raise _fail(RotorscopeError(
            f"`rotorscope bench` needs the optional dependency '{e.name}': install the `bench` extra "
            f"(`uv sync --all-groups --extra bench` or `pip install rotorscope[bench]`). See REPRO.md: {REPRO_URL}"
        )) from None

    sys.argv = [f"rotorscope.bench.{mode}", *ctx.args]
    (dev.main if mode == "dev" else final.main)()
