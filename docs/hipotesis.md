# Hipótesis estadísticas

La promesa de Rotorscope es concreta: **la proporción de ventanas sanas con alarma no supera α**. Esa promesa solo
vale bajo hipótesis. Aquí están, con lo que pasa cuando fallan.

## Lo que garantiza el p-valor conformal

Si las ventanas sanas de calibración y las ventanas sanas nuevas son **intercambiables** (podrías barajarlas sin
notar la diferencia), entonces P(p ≤ α) ≤ α.

Esta garantía es:

- **marginal**: en promedio sobre muchas ventanas, no para cada una;
- **por ventana**: no por máquina, ni por grabación, ni por hora;
- **condicional a la intercambiabilidad**: si la máquina o sus condiciones cambian, deja de valer.

"No hay violación significativa" en un banco **no prueba** que la garantía se cumpla: solo que no hay evidencia en
contra con esos datos.

## 1. Intercambiabilidad

Es plausible cuando la línea base y la medición son de la **misma máquina, misma condición, mismo sensor y con poco
tiempo de diferencia** (el "modo principal"). En Ottawa (mismo rodamiento) y en Paderborn-C (mismo rodamiento y
condición) no hubo violaciones.

Entre máquinas distintas no hay razón para que se cumpla: en Paderborn, calibrar con otros rodamientos sanos produjo
alarma en el 98 % de las mediciones de rodamientos sanos nuevos ([FAQ](faq.md#sirve-entre-maquinas-distintas)).

## 2. Dependencia temporal

Las ventanas de una grabación no son independientes: se parecen a sus vecinas.

- El p-valor por ventana sigue siendo válido de forma marginal.
- El p-valor de la medición usa la combinación de Rüger (2 × mediana), válida con **cualquier** dependencia entre
  ventanas, a cambio de ser conservadora.
- Los intervalos de confianza se calculan **por unidad independiente** (rodamiento, grabación o vuelo), nunca por
  ventana. Contar ventanas como si fueran independientes daría intervalos falsamente estrechos.
- En seguimiento continuo (IMS), las falsas alarmas por hora tienen además dependencia entre snapshots: el IC de
  Poisson es optimista si los eventos se agrupan.

## 3. Cambio de condiciones

La velocidad, la carga, la temperatura, el montaje del sensor o el desgaste normal cambian la vibración sin que haya
un fallo. Entonces la medición deja de ser intercambiable con la línea base y la garantía no vale.

- La API compara la velocidad y la carga con las de la línea base (± 5 %) y avisa si están fuera.
- En Paderborn, cambiar de condición (p. ej. de 1500 a 900 rpm) hizo que **las 12 combinaciones de condiciones**
  violaran la validez, también al recalibrar en la condición nueva.
- Solución práctica: **una línea base por condición** de operación.

## Cuándo decimos "cumple" (regla de validez vigente, PROTOCOL_v8 y su adenda)

Para afirmar que las falsas alarmas cumplen lo prometido en un banco exigimos, con un IC 95 % por unidad (se aplica
en este orden):

| veredicto | condición |
|---|---|
| **violación** | el límite inferior del IC supera α |
| **potencia insuficiente** | menos de 10 unidades sanas |
| **no cumple (sin significación)** | ≥ 10 unidades y valor puntual > 2α, sin violación significativa |
| **cumple** | valor puntual ≤ 2α, ≥ 10 unidades y límite superior ≤ 2α |
| **compatible con lo prometido** | valor puntual ≤ 2α y ≥ 10 unidades, pero límite superior > 2α |

Si cada unidad aporta una sola decisión, o si el bootstrap sale degenerado ([0; 0]), el IC es exacto
(Clopper-Pearson) sobre unidades. Ejemplo real: 0 falsas alarmas en 15 máquinas parece perfecto, pero el IC llega
al 21,8 %: "compatible con lo prometido", no "cumple".
