# DISCOVERY-ODD-A2: Organic Driven Development (ODD)

## 1. Veredicto de existencia

**El término existe, pero es muy reciente, de un solo origen y está poco documentado fuera de ese origen.**

- **Origen único:** "Organic Driven Development (ODD)" es el workflow de **Gentle-AI**, el proyecto open source de **Alan Buscaglia (Gentleman Programming)**. Gentle-AI configura Claude Code, Cursor, OpenCode, Codex y Pi. El repo tiene unas 8.6k stars y 887 forks; su README dice "Built by Alan Buscaglia (Gentleman Programming)". Tiene un satélite, **Gentle Shell** (2.1k stars), que dice estar "Powered by Gentle AI and Organic Driven Development (ODD)".
- **Fechas.** Las páginas de releases de GitHub muestran solo día y mes. El año 2026 es INFERENCE, coherente con el PR de telmoDev (27-oct-2026) y con blogs fechados en sep-oct 2026.
  - La primera aparición visible es **v3.0.0 (16 sep)**, titulada "Organic Driven Development as the Default Workflow". Ahí SDD "stays available as an explicitly selected alternative".
  - En **v3.1.0 y v3.2.1 (17-18 sep)** ODD cierra cada task con un work-unit commit y la delegation se vuelve "mandatory".
  - En **v4.0.0 (01 oct)**: "Organic Driven Development (ODD) becomes the only development workflow as SDD and OpenSpec retire".
  - En **v4.1.0 (12 oct)** se limpian los artefactos SDD instalados. La última release vista es v4.4.0 (07 nov).
  - Las releases anteriores a v2.8.2 (13 sep) no mencionan ODD. Un artículo de BestHub dice que el proyecto existe desde mayo de 2026.
- **Ninguna fuente independiente o académica.** Tres búsquedas del término exacto fuera del ecosistema Gentle-AI dieron solo usos no relacionados: "organic programming" de Nakashima, "organic TDD" de Fly.io y el artículo de 2008 de Mathiassen y Pedersen sobre "organic development projects". Ninguno vincula esos usos con ODD.
- **Señales de adopción:**
  - Un fork o adaptación: telmoDev/orchestrator PR #8, "feat: Organic Driven Development (ODD) as the default flow", 27-oct-2026.
  - Unos cinco blogs en español, en su mayoría descriptivos y favorables: Orbis Data, cursosdesarrolloweb, Diego Quintana, ParaMiWeb y BestHub.
  - Algunos posts de LinkedIn y un video de YouTube titulado "La forma CORRECTA de programar con IA en 2027: el método ODD". No pude obtener el canal ni la fecha del video.
- **La fuente secundaria más seria lo admite.** cursosdesarrolloweb.com dice que ODD es "una propuesta reciente vinculada a Gentle-AI, no un estándar consolidado ni una garantía de calidad".
- **Consecuencia (INFERENCE):** comparar "ODD vs SDD" en la práctica es comparar el workflow ODD de Gentle-AI con **la implementación SDD propia de Gentle-AI** (fases sdd-*, OpenSpec). No es una comparación con SDD en general, como GitHub Spec Kit o Kiro.

## 2. Definición y principios (citas)

- **Definición en el README de gentle-ai:** "Organic Driven Development (ODD) keeps understood changes lightweight" y "gives substantial, authorized work one recoverable feature document". https://github.com/Gentleman-Programming/gentle-ai
- **Definición en gentle-shell (docs/readme-reference.md):** "Organic Driven Development (ODD) keeps explore → implement → proportionate checks as the development workflow."
- **Corre siempre:** "ODD runs by default on every request, in every configured runtime." (docs/usage.md)
- **Principios que se repiten:**
  - **Proporcionalidad.** Diego Quintana lo resume como "el trabajo pequeño debe seguir siendo pequeño". Orbis Data: "adapta el proceso de trabajo de un agente de IA al tamaño, riesgo y claridad de cada tarea".
  - **El tamaño lo decide la capacidad de retomar el trabajo, no el volumen.** "Tasks are sized by understanding, risk, and resumability, never by file count." "Work becomes large only when it can't be resumed from the diff." Lo pequeño es lo que "could be resumed from the request plus `git diff`".
  - **La autorización es explícita y por capas.** "Questions, reviews and proposals stay read-only until you ask for a change." "Findings do not silently expand authorization." "Push, pull request, and merge remain separate decisions." (docs/intended-usage.md)
  - **Evidencia antes que autodeclaración.** Las tasks se marcan hechas solo con prueba observada. El parent "verifies outcomes rather than treating self-report as proof".
