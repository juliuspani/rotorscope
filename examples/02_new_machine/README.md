# 02 · Una máquina nueva con tus propios datos (CSV)

```bash
uv run python examples/02_new_machine/run.py         # salidas en examples/02_new_machine/out/
```

El script crea con semilla fija la vibración de una "bomba" (`bomba-7`, 1500 rpm, 20 kHz): tres ficheros sanos de
10 s, una medición sana y una con fallo en la pista exterior. Son **sintéticos**: sirven para ver el flujo, no para
medir lo bien que funciona Rotorscope (eso está en [BENCHMARK.md](../../BENCHMARK.md)).

## Con tus datos

- Un CSV por grabación, **una columna** con la vibración (cabecera opcional) o varias (elige con `--channel N`).
  `--fs` es obligatorio en CSV, NPY y MAT; WAV la trae.
- Los ficheros sanos van **en orden temporal**: la primera mitad de las ventanas ajusta los detectores y la segunda
  los calibra.
- **Misma máquina, misma condición**: el mismo `--asset-id`, la velocidad (`--rpm`) y, si la sabes, la carga
  (`--load`). Si mides en otra máquina o a otra velocidad, la alarma deja de estar calibrada y el informe lo avisa.
- `--bearing`: un modelo del catálogo (`rotorscope bearings`) o un JSON con `n_balls`, `d_ball`, `d_pitch` y `source`.
  Sin fuente la geometría queda `verified=false` y la identificación se abstiene.

## ¿Cuántos datos sanos hacen falta? (Paso 9, `results/s9/report.md`)

| detector | mínimo para **poder** dar alarma (α = 5 %) | qué se sabe de sus falsas alarmas |
|---|---|---|
| `combo` (por defecto: RMS + Mahalanobis + envolvente) | 120 ventanas de calibración = **24 s** sanos | Ottawa (10 s por máquina): no alcanzable. IMS (8 máquinas): 7,0 % [0,0; 21,1] con 4 h y 0,6 % [0,0; 1,8] con 16 h, sin potencia para afirmarlo. Paderborn (6): 0–4 % con 24–56 s, sin potencia |
| un detector solo (`rms`, `env_sk`, `mahalanobis`) | 40 ventanas = **8 s** sanos | Ottawa (15 máquinas): 0 falsas alarmas de 15 con 8 s → con la regla v8, **"compatible con lo prometido"**: el IC exacto llega al 21,8 %. IMS con RMS y 1 h: 50 % (violación, 2 máquinas) |

Lectura honesta:
- Los 24 s y los 8 s son **mínimos aritméticos** para que la alarma sea posible, no garantías de que vaya bien.
- Con más datos sanos (en IMS, horas) las falsas alarmas bajan; ningún banco tiene ≥ 10 máquinas con grabaciones
  largas, así que el "arranque en frío" no está medido de verdad (ROADMAP v0.2).

## ¿Cuándo usar `--detector rms`?

Solo si **no puedes** reunir 24 s sanos de la máquina en la misma condición. Rotorscope no cambia de detector por su
cuenta: si la línea base no llega al combinado, `fit-baseline` y `diagnose` lo dicen y sugieren
`--detector rms (evidencia limitada: ver BENCHMARK §S9)`. Con `--detector rms` el informe muestra el aviso de
**detector reducido**. En cuanto tengas ≥ 24 s sanos, vuelve a crear la línea base y usa el combinado.

El script recorre los dos caminos:
- **A, 10 s sanos**: `fit-baseline` sugiere RMS; `diagnose` con el combinado se niega (código 2); con
  `--detector rms` da alarma en la medición con fallo, con el aviso.
- **B, 30 s sanos** (los tres ficheros): el combinado ya puede alarmar; la medición sana no da alarma y la de fallo sí
  (pista exterior).
