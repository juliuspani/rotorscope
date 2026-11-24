# Rotorscope · Diagnóstico de la velocidad registrada en Ottawa (DESCRIPTIVO)

Adenda POST-HOC de PROTOCOL_v6 (c), commit `9f93382741161d7d7770502a1052e124cc7fcc12`. Ningún veredicto anterior cambia. Espectro de Welch (segmentos de 4 s, bin 0,0625 Hz). Prominencia de k·f (k = 1, 2, 3) = pico en ±0,3 Hz frente a la mediana del fondo en ±5 Hz (sin ±1 Hz). Soporte = ≥ 2 de 3 armónicos con ≥ 6 dB.
f_est coincide con `results/s7/speed_rows.parquet` (máxima diferencia 0.00e+00 Hz).

## Clasificación por fichero

- referencia dudosa: 18 de 60
- registrada con soporte: 17 de 60
- coinciden: 16 de 60
- indeterminado: 9 de 60

| fichero | rpm registrada | rpm estimada | prom. registrada 1×/2×/3× (dB) | prom. estimada 1×/2×/3× (dB) | clase |
|---|---|---|---|---|---|
| H_1_0.mat | 1819 | 1782,0 | 32,2/0,2/14,1 | 46,1/30,8/6,4 | registrada con soporte |
| I_1_1.mat | 1819 | 1774,1 | 15,6/17,8/19,4 | 47,2/47,0/44,5 | registrada con soporte |
| I_1_2.mat | 1819 | 1786,6 | 19,4/27,6/1,8 | 33,2/22,9/13,8 | registrada con soporte |
| H_2_0.mat | 1800 | 1785,4 | 41,2/31,6/25,9 | 41,2/35,8/2,9 | coinciden |
| I_2_1.mat | 1800 | 1777,6 | 42,2/9,5/15,8 | 43,5/37,8/41,0 | registrada con soporte |
| I_2_2.mat | 1790 | 1767,3 | 49,8/18,5/2,5 | 51,6/49,9/45,8 | registrada con soporte |
| H_3_0.mat | 1790 | 1785,0 | 45,9/21,9/2,7 | 45,9/19,0/3,0 | coinciden |
| I_3_1.mat | 1790 | 1768,9 | 47,1/25,5/1,7 | 48,6/46,3/33,7 | registrada con soporte |
| I_3_2.mat | 1790 | 1769,4 | 47,2/27,4/5,0 | 47,6/44,9/41,3 | registrada con soporte |
| H_4_0.mat | 1789 | 1783,9 | 46,5/35,7/26,0 | 46,4/35,7/25,4 | coinciden |
| I_4_1.mat | 1789 | 1767,9 | 46,7/17,4/-0,3 | 47,7/43,5/40,4 | registrada con soporte |
| I_4_2.mat | 1792 | 1776,6 | 46,6/46,1/13,9 | 47,0/50,6/44,7 | coinciden |
| H_5_0.mat | 1799 | 1783,8 | 43,0/20,3/22,8 | 43,2/14,4/15,3 | coinciden |
| I_5_1.mat | 1799 | 1780,6 | 45,5/20,8/28,3 | 45,8/30,4/30,6 | registrada con soporte |
| I_5_2.mat | 1795 | 1775,1 | 44,1/10,9/9,1 | 44,3/26,8/42,7 | registrada con soporte |
| H_6_0.mat | 1818 | 1784,6 | 35,2/0,6/27,9 | 41,3/25,9/14,3 | registrada con soporte |
| O_6_1.mat | 1818 | 1784,1 | 26,0/-1,5/4,8 | 33,0/23,1/0,9 | referencia dudosa |
| O_6_2.mat | 1818 | 1783,9 | 25,6/1,3/6,1 | 32,3/23,3/-3,8 | registrada con soporte |
| H_7_0.mat | 1880 | 1781,4 | 4,8/-1,7/-0,5 | 39,4/31,3/31,6 | referencia dudosa |
| O_7_1.mat | 1880 | 1788,2 | 4,7/0,3/-1,7 | 18,4/16,6/23,0 | referencia dudosa |
| O_7_2.mat | 2190 | 1782,7 | 1,7/2,4/-3,3 | 18,7/18,2/25,8 | referencia dudosa |
| H_8_0.mat | 1948 | 1787,7 | 3,0/1,4/15,8 | 37,6/35,8/32,2 | referencia dudosa |
| O_8_1.mat | 1948 | 1785,5 | 1,7/2,5/9,5 | 33,2/19,1/23,9 | referencia dudosa |
| O_8_2.mat | 1945 | 1785,5 | 5,0/-2,7/4,2 | 41,5/31,5/30,1 | referencia dudosa |
| H_9_0.mat | 1800 | 1783,0 | 37,3/27,7/42,7 | 37,3/35,9/32,2 | coinciden |
| O_9_1.mat | 1800 | 1785,5 | 28,4/16,0/16,0 | 28,1/22,6/6,0 | coinciden |
| O_9_2.mat | 1800 | 1784,2 | 30,2/18,9/18,2 | 30,1/23,9/1,7 | coinciden |
| H_10_0.mat | 1796 | 1783,8 | 37,5/27,8/26,6 | 37,6/28,1/22,8 | coinciden |
| O_10_1.mat | 1796 | 1784,6 | 30,4/18,6/14,2 | 30,4/18,9/11,5 | coinciden |
| O_10_2.mat | 1796 | 1785,0 | 27,8/17,6/13,2 | 27,8/18,1/8,4 | coinciden |
| H_11_0.mat | 1709 | 1784,0 | 0,8/15,9/3,7 | 42,2/33,7/2,4 | referencia dudosa |
| B_11_1.mat | 1709 | 1782,1 | 2,4/8,4/8,0 | 33,3/24,4/-1,6 | registrada con soporte |
| B_11_2.mat | 1709 | 1781,5 | -0,8/7,5/2,5 | 32,0/23,6/6,4 | referencia dudosa |
| H_12_0.mat | 1720 | 1783,3 | -1,0/9,9/-0,7 | 40,6/25,8/16,9 | referencia dudosa |
| B_12_1.mat | 1720 | 1785,3 | 4,3/6,9/-2,2 | 40,1/28,9/13,5 | referencia dudosa |
| B_12_2.mat | 1720 | 1785,9 | 1,9/0,5/2,4 | 28,3/19,4/6,6 | referencia dudosa |
| H_13_0.mat | 1725 | 1782,2 | 1,7/8,1/14,9 | 38,6/30,6/19,6 | registrada con soporte |
| B_13_1.mat | 1725 | 1784,7 | -0,9/1,9/5,2 | 32,0/25,2/15,8 | referencia dudosa |
| B_13_2.mat | 1725 | 1784,6 | 4,0/-2,4/7,0 | 32,1/23,4/14,4 | referencia dudosa |
| H_14_0.mat | 1736 | 1785,1 | 13,6/2,0/13,4 | 46,1/28,4/25,7 | registrada con soporte |
| B_14_1.mat | 1736 | 1783,5 | 4,0/-1,9/8,1 | 32,4/18,9/23,9 | referencia dudosa |
| B_14_2.mat | 1736 | 1787,7 | 2,5/-1,4/3,8 | 27,3/13,4/19,4 | referencia dudosa |
| H_15_0.mat | 1720 | 1782,4 | 7,8/9,9/0,1 | 44,1/32,4/28,1 | registrada con soporte |
| B_15_1.mat | 1720 | 1782,7 | 5,8/4,1/-0,1 | 37,5/25,1/27,2 | referencia dudosa |
| B_15_2.mat | 1722 | 1783,0 | 1,9/1,0/0,8 | 31,1/20,0/20,4 | referencia dudosa |
| H_16_0.mat | 1780 | 1797,6 | 12,5/22,6/2,9 | 13,2/18,6/3,1 | coinciden |
| C_16_1.mat | 1780 | 1665,0 | 1,5/22,9/3,1 | 1,8/2,8/1,1 | indeterminado |
| C_16_2.mat | 1700 | 1792,0 | 2,1/4,5/-0,0 | 2,5/1,5/1,5 | indeterminado |
| H_17_0.mat | 1800 | 1819,6 | 3,7/27,6/-1,9 | 4,0/31,9/-0,1 | indeterminado |
| C_17_1.mat | 1800 | 1720,8 | 3,0/4,6/2,4 | 2,1/-0,6/3,6 | indeterminado |
| C_17_2.mat | 1730 | 1817,5 | 2,9/12,7/-1,0 | 2,2/3,1/4,2 | indeterminado |
| H_18_0.mat | 1780 | 1834,4 | -2,0/29,9/2,6 | 3,4/-0,7/0,6 | indeterminado |
| C_18_1.mat | 1780 | 1837,5 | 3,2/8,0/0,2 | 4,7/-4,3/-2,4 | indeterminado |
| C_18_2.mat | 1780 | 1665,0 | -0,0/0,9/2,2 | 4,3/2,4/9,3 | indeterminado |
| H_19_0.mat | 1785 | 1808,6 | 10,6/37,2/-0,7 | 10,8/44,2/7,6 | registrada con soporte |
| C_19_1.mat | 1785 | 1837,5 | -2,1/9,8/-1,4 | 2,2/1,4/1,9 | indeterminado |
| C_19_2.mat | 1785 | 1797,0 | 19,8/34,0/0,3 | 20,0/35,8/12,1 | coinciden |
| H_20_0.mat | 1778 | 1783,7 | 40,5/32,6/14,8 | 40,5/32,6/15,2 | coinciden |
| C_20_1.mat | 1778 | 1782,6 | 28,2/29,3/2,5 | 28,2/29,3/2,7 | coinciden |
| C_20_2.mat | 1767 | 1768,4 | 48,3/40,1/38,9 | 48,3/40,1/38,9 | coinciden |

## ¿Motor de inducción de 4 polos a 60 Hz o artefacto de la red?

- rpm estimada: 1665,0–1837,5 (deslizamiento respecto a 1800 rpm: -2,08 %–7,50 %). Compatibles con 4 polos a 60 Hz (0 < s ≤ 5 %): 52 de 60.
- rpm registrada > 1800 (imposible para ese motor conectado directamente a la red; posible con variador): 12 de 60 ficheros.
- |f_est − 30,000 Hz|: 0,040–2,250 Hz; 2·f_est separable de 60 Hz (≥ 0,25 Hz) en 58 de 60.
- Prominencia en 60 Hz: mediana 16,8 dB; en 120 Hz: 44,9 dB.
