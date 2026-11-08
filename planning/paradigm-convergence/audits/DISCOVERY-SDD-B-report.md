# DISCOVERY-SDD-B: Spec-Driven Development (estado del arte) y paradigma actual del hub

Investigación de solo lectura. Usé 43 llamadas a herramientas y no escribí ningún archivo. No corrí ningún comando git.

## 1. SDD: estado del arte

### 1.1 Tabla por framework

| Framework | Artefactos | Flujo | Verificación | Gate humano | Manejo de drift |
|---|---|---|---|---|---|
| **GitHub Spec Kit** (MIT; publicado como open source en sept. 2025; GitHub lo llama "an experiment") | `memory/constitution.md` (9 artículos), `specs/<branch>/spec.md`, `plan.md` con `research.md`, `data-model.md`, `contracts/` y `quickstart.md`, y `tasks.md` (las tareas `[P]` van en paralelo) | constitution -> `/speckit.specify` -> `/speckit.plan` -> `/speckit.tasks` -> implement. `/speckit.analyze` revisa contra la constitución | Los acceptance scenarios del spec se vuelven tests. El Artículo III impone test-first: los tests se escriben, se aprueban y se ven fallar antes de escribir código. Los templates exigen que no quede ningún `[NEEDS CLARIFICATION]` | Los specs se revisan en un branch y se mergean. El usuario aprueba los tests antes de implementar. Cambiar la constitución requiere aprobación de un maintainer | Aspira a spec-as-source: "maintaining software means evolving specifications". Bugs, métricas e incidentes vuelven al spec. No describe ninguna herramienta que detecte drift. Böckeler lo clasifica como spec-first en la práctica, porque crea un branch por spec |
| **AWS Kiro** | `requirements.md` (user stories y criterios EARS: "WHEN [condition] THE SYSTEM SHALL [behavior]"), o `bugfix.md` para bugs; `design.md`; `tasks.md` con trazas a los requisitos. Además, "steering" (product/structure/tech.md) como memory bank | Requirements-First o Design-First. Quick Spec hace las 3 fases sin gates | "Analyze Requirements" busca inconsistencias y huecos. "Correctness" hace property-based testing, solo en el IDE. Las tareas corren en waves según un grafo de dependencias | Markdown Review con comentarios. Quick Spec existe precisamente "without approval gates between them", lo que implica pausas en el modo normal | Ningún mecanismo documentado (Böckeler; las docs fetcheadas tampoco lo mencionan) |
| **Tessl** | Specs 1:1 con archivos de código, con tags `@generate`/`@test` y una sección API. El código generado lleva "GENERATED FROM SPEC - DO NOT EDIT". Tiene un Spec Registry de más de 10.000 specs de librerías | `tessl build` (spec -> código) y `tessl document --code` (código -> spec) | Tests generados a partir de tags. El mismo spec produjo código distinto en cada regeneración | No documentado | Es el más ambicioso (spec-anchored / spec-as-source): el código es derivado. El Framework sigue en closed beta y el registry pivotó a "skills registry" en enero de 2026 (secundario) |
| **BMAD-METHOD** | Project brief (Analyst), PRD con epics y stories (PM), architecture doc (Architect), story files autocontenidos (Scrum Master) | Roles de agente en cadena. El PO valida el plan, el SM genera una story a la vez y el Dev la implementa. Hay tracks según tamaño (10-30 stories / 30+) | Por story (detalle UNVERIFIED) | El PO valida el plan antes del desarrollo | La story file es autocontenida para evitar pérdida de contexto. Drift no documentado |
| **OpenSpec** (Fission AI) | Carpeta por cambio con delta specs (ADDED/MODIFIED/REMOVED). `openspec/specs/` es el spec vivo | propose -> implement -> `openspec archive`, que mergea los deltas al spec vivo | `openspec validate` valida solo el formato | Acuerdo humano-IA sobre la propuesta antes del código | Deltas más archive. Pensado para brownfield. Thoughtworks Radar lo puso en Assess en abril de 2026 |

