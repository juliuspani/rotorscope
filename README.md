# Rotorscope

Diagnóstico de maquinaria rotativa por vibración: alarmas calibradas (conformal) bajo hipótesis explícitas, evidencia
física y abstención cuando no hay información suficiente. **En desarrollo (v0.1.0 en curso).**

- Datos: `uv run python scripts/get_data.py` (ver `DATA.md`).
- Protocolo de evaluación: `PROTOCOL.md`. Progreso: `PROGRESS.md`.
- Desarrollo (CWRU): `uv run python -m rotorscope.bench.dev`. Evaluación final (Ottawa): `uv run python -m rotorscope.bench.final`.

## Licencias de los datos

El código es MIT. Los datos NO se redistribuyen: cada uno se descarga de su fuente oficial (`DATA.md` §4).

- **Ottawa UORED-VAFCLS: CC BY 4.0** — uso comercial permitido con atribución.
- **Paderborn KAt DataCenter: CC BY-NC 4.0** — solo uso no comercial; los resultados de Paderborn no pueden apoyar un
  uso comercial sin permiso de sus autores.
- CWRU (solo desarrollo): sin licencia explícita; consultar a su fuente antes de un uso comercial.

Licencia del código: MIT.