- **Motivación declarada por el autor:** "ODD is meant to replace SDD by removing bureaucracy while improving result quality". El autor añade que depende de que el feature document sea "a living log, and corrections are appended to it instead of re-running a whole process". Fuente: issue #1713 de gentle-shell, abierto por Alan-TheGentleman el 03-oct-2026.
- **Por qué "Organic":** ninguna fuente lo explica. BestHub dice explícitamente que no explica el término. Tampoco hay linaje citado: ninguna fuente menciona evolutionary architecture, emergent design, XP ni la metáfora de jardinería.

## 3. Artefactos, flujo, verificación, gate humano y drift

**Flujo (release v3.0.0):** "Authorize, Explore, Resolve uncertainty, Classify, Track before the first write, Implement task by task, and Close."

**Artefactos:**
- **Trabajo pequeño:** "runs inline: no subagents, no task document". Small work no crea artefactos durables.
- **Trabajo grande:** un solo `odd/tasks/<feature-name>.md`, escrito *después* de explorar y *antes* de la primera escritura de código. Según docs/usage.md tiene secciones en orden fijo:
  - un header corto;
  - `## Specs`, con entradas `S#` numeradas que citan literalmente strings, errores y ejemplos del usuario, más acceptance criteria y checks;
  - `## Tasks`, una línea por task con stable ID, `S#` vinculado, route y commit;
  - `## Log`, al final: `L1` es el request original verbatim, seguido de correcciones, evidencia y rationale.
