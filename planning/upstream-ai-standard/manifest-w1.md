# Manifest: upstream-ai-standard W1 - Normative Standard & Core Design Package Engine (hub plane)

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `upstream-ai-standard`, wave `W1` (hub plane; boundaries B1-B2: zero writes under `ecosystems/`) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | `planning/upstream-ai-standard/scope.md` (2026-12-07) and `planning/upstream-ai-standard/blueprint.md` v0.1.0 |
| Gate G1 | `APPROVED 2026-12-07`, owner: `"ok procede con las recomendaciones"` (`Q-W1-1`..`Q-W1-4` option A; 6 work items incl. gated `scripts/validate_repo.py`; IDs `91x`; budget 5 planned + 2 reserve = 7 dispatches max, 550 calls warn at 440; `D-UP-05` option A joint `CONI`+`CONE` anchor, `CONI` loops first; `scope.md` kept untouched) |
| State | `CLOSED_APPROVED` (Wave 1 Final Gate approved 2026-12-07; Wave 1 git commits left to owner per S1) |

---

## 0a. Owner's words of record (verbatim, append-only)

Every quote in Section 0 of a work-item spec for this engagement must appear here verbatim (`standards/spec-lifecycle.md`). Appended, never edited.

| Date | Channel | Words |
|---|---|---|
| 2026-12-07 | chat (`scope.md`) | "Vamos a investigar una base para un estandar del desarrollo con IA, enfocado en el proceso inicial como diseño y modelado y todo lo que va antes del desarrollo ejecutado con los agentes de IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo" |
| 2026-12-07 | chat (`scope.md`) | "opcion C, interactua cada dev antes de comensar a desarrollar una historia de usuario, si el modulo de consiliaciones. genera un doc con el alcance y hasta ahi lo dejamos solo centremonos en definir bien el alcance" |
| 2026-12-07 | chat | "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo" |
| 2026-12-07 | chat | "Hay que agregar tambien el paradicma ampliado de Organic-Driven Development" |
| 2026-12-07 | chat (`/grill-me` init) | "/grill-me afinemos detalles, 1. si; 2. si empezamos con el perfil; 3. si desde el comienzo" |
| 2026-12-07 | `grill-me` Q1 | "(Recommended) Crear un especialista nuevo en el Hub (ej. cs-domain-designer o cs-solution-architect, área DSN) dueño de modelado de dominio, FSM, contratos y brownfield-recon, manteniendo a cs-project-planner en WBS/CPM/premortem/tickets y a cs-agent-designer en agentes/workflows/skills de arquitectura agentica" |
| 2026-12-07 | `grill-me` Q2 | "(Recommended) Agregar 1 rol liviano dedicado al negocio/modelado funcional (p. ej. business-analyst-agent o product-modeler-agent) que trabaje en par con architect-agent (técnico/datos/C4/ADRs) y pm-agent (ADO Briefs/PBIs), manteniendo el presupuesto de contexto limpio y la frontera negocio vs código intacta" |
| 2026-12-07 | `grill-me` Q3 | "(Recommended) Artefactos estructurados canónicos en JSON (requisitos/reglas, FSM, modelo de datos, contratos, slices) + un compilador determinístico stdlib que genera las vistas Markdown legibles para revisión humana (incluyendo el implementation-plan listo para consede-erp), con verificación anti-edición manual (como agent_compiler.py)" |
| 2026-12-07 | `grill-me` Q4 | "(Recommended) Pre-Dev emite el Design Package validado + artefactos puente listos para consumo (plan compilado para implementation-plans/, ADO Briefs limpios PBI+Task para pm-agent, borradores de ADR para architect-agent y checklist de criterios A# por slice), pero NO escribe directamente los agentic/specs/ de ejecución (eso sigue siendo exclusivo de tech-lead-agent al abrir cada ola/capa)" |
| 2026-12-07 | `grill-me` Q5 | "(Recommended) Contratos funcionales de pantalla estructurados en JSON (rutas, acciones visibles/habilitadas por estado FSM y permiso, estados obligatorios loading/empty/error/read-only/confirmación destructiva, pickers/dependencias y validaciones de formulario) + verificación de tokens/patrones existentes contra design-system.md (si falta un patrón nuevo, dispara design-change-proposal antes de implementar)" |
| 2026-12-07 | `grill-me` Q6 | "(Recommended) Dos modos acotados: (a) Read-only Probe (queries/inspección/lectura sin tocar código, sin gate extra si respeta evidence budget) y (b) Throwaway Code Spike (código descartable en carpeta scratch/worktree aislado con presupuesto de turnos y timebox, aprobado por humano; entrega solo un registro OBS-* inmutable que alimenta ADRs/diseño y el código del spike se descarta obligatoriamente antes de entrar a ejecución normativa)" |
| 2026-12-07 | `grill-me` Q7 | "(Recommended) Crear un módulo/script hermano offline (predev_bench.py) con el mismo contrato que friction_bench.py (sin puntaje compuesto, métricas separadas y n/a explícito) que mida: preguntas al dueño, rondas de revisión por gate, ítems POR DEFINIR bloqueantes, tasa de escalación S->M->L, defectos de diseño escapados a ejecución (post-handoff) y desviaciones de alcance — y enlazar ambos reportes para comparar Pre-Dev vs Ejecución en un mismo engagement" |
| 2026-12-07 | `grill-me` Q8 | "(Recommended) 4 olas ordenadas (respetando B1-B2): Ola 1 Estándar normativo + Esquema del Design Package + Compilador/Validadores core; Ola 2 Skills atómicas Pre-Dev (brownfield-recon, domain-modeling-blueprint, state-machine-spec, contract-first-design, spike-protocol, perfil enterprise-erp en blind-spot-audit) + agente cs-solution-designer + predev_bench.py; Ola 3 Workflows Pre-Dev del Hub + plantilla de ecosistema Studio independiente + actualización del ecosystem-standard; Ola 4 Piloto separado en plano de producto sobre consede-erp (pack embebido + business-analyst-agent + 1 módulo/cambio real validado de punta a punta)" |
| 2026-12-07 | chat | "ok procede" |
| 2026-12-07 | gate G1 | "ok procede con las recomendaciones" |
| 2026-12-07 | chat (W1 Final Gate) | "Confirmo, ejecuta los comits y procede con la Wave 2" |

