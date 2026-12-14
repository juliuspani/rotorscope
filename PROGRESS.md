# PROGRESS — Rotorscope

Entradas en orden inverso (la más reciente arriba). Formato: fecha · paso · estado (COMPLETADO | REVISAR | BLOQUEADO) ·
resultados (ruta a results/) · decisiones pendientes para Julián · siguiente paso.

---

## 2026-12-14 (2.ª parte) · Cierre de la etapa v0.1 · **COMPLETADO**

- **Decisión de Julián** (registrada en DECISIONS.md, 2026-12-14):
  - la congelación se mantiene;
  - la **v0.1.1 es la versión final de esta etapa**;
  - la v0.2 queda aplazada hasta después de sergeant y de los exámenes de enero;
  - si se retoma, se empieza solo con XJTU-SY, y FEMTO y Ferrara se valoran después.
- DATA_V02.md y el ROADMAP de DECISIONS.md lo anotan. No se ha cambiado código ni resultados.

**Pendiente para Julián**: nada en esta etapa.

**Siguiente paso** (cuando Julián lo retome, después de enero):
1. Levantar la congelación por escrito en DECISIONS.md.
2. Verificar en la fuente la licencia, la geometría y la estructura de XJTU-SY.
3. Guardar en git PROTOCOL_v10, con la regla de "fin de lo sano", antes de cargar datos de test.

---

## 2026-12-14 · v0.1.1 publicada (a petición de Julián) · **COMPLETADO**

- Release v0.1.1 publicada y marcada como "latest"; el wheel se descarga sin sesión.
- README y README.es instalan desde v0.1.1 (wheel y datos de ejemplo del tag v0.1.1).
- Quickstart repetido con lo publicado, en Python 3.11 limpio: versión 0.1.1, `Alarm: YES (conformal p-value
  0.0392 …)`, igual que la v0.1.0.
- **CI**: ver el commit de esta entrada en `gh run list --limit 3`.

**Pendiente para Julián**: decidir en DECISIONS.md si se levanta la congelación para la v0.2 y qué datos usar
(`DATA_V02.md`: XJTU-SY solo o XJTU-SY + FEMTO + Ferrara).

---

## 2026-12-10 (2.ª parte) · v0.1.1 (correcciones) y búsqueda de datos para la v0.2 · **COMPLETADO**

**Correcciones** (congelación vigente: solo arreglos, cada una con test en `tests/test_fixes_v011.py` y entrada en
ISSUES):
- #62: enlaces absolutos a BENCHMARK.md en la CLI, la pista del detector reducido y el pie del informe.
- #14: README con enlaces e imágenes absolutos; `check_readme.py` lo exige y sigue comprobando los destinos.
- #44 (en parte): `null` en vez de `NaN` en `diagnosis.json` (JSON válido) y "—" en el informe.
- #45 (en parte): nombres de rodamiento sin distinguir mayúsculas, aviso al sobrescribir y pista sobre `--rpm`.
- #20: sin RuntimeWarning, mismo resultado.
- #5 y #16: docstring corregido y código muerto eliminado.
- #15: test de `python -m rotorscope`.

**Ninguna cifra cambia**: `make_benchmark --check` coincide. Versión 0.1.1 (pyproject, `__init__`, CITATION);
CHANGELOG. Wheel probado en Python 3.11 limpio. Tag `v0.1.1` subido y release en **borrador** con wheel y sdist.

**Datos para la v0.2** (`DATA_V02.md`, solo bibliografía, nada descargado ni evaluado): ningún conjunto público cumple
todo a la vez. El mejor es **XJTU-SY**: 15 rodamientos hasta el fallo, a velocidad fija y con 25,6 kHz. Lo "sano" es
el primer tramo de vida, y su fin hay que fijarlo en el protocolo. Juntando XJTU-SY y FEMTO (y Ferrara) salen unas 38
unidades. Hay que comprobar Paderborn LDM 2024 y SCA.

**Calidad**: ruff, mypy --strict, tests, `check_readme.py`, `make_benchmark --check` y `mkdocs build --strict` en verde.
**CI**: `gh run list --limit 3` → CI y Docs en verde (runs 48579751468 y 48579751809, commit a4991a8).

**Decisiones pendientes para Julián**
1. Publicar la release v0.1.1. Después, cambiar el enlace del wheel del README de v0.1.0 a v0.1.1.
2. Levantar o no la congelación (DECISIONS.md) para la v0.2.
3. Elegir el conjunto de la v0.2: XJTU-SY solo, o XJTU-SY + FEMTO (+ Ferrara).

**Siguiente paso**: Paso 15, si se levanta la congelación: verificar licencia, geometría y estructura de XJTU-SY y
escribir PROTOCOL_v10 (regla de "fin de lo sano") antes de cargar ningún dato de test.

---

## 2026-12-10 · Publicación de la v0.1.0 (a petición de Julián) · **COMPLETADO**

- Revisión de privacidad antes de publicar: árbol e historial sin rutas locales, correos, claves ni datos personales;
  sin secretos ni variables en GitHub. Lo único expuesto es el commit huérfano ya decidido (usuario genérico de
  Windows y nombre de la carpeta de notas; ningún dato personal).
- README en/es reescrito más corto (≈ 2960 → ≈ 955 palabras), pensado también para quien evalúe al autor: pregunta
  inicial, qué lo hace distinto, prueba en un minuto, resultados en forma de preguntas, límites, niveles de validación
  y "Sobre el autor" (ISSUES 64). `check_readme.py` y `mkdocs build --strict` en verde.
- Repositorio **público**, con descripción, web y temas. GitHub Pages activado (GitHub Actions):
  https://juliuspani.github.io/rotorscope/. Comprobado sin sesión: portada, badges, imágenes, GIF, datos de ejemplo y
  web responden 200.
- Release **v0.1.0 publicada** (latest). Quickstart repetido con el wheel y los datos descargados de GitHub en Python
  3.11 limpio: `Alarm: YES (conformal p-value 0.0392 …)`.
- **CI**: `gh run list --limit 3` → CI y Docs en verde (runs 48569540127 y 48569540169, commit dd8c117).

**Pendiente para Julián**: imagen social (Settings → General → Social preview); PyPI opcional (crear cuenta); post de
LinkedIn; decisión escrita en DECISIONS.md sobre la congelación antes del Paso 15.

---

## 2026-12-01/02 · Paso 14 (benchmark final, README final, release v0.1.0 preparada, presentación) · **COMPLETADO**

**Informe**: explica en lenguaje sencillo el p-valor mínimo de la línea base (2·k/(n_cal + 1); 0,0392 = el aviso más
fuerte posible, no uno débil), con test (`test_report_explains_min_p`); cajetín "v9 · ef83d82" (ISSUES 42).

**Benchmark final** sobre el código exacto que se publica (`2c0f0302f3f1a020577fc099ebeb2054ad5ab086`), clon limpio, ≤ 6
procesos × 1 hilo BLAS. Un apagado del portátil a mitad de S4 obligó a reanudar desde S4 en el mismo clon y commit
(pasos independientes). **Todas las cifras coinciden** con `results/` (JSON valor a valor, tablas exactas, textos línea
a línea), también `results/v9_sim/`. Solo difieren los commits, claves de abstención a 0 y dos textos añadidos a mano
después (ya en REPRO §4). En el repo: BENCHMARK.md regenerado sin cambios; figuras regeneradas, solo cambia el cajetín
(fecha y commit). Detalle en `REPRO.md` §0.

**README final** (en/es): "Assumptions and limits", "Validation levels" (1 sí; 2 solo en parte; 3 pendiente de pilotos),
la frase de las ~40 máquinas, sin afirmaciones de validación industrial ni de aptitud para decisiones críticas,
instalación desde el wheel de la release. `scripts/check_readme.py` (enlaces, números contra BENCHMARK, imágenes
< 500 KB salvo el GIF, textos alternativos) en verde.

**Release**: versión 0.1.0 (pyproject e `__init__`), CHANGELOG fechado, `CITATION.cff` (Julián Paniagua, MIT). `uv build`
→ wheel 313 KB y sdist 295 KB; el wheel instalado en un entorno limpio de Python 3.11 ejecuta el quickstart con la
salida esperada. Tag anotado `v0.1.0` (→ 09e331b) subido; **borrador** de release con wheel y sdist y notas (qué hace,
resultados con IC v9, límites, REPRO). PyPI: el nombre `rotorscope` está libre; `publish.yml` (solo manual, OIDC)
preparado y **no lanzado**. Repositorio **sigue privado**; release **sin publicar**.

**Presentación** (`docs/presentation/`, en y es): one-pager .md + PDF de 1 página con el estilo de la hoja de ensayo
(`scripts/make_onepager.py`), artículo (~1560 palabras), post corto (~150 palabras). Cifras comprobadas contra BENCHMARK.

**Auditoría final** (101 commits alcanzables y árbol): 0 rutas locales, 0 correos (noreply), 0 tokens; `6e76ebf` solo en
dos versiones antiguas de PROGRESS.md (ya decidido). `.gitignore` cubre `.vault_path`, `obsidian_outbox/`, `data/` y
`feedback/private/`. Nada nuevo. Pasos de publicación en `feedback/private/PUBLISH_CHECKLIST.md` (ignorado).

**Calidad**: ruff y 133 tests en verde. **CI**: `gh run list --limit 3` → CI en verde (run 46882416533, commit 09e331b, el
 código del tag v0.1.0); Docs se salta (repo privado).

**Decisiones pendientes para Julián**
1. Publicar siguiendo `feedback/private/PUBLISH_CHECKLIST.md`: repo público, Pages, imagen social, publicar la release.
2. PyPI (opcional): crear cuenta y "pending publisher"; lanzar `publish.yml` a mano.
3. CHANGELOG y CITATION dicen 2026-12-01; si publicas otro día, no pasa nada (la fecha queda como la del corte).

**Siguiente paso**: Paso 15, después de la publicación — levantar (o no) la congelación por escrito en DECISIONS y
abrir la v0.2 (banco con ≥ 10 máquinas sanas y grabaciones largas; ISSUES 14 para PyPI).

---

## 2026-12-01 (2.ª parte) · Paso 13 (cierre con las decisiones de Julián) · **COMPLETADO**

