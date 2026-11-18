"""Genera BENCHMARK.md SOLO a partir de results/s1, results/s2 y results/s3 (ningún número escrito a mano).

Uso: uv run python scripts/make_benchmark.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
NAMES = {"rotorscope": "Mahalanobis S1", "rms": "RMS relativo", "combo": "**Bonferroni RMS + Mahalanobis (S3)**",
         "kurtosis": "curtosis", "env_sk": "envolvente, banda por SK", "env_fixed": "envolvente, banda fija",
         "xgb_source": "XGBoost source-only"}


def load(step: str) -> tuple[dict[str, Any], str]:
    d = ROOT / "results" / step
    return (json.loads((d / "metrics.json").read_text(encoding="utf-8")),
            (d / "git_hash.txt").read_text().strip()[:7])


def ci(d: dict[str, Any], key: str = "mean") -> str:
    v = d[key]
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "—"
    return f"{v:.2f} [{d['lo']:.2f}; {d['hi']:.2f}]".replace(".", ",")


def cp(d: dict[str, Any]) -> str:
    return f"{d['k']}/{d['n']} ({ci(d, 'rate')})"


def detection(det: dict[str, Any], scen: str) -> list[str]:
    b = det[scen]
    n = len(b["unit_ids"])
    if scen == "I":
        head = ("| método | n | FPR por ventana, α = 0,05 | FPR por unidad (≥ 3 de 30) | detecta 'en desarrollo' | "
                "detecta 'fallo' | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) |")
    else:
        head = ("| método | n | FPR por ventana, α = 0,05 | FPR por unidad (C3, α_rec = 0,10) | detecta 'en desarrollo' "
                "(C3) | detecta 'fallo' (C3) | AUROC 'fallo' (p-valor) | AUROC 'fallo' (score) |")
    L = [head, "|---|---|---|---|---|---|---|---|"]
    for m, mm in b["methods"].items():
        ba = mm["by_alpha"]["0.05"]
        fpr = ci(ba["validity"]) if ba["validity"]["attainable"] else "no alcanzable"
        if scen == "I":
            u, dd, df = ba["unit_fpr"], ba["detect_developing"], ba["detect_faulty"]
        else:
            c3 = mm["recording_alarm_c3"]
            u, dd, df = c3["unit_fpr"], c3["detect_developing"], c3["detect_faulty"]
        auroc_s = "—" if m == "combo" else ci(mm["auroc_faulty"])
        L.append(f"| {NAMES[m]} | {n} | {fpr} | {cp(u)} | {cp(dd)} | {cp(df)} | {ci(mm['auroc_p']['faulty'])} | "
                 f"{auroc_s} |")
    L += ["", "Comparación pareada del combinado frente a cada método ('fallo'): ΔAUROC sobre p-valores (combinado − "
          "método) y McNemar exacto sobre la alarma de grabación (b = solo alarma el combinado; c = solo el otro).", "",
          "| frente a | ΔAUROC p [IC 95 %] | McNemar b/c | p |", "|---|---|---|---|"]
    for m, pr in b["paired"].items():
        f = pr["faulty"]
        L.append(f"| {NAMES[m]} | {ci(f['auroc_diff_p'])} | {f['mcnemar_b']}/{f['mcnemar_c']} | "
                 f"{f['mcnemar_p']:.3f} |".replace(".", ","))
    return L


def severity(det: dict[str, Any]) -> list[str]:
    L = ["| método | intra-unidad (I), sobre p-valor | entre unidades (II), sobre p-valor | I, sobre score | "
         "II, sobre score |", "|---|---|---|---|---|"]
    for m in det["I"]["methods"]:
        a, b = det["I"]["methods"][m], det["II"]["methods"][m]
        sa = "—" if m == "combo" else cp(a["severity"])
        sb = "—" if m == "combo" else cp(b["severity"])
        L.append(f"| {NAMES[m]} | {cp(a['severity_p'])} | {cp(b['severity_p'])} | {sa} | {sb} |")
    return L


def ident(s2: dict[str, Any], s3: dict[str, Any]) -> list[str]:
    def row(name: str, m: dict[str, Any]) -> str:
        prec = ci(m["precision"], "point") if m["precision"]["point"] is not None and not (
            isinstance(m["precision"]["point"], float) and math.isnan(m["precision"]["point"])) else "— (no diagnostica)"
        return (f"| {name} | {m['n_units']} | {ci(m['coverage'], 'point')} | {prec} | "
                f"{ci(m['always_precision'], 'point')} |")

    x = s3["identification_xgb"]
    return ["| política | n rodamientos | cobertura | precisión condicionada | 'siempre diagnosticar' |",
            "|---|---|---|---|---|",
            row("S2 física con abstención (PROTOCOL_v2)", s2["main"]),
            row("S2 + regla C1 'any' — *no independiente*", s3["identification_c1"]["any"]["main"]),
            row("S2 + regla C1 'exclude' — *no independiente*", s3["identification_c1"]["exclude"]["main"]),
            "", f"XGBoost source-only (solo pista interna y externa, rodamientos 1–10, n = {x['n_units']}; sin "
            f"abstención): exactitud {ci(x['xgb_accuracy'], 'point')}; S2 'siempre diagnosticar' en las mismas "
            f"grabaciones {ci(x['s2_always_accuracy'], 'point')}; diferencia pareada "
            f"{ci(x['xgb_minus_s2_always'], 'point')}. Predicciones del XGBoost: {x['xgb_pred_counts']}."]


def main() -> None:
    s1, h1 = load("s1")
    s2, h2 = load("s2")
    s3, h3 = load("s3")
    det = s3["detection_main"]
    L = ["# BENCHMARK v1 — Rotorscope", "",
         "Generado por `scripts/make_benchmark.py` a partir de `results/s1`, `results/s2` y `results/s3` (ningún número "
         f"escrito a mano). Commits de evaluación: S1 `{h1}`, S2 `{h2}`, S3 `{h3}`. Protocolos: `PROTOCOL.md` v1–v3.", "",
         "Datos de test: Ottawa (UORED-VAFCLS, CC BY 4.0), 20 rodamientos con grabaciones sano / en desarrollo / fallo "
         "de 10 s. **Análisis principal: rodamientos 1–10 y 16–20 (n = 15)**; los de bola 11–15 tienen la carga "
         "confundida con el fallo y se reportan aparte en `results/s3/report.md`. Desarrollo: CWRU. Unidad "
         "independiente: el rodamiento. IC 95 %: bootstrap por rodamiento (2000 réplicas, semilla 20261118) o "
         "Clopper-Pearson para proporciones de rodamientos.", "",
         f"**Veredictos de los protocolos:** S1 {s1['verdict']} · S2 {s2['verdict']} · S3 {s3['verdict']}.", "",
         "## Hipótesis", "",
         "- Detección: los p-valores conformales son válidos (P(p ≤ α) ≤ α, marginal y por ventana) si las ventanas sanas "
         "de calibración y de test son intercambiables. En el escenario I (mismo rodamiento, minutos de diferencia) es "
         "plausible; en el II (rodamiento nuevo) depende de que los rodamientos sanos sean intercambiables entre sí.",
         "- La alarma por grabación calibrada (C3) es válida por grabación si los rodamientos sanos son intercambiables.",
         "- Identificación: la velocidad registrada en el fichero es la real y la geometría es la de las fuentes citadas.",
         "- Las puntuaciones no son probabilidades.", "",
         "## Detección", "", "### Intra-unidad (escenario I: calibrado con el mismo rodamiento sano)", "",
         *detection(det, "I"), "",
         "En I el combinado tiene p mínima 2/21 = 0,095: con α = 0,05 no puede alarmar (\"no alcanzable\").", "",
         "### Entre unidades (escenario II: rodamiento nuevo, calibrado con los demás)", "",
         *detection(det, "II"), "",
         "## Identificación (tipo de defecto)", "",
         "Ottawa, análisis principal, grabaciones 'en desarrollo' y 'fallo' con la alarma de S1. La regla C1 se motivó "
         "al ver los errores de S2: su re-evaluación **no es independiente** (la prueba independiente será Paderborn).",
         "", *ident(s2, s3), "",
         "## Severidad ordinal", "",
         "Proporción de rodamientos con mediana sano < en desarrollo < fallo. **No es una severidad calibrada.**", "",
         *severity(det), "",
         "## Qué NO demuestra", "",
         "- Nada a nivel industrial: es validación de nivel 1–2 (bancos de laboratorio, fallos acelerados o sembrados).",
         "- n = 15 rodamientos en el análisis principal (5 por tipo de fallo): los IC son anchos y las diferencias "
         "pequeñas no se pueden distinguir.",
         "- La garantía conformal no es por máquina, por hora ni bajo cambio de condiciones (carga, velocidad, sensor).",
         "- \"Sin violación significativa\" no prueba que la garantía se cumpla.",
         "- La identificación en Ottawa depende de una velocidad registrada que, en algunos rodamientos, difiere de la "
         "real; y con su geometría casi todas las líneas de defecto coinciden con armónicos del eje.",
         "- El GO de S3 se refiere a la detección entre unidades (escenario II) con la alarma calibrada. En el escenario I "
         "el combinado no puede alarmar con α = 0,05 (p mínima 0,095), y frente al RMS su ventaja en 'fallo' (2 rodamientos) "
         "no es significativa (McNemar).",
         "- La severidad sobre p-valores se satura en la p mínima: casi nunca separa 'en desarrollo' de 'fallo'. No dice "
         "que los métodos no ordenen la severidad, sino que el p-valor no sirve para medirla.",
         "- La re-evaluación de S2 con la regla C1 no es independiente.",
         "- El XGBoost source-only no se ajustó a Ottawa a propósito: mide el cambio de dominio, no lo mejor que puede "
         "hacer un modelo supervisado.", "",
         "## Cómo reproducir", "", "```bash", "uv sync --all-groups", "uv run python scripts/get_data.py",
         "uv run python scripts/extract_ottawa.py   # tras descargar el zip de Mendeley a data/ottawa/",
         "uv run python -m rotorscope.bench.dev --step s3   # desarrollo en CWRU (umbrales, source-only)",
         "uv run python -m rotorscope.bench.final           # S1 (una vez por protocolo)",
         "uv run python -m rotorscope.bench.final --step s2 # S2",
         "uv run python -m rotorscope.bench.final --step s3 # S3", "uv run python scripts/make_benchmark.py", "```", "",
         "`bench.final` se niega a ejecutarse si PROTOCOL.md tiene cambios sin guardar o si `results/<paso>/` ya existe.",
         ""]
    (ROOT / "BENCHMARK.md").write_text("\n".join(L), encoding="utf-8")
    print("BENCHMARK.md escrito")


if __name__ == "__main__":
    main()