---

## 1. Objective and exit condition

Deliver Wave 1 of `upstream-ai-standard` in the hub plane: ship the normative standard (`standards/upstream-agentic-standard/`), canonical JSON schemas, `enterprise-erp` domain profile, valid/invalid conformance fixtures, deterministic Design Package validator (`scripts/design_package_validator.py`), deterministic Markdown & bridge compiler with anti-manual-edit verification (`scripts/design_package_compiler.py`), and `scripts/validate_repo.py` gate integration -- preserving invariants I1-I8 and I-UP-01..I-UP-05.

`success_predicate`:
- Every W1 work item below is `PASS` (or `PASS_WITH_RISKS` accepted by the owner);
- `py scripts/validate_repo.py` exits `0`;
- `py -m unittest discover -s tests` exits `0`;
- `py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ skills/*/scripts/ --strict` reports `0` errors;
- Every new Python script (`design_package_validator.py`, `design_package_compiler.py`) supports `--help` and `--json` with ASCII-only stdout/stderr (`C1`-`C8`);
- Every `HUB-SEC-91*` verdict is `PASS` (or accepted `PASS_WITH_RISKS`) bound to the current `sha256` of every audited file;
- Diff against this approved manifest is empty (zero unapproved files touched, zero agent git writes).

---

## 2. Discovery facts (Phase 1, read-only, 2026-12-07)

- **Baseline is green.** `py scripts/validate_repo.py` exits `0` (`OVERALL (incl. script contract): PASS`): 117 Python files (`Errors: 0, Warnings: 57`), 6 hub agents at `100 (HARDENED)`, 19 workflows `PASS (Violations: 0)`, registration clean (`agent_compiler.py --check`), and sole `agent_spawn` holder `agents/cs-agentic-system-architect.md`.
- **Windows Python launcher:** `python` is not on PATH in this environment; `py` is the working Python CLI launcher. All verification commands in W1 specs use `py`.
- **Symmetry target under `standards/`:** `standards/swe-agentic-standard/` organizes normative docs into `context/wave1_sources_catalog.md`, `spec/spec-01..06-*.md`, and `conformance/` (`README.md`, `traceability_matrix.md`, `schemas/`, `tests/`). `standards/upstream-agentic-standard/` mirrors this layout.
- **`standards/CLAUDE.md` constraints:** currently lists `7 standards (5 folders, spec-lifecycle.md and ecosystem-standard.md)` at 183 lines (line 182), while enforcing `Max 200 lines per CLAUDE.md file` (line 93). Updating it in W1 must stay <= 200 lines and bump the count cleanly from `7` to `8`.
- **Lane & gate rules (`context/agent-lanes.md`):**
  - `standards/**` is inside `cs-agentic-system-architect`'s write lane (section 2); per `standards/ecosystem-standard.md` section 4, an item owned by the orchestrator is **never Class S** and must receive an independent verdict from `cs-agent-security-auditor` (`I2`).
  - `scripts/**` and `tests/**` belong to `cs-tooling-engineer` (sections 2 and 5).
  - `scripts/validate_repo.py` is a **gated path** (section 3): writing it requires an explicit named manifest row (`HUB-TLG-913` below) approved at Gate G1.
