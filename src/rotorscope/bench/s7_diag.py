"""Adenda POST-HOC de PROTOCOL_v6 (PROTOCOL.md): (b) efecto descriptivo de la regla del 10 % exterior sobre las filas
de S7 y (c) diagnóstico de la velocidad registrada en Ottawa. Descriptivo: sin veredicto; no cambia results/s7/.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy import signal as sps

from rotorscope.bench import s7
from rotorscope.dsp import Array
from rotorscope.identify import ABSTAIN
from rotorscope.io import ottawa
from rotorscope.speed import estimate_shaft_frequency, in_outer_band

ARM = "estimated_outer_rule"
DIAG: dict[str, Any] = {
    "protocol": "PROTOCOL.md, PROTOCOL_v6 adenda POST-HOC (c)",
    "decimate": 20, "nperseg_s": 4.0, "overlap": 0.5, "pad": 4,
    "peak_half_hz": 0.3, "bg_half_hz": 5.0, "bg_gap_hz": 1.0, "support_db": 6.0, "support_min": 2,
    "harmonics": [1, 2, 3], "match_rel": 0.01, "sync_rpm": 1800.0, "max_slip": 0.05, "line_sep_hz": 0.25,
}


# ------------------------------------------------------------------------------------- (b) regla sobre S7
def posthoc_rows(speed: pd.DataFrame, ids: pd.DataFrame) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Marca cada fila de velocidad con la regla y añade a las de identificación el brazo ARM (ABSTAIN si marcada)."""
    sp = speed.to_dict("records")
    for r in sp:
        r["outer_flag"] = in_outer_band(r["f_hat"], r["f_nominal"], s7.CONFIG["rel_window"])
    flag = {(r["source"], r["id"]): r["outer_flag"] for r in sp}
    rows = [{**r, "reasons": json.loads(r["reasons"]) if isinstance(r["reasons"], str) else list(r["reasons"])}
            for r in ids.to_dict("records")]
    extra = []
    for r in rows:
        if r["arm"] == "estimated":
            f = flag[(r["source"], r["id"])]
            extra.append({**r, "arm": ARM, "pred": ABSTAIN if f else r["pred"],
                          "reasons": list(dict.fromkeys(r["reasons"] + ["rpm_uncertain"])) if f else r["reasons"]})
    return sp, rows + extra


