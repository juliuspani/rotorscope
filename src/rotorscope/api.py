"""API pública: línea base sana de una máquina (`Baseline.fit`) y diagnóstico de una medición nueva (`diagnose`).

Detección = configuración de PROTOCOL_v5 (la evaluada en IMS, `PROTOCOL.md` §S5):
- ventanas de 0,1 s; la línea base se parte en dos bloques contiguos: la primera mitad ajusta y la segunda calibra;
- p-valor conformal por ventana de cada detector; el combinado ("combo") es Bonferroni de RMS, Mahalanobis y
  envolvente con banda por curtosis espectral: p = min(1, 3·min p_i);
- p-valor de la medición = min(1, 2·p₍⌈K/2⌉₎) de sus K ventanas (combinación de Rüger, 1978, con r = K/2: válida
  con cualquier dependencia entre ventanas; en IMS, K = 10 → 2·p₍₅₎). Alarma si p < α.
Identificación = política del Paso 4 (regla C1 revisada, PROTOCOL_v4) con abstención explícita.

Sin estado global y determinista (semilla fija). Las puntuaciones no son probabilidades; el p-valor conformal solo
tiene garantía (marginal, por ventana) si las ventanas sanas de la línea base y las de la medición son
intercambiables: misma máquina, misma condición, mismo sensor. Por eso `diagnose` comprueba la validez.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from rotorscope import __version__
from rotorscope.baseline import RobustBaseline
from rotorscope.conformal import p_values
from rotorscope.dsp import Array, candidate_bands, envelope_spectrum, max_sk_band
from rotorscope.features import (
    WindowStats,
    allowed_bands,
    concat,
    protocol_features,
    raw_window_stats,
    select_band,
    subset,
)
from rotorscope.identify import ABSTAIN, Policy, identify, is_clipped
from rotorscope.physics import BearingGeometry, defect_frequencies, evidence, rpm_uncertain
from rotorscope.speed import estimate_shaft_frequency, in_outer_band

FORMAT_VERSION = 1
DETECTORS: dict[str, tuple[str, ...]] = {
    "combo": ("rms", "mahalanobis", "env_sk"),  # PROTOCOL_v5 (por defecto)
    "rms": ("rms",),
    "mahalanobis": ("mahalanobis",),
    "env_sk": ("env_sk",),
}
RECORDING_FACTOR = 2.0  # p de la medición = min(1, 2·p₍⌈K/2⌉₎)
SPEED_TOLERANCE = 0.05  # misma condición = velocidad (y carga) dentro del rango de la línea base ± 5 %
MIN_SECONDS = 1.0  # la estimación de la velocidad usa segmentos de 1 s
# Identificación (PROTOCOL_v4, regla C1 revisada; umbrales fijados con CWRU): ver bench/s2.py y bench/s4.py
ID_TOL = 0.02
ID_SHAFT_K_MAX = 10
ID_F_MAX_ENV = 1000.0
ID_SPEED_WINDOW = 0.05
ID_SPEED_SEG_S = 1.0
ID_SPEED_BOOT = 200
CLIP_FRACTION = 1e-4


class RotorscopeError(ValueError):
    """Error de uso con un mensaje accionable: qué falta y cómo arreglarlo."""


def n_cal_required(detector: str, alpha: float) -> int:
    """Mínimo de ventanas de calibración para que `detector` pueda dar alarma con `alpha`.

    El p-valor mínimo de la medición es 2·k/(n_cal + 1) (k = detectores combinados); hace falta que sea < α."""
    k = len(DETECTORS[detector])
    return math.floor(RECORDING_FACTOR * k / alpha + 1e-9)


REDUCED_HINT = "con estos datos puedes usar --detector rms (evidencia limitada: ver BENCHMARK §S9)"


def reduced_hint(baseline: Baseline, detector: str, alpha: float) -> str | None:
    """Sugerencia de PROTOCOL_v8 b: si `detector` no llega a su mínimo de calibración pero RMS sí. Solo se sugiere;
    nunca se cambia de detector automáticamente."""
    if (detector != "rms" and baseline.n_cal < n_cal_required(detector, alpha)
            and "rms" in baseline.detectors and baseline.n_cal >= n_cal_required("rms", alpha)):
        return REDUCED_HINT
    return None


def n_cal_message(baseline: Baseline, detector: str, alpha: float) -> str:
    """Error accionable cuando la línea base no tiene ventanas de calibración suficientes para `detector`."""
    need = n_cal_required(detector, alpha)
    hint = reduced_hint(baseline, detector, alpha)
    alt = [d for d in baseline.detectors if n_cal_required(d, alpha) <= baseline.n_cal]
    msg = (f"La línea base tiene {baseline.n_cal} ventanas de calibración y el detector '{detector}' con "
           f"α = {alpha:g} necesita al menos {need} para poder dar alarma (p-valor mínimo = {RECORDING_FACTOR:g}·"
           f"{len(DETECTORS[detector])}/(n_cal + 1)). Soluciones: crea la línea base con al menos "
           f"{2 * need * baseline.win_s:g} s de señal sana (la mitad de las ventanas calibra) o usa un α mayor.")
    if hint:
        return msg + f" O bien: {hint}; en Python, detector=\"rms\"."
    return msg + (f" Detectores que sí pueden con esta línea base: {', '.join(alt)}." if alt else "")


def recording_p(window_p: Array) -> float:
    """min(1, 2·p₍⌈K/2⌉₎): combinación de Rüger (Metrika 25: 171–178, 1978) con r = ⌈K/2⌉; válida aunque las
    ventanas dependan entre sí de cualquier forma."""
    p = np.sort(np.asarray(window_p, dtype=np.float64))
    r = math.ceil(len(p) / 2)
    return float(min(1.0, RECORDING_FACTOR * p[r - 1]))


def _hash_signals(xs: list[Array], fs: float) -> str:
    h = hashlib.sha256(f"fs={fs!r}".encode())
    for x in xs:
        h.update(np.ascontiguousarray(x, dtype="<f8").tobytes())
    return h.hexdigest()


def _as_signals(signals: Array | Sequence[Array]) -> list[Array]:
    if isinstance(signals, np.ndarray) and signals.ndim == 1:
        return [np.asarray(signals, dtype=np.float64)]
    out = [np.asarray(s, dtype=np.float64).ravel() for s in signals]
    if not out:
        raise RotorscopeError("No hay señales: pasa al menos una grabación sana para la línea base.")
    return out


def _per_signal(value: float | Sequence[float] | None, n: int, name: str) -> tuple[float, ...]:
    if value is None:
        return ()
    vals = (float(value),) * n if isinstance(value, int | float) else tuple(float(v) for v in value)
    if len(vals) != n or not all(np.isfinite(vals)) or min(vals) <= 0:
        raise RotorscopeError(f"'{name}' debe ser un número positivo o uno por señal ({n}); recibido {value!r}.")
    return vals


def _check_fs(fs: float) -> None:
    if not np.isfinite(fs) or fs < 2000.0:
        raise RotorscopeError(f"Frecuencia de muestreo fs = {fs} Hz no válida: hace falta fs ≥ 2000 Hz (las bandas de "
                              "la envolvente van de 500 Hz a 0,9·fs/2). Indica la fs real del sensor.")


def _stats(x: Array, fs: float, f_shaft: float, win_s: float) -> WindowStats:
    with np.errstate(all="ignore"):
        return raw_window_stats(x, fs, f_shaft, win_s)


@dataclass(frozen=True)
class Baseline:
    """Línea base sana de UNA máquina en UNA condición (modo principal, validado en Ottawa-I, Paderborn-C e IMS)."""

    fs: float
    win_s: float
    seed: int
    band: tuple[float, float]  # banda de envolvente elegida con la línea base (máxima curtosis espectral)
    band_index: int
    rms_ref: float
    location: Array | None  # Mahalanobis (MinCovDet); None si no hay velocidad de giro
    precision: Array | None
    cal_scores: dict[str, Array]  # scores de las ventanas de calibración, por detector base
    n_fit: int
    asset_id: str | None
    rpms: tuple[float, ...]  # una por señal de la línea base; vacío = desconocida
    loads: tuple[float, ...]
    interference: tuple[tuple[float, float], ...]  # bandas excluidas (f, margen) en Hz, PROTOCOL_v5 (b)
    data_sha256: str
    version: str = __version__
    meta: dict[str, str] = field(default_factory=dict)

    @property
    def n_cal(self) -> int:
        return len(next(iter(self.cal_scores.values())))

    @property
    def detectors(self) -> list[str]:
        """Detectores disponibles con esta línea base (Mahalanobis y el combinado necesitan la velocidad)."""
        return [d for d, parts in DETECTORS.items() if all(p in self.cal_scores for p in parts)]

    @classmethod
    def fit(cls, signals: Array | Sequence[Array], fs: float, rpm: float | Sequence[float] | None = None,
            load: float | Sequence[float] | None = None, asset_id: str | None = None,
            meta: dict[str, str] | None = None, win_s: float = 0.1, seed: int = 0,
            interference: Sequence[tuple[float, float]] = ()) -> Baseline:
        """Ajusta la línea base con grabaciones SANAS de la máquina, en orden temporal.

        rpm / load: velocidad (rpm) y carga de cada grabación (o un valor para todas); se usan para comprobar la
        validez y, la velocidad, para la feature de armónicos del eje de Mahalanobis."""
        _check_fs(fs)
        xs = _as_signals(signals)
        rpms = _per_signal(rpm, len(xs), "rpm")
        loads = _per_signal(load, len(xs), "load")
        f_shafts = [r / 60.0 for r in rpms] if rpms else [float("nan")] * len(xs)
        parts = []
        for x, fsh in zip(xs, f_shafts, strict=True):
            if len(x) < int(round(win_s * fs)):
                raise RotorscopeError(f"Una señal de la línea base dura {len(x) / fs:.3f} s: menos que una ventana "
                                      f"({win_s} s).")
            parts.append(_stats(x, fs, fsh, win_s))
        return cls.from_stats(parts, fs, rpms=rpms, loads=loads, asset_id=asset_id, meta=meta, win_s=win_s, seed=seed,
                              interference=interference, data_sha256=_hash_signals(xs, fs))

    @classmethod
    def from_stats(cls, parts: Sequence[WindowStats], fs: float, *, rpms: tuple[float, ...] = (),
                   loads: tuple[float, ...] = (), asset_id: str | None = None, meta: dict[str, str] | None = None,
                   win_s: float = 0.1, seed: int = 0, interference: Sequence[tuple[float, float]] = (),
                   data_sha256: str = "") -> Baseline:
        """Igual que `fit`, a partir de los estadísticos por ventana ya calculados de cada señal (en orden temporal).
        Lo usa `fit` y la evaluación S9 (que calcula las ventanas una vez y prueba varias longitudes de línea base)."""
        stats = concat(list(parts))
        n = len(stats.rms)
        n_fit = n // 2
        min_fit = 2 * 6 + 1 if rpms else 1  # MinCovDet necesita más ventanas que 2 × nº de features (6)
        if n_fit < min_fit:
            raise RotorscopeError(f"La línea base tiene {n} ventanas de {win_s} s; hacen falta al menos {2 * min_fit} "
                                  f"(≥ {2 * min_fit * win_s:.1f} s de señal sana).")
        fit, cal = subset(stats, slice(0, n_fit)), subset(stats, slice(n_fit, n))
        allowed = allowed_bands(fs, list(interference)) if interference else None
        band_index = select_band(fit, allowed)
        rms_ref = float(np.median(fit.rms))
        cal_scores = {"rms": cal.rms, "env_sk": cal.band_env[:, band_index]}
        location = precision = None
        if rpms:
            bl = RobustBaseline.fit(protocol_features(fit, rms_ref, band_index), seed=seed)
            location, precision = bl.location, bl.precision
            cal_scores["mahalanobis"] = bl.score(protocol_features(cal, rms_ref, band_index))
        return cls(fs=float(fs), win_s=float(win_s), seed=int(seed), band=candidate_bands(fs)[band_index],
                   band_index=band_index, rms_ref=rms_ref, location=location, precision=precision,
                   cal_scores=cal_scores, n_fit=n_fit, asset_id=asset_id, rpms=rpms, loads=loads,
                   interference=tuple((float(f), float(m)) for f, m in interference),
                   data_sha256=data_sha256, meta=dict(meta or {}))

    def scores(self, stats: WindowStats) -> dict[str, Array]:
        """Score por ventana de cada detector base disponible (score alto = anómalo)."""
        out = {"rms": stats.rms, "env_sk": stats.band_env[:, self.band_index]}
        if self.location is not None and self.precision is not None:
            out["mahalanobis"] = RobustBaseline(self.location, self.precision).score(
                protocol_features(stats, self.rms_ref, self.band_index))
        return out

    # ------------------------------------------------------------------------------------------- serialización
    def save(self, path: str | Path) -> tuple[Path, Path]:
        """Guarda `path`.npz (arrays) y `path`.json (versión, configuración, metadatos y hash de los datos)."""
        p = Path(path)
        npz, js = p.with_suffix(".npz"), p.with_suffix(".json")
        arrays = {f"cal_{k}": v for k, v in self.cal_scores.items()}
        if self.location is not None and self.precision is not None:
            arrays |= {"location": self.location, "precision": self.precision}
        with npz.open("wb") as fh:
            np.savez(fh, **arrays)  # type: ignore[arg-type]
        info = {k: v for k, v in asdict(self).items() if k not in ("location", "precision", "cal_scores")}
        info |= {"format_version": FORMAT_VERSION, "n_cal": self.n_cal, "detectors": self.detectors}
        js.write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
        return npz, js

    @classmethod
    def load(cls, path: str | Path) -> Baseline:
        p = Path(path)
        npz, js = p.with_suffix(".npz"), p.with_suffix(".json")
        if not npz.exists() or not js.exists():
            raise RotorscopeError(f"No encuentro la línea base '{p}': hacen falta {npz.name} y {js.name} (créalas con "
                                  "`rotorscope fit-baseline`).")
        info = json.loads(js.read_text(encoding="utf-8"))
        if info.get("format_version") != FORMAT_VERSION:
            raise RotorscopeError(f"{js.name} tiene formato {info.get('format_version')}; esta versión lee el "
                                  f"{FORMAT_VERSION}. Vuelve a crear la línea base.")
        with np.load(npz) as z:
            arr = {k: np.asarray(z[k], dtype=np.float64) for k in z.files}
        return cls(fs=float(info["fs"]), win_s=float(info["win_s"]), seed=int(info["seed"]),
                   band=(float(info["band"][0]), float(info["band"][1])), band_index=int(info["band_index"]),
                   rms_ref=float(info["rms_ref"]), location=arr.get("location"), precision=arr.get("precision"),
                   cal_scores={k[4:]: v for k, v in arr.items() if k.startswith("cal_")}, n_fit=int(info["n_fit"]),
                   asset_id=info["asset_id"], rpms=tuple(info["rpms"]), loads=tuple(info["loads"]),
                   interference=tuple((float(f), float(m)) for f, m in info["interference"]),
                   data_sha256=str(info["data_sha256"]), version=str(info["version"]), meta=dict(info["meta"]))


# ------------------------------------------------------------------------------------------------------- validez
@dataclass(frozen=True)
class Validity:
    """Validez de usar esta línea base con esta medición (definición de Julián, PROGRESS.md, Paso 6).

    status: "verified" (misma máquina y condición), "not_validated" (otra máquina o condición: modo entre
    máquinas, no validado) o "unverifiable" (faltan datos para comprobarlo)."""

    status: str
    issues: tuple[str, ...]


def _outside(value: float, ref: tuple[float, ...]) -> bool:
    return not (min(ref) * (1 - SPEED_TOLERANCE) <= value <= max(ref) * (1 + SPEED_TOLERANCE))


def check_validity(baseline: Baseline, fs: float, asset_id: str | None, rpm: float | None,
                   load: float | None) -> Validity:
    """fs distinta = error; otra máquina o condición = "not_validated"; faltan datos = "unverifiable"."""
    if not math.isclose(fs, baseline.fs, rel_tol=1e-9):
        raise RotorscopeError(f"La medición tiene fs = {fs:g} Hz y la línea base {baseline.fs:g} Hz. Con otra fs no "
                              "se calcula nada: remuestrea la señal a la fs de la línea base o crea una línea base "
                              "con esta fs.")
    mismatch: list[str] = []
    missing: list[str] = []
    if asset_id is None or baseline.asset_id is None:
        missing.append("asset_id_missing")
    elif asset_id != baseline.asset_id:
        mismatch.append("other_machine")
    if rpm is None or not baseline.rpms:
        missing.append("speed_missing")
    elif _outside(rpm, baseline.rpms):
        mismatch.append("speed_outside")
    if load is not None and baseline.loads:
        if _outside(load, baseline.loads):
            mismatch.append("load_outside")
    else:
        missing.append("load_not_compared")  # la carga solo se compara si se conoce en las dos (nota, no bloquea)
    status = "not_validated" if mismatch else (
        "unverifiable" if any(m != "load_not_compared" for m in missing) else "verified")
    return Validity(status, tuple(mismatch + missing))


# ----------------------------------------------------------------------------------------------------- diagnosis
@dataclass
class Diagnosis:
    """Resultado de `diagnose`. Códigos (no texto) para que el informe los traduzca; ver report.py."""

    alarm: bool
    p_value: float  # p-valor conformal de la medición (no es una probabilidad de fallo)
    detector: str
    alpha: float
    defect: str  # "outer" | "inner" | "ball" | "cage" | "ABSTAIN"
    abstain_reasons: list[str]
    validity: str
    validity_issues: list[str]
    warnings: list[str]
    assumptions: list[str]
    window_s: float
    window_p: list[float]  # p-valor por ventana del detector elegido
    component_p: dict[str, list[float]]  # p-valor por ventana de cada detector base
    evidence: dict[str, dict[str, Any]]  # geometría → defecto → {score, peaks: [[etiqueta, f_esperada, f, z, usable]]}
    defect_frequencies: dict[str, dict[str, float]]  # geometría → BPFO/BPFI/BSF/FTF (Hz)
    geometries: dict[str, dict[str, Any]]
    f_shaft: float | None  # Hz usada en la identificación (estimada de la señal, PROTOCOL_v4)
    sigma_f: float | None
    envelope: dict[str, Any] | None  # {"band": [lo, hi], "freqs": [...], "amplitude": [...]} (solo con alarma)
    measurement: dict[str, Any]  # fs, rpm, load, asset_id, duración
    baseline: dict[str, Any]  # asset_id, rpm, load, n_fit, n_cal, banda, hash
    config: dict[str, Any]
    version: str = __version__

    @property
    def state(self) -> str:
        """"healthy" (sin alarma), "fault" (alarma con defecto identificado) o "unknown" (alarma y abstención)."""
        if not self.alarm:
            return "healthy"
        return "unknown" if self.defect == ABSTAIN else "fault"

    def to_dict(self) -> dict[str, Any]:
        return _jsonable({**asdict(self), "state": self.state})  # type: ignore[no-any-return]

    def to_json(self, path: str | Path) -> Path:
        p = Path(path)
        p.write_text(json.dumps(self.to_dict(), indent=1, ensure_ascii=False), encoding="utf-8")
        return p

    @classmethod
    def from_json(cls, path: str | Path) -> Diagnosis:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        d.pop("state", None)
        names = set(cls.__dataclass_fields__)
        unknown = set(d) - names
        if unknown:
            raise RotorscopeError(f"{path} no parece un diagnóstico de Rotorscope (campos desconocidos: "
                                  f"{sorted(unknown)}).")
        d["window_p"] = [float("nan") if v is None else v for v in d["window_p"]]
        return cls(**d)


def _jsonable(o: Any) -> Any:
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, list | tuple):
        return [_jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return [_jsonable(v) for v in o.tolist()]
    if isinstance(o, np.bool_ | bool):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, float | np.floating):
        return float(o) if np.isfinite(o) else None
    return o


def detection_p(baseline: Baseline, stats: WindowStats, detector: str) -> tuple[Array, dict[str, Array]]:
    """p-valor conformal por ventana del detector (Bonferroni si combina varios) y de cada detector base. La decisión
    de la medición es recording_p(p) < α. No comprueba n_cal: eso lo hace `diagnose` (y S9) antes."""
    scores = baseline.scores(stats)
    comp = {d: p_values(baseline.cal_scores[d], scores[d]) for d in DETECTORS[detector]}
    k = len(comp)
    wp = np.minimum(1.0, k * np.min(np.vstack(list(comp.values())), axis=0)) if k > 1 else next(iter(comp.values()))
    return np.asarray(wp, dtype=np.float64), comp


def _geometries(bearing: BearingGeometry | Sequence[BearingGeometry] | None) -> dict[str, BearingGeometry]:
    if bearing is None:
        return {}
    items = [bearing] if isinstance(bearing, BearingGeometry) else list(bearing)
    return {g.name: g for g in items}


def diagnose(signal: Array, fs: float, baseline: Baseline, *, rpm: float | None = None, load: float | None = None,
             asset_id: str | None = None, bearing: BearingGeometry | Sequence[BearingGeometry] | None = None,
             detector: str = "combo", alpha: float = 0.05, z_min: float = 25.0, m_min: float = 5.0,
             rpm_nominal: float | None = None) -> Diagnosis:
    """Compara una medición con la línea base sana: alarma calibrada y, si hay alarma, qué pieza falla o ABSTAIN.

    rpm: velocidad medida (tacómetro). rpm_nominal: velocidad de placa o consigna del variador; si no hay `rpm`, la
    velocidad real se estima de la señal en ±5 % de ella (estimador de un pico, PROTOCOL_v6 a) con su incertidumbre.
    EXPERIMENTAL: validado solo en CWRU; en Ottawa y Paderborn falló con frecuencia (BENCHMARK §S7). Si f̂ cae en el
    10 % exterior de la ventana, la identificación se abstiene (rpm_uncertain; adenda POST-HOC de PROTOCOL_v6).
    Sin ninguna de las dos no se identifica la pieza (rpm_missing)."""
    if detector not in DETECTORS:
        raise RotorscopeError(f"Detector '{detector}' desconocido. Opciones: {', '.join(DETECTORS)}.")
    if not 0 < alpha < 1:
        raise RotorscopeError(f"α = {alpha} no válido: debe estar entre 0 y 1 (p. ej. 0.05).")
    if detector not in baseline.detectors:
        raise RotorscopeError(f"El detector '{detector}' necesita Mahalanobis, y la línea base se creó sin velocidad "
                              "de giro. Vuelve a crearla con --rpm, o usa --detector rms o env_sk.")
    need = n_cal_required(detector, alpha)
    if baseline.n_cal < need:
        raise RotorscopeError(n_cal_message(baseline, detector, alpha))
    if rpm_nominal is not None and not (np.isfinite(rpm_nominal) and rpm_nominal > 0):
        raise RotorscopeError(f"rpm_nominal = {rpm_nominal}: debe ser una velocidad positiva en rpm.")
    x = np.asarray(signal, dtype=np.float64).ravel()
    if len(x) < MIN_SECONDS * fs:
        raise RotorscopeError(f"La medición dura {len(x) / fs:.2f} s; hace falta al menos {MIN_SECONDS:g} s.")
    warnings: list[str] = []
    ref = rpm if rpm is not None else rpm_nominal  # referencia de la búsqueda de f̂ (±5 %)
    est = (estimate_shaft_frequency(x, fs, ref / 60.0, ID_SPEED_WINDOW, ID_SPEED_SEG_S, ID_SPEED_BOOT, baseline.seed)
           if ref is not None else None)
    from_nominal = rpm is None and est is not None
    if from_nominal:  # EXPERIMENTAL: validado solo en CWRU (BENCHMARK §S7)
        warnings += ["rpm_from_nominal", "rpm_nominal_experimental"]
    rpm_eff = rpm if rpm is not None else (60.0 * est.f_hat if est is not None else None)
    validity = check_validity(baseline, fs, asset_id, rpm_eff, load)
    if len(DETECTORS[detector]) == 1:  # detector reducido (PROTOCOL_v8 b): evidencia limitada, BENCHMARK §S9
        warnings.append("single_detector")
    if baseline.n_cal < 2 * need:  # puede alarmar, pero solo si la mitad de las ventanas supera a casi toda la cal.
        warnings.append("low_calibration")
    if validity.status == "not_validated":
        warnings.append("cross_machine")
    if rpm_eff is not None:
        f_feat = rpm_eff / 60.0
    elif baseline.rpms:
        f_feat = float(np.median(baseline.rpms)) / 60.0
        if "mahalanobis" in DETECTORS[detector]:
            warnings.append("rpm_from_baseline")
    else:
        f_feat = float("nan")
    stats = _stats(x, fs, f_feat, baseline.win_s)
    wp, comp = detection_p(baseline, stats, detector)
    p_rec = recording_p(wp)
    alarm = bool(p_rec < alpha)

    geoms = _geometries(bearing)
    clipped = is_clipped(x, CLIP_FRACTION)
    ev_by_geom: dict[str, Any] = {}
    f_hat = sigma = None
    env = None
    unc = False
    if alarm and est is not None:
        f_hat, sigma = est.f_hat, est.sigma_f
        if est.at_edge:
            warnings.append("speed_estimate_at_edge")
        band = max_sk_band(x, fs)
        f, a = envelope_spectrum(x, fs, band)
        sel = f <= ID_F_MAX_ENV
        f, a = f[sel], a[sel]
        env = {"band": list(band), "freqs": f, "amplitude": a}
        ev_by_geom = {name: evidence(a, f, f_hat, g, ID_TOL, ID_SHAFT_K_MAX, sigma) for name, g in geoms.items()}
        # Paso 7: si la incertidumbre de f̂ solapa bandas de dos defectos o de un defecto y el eje → rpm_uncertain
        df_bin = float(f[1] - f[0])
        unc = est.at_edge or any(rpm_uncertain(g, f_hat, sigma, df_bin, ID_SHAFT_K_MAX) for g in geoms.values())
        # adenda POST-HOC de PROTOCOL_v6: f̂ en el 10 % exterior de la ventana alrededor de la nominal → rpm_uncertain
        if from_nominal and in_outer_band(est.f_hat, est.f_ref, ID_SPEED_WINDOW):
            unc = True
            if not est.at_edge:
                warnings.append("speed_estimate_near_edge")
    policy = Policy(z_min, m_min, CLIP_FRACTION, overlap_rule="any")
    rpm_id = f_hat * 60.0 if f_hat is not None else rpm
    ident = identify(ev_by_geom, geoms, policy, alarm=alarm, rpm=rpm_id, fs=fs, clipped=clipped, rpm_uncertain=unc)
    if not alarm:  # sin alarma no se identifica (no se calcula la evidencia): solo consta "no_alarm"
        ident.reasons = ["no_alarm"]
    evid = {g: {d: {"score": e.score, "n_usable": e.n_usable,
                    "peaks": [[p.label, p.f_expected, p.f_found, p.z, p.usable] for p in e.peaks]}
                for d, e in ev.items()} for g, ev in ev_by_geom.items()}
    f_def = {g: defect_frequencies(geo, f_hat) for g, geo in geoms.items()} if f_hat is not None else {}
    return Diagnosis(
        alarm=alarm, p_value=p_rec, detector=detector, alpha=float(alpha), defect=ident.defect,
        abstain_reasons=list(dict.fromkeys(ident.reasons)), validity=validity.status,
        validity_issues=list(validity.issues), warnings=warnings,
        assumptions=["exchangeable", "marginal", "not_probability", "lab_only", "identification_rules"],
        window_s=baseline.win_s, window_p=[float(v) for v in wp],
        component_p={d: [float(v) for v in p] for d, p in comp.items()}, evidence=evid,
        defect_frequencies=f_def,
        geometries={n: {"source": g.source, "verified": g.verified, "n_balls": g.n_balls, "d_ball": g.d_ball,
                        "d_pitch": g.d_pitch, "contact_angle_deg": g.contact_angle_deg} for n, g in geoms.items()},
        f_shaft=f_hat, sigma_f=sigma, envelope=env,
        measurement={"fs": float(fs), "rpm": rpm, "load": load, "asset_id": asset_id, "seconds": len(x) / fs,
                     "clipped": clipped, "rpm_nominal": rpm_nominal if from_nominal else None,
                     "rpm_estimated": 60.0 * est.f_hat if from_nominal and est is not None else None,
                     "rpm_estimated_sigma": 60.0 * est.sigma_f if from_nominal and est is not None else None,
                     "rpm_estimate_status": "experimental" if from_nominal else None},
        baseline={"asset_id": baseline.asset_id, "rpm": list(baseline.rpms), "load": list(baseline.loads),
                  "n_fit": baseline.n_fit, "n_cal": baseline.n_cal, "band": list(baseline.band),
                  "data_sha256": baseline.data_sha256, "version": baseline.version},
        config={"z_min": z_min, "m_min": m_min, "window_s": baseline.win_s, "n_cal_required": need,
                "speed_tolerance": SPEED_TOLERANCE, "interference": [list(b) for b in baseline.interference]},
    )