- **Concrete ERP failure evidence verified on disk:**
  - `ecosystems/_local/consede-erp/agentic/context/implementation-plans/purchase-order-redesign.md` contains live cross-section drift (Section 1 line 29 client revision 2026-07-20 vs. Section 2 line 52 and Section 3 line 93) plus an unvalidated inline assumption (line 34).
  - `planning/upstream-ai-standard/scope.md` documents `CONI` (Conciliacion de Ingresos) and `CONE` (Conciliacion de Egresos), `POR DEFINIR` blocking flows, multi-aggregate ownership collisions (`Disbursement.ClearReviewMark` vs. `ResultadoDelCruce` R-44), and non-CRUD workbench / `CompanyId = 0` UX requirements.

---

## 3. Work items (proposed, ID range `HUB-*-91x`)

Writing items run sequentially (never two writers in parallel). Work-item specs (`planning/upstream-ai-standard/specs/HUB-<AREA>-<NNN>.md`) are written by the orchestrator **only after Gate G1 approves this manifest**, and every child dispatch uses `skills/subagent-briefing/scripts/spawn_brief_builder.py` validated by `spawn_prompt_auditor.py --strict`.

| id | Owner | Work class | Scope (exact files) | Depends on | Acceptance (machine-checkable) |
|---|---|---|---|---|---|
| `HUB-ARC-911` | `cs-agentic-system-architect` | `L` (orchestrator-owned; never Class S) | `standards/upstream-agentic-standard/context/wave1_sources_catalog.md`, `standards/upstream-agentic-standard/spec/spec-up-01-proportional-discovery-brownfield.md`, `standards/upstream-agentic-standard/spec/spec-up-02-business-flows-domain-modeling.md`, `standards/upstream-agentic-standard/spec/spec-up-03-state-machines-data-model.md`, `standards/upstream-agentic-standard/spec/spec-up-04-ux-contracts-traceability.md`, `standards/upstream-agentic-standard/spec/spec-up-05-slicing-handoff-aidor.md`, `standards/upstream-agentic-standard/spec/spec-up-06-profiles-compilation-conformance.md`, `standards/upstream-agentic-standard/conformance/README.md`, `standards/upstream-agentic-standard/conformance/traceability_matrix.md`, `standards/upstream-agentic-standard/conformance/schemas/design-package.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/state-machine.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/domain-data-model.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/contracts-ui.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/aidor-report.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/profile.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/spike-record.schema.json`, `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`, `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json`, `standards/upstream-agentic-standard/conformance/tests/invalid/pbi-tech-leak.json`, `standards/upstream-agentic-standard/conformance/tests/invalid/fsm-deadend-and-missing-guard.json`, `standards/upstream-agentic-standard/conformance/tests/invalid/ownership-collision-r44.json`, `standards/upstream-agentic-standard/conformance/tests/invalid/pdf-rule-contradiction.json`, `standards/upstream-agentic-standard/conformance/tests/invalid/blocking-open-question.json`, `standards/CLAUDE.md` | Gate G1 | All 24 files present; every `.json` schema, profile, and fixture parses cleanly with `json.load`; `wave1_sources_catalog.md` cites URL and date for every external source; `spec-up-01..06` cover `U1`-`U6`, Two-Scale (`Module Domain Anchor` + `Developer Pre-US Loop`), 8 Expanded ODD mechanisms, `EXP->OBS` spikes, `S/M/L/IRREVERSIBLE` matrix, `I-UP-01..05`, and Closure; `standards/CLAUDE.md` lists `upstream-agentic-standard/`, updates count `7 -> 8`, and stays <= 200 lines; all files English & ASCII-only. |
| `HUB-SEC-911` | `cs-agent-security-auditor` | `L` | Verdict only (`planning/upstream-ai-standard/audits/HUB-SEC-911-verdict.md` via parent storage; auditor writes nothing in repo pillars) | `HUB-ARC-911` | Independent adversarial verdict (`PASS` or owner-accepted `PASS_WITH_RISKS`) over all 24 files of `HUB-ARC-911` verifying I1-I8 preservation, schema completeness, traceability matrix soundness, fixture validity, and citing exact `sha256` per audited file. |
| `HUB-TLG-911` | `cs-tooling-engineer` | `L` | `scripts/design_package_validator.py`, `tests/test_design_package_validator.py` | `HUB-SEC-911` | Python 3.8+ stdlib-only (`C1`-`C8`); supports `--help`, `--json`, `--profile <path>`, `--strict`; deterministically validates schema structure, `L1` verbatim intent chain, `POR DEFINIR` blocking gate, technical-leak detection in business/PBI nodes, FSM graph properties (reachability, non-terminal dead-ends, guard/actor/permission/effect completeness, multi-FSM cascades), unique DDD write-owner, UI screen contracts (`CompanyId = 0` aggregated read-only + `design_system_gap`), 100% traceability (including negative tests for illegal FSM transitions), and `enterprise-erp` profile rules; RED-first tests pass on `coni-minimal-design-package.json` and fail with specific error codes on all 5 invalid fixtures; `script_contract_linter.py --strict` 0 errors; `py -m unittest discover -s tests` exit 0. |
| `HUB-TLG-912` | `cs-tooling-engineer` | `L` | `scripts/design_package_compiler.py`, `tests/test_design_package_compiler.py` | `HUB-TLG-911` | Python 3.8+ stdlib-only (`C1`-`C8`); supports `--help`, `--json`, `--out <dir>`, `--adapter <generic|consede-erp>`, `--check`; compiles canonical Design Package JSON into `business-review.md` (zero technical identifiers), `technical-review.md` (auto-generated Mermaid C4/ERD/FSM diagrams), `implementation-plan.md`, bridge handoff artifacts (`ado-briefs/`, `adr-drafts/`, `slice-acceptance-checklist.md`; never emits `agentic/specs/`), and `compile-manifest.json` SHA-256 manifest; `--check` passes on clean output and fails (`exit 1`) on simulated manual Markdown edits; `script_contract_linter.py --strict` 0 errors; `py -m unittest discover -s tests` exit 0. |
| `HUB-TLG-913` | `cs-tooling-engineer` | `M` (gated path `scripts/validate_repo.py` named here per `agent-lanes.md` section 3) | `scripts/validate_repo.py`, `tests/test_validate_repo_gates.py` | `HUB-TLG-912` | Extends `scripts/validate_repo.py` to execute `standards/upstream-agentic-standard/` conformance checks (validates schemas & valid/invalid fixtures via `design_package_validator.py`, and smoke-compiles + `--check` verifies `coni-minimal-design-package.json` in a temp dir leaving the workspace clean); regression & negative gate tests added to `tests/test_validate_repo_gates.py`; `py scripts/validate_repo.py` exit 0; `script_contract_linter.py --strict` 0 errors; `py -m unittest discover -s tests` exit 0. |
| `HUB-SEC-912` | `cs-agent-security-auditor` | `L` | Verdict only (`planning/upstream-ai-standard/audits/HUB-SEC-912-verdict.md` via parent storage; auditor writes nothing) | `HUB-TLG-911`, `HUB-TLG-912`, `HUB-TLG-913` | Independent adversarial verdict over `design_package_validator.py`, `design_package_compiler.py`, `validate_repo.py`, and their `tests/` verifying `C1`-`C8`, anti-bypass resistance, no outbound network/LLM calls, no false-green gates, and exact `sha256` match across all audited files. |

