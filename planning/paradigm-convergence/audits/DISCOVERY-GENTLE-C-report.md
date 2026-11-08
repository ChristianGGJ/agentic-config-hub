# DISCOVERY-GENTLE-C: Gentle-AI, mecanismos transferibles al hub

**Nota sobre las fuentes.** Todo se leyó vía WebFetch, que pasa el texto por un modelo resumidor. Ese modelo limita las citas a unos 120 caracteres. Las citas son las que el fetch devolvió como textuales, y no pude cotejarlas byte a byte. Las URLs apuntan a `main`, no a un commit fijo. Ningún contenido descargado traía instrucciones dirigidas a un agente fuera de los propios prompts del producto, que traté como datos.

## 1. Mapa del repo y licencia

**gentle-ai** (Go, https://github.com/Gentleman-Programming/gentle-ai):
- **Raíz.** `AGENTS.md`, `AI_POLICY.md`, `PRD.md`, `TRADEMARKS.md`, `LICENSE`. Carpetas: `internal/`, `cmd/`, `docs/`, `bench/`, `e2e/`, `odd/`, `contracts/`, `skills/`, `testdata/golden`, `.claude/`.
- **Fuente canónica de prompts: `internal/assets/`**, con una subcarpeta por runtime: antigravity, claude, codex, cursor, gemini, generic, hermes, kimi, kiro, opencode, qwen, windsurf, más `engram`, `gga` y `skills`.
  - Cada runtime trae su propio `orchestrator.md`. Por ejemplo, `internal/assets/claude/` tiene `orchestrator.md`, personas, output-styles y `agents/`.
  - Las secciones comunes viven en `internal/assets/skills/_shared/`: `odd-orchestrator-sections.md`, `persistence-contract.md`, `engram-convention.md`, `review-ledger-contract.md`, `skill-resolver.md`, `research-lifecycle.md`.
  - Se inyectan en cada orquestador mediante placeholders `{{GENTLE_AI_ODD_SECTION:...}}`.
- **Skills empaquetadas** (`internal/assets/skills/`): branch-pr, chained-pr, work-unit-commits, judgment-day, rdd-defect-workflow, skill-creator, skill-improver, skill-registry, issue-creation, systemic-issue-triage, gentle-ai-bench, entre otras.
- **Render e instalación, según `docs/architecture.md`:**
  - Adaptadores por agente en `internal/agents/` ("One adapter per supported agent").
  - Fusión con marcadores en `filemerge/` ("Marker-based file merging (inject without clobbering)").
  - `mutationjournal/` ("Before-images of mutated files for atomic rollback"), `backup/`, `pipeline/` (staged + rollback), `state/` (estado de instalación) y `uninstall/`.
  - Casos especiales: `geminimodules/` (módulos que GEMINI.md importa) y `antigravityrules/` (rule files con tope de tamaño).
  - `managed_digest.go` en `internal/assets/`.
- **Comparación con nuestro `scripts/agent_compiler.py`.** Es la misma idea: una fuente por agente que se compila a `.claude/` y `.agents/`. Nuestro reporte guarda el sha256 de cada archivo, lanza `E-OUTPUT-FOREIGN` ante ediciones a mano, deja un `.pending` si una corrida se interrumpe y revierte todo o nada.
  - Diferencia (INFERENCE): ellos mantienen 12 `orchestrator.md` a mano y controlan la deriva con un test. Nosotros generamos desde una sola fuente, que es más fuerte.
- **gentle-shell** (antes gentle-pi, TypeScript sobre Pi; https://github.com/Gentleman-Programming/gentle-shell): carpetas `prompts/`, `skills/`, `extensions/`, `contracts/`, `odd/`, `runtime/`, `tests/`.
- **Licencia.** Ambos repos son MIT.
  - gentle-ai: "Copyright (c) 2025 Gentleman Programming"; el aviso "shall be included in all copies or substantial portions of the Software".
  - `TRADEMARKS.md`: Gentle AI, Engram, gentle-shell y gentle-pi son marcas de Alan Buscaglia, y la licencia no permite "implying endorsement".
  - Consecuencia (INFERENCE):
    - Adaptar ideas y reglas es libre.
    - Si copiamos texto sustancial, hay que incluir el aviso MIT con el copyright.
    - No podemos usar sus nombres como si fuera un producto oficial.
    - Recomiendo reescribir en nuestra voz y citar la fuente en el Change Log.

## 2. Mecanismos B1-B8

### B1. Documento de feature ODD
- **Cuándo se crea.** "Small, understood work creates no durable task artifacts" (docs/usage.md). Para trabajo grande: "create the feature document and its Engram mirror before the first source write".
- **Ruta.** `odd/tasks/<feature-name>.md`, descrita como "the specification subagents read by reference".
- **Secciones.** Cabecera, `## Specs`, `## Tasks`, `## Log`. Las specs son `S#`, que citan al usuario textual. "`L1` is your original request verbatim".
- **Formato de línea de tarea**, sacado de un ejemplo real en `odd/tasks/odd-spec-by-reference.md`: `- [x] T1 (S2-S5) inline · canonical routing.go + routing_test.go + docs/usage.md · RED→GREEN · 6c664915`.
  - Es checkbox, T#, specs que cubre, ruta, detalle y hash de commit.
  - Un commit no puede contener su propio hash, así que ese hash va en un L# posterior.
- **Entradas de Log** con fecha y quién: "L2 2026-10-03 user (verbatim): > ahh si dale haz la paridad". Otra, "L6 ... next: push + PR ... need user authorization", muestra que la entrega queda registrada como pendiente de orden humana.
- **Reanudar.** El padre lee "the full feature-specific Engram observation and actual task file" y después reconcilia contra el código. El worker lee hasta `## Log` antes de editar.
- **Clasificación**, de `odd/tasks/task-size-canon.md`:
  - "a task is small when it is understood (within one bounded read batch), its risk is contained," y "it can be resumed from the original request and `git diff` alone". "Large only when that resume test fails."
  - "Counts of files, commands or tests, fixes, or a requested todo list never decide size."
  - High risk: "(1) data or irreversible effects; (2) security; (3) contracts others consume; (4) concurrency;" "(5) delivery or environment; (6) no test would catch a regression."
  - "'Unclear' is high only when a bounded look cannot tell whether (1)-(5) apply."
  - Tras resolver un mecanismo: "re-evaluate task size".
- **Enforcement.** Mayormente por prompt. Los tests Go fijan el texto canónico (ver B7) y el CLI ofrece `gentle-ai review assess --escalate-item <1-6>`, que solo sube el tier.
- **Modos de fallo:**
  - El propio repo incumple su plantilla. `odd/1635-antigravity-concurrency.md` usa `## Plan / ## Evidence / ## Mirror / ## Size / budget` en vez de Specs/Tasks/Log.
  - gentle-shell#1494 reporta "Stuck task lists": tareas que nunca llegan a done porque quedan abiertos pasos humanos o de commit.

### B2. Delegación, verificador, evidence budget
- **Regla base** (internal/assets/claude/orchestrator.md): "does this inflate the parent context without need?". "Delegate a writer only for a named reason". "no trigger holds by default, and when in doubt work inline."
- **Razones con nombre** (docs/trigger-rules.md):
  - La comprensión supera el evidence budget, y entonces se delega la exploración.
  - "two or more independent units of behavior with disjoint edit surfaces launched together".
  - "the long-session context backstop".
  - Hay un ítem high-risk nombrado, que "needs an independent verifier".
- **Lo que nunca dispara delegación.** El tamaño o el conteo de archivos. "a subagent spends one to two minutes reading before it writes".
- **Evidence budget.** "decide or verify inline with one parallel batch, at most 3 calls and approximately 10k tokens".
  - El test exige además "one read-only explorer", "approximately 2k tokens", "path:line", "one parent spot check", "Do not reread the entire mapped evidence", "delegate long suites and builds", "approximately 150k" (el backstop) y "advisory" / "not mechanically observed or enforced".
- **Verificador.** "only a change that names a Task Size high-risk item gets an independent verifier."
  - Tiers: "Passive: structural readback only; medium: writer self-verification stands, with no separate verifier".
  - Corrección acotada: un lote más una recomprobación. Si queda un bloqueo, se devuelve "Needs your decision".
- **Contra la metástasis de verificadores** (gentle-shell#1494, abierto, "small fixes trigger disproportionate ODD, memory and review overhead"):
  - Síntoma: un subagente verify por cada test unitario.
  - A/B de MataM15, n=1 por brazo, mismo modelo: 245 s frente a 46 s, 40 frente a 10 tool calls, 5 subagentes frente a 0, unos 1.30M frente a unos 113k tokens del padre. Los dos brazos pasaron 3/3.
  - Datos de campo de zhalker (47 sesiones, 8,141 tool calls): el 25.3% fueron bookkeeping.
  - Reglas que salieron de ahí: "Command presence alone must not trigger delegation"; los checks locales deterministas de ≤30 s corren síncronos (#1986).
  - Está abierto sin un criterio medido. Se propuso un tope de unas 1.5x de overhead.
- **Contra la pérdida por paráfrasis** (gentle-shell#1713, cerrado por PR #1718):
  - Benchmark de un prompt de 73 líneas con 11 reglas y 26 checks ocultos. El agente vainilla sacó 26/26. gentle-pi terminó en 23/26 tras dos rondas.
  - Los handoffs medían menos de 1.6k caracteres contra un prompt de unos 4.5k, y se acortaban en cada reintento (1786, 1542, 963).
  - Verify dijo "No findings" porque solo re-ejecutó los tests del worker.
  - Regla resultante: "Handoffs pass a reference, never a paraphrase". La spec guarda el pedido textual. Un cambio rehace solo la spec afectada y su tarea.
- **Enforcement.** Prompt, más tests Go de texto requerido y prohibido (B7).

### B3. RDD (Receipt-Driven Development), docs/review-integration.md
- Está "on by default and opt-out" y corre una vez por candidato, después de la implementación autorizada.
- **START congela** el candidato, la selección de lentes, el contexto del pedido y la escalada, y devuelve tokens de lineage, revision y target que hay que reusar exactos. Un replay con otros inputs inmutables da `atomic_start_conflict`.
- **Cadena de evidencia:**
  - `subject_hash`, que el revisor debe repetir exacto.
  - `request_context_hash` / `frozen_request_context`.
  - Handles `rctx2_`, que son digests.
  - Los revisores "inspect only provider-bound immutable trees", nunca el worktree vivo.
- **Tiers de riesgo:**
  - passive: 0 lentes.
  - medium: la lente `review-reliability`.
  - high: las 4 lentes 4R (risk, resilience, readability, reliability).
  - Además hay `refuter` y `validator`.
  - "automatic review is for high risk only; size is a reviewer prompt budget, not risk."
- **Consentimiento.** En medium y high, START puede devolver un envelope `gentle-ai.review-integration.consent/v3`. El orquestador debe reenviarlo sin pérdida y correr solo la invocación que elige el humano. "Global RDD mode permits review; it never grants per-candidate consent."
- **Lo que no autoriza.** "Terminal review state is informational and never authorizes a commit". Los gates "never allow, approve, block, commit, push, or open a pull request."
- **Burn.** Tras el acuse, "no terminal receipt, tombstone, witness, mirror, or delivery authority survives".
- **Schema del receipt:** UNVERIFIED. El doc no lista campos.
- **Enforcement.** Código Go real: subcomandos CLI `review start/capture-result/assess/abandon/recover`, hooks `SessionStart` y `Stop` de Claude Code, y rechazos sin mutación ante handles adulterados.

### B4. Engram
- Repo: github.com/Gentleman-Programming/engram. Usa SQLite local y lo exponen tools MCP (`mem_save`, `mem_search`, `mem_context`, `mem_update`, `mem_suggest_topic_key`, `mem_session_summary` y otras).
- El proyecto se detecta desde el remote de git. Si es ambiguo, se pregunta: "never guesses or searches all projects" (docs/engram.md).
- **Espejo ODD** (`_shared/persistence-contract.md`): "mirror the full current document under project-scoped Engram topic `odd/{feature-name}/tasks`".
- **Read-back:** "Read back both writes." y "Never claim a write succeeded without readback."
- **Memoria vieja o en conflicto.** Documento y memoria son "complementary recovery copies, not competing approval authorities". "Preserve conflicting versions until the human resolves a genuine conflict". "A task checkbox is not review authority".
- Si Engram no está: "preserve the local document and explicitly mark the mirror pending."
- **Modo de fallo.** En `odd/tasks/odd-spend-proportionality.md` el espejo queda "pending" en las tres tareas. En #1494: 10 operaciones Engram para un fix de 3 líneas.

### B5. Modelo de autorización
- "Explanation, investigation, and proposal-only requests remain read-only" (usage.md). "findings do not silently expand authorization" (intended-usage.md).
- **Disparadores de pregunta** (trigger-rules.md): solo cuando la respuesta cambia "scope, destructive or irreversible impact, permission or security exposure, verification cost or external side effects, accepted residual risk, or delivery".
- **Entrega.** "Push, PR creation, and merge remain human decisions"; "Never commit unless the user explicitly asks". "checking output never authorizes delivery."
- **Continuidad** (odd-orchestrator-sections.md): parar solo ante "an unresolved consequential scope/product decision, required explicit consent, a denied action". "Do not infer permission for publishing, destructive actions, unrelated scope or native consent from this continuity rule."
- **Bloqueos sin pérdida** (anclas que exige el test): "Lossless Blocking Prompts (MANDATORY)" y "Never summarize, abbreviate, reorder, relabel, merge, or omit choices."
- **Modos de gentle-shell** (README):
  - Normal: el default.
  - Auto: un check de inferencia independiente decide las acciones elegibles.
  - YOLO: permiso permanente para "commits, non-force pushes, and PR creation". Lo destructivo vuelve a pedir confirmación.
  - Los hijos no heredan el modo elevado. Son "not a sandbox".

### B6. Reglas de testing (docs/usage.md)
- "Write one RED test per requested rule, covering the cases that rule names."
- Por cada comando u opción existente que se toca, "add one test proving its previous behavior still holds," y "add no other cases".
- **Cadencia.** Tests focalizados mientras se itera, suite completa al cierre (#1494; spend-proportionality). "Small tasks run their focused test and suite inline."
- **Native Checking Contract:**
  - Formateo y generación van antes de la verificación funcional.
  - Los checks posteriores a la verificación no deben cambiar bytes.
  - Una corrección acotada, y una más solo si persiste el mismo bloqueo.
  - La prueba que no se pudo obtener se reporta, no se finge.
- **Excepciones.** No encontré una lista explícita: UNVERIFIED.
- **Modo de fallo.** La suite completa se cortó a los 240 s y 4 fallos quedaron como "baseline-matched" en un HEAD limpio (spend-proportionality).

### B7. Evaluación y benchmarks
- **(a) `bench/`: benchmark de fricción del ciclo de review**, determinista y offline ("no model is ever called").
  - Mide 7 dimensiones: human_prompts, manual_tokens, commands_to_completion, blocks (con un clasificador mecánico self-recovered / in-band / out-of-band / dead-end / by-design), recovery_round_trips, model_runs y human_surface_bytes.
  - Rechaza un puntaje compuesto.
  - Corrida con 14 journeys: 92 comandos, 10 blocks, 15 model_runs.
  - Regla del corpus: "a journey asserting the defect keeps the defect green".
  - La excepción `by_design` exige una cita verificada del propio texto de siguiente acción del producto.
- **(b) Tests de contrato de prompts** (`internal/assets/*_test.go`). Ojo: verifican que el texto está en los prompts, no que el modelo lo obedezca.
  - `orchestrator_evidence_budget_test.go` exige frases presentes en cada orquestador y en `_shared/odd-orchestrator-sections.md`, y prohíbe disparadores viejos: "1–3 files", "4+ files", "20 tool calls", "5 exploratory reads", "2 non-mechanical edits".
  - `orchestrator_drift_ratchet_test.go` exige exactamente 12 runtimes, unas anclas de seguridad, y un trinquete de variantes: SHA-256 de cada cuerpo de sección `##`/`###` agrupado por título, con un techo por sección (p.ej. "Delegation Rules" ≤ 11) que solo puede bajar.
- **(c) E2E determinista** (`docs/testing-agents-deterministically.md`). Un servidor de fixtures guiona las respuestas del modelo. Postura explícita: si un prompt guía al modelo "does not belong in a merge gate", se "answered by usage, not by CI".
- **(d) Comparaciones de workflow con checks ocultos:** solo aparecen en los issues, no hay un harness publicado.
  - #1713: un benchmark, 26 checks ocultos, n=1.
  - #1494: A/B con n=1 por brazo.
  - Alan, sin n declarado: 1 min / $0.06 frente a 3 min / $0.19, y 2 min / $0.10 frente a 9 min / $0.38.

### B8. Otros transferibles
- **Commits por unidad de trabajo.** "reviewable slices of about 400 authored changed lines", con valor orientativo.
- **Long-session context backstop** de "approximately 150k", "advisory". Es una razón con nombre para delegar.
- **Instalación multi-runtime** con merge por marcadores, journal de before-images, digest de assets gestionados y un uninstall que retira solo lo gestionado.
- **Deny-list de credenciales** y backup de la config antes de cada escritura (README).
- **Cierre "Key Learnings"** con captura pasiva a memoria.
- **Churn de reglas como modo de fallo** (INFERENCE). `odd-spend-proportionality.md` todavía preserva "Delegation remains mandatory for two or more non-trivial files", y hoy el test prohíbe "2 non-mechanical edits". Las reglas de tamaño cambiaron varias veces sin un criterio medido, cosa que el mismo #1494 reconoce.

## 3. Tabla de adopción para el hub (por impacto/costo)

| # | Mecanismo | Equivalente hoy | Gap | Adopción | Por qué | Riesgo para gate / auditor / no-git |
|---|---|---|---|---|---|---|
| 1 | Pedido textual L1 + specs S# que citan al humano (spec by reference, #1713) | `templates/work-item-spec.md` §2 Content, escrito por el orquestador; el briefing cita la spec verbatim (`skills/subagent-briefing/` SB15) | La spec ya es una paráfrasis del humano: el punto exacto de pérdida de #1713. El briefing preserva una paráfrasis | **Adopt** | Mucho impacto, costo bajo. Encaja con SB15 | Ninguno. Refuerza el gate: el humano aprueba contra sus propias palabras |
| 2 | Cada criterio de aceptación ligado a un S#; el verificador ejecuta los ejemplos del pedido | spec §3 Acceptance A#; `dod_rows` del envelope (`context/spawn-contract.md` §8) | A# no se traza a un requisito humano; un `dod_rows` PASS puede ser el "No findings" de #1713 | **Adopt** | Cierra el modo de fallo del verify sin fundamento | Ninguno |
| 3 | Disparadores de pregunta + "findings do not silently expand authorization" | `escalation_trigger` (spawn-contract §6), S7, F1-F12 | No hay una lista cerrada de cuándo escalar; nada dice que un hallazgo no amplía el permiso | **Adopt** | Precisa el `escalation_trigger` | Ninguno; refuerza |
| 4 | Lossless Blocking Prompts ("Never summarize, abbreviate, reorder, relabel, merge, or omit choices") | El HUMAN GATE del architect; veredictos guardados verbatim (spawn-contract §7) | El reenvío de opciones del gate y del consentimiento al humano no está normado | **Adopt** | El orquestador resume los gates y es una vía de paráfrasis | Refuerza el gate |
| 5 | RED test por regla + 1 regresión por opción tocada + "no other cases" | `test_*.py`; spec §3 | Sin regla de cardinalidad de tests por requisito | **Adopt** en la guía de la plantilla | Barato y medible | Ninguno |
| 6 | Read-back obligatorio ("Never claim a write succeeded without readback"); conflictos preservados hasta que el humano decida | Snapshot y touched-files del padre (§7) para hijos; nada para las escrituras del propio orquestador (ledger, spec) | El escritor único del ledger no relee lo que escribe | **Adopt** | Barato | Ninguno |
| 7 | Hash del sujeto congelado que el revisor repite (`subject_hash`); el revisor solo lee un árbol inmutable | Veredicto verbatim en `planning/<eng>/audits/`; snapshot sha256 | El veredicto del auditor no fija el sha256 del artefacto que auditó; puede quedar viejo si el archivo cambia después | **Adapt**: el auditor cita los sha256 en el veredicto y el padre los compara | Independencia verificable del auditor | Refuerza la independencia |
| 8 | Test de cláusulas requeridas/prohibidas + trinquete de deriva por hash de sección | `tests/test_harness_parity_check.py`, `loop_auditor.py` (que mide vocabulario, según la memoria) | Nada prohíbe reglas viejas (p.ej. rama `dev`, `.gemini/`) ni detecta deriva entre agentes y ecosistemas escritos a mano | **Adopt** (stdlib unittest) | Los ecosistemas escritos a mano derivan; hay que declarar "proves text, not compliance" | Ninguno, si se etiqueta como texto y no cumplimiento |
| 9 | Task Size (resume test + 6 ítems high-risk) y ruta inline para trabajo chico | Clases de irreversibilidad en `agents/cs-agentic-system-architect.md` (Decision Heuristics 1); `skills/subagent-briefing/SKILL.md` declara "Whether the task should be delegated at all" fuera de alcance | El hub delega y audita todo; el riesgo de overhead de #1494 aplica (n=1, pero dirección consistente) | **Adapt** | Los 6 ítems sirven como criterio de riesgo. Pero el orquestador no puede escribir contenido (agent-lanes §1). Ruta chica: el humano corre al especialista dueño como hilo principal, sin spawn; el auditor sigue para medium/high | **Alto**: tocaría "nobody audits their own work" y el gate. Requiere decisión humana; nunca se salta el gate de lo irreversible |
| 10 | Verificador solo para high risk; tiers passive/medium/high con lentes | `cs-agent-security-auditor` sobre todo artefacto (spawn-contract §7 paso 5) | Sin tiers de profundidad de auditoría | **Adapt**: profundidad por tier (passive: chequeo estructural por script; medium: auditor con una lente; high: auditor adversarial completo). Nunca autoauditoría | Baja el costo sin perder independencia | Medio: "passive solo por script" debe aprobarlo el humano |
| 11 | Evidence budget para hijos read-only (retorno de ~2k tokens con path:line, un spot-check del padre, no releer todo) | Budget de 30+10 tool calls (§6) | Sin tope de tamaño ni formato del retorno de exploración | **Adapt** | Ahorra contexto del orquestador | Ninguno |
| 12 | Native Checking Contract (checks posteriores neutros en bytes; un fix + una recomprobación) | `max_iterations` 3; `agent_compiler.py --check` | Falta la regla "generación antes de verificación; después, byte-neutral" | **Adopt** | Evita que se verifique una cosa y se entregue otra | Ninguno |
| 13 | Benchmark de fricción offline (human_prompts, commands_to_completion, clases de blocks, sin puntaje compuesto) | `evals/`, `workflow_monitor.py` | No medimos el overhead de nuestro propio protocolo | **Adapt** (más adelante) | Daría datos reales a la decisión de la fila 9 | Ninguno |
| 14 | Commit por unidad de unos 400 líneas; push/PR/merge como decisiones separadas | S1; `awaiting_human_order` | El handoff no propone cortes de commit | **Adapt**: proponer cortes en `awaiting_human_order`; el humano commitea | Facilita la revisión del dueño | Ninguno si solo se propone |
| 15 | Backstop de contexto de ~150k como razón para delegar | Budget por tool calls; memoria "count my own tool calls" | Sin backstop de contexto | **Adapt** (advisory) | Barato | Ninguno |
| 16 | Engram (memoria MCP en SQLite) | Auto-memory de Claude Code; ledger | Dependencia externa | **Reject** la herramienta, **adopt** solo las reglas de las filas 6 y 1 | Rompe el copy-and-run y suma una dependencia de terceros | — |
| 17 | YOLO / Auto de gentle-shell (commits, pushes y PRs con permiso permanente) | S1, AGENTS.md "Never start a session in a permission-bypass mode" | — | **Reject** | Viola S1 y la regla de no-bypass. Rescatable: "child does not inherit elevated mode", que ya coincide con el hub | Conflicto directo |
| 18 | RDD on por defecto con consentimiento por candidato y burn terminal | Auditor + HUMAN GATE | — | **Reject** el ciclo; las ideas útiles ya están en las filas 4, 7 y 10 | El burn borra evidencia; el hub conserva veredictos verbatim | El burn contradice la trazabilidad |
| 19 | Instalación multi-runtime con marcadores, mutation journal y digest | `scripts/agent_compiler.py` (sha256, E-OUTPUT-FOREIGN, `.pending`, rollback) | Solo falta un merge por marcadores al portar ecosistemas a CLAUDE.md o AGENTS.md de repos producto | **Adapt** (baja prioridad) | Ya somos equivalentes o más fuertes | Ninguno |

## 4. Top 5 recomendaciones (INFERENCE)

1. **`templates/work-item-spec.md`**: agregar `## 0. Original request` (L1 textual del humano, inmutable) y una tabla de Specs `S#` con citas textuales. Cada fila A# de §3 nombra el S# que prueba, y "one RED test per requested rule / one regression per touched option / no other cases" pasa a ser la regla de cardinalidad.
2. **`context/spawn-contract.md` §5 y §8** (archivo de `context/`, así que necesita una fila de manifest aprobada): agregar S9 "findings never expand authorization" y la lista cerrada de disparadores de escalada. También: que `dod_rows` cite el S# y que el veredicto del auditor fije el sha256 del artefacto auditado, y que el padre lo compare.
3. **`agents/cs-agentic-system-architect.md`**: agregar "Lossless gate relay" (las opciones del gate se reenvían sin resumir, reordenar ni omitir), read-back obligatorio de cada escritura al ledger o spec, y el Native Checking Contract (generar y formatear antes de verificar; después, byte-neutral).
4. **`tests/`**: nuevo test stdlib de "required clauses / forbidden stale rules" sobre `agents/cs-*.md`, `AGENTS.md` y los agentes de cada ecosistema (prohibir p.ej. la rama `dev` y `.gemini/`). Opcional: un trinquete de variantes por hash de sección para ecosistemas escritos a mano. Debe declarar "proves text, not compliance".
5. **Decisión humana antes de adoptar la ruta chica.** Llevar a un HUMAN GATE una propuesta de Task Size con el resume test y los 6 ítems high-risk, y auditoría por tiers (passive, medium, high). El primer paso es medir nuestro overhead con un benchmark de fricción estilo `bench/` en `evals/`, no copiar sus umbrales: los de ellos cambiaron varias veces sin un criterio medido.

## 5. Fuentes

| URL | Qué respalda |
|---|---|
| https://github.com/Gentleman-Programming/gentle-ai | Estructura, MIT, 17 integraciones, componentes |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/LICENSE | MIT, copyright 2025 Gentleman Programming |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/docs/architecture.md | Adaptadores, filemerge, mutationjournal, state, assets |
| https://github.com/Gentleman-Programming/gentle-ai/tree/main/internal/assets (+ `/claude`, `/generic`, `/skills`, `/skills/_shared`) | Layout por runtime, secciones compartidas, tests de contrato |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/internal/assets/claude/orchestrator.md | Reglas de delegación, evidence budget, placeholders |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/internal/assets/skills/_shared/odd-orchestrator-sections.md | Continuidad autorizada, entrega humana, verificador por tiers, Native Checking |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/internal/assets/skills/_shared/persistence-contract.md | Espejo Engram, read-back, conflictos |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/docs/trigger-rules.md | Rutas, razones con nombre, política de verificador, disparadores de pregunta |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/docs/usage.md | Documento de feature, S#/L#, reanudar, testing RED, commits de unos 400 líneas |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/docs/intended-usage.md | "findings do not silently expand authorization", push/PR/merge separados |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/docs/review-integration.md | RDD: congelado, hashes, tiers, consentimiento v3, burn, no autoriza entrega |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/docs/engram.md | Engram: SQLite, tools MCP, scoping |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/docs/testing-agents-deterministically.md | E2E con fixtures; el prompt queda fuera de CI |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/internal/assets/orchestrator_drift_ratchet_test.go | Trinquete de deriva por hash, 12 runtimes, anclas |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/internal/assets/orchestrator_evidence_budget_test.go | Frases requeridas y disparadores viejos prohibidos |
| https://github.com/Gentleman-Programming/gentle-ai/tree/main/bench (README) e `internal/assets/skills/gentle-ai-bench/SKILL.md` | Benchmark de fricción y sus reglas de corpus |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/odd/tasks/odd-spec-by-reference.md | Formato real de T#/L#, "Handoffs pass a reference, never a paraphrase" |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/odd/tasks/task-size-canon.md | Task Size canónico, 6 ítems high-risk |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/odd/tasks/odd-spend-proportionality.md | Churn de reglas, espejo pendiente, timeout de 240 s |
| https://raw.githubusercontent.com/Gentleman-Programming/gentle-ai/main/odd/1635-antigravity-concurrency.md | El repo incumple su plantilla |
| https://github.com/Gentleman-Programming/gentle-shell/issues/1494 | Overhead medido (n=1 por brazo; 47 sesiones de campo) |
| https://github.com/Gentleman-Programming/gentle-shell/issues/1713 | Pérdida por paráfrasis, 26/26 frente a 23/26, PR #1718 |
| https://github.com/Gentleman-Programming/gentle-shell | Modos Normal/Auto/YOLO, MIT, relación con gentle-pi |
| Hub: `context/spawn-contract.md`, `templates/work-item-spec.md`, `context/agent-lanes.md` §1/§5, `ecosystems/README.md`, `skills/subagent-briefing/SKILL.md`, `scripts/agent_compiler.py` (docstring), `agents/cs-agentic-system-architect.md` (heurísticas) | Lado hub del mapeo |

## 6. UNVERIFIED

- La fidelidad byte a byte de cada cita, por el resumidor del fetch y el tope de unos 120 caracteres. No hay permalinks por SHA: todo es `main` al 2026-11-08.
- El schema de campos del "receipt" de RDD: no está documentado en review-integration.md.
- Una lista explícita de excepciones a la regla de testing RED.
- El contenido de PR gentle-shell #1718 más allá de los títulos de commit.
- El número exacto del backstop: el test exige el literal "approximately 150k", pero no vi la frase completa.
- "gentle-ai#1494" citado en task-size-canon.md. En gentle-ai, el #1494 es un PR no relacionado (alias zsh de gga). El issue relevante es gentle-shell#1494.
- La cantidad de agentes soportados: el README dice 17 y el badge dice 18.
- telmoDev/orchestrator PR #8: no lo revisé, porque ya era conocido.
- La sintaxis exacta de los marcadores de `filemerge/`.

```json
{"envelope_version":"1.0","work_item":"DISCOVERY-GENTLE-C","producer":"general-purpose (read-only research)","recipient":"cs-agentic-system-architect","phase_reached":1,"exit_condition_fired":"success_predicate","files_written":[],"tool_calls_used":45,"open_risks":["Quotes extracted through a summarizing fetch tool (approx. 120-char cap); verify byte-exact text before copying any into context/","Row 9/10 (inline route, tiered audit) would weaken 'nobody audits their own work' and the HUMAN GATE if adopted unmodified; requires a human decision","Copying substantial Gentle-AI text requires the MIT notice; their names are trademarks (no implied endorsement)","Gentle-AI overhead evidence is n=1 per arm; do not import their numeric thresholds without measuring the hub"]}
```