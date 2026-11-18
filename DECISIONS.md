# DECISIONS — Rotorscope

Registro de decisiones con fecha y motivo. Los hashes de los protocolos congelados se anotan aquí.

## Hashes de protocolos congelados

| Fecha | Protocolo | Commit | Notas |
|---|---|---|---|

## Decisiones

### 2026-11-18 · S1
- **PROTOCOL v1 (S1)** guardado en el commit `62db617051ea67c112c996ca2c8880a8f307e4ef` (blob de PROTOCOL.md
  `44b6d61375028ddf621aa010f030211135d2fb50`), antes de cualquier evaluación en Ottawa.
- **Ventanas de 0,1 s en lugar de 1 s.** Con 1 s, la calibración del escenario I tiene 2 ventanas y p_min = 1/3, así
  que ninguna alarma es posible para α ≤ 0,10. Con 0,1 s, p_min = 1/21. Se deduce de la aritmética, sin mirar datos.
  **Pendiente de que Julián lo valide.**
- **Tramo de test 7–10 s también en las grabaciones de fallo**, para que la alarma de grabación (≥ 3 de 30 ventanas)
  sea simétrica entre sanos y fallos.
- **Escenario II, línea base y calibración separadas por rodamiento** (alternando por número), no por tiempo: la
  calibración debe contener rodamientos que la línea base no ha visto.
- **Grupos del escenario II por condición de carga documentada** ({11–15} a 0 N, resto a 400 N), porque la asignación
  rodamiento↔modelo (6203ZZ / FAFNIR) no está verificada (regla 6).
- **AUROC por rodamiento y promediado**: en el escenario I cada rodamiento tiene su propia línea base, y sus scores no
  son comparables entre rodamientos.
- **CWRU "normal" a 48 kHz** (hallazgo A1 de DATA.md) → se remuestrea a 12 kHz; 97.mat (5 s) se excluye del dev.
- **Una violación en II impide el GO** (interpretación literal: el plan pone "validez en I pero violación en II" en
  REVISAR).

### 2026-11-18 · Decisiones de Julián sobre S1 (antes de evaluar en Ottawa)
- **(1a) Ventanas de 0,1 s aceptadas** para la detección. En el escenario I, α = 0,01 se reporta como "no alcanzable
  (p mínimo 1/21)" y no cuenta ni como cumplido ni como violado. Solo cambia cómo se presenta en el informe
  (`bench/final.py`); PROTOCOL.md ya lo establecía. El Paso 2 necesitará ventanas ≥ 1 s para el espectro de envolvente.
- **(1b) Agrupación por carga aceptada** como agrupación principal del escenario II.
- **(1c) Licencia del dataset de Ottawa: CC BY 4.0**, según la página de Mendeley vista por Julián. Desde la máquina de
  la sesión, Mendeley seguía dando HTTP 500, así que Claude no pudo verlo directamente.

### 2026-11-18 · Auditoría de los ficheros de Ottawa (antes de evaluar)
- **Adaptación del lector, no del protocolo**: en el formato real, la velocidad es un escalar en la fila 0 de la
  columna 3, y la mediana de la columna sería 0. El cargador lee la fila 0, que es "la velocidad registrada en el
  fichero" que pretendía PROTOCOL.md. Sin este cambio se usarían siempre las 1750 rpm nominales. PROTOCOL.md permite
  adaptar el lector al formato real si no cambia ningún parámetro.
- Nombres con guion bajo (`H_1_0.mat`): el patrón del cargador acepta "-" y "_".
- **Sin PROTOCOL_v2**: los metadatos no permiten asignar 6203ZZ/FAFNIR a cada rodamiento.
- **Grupos del escenario II**: se mantienen los de PROTOCOL v1, aunque la auditoría muestra que H_11_0…H_15_0 son a
  400 N (solo sus fallos de bola son a 0 N). No se cambia el protocolo. Se anota como confusión de carga en los
  rodamientos de bola y queda **para revisión de Julián**.