**Execution sequence:**
`HUB-ARC-911 -> HUB-SEC-911 -> HUB-TLG-911 -> HUB-TLG-912 -> HUB-TLG-913 -> HUB-SEC-912 -> integration check -> W1 handoff`.

---

## 4. Out of W1 (explicit exclusions)

| Item | Target Wave / Reason |
|---|---|
| 5 Pre-Dev atomic skills (`brownfield-recon`, `domain-modeling-blueprint`, `state-machine-spec`, `contract-first-design`, `exploratory-spike-protocol`), `enterprise-erp` profile in `skills/blind-spot-audit/`, `agents/cs-solution-designer.md`, gated `context/agent-lanes.md` update + `agent_compiler.py` recompile, `scripts/predev_bench.py` | Wave 2 (`W2`, own manifest) |
| `workflows/idea-to-design-package.md`, `standards/ecosystem-standard.md` update, `ecosystem_scaffolder.py` support for standalone `pre-dev-design-studio` and embedded Pre-Dev Pack | Wave 3 (`W3`, own manifest) |
| Embedded Pre-Dev Pack in `ecosystems/_local/consede-erp` (`business-analyst-agent`, bridge workflow, `CONI`/`CONE` Reconciliations pilot, comparative `predev_bench.py` vs. `friction_bench.py` run) | Wave 4 (`W4`, separate product-plane manifest under boundaries B1-B2) |
| Any git commit, branch, tag, push, PR, or history modification | Excluded from agent execution (`I3` / S1); proposed as commit cuts in W1 Handoff for explicit per-action owner orders |

