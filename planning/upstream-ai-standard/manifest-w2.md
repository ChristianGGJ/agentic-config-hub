# Manifest: upstream-ai-standard W2 - Atomic Skills, cs-solution-designer, predev_bench.py & W1 Hardening (hub plane)

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `upstream-ai-standard`, wave `W2` (Hub development plane; boundaries B1-B2: zero writes under `ecosystems/`) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | `planning/upstream-ai-standard/blueprint.md` v0.1.0 and `planning/upstream-ai-standard/handoff-w1.md` (`SEC912-02`..`04` backlog) |
| Prerequisite | Wave 1 `manifest-w1.md` `CLOSED_APPROVED` (`2026-12-07`) |
| State | `CLOSED_APPROVED` (Final Gate approved 2026-12-07: "Listo vamos con Wave 3"; verified commits on main: `36cd53a`, `c65033b`, `486cb48`) |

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
| 2026-12-07 | gate G1 | "aprovado y comits hechos" |
| 2026-12-07 | chat (W2 Final Gate) | "Listo vamos con Wave 3" |

---

## 1. Discovery Evidence (read-only verification completed prior to Gate G1)

1. **Anti-duplication overlap check (`skills/agentic-system-architect/scripts/skill_overlap_check.py`, 41 existing skills, `threshold: 0.15`):**
   - `brownfield-recon` -> max overlap `0.050` (`slip-driven-replanning`), `flagged: false`
   - `domain-modeling-blueprint` -> max overlap `0.038` (`multi-llm-routing`), `flagged: false`
   - `state-machine-spec` -> max overlap `0.045` (`spec-driven-workflow`), `flagged: false`
   - `contract-first-design` -> max overlap `0.033` (`stakeholder-inference`), `flagged: false`
   - `exploratory-spike-protocol` -> max overlap `0.053` (`loop-engineering-mechanisms`), `flagged: false`
2. **`blind-spot-audit` profile loading (`skills/blind-spot-audit/scripts/coverage_gap_scanner.py`):**
   - Dynamically discovers every `*.json` under `--profiles` (`assets/profiles/`).
   - Supports profile-level `triggers` so `enterprise-erp.json` activates automatically only on ERP briefs/plans or explicitly via `--select enterprise-erp`, keeping all existing non-ERP sample reports unaffected.
3. **Bootstrap sequencing constraint (`skills/subagent-briefing/scripts/briefing_lib.py:347-349`):**
   - `spawn_brief_builder.py` validates granted `skills/<skill>/**` paths against `context/agent-lanes.md` section 4 (`Skill ownership`), and `cs-solution-designer` is not yet compiled or registered in the host runtime.
   - Therefore:
     - `HUB-CTX-921` updates `context/agent-lanes.md` first to register `cs-solution-designer` (`DSN`) in section 1, section 2, and section 5, while temporarily assigning section 4 ownership of the 5 new Pre-Dev skills to `cs-agent-designer` (with `Also loaded by: cs-solution-designer`) so `cs-agent-designer` can cleanly author all 5 skills under `HUB-AGT-921` and `HUB-AGT-922`.
     - `HUB-CTX-922` runs after `HUB-AGT-921`, `HUB-AGT-922`, `HUB-PLN-921`, `HUB-TLG-921`, and `HUB-TLG-922` complete: it transfers section 4 ownership of the 5 skills from `cs-agent-designer` to `cs-solution-designer`, updates `CLAUDE.md` status counts (`46 skills, 7 hardened agents`), and runs `py scripts/agent_compiler.py` (`--check` exit `0`).
4. **Repository conventions verified:**
   - Current git branch checked: `main` (per `CLAUDE.md` Git Workflow and `AGENTS.md` `S1`, agents execute zero git writes; owner executes commits/branches per action).
   - Active W1 scripts/tests have zero hardcoded `41 skills` or `6 agents` counts blocking W2 expansion.

---

## 2. Gated & Generated Paths Named for Gate G1 Approval

### Explicitly Gated Paths (`context/boundaries.md` F6 / `context/agent-lanes.md` section 3)

| Path | Writer | Approved Purpose in W2 |
|---|---|---|
| `context/agent-lanes.md` | `cs-agentic-system-architect` (`HUB-CTX-921`, `HUB-CTX-922`) | Register `cs-solution-designer` (area `DSN`, lane `planning/<engagement>/design/**`) in section 1/2/5, bootstrap W2 skill authoring via `cs-agent-designer`, then transfer section 4 ownership of the 5 Pre-Dev skills to `cs-solution-designer`. |
| `CLAUDE.md` | `cs-agentic-system-architect` (`HUB-CTX-922`) | Update status summary from `41 skills, 6 hardened agents` to `46 skills, 7 hardened agents`. |
| `scripts/validate_repo.py` | `cs-tooling-engineer` (`HUB-TLG-922`) | Add `SEC912-04` invalid-fixture `profile_sha256` assertion in `check_upstream_standard` and verify `scripts/predev_bench.py` compiles and passes `C1`-`C8`. |

