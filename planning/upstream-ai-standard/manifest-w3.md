# Manifest: upstream-ai-standard W3 - Orchestration Workflows, Studio Template & Ecosystem Standard (hub plane)

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `upstream-ai-standard`, wave `W3` (Hub development plane; boundaries `B1`-`B2`: zero writes under `ecosystems/**`; zero agent git writes `S1`) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | `planning/upstream-ai-standard/blueprint.md` v0.1.0 and `planning/upstream-ai-standard/handoff-w2.md` (`SEC921-02`, `SEC921-03b`, `SEC921-05b` backlog) |
| Prerequisite | Wave 2 `manifest-w2.md` `CLOSED_APPROVED` (`2026-12-07`; commits on `main`: `36cd53a`, `c65033b`, `486cb48`) |
| State | `AWAITING_FINAL_GATE` (Phase 5 SELF-REVIEW & HANDOFF; Gate G1 approved 2026-12-07: "ok procede"; `HUB-SEC-931` `VERDICT: PASS`, 4/6 dispatches used) |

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
| 2026-12-07 | gate G1 (W3) | "ok procede" |

---

## 1. Discovery Evidence (read-only verification completed before Gate G1)

1. **Wave 2 commit history verified on `main` (`git log -5 --oneline`):**
   - `36cd53a` (`feat(pre-dev): add cs-solution-designer, 5 Pre-Dev skills, and enterprise-erp blind-spot profile`)
   - `c65033b` (`feat(pre-dev): add predev_bench CLI and harden design package gates`)
   - `486cb48` (`docs(upstream-standard): compile W2 agents, regenerate docs, and record W2 audits`)
2. **Existing `workflows/` inventory and gate rules:**
   - Existing files: `design-ecosystem.md`, `diagnose-runaway.md`, `gate-multiagent-workflow.md`, `harden-agent.md`, `project-planning-pipeline.md`, `team-development.md`, and `README.md`.
   - `workflows/README.md` (`lines 114-123`) indexes workflows via markdown table and validates its embedded JSON block; all workflows must pass `skills/agentic-system-architect/scripts/hitl_gate_validator.py --json` (`"result": "PASS"`, zero CRITICAL/HIGH violations under rules R1-R6).
3. **`standards/ecosystem-standard.md` (`v1.0.1`, 89 lines):**
   - Defines required portable ecosystem files (`MANIFEST.md`, `HANDOFF.md`, `context/operating-envelope.md`, `context/work-classes.md`), v1 vs harness-native layouts, `L1 -> S# -> A# -> dod_rows -> verdict` intent chain, work classes, 3-layer done, and `loop_auditor` / `hitl_gate_validator` gates.
   - Wave 3 adds Section 8 (`Upstream Pre-Development Modes`) defining portable templates and checks for `standard`, `pre-dev-studio`, and `pre-dev-pack` (keeping zero back-references into the hub, honoring `AGENT-SPEC-BOUNDARY`, and deferring harness-native promotion per Section 7).
4. **`skills/agentic-system-architect/scripts/ecosystem_scaffolder.py` & `assets/` (`478 lines`, `9` existing assets):**
   - Currently passes `script_contract_linter.py --strict` with `0` errors and `0` warnings.
   - Emits 12 default files (8 inline templates + 4 rendered from `assets/` via `__NAME__` substitution); `--dry-run`, `--pillars`, `--force` (preserving `MANIFEST.md` and `HANDOFF.md` byte for byte), and `--json` are covered by `tests/test_ecosystem_scaffolder.py` (`162 lines`).
   - Adding `--mode {standard,pre-dev-studio,pre-dev-pack}` defaulting to `standard` keeps 100% backwards compatibility with all existing tests and adds deterministic standalone Pre-Dev Studio and embedded Pre-Dev Pack scaffolding.
5. **Lane ownership (`context/agent-lanes.md` sections 3-5) & clean working tree check:**
   - `standards/**`, `workflows/README.md` (documentation/standard lane), and `agent_compiler.py` / `generate-docs.py` runs belong to `cs-agentic-system-architect`.
   - `workflows/idea-to-design-package.md`, `agents/cs-solution-designer.md`, and non-Python files under `skills/agentic-system-architect/` (`assets/**`, `SKILL.md`) belong to `cs-agent-designer`.
   - `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`, `scripts/design_package_compiler.py`, `tests/test_ecosystem_scaffolder.py`, and `tests/test_design_package_compiler.py` belong to `cs-tooling-engineer`.
   - Pre-edit check confirmed `0` uncommitted changes across all 8 existing Wave 3 target files; pre-edit backups are saved in `planning/upstream-ai-standard/baseline-w3/` with verified `SHA256SUMS`.