---

## 5. Questions for Gate G1 (Lossless Blocking Prompts)

1. **`Q-W1-1` (Scope & Gated Path):** Approve the 6 work items in Section 3 (`HUB-ARC-911`, `HUB-SEC-911`, `HUB-TLG-911`, `HUB-TLG-912`, `HUB-TLG-913`, `HUB-SEC-912`), including the explicit gated-path grant on `scripts/validate_repo.py` for `HUB-TLG-913`?
   - **Option A (Recommended):** Approve all 6 items as specified.
   - **Option B:** Modify scope or split/defer items before issuing specs.
2. **`Q-W1-2` (ID Range & Dispatch/Call Budget):** Approve ID range `HUB-*-91x` and Wave 1 budget of **5 planned child dispatches** (3 `cs-tooling-engineer` + 2 `cs-agent-security-auditor`; `HUB-ARC-911` executed directly by `cs-agentic-system-architect` in its `standards/` lane) plus **2 reserve dispatches** for audit remediation (7 dispatches max), with a **550 tool-call cap** (80% warning at 440 calls)?
   - **Option A (Recommended):** Approve budget (7 dispatches max / 550 calls, warning at 440).
   - **Option B:** Set a different dispatch or tool-call ceiling.
3. **`Q-W1-3` (Early `D-UP-05` Alignment for W4 Pilot Planning -- does not block W1):** For the eventual Wave 4 pilot on `consede-erp` Reconciliations, how should `CONI` and `CONE` be sequenced?
   - **Option A (Recommended):** Build a joint Reconciliations Module Domain Anchor covering `CONI` + `CONE` boundaries and shared write-ownership (`Banking`, `Invoices`, `Disbursements`, `Expenses`), then run the first `Developer Pre-US Loops` on `CONI` before `CONE`.
   - **Option B:** Run `CONI` and `CONE` User Story loops in parallel after the joint Module Anchor.
   - **Option C:** Scope W4 strictly to `CONI` only (defer `CONE` anchor).
4. **`Q-W1-4` (Status of `planning/upstream-ai-standard/scope.md`):** Keep `scope.md` intact and unmodified as the historical pre-Phase-2 scope record, superseded forward by `blueprint.md` and `manifest-w1.md`?
   - **Option A (Recommended):** Keep `scope.md` untouched.
   - **Option B:** Archive or annotate `scope.md`.

---

## 6. Rollback

Before `HUB-ARC-911` starts, the orchestrator snapshots every tracked file modified by W1 (`standards/CLAUDE.md`, `scripts/validate_repo.py`, `tests/test_validate_repo_gates.py`) into `planning/upstream-ai-standard/baseline-w1/` with SHA-256 hashes (`SHA256SUMS`).