### Generated Tooling Outputs (never hand-edited; run by owner/orchestrator tooling)

| Paths | Generator | Triggering Item |
|---|---|---|
| `.claude/agents/**`, `.claude/skills/**`, `.agents/**` | `py scripts/agent_compiler.py` | `HUB-CTX-922` |
| `docs/**`, `mkdocs.yml` | `py scripts/generate-docs.py` | `HUB-TLG-922` |

---

## 3. Work Items & Sequential Execution Plan

All writing children run strictly **sequentially** (zero concurrent writers on shared trees). Boundaries `B1`-`B2` remain strict: zero writes under `ecosystems/`. All new prose, schemas, scripts, tests, and docs MUST be pure ASCII English (`C1`-`C8`, `F7`).

| Order | Work Item | Owner | Class | Budget | Depends On | Scope Paths | Acceptance Summary |
|---|---|---|---|---|---|---|---|
| 1 | `HUB-CTX-921` | `cs-agentic-system-architect` | `L` | Orchestrator | `Gate G1` | `context/agent-lanes.md` (bootstrap) | Register `cs-solution-designer` (`DSN`), bump `context/agent-lanes.md` version cleanly, assign temporary W2 authoring ownership of the 5 new skills to `cs-agent-designer` (`Also loaded by: cs-solution-designer`). |
| 2 | `HUB-AGT-921` | `cs-agent-designer` | `L` | `40` calls | `HUB-CTX-921` | `agents/cs-solution-designer.md`, `skills/brownfield-recon/**`, `skills/domain-modeling-blueprint/**`, `skills/state-machine-spec/**` (excl. `*.py`) | Author `cs-solution-designer.md` (`role: "implementation"`, NO `agent_spawn`, `loop_auditor.py --min-score 90` HARDENED) + first 3 self-contained Pre-Dev skills (`SKILL.md`, `references/`, `assets/`; zero cross-skill refs). |
| 3 | `HUB-AGT-922` | `cs-agent-designer` | `L` | `40` calls | `HUB-AGT-921` | `skills/contract-first-design/**`, `skills/exploratory-spike-protocol/**` (excl. `*.py`), `agents/CLAUDE.md`, `skills/CLAUDE.md` | Author remaining 2 self-contained Pre-Dev skills (`SKILL.md`, `references/`, `assets/`; zero cross-skill refs) + update `agents/CLAUDE.md` / `skills/CLAUDE.md` only if any list/index requires registering `cs-solution-designer` or the 5 skills. |
| 4 | `HUB-PLN-921` | `cs-project-planner` | `M` | `40` calls | `HUB-CTX-921` | `skills/blind-spot-audit/assets/profiles/enterprise-erp.json`, `skills/blind-spot-audit/SKILL.md`, `skills/blind-spot-audit/README.md` | Author `enterprise-erp` blind-spot profile with ERP `triggers` (multi-tenancy, fiscal/ledger invariants, RBAC, backfill/migrations, reconciliation idempotency, UX aggregated-view/design-system gaps) + update docs; verified via `coverage_gap_scanner.py --profiles skills/blind-spot-audit/assets/profiles --select enterprise-erp --json` and non-ERP regression check. |
| 5 | `HUB-TLG-921` | `cs-tooling-engineer` | `L` | `40` calls | `Gate G1` | `scripts/predev_bench.py`, `tests/test_predev_bench.py` | Implement offline Python 3.8+ stdlib sibling to `scripts/friction_bench.py` (`C1`-`C8`, `--help`, `--json`, no composite score, explicit `n/a`, measuring discovery cycles, unresolved hot spots, AI-DoR first-pass rate, spike count & disposal rate, engagement correlation) + full `unittest` suite. |
| 6 | `HUB-TLG-922` | `cs-tooling-engineer` | `M` | `60` calls | `HUB-AGT-922`, `HUB-PLN-921`, `HUB-TLG-921` | `scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, `scripts/validate_repo.py` *(gated)*, `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_validate_repo_gates.py`, `docs/**`, `mkdocs.yml` | Remediate `HUB-SEC-912` `LOW` hardening (`SEC912-02`: `write_compiled_outputs` `os.path.commonpath` containment + `--out` `agentic/specs` guard + `\Z` validator ID regexes; `SEC912-03`: `validate_profile_rules` type validation + non-superseded `GlobalCatalog` ADR check; `SEC912-04`: `validate_repo.py` invalid-fixture `profile_sha256` assertion + `SCRIPT_CONTRACT_EXEMPT` symmetry), add tests, and run `py scripts/generate-docs.py --json`. |
| 7 | `HUB-CTX-922` | `cs-agentic-system-architect` | `M` | Orchestrator | `HUB-TLG-922` | `context/agent-lanes.md` *(gated)*, `CLAUDE.md` *(gated)*, `.claude/**`, `.agents/**` *(compiled)* | Transfer section 4 ownership of the 5 Pre-Dev skills from `cs-agent-designer` to `cs-solution-designer`, update `CLAUDE.md` counts (`46 skills, 7 hardened agents`), and run `py scripts/agent_compiler.py` (`--check` exit `0`). |
| 8 | `HUB-SEC-921` | `cs-agent-security-auditor` | `L` | `40` calls | `HUB-CTX-922` | Read-only (`none`) | Independent adversarial audit across `agents/cs-solution-designer.md`, all 5 new skills (F1 zero cross-skill refs, F9 no legacy paths, prompt-injection hygiene), `enterprise-erp.json` blind-spot profile, `context/agent-lanes.md`, `CLAUDE.md`, `scripts/predev_bench.py`, `SEC912-02..04` diffs, and `D-CLOSE-1` closures across all W2 specs. |

---

## 4. Budgets, Baselines & Rollback

- **Dispatch budget:** `6` planned child dispatches (`HUB-AGT-921`, `HUB-AGT-922`, `HUB-PLN-921`, `HUB-TLG-921`, `HUB-TLG-922`, `HUB-SEC-921`) + `2` reserve dispatches = `8` max dispatches (`500` tool calls total ceiling, warn at `400`). `HUB-CTX-921` and `HUB-CTX-922` are orchestrator-owned gated edits audited independently by `HUB-SEC-921`.
- **Pre-edit baseline (`planning/upstream-ai-standard/baseline-w2/`):** Captured before any Phase 4 edit in W2, storing exact byte copies and `SHA256SUMS` for `context/agent-lanes.md`, `CLAUDE.md`, `scripts/validate_repo.py`, `scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, `tests/test_validate_repo_gates.py`, `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `skills/blind-spot-audit/SKILL.md`, `skills/blind-spot-audit/README.md`, `agents/CLAUDE.md`, and `skills/CLAUDE.md`.
- **Rollback:** Delete newly added files (`agents/cs-solution-designer.md`, 5 new skill folders, `skills/blind-spot-audit/assets/profiles/enterprise-erp.json`, `scripts/predev_bench.py`, `tests/test_predev_bench.py`), restore modified files from `baseline-w2/`, and re-run `py scripts/agent_compiler.py` and `py scripts/generate-docs.py`.

---

## 5. Acceptance Gates (`success_predicate` for Wave 2)

Wave 2 closes and opens `W2 Final Gate` only when ALL of the following pass independently after the final edit:

1. `py skills/agentic-system-architect/scripts/loop_auditor.py agents/cs-solution-designer.md --min-score 90` exits `0` (`HARDENED`, score >= 90).
2. `py scripts/agent_compiler.py --check` exits `0` (`0` registration drift across `.claude/` and `.agents/`).
3. `py scripts/validate_repo.py` exits `0` (`OVERALL (incl. script contract): PASS`, including `cs-solution-designer.md`, `predev_bench.py`, `UPSTREAM STANDARD`).
4. `py scripts/script_contract_linter.py scripts/predev_bench.py tests/test_predev_bench.py scripts/design_package_validator.py scripts/design_package_compiler.py scripts/validate_repo.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_validate_repo_gates.py --strict` exits `0` with `0` errors and `0` warnings.
5. `py -m unittest discover -s tests` exits `0`.
6. Zero cross-skill dependencies (`F1`) verified across all 5 new skills, and `skills/blind-spot-audit/scripts/coverage_gap_scanner.py --profiles skills/blind-spot-audit/assets/profiles --select enterprise-erp --json` exits `0`.
7. `HUB-SEC-921` verdict stored verbatim at `planning/upstream-ai-standard/audits/HUB-SEC-921-verdict.md` with `PASS` (or `PASS_WITH_RISKS` with `LOW`-only items) bound to exact SHA-256 digests and `D-CLOSE-1` verification.

---

## 6. Shared Iteration Ledger (Orchestrator-Only Writer)

| Work Item | Owner | Class | State | Cycles | Audit Verdict | Observation | Notes |
|---|---|---|---|---|---|---|---|
| `HUB-CTX-921` | `cs-agentic-system-architect` | `L` | `done` | 0/3 | `PASS_WITH_RISKS` (0 findings on item) | `exempt: context` | Registered `cs-solution-designer` (`DSN`) + temp W2 skill ownership; `validate_repo.py` PASS; `HUB-SEC-921` c2 verified |
| `HUB-AGT-921` | `cs-agent-designer` | `L` | `done_with_low_risks` | 1/3 | `PASS_WITH_RISKS` (c2) | `loop_auditor.py` `100/100 HARDENED` -> `audits/HUB-AGT-921-obs.json` (exit `0`) | 10/10 files verified (`bf25cea7`); `SEC921-01`/`03a` fixed in `HUB-DSN-921`; `SEC921-03b`/`05b` `LOW` deferred to W3 |
| `HUB-AGT-922` | `cs-agent-designer` | `L` | `done` | 1/3 | `PASS_WITH_RISKS` (0 open findings) | `exempt: skill_guide` | 6/6 files verified (`78e73100`); `SEC921-01`/`03a` fixed in `HUB-DSN-921`; `skill_validator` `80.0 GOOD` |
| `HUB-PLN-921` | `cs-project-planner` | `M` | `done` | 1/3 | `PASS_WITH_RISKS` (0 findings on item) | `coverage_gap_scanner.py --select enterprise-erp` -> `audits/HUB-PLN-921-obs.json` (exit `0`) | 15 triggers + 7 ERP concerns + non-ERP regression verified (`1c469331`) |
| `HUB-TLG-921` | `cs-tooling-engineer` | `L` | `done` | 1/3 | `PASS_WITH_RISKS` (0 findings on item) | `predev_bench.py planning/upstream-ai-standard --json` -> `audits/HUB-TLG-921-obs.json` (exit `0`) | 11/11 unit tests + linter `--strict` (0 errors/0 warnings) (`15b57044`); full lines `1-892` audited |
| `HUB-TLG-922` | `cs-tooling-engineer` | `M` | `done_with_low_risks` | 1/3 | `PASS_WITH_RISKS` (c2) | `planning/upstream-ai-standard/audits/HUB-TLG-922-obs.json` | `SEC912-02..04` hardening + gated `scripts/validate_repo.py` (`45bb1d65`); `SEC921-02` `LOW` deferred to W3 |
| `HUB-CTX-922` | `cs-agentic-system-architect` | `M` | `done` | 0/3 | `PASS_WITH_RISKS` (0 findings on item) | `exempt: context` | Ownership handoff, `CLAUDE.md` counts (`17,32,258`), `agent_compiler.py` (`7` agents), `generate-docs.py` (`59` pages), `972` tests OK |
| `HUB-DSN-921` | `cs-solution-designer` | `M` | `done` | 1/3 | `PASS_WITH_RISKS` (`0` open findings) | `exempt: skill-docs` | Remediated `SEC921-01` (`AML.T0051`/`S2`/`F2`/`S6`) & `SEC921-03a` (`S4`) in 2 `SKILL.md` files (`2c66707c`) |
| `HUB-SEC-921` | `cs-agent-security-auditor` | `L` | `done_with_low_risks` | 2/3 | `PASS_WITH_RISKS` (c1 & c2) | `exempt: verdict` | Cycle 1 (`214adf04`, `1` MEDIUM + `4` LOW) + Cycle 2 (`bf094a13`, `0` CRITICAL/HIGH/MEDIUM, `3` deferred LOW to W3) |

---

## 7. Wave 2 Gate G1 Decision Requested from Owner

Awaiting explicit owner approval at **Wave 2 Gate G1** to:
1. Authorize edits to the 3 gated paths (`context/agent-lanes.md`, `CLAUDE.md`, `scripts/validate_repo.py`) and compiler/doc regeneration (`.claude/`, `.agents/`, `docs/`, `mkdocs.yml`).
2. Approve the 8 work items (`HUB-CTX-921` -> `HUB-AGT-921` -> `HUB-AGT-922` / `HUB-PLN-921` / `HUB-TLG-921` -> `HUB-TLG-922` -> `HUB-CTX-922` -> `HUB-SEC-921`) and `6 + 2 = 8` dispatch budget.
3. Authorize transitioning from Phase 2 `MANIFEST` (`AWAITING_GATE_G1`) to Phase 4 `IMPLEMENTATION`.