Fuentes:
- Spec Kit: https://github.com/github/spec-kit/blob/main/spec-driven.md (fetcheado 2026-11-08) y https://visualstudiomagazine.com/articles/2025/09/03/github-open-sources-kit-for-spec-driven-ai-development.aspx (2025-09-03)
- Kiro: https://kiro.dev/docs/specs/ (página fechada 2026-10-15) y https://kiro.dev/docs/specs/feature-specs/ (actualizada 2026-08-04)
- Tessl: https://tessl.io/blog/announcing-tessls-products-to-unlock-the-power-of-agents/ y https://codemyspec.com/blog/tessl-review (2026, secundario)
- BMAD: https://www.mintlify.com/bmad-code-org/BMAD-METHOD/concepts y https://codemyspec.com/blog/bmad-method-explained (secundarios)
- OpenSpec: https://developertoolkit.ai/en/ecosystem/frameworks/openspec/ (secundario) y https://www.thoughtworks.com/radar/tools/openspec
- Taxonomía y comparativa: Birgitta Böckeler, "Understanding Spec-Driven Development: Kiro, spec-kit, and Tessl", martinfowler.com, 2025-10-15, https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html. Define tres niveles: **spec-first, spec-anchored, spec-as-source**.

### 1.2 Críticas publicadas

- **Böckeler (2025-10-15, URL arriba):**
  - Un solo workflow para todos los tamaños: Kiro convirtió un bug en 4 user stories con 16 criterios.
  - Prefiere revisar código antes que markdown: "I'd rather review code than all these markdown files".
  - **Falsa sensación de control**: los agentes ignoraron instrucciones y duplicaron clases.
  - Riesgo de juntar la rigidez de MDD con el no determinismo de los LLM.
  - "Spec" ya se usa como sinónimo de "prompt detallado" (semantic diffusion).
  - Prefiere "small, iterative steps".