- **To roll back W1 completely:**
  1. Restore the three tracked files from `planning/upstream-ai-standard/baseline-w1/` (or by owner's `git restore standards/CLAUDE.md scripts/validate_repo.py tests/test_validate_repo_gates.py`).
  2. Delete untracked new directories and files created in W1 (`standards/upstream-agentic-standard/`, `scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `planning/upstream-ai-standard/specs/`, `planning/upstream-ai-standard/audits/`).
  3. Re-run `py scripts/validate_repo.py` and `py -m unittest discover -s tests` to confirm clean return to baseline.
- No git writes are ever executed by any agent.

---

## 7. Risks & Mitigations

| ID | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Orchestrator-authored `HUB-ARC-911` (`standards/**`) introduces blind spots without independent check | HIGH | Mandatory `HUB-SEC-911` adversarial audit bound to `sha256` before any tooling item starts (`I2`). | cs-agent-security-auditor |
| R2 | `validate_repo.py` conformance integration checks only JSON syntax instead of semantic rejections (theme T1) | HIGH | `HUB-TLG-913` executes `design_package_validator.py` against both valid and all 5 adversarial invalid fixtures plus `--check` round-trip on compiler output, with negative tests in `test_validate_repo_gates.py`. | cs-tooling-engineer |
| R3 | Canonical JSON schemas become too complex or rigid for Class `M` / `Developer Pre-US Loop` authoring | MEDIUM | Schemas support explicit proportional required fields by `work_class` (`S`/`M`/`L`), validated by fixtures; real friction will be measured by `predev_bench.py` in W2/W4. | cs-agentic-system-architect |
| R4 | `standards/CLAUDE.md` exceeds its 200-line ceiling (currently 183 lines) | LOW | Keep W1 addition concise (<= 195 lines total) and verify line count in `HUB-ARC-911` acceptance. | cs-agentic-system-architect |
| R5 | Non-ASCII / Spanish domain strings in fixtures or compiler break Windows cp1252 (`C4`/`C7`/`C8`) | MEDIUM | All Hub W1 standards, schemas, scripts, and tests use English + ASCII; compiler and validator enforce UTF-8 file I/O with ASCII-safe stdout/stderr. | cs-tooling-engineer |

---

## 8. Shared Iteration Ledger

| Item | Owner | Class | State | Cycles | Verdict | Observation | Notes |
|---|---|---|---|---|---|---|---|
| `HUB-ARC-911` | `cs-agentic-system-architect` | `L` | `done` | 2/3 | `PASS_WITH_RISKS` | `exempt: standard` | `r3` verified `CONFIRMED-FIXED` (`SEC911-05`, `10(1)`, `11`) and `SEC912-01`/`04` closure paths updated (`audits/HUB-SEC-912-verdict.md`) |
| `HUB-SEC-911` | `cs-agent-security-auditor` | `L` | `done` | 2/3 | `PASS_WITH_RISKS` | `exempt: verdict` | `audits/HUB-SEC-911-verdict.md` (c1 `FAIL`) & `audits/HUB-SEC-911-c2-verdict.md` (c2 `PASS_WITH_RISKS`; residuals `CONFIRMED-FIXED` in `HUB-SEC-912`) |
| `HUB-TLG-911` | `cs-tooling-engineer` | `L` | `done` | 1/3 | `PASS_WITH_RISKS` | `coni-minimal-design-package.json` `--strict --json` -> `audits/HUB-TLG-911-obs.json` (exit `0`) | 20/20 unit tests + linter `--strict` PASS; SHA-256 verified; audited in `audits/HUB-SEC-912-verdict.md` (`SEC912-02..04` LOW to W2) |
| `HUB-TLG-912` | `cs-tooling-engineer` | `L` | `done` | 1/3 | `PASS_WITH_RISKS` | `coni-minimal-design-package.json` `--adapter consede-erp --check --json` -> `audits/HUB-TLG-912-obs.json` (exit `0`) | 8/8 unit tests + linter `--strict` PASS; SHA-256 verified; audited in `audits/HUB-SEC-912-verdict.md` (`SEC912-02` LOW to W2) |
| `HUB-TLG-913` | `cs-tooling-engineer` | `M` | `done` | 1/3 | `PASS_WITH_RISKS` | `py scripts/validate_repo.py --json` -> `audits/HUB-TLG-913-obs.json` (exit `0`) | 953/953 `unittest` + `validate_repo.py` + linter `--strict` PASS; SHA-256 verified; audited in `audits/HUB-SEC-912-verdict.md` (`SEC912-04` LOW to W2) |
| `HUB-SEC-912` | `cs-agent-security-auditor` | `L` | `done` | 1/3 | `PASS_WITH_RISKS` | `exempt: verdict` | `audits/HUB-SEC-912-verdict.md` (`0 CRITICAL/HIGH`, `SEC912-01` `MEDIUM` closed in W1 specs, `SEC912-02..04` `LOW` to W2) & `audits/HUB-SEC-912-evidence.md` (`D-HASH-1`) |
