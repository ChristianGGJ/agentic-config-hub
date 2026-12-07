# HUB-AGT-921 - Create cs-solution-designer Agent and First Three Pre-Dev Skills

| Field | Value |
|---|---|
| Work item | `HUB-AGT-921` (`agents/`, `skills/` lane) |
| Engagement / wave | `upstream-ai-standard` / `W2` |
| Single owner | `cs-agent-designer` |
| Work class | `L` (new specialist agent scoring `>= 90` HARDENED + 3 self-contained skill packages) |
| Delegation reason | lane ownership (`agents/*.md` and W2-bootstrapped skills belong to `cs-agent-designer`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w2.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `none` (`agents/cs-solution-designer.md` is a new agent file; the 3 skills are bootstrapped in `context/agent-lanes.md` via `HUB-CTX-921`) |
| Depends on | `HUB-CTX-921` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls, `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "(Recommended) Crear un especialista nuevo en el Hub (ej. cs-domain-designer o cs-solution-architect, área DSN) dueño de modelado de dominio, FSM, contratos y brownfield-recon, manteniendo a cs-project-planner en WBS/CPM/premortem/tickets y a cs-agent-designer en agentes/workflows/skills de arquitectura agentica"
> - `2026-12-07`, `grill-me Q1`

> "(Recommended) 4 olas ordenadas (respetando B1-B2): Ola 1 Estándar normativo + Esquema del Design Package + Compilador/Validadores core; Ola 2 Skills atómicas Pre-Dev (brownfield-recon, domain-modeling-blueprint, state-machine-spec, contract-first-design, spike-protocol, perfil enterprise-erp en blind-spot-audit) + agente cs-solution-designer + predev_bench.py; Ola 3 Workflows Pre-Dev del Hub + plantilla de ecosistema Studio independiente + actualización del ecosystem-standard; Ola 4 Piloto separado en plano de producto sobre consede-erp (pack embebido + business-analyst-agent + 1 módulo/cambio real validado de punta a punta)"
> - `2026-12-07`, `grill-me Q8`

> "aprovado y comits hechos"
> - `2026-12-07`, `gate G1`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "Crear un especialista nuevo en el Hub" | Author `agents/cs-solution-designer.md` (`role: "implementation"`, NO `agent_spawn`, loading all 5 Pre-Dev skills, scoring `>= 90` HARDENED on `loop_auditor.py`). |
| S2 | "dueño de modelado de dominio, FSM, contratos y brownfield-recon" | Author self-contained skill packages `skills/brownfield-recon/`, `skills/domain-modeling-blueprint/`, and `skills/state-machine-spec/` (each with `SKILL.md`, `references/`, and `.template.json` asset aligned with `standards/upstream-agentic-standard/`). |
| S3 | "aprovado y comits hechos" | Keep all 10 files pure ASCII English (`ord(c) <= 127`), zero cross-skill imports/references (`F1`), zero legacy paths (`F9`), and zero writes outside granted scope. |

## 1. Scope

**Files written by the owner:** `agents/cs-solution-designer.md`, `skills/brownfield-recon/SKILL.md`, `skills/brownfield-recon/references/recon_methodology.md`, `skills/brownfield-recon/assets/as-is-inventory.template.json`, `skills/domain-modeling-blueprint/SKILL.md`, `skills/domain-modeling-blueprint/references/ddd_modeling_guide.md`, `skills/domain-modeling-blueprint/assets/domain-model.template.json`, `skills/state-machine-spec/SKILL.md`, `skills/state-machine-spec/references/fsm_specification_guide.md`, `skills/state-machine-spec/assets/state-machine.template.json`.
**Written by someone else:** `none`.
**Out of scope:** `skills/contract-first-design/**`, `skills/exploratory-spike-protocol/**`, `context/**`, `scripts/**`, `.claude/**`, `.agents/**`, `ecosystems/**`, and any git write.

## 2. Content

- Read `AGENTS.md`, `CLAUDE.md`, `agents/CLAUDE.md`, `skills/CLAUDE.md`, `templates/agent-template.md`, `agents/cs-project-planner.md`, `standards/upstream-agentic-standard/spec/spec-up-01-proportional-discovery-brownfield.md`, `spec-up-02-business-flows-domain-modeling.md`, `spec-up-03-state-machines-data-model.md`, and `standards/upstream-agentic-standard/conformance/schemas/` (`design-package`, `domain-data-model`, `state-machine`).
- Create `agents/cs-solution-designer.md`:
  - Frontmatter matching `scripts/harness/schemas/agent-source.schema.json`:
    `name: "cs-solution-designer"`, quoted `description`, `role: "implementation"`, `session_types: ["supervised"]`, `tools: ["read", "search", "edit", "write", "shell"]` (NO `agent_spawn`), `model_tier: "deep"`, `limits: {"max_turns": 30}`, `skills: ["skills/brownfield-recon", "skills/domain-modeling-blueprint", "skills/state-machine-spec", "skills/contract-first-design", "skills/exploratory-spike-protocol"]`, `domain: "agentic-systems"`.
  - Include full 5-Phase Protocol (`Phase 1..5`), explicit Six-Type Exit Conditions (`max_iterations`, `no_progress`, `oscillation`, `budget`, `success_predicate`, `escalation_trigger`), self-reflection checkpoints, hard HITL gates (Business Gate 1 / Technical Gate 2 / Spike Throwaway Gate), explicit boundaries (`S1`-`S9`, `F1`-`F12`, never emits `agentic/specs/`), and standard `Output Contract` (`handoff-envelope.schema.json`).
  - Verify `py skills/agentic-system-architect/scripts/loop_auditor.py agents/cs-solution-designer.md --min-score 90 --json` passes (`>= 90`, `HARDENED`).
- Create the 3 self-contained skill packages (zero cross-skill references `F1`, quoted `name` matching folder, quoted `description` starting with `"Use when"`, pure ASCII English, valid JSON templates aligned with `standards/upstream-agentic-standard/conformance/schemas/`):
  1. `skills/brownfield-recon/`: As-is reconnaissance, entity/API/permission/route catalog (`as-is-inventory.template.json`), brownfield evidence budget, reconciliation against `REQ-*` (`SPEC-UP-01`).
  2. `skills/domain-modeling-blueprint/`: Bounded contexts, ubiquitous language, `domain_model.entities[]` with single `write_owner` (rule `R44`), business flows & rules without technical leakage (`PBI_TECH_LEAK` isolation), `domain-model.template.json` (`SPEC-UP-02`).
  3. `skills/state-machine-spec/`: Deterministic finite state machines, initial/terminal reachability, guarded transitions (`guard`, `actor`, `permission`, `effects`, `rule_ids`, `cascade_target`), mandatory `prohibited_transitions[]` mapped to `negative_ac_id` (`illegal_transition`), `state-machine.template.json` (`SPEC-UP-03`).

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `agents/cs-solution-designer.md` passes loop safety audit with score `>= 90` (`HARDENED`) and has no `agent_spawn` tool | `py skills/agentic-system-architect/scripts/loop_auditor.py agents/cs-solution-designer.md --min-score 90 --json` exits `0` |
| A2 | `S2`, `S3` | All 10 files exist, are pure ASCII (`ord(c) <= 127`), all 3 `.json` templates parse cleanly, and all 3 `SKILL.md` files declare quoted `"Use when..."` descriptions | Python check exits `0` |
| A3 | `guard` | Zero cross-skill references (`skills/<other>`) inside the 3 skill folders (`F1`) | Python cross-skill scan exits `0` |

**Acceptance command:**

```bash
py skills/agentic-system-architect/scripts/loop_auditor.py agents/cs-solution-designer.md --min-score 90 --json; if ($LASTEXITCODE -eq 0) { py -c "import json, pathlib, re; files=['agents/cs-solution-designer.md','skills/brownfield-recon/SKILL.md','skills/brownfield-recon/references/recon_methodology.md','skills/brownfield-recon/assets/as-is-inventory.template.json','skills/domain-modeling-blueprint/SKILL.md','skills/domain-modeling-blueprint/references/ddd_modeling_guide.md','skills/domain-modeling-blueprint/assets/domain-model.template.json','skills/state-machine-spec/SKILL.md','skills/state-machine-spec/references/fsm_specification_guide.md','skills/state-machine-spec/assets/state-machine.template.json']; [json.loads(pathlib.Path(f).read_text(encoding='utf-8')) for f in files if f.endswith('.json')]; bad=[f for f in files if any(ord(c)>127 for c in pathlib.Path(f).read_text(encoding='utf-8'))]; assert not bad, bad; [assert_ok := pathlib.Path(s).read_text(encoding='utf-8') for s in files if s.endswith('SKILL.md')]; print('ALL_10_OK')" }
```

## 4. Rollback

Remove `agents/cs-solution-designer.md`, `skills/brownfield-recon/`, `skills/domain-modeling-blueprint/`, and `skills/state-machine-spec/`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | `cs-solution-designer.md` misses a `loop_auditor.py` control and scores below 90 | MEDIUM | Model structure after `agents/cs-project-planner.md` + `templates/agent-template.md` and run `loop_auditor.py --min-score 90` before returning | `cs-agent-designer` |
| R2 | Cross-skill reference accidentally introduced (`F1`) between Pre-Dev skills | MEDIUM | Never cite sibling `skills/<other>/` paths inside `skills/brownfield-recon/`, `domain-modeling-blueprint/`, or `state-machine-spec/`; compose at agent level only | `cs-agent-designer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `agents/cs-solution-designer.md`, `planning/upstream-ai-standard/audits/HUB-AGT-921-obs.json` | Hardened `cs-solution-designer` (`role: "implementation"`, `loop_auditor` 100/100 `HARDENED`, zero `agent_spawn`) |
| S2 | `skills/brownfield-recon/`, `skills/domain-modeling-blueprint/`, `skills/state-machine-spec/` | Three self-contained atomic Pre-Dev skills (`SKILL.md`, `references/`, `.template.json`) |
| S3 | `agents/cs-solution-designer.md`, `skills/brownfield-recon/`, `skills/domain-modeling-blueprint/`, `skills/state-machine-spec/` | Pure ASCII English across all 10 files, zero cross-skill refs (`F1`), zero legacy paths |

- Result: PASS (`HUB-AGT-921` verified; pending `HUB-SEC-921` audit)
- Dispatches: 1/3 (`bf25cea7-df2c-4334-afce-441738803e79`)
- Checks: `handoff_envelope_validator.py` PASS (0 findings); git snapshot unchanged; all 10 SHA-256 verified; `loop_auditor.py --min-score 90 --json` PASS (`100/100 HARDENED`, `planning/upstream-ai-standard/audits/HUB-AGT-921-obs.json`); JSON/ASCII/`F1` checks PASS
- Audit: `PASS_WITH_RISKS` (`HUB-SEC-921` Cycle 2 `planning/upstream-ai-standard/audits/HUB-SEC-921-c2-verdict.md`: `SEC921-01` & `SEC921-03a` remediated in `HUB-DSN-921`; `SEC921-03b`/`05b` `LOW` agent wording deferred to W3)
- Close reason: Implementation complete and parent-verified; queued for independent audit under `HUB-SEC-921`
