# Post de LinkedIn (español)

Imagen: `docs/assets/figures/hoja-ensayo-es.png` (la lámina del README). Texto alternativo: "Lámina con cuatro vistas
de Rotorscope: el informe HTML, un aviso antes del fallo, un espectro de envolvente y falsas alarmas prometidas frente
a reales."

---

He publicado Rotorscope v0.1.0, una herramienta open source para diagnosticar rodamientos a partir de la vibración.

Hace tres cosas: da una alarma calibrada con la historia sana de la propia máquina, solo nombra una pieza cuando hay
evidencia física, y si no, dice "no lo sé" y por qué.

Cada protocolo de evaluación se guardó antes de cargar los datos de test. Los resultados son modestos y se cuentan
así: en 15 rodamientos de laboratorio, las falsas alarmas son "compatibles con lo prometido" (2,7 % por ventana, IC
95 % hasta el 29,2 %), pero con los bancos públicos actuales no se puede certificar el "cumple". Calibrar con otras
máquinas falla.

Una lección: una simulación mostró que nuestros primeros intervalos de confianza acertaban solo en el 27,6 % de los
casos con 3 máquinas. Los sustituimos.

Solo bancos de laboratorio, sin validar en la industria. Se agradecen comentarios y datos:
github.com/juliuspani/rotorscope