---

## 2. Work Items, Sequencing & Budget (`6` items, `4 + 2 = 6` dispatches)

All writers run sequentially (`HUB-ARC-931` -> `HUB-AGT-931` -> `HUB-AGT-932` -> `HUB-TLG-931` -> `HUB-CTX-931` -> `HUB-SEC-931`) so no two items ever touch the same file at the same time.

| Work Item | Owner | Class | Dispatches | Scope & Primary Deliverables | Acceptance / Observation |
|---|---|---|---|---|---|
| `HUB-ARC-931` | `cs-agentic-system-architect` | `L` | 0 | Update `standards/ecosystem-standard.md` (`v1.1.0`, Section 8 `Upstream Pre-Development Modes`: `standard`, `pre-dev-studio`, `pre-dev-pack`, `AGENT-SPEC-BOUNDARY`, `AI-DoR` checks, portable zero hub refs) + update `workflows/README.md` Workflow Index (`idea-to-design-package.md`, `project-planning-pipeline.md`). | ASCII check PASS; `hitl_gate_validator.py workflows/README.md --json` `"result": "PASS"`; `exempt: standard_and_docs` |
| `HUB-AGT-931` | `cs-agent-designer` | `L` | 1 | Author `workflows/idea-to-design-package.md` (Hub GPD Pre-Dev workflow: `MODULE_ANCHOR` + `PRE_US_LOOP`, proportional triage `S`/`M`/`L`/`IRREVERSIBLE`, bounded brownfield recon, optional human-gated `EXP-SPIKE`, Business Gate 1 & Technical Gate 2, R1-R6 PASS) + resolve W2 deferred LOW items `SEC921-03b` & `SEC921-05b` in `agents/cs-solution-designer.md`. | `hitl_gate_validator.py workflows/idea-to-design-package.md --json` PASS (`0` violations); `loop_auditor.py agents/cs-solution-designer.md --min-score 90 --json` `>= 90 HARDENED` (`audits/HUB-AGT-931-obs.json`) |
| `HUB-AGT-932` | `cs-agent-designer` | `L` | 1 | Author 5 portable, pure-ASCII templates under `skills/agentic-system-architect/assets/` (`predev-charter-template.md`, `predev-solution-designer-template.md`, `predev-business-analyst-template.md`, `predev-workflow-template.md`, `predev-design-readme-template.md`) + document `--mode` in `skills/agentic-system-architect/SKILL.md`. | `skill_validator.py skills/agentic-system-architect --json` PASS; `loop_auditor` & `hitl_gate_validator` PASS on agent/workflow templates; ASCII & zero `../../` back-refs (`exempt: skill_templates`) |
| `HUB-TLG-931` | `cs-tooling-engineer` | `L` | 1 | Extend `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py` with `--mode {standard,pre-dev-studio,pre-dev-pack}` (default `standard` backwards-compatible); resolve W2 deferred LOW `SEC921-02` (`os.path.realpath` symlink/junction rejection inside `out_dir` + block `--out planning/*/specs` in `scripts/design_package_compiler.py`); add unit tests in `tests/test_ecosystem_scaffolder.py` & `tests/test_design_package_compiler.py`. | `unittest` on both test modules PASS; `script_contract_linter.py --strict` 0 errors/0 warnings; real OS-temp scratch scaffold observation for both `pre-dev-studio` and `pre-dev-pack` (`loop_auditor >= 90` + `hitl_gate_validator` PASS -> `audits/HUB-TLG-931-obs.json`) |
| `HUB-CTX-931` | `cs-agentic-system-architect` | `M` | 0 | Run `agent_compiler.py` (`--check` 0 drift across 7 agents) + `generate-docs.py --json`, then verify `py scripts/validate_repo.py` (`OVERALL PASS` saved at `audits/HUB-CTX-931-obs.json`), `script_contract_linter.py --strict`, and full `py -m unittest discover -s tests`. | `agent_compiler.py --check` exit `0`; `validate_repo.py` exit `0`; full `unittest discover -s tests` exit `0` |
| `HUB-SEC-931` | `cs-agent-security-auditor` | `L` | 1 | Independent Phase 1 read-only audit of all Wave 3 deliverables bound to SHA-256 digests (`HUB-SEC-931-files.txt`), verifying `SEC921-02`/`03b`/`05b` closure, `D-CLOSE-1` across all W3 specs, portability (zero hub back-refs in generated ecosystems), and scratch cleanup (`0` repo leftovers). | Verbatim verdict `PASS` (or `PASS_WITH_RISKS` LOW-only) saved at `audits/HUB-SEC-931-verdict.md`; valid Phase 1 envelope |

