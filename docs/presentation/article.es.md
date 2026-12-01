# Rotorscope: un diagnóstico por vibración que dice cuánto se equivoca

*Rotorscope v0.1.0 es un motor open source (MIT) para diagnosticar maquinaria rotativa a partir de la vibración. Este
artículo explica cómo se construyó y se evaluó, qué funcionó, qué no y qué aprendimos. Todas las cifras salen de
[`BENCHMARK.md`](../../BENCHMARK.md), que se genera desde `results/` con scripts de semilla fija.*

## Por qué otra herramienta de vibraciones

La vigilancia del estado de los rodamientos es un campo maduro, pero tres cosas siguen siendo difíciles de obtener
de la mayoría de herramientas. Primero, una tasa de falsas alarmas declarada: los umbrales se ajustan a mano y nadie
puede decir cada cuánto dará alarma una máquina sana. Segundo, robustez ante una máquina nueva: los modelos
entrenados en un banco suelen fallar en otro, porque la carga, el sensor y el montaje cambian lo que es "normal".
Tercero, honestidad con la etiqueta de avería: una herramienta que siempre nombra una pieza a veces nombrará la
equivocada con total seguridad.

Rotorscope se construyó alrededor de esos tres huecos. No intenta ser el clasificador más preciso; intenta dejar
claro qué sabe y qué no.

## Método

**Una línea base con la historia sana de la propia máquina.** La señal se corta en ventanas de 0,1 s. En cada ventana
se calculan rasgos sencillos (RMS, una distancia de Mahalanobis robusta sobre unas pocas estadísticas de la ventana y
la energía de la envolvente en la banda de mayor curtosis espectral). La mitad de las ventanas sanas ajusta los
detectores; la otra mitad los calibra.

**P-valores conformales.** Cada ventana nueva recibe un p-valor: la proporción de ventanas de calibración que parecen
al menos igual de raras. Si las ventanas sanas de calibración y las nuevas son intercambiables (misma máquina, misma
condición de funcionamiento, mismo sensor y montaje), la probabilidad de un p-valor por debajo de α es como mucho α.
Esa es la garantía de falsas alarmas, y es estrecha a propósito: es marginal (en promedio sobre ventanas y sobre el
conjunto de calibración), no por máquina ni por hora, y no dice nada cuando cambian las condiciones. Varios detectores
se combinan con una regla de tipo Bonferroni, y el p-valor de la medición se construye a partir de sus ventanas.

**Evidencia física y abstención.** Solo después de una alarma intenta Rotorscope nombrar la pieza. Con la velocidad
del eje y una geometría de rodamiento con fuente citada, calcula las frecuencias de defecto (pista exterior, pista
interior, bola, jaula) y mide cuánto destacan sus tres primeros armónicos en el espectro de envolvente. Solo nombra
una pieza si su evidencia es fuerte, claramente mayor que la de la siguiente y todas las geometrías candidatas
coinciden. Si no, la respuesta es "no lo sé", con un motivo: las líneas del defecto coinciden con armónicos del eje,
la evidencia es débil, la velocidad es incierta, la geometría no tiene fuente o la señal está saturada. Nunca se
inventan geometrías ni metadatos.

## Protocolos pre-registrados

La evaluación se organizó en pasos (S1 a S9), cada uno con un protocolo escrito. Cada protocolo se guardó en git antes
de cargar sus datos de test; el hash del commit está en [`DECISIONS.md`](../../DECISIONS.md), y el punto de entrada
de la evaluación (`rotorscope.bench.final`) se niega a ejecutarse si el protocolo tiene cambios sin guardar. Estaba
prohibido cambiar un umbral o una prueba después de ver el resultado: los cambios se convirtieron en versiones nuevas
del protocolo (de PROTOCOL_v2 a PROTOCOL_v9), sin efecto retroactivo. La unidad independiente es el rodamiento, nunca
la ventana, y todos los intervalos de confianza son por unidad.

El desarrollo usó CWRU. Las pruebas usaron tres bancos públicos: Ottawa (20 rodamientos, grabaciones de 10 s en estado
sano, en desarrollo y con fallo), Paderborn (32 rodamientos, 4 condiciones de funcionamiento) e IMS (ensayos hasta el
fallo, 12 rodamientos). Más tarde se repitió el benchmark entero desde un clon limpio y todas las cifras coincidieron
([`REPRO.md`](../../REPRO.md)).

## Resultados

Los resultados principales, con la regla de veredicto vigente:

- **Falsas alarmas en el mismo rodamiento** (Ottawa, 15 rodamientos): 2,7 % [0,0; 29,2] por ventana con α = 5 % y el
  detector de Mahalanobis. Veredicto: *compatible con lo prometido*.
- **Una máquina nueva con pocos datos sanos** (Ottawa, 15): con 8 s de señal sana y un solo detector, 0 falsas alarmas
  en 15 máquinas, IC [0,0; 21,8] %: de nuevo *compatible con lo prometido*. El detector por defecto necesita al
  menos 24 s solo para poder dar alarma.
- **Detección**: en Ottawa se detectó el estado "fallo" en 15/15 rodamientos. En IMS el detector por defecto avisó en
  3 de los 4 rodamientos que fallaron, 79,0 h y 74,7 h antes del final en los dos casos claros.
- **Nombrar la pieza** (Ottawa): Rotorscope contestó en 0,33 [0,13; 0,53] de las averías y acertó en 0,60
  [0,00; 0,91] de esas. Abstenerse redujo la proporción de respuestas equivocadas frente a contestar siempre, a costa
  de contestar menos.

