# Benchmark

Resumen visual y el benchmark completo. **Todas las cifras se generan desde `results/`** con
`scripts/make_benchmark.py`; ninguna se escribe a mano. La ficha resumida está en
[Ficha del benchmark](benchmark_card.md).

![¿Cuántos datos sanos necesita una máquina nueva?](assets/figures/s9_healthy_data.png)

*Paso 9: falsas alarmas reales en máquinas sanas frente a los datos sanos usados para aprender, por banco. La línea
marca lo prometido (α = 5 %).*

![¿Funciona la calibración en la misma máquina y entre máquinas? Paderborn](assets/candidates/s4_validity_ABC.png)

*Paso 4 (Paderborn): la calibración vale en el mismo rodamiento (C) y falla entre rodamientos o condiciones (A, B).*

![¿Con cuánta antelación avisa? IMS](assets/figures/ims_run_to_failure.png)

*Paso 5 (IMS): parecido a la máquina sana en el tiempo hasta el final del ensayo, 4 rodamientos que fallan.*

![¿Decir «no lo sé» reduce los errores? Ottawa](assets/figures/risk_coverage.png)

*Paso 2 (Ottawa): la regla de Rotorscope frente a contestar siempre.*

---

--8<-- "BENCHMARK.md"
