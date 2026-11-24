# Cómo leer el resultado

`rotorscope diagnose` escribe un JSON y, con `--html`, un informe autocontenido (en inglés o, con `--lang es`, en
español).

![Informe HTML de ejemplo (Ottawa, rodamiento 1)](assets/candidates/report_es.png)

## El p-valor conformal

En los informes y figuras se llama **"Parecido a la máquina sana (p-valor conformal)"**.

- **Qué es**: la fracción (ajustada) del comportamiento sano de esta máquina que es al menos tan raro como la
  medición. p alto = se parece a la máquina sana; p bajo = se aparta.
- **Qué no es**: no es la probabilidad de que la máquina falle, ni la de que esté sana.
- **Alarma** si p < α. Con α = 5 %, en una máquina sana y en las condiciones de la línea base, como mucho ~5 % de las
  ventanas darían alarma (garantía marginal, ver [Hipótesis](hipotesis.md)).
- **p mínimo**: con pocas ventanas de calibración el p-valor no puede bajar mucho. Por eso `diagnose` exige un
  mínimo (combinado: 120 ventanas; detector solo: 40) y avisa con `low_calibration` si va justo.

El gráfico "¿Hay alarma?" muestra un punto por ventana; **por debajo de la línea roja = alarma**.

## Estado

| estado | significa |
|---|---|
| `healthy` | sin alarma |
| `fault` | alarma y una pieza identificada con evidencia fuerte y clara |
| `unknown` | alarma, pero **ABSTAIN**: no se puede decir qué pieza |

## ABSTAIN ("no lo sé")

Abstenerse es una respuesta legítima: es mejor que nombrar una pieza sin evidencia. Motivos posibles:

| código | qué significa |
|---|---|
| `no_alarm` | no hay alarma: no se busca la pieza |
| `rpm_missing` | no hay velocidad (ni `--rpm` ni `--rpm-nominal`) |
| `rpm_uncertain` | la velocidad es demasiado incierta para separar las frecuencias de las piezas |
| `geometry_unverified` | falta la geometría del rodamiento o no tiene fuente (nunca se inventa) |
| `geometry_ambiguous` | los modelos posibles de rodamiento (varios `--bearing`) no coinciden |
| `fs_insufficient` | la frecuencia de muestreo no basta para ver las frecuencias de las piezas |
| `clipping` | la señal está saturada |
| `shaft_harmonic_overlap` | las frecuencias de las piezas coinciden con armónicos del giro del eje |
| `weak_evidence` | ninguna pieza deja una huella suficientemente fuerte |
| `ambiguous` | dos piezas dejan huellas parecidas |

El informe explica cada motivo en lenguaje sencillo.

## Avisos

| aviso | qué hacer |
|---|---|
| modo entre máquinas (`cross_machine`) | la línea base es de otra máquina o condición: la alarma no está calibrada. Crea una línea base de esta máquina y condición |
| validez no verificable | falta `--asset-id` o la velocidad: no se puede comprobar |
| `single_detector` (detector reducido) | usas un solo detector porque no hay 24 s sanos: evidencia limitada (BENCHMARK §S9) |
| `low_calibration` | pocas ventanas de calibración: la alarma es poco sensible. Alarga la línea base |
| `rpm_nominal_experimental` | velocidad estimada a partir de la nominal: validado solo en CWRU |

## Evidencia de cada pieza

La tabla "Evidencia de cada pieza" da el **score de evidencia (z)**: la altura media de los picos de la pieza sobre
el ruido de su entorno. Tampoco es una probabilidad. Una pieza se nombra si su score es ≥ 25 y supera al segundo
por ≥ 5 (umbrales fijados en desarrollo con CWRU).
