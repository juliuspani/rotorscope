# Rotorscope

Motor de código abierto para diagnosticar maquinaria rotativa (rodamientos, ejes) por vibración. Hace tres cosas:

1. **¿Hay alarma?** Compara cada medición con la historia sana de **la misma máquina** y da un *p-valor conformal*:
   cuánto se parece a la máquina sana. Si es menor que α (5 % por defecto), hay alarma. Bajo hipótesis explícitas,
   las falsas alarmas no superan α ([Hipótesis](hipotesis.md)).
2. **¿Qué pieza falla?** Si hay alarma, busca la huella física de cada pieza (pista exterior, pista interior, bola,
   jaula) en el espectro de la envolvente, a su ritmo de giro.
3. **Si no está claro, dice "no lo sé"** (ABSTAIN) y explica por qué. No inventa geometrías ni probabilidades.

!!! warning "Qué está demostrado y qué no"
    Rotorscope se ha validado en **bancos de laboratorio** (nivel 1: mismo banco; nivel 2: bancos distintos — Ottawa,
    Paderborn e IMS). **No se ha validado en equipos industriales reales** (nivel 3). Las puntuaciones no son
    probabilidades de fallo. Ver [Preguntas frecuentes](faq.md) y la [ficha del modelo](model_card.md).

## Empezar

```bash
git clone https://github.com/juliuspani/rotorscope.git
cd rotorscope
uv sync
uv run python examples/01_quickstart/run.py    # Ottawa → informe HTML, con datos incluidos
```

![Grabación de terminal: fit-baseline y diagnose con el recorte de Ottawa](assets/demo/demo.gif)

Con tus datos:

```bash
rotorscope fit-baseline sano_1.csv sano_2.csv sano_3.csv --fs 20000 --rpm 1500 --asset-id bomba-7 -o base-bomba-7
rotorscope diagnose medida.csv -b base-bomba-7 --fs 20000 --rpm 1500 --asset-id bomba-7 \
    --bearing 6205-2RS-SKF -o diag.json --html informe.html --lang es
```

- Entradas: CSV, WAV, MAT y NPY. Una línea base es de **una máquina en una condición** (velocidad y carga).
- Con el detector por defecto hacen falta **al menos 24 s de señal sana**; si no los tienes, la CLI sugiere
  `--detector rms` (evidencia limitada). Ver [Ejemplos](ejemplos.md) y la pregunta
  ["¿Cuántos datos sanos necesito?"](faq.md#cuantos-datos-sanos-necesito).

## Qué encontrarás aquí

| página | para qué |
|---|---|
| [Concepto](concepto.md) | cómo funciona, sin fórmulas |
| [Hipótesis estadísticas](hipotesis.md) | cuándo vale la garantía de falsas alarmas y cuándo no |
| [Cómo leer el resultado](interpretacion.md) | p-valor conformal, alarma, ABSTAIN y avisos del informe |
| [Benchmark](benchmark.md) | todos los resultados, generados desde `results/` |
| [Preguntas frecuentes](faq.md) | respuestas honestas: planta, datos sanos, otras máquinas, tacómetro, drones |
| [Referencia de la API](api.md) | `Baseline`, `diagnose`, `Diagnosis` |
