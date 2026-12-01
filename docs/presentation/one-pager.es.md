# Rotorscope — diagnóstico por vibración que conoce sus límites

**Open source (MIT) · v0.1.0 · herramienta de investigación, validada solo en bancos de laboratorio**

## El problema

Las herramientas de vigilancia por vibración dan puntuaciones y umbrales, pero rara vez dicen cuántas falsas alarmas
esperar en una máquina sana. Los modelos entrenados con otras máquinas suelen fallar en la tuya, y las etiquetas de
avería se dan sin la evidencia que las sostiene, o cuando no la hay.

## La solución

1. **Alarma calibrada.** Cada medición se compara con la historia sana de *la misma máquina* y recibe un p-valor
   conformal. Con sus hipótesis (misma máquina, condición, sensor y montaje), la tasa de falsas alarmas queda
   controlada en promedio: una tasa de error declarada, no una suposición.
2. **Evidencia física.** Solo se nombra una pieza si sus frecuencias de defecto (BPFO, BPFI, BSF, FTF) destacan en el
   espectro de envolvente, con una geometría de rodamiento que tiene una fuente citada.
3. **Abstención explícita.** Si no, dice "no lo sé" y por qué (`shaft_harmonic_overlap`, `weak_evidence`…).

## La evidencia

- **Protocolos pre-registrados**: cada protocolo de evaluación se guardó en git, con su hash en `DECISIONS.md`, antes
  de cargar los datos de test; el código de evaluación se niega a ejecutarse si no.
- **La unidad es la máquina, nunca la ventana**: todos los intervalos de confianza al 95 % son por rodamiento.
- **Reproducible**: el benchmark entero se repitió desde un clon limpio y todas las cifras coincidieron (`REPRO.md`).

## Resultados (de `BENCHMARK.md`)

| pregunta | resultado |
|---|---|
| Falsas alarmas, mismo rodamiento (Ottawa, 15 rodamientos) | 2,7 % [0,0; 29,2] por ventana con α = 5 %: compatible con lo prometido |
| Falsas alarmas, máquina nueva con 8 s sanos (Ottawa, 15) | 0/15, IC [0,0; 21,8] %: compatible con lo prometido |
| Detección, mismo rodamiento (Ottawa) | el estado "fallo" en 15/15 rodamientos |
| Aviso antes del fallo (IMS, ensayos hasta el fallo) | 3 de 4 rodamientos que fallan; 79,0 h y 74,7 h antes del final en los dos claros |
| Calibrado con *otras* máquinas (Paderborn) | 98,3 % de falsas alarmas, IC desde el 26,4 %: **violación**; no recomendado |
| Nombrar la pieza (Ottawa) | contesta en 0,33 [0,13; 0,53] de las averías y acierta en 0,60 [0,00; 0,91] de esas |

## Los límites

- Validado en bancos de laboratorio (nivel 1) y, solo en parte, en bancos distintos (nivel 2). **No está validado en
  equipos industriales.** No apto para decisiones de seguridad ni otras decisiones críticas sin supervisión humana.
- Con 6–15 máquinas sanas por banco público no se puede certificar el "cumple" (harían falta unas 40): el mejor
  veredicto es "compatible con lo prometido".
- Necesita datos sanos de la misma máquina (24 s para el detector por defecto, 8 s para uno solo).

## Hoja de ruta

v0.2: un banco con ≥ 10 máquinas sanas y grabaciones largas; velocidad del eje a partir de la corriente del motor.
Después, pilotos industriales (nivel 3), drones (se buscan datos) y otros dominios.

## Contacto

GitHub: [juliuspani/rotorscope](https://github.com/juliuspani/rotorscope) · se agradecen issues y aportaciones de
datos.