**PROTOCOL_v9** (decisión de Julián; commit `ef83d82` y hash en DECISIONS **antes** de recalcular nada)
- IC por unidad de las falsas alarmas = **Chernoff–Hoeffding en forma KL** sobre las tasas por unidad
  (Clopper-Pearson si cada unidad aporta ≤ 1 decisión): válido con pocas unidades para cualquier distribución,
  continuo en 0 y estima la media de las tasas (issues 26 y 28). `stats.false_alarm_ci_v9` con 5 tests.
- **Simulación de cobertura** (`results/v9_sim/`, `scripts/sim_ci_coverage.py`, semilla 20261201; 24 escenarios × n =
  3, 6, 8, 10, 15, 20; 2000 réplicas; tasas iguales, Beta o "unas pocas malas"; AR(1) con ρ = 0 y 0,9). Peor
  cobertura bilateral: **v8 27,6 %** (n = 3) … 80,8 % (n = 20); intervalo t 43,0 % … 80,3 %; **v9 100,0 %** en todas
  las celdas (criterio fijado ≥ 94 %: cumple). v9 es muy conservador: es el precio de no suponer nada.
- **Recalculado desde `results/` sin `bench.final`** (cada media por unidad comprobada contra la publicada):
  BENCHMARK.md tiene la sección "Regla vigente con el IC de PROTOCOL_v9" (119 filas). **Ninguna condición "cumple"**:
  Ottawa-I Mahalanobis 2,7 % [0,0; 29,2] → "compatible con lo prometido" (antes "cumple"); Ottawa-II combinado
  4,7 % [0,0; 33,1] → "compatible"; Paderborn-A sigue en **violación** (límites inferiores 11,9–26,4 %); IMS y
  Paderborn-C "potencia insuficiente". IMS RMS 1 h (S9) pasa de "violación" a "potencia insuficiente" (2 unidades,
  [0,6; 99,4]); los excesos por ventana de S9 Paderborn-C (10,5 %) dejan de ser significativos.
- README, README.es, MODEL_CARD, BENCHMARK_CARD y docs usan v9; quitada la advertencia provisional. Lámina del README
  (vista D y cajetín "regla v9") y figura S9 rehechas con los IC v9. Candidata: `docs/assets/candidates/v9_ci_coverage.png`.

**Otras decisiones**
- Historial: no se hace nada en GitHub. El SHA del commit huérfano no está en ningún mensaje de commit; aparecía en
  PROGRESS.md (escrito hoy) y se quitó con un commit nuevo. Nota en `feedback/private/` (ignorado).
- `paso7-borrador` → etiqueta anotada `archive/paso7-blind-speed` (→ 64d69b4), subida; rama local y remota borradas;
  DECISIONS actualizado.
- Issue 35: abstención con el motivo nuevo `envelope_range` cuando 3×BPFI pasa de 980 Hz (ningún resultado publicado
  cambia: el caso más rápido, IMS, da ≈ 891 Hz). Issue 42: `fit-baseline` avisa si ningún detector puede alarmar y
  dice cuánto falta. Ambos con test.
- CHANGELOG 0.1.0 actualizado; ISSUES 26, 27, 28, 35 cerrados y 42 en parte.

**Calidad**: ruff, mypy --strict, 132 tests, `mkdocs build --strict`, `make_benchmark --check` y `check_readme.py` en verde.

**CI**: `gh run list --limit 3` → CI en verde (run 46669024351, commit e71d8a0, Python 3.11 y 3.12); Docs se salta (repo privado).

**Decisiones pendientes para Julián**: ninguna bloqueante. Para el Paso 14: con v9, "cumple" exige del orden de 40 o
más máquinas sanas; buscar un banco así (hoja de ruta v0.2) es lo único que puede mejorar los veredictos.

**Siguiente paso**: Paso 14 (Pages, social preview, badges sin sesión, release v0.1.0 y repositorio público).

---

## 2026-12-01 · Paso 13 (modificado: revisión interna adversarial con agentes) · **REVISAR**

No hubo revisores externos (decisión de Julián). En su lugar, **3 agentes de IA de solo lectura** con un rol cada uno,
sobre una copia pública del repositorio sin PROGRESS.md ni DECISIONS.md: fiabilidad industrial, estadística/ML y
usuario nuevo (wheel en un Python 3.11 limpio). Informes en `feedback/review-{reliability,statistics,new-user}.md`;
`feedback/README.md` dice que es una revisión interna con agentes, no por expertos. 69 hallazgos (16 + 32 + 21), comprobados antes de clasificarlos.

**Lo más importante que encontraron (confirmado)**
- S9 Paderborn-C (la API tal cual): FPR **por ventana** con el límite inferior del IC por encima de α en varios
  puntos (combinado 24 s: 10,5 % [5,3; 19,1]) y no se publicaba; README y docs decían "sin violaciones". Ahora
  BENCHMARK.md lo genera desde `results/s9` (sin reevaluar) y lo dicen README, README.es, MODEL_CARD e hipótesis.
- El IC bootstrap por unidades es anticonservador con pocas unidades (issue 26): **no se cambia** sin PROTOCOL_v9.
- Afirmaciones exageradas corregidas: "nivel 2 demostrado" → "solo en parte"; Paderborn env_sk "0,00 falsas alarmas"
  (3 sanos, entre máquinas, elegido a posteriori); 0,22/100 h depende de la regla de eventos de S5; Ottawa-I prueba
  con el final de la misma grabación de 10 s (BENCHMARK decía "minutos"); comparaciones múltiples; "combinado".
- Fallos de código corregidos, cada uno con su test: sensor plano → alarma de máquina; tracebacks con rpm muy baja,
  `--rpm` negativo, CSV europeo y columna de tiempo; mensajes de CSV con coma decimal y de pocas ventanas.
- Instalación sin PyPI, datos de ejemplo, tiempo y espacio documentados en README y quickstart.
- `ISSUES.md`: issues 23–63 clasificados (científica > usabilidad > documentación) y peticiones de función a la hoja de
  ruta. `CHANGELOG.md` (Keep a Changelog, 0.1.0). `REVIEWER_PACKAGE.md` eliminado → "How to review / report issues"
  en CONTRIBUTING.md. Ningún protocolo ni resultado cambia; no hizo falta bench.final.

**Auditoría del historial** (solo lectura): `feedback/private/history-audit-2026-12-01.md` (ignorado por git).

**Calidad**: ruff, mypy --strict y pytest en verde; `mkdocs build --strict`, `make_benchmark --check` y
`check_readme.py` en verde (124 tests).

**CI**: `gh run list --limit 3` → CI en verde (run 46654017559, commit 4f0a577, Python 3.11 y 3.12); Docs se salta (repo privado).

