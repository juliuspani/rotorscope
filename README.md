# Rotorscope

Diagnóstico de maquinaria rotativa por vibración: alarmas calibradas (conformal) bajo hipótesis explícitas, evidencia
física y abstención cuando no hay información suficiente. **En desarrollo (v0.1.0 en curso).**

- **Documentación**: `docs/` (mkdocs-material; `uv run mkdocs serve`): concepto, hipótesis estadísticas, cómo leer el
  p-valor y ABSTAIN, referencia de la API, benchmark y preguntas frecuentes honestas.
- **Ejemplos ejecutables** (también en la CI): [`examples/`](examples/README.md) — 01 Ottawa → informe, 02 máquina
  nueva con tus CSV, 03 reproducir el benchmark.
- Fichas: [`MODEL_CARD.md`](MODEL_CARD.md) y [`BENCHMARK_CARD.md`](BENCHMARK_CARD.md). Contribuir:
  [`CONTRIBUTING.md`](CONTRIBUTING.md) (incluida la plantilla "Aportar datos").
- Datos: `uv run python scripts/get_data.py` (ver `DATA.md`).
- Protocolo de evaluación: `PROTOCOL.md`. Progreso: `PROGRESS.md`.
- Desarrollo (CWRU): `uv run python -m rotorscope.bench.dev`. Evaluación final (Ottawa): `uv run python -m rotorscope.bench.final`.

## Uso (API, CLI e informe HTML)

Ejemplo completo con un fichero de Ottawa en 3 comandos: [`examples/quickstart.md`](examples/quickstart.md) (versión
ejecutable, con un recorte de Ottawa incluido: [`examples/01_quickstart`](examples/01_quickstart/README.md)).

```bash
rotorscope fit-baseline sano_1.wav sano_2.wav --rpm 1500 --asset-id bomba-7 -o base-bomba-7
rotorscope diagnose medida.wav -b base-bomba-7 --rpm-nominal 1500 --asset-id bomba-7 --bearing 6205-2RS-SKF -o diag.json
rotorscope report diag.json -o informe.html --lang es    # inglés por defecto
```

- Entradas: CSV, WAV, MAT y NPY (`--fs` si el fichero no la trae; `--channel` si tiene varias columnas).
  Configuración opcional: `rotorscope.toml` con alpha, window_s, z_min, m_min y detector (`--config`).
- **Validez**: la alarma solo está calibrada con una línea base de la MISMA máquina (`asset_id`) en la MISMA condición
  (velocidad, y carga si se conoce, dentro del rango de la línea base ± 5 %).
  - Con fs distinta: error.
  - Con otra máquina o condición: aviso visible "modo entre máquinas: no validado".
  - Si falta el asset_id o la velocidad: "validez no verificable".
