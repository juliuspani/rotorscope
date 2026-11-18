# PROGRESS — Rotorscope

Entradas en orden inverso (la más reciente arriba). Formato: fecha · paso · estado (COMPLETADO | REVISAR | BLOQUEADO) ·
resultados (ruta a results/) · decisiones pendientes para Julián · siguiente paso.

---

## 2026-11-18 · Mantenimiento entre los Pasos 2 y 3 · **COMPLETADO**

**Hecho**
- CLAUDE.md: punto 6 del cierre de sesión (explicación para Julián en lenguaje sencillo, también en la nota de
  Obsidian "10 - Explicado fácil"). Commit `cf34643`.
- Todas las figuras (dev, S1, S2) con títulos en forma de pregunta, ejes con el nombre claro primero y el técnico entre
  paréntesis, porcentajes y coma decimal. Norma "Figuras" añadida a CLAUDE.md. Commit `233b54e`.
- `--replot` en `bench.final` y `bench.dev` (sustituye a `--replot-fig3`): rehace las figuras sin reevaluar. Comprueba
  que metrics.json y report.md no cambian y que las puntuaciones de los casos de S2 coinciden con metrics.json.
  Anotado en DECISIONS.md. Candidatas de `docs/assets/candidates/` actualizadas.

**Resultados**: ninguno nuevo; los números de `results/s1/` y `results/s2/` no cambian.

**Decisiones pendientes para Julián**: las tres del Paso 2 (geometría del FAFNIR 203KD, abstención por
identificabilidad BSF ≈ 2·f_eje, cobertura justa con z_min = 25).

**Siguiente paso**: Paso 3 (sin cambios).

---

## 2026-11-18 · Paso 2 · **REVISAR** (veredicto del protocolo S2)

**Hecho**
- (A) Anexo de S1 sin reevaluar (`scripts/s1_addendum.py`): detección de "en desarrollo" por escenario y nota de la
  carga confundida en 11–15.
- (B) PROTOCOL_v2 + §S2 guardados en `76eba64` (hash en DECISIONS.md) antes de evaluar. Geometrías: 6203ZZ (catálogo
  NSK) y FAFNIR 203KD (artículo del dataset: Timken no publica las bolas).
- `physics.py` (geometría, frecuencias de defecto, evidencia con z frente al suelo local), `identify.py` (ABSTAIN
  con motivos, regla de las dos geometrías), `bench/s2.py`. 26 tests en verde.
- z_min = 25 y m_min = 5 fijados SOLO con CWRU (`results/dev/s2_calibration.json`).
- `bench.final --step s2` → `results/s2/`. La primera ejecución abortó por un error de código antes de escribir nada
  (anotado en DECISIONS.md). Resultados de la segunda y única ejecución completa.

**Resultados** (`results/s2/report.md`; análisis principal: 15 rodamientos, 30 grabaciones)
- Cobertura 0,333 [0,133; 0,533]. Precisión condicionada 0,600 [0,000; 0,909]. "Siempre diagnosticar" 0,333
  [0,133; 0,533]. Diferencia pareada +0,267 [−0,100; 0,489] → **REVISAR** (el IC incluye valores negativos).
- Pista externa 6/6 bien diagnosticadas cuando se diagnostica (rodamientos 6, 9 y 10). Pista interna: 3 diagnósticos,
  los 3 como "bola". Jaula: 1 diagnóstico, como "bola". 20/30 abstenciones (16 weak_evidence, 3 ambiguous,
  1 geometry_ambiguous).
- Confundidos (bola 11–15): 10/10 abstenciones (weak_evidence).
- A posteriori (descriptivo): en los rodamientos 1–5, la línea 1x observada está 0,27–0,72 Hz por debajo de la
  velocidad registrada, y los armónicos pares del eje se cuelan en la ventana de BSF (≈ 1,99·f_eje). Explicación
  plausible de los errores "interna → bola" (`results/s2/posthoc/shaft.json`).

**Decisiones pendientes para Julián**
1. Geometría del FAFNIR 203KD: no hay catálogo. ¿Aceptas la del artículo, o hay que pedírsela a Timken o al autor?
2. Identificabilidad: ¿añadir en un PROTOCOL_v3 un motivo de abstención cuando una frecuencia de defecto está a menos
   de la tolerancia de un armónico del eje (BSF ≈ 2·f_eje en Ottawa)? ¿O esperar al Paso 7 (velocidad estimada)?
3. Los umbrales de CWRU (z_min = 25) dejan una cobertura justa (0,33 frente al mínimo de 0,30).

**Siguiente paso**: Paso 3 (referencias completas, severidad ordinal, BENCHMARK v1), incluyendo lo apuntado como
decisión C (score revisado con protocolo nuevo; alarma calibrada por grabación).

---

## 2026-11-18 (2.ª sesión) · Paso 1 · **REVISAR** (veredicto del protocolo)