**Decisiones pendientes para Julián**
1. **PROTOCOL_v9** para el IC de falsas alarmas con pocas unidades (issues 26 y 28): p. ej. límite superior =
   máx(bootstrap, Clopper-Pearson sobre decisiones agrupadas por unidad). Cambiaría veredictos publicados ("potencia
   insuficiente" seguiría igual; IMS 16 h dejaría de parecer 0,6 % [0,0; 1,8]).
2. Auditoría del historial antes de hacer público el repositorio: informe y opciones en `feedback/private/`
   (fuera del repositorio). No reescribir.
3. Rama remota `paso7-borrador`: ¿se borra antes de hacer público el repo?

**Siguiente paso**: decisiones de Julián; después, issues abiertos de prioridad media (35, 42) y Paso 14.

---

## 2026-11-27 · Paso 12 (reproducción desde cero, auditoría y congelación) · **COMPLETADO**

**Reproducción desde cero** (`REPRO.md`): clon limpio de `b1a151f`, datos verificados por hash, ejemplos y el
benchmark entero (dev, S1–S9). **Todas las cifras coinciden**: `BENCHMARK.md` regenerado solo difiere en los hashes de
commit; `metrics.json` idénticos (|Δ| = 0) salvo claves nuevas con valor 0; tablas por ventana y por medición
idénticas fila a fila (S4: 829 542 ventanas, 113 631 mediciones). Tiempos: S4 56 min, S4_v5 39 min, S5 14 min,
S9 11 min; ≈ 2 h 20 min de cálculo + ≈ 20 min de datos; ≈ 40 GB de datos. Diferencias y causas en REPRO.md §4; ninguna
afecta a una cifra, así que ISSUES.md no tiene discrepancias de reproducción.

**Cierre del Paso 12**
- Congelación de funciones declarada (CLAUDE.md, DECISIONS); `ISSUES.md` priorizado (22 issues; cerrados 1, 6–11 y
  13); `REVIEWER_PACKAGE.md` (es/en) y `feedback/` listos.
- ISSUES 9 (decisión de Julián): todo lo público en inglés por defecto (mensajes, docstrings públicos, documentación
  mkdocs, fichas, CONTRIBUTING, código de conducta, plantillas de GitHub, ejemplos); español con `--lang es` y en
  README.es; los registros científicos siguen en español.
- ISSUES 10: `rotorscope bench` desde el wheel → mensaje claro que remite a REPRO.md (`tests/test_cli_bench.py`).
- ISSUES 11: extra `rotorscope[bench]`; el wheel base (≈ 440 MB) + quickstart funciona sin él y `[bench]` añade las
  cinco dependencias (comprobado en un entorno limpio).
- Figuras: S9 con la leyenda fuera de los datos; S7 con "f_est", "línea discontinua" y cajas con atípicos; títulos a
  la izquierda en todas; las del README y la documentación dentro de la hoja (láminas E, F y G y vistas B, C y D
  sueltas), en inglés y español. `results/` rehechas con `--replot` (metrics.json y report.md sin cambios).
- Capturas finales: `docs/assets/review/readme{,-es}-{390,1012}-*.png`, `informe-{pantalla,impresion}.png`.

**Calidad**: ruff, mypy --strict, 118 tests, `mkdocs build --strict`, `check_readme.py` y los tres ejemplos en verde.

**CI**: `gh run list --limit 3` → CI en verde (run 46018388627, commit 7d0f911); Docs se salta (repo privado).

**Decisiones pendientes para Julián**
1. Enviar `REVIEWER_PACKAGE.md` a 5–10 revisores y guardar las respuestas en `feedback/` (sin datos personales).
2. Paso 14: activar Pages, subir `social-preview.png`, comprobar los badges sin sesión iniciada.

**Siguiente paso**: Paso 13 (correcciones a partir del feedback, con la congelación activa).

---

## 2026-11-26 (noche) · Paso 12: estilo final "hoja de ensayo" aplicado a todo · **REVISAR** (falta REPRO.md S4–S9)

**Diseño (aprobado por Julián, aplicado sin más revisión; ver DECISIONS 2026-11-26)**
- Estilo único en `src/rotorscope/sheet.py` (fuentes osifont + IBM Plex Mono y logo empaquetados con sus licencias):
  `viz.py` (figuras de `results/`), `report.py` (informe), `scripts/make_figures.py` y `scripts/make_sheet.py`.
- Lámina del README `docs/assets/figures/hoja-ensayo-{en,es}.{svg,png}` (sustituye la cuadrícula 2×2): vistas A–D con
  el mismo marco de datos, chaveta ámbar a escala en las letras, una línea de datos por vista leída de `results/` y
  DECISIONS, cajetín de una fila con el logo a trazados (margen 2k). Vista C suelta: `vista-c-{en,es}`. Notas como
  texto en README y README.es.
- Informe HTML: cabecera (logo, asset_id, fecha), chaveta en los títulos de sección, gráficas en estilo hoja, cajetín
  al pie; impresión en blanco y negro con gráficas claras (4 páginas). Autocontenido, ≈ 750 KB (ISSUES 21–22).
- Figuras de `results/` rehechas con `--replot` (metrics.json y report.md sin cambios); candidatas refrescadas;
  borradas las variantes `-light`, la cuadrícula y las pruebas de `docs/assets/review/`.
- Capturas finales: `docs/assets/review/informe-{pantalla,impresion}.png`, `readme{,-es}-{390,1012}-{dark,light}.png`.
- Corregido: el subtítulo de `results/s7/fig_speed_error.png` hablaba de una "línea roja" que es discontinua.

**Calidad**: ruff, mypy --strict (42 ficheros) y 115 tests en verde; `mkdocs build --strict` y `check_readme.py` en
verde; el wheel nuevo genera el informe en un entorno limpio.

**CI**: `gh run list --limit 3` → CI en verde (run 45878329184, commit c6a13a8); Docs se salta (repo privado).

**Reproducción**: dev, S1, S2 (y su post-hoc, ya arreglado), S3 y S4 idénticos a `results/` (S4: 829 542 ventanas y 113 631 mediciones iguales fila a fila; diferencias solo en el hash del commit y en claves nuevas con valor 0). S4_v5–S9 en curso en el clon.

**Siguiente paso**: terminar la comparación S4–S9, escribir REPRO.md y cerrar el Paso 12.

---

## 2026-11-26 · Retoques del README + Paso 12 (reproducción, auditoría, congelación) · **REVISAR** (sesión cortada por límite de uso)

**Hecho**
- README/README.es: badges en una línea centrada (se quitó el de Docs: con 4 no cabían a 390 px y repetía el enlace
  "Docs"); línea de enlaces "Docs · Benchmark · Model card · Español/English"; BENCHMARK_CARD enlazada al final.
  Informe HTML con tema oscuro por `prefers-color-scheme` (solo CSS); celda "¿Qué obtienes?" recapturada en oscuro y
  claro. Capturas a 390/1012 px en `docs/assets/review/readme-grid-*`.
- **Congelación de funciones** desde hoy: escrita en CLAUDE.md. Solo correcciones.
- Wheel y sdist (`uv build`): Python 3.11 limpio + `pip install` del wheel + 2 comandos → `report.html` (3 comandos).
  Instalar tarda ~4,5 min y ocupa ~675 MB. Se añadió la licencia al paquete (no la llevaba).
- Reproducción desde cero (clon en el scratchpad, datos reutilizados por hardlink y verificados por hash por los propios
  scripts): CWRU, Paderborn (0 hashes distintos), IMS y drones OK; ejemplos 01–03 OK; dev, S1, S2 y S3 **idénticos**
  a `results/` (diferencias solo en hash de commit, claves nuevas con valor 0 y texto añadido a mano). S4–S9 seguían
  ejecutándose al cortar la sesión. Arreglados `get_data.py` (caída con Mendeley) y `s2_posthoc_shaft.py` (carpeta).
- ISSUES.md (20 issues), REVIEWER_PACKAGE.md (es/en), `feedback/` (README + plantilla; `feedback/private/` ignorado).
- Prueba de estilo "hoja de ensayo" para figuras (petición de Julián): versión crema rechazada; **versión oscura**
  pendiente de aprobación: `docs/assets/review/hoja-ensayo-prueba-oscura.png`, `hoja-ensayo-vista-c-oscura.png`,
  `hoja-ensayo-oscura-readme-{390,1012}-{dark,light}.png`; propuesta de CSS del informe en
  `docs/assets/review/report-hoja-ensayo.css` (no aplicada a `report.py`). Script: `scripts/make_test_sheet.py`.
  Fuentes nuevas con licencia: osifont (LGPL-3 + excepción de fuente) e IBM Plex Mono (OFL).

**Pendiente**: terminar la comparación S4–S9 (`compare.py` del scratchpad) y escribir REPRO.md; rellenar el issue 1;
pytest completo, commit, push y CI; Obsidian (02, 06, 09, 10).

**Calidad**: ruff en verde; pytest (111) en verde antes de los últimos cambios de scripts; CI no comprobada (sin push).

**Checklist del Paso 14** (al hacer público el repositorio)
- [ ] Activar GitHub Pages (Settings → Pages) para la documentación.
- [ ] Subir `docs/assets/brand/social-preview.png` en Settings → Social preview.
- [ ] Comprobar, en una ventana privada sin sesión, que el badge de CI (y el de Docs en la documentación) se ven.

**Decisiones pendientes para Julián**: aprobar la hoja de ensayo oscura (y si se aplica al informe real); quitar el
badge de Docs del README (hecho; reversible); issues 9–11 de ISSUES.md.

**Siguiente paso**: completar el Paso 12 (REPRO.md con S4–S9) y cerrar la sesión.

---

## 2026-11-26 · Paso 11 (identidad visual, diagramas, README v1 y demo) · **COMPLETADO**

**Logo cerrado** (elección de Julián: anillo b + ranura mecanizada + Space Grotesk), `docs/assets/brand/BRAND.md`:
- **Chaveta encajada**: lados paralelos y simétricos respecto al eje radial de la 1 en punto, cara exterior a ras del
  círculo exterior (mismo arco), fondo plano, esquinas vivas en todas partes. El chavetero es más ancho y profundo que
  la chaveta por una holgura igual al hueco de la ranura; la ranura y la banda exterior se interrumpen en sus lados.
  Comprobado con recorte ×4 en oscuro y claro y a 48 px (`docs/assets/brand/review/final-check.png`).
- **Trazos a 128 px**: el más fino mide 1,56 px (≥ 1 px, con `assert` en el script).
- **Cambio sobre lo pedido (a revisar)**: Julián pidió el anillo liso por debajo de 48 px, pero a 48 px el hueco de la
  ranura mide 0,58 px y se empasta en gris. El umbral queda en **96 px** (1,17 px de trazo mínimo); entre 48 y 95 px se
  usa el anillo liso con la misma chaveta (`symbol-plain-*`, `logo-plain-*`).
- **Ámbar en claro**: #BD8200 para el símbolo y los gráficos (el más vivo con ≥ 3:1: 3,1:1 sobre #F6F7F9); #B07800 solo
  para líneas finas y texto grande (3,8:1 sobre blanco: no llega a 4,5:1 para texto normal, documentado). Test añadido.
- **Wordmark**: chaveta de la última "o" con corrección óptica (1,15 × 0,75 asta en vez de 0,82 × 0,55 escalado).
- **Lockup**, tres reglas en unidades de k = ancho de la chaveta, con diagrama `lockup-rules.svg`: el agujero del
  anillo = la "o" (línea base y altura x); separación 2k; margen de protección 2k.
- Favicon (`favicon.svg` claro/oscuro, `.ico`, 16/32 px) y `apple-touch-icon.png`; logo y favicon en la documentación.
- Banner y social preview regenerados con el logo final. Se borraron los SVG de las variantes y fuentes descartadas
  (`preview.png` y `preview-acabados.png` quedan como registro de la elección).

**README v1** (inglés) y `docs/README.es.md`, en el orden acordado: banner (logo + frase) con `<picture>`, badges,
**cuadrícula 2×2** ("What do you get?", "Does it warn in time?", "Which part is failing?", "Can you trust the
alarms?"; figuras propias de 960×720, < 100 KB, `<picture>` oscuro/claro, enlace a la versión completa, pies en
español en la versión es), problema, cómo funciona (Mermaid), qué lo diferencia, quickstart con la demo de la CLI,
ejemplos, resultados (veredictos con la regla vigente), datos sanos (S9, en su sección), arquitectura (Mermaid),
limitaciones, drones, hoja de ruta, contribuir/licencia/cita/documentación.
- `scripts/check_readme.py` comprueba también `srcset`, `href` y los textos alternativos: enlaces e imágenes existen y
  todos los números están en BENCHMARK.md (un "unos 75 h" se cambió por el 74,7 h exacto).
- **Capturas de revisión** (`docs/assets/review/readme-grid-{390,1012}-{dark,light}.png`, con el CSS de GitHub): en
  escritorio la cuadrícula se ve bien; en móvil (390 px) cabe sin scroll, pero cada figura mide ~105 px y el texto de
  los ejes se lee mal (se ve la forma y el color; al tocar se abre la completa). El primer intento a 390 px no fue
  válido (Edge sin interfaz no baja de ~500 px de ventana); se rehízo con zoom 2× sobre 780 px.
- Los badges de CI y Docs no se ven sin sesión mientras el repositorio sea privado.

**Calidad**: ruff, mypy --strict y 111 tests en verde; `mkdocs build --strict` y `scripts/check_readme.py` en verde.

**CI**: `gh run list --limit 3` → CI en verde (run 45826999403), con ejemplos, documentación y comprobador del README; Docs se salta (repo privado).

**Decisiones pendientes para Julián**
1. Umbral del anillo liso: 96 px en vez de 48 px (motivo arriba). ¿De acuerdo?
2. Cuadrícula en móvil: ¿la dejamos así o hacemos versiones "móvil" con aún menos texto (GitHub no permite cambiar la
   tabla según el ancho)?
3. Al hacerlo público (Paso 14): activar Pages y subir `social-preview.png` en Settings → Social preview.

**Siguiente paso**: Paso 12 del plan maestro (reproducción desde cero, auditoría de código y congelación de funciones).

---

## 2026-11-26 · Paso 11, acabados del anillo b · **REVISAR** (Julián elige acabado)

Elección de Julián: **símbolo b (anillo medio, muesca de chavetero) + wordmark Space Grotesk**. Pide un acabado de
pieza mecanizada, solo con formas planas (sin degradados, sombras ni brillos).

- `scripts/make_brand.py`: `band_path` (corona circular exacta menos la ranura del chavetero: la atraviesa, le hace
  una muesca de fondo plano o no la toca) y `finish_symbol` con tres acabados, grosores en fracción del diámetro D:
  1. **ranura**: banda exterior de 0,06·D, hueco de 0,013·D y cuerpo; el chavetero corta la ranura;
  2. **chaflán**: banda exterior de 0,035·D en otro tono (#B9C0C8 en oscuro, #48515C en claro); el chavetero la corta;
  3. **doble filo**: filos de 0,02·D en los bordes exterior e interior en ese tono; el chavetero corta el exterior
     (el interior queda por debajo del fondo del chavetero).
- Por debajo de 48 px se usa el **anillo liso**. La versión small pasa a chavetero como b (rejilla de 16, anillo liso).
- El wordmark lleva ahora la muesca de b; sus "o" siguen lisas.
- Validación con resvg a 512, 128, 48 (con detalle) y 32 px (liso), en fondo oscuro y claro, más un recorte ×4 de la
  muesca renderizado en vectorial a 2048 px: **`docs/assets/brand/preview-acabados.png`**.
- No se ha tocado el README ni se ha cerrado el logo (banner y social preview siguen con la variante a hasta cerrar).

**Calidad**: ruff, mypy --strict y 110 tests en verde.

**CI**: `gh run list --limit 3` → CI en verde (run 45817727793); Docs se salta (repo privado).

**Decisiones pendientes para Julián**
1. Acabado: ranura, chaflán o doble filo.
2. Con eso: lockup final, favicon (anillo liso), banner y social preview con b + Space Grotesk, y el README con
   `<picture>`.

**Siguiente paso**: cerrar el logo con el acabado elegido y ponerlo en el README; después, Paso 12.

---

## 2026-11-25 · Paso 11, identidad "keyphasor" (sustituye al logo cian) · **REVISAR** (Julián elige variante y fuente)

Julián descartó el logo cian (rotor + onda) por demasiado literal. Encargo nuevo: una sola idea (la marca de
referencia del eje, keyphasor) y la riqueza en el sistema gráfico. El README no se ha tocado: espera su elección.

- **Símbolo** (`scripts/make_brand.py`): anillo + muesca ámbar a la 1 en punto, geometría exacta (arcos y rectas
  calculados; anillo y muesca encajan sin solaparse). 3 variantes: a (anillo fino, muesca pasante), b (medio,
  chavetero), c (grueso, pasante estrecha); versión small propia (rejilla de 16). SVG sin metadatos.
- **Wordmark** "rotorscope" en minúsculas, peso 500, tracking −1,2 %, kerning de la fuente (HarfBuzz) + ajustes a mano,
  **convertido a trazados**; las "o" son anillos construidos (diámetro = altura real de la "o", con su
  desbordamiento) y solo la última lleva la muesca. Probadas Geist, Inter Tight y Space Grotesk (OFL, descargadas de
  github.com/google/fonts; licencias en `docs/assets/brand/fonts/`). **Recomendación: Space Grotesk** (su "o"
  original es la más redonda, ancho/alto 0,98 frente a 0,90; sus c, e y p casan con círculos).
- **Paleta** (`src/rotorscope/palette.py`, test de contraste AA en `tests/test_palette.py`): oscura tal como la pidió
  Julián; clara con ámbar #B07800, alarma #D13438 y texto secundario #5B6470 (#F2A900 sobre blanco da 2,0:1).
- **Sistema gráfico** (`scripts/make_brand_art.py`): `banner-dark/light.svg` y `social-preview.png` (1280×640) con
  espectros de envolvente reales (CWRU de desarrollo: sano, pista exterior, interior y bola; recorte de Ottawa: sano y
  pista interior), líneas finas neutras y picos de avería en ámbar. **No hay órbitas en `results/`** (ningún banco
  tiene sondas X-Y): no se dibujan.
- **Figuras e informe con la paleta**: `results/*` rehechas con `bench.final --replot`, `--step s7 --replot`,
  `--step s9 --replot` y `bench.dev --replot` (metrics.json y report.md sin cambios, comprobado); regla de color
  aplicada (ámbar = frecuencias de fallo y "Regla de Rotorscope"; rojo = alarma y su límite; el resto, neutros).
  Figuras finales en versión oscura y clara (`docs/assets/figures/*-light.png`), demo, capturas del informe,
  candidatas y documentación (mkdocs) con la paleta.
- **Validación**: los 8 SVG del símbolo renderizados con resvg a 16, 32, 128 y 512 px sin problemas; sin metadatos.
- **Entrega**: `docs/assets/brand/preview.png`.

**Calidad**: ruff, mypy --strict y 110 tests en verde (cobertura del núcleo 95,6 %); `mkdocs build --strict` y `scripts/check_readme.py` en verde.

**CI**: `gh run list --limit 3` → CI en verde (run 45617530843); Docs se salta (repo privado).

**Decisiones pendientes para Julián**
1. Variante del símbolo: a, b o c.
2. Fuente del wordmark: Space Grotesk (recomendada), Geist o Inter Tight.
3. Con eso: lockup final, favicon, banner con `<picture>` en el README y cabecera de la documentación.

**Siguiente paso**: aplicar la elección al README y la documentación; luego, Paso 12.

---

## 2026-11-24 · Decisiones del Paso 10 · Paso 11 (identidad visual, diagramas, README v1 y demo) · **REVISAR** (logo pendiente de aprobación)

**Parte 1 — decisiones de Julián (hecho)**
- **Adenda de PROTOCOL_v8** (commit `38fdc3e`, hash en DECISIONS antes de usarla; no retroactiva): nivel nuevo
  **"no cumple (sin significación)"** (≥ 10 unidades, punto > 2α, sin violación). Cinco niveles en CLAUDE.md regla 10,
  `stats.false_alarm_verdict` y tests. En la nota de BENCHMARK no cambia ninguna fila (ninguna cae en ese caso).
- **Lo público usa la regla vigente**: README, docs, fichas y el texto del informe HTML dicen "compatible con lo
  prometido" (con su IC) donde decían "funcionó" (Ottawa-II) o "cumple" (S9 Ottawa). BENCHMARK conserva los
  veredictos originales (la frase de "Modos de uso" añade el veredicto vigente entre paréntesis).
- Pages: a la checklist del Paso 14.

**Parte 2 — Paso 11**
- **Identidad** (`docs/assets/brand/`, `scripts/make_brand.py`): rotor de 3 palas + onda amortiguada, acento
  `#22D3EE`, versiones para fondo claro y oscuro, wordmark en tipografía del sistema. Vista previa:
  `docs/assets/brand/preview.png`. **No se usa en el README hasta que Julián lo apruebe.**
- **Figuras finales** (`docs/assets/figures/`, `scripts/make_figures.py`, estilo oscuro con el acento, normas de
  CLAUDE.md): validez (S3), riesgo-cobertura (S2), IMS hasta el fallo (S5), datos sanos necesarios (S9) desde
  `results/`; espectro de envolvente con BPFO desde el fichero de desarrollo CWRU OR021 (el mismo de `results/dev`).
- **Demo** (`docs/assets/demo/`, `scripts/make_demo.py`): no había asciinema, agg ni VHS. Se ejecutan los comandos
  reales del ejemplo 01, se guarda la salida con sus tiempos (`demo.cast`, asciicast v2) y se dibuja con Pillow:
  `demo.gif` 63 KB, `demo.png` 65 KB. Captura real del informe HTML: `report_en.png` 98 KB.
- **README v1 en inglés** y `docs/README.es.md`, en el orden pedido, con 2 diagramas Mermaid (comprobados: se dibujan
  sin errores con Mermaid 11), badges reales (CI, licencia, Python, Docs; los de workflows solo se ven con acceso
  mientras el repo sea privado) y `CITATION.cff`.
- `scripts/check_readme.py` (también en la CI): enlaces e imágenes locales existen y **cada número decimal del README
  está en BENCHMARK.md** (comparación exacta; probado con valores inventados, que detecta).
- No se ha hecho el opcional (Streamlit/MCP).

**Calidad**: ruff, mypy --strict y 107 tests en verde (cobertura del núcleo 95,6 %); `mkdocs build --strict` y `scripts/check_readme.py` en verde.

**CI**: `gh run list --limit 3` → CI en verde en 3.11 y 3.12 (run 45493952710), con ejemplos, `mkdocs build --strict` y el comprobador del README; Docs se salta (repo privado).

**Decisiones pendientes para Julián**
1. **Aprobar el logo** (`docs/assets/brand/preview.png`). Con el sí, entra en la cabecera del README con `<picture>` y
   `prefers-color-scheme`.
2. Las figuras están en español (normas de CLAUDE.md) y el README en inglés: ¿hacemos versiones en inglés para el
   README?
3. El espectro con BPFO es de CWRU (desarrollo), porque redibujar el de Ottawa exige cargar datos de test (solo con
   `bench.final --replot`). ¿Te vale así?

**Siguiente paso**: Paso 12 según el plan (con el logo aprobado, terminar la cabecera del README).

---

## 2026-11-24 · Decisiones del Paso 9 · Paso 10 (ejemplos, documentación y fichas) · **COMPLETADO**

**Parte 1 — decisiones de Julián (hecho)**
- **Regla 10 en cuatro niveles** (CLAUDE.md + **PROTOCOL_v8**, commit `3625821`, hash en DECISIONS antes de usarla; no
  retroactiva): violación / potencia insuficiente / cumple (además, límite superior del IC ≤ 2α) / compatible con lo
  prometido. IC por unidad; Clopper-Pearson sobre unidades si cada una aporta ≤ 1 decisión o el bootstrap sale
  degenerado. Implementación única `rotorscope.stats.false_alarm_verdict` / `false_alarm_ci`, con tests.
- **Nota en BENCHMARK** (solo nota; los veredictos originales no cambian):
  - S9 Ottawa con un detector solo a 8 s: "cumple" → **"compatible con lo prometido"** (0/15, IC [0; 21,8 %]).
  - Además, con los IC ya publicados, pasarían a "compatible": Ottawa-II Mahalanobis S1 por ventana (0,04 [0,00;
    0,11]) y Ottawa-II C3 por unidad (0,07 [0,00; 0,32], α_rec = 0,10). Ottawa-I Mahalanobis y Ottawa-II combinado
    por ventana siguen "cumple".
- **Detector reducido**: la API y la CLI sugieren "con estos datos puedes usar --detector rms (evidencia limitada:
  ver BENCHMARK §S9)" cuando el combinado no llega y RMS sí; nunca cambian solas. Aviso `single_detector` en el
  diagnóstico, la CLI y el informe (es/en). Tests de los dos caminos (API y CLI).
- **ROADMAP v0.2**: banco con ≥ 10 máquinas sanas y grabaciones largas para medir de verdad el arranque en frío.

**Parte 2 — Paso 10**
- `examples/`: 01_quickstart (recorte de Ottawa, CC BY 4.0, con `examples/data/ATTRIBUTION.md`; ~2 MB), 02_new_machine
  (CSV sintéticos con semilla: 10 s → RMS con aviso; 30 s → combinado), 03_reproduce_benchmark
  (`make_benchmark.py --check` + recálculo de la fila S9 Ottawa RMS 8 s). Se ejecutan en la CI.
- `docs/` con mkdocs-material: inicio, concepto, hipótesis (intercambiabilidad, dependencia temporal, cambio de
  condiciones), cómo leer el p-valor y ABSTAIN, ejemplos, benchmark (incluye BENCHMARK.md), FAQ honesta, fichas y API
  (mkdocstrings). `mkdocs build --strict` en la CI.
- `MODEL_CARD.md`, `BENCHMARK_CARD.md` (incluyen los 18 ficheros de Ottawa con referencia dudosa y las licencias por
  fuente), `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1 adaptado), plantillas de issues (error,
  propuesta, **Aportar datos**) y de PR, `.github/workflows/docs.yml` (Pages; se salta mientras el repo sea privado).
- **Comprobado desde un clon limpio** en un directorio temporal: los tres ejemplos y `mkdocs build --strict` pasan.
- **Incidencia encontrada en el clon limpio (anterior a este paso)**: `results/s7_diag/ottawa_speed_diag.csv` y
  `results/drones_audit/units.csv` nunca se habían versionado (`*.csv` en .gitignore), así que una línea de
  BENCHMARK.md no se podía regenerar. Se versionan (excepción `!results/**/*.csv`); ningún número cambia.

**Calidad**: ruff, mypy --strict y 107 tests en verde (cobertura del núcleo 95,5 %).

**CI**: `gh run list --limit 3` → CI en verde en 3.11 y 3.12 (run 45470606590, `f5644d6`), incluidos los ejemplos y `mkdocs build --strict`; el workflow Docs se salta (repositorio privado), como estaba previsto.

**Decisiones pendientes para Julián**
1. Hueco de la regla v8 que no especificaste: sin violación, ≥ 10 unidades y valor puntual > 2α → lo he dejado como
   "potencia insuficiente" (como en v6). ¿Te vale o prefieres otro nombre ("no cumple")?
2. Con la nota v8, Ottawa-II (modo entre máquinas) también baja a "compatible". ¿Lo reflejamos en el README (que hoy
   dice "Ottawa-II funcionó")?
3. Al hacer público el repositorio: activar Pages (Settings → Pages → GitHub Actions) y revisar la URL de la
   documentación en la plantilla de issues.

**Siguiente paso**: según el plan maestro (propuesta: preparar la publicación v0.1.0 — revisión final del README,
CHANGELOG, etiqueta y repositorio público), o el banco con ≥ 10 máquinas del ROADMAP v0.2.

---

## 2026-11-24 · Decisiones del Paso 8 · Paso 9 (datos sanos para una máquina nueva) · **COMPLETADO**

**Parte 1 — decisiones de Julián (hecho)**
- Drones: "solo auditoría" confirmado. Sección "Drones: datos buscados" en README y DATA_DRONES.md (≥ 10 vuelos sanos
  por vehículo, velocidad de cada motor, fs ≥ 1 kHz; los cargadores ya existen). El pack de hélices pasa al ROADMAP v0.2.
- PADRE: no se redistribuye nada; `scripts/get_drone_data.py` descarga del repositorio original (explicado en
  DATA_DRONES.md). No se ha contactado con nadie.
- **PROTOCOL_v7** (commit `bfab509`, hash en DECISIONS antes de evaluar): los 18 ficheros de Ottawa "referencia
  dudosa" se excluyen de toda métrica que use la velocidad registrada (`ottawa.speed_reference_ok`); siguen en
  detección. Con test.

**Parte 2 — Paso 9** (`results/s9/report.md`; §S9 guardado antes; una sola ejecución, commit `6042956`)
- Se evalúa la API tal cual. Se extrajeron `Baseline.from_stats` y `api.detection_p`, que usan a la vez `diagnose` y
  S9 (un test comprueba que dan el mismo p).
- Línea base con los PRIMEROS datos sanos de cada máquina; rejilla fijada de antemano (Ottawa 1–8 s, Paderborn 4–56 s,
  IMS 1–16 h).
- **Resultado principal** (cantidad mínima con la que se cumple la regla 10):

  | banco | combinado (por defecto) | RMS / envolvente / Mahalanobis |
  |---|---|---|
  | Ottawa-I (15 máquinas) | **no alcanzable**: necesita 24 s y solo hay 10 s sanos | **cumple desde 8 s** (0/15 decisiones con alarma) |
  | Paderborn-C (6) | potencia insuficiente | potencia insuficiente |
  | IMS (8) | potencia insuficiente | potencia insuficiente |

  - El "cumple" de Ottawa es débil: 0/15 da un IC por bootstrap de [0; 0], pero el límite exacto (Clopper-Pearson) es
    21,8 %.
  - Por debajo de 8 s ningún detector puede dar alarma (mínimo de la API).
- **Falsas alarmas (descriptivo)**:
  - IMS, combinado: 33 % con 2 h (solo 2 máquinas alcanzables), 7,0 % [0,0; 21,1] con 4 h, 4,7 % con 8 h y 0,6 %
    [0,0; 1,8] con 16 h.
  - IMS, RMS con 1 h: 50 % [7,5; 92,6] (**violación**, 2 máquinas).
  - Paderborn, combinado: 4,2 % [0,0; 12,5] con 24–40 s y 0–0,8 % con 48–56 s.
- **Detección**:
  - Ottawa con 8 s: RMS detecta 15/15 "en desarrollo" y 15/15 "fallo"; Mahalanobis 14/15 en ambos; envolvente 9/15 y
    6/15.
  - IMS (combinado): aviso mantenido en 3 de 4 rodamientos desde 4 h. La antelación casi no cambia entre 4 y 16 h
    (ensayo 2: 72–75 h). El ensayo 3 no tiene aviso mantenido con ninguna cantidad.
  - IMS, falsas alarmas por 100 h: 1,3 con 4 h → 0,22 con 16 h, como en S5.
- Figuras candidatas: `docs/assets/candidates/s9_false_alarms.png` y `s9_detection.png` (ASSETS.md).
- BENCHMARK §S9 y frase en el README con la cifra.

**Lectura**: con el detector por defecto, una máquina nueva necesita como mínimo 24 s de señal sana solo para poder
alarmar. En IMS, las falsas alarmas solo bajan de lo prometido con ≥ 8–16 h de aprendizaje (sin potencia para
afirmarlo). Un detector solo puede arrancar con 8 s, pero eso solo se ha visto en un banco y con evidencia débil.

**Calidad**: ruff, mypy --strict y 103 tests en verde.

**CI**: `gh run list --limit 3` → los 3 últimos runs en verde (último: `a379a51`, run 45464212932).

**Decisiones pendientes para Julián**
1. ¿Usamos también Clopper-Pearson (y no solo el bootstrap) cuando el FPR por unidad es 0/1? Cambiaría el "cumple" de
   Ottawa a "potencia insuficiente" en protocolos futuros.
2. Para máquinas nuevas, ¿la API debería sugerir un detector solo (RMS) mientras no haya 24 s sanos, en vez de dar
   error con el combinado?
3. ¿Buscamos un banco con ≥ 10 máquinas sanas y grabaciones largas para medir de verdad el arranque en frío?

**Siguiente paso**: según el plan maestro y lo que decida Julián (propuesta: punto 2, con su propio protocolo).

---

## 2026-11-24 · Cierre del Paso 7 · **COMPLETADO** (con limitación documentada) · Paso 8 (drones) · **COMPLETADO — SOLO AUDITORÍA**

**Parte 1 — cierre del Paso 7 (decisiones de Julián)**
- `--rpm-nominal` queda **EXPERIMENTAL**: aviso `rpm_nominal_experimental` en la API, línea en la CLI, aviso en el
  informe HTML (es/en), README y quickstart: "validado solo en CWRU; en otros bancos falló con frecuencia (ver
  BENCHMARK §S7)". No se exige tacómetro.
- **Regla POST-HOC** (adenda de PROTOCOL_v6, commit `93293f8`, hash en DECISIONS antes de ejecutar): f̂ en el 10 %
  exterior de la ventana (> 4,5 % de la nominal) → ABSTAIN(`rpm_uncertain`), aviso `speed_estimate_near_edge`. Tests
  sintéticos con la velocidad real a ±4,7 % y ±8 % de la nominal.
- **Efecto descriptivo sobre S7** (`results/s7_posthoc/report.md`; sin veredicto, no validada; `results/s7` intacto):
  marca 0/38 en CWRU, 5/60 en Ottawa y 409/2559 en Paderborn, **todas con error grande** (ninguna abstención
  innecesaria). Captura 5 de 44 errores grandes en Ottawa y 409 de 1088 en Paderborn. **No cambia cobertura ni
  precisión** (diferencia 0,00 [0,00; 0,00] en las tres fuentes): esas grabaciones ya se abstenían, casi todas por el
  máximo en el borde.
- **Diagnóstico de Ottawa** (`results/s7_diag/`; descriptivo): 18 de 60 ficheros son **"referencia dudosa"** (la
  velocidad registrada no tiene soporte en el espectro y la estimada sí): rodamientos 6–8 (registran 1818–2190 rpm) y
  11–15 (1709–1736 rpm), con el pico real en ~1781–1788 rpm. 16 coinciden, 17 con soporte para la registrada (en parte
  puede ser fuga espectral del pico cercano) y 9 indeterminados (jaula, 16–19).
  - **Motor**: el pico real está un 0,7–1,8 % por debajo de 1800 rpm, lo esperable en un motor de inducción de 4 polos a
    60 Hz con poca carga; no es un artefacto de la red (no está en 30,00 Hz, varía por fichero, 2× separado de 60 Hz en
    58/60). Línea fuerte en 120 Hz (2× la red). 12 ficheros registran > 1800 rpm, imposible sin variador.
  - Nota en DATA.md. Ningún veredicto cambia.
  - Incidencia: la ejecución falló al escribir `report.md` (plantilla); se generó con `--report-only` desde el CSV, sin
    reevaluar (DECISIONS).
- ROADMAP v0.2 en DECISIONS: velocidad por la corriente del motor; minutos de datos sanos que necesita una máquina nueva.

**Parte 2 — Paso 8: auditoría de datos de drones**
- Descargados y verificados (sin pasos manuales): UAV-FD (CC BY 4.0), PADRE (**sin licencia declarada** en el
  repositorio; el artículo es CC BY 4.0) y DronePropB (CC BY 4.0). `scripts/get_drone_data.py`.
- Cargadores `src/rotorscope/io/drones/` (estructura común `DroneRecording`), `scripts/audit_drones.py` →
  `results/drones_audit/`. DATA_DRONES.md. **PROTOCOL_DRONES.md** guardado antes de evaluar (commit `0642031`), con el
  test de que ninguna partición mezcla segmentos de un vuelo o experimento.
- **Unidades sanas por vehículo**: UAV-FD 6 vuelos; PADRE Bebop 2: 1; PADRE Solo: 1; DronePropB: 9 por dron (3 por
  velocidad). **Ninguno llega a 10.**
- fs real: UAV-FD ≈ 380 Hz e irregular (no es "alta frecuencia": < 1 kHz; solo el 1× del rotor, ≈ 90 Hz, es
  observable); PADRE 500 Hz sin velocidad medida; DronePropB piezo 10 kHz e IMU 1 kHz, sin velocidad medida ni rotor
  etiquetado.

**Decisión: SOLO AUDITORÍA.** Los drones quedan documentados como trabajo futuro (ROADMAP). Con ≤ 6 unidades sanas por
vehículo y condición, la regla 10 hace que las falsas alarmas salgan siempre "potencia insuficiente": no se podría
afirmar que la alarma cumple α en drones. Lo único afirmable sería descriptivo (qué fracción de vuelos con fallo se
detecta en UAV-FD, con IC muy anchos, y la identificación del motor con abstención), sin garantía de falsas alarmas.

**Calidad**: ruff, mypy --strict y 98 tests en verde.

**CI**: `gh run list --limit 3` → los 3 últimos runs en verde (último: `0446d77`, run 45444260915).

**Decisiones pendientes para Julián**
1. ¿Confirmas "solo auditoría" para drones, o quieres un Paso 9 reducido y solo descriptivo en UAV-FD (6 sanos, sin
   afirmar nada sobre falsas alarmas)?
2. PADRE no tiene licencia: ¿escribimos a los autores (AeroLabPUT) para aclararla? (No se ha contactado con nadie.)
3. Ottawa: ¿excluimos en el futuro los 18 ficheros "referencia dudosa" de las evaluaciones que usan la velocidad
   registrada (sería un PROTOCOL_v7, no retroactivo)?

**Siguiente paso**: v0.2 del ROADMAP (propuesta: minutos de datos sanos necesarios para una máquina nueva, con datos
industriales que ya tenemos), salvo que Julián prefiera otra cosa.

---

## 2026-11-24 · Paso 7 (velocidad de giro a partir de la nominal) · **REVISAR**

**Hecho** (decisiones de Julián del 2026-11-20)
- **API y CLI**: `rpm_nominal` / `--rpm-nominal` (velocidad de placa o consigna). Sin `rpm`, la velocidad real se
  estima con el estimador de un pico en ±5 % de la nominal, con su σ. El informe dice "velocidad estimada X ± Y rpm, a
  partir de la nominal Z". Sin `rpm` ni `rpm_nominal` → `rpm_missing`. Sin estimación a ciegas (la rama
  `paso7-borrador` queda como está, documentada).
- **PROTOCOL_v6** (`1ba99d6`, hash en DECISIONS):
  - (a) se retira el estimador de varios armónicos de v5 c; la alternativa es el de un pico en ±5 % de la nominal;
  - (b) **regla nueva de validez de las falsas alarmas**: no hay violación, el valor puntual es ≤ 2α y hay ≥ 10 sanos;
    si no, "potencia insuficiente". Está también en CLAUDE.md (regla 10).
  BENCHMARK.md tiene una nota de cómo quedarían los resultados anteriores, sin cambiar sus veredictos: Ottawa cumple;
  Paderborn-A, violación; Paderborn-C, IMS y LOHO, potencia insuficiente.
- **§S7** guardado antes de ejecutar (`47dd807`). La primera ejecución (2026-11-20) se interrumpió desde fuera, sin
  ningún resultado (DECISIONS). Se relanzó una vez → `results/s7/`: speed_rows, identification_rows y per_unit en
  parquet, más la figura. BENCHMARK.md tiene una sección S7.
- Tests sintéticos: velocidad conocida, nominal desviada un ±3 %, nominal desviada un 10 % (máximo en el borde) y API
  con `rpm_nominal`. Quickstart y README actualizados (`--rpm`, `--rpm-nominal` o ninguna).

**Resultados** (`results/s7/report.md`; error frente a la velocidad conocida)
- **CWRU (desarrollo)**: error mediano 0,008 Hz [0,006; 0,013]; 0/38 errores > 1 %; el 95 % de los errores caen dentro
  de ±3σ_f. La identificación no cambia (cobertura 0,61 y precisión 0,91 con las dos velocidades).
- **Ottawa**: error mediano 0,68 Hz [0,34; 1,03]; 44/60 errores > 1 %; σ_f lo cubre solo en el 17 %.
  - Las estimaciones se agrupan en ~1782–1788 rpm, mientras que la velocidad registrada va de 1700 a 2190 rpm (6
    ficheros quedan fuera de ±5 % de 1750).
  - No se puede saber si falla la referencia o el estimador.
  - Identificación: cobertura 0,30 → 0,20 (diferencia −0,10 [−0,20; 0,00]).
- **Paderborn** (frente al canal de velocidad medido): error mediano 0,17 Hz [0,13; 0,22]; el 43 % de las mediciones
  tiene un error > 1 %.
  - A 1500 rpm, el 30 %; a 900 rpm, el 81 %, y el máximo en el borde en el 36 %.
  - Identificación: cobertura 0,09 → 0,01 con `rpm_uncertain` (0,05 sin la regla). Precisión 1,00 → 0,92.
  - La regla hace que se abstenga en vez de equivocarse.
- **Lectura**: estimar la velocidad a partir de la nominal solo es fiable en CWRU (el conjunto de desarrollo). En
  Ottawa y Paderborn la identificación con velocidad estimada casi siempre contesta "no lo sé". Es seguro, pero
  apenas útil.

**Calidad**: ruff, mypy --strict, 85 tests y cobertura del núcleo 95 %.

**CI**: `gh run list --limit 3` → los 3 últimos runs en verde (último: S7 resultados, run 45434552709; Python 3.11 y 3.12).

**Decisiones pendientes para Julián**
1. ¿Se mantiene `--rpm-nominal` en el producto tal como está? Alternativas: añadir un aviso de que la identificación
   con velocidad estimada solo se ha validado en CWRU, o pedir tacómetro para identificar.
2. Ottawa: ¿se trata la velocidad registrada como dudosa en los ficheros donde se aleja de lo que muestra el espectro
   (p. ej. O_7_2 registra 2190 rpm)?
3. Paderborn a 900 rpm: la línea 1× del eje casi no se ve. ¿Merece la pena un estimador por la corriente del motor
   (fuera del alcance actual)?

**Siguiente paso**: Paso 8 (auditoría de datos de drones), salvo que Julián quiera resolver antes lo anterior.

---

## 2026-11-19 · Decisiones (Pasos 5–6) · Anexo Paderborn v5 · Paso 7 · **BLOQUEADO** (Paso 7: velocidad sin referencia)

**Parte 1 — decisiones de Julián (hecho)**
- DECISIONS.md: se aceptan las del Paso 6 (Rüger r = n/2, carga solo si se conoce en las dos, aviso de pocas
  ventanas) y las tres de S5 (snapshot = Rüger n/r·p₍ᵣ₎ con n = 10 y r = 5).
- El aviso a ~600 h del rodillo del ensayo 1 de IMS se marca **"ambiguo"** en BENCHMARK.md, con las dos lecturas. Es
  un cambio de presentación en `scripts/make_benchmark.py`; `results/s5` no se toca.
- No se contacta con NASA.
- **Adenda de PROTOCOL_v5**: un aviso cuenta para la antelación solo si se mantiene hasta el fallo (sin huecos > 24 h
  entre eventos ni hasta el final). Commit `6c71c14`; hash en DECISIONS.

**Parte 2 — anexo "Paderborn con PROTOCOL_v5 (no independiente)" (hecho, una ejecución)**
- §S4_v5 guardado antes de ejecutar (`64a28e1`, hash en DECISIONS). Se ejecutó una vez → `results/s4_v5/`; apartado
  separado en BENCHMARK.md.
- **Incidencia**: la ejecución guardó todas las métricas y falló al escribir `report.md` (error de plantilla).
  `report.md` se generó desde `metrics.json` con `--report-only`, sin reevaluar.
- **Resultados** (LOHO: 1 sano de test, 2 de línea base, 3 de calibración; 4 condiciones):
  - El combinado v5 detecta el daño real en el 90–98 % de las mediciones y el artificial en el 83–88 %.
  - En S4-A (combinado de 2) era real 0,85 con FPR 0,98.
  - **FPR por medición en los sanos dejados fuera: 18–32 %** (IC hasta ~67 %). **K002 está en alarma el 100 % en las 4
    condiciones.**
  - La validez en C (mismo rodamiento) se mantiene sin violaciones.
  - La identificación con velocidad medida y sin 16 kHz tiene cobertura 0–16 % y precisión 1,00 cuando contesta.
- **Interpretación**: la regla fijada dice "se cumplen las condiciones", lo que solo justifica una prueba
  independiente. Pero el criterio era débil (con 6 sanos el IC empieza en 0). **La conclusión no cambia: el modo entre
  máquinas sigue sin ser recomendable.**

**Parte 3 — Paso 7 (BLOQUEADO en la estimación sin referencia)**
- **Dos intentos honestos de estimar la velocidad sin tacómetro ni nominal fallan en CWRU** (desarrollo;
  `scripts/dev_s7_blind_speed.py` → `results/dev/s7_blind_speed.json`):
  - (1) peine 1×–5× de v5 c: error mediano 56,7 Hz (elige ≈ 3× la velocidad);
  - (2) peine blanqueado con todos los armónicos hasta 500 Hz: 17–57 Hz (elige subarmónicos o múltiplos).
- Con referencia nominal ± 5 %:
  - el estimador v4 de un pico tiene un error mediano de 0,008 Hz;
  - el de varios armónicos de v5 c tiene 0,19 Hz, y su σ subestima el error.
  Es decir, **v5 c no pasa su validación en CWRU**.
- No se congeló §S7 ni se ejecutó `bench.final`, para no evaluar un estimador que falla en desarrollo.
- **En `main`**: la regla **`rpm_uncertain`** (`physics.rpm_uncertain` + `identify`), aplicada en la API. Hay abstención
  si la incertidumbre σ_f solapa las bandas de dos defectos o de un defecto y un armónico del eje (tolerancia física
  de v4), y solo si ese solape lo causa la incertidumbre; también con σ_f no finito o con f̂ en el borde. Tiene tests.
  Con `rpm=None` la API sigue sin identificar (`rpm_missing`).
- **Borrador** en la rama `paso7-borrador`: estimador a ciegas, API con `rpm=None` y módulo S7.

**Calidad**: ruff, mypy --strict, 77 tests y cobertura del núcleo 95 %.

**CI**: `gh run list --limit 3` → los 3 últimos runs en verde (último: `a685378`, run 44624939699; Python 3.11 y 3.12). Figuras candidatas: ninguna nueva (el anexo no genera figuras y S7 no se ejecutó).

**Decisiones pendientes para Julián**
1. Paso 7, una de dos:
   - (A) pedir una velocidad aproximada (`--rpm-nominal`, de placa) y estimar la real en ±5 % con el estimador v4,
     que funciona en CWRU; luego S7 se evalúa así en CWRU, Ottawa y Paderborn;
   - (B) otro estimador sin referencia (canal de corriente, cepstrum…), con su propio desarrollo.
2. ¿Se retira de v5 c el estimador de varios armónicos? No pasó su validación en CWRU.
3. Para protocolos con pocos sanos, ¿se fija un límite para el FPR puntual o para el límite superior, y no solo para
   el inferior?

**Siguiente paso**: tras la decisión (A/B), terminar el Paso 7 (§S7 antes de evaluar, una ejecución, `results/s7/`).

---

## 2026-11-19 · Paso 6 (API, CLI e informe HTML) · **COMPLETADO**

**Hecho**
- **API pública** (`src/rotorscope/api.py`, exportada en `rotorscope`):
  - `Baseline.fit(signals, fs, rpm, load, asset_id, meta, interference)` → `.save()` / `.load()` (`.npz` + `.json`
    con versión, configuración y SHA-256 de los datos);
  - `diagnose(...)` → `Diagnosis`: p-valor conformal, alarma, defecto o ABSTAIN con motivos, validez, avisos,
    hipótesis y evidencia;
  - sin estado global y determinista (test).
- **Detectores seleccionables**: `combo` (por defecto, PROTOCOL_v5), `rms`, `mahalanobis` y `env_sk`. README.md recoge
  dónde destacó cada uno según BENCHMARK.md (`--help` lo resume).
- **Validez** con la definición de Julián (`check_validity`), con aviso visible "modo entre máquinas: no validado" y
  "validez no verificable".
- **Comprobación de n_cal**: si la línea base no basta, error claro con el mínimo (combo 120 ventanas, uno solo 40, con
  α = 5 %).
- **CLI** (typer): `fit-baseline`, `diagnose` (`--html`), `report` (`--lang es`), `bearings` (geometrías con fuente) y
  `bench`. Lee CSV, WAV, MAT y NPY con errores accionables. `rotorscope.toml` se valida con una dataclass
  (`config.py`).
- **Informe HTML autocontenido** (`report.py`, inglés por defecto, español con `--lang es`):
  - un recuadro sencillo con alarma, estado y validez;
  - la figura "¿Hay alarma?";
  - solo si hay alarma, "¿Qué pieza falla?" y la tabla de evidencia;
  - detalles técnicos;
  - la caja "Hipótesis y límites".
  Nunca habla de probabilidad de fallo (test).
- **Calidad**: `mypy --strict` en `src/` sin errores; 12 tests nuevos (`tests/test_api.py`, 72 en total); cobertura del
  núcleo ≥ 85 % (api 97 %, report 97 %, cli 86 %, files 87 %, config 88 %); CI con mypy y cobertura.
- **Quickstart** (`examples/quickstart.md`) ejecutado en un entorno limpio (`uv venv` + `uv pip install .`): 3
  comandos, de un fichero Ottawa a un informe.
- **Capturas reales** del informe: `docs/assets/candidates/report.png` y `report_es.png`.

**Resultados** (demostración, no evaluación; ninguna métrica nueva)
- Ottawa rodamiento 1: línea base `H_1_0` (10 s → 50 + 50 ventanas), medición `I_1_2` ("fallo"), detector RMS. Sale
  alarma SÍ (p = 3,9 %) y "no lo sé" (líneas de defecto sobre armónicos del eje; evidencia < z_min), con validez
  verificada.
- El combinado no puede alarmar con esa línea base (necesita 120 ventanas): la API da el error con el mínimo, como pidió
  Julián.
- Mahalanobis da p = 7,8 % (**sin alarma**) aunque todas sus ventanas están por debajo del 5 %: con solo 50 ventanas
  de calibración, la regla de la medición completa (2 × p de rango central) es muy exigente. Documentado en el
  quickstart y con el aviso `low_calibration` en el informe.

**CI**: `gh run list --limit 3` → el último run en verde (`mypy --strict: tipos de numpy…`, run 44576213412;
Python 3.11 y 3.12: ruff, mypy --strict, 72 tests y cobertura del núcleo 95 %). Los 2 runs anteriores (`1ea2e3a`,
`dddc2ca`) fallaron en mypy solo en Linux, porque allí numpy infiere otros tipos para `rfftfreq`; se corrigió
en `dsp.py` y `speed.py` sin cambiar ningún valor.

**Decisiones pendientes para Julián**
1. ¿Aceptas la regla de la medición completa, p = 2·p₍⌈K/2⌉₎? Es la de S5, generalizada. Es válida con dependencia,
   pero exigente con líneas base cortas.
2. ¿Aceptas que la carga solo se compare si se conoce en las dos? Si no, queda una nota y no "no verificable".
3. ¿Aceptas usar el umbral "n_cal < 2× mínimo" solo para mostrar el aviso de pocas ventanas?
4. Siguen abiertas las del Paso 5: el final del ensayo 3 de IMS, el aviso a 608 h y el anexo de Paderborn con v5.

**Siguiente paso**: Paso 7 (velocidad de giro estimada con incertidumbre: `estimate_speed` sin tacómetro y motivo de
abstención `rpm_uncertain`).

---

## 2026-11-19 · Paso 5 (IMS) · **COMPLETADO** (descriptivo, sin regla GO/NO-GO; ver decisiones pendientes)

**Hecho**: IMS descargado de la página oficial de NASA PCoE (zip, `IMS.7z`, 3 `.rar` y Readme con SHA-256 en
`scripts/data_hashes.json`; `scripts/get_ims.py`) y auditado solo en estructura (`scripts/audit_ims.py`). DATA.md §5:
fuente, condiciones de uso tal como figuran (sin licencia explícita; cita pedida; uso bajo propia responsabilidad),
canales y rodamientos que fallan. **Hallazgo**: el ensayo 3 trae 6324 ficheros (hasta el 18-abr-2004) y el Readme
documenta 4448 (hasta el 4-abr-2004 19:01:57), que son exactamente los primeros → principal = rango documentado;
sensibilidad = los 6324. PROTOCOL.md §S5 (configuración v5; IMS sin inversor documentado → no se excluye ninguna banda)
guardado en `0f738a5` antes de evaluar (hash en DECISIONS.md). Código nuevo: `io/ims.py`, `bench/s5.py`,
`features.allowed_bands` (exclusión de bandas de v5 b), figuras S5, sección IMS de `make_benchmark.py`; 8 tests nuevos
(60 en total). Prueba de punta a punta con snapshots sintéticos antes de congelar. `bench.final --step s5` una vez →
`results/s5/`; figura de antelación rehecha con `--replot` (sin cambios en metrics.json ni report.md). BENCHMARK.md v3.

**Resultados** (`results/s5/report.md`; 4 rodamientos que fallan, 8 que no, n = 3 ensayos):
- Antelación del combinado de 3 detectores (horas de reloj hasta el final del ensayo): ensayo 1 rod. 3 (pista
  interior) 79 h; ensayo 1 rod. 4 (rodillo) 608 h (al 27 % del ensayo, en un tramo que luego vuelve a la normalidad:
  ver todos los eventos); ensayo 2 rod. 1 (pista exterior) 75 h; ensayo 3 rod. 3 (pista exterior) **sin aviso**.
  Avisa en 3/4. RMS avisa en 4/4 (ensayo 3: 234 h, con solo 2 eventos); curtosis 3/4; envolvente-SK sola 2/4 y tarde.
- Falsas alarmas (fase [10 %, 50 %] de los 8 que no fallan): combinado 3 eventos / 1370 h de funcionamiento =
  **0,22 por 100 h [0,05; 0,64]** (Garwood); RMS 0,29 [0,08; 0,75]; curtosis y envolvente-SK 0 [0; 0,27].
- Validez descriptiva: FPR por ventana del combinado con α = 5 %: 3,3 % [2,8; 3,9]; por snapshot 0,3 % (la mezcla
  2·p₍₅₎ es conservadora). Ninguna marca de violación.
- Sensibilidad del ensayo 3 con 6324 ficheros (otra línea base): el combinado avisa 150 h antes del último fichero,
  pero da 22 eventos en la fase sana de los otros 3 rodamientos (1263 h): las falsas alarmas dependen mucho del tramo
  de línea base.
- En el ensayo 2 los 3 rodamientos que no fallan también están en alarma en el último 10 % (eje común).

**CI**: `gh run list --limit 3` → los 3 últimos runs en verde (último: `a48adfa`, run 44541891271; Python 3.11 y 3.12).

**Anexo "Paderborn con PROTOCOL_v5 (no independiente)"**: **no ejecutado** en esta sesión por falta de margen
(requiere implementar en `s4.py` la variante leave-one-healthy-out, el canal de velocidad, la exclusión de 16 kHz y
recalibrar umbrales en CWRU, más una ejecución larga). Queda pendiente con su sección separada en BENCHMARK.md.

**Para el Paso 6 (decisión de Julián, 2026-11-19): definición de validez que comprobará la API** antes de dar un
p-valor con la línea base guardada:
- **Misma máquina** = mismo `asset_id` en la línea base y en la medición. Distinto → aviso "línea base de otra máquina:
  modo entre máquinas, experimental y no validado".
- **Misma condición** = velocidad (y carga, si se conoce) de la medición dentro del rango de la línea base ± 5 %
  (rango = [mín, máx] de las mediciones de la línea base, ampliado un 5 % por cada lado). Fuera → aviso "condición
  fuera de la línea base".
- **fs distinta** a la de la línea base = **error** (no se calcula nada).
- **Faltan datos** (sin `asset_id`, sin velocidad en la línea base o en la medición) → el informe dice
  **"validez no verificable"** y lo explica; nunca lo da por bueno en silencio.

**Decisiones pendientes para Julián**: (1) aceptar las definiciones que añadí a las suyas antes de evaluar: p-valor
del snapshot = 2·p₍₅₎ de sus 10 ventanas; exposición en horas de funcionamiento (paradas > 30 min fuera); canal 1 de
cada par en el ensayo 1. (2) Ensayo 3: ¿preguntar a NASA/IMS cuál es su final real? (3) ¿El aviso a 608 h del rod. 4
del ensayo 1 se trata como acierto temprano o como falsa alarma? (No hay inspección intermedia que lo diga.)
(4) ¿Cuándo ejecutar el anexo de Paderborn con v5?

**Siguiente paso**: Paso 6 (API, CLI e informe HTML) con la definición de validez de arriba; antes, si Julián quiere,
el anexo de Paderborn con v5.

---

## 2026-11-19 · Cierre del Paso 4 + PROTOCOL_v5 · **REVISAR** (sin reevaluar)

**Hecho**: cierre pendiente del Paso 4 sin tocar `results/s4`: CI de `c99353e` en verde; figuras candidatas
(`docs/assets/candidates/s4_validity_ABC.png`, `s4_detection_A.png`); notas de Obsidian (02–06, 09, 10).
Cambio de mensaje del producto en DECISIONS.md y BENCHMARK.md ("Modos de uso"): **modo principal = línea base de la
propia máquina** (Ottawa-I y Paderborn-C, validado en los dos bancos); **modo entre máquinas = experimental, no
recomendado** (bien en Ottawa-II, mal en Paderborn-A/B); en Paderborn el mejor detector fue la envolvente con banda por
curtosis espectral. Licencias de datos en DATA.md §4 y README (Paderborn CC BY-NC 4.0, Ottawa CC BY 4.0).
PROTOCOL_v5 guardado en `226f746` (LOHO en Paderborn-A, exclusión de 16 kHz ± 1 kHz, velocidad medida de Paderborn,
combinado de 3 detectores). **Nada evaluado.**

**Resultados**: ninguno nuevo (los de S4 en `results/s4/report.md`).

**CI**: `gh run list --limit 3` → los 3 últimos runs en verde (último: `c99bebe`, run 44526047687).

**Decisiones pendientes para Julián**: (1) ¿cuándo evaluar PROTOCOL_v5 en Paderborn (no independiente)? (2) el aviso de
la API "línea base de otra máquina" se implementará en el Paso 6; ¿qué se considera "misma máquina y condición"?

**Siguiente paso**: Paso 5 (IMS), que usa el modo principal (línea base de la propia máquina).

---

## 2026-11-19 · Paso 4 · **REVISAR** (detección REVISAR, identificación REVISAR) · cierre completado el 2026-11-19

**Hecho**: decisiones 0–4 de Julián (CI en CLAUDE.md; n_cal ≥ 2/α − 1 en BENCHMARK; severidad continua; C1 revisada con
f̂ y tolerancia física; per_window.parquet y S3 migrado sin reevaluar). Paderborn descargado (sin registro), auditado
(1 fichero ilegible excluido; geometría por rodamiento: FAG con primitivo 28,55 mm). PROTOCOL_v4 en `7a93167` antes de
evaluar. Primera ejecución abortada por memoria antes de evaluar (DECISIONS). `bench.final --step s4` una vez →
`results/s4/`. BENCHMARK.md v2.

**Resultados** (`results/s4/report.md`): C (mismo rodamiento) sin violaciones del combinado. A: el combinado da
alarma en ~98 % de las mediciones de los 3 sanos de test (violación del FPR por medición en las 4 condiciones): con 2
sanos de calibración no se calibra un rodamiento sano nuevo. Su "detección" de daños reales (0,85) no significa nada
con ese FPR; AUROC p real 0,43. Envolvente banda SK: AUROC p real 0,94, FPR 0. B: 12/12 pares con violación; la
variante con recalibración no lo arregla. Identificación: cobertura 0,06 (< 0,30), precisión 13/13. σ_f en Paderborn
0,20 Hz (se esperaba ≤ 0,05). f̂ en Ottawa difiere 0,68 Hz de la registrada. A posteriori: la banda elegida en KA04
(14,6–18,2 kHz) incluye la conmutación del inversor (16 kHz).

**Decisiones para Julián**: calibración por medición con solo 2 rodamientos sanos (¿leave-one-healthy-out?);
banda de envolvente que evite 16 kHz; σ_f con mediciones de 4 s.

**Siguiente paso**: completar el cierre de sesión del Paso 4 y decidir lo anterior antes del Paso 5.

---

## 2026-11-18 · Paso 3 · **COMPLETADO** (veredicto del protocolo S3: GO)

**Hecho**
- Decisiones de Julián: A (FAFNIR, fuente = autores del dataset), B (metrics.json con resultados por unidad, con
  test), C1–C4 en PROTOCOL_v3, guardado en `89f5e0a` antes de evaluar (hash en DECISIONS.md).
- Código: regla de armónicos del eje (`physics.shaft_overlap`, `identify` con `overlap_rule`), Bonferroni y p-valores
  de grabación completa (`bench/evaluate.py`), `bench/s3.py` (referencias, alarma por grabación C3, severidad,
  pareadas, persistencia por unidad), `source_only.py` (XGBoost con 9 features temporales), `scripts/make_benchmark.py`.
  33 tests en verde.
- Desarrollo en CWRU (`bench.dev --step s3`): umbrales con C1 = 25 / 5 (iguales a S2). En CWRU el AUROC del
  combinado sobre su p-valor se saturaba → AUROC y severidad principales sobre p-valores para todos (declarado
  antes de evaluar).
- `bench.final --step s3` ejecutado una vez → `results/s3/`. `BENCHMARK.md` v1 generado solo desde `results/`.

**Resultados** (`results/s3/report.md`, `BENCHMARK.md`; análisis principal n = 15 rodamientos)
- Escenario II (rodamiento nuevo), alarma por grabación calibrada (C3, α_rec = 0,10, p mínima 1/15): combinado
  Bonferroni → falsas alarmas 1/15 [0,00; 0,32], 'en desarrollo' 13/15, 'fallo' 15/15 [0,78; 1,00]. RMS: 1/15, 13/15,
  13/15. ΔAUROC sobre p-valores (combinado − RMS) −0,002 [−0,007; 0,000]; McNemar 2/0, p = 0,5. Mahalanobis S1
  solo detecta 7/15 'fallo'. **GO** según la regla pre-registrada.
- Escenario I: el combinado no puede alarmar con α = 0,05 (p mínima 2/21 = 0,095; declarado antes). RMS y Mahalanobis
  detectan 15/15.
- Severidad ordinal sobre p-valores: casi no informa (se satura). Sobre el score: Mahalanobis I 10/15, RMS 8/15.
- Identificación con C1 (no independiente): 'any' cobertura 0 (previsto por la geometría); 'exclude' cobertura 0,37,
  precisión 0,36 (peor que S2 original, 0,60). XGBoost source-only: dice "pista interna" en las 20 grabaciones
  (exactitud 0,50); detección AUROC 0,65.

**Decisiones pendientes para Julián**
1. Escenario I: el combinado no alarma con α = 0,05 con 20 ventanas de calibración. ¿Bloque de calibración más largo,
   α = 0,10 en I, o combinado solo para el escenario II (PROTOCOL_v4)?
2. Severidad: la medida sobre p-valores no sirve (saturación). ¿Pre-registrar una severidad sobre un score continuo
   del combinado para el Paso 4?
3. Regla C1: con tolerancia 2 % la geometría de Ottawa es casi no identificable. ¿Se mantiene "any" como principal
   para Paderborn (prueba independiente)?
4. `results/s3/metrics.json` pesa 1,8 MB por guardar cada ventana por unidad. ¿Aceptable en el repo?

**Siguiente paso**: Paso 4 (validación en Paderborn), con C1 como prueba independiente.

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
