# HUB-AGT-941 - Consede ERP Business Analyst Agent, Pre-Dev Shaping Skill & Bridge Workflow

| Field | Value |
|---|---|
| Work item | `HUB-AGT-941` (`business-analyst-agent.md`, `pre-dev-shaping/SKILL.md`, `pre-dev-to-implementation-plan.md`, `architect-agent.md`, `pm-agent.md` under `ecosystems/_local/consede-erp/`) |
| Engagement / wave | `upstream-ai-standard` / `W4` (Product plane pilot on git-ignored `ecosystems/_local/consede-erp`) |
| Single owner | `cs-agent-designer` |
| Work class | `L` (new product-plane specialist agent + atomic skill + HITL bridge workflow + pairing updates) |
| Delegation reason | lane ownership (`agents/**`, `skills/**`, and `workflows/**` inside `ecosystems/_local/consede-erp/` belong to `cs-agent-designer` per `context/agent-lanes.md` section 5) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` approved at Gate G1 on `2026-12-08` |
| Phase authorized | `4` |
| Gated files | `ecosystems/_local/consede-erp/agentic/agents/business-analyst-agent.md`, `ecosystems/_local/consede-erp/agentic/skills/pre-dev-shaping/SKILL.md`, `ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md`, `ecosystems/_local/consede-erp/agentic/agents/architect-agent.md`, `ecosystems/_local/consede-erp/agentic/agents/pm-agent.md` (approved at Wave 4 Gate G1 on `2026-12-08`) |
| Depends on | `HUB-ARC-941` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls (`30` child + `10` parent verification), `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "(Recommended) Agregar 1 rol liviano dedicado al negocio/modelado funcional (p. ej. business-analyst-agent o product-modeler-agent) que trabaje en par con architect-agent (técnico/datos/C4/ADRs) y pm-agent (ADO Briefs/PBIs), manteniendo el presupuesto de contexto limpio y la frontera negocio vs código intacta"
> - `2026-12-07`, `grill-me Q2`

> "(Recommended) Pre-Dev emite el Design Package validado + artefactos puente listos para consumo (plan compilado para implementation-plans/, ADO Briefs limpios PBI+Task para pm-agent, borradores de ADR para architect-agent y checklist de criterios A# por slice), pero NO escribe directamente los agentic/specs/ de ejecución (eso sigue siendo exclusivo de tech-lead-agent al abrir cada ola/capa)"
> - `2026-12-07`, `grill-me Q4`

> "ok procede"
> - `2026-12-08`, `gate G1 (W4)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "Agregar 1 rol liviano dedicado al negocio/modelado funcional (p. ej. business-analyst-agent o product-modeler-agent) que trabaje en par con architect-agent (técnico/datos/C4/ADRs) y pm-agent (ADO Briefs/PBIs), manteniendo el presupuesto de contexto limpio" | Author `ecosystems/_local/consede-erp/agentic/agents/business-analyst-agent.md` (`100 HARDENED`, `CB1`-`CB6` compliant, no `agent_spawn`/ADO/DBeaver writes) plus surgical pairing updates to `architect-agent.md` and `pm-agent.md`. |
| S2 | "Pre-Dev emite el Design Package validado" | Author atomic `ecosystems/_local/consede-erp/agentic/skills/pre-dev-shaping/SKILL.md` (`0` cross-skill links) and `ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md` (`hitl_gate_validator` `PASS` + `CB7` F2 compliant, enforcing `AGENT-SPEC-BOUNDARY` and zero writes to `agentic/specs/ERP-*.md`). |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/agentic/agents/business-analyst-agent.md`
- `ecosystems/_local/consede-erp/agentic/skills/pre-dev-shaping/SKILL.md`
- `ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md`
- `ecosystems/_local/consede-erp/agentic/agents/architect-agent.md`
- `ecosystems/_local/consede-erp/agentic/agents/pm-agent.md`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars (`standards/`, `skills/`, `agents/`, `workflows/`, `scripts/`, `context/`, `tests/`, `.claude/`, `.agents/`, `docs/`), `consede-erp/AGENTS.md`, `consede-erp/agentic/context/**`, `consede-erp/agentic/tools/**`, `consede-erp/docs/design/**`, and any git write (`S1`).

## 2. Content