**Hecho**
- Ottawa: zip de Mendeley descargado por Julián → `scripts/extract_ottawa.py` (60 .mat, SHA-256 en
  `scripts/data_hashes.json`). PUERTA A **superada**. Auditoría en DATA.md: nombres con "_", velocidad y carga
  como escalar en la fila 0, sanos de bola a 400 N y sus fallos a 0 N, modelo por rodamiento no deducible
  (→ sin PROTOCOL_v2).
- Cargador adaptado al formato real (commit `942e73e`, PROTOCOL.md sin cambios desde `62db617`).
- `bench.final` ejecutado **una vez** → `results/s1/` (report.md, metrics.json, config.yaml, git_hash.txt,
  data_versions.json, fig1–3). La fig. 3 se rehízo después desde metrics.json solo por presentación (`--replot-fig3`).

**Resultados** (`results/s1/report.md`, n = 20 rodamientos)
- I: sin violaciones (α = 0,01 no alcanzable). FPR por ventana con α = 0,05: 0,035 [0,012; 0,060]. Detección de
  "fallo" 20/20 [0,83; 1]. AUROC 0,997 [0,992; 1,000], frente a 1,000 de RMS.
- II: sin violaciones. Detección de "fallo" 12/20 = 0,60 [0,36; 0,81] (RMS: 18/20). ΔAUROC frente a RMS
  −0,170 [−0,298; −0,061].
- Veredicto **REVISAR**: no supera a la mejor referencia (RMS) → el valor está en la calibración y la abstención.

**Decisiones pendientes para Julián**
1. Rodamientos de bola: el cambio de carga va mezclado con el fallo (sano a 400 N, fallo a 0 N). ¿Excluirlos o
   reportarlos aparte en un PROTOCOL_v2 para los siguientes pasos?
2. En II, Rotorscope S1 es peor que RMS. ¿Revisar el score en el Paso 3 (con un protocolo nuevo, sin tocar S1)?
3. La alarma de grabación (≥ 3 de 30) da un FPR por unidad de 0,10–0,15 con α = 0,05. ¿Alarma calibrada por grabación?

**Siguiente paso**: Paso 2 (identificación con abstención). Recordatorio (decisión 1a): ventanas ≥ 1 s para el
espectro de envolvente.

**Para el Paso 3 (decisión C de Julián, 2026-11-18; NO se hace ahora):**
- Revisar el score con un protocolo nuevo: RMS relativo como score de primera clase y una combinación
  pre-registrada (p. ej. RMS relativo + Mahalanobis S1).
- Alarma por grabación calibrada con grabaciones sanas completas de otros rodamientos (en vez de "≥ 3 de 30").

---

## 2026-11-18 · Paso 1 · **BLOQUEADO** (PUERTA A: Ottawa no disponible)

**Hecho**
- Esqueleto: uv (Python 3.11–3.12), MIT, CI (`.github/workflows/ci.yml`), CLAUDE.md, DATA/PROTOCOL/DECISIONS/ASSETS.
- `src/rotorscope/`: `dsp`, `features`, `baseline` (MinCovDet), `conformal`, `stats`, `viz`, `io/{cwru,ottawa}`,
  `bench/{baselines,evaluate,dev,final}`. 14 tests en verde; ruff y mypy limpios.
- `scripts/get_data.py`: CWRU descargado (40 ficheros, SHA-256 en `scripts/data_hashes.json`).
- **PROTOCOL v1 (S1) guardado** en el commit `62db617` (ver DECISIONS.md), antes de evaluar.
- `bench.dev` en CWRU → `results/dev/metrics.json` (solo para comprobar que el código funciona; no es evidencia).

**Bloqueo**: Mendeley Data (DOI 10.17632/y2px5tg92h) devolvió HTTP 500 en toda la web (portada, página del dataset y
API pública) durante toda la sesión. Comprobado 7 veces y sin réplica oficial. **No se ejecutó `bench.final`**, así que
no existe `results/s1/` ni veredicto. No se ha estimado ningún número.

**Decisiones pendientes para Julián**
1. Validar la desviación **ventanas de 0,1 s** (con 1 s, p_min = 1/3 y el escenario I no podría alarmar nunca).
2. Validar los **grupos del escenario II por carga** mientras no se verifique qué rodamientos son 6203ZZ y cuáles FAFNIR.
3. Licencia del dataset de Ottawa: confirmarla en Mendeley al descargar.

**Nota para el Paso 2 (decisión 1a, 2026-11-18):** las ventanas de 0,1 s son solo para la detección. El espectro de
envolvente de la identificación necesitará ventanas ≥ 1 s (resolución ≤ 1 Hz).

**Siguiente paso**: cuando Mendeley responda, `uv run python scripts/get_data.py --only ottawa` (o la descarga manual que
imprime el script), revisar el formato y los nombres de los ficheros (DATA.md "pendiente de verificar") y ejecutar
**una vez** `uv run python -m rotorscope.bench.final`. Después, cierre del Paso 1 y, si procede, Paso 2.
