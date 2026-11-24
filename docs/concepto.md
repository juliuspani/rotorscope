# Concepto

## La idea en una frase

Una máquina sana vibra "a su manera". Rotorscope aprende esa manera con grabaciones sanas de **esa** máquina y, en
cada medición nueva, mide cuánto se aparta de ella. Si se aparta más de lo que se apartan sus propios datos sanos,
da alarma; y solo entonces busca qué pieza deja huella.

## 1. Línea base sana

- Grabaciones sanas de una máquina, en una condición (velocidad y carga), en orden temporal.
- Se cortan en **ventanas de 0,1 s**. La primera mitad de las ventanas **ajusta** los detectores; la segunda mitad
  **calibra**: dice cómo de raras son, en esta máquina, las puntuaciones de ventanas sanas que el detector no vio.
- `fit-baseline` guarda la línea base en dos ficheros (`.npz` con los números y `.json` con la configuración, la
  versión y un hash de los datos).

## 2. Detectores

Cada detector da una **puntuación** por ventana (alta = rara). No es una probabilidad.

| detector | qué mira |
|---|---|
| `rms` | el nivel de vibración |
| `mahalanobis` | 6 rasgos a la vez (nivel, picos, curtosis, armónicos del eje, energía de la envolvente) |
| `env_sk` | la energía de la envolvente en la banda donde los golpes resaltan más (curtosis espectral) |
| `combo` (por defecto) | los tres anteriores, combinados con Bonferroni |

Ninguno ganó en todos los bancos ([Benchmark](benchmark.md)).

## 3. De la puntuación al p-valor conformal

Para una ventana nueva, el **p-valor conformal** es, en esencia, la fracción de ventanas sanas de calibración que
puntuaron igual o más alto. Si la ventana nueva puntúa más alto que casi todas las sanas, el p-valor es pequeño.

Una medición tiene K ventanas. Su p-valor es **2 × la mediana de los p-valores de sus ventanas** (combinación de
Rüger, válida aunque las ventanas dependan entre sí). **Alarma si p < α.**

Consecuencia práctica: el p-valor más pequeño posible depende de cuántas ventanas de calibración hay. Con el
combinado (3 detectores) y α = 5 % hacen falta **120 ventanas de calibración (24 s sanos)** para que la alarma sea
siquiera posible; con un detector solo, 40 (8 s). Si no llegan, `diagnose` se niega y lo explica.

![¿Cumple lo prometido en máquinas sanas? Ottawa, mismo rodamiento](assets/figures/validity_fpr_vs_alpha.png)

*Ottawa (15 rodamientos, mismo rodamiento): falsas alarmas reales en máquinas sanas frente al máximo prometido. Por
debajo de la línea "Real = prometido", la promesa se cumple.*

## 4. ¿Qué pieza falla?

Solo si hay alarma:

1. Se estima la velocidad del eje cerca de la que das (`--rpm`; o `--rpm-nominal`, experimental).
2. Con la geometría del rodamiento (`--bearing`, con fuente citada) se calculan las frecuencias a las que golpearía
   cada pieza: pista exterior (BPFO), pista interior (BPFI), bola (BSF) y jaula (FTF).
3. En el espectro de la envolvente se mide la altura de los picos en 1×, 2× y 3× de cada frecuencia sobre el ruido
   de alrededor (score de evidencia, z).
4. Se nombra una pieza solo si su evidencia es fuerte **y** clara frente a la segunda. Si no, **ABSTAIN** con el
   motivo ([Cómo leer el resultado](interpretacion.md#abstain-no-lo-se)).

![¿Qué pieza falla? Espectro de la envolvente, CWRU OR021](assets/figures/envelope_bpfo.png)

*CWRU OR021 (datos de desarrollo, geometría verificada): los picos caen sobre las líneas de la pista exterior
(BPFO 1–3×).*

## 5. Validez y avisos

`diagnose` comprueba si la línea base es de la **misma máquina** (`asset_id`) y la **misma condición** (velocidad y
carga ± 5 %). Si no, avisa: "modo entre máquinas: no validado". Con otra frecuencia de muestreo, se niega.
