# Marca de Rotorscope

Una sola idea: la **marca de referencia del eje** (keyphasor), la chaveta que el sensor ve una vez por vuelta para
medir velocidad y fase. Riqueza en el sistema gráfico (datos reales), no en el logo. Todo se genera con scripts:
`scripts/make_brand.py` (símbolo, wordmark, logo, favicon, este diagrama), `scripts/make_brand_art.py` (banners y
social preview) y `scripts/check_brand.py` (hoja de comprobación `review/final-check.png`).

## Símbolo

Anillo (rotor visto de frente) con acabado de **ranura mecanizada** y una **chaveta ámbar** a la 1 en punto, encajada
en su chavetero:

- lados paralelos y simétricos respecto al eje radial a 30° de las 12; cara exterior a ras del círculo exterior (el
  mismo arco); fondo plano; esquinas vivas en todas partes;
- el chavetero es más ancho y profundo que la chaveta por una holgura igual al hueco de la ranura; la ranura y la
  banda exterior se interrumpen en los lados del chavetero;
- geometría exacta sobre una rejilla de 64 (anillo R = 30, grosor 11; chaveta 9 × 6; banda de la ranura 0,06·D, hueco
  0,013·D, holgura 0,013·D, con D = 60). Trazados planos: sin degradados, sombras ni brillos.

| tamaño del símbolo | fichero | por qué |
|---|---|---|
| ≥ 96 px | `symbol-dark.svg`, `symbol-light.svg` (con ranura) | el trazo más fino mide ≥ 1 px (1,17 px a 96 px; 1,56 px a 128 px) |
| 48–95 px | `symbol-plain-*.svg` (anillo liso, misma chaveta) | a 48 px el hueco de la ranura mediría 0,58 px y se empasta en gris |
| 16–32 px | `symbol-small-*.svg`, `favicon.svg`, `favicon.ico` | rejilla propia de 16, anillo y chaveta más gruesos |

## Wordmark

"rotorscope" en minúsculas, **Space Grotesk** peso 500 (licencia OFL, `fonts/OFL-SpaceGrotesk.txt`), tracking −1,2 %,
kerning revisado a mano, convertido a trazados. Las "o" son anillos construidos (círculos exactos del tamaño real de la
"o" de la fuente). Solo la última "o" lleva la chaveta, con **corrección óptica**: 1,15 × 0,75 veces el asta (no el
chavetero del símbolo escalado), para que con una altura x de 24–32 px se lea tan clara como en el símbolo.

## Logo (lockup) y sus tres reglas

![Reglas del logo: alineación, separación y margen de protección](lockup-rules.svg)

La unidad **k** es el ancho de la chaveta del símbolo.

1. **Alineación óptica**: el agujero del anillo mide lo mismo que la "o" del wordmark (altura x más su desbordamiento) y
   comparte su centro: el anillo apoya en la línea base y llega a la altura x, como una "o" grande.
2. **Separación** entre el borde del símbolo y la primera letra: **2k**.
3. **Margen de protección** alrededor del logo: **2k** como mínimo, sin texto ni imágenes dentro.

Ficheros: `logo-dark.svg` / `logo-light.svg` (símbolo con ranura; para logos con el símbolo ≥ 96 px) y
`logo-plain-dark.svg` / `logo-plain-light.svg` (anillo liso, por debajo).

## Paleta (`src/rotorscope/palette.py`, contraste comprobado en `tests/test_palette.py`)

| uso | oscuro | claro |
|---|---|---|
| fondo base | #111418 | #F6F7F9 |
| superficie | #1B2026 | #FFFFFF |
| líneas | #3A424C | #C9CFD6 |
| texto | #E8EBEF | #111418 |
| texto secundario | #9AA3AD | #5B6470 |
| **ámbar de marca** (símbolo, gráficos) | **#F2A900** | **#BD8200** (3,1:1 sobre #F6F7F9; 3,3:1 sobre blanco) |
| ámbar de líneas finas y texto grande | #F2A900 | #B07800 (3,8:1 sobre blanco: no apto para texto normal, que pide 4,5:1) |
| alarma | #E5484D | #D13438 |
| "no lo sé" (abstención) | #9AA3AD | #5B6470 |

**Regla de color**: el ámbar marca la marca y las frecuencias de fallo; el rojo, solo la alarma; el gris, la
abstención. Nada más lleva color.

## Usos correctos

- El logo sobre grafito (#111418) o sobre el fondo claro (#F6F7F9 o blanco), en la versión de su fondo.
- El símbolo solo (sin wordmark) como avatar, favicon o icono, respetando la tabla de tamaños.
- El ámbar solo en la chaveta, las frecuencias de fallo de las figuras y la "Regla de Rotorscope".

## Usos incorrectos

- Cambiar el color de la chaveta, ponerla en otra posición o quitarla.
- Usar el símbolo con ranura por debajo de 96 px (se empasta): usa la versión lisa.
- Deformar, girar, añadir sombras, degradados, brillos, contornos o efectos "metálicos".
- Componer el wordmark con otra fuente o escribirlo con mayúscula inicial.
- Poner el logo sobre fotografías o fondos con poco contraste, o invadir el margen de protección.
- Usar el ámbar para texto normal sobre fondo claro (no llega a 4,5:1) o para estados (alarma = rojo).