- **Memoria:** el documento se espeja en el topic de Engram `odd/<feature-name>/tasks`. Las dos escrituras se leen de vuelta porque no son atómicas, y "missing memory is reported rather than treated as success".
- **Retomar:** se reanuda desde el task file contrastado con git, en la primera task realmente pendiente (PR telmoDev #8).
- **Granularidad:** slices de unas 400 líneas cambiadas, "advisory only, not a cap".

**Acceptance criteria y "done":**
- Los acceptance criteria viven en cada `S#`.
- La verificación lee el documento completo, ejecuta los ejemplos autorizados y da un veredicto por spec.
- El cierre reporta "the verified outcome, failed/pending checks, and the next step".
- El candidato a review es un work-unit commit o un PR slice, nunca un checkbox ni la rama entera.

**Testing:**
- Test-first por defecto "when a relevant runnable deterministic test and a clear expected outcome exist", con ciclo RED, GREEN, REFACTOR.
- Si no aplica, el agente "explains the exception and still run functional checks".
- Reglas de cobertura: "one RED test per requested rule", más un test de regresión por cada comando u opción tocada, y "no other cases".
- Desde v4.0.0, strict TDD ya no es una opción aparte.

**Gate humano:**
- No hay un gate obligatorio de aprobación del plan o feature document antes de implementar.
- Los controles son:
  - **Autorización del request:** una investigación no autoriza cambios.
  - **Preguntas solo cuando cambian algo relevante:** scope, impacto destructivo o irreversible, seguridad, coste de verificación, efectos externos, riesgo residual o delivery (docs/trigger-rules.md).
  - **Decisiones separadas** para push, PR y merge.
- En el fork de telmoDev: un gate que pasa pregunta una vez por feature, esa aprobación cubre los pushes hasta el merge y caduca si cambia el scope, y "agents never merge or deploy".
- **Review:** RDD (Receipt-Driven Development) es una capa aparte, on por defecto y opt-out. Los cambios de riesgo medio o alto piden consentimiento antes de la review, y "RDD evidence does not authorize commits, pushes, pull requests, or releases".

**Drift entre intención e implementación:**
- Mecanismo central: citar literalmente la intención en `## Specs` y `## Log`, y pasar a los subagentes **una referencia al documento y a los `S#`, no un paráfrasis**.
- Un cambio de requisito "rewrites only the affected spec and reopens only its task".
- Un fallo reportado por el usuario se reproduce antes de decidir que "ya funciona".

**Multi-agente:**
- El parent trabaja inline por defecto. Solo delega con una razón nombrada: el entendimiento excede el inline evidence budget, hay writers paralelos sobre superficies de edición disjuntas, hace falta el context backstop de sesiones largas, o un ítem de alto riesgo necesita un verificador independiente.
- "File count never decides the route", "when in doubt the parent works inline", y el verificador "runs as rarely as possible".

## 4. ODD vs SDD

**Según las fuentes:**
- **README de Gentle Shell, citado por BestHub (24-sep-2026):** SDD "its independent artifacts and phase gates add coordination overhead that most day-to-day work doesn't need". Además, "SDD is an opt-in choice when you explicitly want formal artifacts". Esto corresponde a la etapa v3.x.
- **ParaMiWeb (22-oct-2026):** el SDD de Gentle-AI era "Explore → Propose → Spec → Design → Tasks → Apply → Verify → Archive", y "había que recorrer esas ocho etapas incluso para modificaciones menores". ODD "no se trata de un pipeline de fases que hay que activar o seleccionar". El artículo dice que "El propio Alan reconoce" que SDD era burocrático, pero es atribución indirecta, sin cita directa.
- **cursosdesarrolloweb:** "ODD cambia el criterio: en lugar de exigir siempre la misma documentación, determina qué necesita cada cambio". El artículo dice que SDD sigue siendo útil para features complejas. Su frase "SDD no desaparece" contradice v4.0.0, así que probablemente está desactualizada.
- **Issue #1713:** "ODD is meant to replace SDD by removing bureaucracy while improving result quality."
- **Release v4.0.0 y docs/trigger-rules.md:** anuncian el retiro ("SDD (Spec-Driven Development) is retired") sin explicar el porqué.

**INFERENCE (análisis propio, no de las fuentes):**
- ODD **no elimina la spec**. La hace proporcional y perezosa: no hay spec en trabajo pequeño, y en trabajo grande hay una spec embebida (`## Specs` con acceptance criteria verbatim) en un único archivo vivo, en lugar de varios artefactos por fase. Es más bien "SDD de un solo archivo, condicionado por tamaño" que su opuesto.
- **Diferencia clave con el 5-Phase Protocol del hub:** ODD no tiene un gate humano duro sobre el manifest antes de implementar. La autorización del request inicial funciona como gate, y el humano vuelve a aparecer en scope, riesgo y delivery. El HUMAN GATE del hub es más estricto.
- **Lo más transferible al hub:**
  - la regla de citar la intención verbatim y pasar referencias, nunca paráfrasis, a los hijos. La evidencia, aunque n=1, apunta a que el paráfrasis pierde requisitos;
  - la clasificación por "resumable from request + diff";
  - "delegate only with a named reason";
  - los checks contra tasks marcadas como hechas sin evidencia, que el PR de telmoDev implementa en memory-check.py.
- **Lo sostiene un solo autor, en cuatro meses, con un ritmo de releases muy alto.** El retiro de SDD fue una decisión del maintainer y no un resultado comparativo publicado.

## 5. Críticas y modos de fallo

- **Las pruebas son débiles y vienen del propio proyecto.** El README de Gentle Shell dice "each cell is a single run (n=1)". El caso de una spec de 73 líneas con 26 checks ocultos pasó de "13 failing, still 23/26 after two feedback rounds" con handoffs parafraseados a aceptado con spec por referencia (PR #1718).
  - El issue #1713 también reporta que un agente vanilla único sacó 26/26 al primer intento, mientras la orquestación ODD de entonces nunca pasó.
  - La tarea grande sigue tardando unas tres veces más que Codex CLI (17.5-17.9 vs 6.1 min): "that gap is open work".
- **El propio ODD puede generar sobrecarga.** Issue #1494 (MataM15, 27-sep-2026), con n=1: en un fix trivial, el gentle-pi completo tardó 245 s, 40 tool calls y unos 1.3M parent tokens, contra 46 s, 10 calls y unos 113k sin extensiones, con resultado idéntico. La causa fue verificación delegada "metastasizes into one verifier per test case". Sigue **abierto**, con la advertencia de no tratar los cambios de política como prueba de que se arregló.
- **Modos de fallo documentados en #1713:**
  - handoffs parafraseados que pierden strings, ejemplos y reglas;
  - un feature document con pérdidas que añadió un requisito inventado;
  - un verify sin anclaje que reportó "No findings" con tres requisitos sin cumplir;
  - feedback del usuario descartado sin reproducirlo.
- **Límites que reconocen los blogs:**
  - la clasificación de tamaño requiere juicio y puede fallar (un cambio "pequeño" puede ser riesgoso);
  - la memoria persistente puede quedar desactualizada;
  - "Un modelo puede ignorar una regla o afirmar que verificó algo sin hacerlo", porque el protocolo es prompt y no enforcement (cursosdesarrolloweb);
  - "Un flujo mejor organizado no hace que el código generado sea correcto" y "ODD no reemplaza las aprobaciones ni los controles de seguridad" (Orbis Data).
- **Otros costes (BestHub):** sobrecarga de terminología (ODD/SDD/RDD/Engram), juventud del proyecto con más de 300 issues abiertos y lock-in de Gentle Shell a Pi.
- **No encontré críticas independientes** en Reddit, HN o X; lo de LinkedIn es promocional.

## 6. Fuentes

| URL | Autor | Fecha | Qué respalda |
|---|---|---|---|
| https://github.com/Gentleman-Programming/gentle-ai | Alan Buscaglia / Gentleman Programming | consultado 2026-11-08 (v4.x) | Definición, sizing, test-first, autoría, stars |
| https://github.com/Gentleman-Programming/gentle-ai/releases/tag/v3.0.0 | github-actions (repo GP) | 16 sep (año inferido 2026) | ODD pasa a default; 7 pasos; SDD opcional; formato del feature doc |
| https://github.com/Gentleman-Programming/gentle-ai/releases/tag/v4.0.0 | repo GP | 01 oct (2026 inferido) | Retiro de SDD y OpenSpec; ODD como única ruta |
| https://github.com/Gentleman-Programming/gentle-ai/releases (y ?page=2) | repo GP | sep-nov 2026 | Cronología v2.8.2-v4.4.0; primera mención en v3.0.0 |
| https://github.com/Gentleman-Programming/gentle-ai/blob/main/docs/usage.md | repo GP | consultado 2026-11-08 | Secciones Specs/Tasks/Log, acceptance, Engram, drift, RDD |
| https://github.com/Gentleman-Programming/gentle-ai/blob/main/docs/intended-usage.md | repo GP | consultado 2026-11-08 | Autorización, push/PR/merge separados, test rules, delegación |
| https://github.com/Gentleman-Programming/gentle-ai/blob/main/docs/trigger-rules.md | repo GP | consultado 2026-11-08 | Tabla de delegación, consentimiento, "SDD is retired" |
| https://github.com/Gentleman-Programming/gentle-shell | Alan Buscaglia | consultado 2026-11-08 | Benchmark n=1, handoff por referencia, permission modes |
| https://github.com/Gentleman-Programming/gentle-shell/blob/main/docs/readme-reference.md | repo GP | consultado 2026-11-08 | Definición explore→implement→checks; regla de sizing |
| https://github.com/Gentleman-Programming/gentle-shell/issues/1713 | Alan-TheGentleman | 2026-10-03 | Motivación "replace SDD by removing bureaucracy"; modos de fallo |
| https://github.com/Gentleman-Programming/gentle-shell/issues/1494 | MataM15 | 2026-09-27 (abierto) | Sobrecarga 5x en fixes triviales |
| https://github.com/telmoDev/orchestrator/pull/8 | telmoDev | 2026-10-27 | Adopción por terceros; gate de push una vez por feature; agentes nunca hacen merge |
| https://www.orbisdata.cl/blog/organic-driven-development-odd-que-es-por-que-cuando-usarlo | Orbis Data (sin autor) | 2026-10-26 | Definición secundaria, cuándo usar o no, límites |
| https://cursosdesarrolloweb.com/articulos/organic-driven-development-odd/ | sin autor ni fecha | n/d | Comparación con SDD, límites, "no un estándar consolidado" |
| https://diegoquinfa.dev/blog/gentle-ai-odd-engram-gentle-shell | Diego Quintana | 2026-10-16 | Retiro de SDD en v4.0.0; benchmark n=1; cita parcial de Alan en X |
| https://paramiweb.com/organic-driven-development-el-nuevo-enfoque-de-gentle-ai-para-agentes-de-ia/ | "Lorenzo" | 2026-10-22 (act. 10-29) | Las 8 fases del SDD de Gentle-AI; "excesivamente burocrático" (indirecto) |
| https://www.besthub.dev/articles/can-you-trust-ai-generated-code-gentle-shell-adds-evidence-chains-frozen-reviews-to-pi-e34d01afa899 | Geek Labs | 2026-09-24 | Cita del README sobre el overhead de SDD; críticas de juventud y lock-in |
| https://www.youtube.com/watch?v=MJelskUFTkk | desconocido | desconocida | Solo el título del video sobre el "método ODD" |

## 7. UNVERIFIED

- **El año 2026 de todas las releases.** GitHub solo muestra día y mes; el año se infiere de fuentes fechadas.
- **Si ODD existió antes de v2.8.2** como opción o en otro repo (gentle-pi). No hay evidencia.
- **Las razones de Alan Buscaglia para retirar SDD** en sus propias palabras, más allá de la frase de #1713. La cita de ParaMiWeb es indirecta. El post en X que cita Diego Quintana está truncado y no lo localicé.
- **Canal, fecha y contenido del video de YouTube** "el método ODD".
- **La cita del README sobre el overhead de SDD**, que viene de segunda mano vía BestHub. El README actual ya no compara con SDD.
- **Las afirmaciones de LinkedIn** (speedup 3x, "constitution-driven principles", sin merge conflicts): sin evidencia.
- **Cualquier sentido de "organic"** (gardening, sistema vivo, emergent design). Ninguna fuente lo explica ni cita ese linaje.
- **Qué tan bien funciona ODD en la práctica.** Toda la evidencia cuantitativa es del propio proyecto y con n=1.

## 8. Envelope

```json
{"envelope_version":"1.0","work_item":"DISCOVERY-ODD-A2","producer":"general-purpose (read-only research)","recipient":"cs-agentic-system-architect","phase_reached":1,"exit_condition_fired":"success_predicate","files_written":[],"tool_calls_used":29,"open_risks":["ODD is a single-vendor term (Gentle-AI, Alan Buscaglia) about 4 months old with no independent or academic source; any paradigm decision rests on one maintainer's documentation","All quantitative evidence for ODD is self-reported n=1 benchmarks; issue #1494 (5x overhead on trivial fixes) remains open","The ODD vs SDD contrast in sources is against Gentle-AI's own 8-phase SDD implementation, not SDD in general (Spec Kit, Kiro)","ODD has no mandatory human gate on the plan before implementation; adopting it as-is would weaken the hub's Phase 3 HUMAN GATE","Release years inferred (GitHub shows day/month only); the rationale for retiring SDD is not stated in primary sources beyond one sentence in issue #1713"]}
```