- **Dispatch budget:** `4` nominal child dispatches (`HUB-AGT-931`, `HUB-AGT-932`, `HUB-TLG-931`, `HUB-SEC-931`) + `2` reserve = `6` maximum dispatches.

---

## 3. File Inventory & Explicit Non-Goals

### Files to Create or Modify (Hub Development Plane Only)

- **Modified:**
  - `standards/ecosystem-standard.md` (`HUB-ARC-931`)
  - `workflows/README.md` (`HUB-ARC-931`)
  - `agents/cs-solution-designer.md` (`HUB-AGT-931`, resolving `SEC921-03b` & `SEC921-05b`)
  - `skills/agentic-system-architect/SKILL.md` (`HUB-AGT-932`)
  - `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py` (`HUB-TLG-931`)
  - `scripts/design_package_compiler.py` (`HUB-TLG-931`, resolving `SEC921-02`)
  - `tests/test_ecosystem_scaffolder.py` (`HUB-TLG-931`)
  - `tests/test_design_package_compiler.py` (`HUB-TLG-931`)
- **Created:**
  - `workflows/idea-to-design-package.md` (`HUB-AGT-931`)
  - `skills/agentic-system-architect/assets/predev-charter-template.md` (`HUB-AGT-932`)
  - `skills/agentic-system-architect/assets/predev-solution-designer-template.md` (`HUB-AGT-932`)
  - `skills/agentic-system-architect/assets/predev-business-analyst-template.md` (`HUB-AGT-932`)
  - `skills/agentic-system-architect/assets/predev-workflow-template.md` (`HUB-AGT-932`)
  - `skills/agentic-system-architect/assets/predev-design-readme-template.md` (`HUB-AGT-932`)
  - `planning/upstream-ai-standard/specs/HUB-*.md` & `planning/upstream-ai-standard/audits/HUB-*`
- **Compiled / Regenerated by Orchestrator (`HUB-CTX-931`):**
  - `.claude/**`, `.agents/**`, `planning/hub-orchestration/compile-report.json` (`agent_compiler.py`)
  - `docs/**`, `mkdocs.yml` *(if updated by `generate-docs.py`)*

### Explicit Non-Goals (Out of Scope in Wave 3)

- Zero writes under `ecosystems/**` (`ecosystems/_local/consede-erp/**` is Wave 4 under its own product manifest).
- Zero edits to `context/**` (`context/agent-lanes.md` already supports Wave 3 lanes).
- Zero git writes by any agent (`S1`); owner runs all commits at Wave 3 Final Gate.
- Zero harness-native `agentic/` compiler/scaffolder promotion (`standards/ecosystem-standard.md` Section 7 remains untouched per D-29).

---

## 4. Risks & Rollback

| ID | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| W3-R1 | `--mode` additions in `ecosystem_scaffolder.py` break existing `--dry-run`, `--pillars`, `--force`, or 12-file assertions | MEDIUM | Default `--mode` to `standard` preserving identical 12-file behavior and verify all existing `test_ecosystem_scaffolder.py` tests pass | `cs-tooling-engineer` |
| W3-R2 | Embedded agent/workflow templates generated for `pre-dev-studio` / `pre-dev-pack` score `< 90` or fail `hitl_gate_validator` R1-R6 | HIGH | Pre-audit generated templates in `HUB-AGT-932` and run real scratch scaffold gate observation (`loop_auditor >= 90` + `hitl_gate_validator` PASS) in `HUB-TLG-931` | `cs-agent-designer` / `cs-tooling-engineer` |
| W3-R3 | Windows junction / symlink check in `design_package_compiler.py` (`SEC921-02`) breaks normal OS temp paths on Windows | MEDIUM | Normalize with `os.path.realpath` on both `out_dir` and target, check `os.path.commonpath`, and reject symlinks inside `out_dir` without blocking temp dir symlinks above root | `cs-tooling-engineer` |
| W3-R4 | Non-ASCII or parent back-references (`../../`) leak into portable ecosystem templates | LOW | Enforce ASCII and `../../` assertions in `test_ecosystem_scaffolder.py` across all 3 scaffold modes | `cs-tooling-engineer` |

