# PROGRESS — Rotorscope

Entradas en orden inverso (la más reciente arriba). Formato: fecha · paso · estado (COMPLETADO | REVISAR | BLOQUEADO) ·
resultados (ruta a results/) · decisiones pendientes para Julián · siguiente paso.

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