- **François Zaninotto, "SDD: The Waterfall Strikes Back", Marmelab, 2025-11-12** (https://marmelab.com/blog/2025/11/12/spec-driven-development-waterfall-strikes-back.html):
  - Revive waterfall.
  - Volumen excesivo: 8 archivos y 1.300 líneas para una feature pequeña.
  - Doble review (spec y luego código).
  - Falsa seguridad: un agente marcó como hecha una tarea de verificación sin escribir los tests.
  - Inútil en codebases grandes.
  - Propone "Natural Language Development" en ciclos Lean: la hipótesis más riesgosa, el experimento mínimo, iterar.
- **Thoughtworks Technology Radar:** SDD en Assess (nov. 2025, Vol. 33). Abril de 2026: equipos usando Spec Kit en brownfield reportan "instruction bloat" que termina en "context rot" (https://www.thoughtworks.com/radar/techniques/spec-driven-development, https://www.thoughtworks.com/radar/languages-and-frameworks/github-spec-kit; los textos de abril 2026 vienen del resumen del buscador, no de un fetch).
- **Markus Eisele, "When AI Writes the Code, Specifications Need an Exit Strategy", O'Reilly Radar, 2026-08-17** (https://oreillyradar.substack.com/p/when-ai-writes-the-code-specifications):
  - El spec permanente en prosa es un "second system" que se pudre.
  - "Natural language specification is a weak system for agents to synchronize a codebase with."
  - Los specs grandes desplazan del contexto el código y la evidencia.

### 1.3 Propuestas "post-SDD"

- **Specs efímeros y artefactos nativos** (Eisele, 2026-08-17). El change brief describe solo el delta. Al hacer ship, el conocimiento durable pasa a código, schemas OpenAPI, constraints de DB, policies, architecture tests, tests más mutation testing y telemetría runtime. Para cambios de alto riesgo pide evidencia independiente: el agente que propone no escribe también los únicos tests.
- **Eval-Driven Development:** los evals son el spec y el agente itera hasta pasarlos.
  - Fuentes: https://www.braintrust.dev/articles/eval-driven-development, https://www.fiddler.ai/blog/automating-eval-driven-development-agentic-applications, https://arize.com/glossary/evaluation-driven-development/, https://deepeval.com/blog/eval-driven-development (todas sin fecha verificada).
  - Riesgos publicados: el score es una distribución, el eval mismo puede estar mal, y "done" se vuelve lo que logre pasar el scorecard (Arize). DeepEval recomienda un dataset chico de unos 100 goldens.
- **Natural Language / Lean iterativo** (Zaninotto, arriba).
- **Intent-Driven Development:** post en Dev.to, https://dev.to/akhil_kalra_7ccbf0418504c/what-comes-after-agile-36lo (no fetcheado; UNVERIFIED).
- **Re-evaluar si hace falta tooling SDD** frente a las capacidades nativas de los harness (Thoughtworks sobre OpenSpec, abril 2026).

## 2. Mapa del hub: qué es SDD y qué ya está orientado a resultado u observación

### 2.1 Artefactos escritos antes del código (la parte SDD)

El hub es **spec-first y spec-anchored por engagement**, no spec-as-source. Se parece más a la carpeta por cambio de OpenSpec que a Tessl.

- **5-Phase Protocol.** El Change Manifest (Phase 2) aprobado en el HUMAN GATE "now a contract, not a proposal". Cualquier desviación vuelve a Phase 2.
  - `skills/agentic-system-architect/references/hitl_defensive_architectures.md:86-154`
  - `CLAUDE.md` ("The 5-Phase Protocol")
- **Work-item spec.** Plantilla en `templates/work-item-spec.md:24-58`, con Scope (archivos concretos), Content (lo que debe contener cada archivo), Acceptance (tabla A1..An "machine-checkable" y un **acceptance command** que exit 0 solo si se cumplen), Rollback y Risks. Va en `planning/<engagement>/specs/HUB-<AREA>-<NNN>.md`, y la regla está en `AGENTS.md`.
- **MANIFEST.md de cada ecosistema.** `ecosystems/README.md:13,27` dice: "no implementation without an approved `MANIFEST.md`".
- **Contratos H1-H7 del control plane.** H1 es el inventario con sus acceptance criteria, H2 el agent spec package, H3 el prompt package, H4 los verdicts, H5 el handoff, H6 el deliverable (`CLAUDE.md` tabla de Deliverables) y H7 el integration record.
  - `documentation/delivery/fase-4-HANDOFF.md:67,174`
  - `scripts/contract_verifier.py`, `scripts/acceptance_checks.py`
- **Skill SDD explícita.** `skills/spec-driven-workflow/SKILL.md` declara la "Iron Law: NO CODE WITHOUT AN APPROVED SPEC" y trae `spec_validator.py` y `test_extractor.py`.
- **Estándar normativo con matriz de trazabilidad.** `standards/swe-agentic-standard/spec/spec-01..06` y `conformance/traceability_matrix.md`.
- **Reglas numeradas y testables** en `context/architecture.md` (descrito así en `context/README.md`).
- **Success criteria** que deben volverse machine-checkable antes de asignar trabajo: `planning/harness-native-standards/plan-proposal.md:106-115`.

### 2.2 Qué decide "done"

Una cadena de conformidad al spec más un juicio adversarial más un humano. No un resultado observado en uso real.

1. **`success_predicate`**: "The spec's acceptance command exits with the declared code, and every scope row is delivered with no deviation" (`context/spawn-contract.md:103`).
2. **El padre re-ejecuta el acceptance command del spec**, nunca la lista que reporta el hijo (`context/spawn-contract.md:135`). Además deriva él mismo los archivos tocados, a partir de git y hashes (`:111-134`).
3. **Puntajes de validadores**: `loop_auditor >= 90`, HITL validator PASS y script linter (`CLAUDE.md`, Quality Gates 1-3; `scripts/validate_repo.py`).
4. **Veredicto de `cs-agent-security-auditor`** (`context/spawn-contract.md:136`).
5. **Gate humano** (`AGENTS.md`). El runner sale con exit 2 en un paso con `requires_approval` (`CLAUDE.md`, gate 4).
6. **El envelope**: `dod_rows` son exactamente los acceptance criteria del spec (`context/spawn-contract.md:169`).

### 2.3 Dónde el hub ya mide comportamiento o resultado

- **Trazas de agente.** `skills/agentic-system-architect/scripts/react_trace_analyzer.py` (docstring, líneas 1-30) detecta las patologías D1-D7 (loops, oscilación, cascadas de error, sobrecosto de budget, no convergencia) sobre trazas ReAct y da veredicto HEALTHY, DEGRADED o RUNAWAY. Es conductual, no conformidad.
- **Ledger y monitor.**
  - `scripts/workflow_monitor.py` es un dashboard TUI/web read-only sobre el ledger SQLite WAL.
  - `scripts/ledger_export.py` y `documentation/delivery/ledger-export.json` exportan el ledger.
  - `mcp_servers/sqlite_ledger_server.py` permite inspeccionarlo (`CLAUDE.md`).
- **Evals.**
  - `evals/README.md:44-51`: prompt evals con golden suites (`eval_runner.py`), fixtures que "prove every check can pass and can fail" y baselines append-only. Solo existe `evals/prompts/architect-orchestrator/`.
  - `evals/README.md:7-42` describe las rondas `iteration-N/` para skills, pero **no existe ninguna** (listado de `evals/`: solo `README.md` y `prompts/`).
- **SWE standard, spec-05.** `standards/swe-agentic-standard/spec/spec-05-benchmarking-evaluation-conformance.md` define un oráculo binario determinista (estado pre y post patch), Pass@1, Pass@k, Resolved@k, RegRate y auditoría forense de trayectorias, y prohíbe LLM-as-a-judge en código. Es el componente más "outcome-driven" del hub, pero es un spec sobre resultados, no una medición en marcha.
- **Pruebas de efecto, no de proceso.**
  - H7_Integration_Record: "The irreversible step must prove it happened" (`documentation/delivery/fase-4-HANDOFF.md:174-177`).
  - `team-retro-check` mide contra los 14 criterios del H1 aprobado y se negó a certificar el cierre (`:69-76`).
- **Niveles de evidencia en harness-native.** ENFORCED requiere una observación de primera mano (`planning/harness-native-standards/plan-proposal.md:158`, D-03; SC-2 en `:112`). Existe `phase-2/observation-plan.md`.

**Conclusión del mapa.** La estructura es SDD (manifest, spec, contratos, acceptance). Pero la capa de verificación ya derivó hacia **specs ejecutables con fail-closed**: criterios tipados en un vocabulario cerrado (`scripts/acceptance_checks.py:1-30`) y tipos de contrato sin verificador que ahora fallan (`scripts/contract_verifier.py:1132-1141`). La observación de comportamiento real (trazas, evals, telemetría) existe como herramienta, pero **no participa en la definición de "done"**.

## 3. Debilidades del hub relacionadas con spec vs. resultado

Cada una es una instancia interna de las críticas externas de "falsa sensación de control" y "verificar texto en vez de comportamiento".

1. **Gate validado en papel e ignorado en runtime (P0).** 11 pasos `requires_approval` y 8 `irreversible`. El HITL validator daba PASS, pero `workflow_runner.py` no leía el campo y despachaba el gate a un agente productor. El origen está en el spec: "HUMAN GATE" aparece 1 vez en 1.376 líneas de especificación. Ref: `documentation/delivery/fase-3-auditoria-premisas.md:14-31, 71-119`. Corregido después (CLAUDE.md, gate 4).
2. **Contratos validados por forma, no por criterio.** Un H2 con puntaje 80 se commiteó cuando su H1 exigía `--min-score 90`: "Nobody ran that criterion". Ref: `scripts/contract_verifier.py:3-13`.
3. **Criterios aprobados que nadie ejecutaba.** 14 criterios en prosa aprobados por un humano. Los componentes cerraron en verde fallando 10 de los 14, porque "Prose cannot be run". Ref: `scripts/acceptance_checks.py:3-11`.
4. **`loop_auditor` mide vocabulario.** Diez keywords sueltas sacaban 100, y un comentario HTML subió un spec real de 80 a 100. Dos archivos con 100 HARDENED fallaban 10 de 14 criterios. Ref: `documentation/delivery/fase-4-HANDOFF.md:148-150, 185-188`.
5. **Criterios insatisfacibles.** `security-audit` dio FAIL 6/6 ("No design could have passed"), y DEV-2 es autocontradictorio. Ref: `documentation/delivery/fase-4-HANDOFF.md:27-33, 101-105`.
6. **Checks literales que rechazan trabajo correcto.** DEV-4 y DEV-5: "Intent is present in all three; the declared checks fail". Y la advertencia: "a criterion that fails correct work teaches people to route around the gate". Ref: `documentation/delivery/fase-4-HANDOFF.md:111-123`.
7. **El ledger reformuló criterios más débiles** (DEV-7) y se auditó contra esa reformulación. Ref: `documentation/delivery/fase-4-HANDOFF.md:78-93`.
8. **Schemas que nunca llegaron a los productores.** 7 rechazos por estructura con contenido correcto. Un mensaje de rechazo falso produjo 0, 0, 0. Ref: `documentation/delivery/fase-4-HANDOFF.md:35-42, 200-202`.
9. **Un schema describe forma, no si la operación ocurrió.** `escaping_applied: const true` era verdadero aunque el escaping estuviera roto. Ref: `documentation/delivery/fase-4-HANDOFF.md:143-147, 224-227`.
10. **El envelope prueba forma, no verdad.** "an envelope that validates proves its shape, not the truth of the work". Ref: `context/spawn-contract.md:140-143`.
11. **Tipos de contrato sin verificador pasaban por defecto** (ahora fallan). Ref: `scripts/contract_verifier.py:1132-1141`.
12. **El paso irreversible no declaraba outputs**, así que "it ran" se leía como "it integrated". Ref: `documentation/delivery/fase-4-HANDOFF.md:174-177`.
13. **Criterio H3 mal aplicado.** Relevance y faithfulness son métricas de RAG y se exigían a todos los prompts. Ref: `documentation/delivery/architect-orchestrator-findings.md:124-137`.
14. **Budgets en unidades que nadie mide**, así que esos exit conditions no pueden dispararse. Ref: `documentation/delivery/architect-orchestrator-findings.md:139-152`.
15. **Un gate solo cubre lo que mira.** `validate_repo.py` dio PASS sin inspeccionar el runtime. Ref: `CLAUDE.md`, nota en Quality Gates.
16. **Se omitió la fase de observación en harness-native.**
    - D-40: "Phase 3 closes without observation… nothing is claimed ENFORCED" (`planning/harness-native-standards/plan-proposal.md:195`).
    - D-28 había aceptado como riesgo residual las red lines sin mecanismo nativo (`:183`).
    - Al-Tiket cumplía 1 de 67 filas de conformidad (`:66-70`).
17. **Reglas solo instruidas.** La atomicidad de skills no se verifica automáticamente y queda INSTRUCTED como riesgo residual. Ref: `planning/harness-native-standards/phase-2/design-core.md:96`.
18. **No existen rondas de eval de skills.** `evals/README.md` describe `iteration-N/`, pero no hay ninguna en disco.

## 4. UNVERIFIED

- Detalles de BMAD (verificación por story, versión actual, significado de la sigla): solo fuentes secundarias o mirrors.
- Mecánica exacta de aprobación entre fases en Kiro y cómo "Correctness" (property-based testing) se liga a los criterios EARS: las páginas fetcheadas no lo describen.
- Comandos `/clarify` y `/checklist` de Spec Kit: el `spec-driven.md` fetcheado no los menciona como comandos.
- Estado del Tessl Framework en 2026 y el pivot del registry: fuentes secundarias (CodeMySpec, Ry Walker).
- Textos de los blips de Thoughtworks de abril 2026 (OpenSpec, Spec Kit, "context rot"): vienen del resumen del buscador, no de un fetch directo.
- Fuentes de EDD (Braintrust, Fiddler, Arize, DeepEval) e Intent-Driven Development (Dev.to): no fetcheadas y sin fecha verificada.
- Que el SWE agentic standard cite flags del runner que no existen, y que consede-erp haya pasado los specs a git-ignored con purga (parecido a la "exit strategy" de Eisele): ambos datos salen solo del índice de memoria del usuario. No los verifiqué en disco.
- Nota lateral sin verificar contra la regla: `standards/swe-agentic-standard/spec/spec-05-*.md` está escrito en español. Puede chocar con la regla del repo "English + ASCII".

## 5. Envelope

```json
{"envelope_version":"1.0","work_item":"DISCOVERY-SDD-B","producer":"general-purpose (read-only research)","recipient":"cs-agentic-system-architect","phase_reached":1,"exit_condition_fired":"success_predicate","files_written":[],"tool_calls_used":43,"open_risks":[{"risk":"Several external SDD facts rest on secondary sources (BMAD, Tessl 2026 status, Thoughtworks Apr 2026 blip texts, EDD vendor posts); see UNVERIFIED list","severity":"MEDIUM","owner":"cs-agentic-system-architect"},{"risk":"Two hub facts come only from the user memory index, not disk (SWE standard citing nonexistent runner flags; consede-erp specs git-ignored and purged)","severity":"LOW","owner":"cs-agentic-system-architect"}]}
```