def posthoc_summary(sp: list[dict[str, Any]], rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for s in s7.SOURCES:
        ss = [r for r in sp if r["source"] == s]
        if not ss:
            continue
        large = [r for r in ss if r["large"]]
        flagged = [r for r in ss if r["outer_flag"]]
        rs = [r for r in rows if r["source"] == s]
        arms = {}
        for arm in ("estimated", ARM):
            ra = [r for r in rs if r["arm"] == arm]
            us = s7._units(ra)
            arms[arm] = {"n_recordings": len(ra), "n_units": len(us), "coverage": s7._boot(us, s7._cov),
                         "precision": s7._boot(us, s7._prec)}
        paired = [[r for r in u if r["arm"] in ("estimated", ARM)] for u in s7._units(rs)]

        def diff(fn: Any) -> Any:
            return lambda q: fn([r for r in q if r["arm"] == ARM]) - fn([r for r in q if r["arm"] == "estimated"])

        out[s] = {"n_recordings": len(ss), "n_flagged": len(flagged),
                  "n_flagged_large": sum(r["large"] for r in flagged),
                  "n_flagged_not_large": sum(not r["large"] for r in flagged),
                  "n_large": len(large), "n_large_captured": sum(r["outer_flag"] for r in large),
                  "identification": arms,
                  "rule_minus_estimated": {"coverage": s7._boot(paired, diff(s7._cov)),
                                           "precision": s7._boot(paired, diff(s7._prec))}}
    return out


def posthoc_report(res: dict[str, Any], commit: str) -> str:
    ci = s7._ci
    L = ["# Rotorscope · S7 post-hoc — regla del 10 % exterior (DESCRIPTIVO, sin veredicto)", "",
         f"Adenda POST-HOC de PROTOCOL_v6 (b), commit `{commit}`. **La regla se declaró después de ver S7**: "
         "estas cifras describen qué habría hecho sobre las mismas grabaciones; no la validan. `results/s7/` no "
         "cambia. Regla: si |f̂/f_nominal − 1| > 4,5 % (10 % exterior de la ventana de ±5 %) → "
         "ABSTAIN(rpm_uncertain). Error grande = |f̂ − f| > 1 % de f. IC 95 % por bootstrap de unidades.", "",
         "## Qué grabaciones marca la regla", "",
         "| fuente | grabaciones | marcadas | marcadas con error grande (capturadas) | marcadas sin error grande "
         "(abstención innecesaria) | errores grandes capturados |", "|---|---|---|---|---|---|"]
    for s, v in res.items():
        L.append(f"| {s} | {v['n_recordings']} | {v['n_flagged']} | {v['n_flagged_large']} | "
                 f"{v['n_flagged_not_large']} | {v['n_large_captured']} de {v['n_large']} |")
    L += ["", "## Identificación (grabaciones con defecto, alarma supuesta, como en S7)", "",
          "| fuente | brazo | grabaciones / unidades | cobertura [IC] | precisión condicionada [IC] |",
          "|---|---|---|---|---|"]
    for s, v in res.items():
        for arm, name in (("estimated", "estimada (S7)"), (ARM, "estimada + regla del 10 % exterior")):
            a = v["identification"][arm]
            L.append(f"| {s} | {name} | {a['n_recordings']} / {a['n_units']} | {ci(a['coverage'])} | "
                     f"{ci(a['precision'])} |")
        d = v["rule_minus_estimated"]
        L.append(f"| {s} | diferencia pareada (con regla − sin ella) | | {ci(d['coverage'])} | {ci(d['precision'])} |")
    L += ["", "CWRU es el conjunto de desarrollo. Precisión '—' = el brazo no contesta nunca.",
          "Errores grandes: " + ", ".join(f"{s} {v['n_large']}" for s, v in res.items()) + ".", ""]
    return "\n".join(L)


def run_posthoc(s7_dir: Path, out: Path, commit: str) -> dict[str, Any]:
    sp, rows = posthoc_rows(pd.read_parquet(s7_dir / "speed_rows.parquet"),
                            pd.read_parquet(s7_dir / "identification_rows.parquet"))
    res = posthoc_summary(sp, rows)
    out.mkdir(parents=True, exist_ok=True)
    (out / "git_hash.txt").write_text(commit + "\n")
    pd.DataFrame(sp).to_parquet(out / "speed_rows_flagged.parquet", compression="zstd", index=False)
    (out / "metrics.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    (out / "report.md").write_text(posthoc_report(res, commit), encoding="utf-8")
    return res


# ------------------------------------------------------------------------------------- (c) Ottawa
def welch_spectrum(x: Array, fs: float) -> tuple[Array, Array]:
    c = DIAG
    xd = np.asarray(sps.decimate(np.asarray(x, dtype=np.float64), c["decimate"], ftype="fir"), dtype=np.float64)
    fsd = fs / c["decimate"]
    n = int(round(c["nperseg_s"] * fsd))
    f, p = sps.welch(xd, fsd, window="hann", nperseg=n, noverlap=int(n * c["overlap"]), nfft=c["pad"] * n)
    return np.asarray(f, dtype=np.float64), np.asarray(p, dtype=np.float64)


def prominence_db(f: Array, p: Array, g: float) -> float:
    """10·log10(máx. de P en g ± 0,3 Hz / mediana de P en g ± 5 Hz sin g ± 1 Hz)."""
    c = DIAG
    peak = p[(f >= g - c["peak_half_hz"]) & (f <= g + c["peak_half_hz"])].max()
    d = np.abs(f - g)
    bg = float(np.median(p[(d <= c["bg_half_hz"]) & (d > c["bg_gap_hz"])]))
    return float(10 * np.log10(peak / bg))


def diag_row(rec_meta: dict[str, Any], x: Array, fs: float) -> dict[str, Any]:
    c, k7 = DIAG, s7.CONFIG
    f, p = welch_spectrum(x, fs)
    f_reg = float(rec_meta["rpm"]) / 60.0
    f_nom = ottawa.NOMINAL_RPM / 60.0
    e = estimate_shaft_frequency(x, fs, f_nom, k7["rel_window"], k7["seg_s"], k7["speed_boot"], k7["seed"])
    row: dict[str, Any] = {"file": rec_meta["file"], "bearing": rec_meta["bearing"], "state": rec_meta["state"],
                           "rpm_source": rec_meta["rpm_source"], "rpm_registered": 60 * f_reg,
                           "rpm_estimated": 60 * e.f_hat, "f_registered": f_reg, "f_estimated": e.f_hat}
    sup = {}
    for name, fr in (("reg", f_reg), ("est", e.f_hat)):
        proms = [prominence_db(f, p, k * fr) for k in c["harmonics"]]
        for k, v in zip(c["harmonics"], proms, strict=True):
            row[f"prom_{name}_{k}x_db"] = v
        sup[name] = sum(v >= c["support_db"] for v in proms) >= c["support_min"]
        row[f"support_{name}"] = sup[name]
    match = abs(f_reg - e.f_hat) <= c["match_rel"] * f_reg
    row["match"] = match
    row["class"] = ("coinciden" if match else "referencia dudosa" if (not sup["reg"] and sup["est"])
                    else "registrada con soporte" if sup["reg"] else "indeterminado")
    for name, rpm in (("reg", 60 * f_reg), ("est", 60 * e.f_hat)):
        slip = (c["sync_rpm"] - rpm) / c["sync_rpm"]
        row[f"slip_{name}"] = slip
        row[f"four_pole_60hz_{name}"] = bool(0 < slip <= c["max_slip"])
    row["est_minus_30hz"] = e.f_hat - 30.0
    row["prom_60hz_db"] = prominence_db(f, p, 60.0)
    row["prom_120hz_db"] = prominence_db(f, p, 120.0)
    row["two_est_separable_from_60hz"] = bool(abs(2 * e.f_hat - 60.0) >= c["line_sep_hz"])
    return row


def diag_report(df: pd.DataFrame, commit: str, mismatch: float) -> str:
    n = s7._num
    L = ["# Rotorscope · Diagnóstico de la velocidad registrada en Ottawa (DESCRIPTIVO)", "",
         f"Adenda POST-HOC de PROTOCOL_v6 (c), commit `{commit}`. Ningún veredicto anterior cambia. Espectro de Welch "
         "(segmentos de 4 s, bin 0,0625 Hz). Prominencia de k·f (k = 1, 2, 3) = pico en ±0,3 Hz frente a la mediana "
         "del fondo en ±5 Hz (sin ±1 Hz). Soporte = ≥ 2 de 3 armónicos con ≥ 6 dB.",
         f"f_est coincide con `results/s7/speed_rows.parquet` (máxima diferencia {mismatch:.2e} Hz).", "",
         "## Clasificación por fichero", ""]
    for k, v in df["class"].value_counts().items():
        L.append(f"- {k}: {v} de {len(df)}")
    L += ["", "| fichero | rpm registrada | rpm estimada | prom. registrada 1×/2×/3× (dB) | prom. estimada 1×/2×/3× "
          "(dB) | clase |", "|---|---|---|---|---|---|"]
    for r in df.to_dict("records"):
        pr = "/".join(n(r[f"prom_reg_{k}x_db"], 1) for k in (1, 2, 3))
        pe = "/".join(n(r[f"prom_est_{k}x_db"], 1) for k in (1, 2, 3))
        L.append(f"| {r['file']} | {n(r['rpm_registered'], 0)} | {n(r['rpm_estimated'], 1)} | {pr} | {pe} | "
                 f"{r['class']} |")
    est = df["rpm_estimated"]
    L += ["", "## ¿Motor de inducción de 4 polos a 60 Hz o artefacto de la red?", "",
          f"- rpm estimada: {n(est.min(), 1)}–{n(est.max(), 1)} (deslizamiento respecto a 1800 rpm: "
          f"{n(100 * df['slip_est'].min(), 2)} %–{n(100 * df['slip_est'].max(), 2)} %). Compatibles con 4 polos a "
          f"60 Hz (0 < s ≤ 5 %): {int(df['four_pole_60hz_est'].sum())} de {len(df)}.",
          f"- rpm registrada > 1800 (imposible para ese motor conectado directamente a la red; posible con variador): "
          f"{int((df['rpm_registered'] > 1800).sum())} de {len(df)} ficheros.",
          f"- |f_est − 30,000 Hz|: {n(df['est_minus_30hz'].abs().min(), 3)}–"
          f"{n(df['est_minus_30hz'].abs().max(), 3)} Hz; "
          f"2·f_est separable de 60 Hz (≥ 0,25 Hz) en {int(df['two_est_separable_from_60hz'].sum())} de {len(df)}.",
          f"- Prominencia en 60 Hz: mediana {n(df['prom_60hz_db'].median(), 1)} dB; en 120 Hz: "
          f"{n(df['prom_120hz_db'].median(), 1)} dB.", ""]
    return "\n".join(L)


def _mismatch(df: pd.DataFrame, s7_dir: Path) -> float:
    sp = pd.read_parquet(s7_dir / "speed_rows.parquet")
    ref = dict(zip(sp.loc[sp.source == "Ottawa", "id"], sp.loc[sp.source == "Ottawa", "f_hat"], strict=True))
    return float(max((abs(ref[f] - fe) for f, fe in zip(df["file"], df["f_estimated"], strict=True) if f in ref),
                     default=0.0))


def report_only(s7_dir: Path, out: Path) -> None:
    """Solo presentación: report.md desde ottawa_speed_diag.csv, sin cargar datos; comprueba que el CSV no cambia."""
    import hashlib

    csv = out / "ottawa_speed_diag.csv"
    before = hashlib.sha256(csv.read_bytes()).hexdigest()
    df = pd.read_csv(csv)
    commit = (out / "git_hash.txt").read_text().strip()
    (out / "report.md").write_text(diag_report(df, commit, _mismatch(df, s7_dir)), encoding="utf-8")
    if hashlib.sha256(csv.read_bytes()).hexdigest() != before:
        raise SystemExit("ottawa_speed_diag.csv cambió: no debería")


def run_diag(root: Path, s7_dir: Path, out: Path, commit: str) -> pd.DataFrame:
    np.seterr(all="ignore")
    rows = []
    for _, path in sorted(ottawa.find_files(root / "ottawa").items()):
        rec = ottawa.load(path)
        rows.append(diag_row(dict(rec.meta), rec.signal, rec.fs))
    df = pd.DataFrame(rows)
    mism = _mismatch(df, s7_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "git_hash.txt").write_text(commit + "\n")
    (out / "config.yaml").write_text(yaml.safe_dump(DIAG, allow_unicode=True), encoding="utf-8")
    df.to_csv(out / "ottawa_speed_diag.csv", index=False)
    (out / "report.md").write_text(diag_report(df, commit, float(mism)), encoding="utf-8")
    return df
