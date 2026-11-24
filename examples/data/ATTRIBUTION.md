# Atribución de los datos de ejemplo

`ottawa_H_1_0.npy` y `ottawa_I_1_2_2s.npy` son **recortes** del conjunto de datos de la Universidad de Ottawa:

> M. Sehri, P. Dumond, M. Bouchard. *University of Ottawa constant load and speed rolling-element bearing vibration
> and acoustic fault signature datasets*. Data in Brief 49:109327 (2023). doi:10.1016/j.dib.2023.109327.
> Datos: Mendeley Data, UORED-VAFCLS, doi:10.17632/y2px5tg92h. **Licencia CC BY 4.0**
> (https://creativecommons.org/licenses/by/4.0/).

Cambios respecto al original (los exige CC BY 4.0 al redistribuir):
- solo la columna 0 (vibración del acelerómetro); se quitan micrófono, velocidad, carga y temperatura;
- `H_1_0`: los 10 s completos; `I_1_2`: los 2 primeros segundos;
- convertidos de `float64` a `float32` y guardados como `.npy`.

La velocidad (1819 rpm), la carga (400 N), la frecuencia de muestreo (42 kHz) y el SHA-256 de los `.mat` de origen
están en `ottawa_meta.json`. Los recortes se generan con `scripts/make_example_data.py`.

Ningún otro conjunto de datos se incluye en el repositorio: Paderborn (CC BY-NC 4.0), PADRE (sin licencia declarada),
CWRU e IMS se descargan de su fuente oficial (`DATA.md`, `DATA_DRONES.md`).
