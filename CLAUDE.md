# CLAUDE.md — Rotorscope
## Qué es
Motor open source de diagnóstico de maquinaria rotativa por vibración. Detección de anomalías calibrada (conformal)
respecto a una línea base sana, evidencia física (envolvente, orden de giro, frecuencias de defecto) e identificación
con abstención explícita. Industria primero; drones como extensión experimental. Plan: ROTORSCOPE_MASTER_PLAN.md.
## Reglas científicas (no negociables)
1. La unidad independiente es el rodamiento, la grabación o el vuelo, nunca la ventana. Los IC se calculan por unidad.
2. PROTOCOL.md (o la sección del paso) se guarda en el repositorio ANTES de cualquier evaluación final. Los datos de test
   solo se cargan con rotorscope.bench.final, que comprueba que PROTOCOL.md no tiene cambios sin guardar y registra el
   hash del commit.
3. Prohibido cambiar el protocolo, umbrales o tests después de ver el test. Los cambios se declaran como PROTOCOL_vN.
4. Conformal: la garantía P(p ≤ α) ≤ α es marginal, por ventana y solo bajo intercambiabilidad entre los sanos de
   calibración y los de test. No implica nada por máquina, por grabación, por hora ni bajo cambio de condiciones.
   "No hay violación significativa" NO es una prueba de garantía.
5. Las puntuaciones no son probabilidades. Solo se usan "p-valor conformal" (con sus hipótesis) y "score".
6. Nunca se inventan geometrías ni metadatos: cada uno lleva su fuente o queda verified=false, y eso provoca
   ABSTAIN en la identificación.
7. Tres niveles de validación: (1) laboratorio, mismo banco; (2) bancos distintos; (3) equipos industriales reales.
   El proyecto solo demuestra (1) y (2).
8. Ningún número sin un script reejecutable con semilla. Si algo falla tras 2 intentos honestos: para, documenta y
   marca BLOQUEADO.
9. Código mínimo: nada de abstracciones sin un segundo uso real. Tipado y tests en todo lo que va en src/.
10. Validez de las falsas alarmas. Protocolos desde el 2026-11-24 (PROTOCOL_v8 y su adenda; no retroactiva), cinco
    niveles, en este orden:
    - "violación": hay violación significativa (límite inferior del IC 95 % > α);
    - "potencia insuficiente": < 10 unidades sanas (sin violación);
    - "no cumple (sin significación)": ≥ 10 unidades y valor puntual > 2α, sin violación significativa;
    - "cumple": valor puntual ≤ 2α, ≥ 10 unidades sanas Y límite superior del IC 95 % ≤ 2α;
    - "compatible con lo prometido": valor puntual ≤ 2α y ≥ 10 unidades, pero límite superior del IC 95 % > 2α.
    El IC es por unidad; si cada unidad aporta ≤ 1 decisión o el bootstrap sale degenerado ([0; 0]), se usa
    Clopper-Pearson sobre unidades (`rotorscope.stats.false_alarm_verdict`). Protocolos del 2026-11-19 al v7: regla de
    tres condiciones (PROTOCOL_v6 b); sus veredictos no cambian. Lo público (README, docs) usa siempre la regla
    vigente más exigente; BENCHMARK.md conserva cada veredicto con su protocolo y anota cómo quedaría.
## Congelación de funciones (desde el 2026-11-26, Paso 12)
- No se añaden funciones, opciones de la CLI, detectores ni campos nuevos: solo correcciones (de errores, mensajes,
  documentación, empaquetado y tests). Las peticiones de función van a ROADMAP/ISSUES.md, no al código.
- Cada corrección lleva su test y su entrada en ISSUES.md. Si toca el protocolo o resultados: PROTOCOL_vN y bench.final.
- La congelación se levanta solo por decisión escrita de Julián (DECISIONS.md), después de la v0.1.0.
## Figuras (todas, también las futuras)
- Estilo "hoja de ensayo" de `rotorscope.sheet` (DECISIONS 2026-11-26): grafito, una rejilla tenue, leyenda en una
  línea sin caja, rotulación técnica (osifont) y datos en monoespaciada; ámbar solo para fallos y la chaveta.
- Título en forma de pregunta sencilla ("¿Hay alarma? Rodamiento N"); subtítulo con el contexto (datos, escenario,
  cómo leerla: "por debajo de la línea = alarma").
