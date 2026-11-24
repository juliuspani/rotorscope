"""Evaluación FINAL (test). Uso: uv run python -m rotorscope.bench.final [--step PASO] [--replot]

PASO: s2, s3, s4, s5, s4_v5, s7, s7_posthoc, s7_diag o s9 (sin --step: S1).

Se niega a ejecutarse si PROTOCOL.md no está guardado en git sin cambios, o si results/<paso>/ ya existe (una vez).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from rotorscope.bench.baselines import METHODS
from rotorscope.bench.evaluate import CONFIG, Unit, make_unit, run_all
from rotorscope.io import ottawa
from rotorscope.viz import envelope_spectrum_figure, fpr_vs_alpha_figure, pvalues_time_figure

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results" / "s1"
LABELS = ["developing", "faulty"]
FIG_BEARING = 6  # primer rodamiento de pista externa (regla fijada en PROTOCOL.md)


class ProtocolNotFrozen(RuntimeError):
    pass


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


def check_protocol_committed(repo: Path) -> str:
    """Devuelve el hash de HEAD si PROTOCOL.md está versionado y sin cambios; si no, lanza ProtocolNotFrozen."""
    try:
        _git(repo, "ls-files", "--error-unmatch", "PROTOCOL.md")
    except subprocess.CalledProcessError as e:
        raise ProtocolNotFrozen("PROTOCOL.md no está guardado en el repositorio") from e
    if _git(repo, "status", "--porcelain", "--", "PROTOCOL.md"):
        raise ProtocolNotFrozen("PROTOCOL.md tiene cambios sin guardar: haz commit antes de evaluar")
    return _git(repo, "rev-parse", "HEAD")


def scenario_group(bearing: int) -> str:
    """Grupo del escenario II (PROTOCOL.md): modelo si está verificado; si no, condición de carga documentada."""
    if len(ottawa.MODEL_BY_BEARING) == 20:
        return ottawa.MODEL_BY_BEARING[bearing]
    return "0N_bola_11-15" if 11 <= bearing <= 15 else "400N"


def load_units(root: Path, source_model: Any = None) -> tuple[list[Unit], dict[str, Any]]:
    files = ottawa.find_files(root)
    missing = [(b, s) for b in range(1, 21) for s in range(3) if (b, s) not in files]
    if missing:
        raise SystemExit(f"Faltan ficheros de Ottawa: {missing[:6]}... Ejecuta scripts/get_data.py")
    units, audit = [], {}
    for b in range(1, 21):
        recs = {s: ottawa.load(files[(b, s)]) for s in range(3)}
        keys = ("file", "rpm", "rpm_source", "load_N", "n_columns")
        audit[f"{b:02d}"] = {ottawa.STATES[s]: {k: r.meta[k] for k in keys} | {"n": len(r.signal)}
                             for s, r in recs.items()}
        units.append(make_unit(f"ottawa-{b:02d}", scenario_group(b), recs[0],
                               {"developing": recs[1], "faulty": recs[2]}, source_model))
    return units, audit


def verdict(res: dict[str, Any]) -> tuple[str, list[str]]:
    """Aplica literalmente la regla de decisión de PROTOCOL.md (S1)."""
    rI = res["I"]["methods"]
    viol_I = [a for a, v in rI["rotorscope"]["by_alpha"].items()
              if v["validity"]["attainable"] and v["validity"]["violation"]]
    unattainable_I = [a for a, v in rI["rotorscope"]["by_alpha"].items() if not v["validity"]["attainable"]]
    det = rI["rotorscope"]["by_alpha"][str(CONFIG["alpha_operational"])]["detect_faulty"]["rate"]
    viol_II = [a for a, v in res["II"]["methods"]["rotorscope"]["by_alpha"].items()
               if v["validity"]["violation"]] if "methods" in res["II"] else []
    refs = [m for m in METHODS if m != "rotorscope"]
    best = max(refs, key=lambda m: rI[m]["auroc_faulty"]["mean"])
    au_r, au_b = rI["rotorscope"]["auroc_faulty"]["mean"], rI[best]["auroc_faulty"]["mean"]
    diff_hi = res["I"]["paired"][best]["faulty"]["auroc_diff"]["hi"]
    reasons = [f"violaciones I: {viol_I or 'ninguna'} (α no alcanzables en I, ni cumplidos ni violados: "
               f"{unattainable_I or 'ninguno'})", f"detección 'fallo' (I, α=0,05) = {det:.3f}",
               f"violaciones II: {viol_II or 'ninguna'}",
               f"AUROC I rotorscope = {au_r:.3f} vs mejor referencia ({best}) = {au_b:.3f}; "
               f"IC sup. de la diferencia = {diff_hi:.3f}"]
    if viol_I or det < 0.50:
        return "NO-GO", reasons
    beats = au_r >= au_b and diff_hi >= 0
    if det >= 0.80 and beats and not viol_II:
        return "GO", reasons
    why = []
    if viol_II:
        why.append("violación en II → la línea base por máquina pasa a ser requisito documentado")
    if not beats:
        why.append("no supera a la mejor referencia → el valor está en la calibración y la abstención")
    if det < 0.80:
        why.append("detección de 'fallo' entre 0,50 y 0,80")
    return "REVISAR", reasons + why


def _fmt_ci(d: dict[str, float], key: str = "mean") -> str:
    return f"{d[key]:.3f} [{d['lo']:.3f}, {d['hi']:.3f}]"


def _fmt_cp(d: dict[str, float]) -> str:
    return f"{d['k']}/{d['n']} = {d['rate']:.2f} [{d['lo']:.2f}, {d['hi']:.2f}]"


def report(res: dict[str, Any], v: tuple[str, list[str]], commit: str, groups: dict[str, list[str]]) -> str:
    L = ["# Rotorscope · S1 — Ottawa UORED-VAFCLS (test)", "",
         f"Protocolo: `PROTOCOL.md` (S1) congelado en el commit `{commit}`. Ventanas de {CONFIG['win_s']} s; "
         f"alarma de grabación = ≥ {CONFIG['alarm_k']} ventanas con p < α en el tramo 7–10 s; "
         f"IC 95 %: bootstrap de rodamientos ({CONFIG['n_boot']} réplicas, semilla {CONFIG['seed']}) "
         "o Clopper-Pearson.",
         "", f"## Veredicto: **{v[0]}**", "", *[f"- {r}" for r in v[1]], ""]
    L += ["Grupos del escenario II: " + "; ".join(f"{g}: {len(ids)} rodamientos" for g, ids in groups.items()), ""]
    for scen in ("I", "II"):
        if "methods" not in res[scen]:
            L += [f"## Escenario {scen}: omitido ({res[scen]['skipped']})", ""]
            continue
        M = res[scen]["methods"]
        n = M["rotorscope"]["n_units"]
        L += [f"## Escenario {scen} ({'intra-unidad' if scen == 'I' else 'entre unidades, leave-one-bearing-out'})"
              f" · n = {n} rodamientos · p_min = {M['rotorscope']['p_min']:.4f}", ""]
        L += ["### Validez: FPR por ventana en test sano (media de FPR por rodamiento, IC bootstrap)", "",
              "| método | " + " | ".join(f"α = {a}" for a in CONFIG["alphas"]) + " |",
              "|---|" + "---|" * len(CONFIG["alphas"])]
        for m in METHODS:
            cells = []
            for a in CONFIG["alphas"]:
                vv = M[m]["by_alpha"][str(a)]["validity"]
                if not vv["attainable"]:  # DECISIONS 2026-11-18 (1a): ni cumplido ni violado
                    n_cal_min = M[m]["n_cal_min"]
                    cells.append(f"no alcanzable (p mínimo 1/{n_cal_min + 1})")
                    continue
                cells.append(_fmt_ci(vv) + (" **VIOLACIÓN**" if vv["violation"] else ""))
            L.append(f"| {m} | " + " | ".join(cells) + " |")
        L += ["", "### FPR por unidad (rodamientos sanos con alarma de grabación, Clopper-Pearson)", "",
              "| método | " + " | ".join(f"α = {a}" for a in CONFIG["alphas"]) + " |",
              "|---|" + "---|" * len(CONFIG["alphas"])]
        for m in METHODS:
            L.append(f"| {m} | " + " | ".join(_fmt_cp(M[m]["by_alpha"][str(a)]["unit_fpr"])
                                              for a in CONFIG["alphas"]) + " |")
        L += ["", "### Detección por unidad con α = 0,05 (Clopper-Pearson) y AUROC por ventana (media por rodamiento,"
              " IC bootstrap)", "",
              "| método | detección 'en desarrollo' | detección 'fallo' | AUROC sano vs 'en desarrollo' | "
              "AUROC sano vs 'fallo' |", "|---|---|---|---|---|"]
        for m in METHODS:
            b = M[m]["by_alpha"]["0.05"]
            L.append(f"| {m} | {_fmt_cp(b['detect_developing'])} | {_fmt_cp(b['detect_faulty'])} | "
                     f"{_fmt_ci(M[m]['auroc_developing'])} | {_fmt_ci(M[m]['auroc_faulty'])} |")
        L += ["", "### Comparación pareada (Rotorscope − referencia), por rodamiento", "",
              "| referencia | estado | McNemar b/c (p exacto) | ΔAUROC [IC bootstrap pareado] |", "|---|---|---|---|"]
        for m, pp in res[scen]["paired"].items():
            for lab in LABELS:
                q = pp[lab]
                L.append(f"| {m} | {lab} | {q['mcnemar_b']}/{q['mcnemar_c']} (p = {q['mcnemar_p']:.3f}) | "
                         f"{_fmt_ci(q['auroc_diff'])} |")
        L.append("")
    L += ["b = rodamientos que solo detecta Rotorscope; c = rodamientos que solo detecta la referencia.", "",
          "## Figuras", "",
          "- `fig1_envelope_outer.png` — espectro de envolvente, rodamiento 6 (pista externa), 'fallo'.",
          "- `fig2_pvalues_time.png` — p-valores conformales en el tiempo (escenario I, rodamiento 6).",
          "- `fig3_fpr_vs_alpha.png` — FPR empírico frente a α por escenario (Rotorscope).", "",
          "## Qué NO demuestra este resultado", "",
          "- La garantía conformal es marginal y por ventana, y solo bajo intercambiabilidad entre los sanos de "
          "calibración y los de test. No dice nada por máquina, por grabación, por hora ni con condiciones distintas.",
          "- \"Sin violación significativa\" no prueba la garantía: con n ≈ 20 rodamientos (o menos por grupo) los IC "
          "son anchos y el test tiene poca potencia.",
          "- Las ventanas de una grabación están correlacionadas; la alarma de grabación (≥ 3 de 30 ventanas) tiene "
          "un FPR por unidad mayor que α incluso con p-valores válidos (≈ 0,19 a α = 0,05 si fueran independientes).",
          "- Es validación de nivel 1 (laboratorio, mismo banco). No demuestra el nivel 2 (otros bancos) ni el 3 "
          "(equipos industriales reales).",
          "- Los fallos de Ottawa se aceleraron (sin sellos, sin grasa) y el estado 'fallo' es severo: la detección "
          "aquí no indica la sensibilidad a defectos incipientes en planta.",
          "- En los rodamientos de bola (11–15) el sano se grabó a 400 N y sus estados 'en desarrollo' y 'fallo' a 0 N "
          "(DATA.md): en ellos la detección mezcla el fallo con el cambio de carga. En los rodamientos 7, 16, 17 y 20 "
          "la velocidad del estado 'fallo' difiere de la del sano en 11–310 rpm.",
          "- Los scores no son probabilidades de fallo. No hay identificación del tipo de defecto (Paso 2).",
          "- El escenario II no agrupa por modelo de rodamiento si la asignación modelo↔rodamiento no está "
          "verificada (ver DATA.md); en ese caso se agrupa por la condición de carga documentada.", ""]
    return "\n".join(L)


def fig3(res: dict[str, Any]) -> None:
    """FPR frente a α (Rotorscope); omite los α no alcanzables (α ≤ p_min)."""
    rows = {}
    for scen in ("I", "II"):
        if "methods" in res[scen]:
            mm = res[scen]["methods"]["rotorscope"]
            rows[scen] = [(a, *(mm["by_alpha"][str(a)]["validity"][k] for k in ("mean", "lo", "hi")))
                          for a in CONFIG["alphas"] if mm["by_alpha"][str(a)]["validity"]["attainable"]]
    fpr_vs_alpha_figure(rows, OUT / "fig3_fpr_vs_alpha.png")


def figs_1_2(files: dict[tuple[int, int], Path], r6: Any) -> None:
    """Fig. 1 (espectro de envolvente, 'fallo') y fig. 2 (p-valores en el tiempo, escenario I) del rodamiento
    FIG_BEARING."""
    rec = ottawa.load(files[(FIG_BEARING, 2)])
    envelope_spectrum_figure(rec, None, "", f"¿Qué pieza falla? Rodamiento {FIG_BEARING} (Ottawa, pista exterior, "
                             "estado 'fallo')", OUT / "fig1_envelope_outer.png")
    pvalues_time_figure(r6.p["healthy"], r6.p["faulty"], CONFIG["win_s"], CONFIG["test_block"][0], 0.05,
                        f"¿Hay alarma? Rodamiento {FIG_BEARING}",
                        f"Escenario I: calibrado con el mismo rodamiento sano ({r6.n_cal} ventanas de calibración)"
                        "\nPor debajo de la línea discontinua = alarma", OUT / "fig2_pvalues_time.png")


def replot() -> None:
    """Solo presentación: rehace TODAS las figuras de results/s1 y results/s2 sin volver a evaluar.

    Lo que está en metrics.json se dibuja desde metrics.json. Lo que necesita la señal (espectros, p-valores de un
    rodamiento) se recalcula de forma determinista con el mismo código; las puntuaciones de S2 se comprueban contra
    metrics.json. metrics.json y report.md no se tocan (se verifica su hash).
    """
    import hashlib

    from rotorscope.bench import s2
    from rotorscope.bench.evaluate import scenario_I

    out2, out3 = ROOT / "results" / "s2", ROOT / "results" / "s3"
    guarded = [OUT / "metrics.json", OUT / "report.md", out2 / "metrics.json", out2 / "report.md"]
    guarded += [out3 / "metrics.json", out3 / "report.md"] if (out3 / "metrics.json").exists() else []
    before = [hashlib.sha256(f.read_bytes()).hexdigest() for f in guarded]
    fig3(json.loads((OUT / "metrics.json").read_text())["results"])
    files = ottawa.find_files(ROOT / "data" / "ottawa")
    recs = {s: ottawa.load(files[(FIG_BEARING, s)]) for s in range(3)}
    u6 = make_unit(f"ottawa-{FIG_BEARING:02d}", scenario_group(FIG_BEARING), recs[0],
                   {"developing": recs[1], "faulty": recs[2]})
    figs_1_2(files, scenario_I([u6], "rotorscope")[0])
    s2.replot(ROOT / "data" / "ottawa", out2)
    if (out3 / "metrics.json").exists():  # S3: todas sus figuras salen de metrics.json
        from rotorscope.bench import s3

        s3.figures(json.loads((out3 / "metrics.json").read_text(encoding="utf-8"))["detection_main"], out3)
    out4 = ROOT / "results" / "s4"
    if (out4 / "metrics.json").exists():  # S4: figuras desde metrics.json; el espectro, de su medición
        from rotorscope.bench import s4
        from rotorscope.io import paderborn

        guarded4 = [out4 / "metrics.json", out4 / "report.md"]
        before4 = [hashlib.sha256(f.read_bytes()).hexdigest() for f in guarded4]
        key = ("KA04", s4.CONFIG["primary_condition"], 1)
        ex = s4.process_measurement(str(paderborn.find_files(ROOT / "data" / "paderborn")[key]), True)
        s4.figures(json.loads((out4 / "metrics.json").read_text(encoding="utf-8")), ex, out4)
        assert before4 == [hashlib.sha256(f.read_bytes()).hexdigest() for f in guarded4]
    out5 = ROOT / "results" / "s5"
    if (out5 / "metrics.json").exists():  # S5: figuras desde metrics.json y per_snapshot.parquet (sin reevaluar)
        import pandas as pd

        from rotorscope.bench import s5

        guarded += [out5 / "metrics.json", out5 / "report.md"]
        before += [hashlib.sha256(f.read_bytes()).hexdigest() for f in guarded[-2:]]
        s5.figures(json.loads((out5 / "metrics.json").read_text(encoding="utf-8")),
                   pd.read_parquet(out5 / "per_snapshot.parquet"), out5)
    after = [hashlib.sha256(f.read_bytes()).hexdigest() for f in guarded]
    assert before == after, "replot no debe modificar metrics.json ni report.md"
    print("Figuras rehechas (metrics.json y report.md sin cambios).")


def run_s4(commit: str) -> None:
    """S4 (PROTOCOL_v4): Paderborn, más la validación del estimador de f_eje en CWRU y Ottawa (velocidad conocida)."""
    from rotorscope.bench import s3, s4
    from rotorscope.io import cwru, paderborn

    out4 = ROOT / "results" / "s4"
    if (out4 / "git_hash.txt").exists():
        raise SystemExit("results/s4/ ya existe: bench.final se ejecuta una vez (declara PROTOCOL_vN para repetir)")
    pad = ROOT / "data" / "paderborn"
    files = paderborn.find_files(pad)
    missing = [(c, k, n) for c in paderborn.ALL_CODES for k in paderborn.CONDITIONS for n in range(1, 21)
               if (c, k, n) not in files or (c, k, n) in paderborn.UNREADABLE]
    missing = [k for k in missing if k not in paderborn.UNREADABLE]  # excluidos en la auditoría (PROTOCOL_v4)
    if missing:
        raise SystemExit(f"Faltan {len(missing)} mediciones de Paderborn ({missing[:3]}...): scripts/get_paderborn.py")
    model, info = s3.train_source(ROOT / "data" / "cwru")
    print(f"[S4] procesando {len(files) - len(paderborn.UNREADABLE)} mediciones de Paderborn en paralelo...",
          flush=True)
    meas = s4.load_all(pad, model)
    pad_rows = [{"id": f"{m.code}/{m.cond}/{m.n}", "f_ref": float(m.meta["rpm"]) / 60.0, "f_hat": m.speed.f_hat,
                 "sigma_f": m.speed.sigma_f, "abs_err": abs(m.speed.f_hat - float(m.meta["rpm"]) / 60.0),
                 "at_edge": m.speed.at_edge} for m in meas.values() if m.speed is not None]
    ott = ottawa.find_files(ROOT / "data" / "ottawa")
    speed = {"CWRU (validación)": s4.speed_summary(s4.speed_rows(cwru.load_all(ROOT / "data" / "cwru"))),
             "Ottawa (validación)": s4.speed_summary(s4.speed_rows([ottawa.load(p) for _, p in sorted(ott.items())])),
             "Paderborn (descriptivo, frente al canal de velocidad)": s4.speed_summary(pad_rows)}
    manifest = json.loads((ROOT / "data" / "MANIFEST.json").read_text())
    audit_path = pad / "audit.json"
    audit = {"files": {k: v for k, v in manifest.items() if k.startswith("paderborn/")},
             "audit": json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else None,
             "measurements": {f"{m.code}/{m.cond}/{m.n}": {k: m.meta[k] for k in
                                                         ("rpm_registered", "torque_Nm", "force_N", "n_samples")}
                              for m in meas.values()}}
    print("[S4] evaluando escenarios A, B, C, variante e identificación...", flush=True)
    vd, vi = s4.run_final(meas, speed, out4, commit, info, audit)
    print(f"Veredicto S4 detección: {vd[0]}", *[f" - {r}" for r in vd[1]], sep="\n")
    print(f"Veredicto S4 identificación: {vi[0]}", *[f" - {r}" for r in vi[1]], sep="\n")
    print(f"→ {out4}")


def run_s4_v5(commit: str) -> None:
    """Anexo S4_v5 (PROTOCOL.md §S4_v5): Paderborn con PROTOCOL_v5, NO independiente. Una sola ejecución."""
    from rotorscope.bench import s4_v5
    from rotorscope.io import paderborn

    out = ROOT / "results" / "s4_v5"
    if (out / "git_hash.txt").exists():
        raise SystemExit("results/s4_v5/ ya existe: el anexo se ejecuta una vez")
    pad = ROOT / "data" / "paderborn"
    files = paderborn.find_files(pad)
    missing = [(c, k, n) for c in paderborn.ALL_CODES for k in paderborn.CONDITIONS for n in range(1, 21)
               if (c, k, n) not in files and (c, k, n) not in paderborn.UNREADABLE]
    if missing:
        raise SystemExit(f"Faltan {len(missing)} mediciones de Paderborn ({missing[:3]}...): scripts/get_paderborn.py")
    print(f"[S4_v5] procesando {len(files) - len(paderborn.UNREADABLE)} mediciones de Paderborn en paralelo...",
          flush=True)
    meas = s4_v5.load_all(pad)
    manifest = json.loads((ROOT / "data" / "MANIFEST.json").read_text())
    audit = {"files": {k: v for k, v in manifest.items() if k.startswith("paderborn/")},
             "measurements": {f"{m.code}/{m.cond}/{m.n}": {k: m.meta[k] for k in
                                                         ("rpm_registered", "rpm_std", "torque_Nm", "force_N")}
                              for m in meas.values()}}
    print("[S4_v5] evaluando LOHO, C e identificación...", flush=True)
    print(s4_v5.run_final(meas, out, commit, audit))
    print(f"→ {out}")


def run_s7(commit: str) -> None:
    """S7 (PROTOCOL.md §S7, PROTOCOL_v6 a): velocidad estimada a partir de la nominal en CWRU, Ottawa y Paderborn, e
    impacto en la identificación. Una sola ejecución."""
    from rotorscope.bench import s7

    out = ROOT / "results" / "s7"
    if (out / "git_hash.txt").exists():
        raise SystemExit("results/s7/ ya existe: bench.final se ejecuta una vez (declara PROTOCOL_vN para repetir)")
    items = s7.jobs(ROOT / "data")
    print(f"[S7] {len(items)} grabaciones (CWRU, Ottawa, Paderborn) en paralelo...", flush=True)
    speed, ids = s7.run_all(items)
    manifest = json.loads((ROOT / "data" / "MANIFEST.json").read_text())
    audit = {"files": {k: v for k, v in manifest.items() if k.split("/")[0] in ("cwru", "ottawa", "paderborn")},
             "n_speed_rows": len(speed), "n_identification_rows": len(ids)}
    res = s7.run_final(speed, ids, out, commit, audit)
    for src, v in res["speed"].items():
        med = v["median_abs_err_hz"]["point"]
        print(f"{src}: error mediano {med:.3f} Hz, grandes {v['n_large']}/{v['n_recordings']}")
    print(f"→ {out}")


def run_s5(commit: str) -> None:
    """S5 (PROTOCOL.md §S5, configuración v5): IMS, antelación y falsas alarmas en el tiempo."""
    from rotorscope.bench import s5

    out5 = ROOT / "results" / "s5"
    if (out5 / "git_hash.txt").exists():
        raise SystemExit("results/s5/ ya existe: bench.final se ejecuta una vez (declara PROTOCOL_vN para repetir)")
    root = ROOT / "data" / "ims"
    manifest = json.loads((ROOT / "data" / "MANIFEST.json").read_text())
    files = {k: v for k, v in manifest.items() if k.startswith("ims/")}
    if not files:
        raise SystemExit("IMS no está descargado: uv run python scripts/get_ims.py")
    summ = s5.run_final(root, out5, commit, files)
    for m in s5.CONFIG["methods"]:
        fa = summ["aggregate"][m]["false_alarms"]
        print(f"{m}: antelación {summ['aggregate'][m]['lead_time_h']} · falsas alarmas {fa['k']}/{fa['T_h']:.1f} h")
    print(f"→ {out5}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    commit = check_protocol_committed(ROOT)
    if "--replot" in sys.argv and "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s7":
        from rotorscope.bench import s7  # solo presentación: figura de S7 desde speed_rows.parquet, sin evaluar

        s7.replot(ROOT / "results" / "s7")
        print("→ results/s7/fig_speed_error.png")
        return
    if "--replot" in sys.argv and "--step" not in sys.argv:  # solo presentación (S1): figuras sin evaluar
        replot()
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s4_v5":
        if "--report-only" in sys.argv:  # solo presentación: report.md desde metrics.json, sin evaluar
            from rotorscope.bench import s4_v5

            s4_v5.write_report(ROOT / "results" / "s4_v5")
            print("→ results/s4_v5/report.md")
            return
        run_s4_v5(commit)
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s7":
        run_s7(commit)
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s9":
        from rotorscope.bench import s9

        out9 = ROOT / "results" / "s9"
        if "--replot" in sys.argv:  # solo presentación: figuras desde metrics.json, sin evaluar
            s9.replot(out9)
            print(f"→ {out9}")
            return
        if (out9 / "git_hash.txt").exists():
            raise SystemExit("results/s9/ ya existe: bench.final se ejecuta una vez (declara PROTOCOL_vN para repetir)")
        res9 = s9.run_final(ROOT / "data", out9, commit)
        for bank, dets in res9["main"].items():
            print(bank, {d: v["status"] + (f" ({v['min_grid']:g} {v['unit']})" if "min_grid" in v else "")
                         for d, v in dets.items()})
        print(f"→ {out9}")
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] in ("s7_posthoc", "s7_diag"):
        from rotorscope.bench import s7_diag  # adenda POST-HOC de PROTOCOL_v6: descriptivo, sin veredicto

        step = sys.argv[sys.argv.index("--step") + 1]
        out = ROOT / "results" / step
        if step == "s7_diag" and "--report-only" in sys.argv:  # solo presentación, sin cargar datos
            s7_diag.report_only(ROOT / "results" / "s7", out)
            print(f"→ {out / 'report.md'}")
            return
        if (out / "git_hash.txt").exists():
            raise SystemExit(f"results/{step}/ ya existe: bench.final se ejecuta una vez")
        if step == "s7_posthoc":
            for s, v in s7_diag.run_posthoc(ROOT / "results" / "s7", out, commit).items():
                print(f"{s}: marcadas {v['n_flagged']} ({v['n_flagged_large']} con error grande) "
                      f"de {v['n_recordings']}")
        else:
            df = s7_diag.run_diag(ROOT / "data", ROOT / "results" / "s7", out, commit)
            print(df["class"].value_counts().to_string())
        print(f"→ {out}")
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s5":
        run_s5(commit)
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s4":
        run_s4(commit)
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s3":
        from rotorscope.bench import s3

        out3 = ROOT / "results" / "s3"
        if (out3 / "git_hash.txt").exists():
            raise SystemExit("results/s3/ ya existe: bench.final se ejecuta una vez (declara PROTOCOL_vN para repetir)")
        model, info = s3.train_source(ROOT / "data" / "cwru")
        units3, _ = load_units(ROOT / "data" / "ottawa", model)
        v3 = s3.run_final(units3, ROOT / "data" / "ottawa", out3, commit, model, info)
        print(f"Veredicto S3: {v3[0]}")
        for r in v3[1]:
            print(" -", r)
        print(f"→ {out3}")
        return
    if "--step" in sys.argv and sys.argv[sys.argv.index("--step") + 1] == "s2":
        from rotorscope.bench import s2

        out2 = ROOT / "results" / "s2"
        if (out2 / "git_hash.txt").exists():
            raise SystemExit("results/s2/ ya existe: bench.final se ejecuta una vez (declara PROTOCOL_vN para repetir)")
        units2, _ = load_units(ROOT / "data" / "ottawa")
        v2 = s2.run_final(units2, ROOT / "data" / "ottawa", out2, commit)
        print(f"Veredicto S2: {v2[0]}")
        for r in v2[1]:
            print(" -", r)
        print(f"→ {out2}")
        return
    if (OUT / "git_hash.txt").exists():
        raise SystemExit("results/s1/ ya existe: bench.final se ejecuta una vez (declara PROTOCOL_v2 para repetir)")
    units, audit = load_units(ROOT / "data" / "ottawa")
    res = run_all(units, LABELS, fault_label="faulty")
    v = verdict(res)
    groups: dict[str, list[str]] = {}
    for u in units:
        groups.setdefault(u.group, []).append(u.id)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "git_hash.txt").write_text(commit + "\n")
    (OUT / "config.yaml").write_text(yaml.safe_dump({**CONFIG, "groups_II": groups, "methods": METHODS,
                                                     "fig_bearing": FIG_BEARING}, allow_unicode=True))
    manifest = json.loads((ROOT / "data" / "MANIFEST.json").read_text())
    (OUT / "data_versions.json").write_text(json.dumps(
        {"files": {k: v for k, v in manifest.items() if k.startswith("ottawa/")}, "audit": audit}, indent=1))
    clean = {k: {kk: vv for kk, vv in val.items() if kk != "_raw"} for k, val in res.items()}
    (OUT / "metrics.json").write_text(json.dumps({"verdict": v[0], "reasons": v[1], "results": clean}, indent=1))
    # Figuras
    r6 = next(r for r in res["I"]["_raw"]["rotorscope"] if r.id == f"ottawa-{FIG_BEARING:02d}")
    figs_1_2(ottawa.find_files(ROOT / "data" / "ottawa"), r6)
    fig3(res)
    (OUT / "report.md").write_text(report(res, v, commit, groups), encoding="utf-8")
    print(f"Veredicto: {v[0]}")
    for r in v[1]:
        print(" -", r)
    print(f"→ {OUT}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
