# DATA_V02 — candidatos de datos para la v0.2 (búsqueda del 2026-12-10)

**Objetivo.** Poder llegar al veredicto "cumple" necesita unas 40 unidades sanas **distintas**, con un mínimo de 10.
Además, cada unidad debe tener señal sana larga, velocidad fija y conocida, geometría del rodamiento documentada,
fs ≥ 10 kHz y una licencia que permita investigar. Ya se usan CWRU, Ottawa (UORED-VAFCLS), Paderborn KAt e IMS.

**Conclusión.** Ningún conjunto público cumple todo a la vez.
- Los únicos con ≥ 10 unidades distintas son **ensayos acelerados hasta el fallo**. En ellos, "sano" es el primer
  tramo de vida, y su final lo decide el analista: no viene con los datos.
- Los conjuntos con señal sana continua y larga tienen 1–8 unidades, a menudo de una sola máquina.
- Los conjuntos con muchas máquinas son SCADA o sonido, no vibración.

Búsqueda bibliográfica, **sin descargar ni comprobar ningún dato**. Todo lo que dice "por confirmar" hay que
verificarlo en la fuente antes de escribir un protocolo.

| conjunto | unidades sanas distintas | señal sana por unidad | fs | velocidad fija | geometría | licencia | veredicto |
|---|---|---|---|---|---|---|---|
| **XJTU-SY** (Wang et al., IEEE T-Rel 2020) | 15 rodamientos hasta el fallo (5 por cada una de 3 condiciones) | 1,28 s por minuto, en la primera parte de la vida (de decenas a miles de instantáneas) | 25,6 kHz | sí | sí (web oficial; por confirmar) | sin licencia escrita; piden citar | **sirve en parte**: el mejor candidato |
| **FEMTO / PRONOSTIA** (IEEE PHM 2012) | 17 rodamientos (3 condiciones desequilibradas) | ráfagas de 0,1 s cada 10 s | 25,6 kHz | sí | parcial (por confirmar) | sin licencia explícita | **sirve en parte**: 0,1 s limita la envolvente |
| **Paderborn LDM 2024** (Zenodo 10805042) | 17 ensayos (por confirmar 1 rodamiento por ensayo) | por confirmar | por confirmar | **no** (velocidad y carga variables) | probable | CC BY 4.0 | por verificar: solo serviría con tramos a velocidad constante |
| **SCA, fábrica de pulpa** (Mendeley tdn96mkkpt) | 11 casos industriales (por confirmar si son unidades distintas) | ~4 meses, ≥ 1 medida al día | por confirmar | variable, registrada | tipo y frecuencias de defecto | CC BY 4.0 | sirve en parte: industrial real (nivel 3) |
| Ferrara 2024 | 6 | 5 s cada 5 min | 25,6 kHz | sí | parcial | no indicada | complemento |
| Luleå, aerogeneradores | ~5 de referencia | 1,28 s cada ~12 h, 46 meses | 12,8 kHz | variable, registrada | no | abierta | complemento industrial |
| KAIST, HUST, Ottawa UOEMD, MAFAULDA, MFPT, SEU, JNU, DIRG, UNSW | 1–5 | 5–120 s | 12,8–97 kHz | varía | varía | varía | no sirve (pocas unidades) |
| CARE to Compare, MIMII / DCASE | muchas | SCADA cada 10 min o sonido a 16 kHz | — | — | no | CC BY(-SA/-NC-SA) | no sirve (no es vibración) |

**Decisión de Julián (2026-12-14, DECISIONS.md):** la v0.2 queda aplazada hasta después de sergeant y de los
exámenes de enero. Si se retoma, se empieza solo con XJTU-SY, y FEMTO y Ferrara se valoran después.

**Propuesta para la v0.2** (decide Julián; nada de esto está evaluado):
1. **XJTU-SY**: el primer tramo de cada rodamiento sirve de línea base y el siguiente tramo sano, de test. Antes de
   mirar el test hay que fijar en PROTOCOL_vN una regla objetiva de "fin de lo sano", por ejemplo un instante de
   inicio de degradación declarado o RMS < k·base.
   Riesgos:
   - el rodaje y la deriva pueden romper la intercambiabilidad;
   - la carga es acelerada, no industrial;
   - solo hay 5 unidades por condición.
2. **XJTU-SY + FEMTO (+ Ferrara)**: unas 38 unidades de 3 bancos. Es lo más cerca de 40 que hay. FEMTO iría como
   escenario aparte, porque sus ventanas son de 0,1 s.
3. **Comprobar Paderborn LDM 2024 y SCA** leyendo su documentación, antes de descartarlos o adoptarlos.

**Pendiente de verificar en la fuente:**
- las licencias de XJTU-SY y FEMTO, pidiendo permiso por escrito si se redistribuye algo;
- la geometría exacta de XJTU-SY y FEMTO;
- los perfiles de LDM 2024;
- si los casos de SCA son máquinas distintas.

**Fuentes:**
- XJTU-SY: <https://biaowang.tech/xjtu-sy-bearing-datasets/>
- <https://arxiv.org/html/2405.01614v2>
- Paderborn LDM 2024: <https://zenodo.org/records/10805042>
- SCA: <https://data.mendeley.com/datasets/tdn96mkkpt/2>
- Luleå: <https://researchdata.se/catalogue/dataset/2024-248/1>
- Lista general: <https://github.com/VictorBauler/awesome-bearing-dataset>