"Compatible con lo prometido" no es una forma educada de decir "funciona". Significa que la tasa de falsas alarmas
observada encaja con α, pero el intervalo no descarta una tasa por encima de 2α. La sección de la cobertura explica
por qué ese es el mejor veredicto posible hoy.

## Lo que no funcionó

**Calibrar con otras máquinas.** Calibrado con otros rodamientos del mismo banco y condición, Paderborn dio falsas
alarmas en el 98,3 % de las mediciones sanas, con un IC que empieza en el 26,4 %: una violación clara. Máquinas que
sobre el papel son iguales no son intercambiables. Por eso Rotorscope necesita una línea base de cada máquina, y la
API avisa cuando la línea base viene de otra máquina o condición.

**La velocidad a partir de la placa.** Estimar la velocidad del eje a partir de un valor nominal (`--rpm-nominal`)
funcionó en CWRU pero falló a menudo en otros bancos: en Ottawa, 44 de 60 grabaciones tuvieron un error mayor del 1 %.
La opción está marcada como experimental.

**Drones.** El plan incluía averías de hélices y motores en drones. Ninguno de los conjuntos públicos revisados tenía
suficientes vuelos sanos por vehículo, velocidad medida de los motores y una frecuencia de muestreo suficiente para
evaluar alarmas calibradas. Los cargadores y el protocolo existen, pero no hay resultado: se buscan datos.

**El 10,5 % de Paderborn.** Usando la API tal cual, con la línea base aprendida de los primeros datos sanos de cada uno
de 6 rodamientos de Paderborn, la tasa de falsas alarmas por ventana llegó al 10,5 % con el detector por defecto y
24 s de datos sanos: el doble de α. Con 6 máquinas, el intervalo [0,0; 63,5] no confirma ni descarta una violación.
Este resultado no estaba en el resumen público hasta que una revisión interna lo señaló. Ahora sí, porque es justo el
fallo que importa en una máquina nueva: los datos sanos posteriores pueden no ser intercambiables con los primeros.

## El hallazgo de la cobertura

La misma revisión interna puso en duda los intervalos de confianza. Hasta entonces, la tasa de falsas alarmas por
unidad se daba con un bootstrap percentil de unidades, con un Clopper-Pearson exacto como recurso si el bootstrap
salía degenerado. Antes de cambiar nada, lo pusimos a prueba con una simulación: datos sintéticos agrupados por
máquina, con una tasa de falsas alarmas conocida, dependencia temporal entre ventanas y distintas dispersiones entre
máquinas, incluido el caso de unas pocas máquinas malas entre muchas buenas. Con 3 máquinas, el intervalo bootstrap
contuvo la tasa real solo en el 27,6 % de las réplicas en el peor escenario, frente al 95 % que promete.

El sustituto, declarado como PROTOCOL_v9 y guardado antes de recalcular nada, es un intervalo de Chernoff–Hoeffding
sobre las tasas por máquina. Solo supone que las máquinas son independientes y que las tasas están entre 0 y 1. En la
simulación contuvo la tasa real en el 100,0 % de las réplicas en todos los escenarios. Es conservador a propósito.

El precio se ve: con los intervalos por unidad de PROTOCOL_v9, ninguna condición de falsas alarmas publicada "cumple"
ya la promesa. Certificarlo haría falta del orden de 40 máquinas sanas, y el banco público más grande usado tiene 15.
Los resultados se recalcularon con los datos por ventana guardados, sin volver a ejecutar la evaluación, y
`BENCHMARK.md` conserva cada veredicto original junto al vigente.

## Lecciones

1. **Pre-registrar es barato y cambia el comportamiento.** Guardar el protocolo antes de cargar los datos de test
   quitó la tentación de ajustar un umbral "solo esta vez". Los hashes del protocolo permiten comprobarlo.
2. **Cuenta máquinas, no ventanas.** Cientos de miles de ventanas de 6 máquinas siguen siendo 6 máquinas. La mayoría de
   los veredictos honestos de este proyecto son "potencia insuficiente".
3. **Comprueba el intervalo, no solo la estimación.** Un intervalo de confianza también es una afirmación, y puede
   estar mal. Una simulación corta con la respuesta conocida es la forma más rápida de saberlo.
4. **"No lo sé" es una función.** Abstenerse con un motivo es más útil para un equipo de mantenimiento que una etiqueta
   equivocada dicha con seguridad.
5. **Publica la métrica secundaria cuando contradice el mensaje principal.** El 10,5 % era una cifra secundaria de un
   protocolo que se juzgaba con otra métrica; esconderla habría sido fácil y un error.
6. **Una revisión interna no es una externa.** La revisión que encontró estos problemas la hicieron agentes de IA con
   un rol asignado, no expertos independientes. Fue útil, pero no sustituye a personas que llevan plantas reales.

## Lo que viene

Rotorscope v0.1.0 es una herramienta de investigación validada en bancos de laboratorio (nivel 1) y solo en parte en
bancos distintos (nivel 2). No está validada en equipos industriales ni pensada para decisiones de seguridad u otras
decisiones críticas sin supervisión humana. Los siguientes pasos son un banco con al menos 10 máquinas sanas y
grabaciones largas, la velocidad del eje a partir de la corriente del motor, y pilotos industriales. Las aportaciones
de datos son la ayuda más valiosa: [github.com/juliuspani/rotorscope](https://github.com/juliuspani/rotorscope).
