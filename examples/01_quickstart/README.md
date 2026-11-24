# 01 · Quickstart: de un fichero de Ottawa a un informe

```bash
uv run python examples/01_quickstart/run.py          # salidas en examples/01_quickstart/out/
```

Usa un recorte del rodamiento 1 de Ottawa (CC BY 4.0, ver [`../data/ATTRIBUTION.md`](../data/ATTRIBUTION.md)): 10 s
sanos para la línea base y 2 s del mismo rodamiento con fallo en la pista interior. Hace tres cosas, cada una con la
CLI `rotorscope`:

1. **`fit-baseline`** con los 10 s sanos. Salen 100 ventanas de 0,1 s: la mitad ajusta y la otra mitad (50) calibra.
   El detector por defecto (`combo`, tres detectores combinados) necesita 120 ventanas de calibración (24 s sanos)
   para poder dar alarma con α = 5 %, así que la CLI avisa y **sugiere** `--detector rms`.
2. **`diagnose`** con el detector por defecto: **se niega** (código 2) y explica el mínimo. Rotorscope nunca cambia de
   detector por su cuenta.
3. **`diagnose --detector rms --html informe.html --lang es`**: alarma (p-valor conformal ≈ 3,9 %) y estado "no lo
   sé" (ABSTAIN). Con las geometrías de Ottawa casi todas las frecuencias de defecto coinciden con armónicos del eje
   (`shaft_harmonic_overlap`) y ninguna pieza deja una huella fuerte (`weak_evidence`). El informe muestra el
   detector usado y el aviso de **detector reducido**: con un solo detector bastaron 8 s sanos en Ottawa, pero es un
   solo banco y 0 falsas alarmas en 15 máquinas no descartan hasta un 22 % (BENCHMARK §S9).

Cómo leerlo:
- El p-valor **no es una probabilidad de fallo**: dice cuánto se parece la medición a la máquina sana, y solo está
  calibrado si la línea base es de la misma máquina y la misma condición (aquí lo es: `validity: verified`).
- "No lo sé" es la respuesta esperada en Ottawa: es mejor abstenerse que nombrar una pieza sin evidencia.

Versión en inglés, con más detalle sobre la velocidad de giro: [`../quickstart.md`](../quickstart.md).