- **Ventanas de calibración**: si la línea base no tiene suficientes para que el detector elegido pueda dar alarma con
  el α pedido, `diagnose` da error y dice el mínimo. El combinado necesita al menos 120 con α = 5 % (24 s de señal sana);
  cada detector solo, 40. Si el combinado no llega pero RMS sí, el error lo sugiere ("con estos datos puedes usar
  --detector rms (evidencia limitada: ver BENCHMARK §S9)"); **nunca se cambia de detector automáticamente**. Con un
  detector solo, el informe lleva el aviso de detector reducido.
- **Máquina nueva: cuántos datos sanos hacen falta** (Paso 9, `results/s9/report.md`): con el detector por defecto
  (combinado) hacen falta al menos 24 s de señal sana solo para poder dar alarma, y en el único banco con ≥ 10
  máquinas (Ottawa, 10 s sanos por máquina) no se alcanza. Con un detector solo (RMS, envolvente o Mahalanobis), **8 s
  de señal sana bastaron en Ottawa** para cumplir la regla de falsas alarmas del protocolo (0 de 15 máquinas con
  alarma falsa). Con la regla v8 (cuatro niveles, solo nota) sería **"compatible con lo prometido"**, no "cumple": con
  tan pocas máquinas el límite superior exacto es 21,8 %. En Paderborn (6 máquinas) e IMS (8) no hay potencia para afirmarlo;
  en IMS, con 1–2 h de aprendizaje las falsas alarmas fueron del 11–50 %.
- **Velocidad de giro** (para identificar la pieza):
  - `--rpm`: velocidad medida (tacómetro); se afina con la vibración en ±5 %.
  - `--rpm-nominal` (**EXPERIMENTAL**): velocidad de placa o consigna del variador. Sin `--rpm`, la real se estima
    de la vibración en ±5 % de la nominal (estimador de un pico, PROTOCOL_v6), y el informe dice "velocidad estimada
    X ± Y rpm, a partir de la nominal Z". **Velocidad estimada a partir de la nominal — validado solo en CWRU; en
    otros bancos falló con frecuencia (ver BENCHMARK §S7).** Si la estimación cae en el 10 % exterior de la ventana
    (más de 4,5 % de la nominal), no se identifica la pieza (`rpm_uncertain`; regla post-hoc, sin validar).
  - Si la incertidumbre de la velocidad solapa las bandas de dos piezas, o de una pieza y el giro del eje, la
    respuesta es "no lo sé" (`rpm_uncertain`).
  - **Sin ninguna de las dos**: hay alarma, pero la pieza no se identifica (`rpm_missing`) y la validez es "no
    verificable". No hay estimación a ciegas: falló en desarrollo (DECISIONS.md, Paso 7).
- El informe nunca da una "probabilidad de fallo": el p-valor conformal mide cuánto se parece la medición a la línea
  base sana, bajo hipótesis que el propio informe enumera.

### Detectores (`--detector`) y dónde se probó cada uno (según `BENCHMARK.md`)

| detector | qué mide | dónde destacó | dónde no |
|---|---|---|---|
| `combo` (defecto, PROTOCOL_v5) | Bonferroni de RMS + Mahalanobis + envolvente SK | IMS (único banco donde se evaluó en esta forma): avisa en 3 de 4 rodamientos que fallan; 0,22 falsas alarmas por 100 h [0,05; 0,64] | no avisa en el rodamiento 3 del ensayo 3 de IMS; necesita la línea base más larga |
| `rms` | nivel de vibración | Ottawa-II: igual que el mejor (AUROC 1,00); IMS: el único que avisa en 4 de 4 | IMS: algo más de falsas alarmas (0,29 por 100 h [0,08; 0,75]) |
| `mahalanobis` | 6 features (Mahalanobis S1) | Ottawa-I: mayor AUROC (0,99 [0,98; 1,00]) | Ottawa-II: detecta 'fallo' en 7 de 15 |
| `env_sk` | energía de la envolvente en la banda de máxima curtosis espectral | Paderborn-A: el mejor (AUROC 0,94 [0,80; 1,00], FPR 0) | Ottawa (AUROC 0,65–0,76) e IMS (avisa en 2 de 4, tarde) |

Ninguno ganó en todos los bancos. Lo que aporta Rotorscope es calibrar cualquiera de ellos frente a la historia sana
de la máquina, avisar cuando se usa fuera de su validez y abstenerse en la identificación.

## Drones: datos buscados

Los drones quedaron en **solo auditoría** (Paso 8, `DATA_DRONES.md`): ninguno de los conjuntos públicos revisados
(UAV-FD, PADRE, DronePropB) basta para evaluar alarmas calibradas. Para retomarlo hacen falta datos con:
- **≥ 10 vuelos sanos por vehículo** (y por condición), para que la regla de validez de falsas alarmas pueda cumplirse;
- **velocidad medida de cada motor**, para trabajar en órdenes de giro;
- **muestreo ≥ 1 kHz** en la vibración (IMU o acelerómetro), para ver más que el 1× del rotor.

Los cargadores ya existen (`src/rotorscope/io/drones/`, estructura común `DroneRecording`) y `PROTOCOL_DRONES.md` fija
cómo se evaluaría (unidad = vuelo, sin mezclar segmentos de un vuelo entre particiones).

## Licencias de los datos

El código es MIT. Los datos NO se redistribuyen: cada uno se descarga de su fuente oficial (`DATA.md` §4).

- **Ottawa UORED-VAFCLS: CC BY 4.0** — uso comercial permitido con atribución.
- **Paderborn KAt DataCenter: CC BY-NC 4.0** — solo uso no comercial; los resultados de Paderborn no pueden apoyar un
  uso comercial sin permiso de sus autores.
- CWRU (solo desarrollo): sin licencia explícita; consultar a su fuente antes de un uso comercial.

Licencia del código: MIT.
