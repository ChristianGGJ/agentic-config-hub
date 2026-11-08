# W1 owner answers and the questions they answered

Extracted programmatically from the session transcript (HUB-SEC-813 Q1): each short owner answer
next to the question or option lines of the orchestrator message it replied to, verbatim.
Language exception as in audits/README.md (the chat is in Spanish).

## 2026-11-08T21:17:32 - owner: "ok aprobado, procede con W1"

    - **Q-1.** ¿Apruebas el alcance de los 9 items?
    - **Q-2.** ¿Apruebas el nombre "Governed Proportional Development"? Se puede cambiar después sin coste.
    - **Q-3.** ¿Apruebas el presupuesto? Son 9 dispatches (2 de reserva) y unas 560 llamadas, con aviso al 80%. Reemplaza mi estimación de 16 dispatches y 900 llamadas del blueprint, porque agrupé el trabajo por dueño.
    - **Q-4.** La nueva sección es obligatoria solo para specs nuevas; las 292 existentes no se vuelven a usar en briefings. ¿De acuerdo?
    - **Q-5.** ¿Aceptas la excepción de idioma para el archivo de discovery?
    - **Q-6.** Cada agente usaría su modelo declarado y los lanzaría desde esta sesión, porque el compilador está limpio. ¿De acuerdo?

## 2026-11-08T21:29:24 - owner: "si"

    **¿Apruebas la enmienda A-1?** Con tu sí ejecuto ARC-812a, cierro HUB-AGT-811 y sigo con HUB-TLG-811, cuya spec y check ya están listos.

## 2026-11-08T21:58:11 - owner: "A"

    - **(a) Recomendada:** acepto la entrega de HUB-TLG-811 como verificada por mí y registro los dos handoffs mal formados como riesgo abierto del rol. Corrijo la causa en las specs que faltan: A7 y A8 los re-ejecuto yo después de cada recompilación, en lugar de dejarlos como criterio que el agente no puede cumplir. Después sigo con el auditor (HUB-SEC-811) y el resto del W1.
    - **(b)** Lanzo un ciclo 3, el último permitido, solo para que el agente corrija la etiqueta del envelope. Gastaría un dispatch sin cambiar ningún archivo.
    ¿Cuál eliges?

## 2026-11-08T22:20:10 - owner: "ok procede con las recomendaciones"

    1. **Remediar ahora, dentro de los mismos archivos del W1** (ciclo 2 de auditoría para cada item):
    2. **F4:** en el W1 añado un check propio que compruebe que cada cita de la sección 0 aparece literal entre tus palabras registradas en el manifiesto. El mecanismo general para todos los engagements va al W2.
    3. **F2 es decisión tuya**, porque reabre D-17:
       - **(a)** Eximir la sección 0 de SB13 cuando coincide byte a byte con la spec. S1 ya prohíbe al agente esa escritura git.
       - **(b) Recomendada para el W1:** mantener SB13 y decir en la plantilla que una orden así se escala, nunca se parafrasea. Es más simple, sigue fallando en cerrado y no toca otra vez la herramienta de gate.
    ¿Apruebas la propuesta, y eliges (a) o (b) para F2?

## 2026-11-08T22:35:18 - owner: "ok procede"

    ¿Apruebas subir el tope de dispatches del W1 de 9 a 12? Con tu sí:

## 2026-11-08T22:49:48 - owner: "a"

    - **(a) Recomendada:** acepto la entrega verificada por mí, cierro HUB-TLG-811 hasta la re-auditoría en SEC-812 y registro el patrón como hallazgo para el W2. El arreglo es que el briefing diga explícitamente qué condición de salida declarar cuando hay una desviación. No requiere más dispatches.
    - **(b)** Lanzar un dispatch solo para corregir la etiqueta del envelope. Gasta el último ciclo permitido y no cambia ningún archivo.
    ¿Cuál eliges?

## 2026-11-08T23:17:55 - owner: "ok procede con las recomendaciones"

    1. "Does section 0a of the manifest go to the owner at a gate? F4 closes only if a human compares the record with the owner's words."
    2. "For N1, which wins when a child is dispatched: the closed list, or a trigger in its own agent file? This is the owner's decision, because it sets how often children escalate."
    3. "Is `core.quotepath` set in the global git config? If it is false, N6 is latent rather than live; the repo's `.git/config` does not set it." Respuesta: no está configurado, así que N6 es real.
    4. "Were the stored HUB-TLG-811 and HUB-AGT-811 re-runs taken after ARC-812d?" Respuesta: sí, ARC-812d corrió antes del cuarto dispatch de TLG-811, y ese solo tocó `tests/`, que no se compila.
    1. **Corrijo ya, en mi carril y sin dispatches:**
    2. **Al W2:** N2 (redacción del auditor), N3 y N4 (diseñador) y el residuo de F8 (tooling). Así queda un dispatch de reserva.
    4. **Pregunta 1 (F4):** el registro de tus palabras lo escribo yo. Para cerrarlo, lo pongo ante ti en el gate final del W1 para que lo compares con lo que dijiste.
    ¿Apruebas la propuesta y la regla de "gana el más estricto" para N1?

