# feedback/ — revisión interna con agentes (Paso 13)

**Esto es una revisión interna hecha con agentes de IA, no una revisión externa por expertos.** No hubo revisores
humanos externos (decisión del autor, 2026-12-01). Para el Paso 13 se lanzaron tres agentes de IA independientes,
cada uno con un rol asignado, en modo de solo lectura sobre la copia pública del repositorio (README, docs, código,
BENCHMARK, results) y sin acceso a `PROGRESS.md`, `DECISIONS.md` ni al historial de conversaciones:

| informe | rol asignado | qué revisó |
|---|---|---|
| [review-reliability.md](review-reliability.md) | ingeniero de fiabilidad industrial | uso en planta, piloto, afirmaciones exageradas, formatos de entrada |
| [review-statistics.md](review-statistics.md) | estadístico / ML | fugas, hipótesis conformales, IC por unidad, regla v8, comparaciones múltiples, cifras del README |
| [review-new-user.md](review-new-user.md) | usuario nuevo | instalar el wheel en un entorno limpio y seguir solo el README y el quickstart |

Límites: un agente puede equivocarse, pasar por alto lo que un experto vería y comparte sesgos con el modelo que
escribió el código. Sus informes son **hallazgos a comprobar**, no un aval. Cada hallazgo se comprobó y se clasificó
en [ISSUES.md](../ISSUES.md) (corrección científica > usabilidad > documentación > petición de función); las
peticiones de función van a la hoja de ruta y no se implementan durante la congelación.

Cómo informar de problemas: ver "How to review / report issues" en [CONTRIBUTING.md](../CONTRIBUTING.md).
`feedback/private/` está en `.gitignore`: nunca se publica.