- Cada eje con el nombre claro primero y el técnico entre paréntesis: "Respuestas equivocadas (riesgo, %)". En
  porcentaje cuando aplique (α, FPR, cobertura, riesgo, p-valores), con coma decimal.
- Leyendas y líneas en lenguaje sencillo ("Límite de alarma (α = 5 %)", "Real = prometido", "Contestar siempre",
  "Regla de Rotorscope", "Giro del eje"); defectos en español (pista exterior/interior, bola, jaula).
- Vocabulario fijo: p-valores → "Parecido a la máquina sana (p-valor conformal)"; espectro → "Repeticiones por segundo
  (frecuencia de la envolvente, Hz)" y "Fuerza de la repetición (amplitud)"; FPR frente a α → "Falsas alarmas
  prometidas, máximo (α, %)" y "Falsas alarmas reales en máquinas sanas (FPR, %)".
- Cambiar la presentación nunca cambia datos: se rehace con `--replot` (bench.dev / bench.final), que no reevalúa y
  comprueba que metrics.json y report.md no cambian.
## Inicio de sesión
Lee PROGRESS.md (último estado y siguiente paso), comprueba que el estado esperado del paso se cumple y, si no,
para y explica.
## Cierre de sesión (SIEMPRE, también si hay bloqueo)
1. `uv run ruff check .` y `uv run pytest`. Si fallan, NO marques el paso como completado.
   CI de GitHub: tras hacer push, `gh run list --limit 3` y reporta su estado (en PROGRESS.md y en el mensaje final).
   Si falla, arréglalo antes de marcar COMPLETADO.
2. PROGRESS.md: añade arriba una entrada con fecha, paso, estado (COMPLETADO | REVISAR | BLOQUEADO), resultados (con la
   ruta a results/), decisiones pendientes para Julián y el siguiente paso.
3. Visuales: copia a docs/assets/candidates/ solo las figuras reales útiles para el README, con una entrada en
   docs/assets/ASSETS.md (archivo, script que la genera, run_id).
4. Obsidian: lee la ruta en .vault_path. Si existe y puedes escribir en ella, actualiza SOLO notas dentro de esa carpeta
   (Projects/Rotorscope). Si no, escribe las mismas notas en obsidian_outbox/ y avísame. Reglas:
   - Notas: "00 - Visión del proyecto", "01 - Roadmap", "02 - Diario de desarrollo", "03 - Arquitectura y decisiones",
     "04 - IA, DSP y conceptos aprendidos", "05 - Experimentos y resultados", "06 - Problemas y soluciones",
     "07 - Ideas futuras", "08 - Recursos y referencias", "09 - Próximo paso".
   - Añade entradas fechadas y breves (≤ 15 líneas por nota y sesión). Enlaza con [[nombre de nota]]. Referencia los
     archivos del repo por su ruta relativa (p. ej. `results/s1/report.md`).
   - Solo hechos de esta sesión: qué se construyó, qué se aprendió (explicado para estudiar), por qué se decidió, los
     resultados reales con IC, los errores y su solución, lo pendiente. No inventes aprendizajes. No copies logs ni código.
   - No crees notas vacías. Nunca toques archivos fuera de Projects/Rotorscope/. Nada de secretos, claves ni rutas de
     datos personales en el repo público.
   - "09 - Próximo paso" se REESCRIBE entera con el paso siguiente y qué debe revisar Julián.
5. Mensaje final: resumen, resultados clave, errores, decisiones pendientes y la línea
   "¿PUEDO CONTINUAR? SÍ — PASO N" o "¿PUEDO CONTINUAR? NO — motivo".
6. EXPLICACIÓN PARA JULIÁN (obligatoria, al final del mensaje final y también en Obsidian, en la nota
   "10 - Explicado fácil" con una entrada fechada):
   - Escrita para alguien sin conocimientos técnicos, en español sencillo, máximo 15 líneas.
   - Sin jerga; si un término es imprescindible, explícalo con una comparación cotidiana.
   - Debe responder: 1) ¿Qué hemos intentado hoy y por qué? 2) ¿Qué ha salido (bien y mal), con números redondos?
     3) ¿Qué significa el veredicto? 4) ¿Qué haremos después y por qué?
   - Añade "Palabra del día": un concepto técnico explicado en 2–3 líneas, para ir aprendiendo.
   - Nunca exageres los resultados para que suenen mejor.