- **Pure ASCII, LF newlines, zero `../../` or `ecosystems/_local` strings inside every target file.** Read `consede-erp`'s `agentic/context/predev-charter.md`, `agentic/context/context-budget.md`, `agentic/context/spawn-contract.md`, `agentic/skills/subagent-briefing/assets/briefing-config.erp.json`, and lines around `## Context loads` / end of `architect-agent.md` and `pm-agent.md` first.
- **`ecosystems/_local/consede-erp/agentic/agents/business-analyst-agent.md`:**
  - Frontmatter matching `consede-erp` canon: `name: "business-analyst-agent"`, `role: "implementation"`, `tools: ["read", "search", "edit", "write", "shell"]` (NO `agent_spawn`, NO `mcp:ado:*`, NO `mcp:dbeaver:*`), `model_tier: "deep"`, `limits: {"max_turns": 50}`, `session_types: ["supervised"]`, `skills: ["skills/pre-dev-shaping"]`, `domain: "delivery"`.
  - Required headings (`briefing-config.erp.json` + `loop_auditor.py` `100 HARDENED`): `## Role & Expertise`, `## 5-Phase Protocol` (with write restriction to `agentic/specs/<id>/business-analyst-agent-report.md` in reading phases and `docs/design/**` + report in Phase 4), `## Exit Conditions` (all 6 canonical types matching `exit-condition-taxonomy.md`), `## Context loads` (`| Tier | Path | Sections | Lines | When |` passing `CB1`-`CB6` with exact line counts: `always` `AGENTS.md` `60`, `agentic/context/predev-charter.md` `57`, `agentic/context/ecosystem-overview.md` `213`, `agentic/context/workitem-lifecycle-and-adr-policy.md` `173`; `task` `agentic/context/project-dictionary.md` `all` `422`; `on-demand` `agentic/context/boards/` `-` `-`), `## Escalation`, `## Boundaries`, `## Output Contract` (ending with `business-analyst-agent-report.md` and JSON envelope with `recipient: "tech-lead-agent"`).
  - Enforces closed actor list from `03-redaccion-pbi.md`, `PBI_TECH_LEAK` guard, `AGENT-SPEC-BOUNDARY`, and zero ADO writes (`RL9`).
- **`ecosystems/_local/consede-erp/agentic/skills/pre-dev-shaping/SKILL.md`:**
  - Frontmatter (`name: "pre-dev-shaping"`, `version: "1.0.0"`, `description`, `type: "skill"`).
  - Documents `MODULE_ANCHOR` + `PRE_US_LOOP`, EARS + DDD + FSM + UI screen contracts + `EXP-PROBE`/`EXP-SPIKE`, `AI-DoR` gates, local offline CLIs (`py agentic/tools/design_package_validator.py ...`, `py agentic/tools/design_package_compiler.py ... --adapter consede-erp ...`, `py agentic/tools/predev_bench.py ...`), and zero cross-skill imports (`F1`).
- **`ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md`:**
  - First fenced `json` block satisfies `hitl_gate_validator.py` (`PASS`, `0` violations, R1-R6: explicit `type: "gate"` before irreversible `execute-exp-spike` and before `release-design-bridge`, non-null rollbacks, `escalation` object, final `type: "check"`) AND `context_budget_check.py` (`CB7` F2: every step has valid `"agent"` in `consede-erp` agents/`"human"` and `"reads"` citing only existing `agentic/...` paths, with `tech-lead-agent` steps reading ONLY T1 / `agentic/specs/`!). Note: for scripts not yet created (`HUB-TLG-941`), reference them in description prose or avoid citing nonexistent `agentic/tools/design_package_*.py` paths in `"reads"`!
- **`architect-agent.md` & `pm-agent.md`:**
  - Add an `on-demand` `## Context loads` row `| on-demand | agentic/context/predev-charter.md | all | 57 | consuming Pre-Dev Design Packages or Gate 1/Gate 2 compiled views |` and a concise pairing subsection (`docs/design/` consumption, zero `agentic/specs/` writes by Pre-Dev, preserving `100 HARDENED` & `RL9`/`ADR` ownership).