**Rollback:** Every pre-existing Wave 3 target file has a SHA-256-verified backup in `planning/upstream-ai-standard/baseline-w3/` (`SHA256SUMS`). Reverting Wave 3 restores those 8 files, deletes `workflows/idea-to-design-package.md` and the 5 new `predev-*.md` templates, and re-runs `agent_compiler.py` and `generate-docs.py`.

---

## 5. Shared Iteration Ledger (Orchestrator-Only Writer)

| Work Item | Owner | Class | State | Cycles | Audit Verdict | Observation | Notes |
|---|---|---|---|---|---|---|---|
| `HUB-ARC-931` | `cs-agentic-system-architect` | `L` | `closed_pass` | 0/3 | `PASS` (`HUB-SEC-931-verdict.md`) | `exempt: standard_and_docs` | `standards/ecosystem-standard.md` v1.1.0 + `workflows/README.md` index (`hitl_gate_validator` `PASS`); LOW `SEC931-02` |
| `HUB-AGT-931` | `cs-agent-designer` | `L` | `closed_pass` | 1/3 | `PASS` (`HUB-SEC-931-verdict.md`) | `planning/upstream-ai-standard/audits/HUB-AGT-931-obs.json` | `workflows/idea-to-design-package.md` (`PASS`, `13` steps) + `agents/cs-solution-designer.md` (`100 HARDENED`, `SEC921-03b`/`05b` `CONFIRMED-FIXED`) (`880861d3`) |
| `HUB-AGT-932` | `cs-agent-designer` | `L` | `closed_pass` | 1/3 | `PASS` (`HUB-SEC-931-verdict.md`) | `exempt: skill_templates` | 5 `predev-*.md` templates (`100 HARDENED`, `PASS` workflow) + `SKILL.md` (`97.7 EXCELLENT`, zero `../../`) (`d01e2067`) |
| `HUB-TLG-931` | `cs-tooling-engineer` | `L` | `closed_pass` | 1/3 | `PASS` (`HUB-SEC-931-verdict.md`) | `planning/upstream-ai-standard/audits/HUB-TLG-931-obs.json` | `ecosystem_scaffolder.py --mode` + `SEC921-02` `CONFIRMED-FIXED` + `32` tests + scratch gate obs (`a9f2b94a`); LOWs `SEC931-01`/`03` |
| `HUB-CTX-931` | `cs-agentic-system-architect` | `M` | `closed_pass` | 0/3 | `PASS` (`HUB-SEC-931-verdict.md`) | `exempt: context` | Compiled `7` agents (`0` drift) + `docs/` (`59` pages) + `validate_repo.py` `PASS` + `980` tests `OK` -> `audits/HUB-CTX-931-obs.json` |
| `HUB-SEC-931` | `cs-agent-security-auditor` | `L` | `closed_pass` | 1/3 | `PASS` (`HUB-SEC-931-verdict.md`) | `exempt: verdict` | Independent Phase 1 audit (`5052f0a7`): `0` CRITICAL/HIGH/MEDIUM, `4` non-blocking LOWs (`SEC931-01`..`04`), `D-CLOSE-1` verified |

---

## 6. Wave 3 Gate G1 (Approved) & Final Gate Closure Status

Wave 3 Gate G1 was approved by the owner on `2026-12-07` (`"ok procede"`). All 6 work items completed (`closed_pass`), `4/6` dispatches used (`2` reserve unused), independent audit `planning/upstream-ai-standard/audits/HUB-SEC-931-verdict.md` returned `VERDICT: PASS` (`0` CRITICAL/HIGH/MEDIUM, `4` non-blocking LOW backlog items `SEC931-01`..`04`), and `planning/upstream-ai-standard/handoff-w3.md` awaits the owner's manual Wave 3 commits and Wave 4 Gate decision.
3. Transition Wave 3 from Phase 2 `MANIFEST` (`AWAITING_GATE_G1`) to Phase 4 `IMPLEMENTATION`.