- Run `consede-erp` validators directly after edits (`loop_auditor.py --min-score 90`, `hitl_gate_validator.py`, `context_budget_check.py --root ecosystems/_local/consede-erp`).

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `business-analyst-agent.md`, `architect-agent.md`, and `pm-agent.md` score `>= 90` (`100 HARDENED`) and `context_budget_check.py --root ecosystems/_local/consede-erp --json` exits `0` | `loop_auditor.py` + `context_budget_check.py` exit `0` |
| A2 | `S2` | `pre-dev-to-implementation-plan.md` passes `hitl_gate_validator.py` (`"result": "PASS"`, `0` violations) and `pre-dev-shaping/SKILL.md` has `0` cross-skill deps | `hitl_gate_validator.py --json` exits `0` |
| A3 | `guard` | Zero new `RC1`-`RC5` findings on `HUB-ARC-941` + `HUB-AGT-941` files (`architect-agent.md:537` and `pm-agent.md:640` use `docs/design/**`; `ref_check.py --files predev-charter.md business-analyst-agent.md pre-dev-shaping/SKILL.md pre-dev-to-implementation-plan.md pm-agent.md` exits `0`); pure ASCII & LF verified | `ref_check.py` + Python ASCII/LF check exit `0` |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-AGT-941-obs.json` (parent runs `loop_auditor.py`, `hitl_gate_validator.py`, `context_budget_check.py`, `ref_check.py`) |

**Acceptance command:**

```bash
py ecosystems/_local/consede-erp/agentic/tools/context_budget_check.py --root ecosystems/_local/consede-erp --json
```

## 4. Rollback

Restore `architect-agent.md` and `pm-agent.md` from `.rollback/consede-erp-w4/` and delete `business-analyst-agent.md`, `agentic/skills/pre-dev-shaping/`, and `agentic/workflows/pre-dev-to-implementation-plan.md`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | `pre-dev-to-implementation-plan.md` fails `CB7` F2 by putting T2/T3 paths on `tech-lead-agent` steps or uncreated paths in `"reads"` | HIGH | Assign heavy reads to `business-analyst-agent` / `architect-agent`, keep `tech-lead-agent` `"reads"` strictly T1 / `agentic/specs/`, and verify via `context_budget_check.py` | `cs-agent-designer` |
| R2 | Forward refs in `agentic/` fail `ref_check.py` RC1 | MEDIUM | Keep `docs/design/` examples in prose cleanly or run `ref_check.py` verifying zero RC1-RC5 findings | `cs-agent-designer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |
| r2 | `2026-12-08` | Cycle 2: Cycle 1 hit 30/30 tool budget after passing A1 & A2; replace backticked `docs/design/` with `docs/design/**` at `architect-agent.md:537` and `pm-agent.md:640` and clarify A3 `ref_check` excludes pre-existing real-ERP `docs/adr/`/`src/`/`tests/` paths |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `ecosystems/_local/consede-erp/agentic/agents/business-analyst-agent.md`, `architect-agent.md`, `pm-agent.md`, `planning/upstream-ai-standard/audits/HUB-AGT-941-obs.json` | Authored `business-analyst-agent.md` (`100 HARDENED`, zero `agent_spawn`/`RL9` writes, `CB1`-`CB6` PASS) + surgical pairing updates to `architect-agent.md` and `pm-agent.md` (`100 HARDENED`) |
| S2 | `ecosystems/_local/consede-erp/agentic/skills/pre-dev-shaping/SKILL.md`, `ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md`, `planning/upstream-ai-standard/audits/HUB-AGT-941-obs.json` | Authored atomic `pre-dev-shaping/SKILL.md` (`0` cross-skill deps) and 12-step `pre-dev-to-implementation-plan.md` (`hitl_gate_validator` `PASS`, `CB7` F2 PASS, enforcing `AGENT-SPEC-BOUNDARY`) |

- Result: PASS (`HUB-AGT-941` verified in Cycle 2; pending `HUB-SEC-941` audit)
- Dispatches: 2/3 (`708b3085-45f2-4162-a0ca-9346f201e4c9` C1 budget stop after A1/A2; `d62fde2d-844d-400c-9470-5ad9f54fced0` C2 `success_predicate`)
- Checks: `handoff_envelope_validator.py` C2 PASS (`0` findings); pre/post git snapshot & hashes verified; `loop_auditor.py --min-score 90` `100 HARDENED` on all 3 agents; `context_budget_check.py` `PASS` (`0` findings); `hitl_gate_validator.py` `PASS` (`0` violations); `ref_check.py --files` `PASS` (`0` findings on new files + `pm-agent.md`); pure ASCII & LF verified -> `planning/upstream-ai-standard/audits/HUB-AGT-941-obs.json`
- Audit: PASS_WITH_RISKS (`planning/upstream-ai-standard/audits/HUB-SEC-941-verdict.md`; `0` CRITICAL, `0` HIGH, `1` MEDIUM `SEC-941-01`, `4` LOW `SEC-941-02..05`)
- Close reason: BA agent, Pre-Dev shaping skill, bridge workflow, and architect/pm pairing delivered and verified cleanly; queued for `HUB-TLG-941` and `HUB-SEC-941`
