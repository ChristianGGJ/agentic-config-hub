# HUB-AGT-942 - Align Agent Frontmatter Skills and Workflow Step Description (SEC-941-03b/c)

| Field | Value |
|---|---|
| Work item | `HUB-AGT-942` (`architect-agent.md`, `pm-agent.md`, `pre-dev-to-implementation-plan.md` under `ecosystems/_local/consede-erp/agentic/`) |
| Engagement / wave | `upstream-ai-standard` / `W4.1` |
| Single owner | `cs-agent-designer` |
| Work class | `M` (surgical remediation of `HUB-SEC-941` findings `SEC-941-03b` and `SEC-941-03c`) |
| Delegation reason | lane ownership (`ecosystems/_local/consede-erp/agentic/agents/**` and `workflows/**` belong to `cs-agent-designer` per `planning/upstream-ai-standard/lanes-w4-product.md`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.1.md` (`"commits hechos, procede con 4.1"`, `2026-12-08`) |
| Phase authorized | `4` |
| Gated files | `ecosystems/_local/consede-erp/agentic/agents/architect-agent.md`, `ecosystems/_local/consede-erp/agentic/agents/pm-agent.md`, `ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md` |
| Depends on | `HUB-ARC-942` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls (`30` child + `10` parent verification), `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "commits hechos, procede con 4.1"
> - `2026-12-08`, `chat (W4 Final Gate)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "commits hechos, procede con 4.1" | Remediate `HUB-SEC-941` finding `SEC-941-03b` (add `"skills/pre-dev-shaping"` to `skills:` frontmatter in `architect-agent.md:10` and `pm-agent.md:9`) and `SEC-941-03c` (clarify `shape-technical-package` in `pre-dev-to-implementation-plan.md:151-154` so `architect-agent` returns technical proposals in its report and writes ONLY ADR drafts under `docs/modules/<module>/adr/`, removing `"technical package overlays"` from rollback). |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/agentic/agents/architect-agent.md`
- `ecosystems/_local/consede-erp/agentic/agents/pm-agent.md`
- `ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars, `.claude/**`, `agentic/context/**`, `agentic/tools/**`, `docs/design/**`, `agentic/specs/**`, any git write (`S1`).

## 2. Content

- **Pure ASCII (`ord <= 127`) and LF (`\n`) endings on all 3 edited files.**
- **1. `ecosystems/_local/consede-erp/agentic/agents/architect-agent.md`:**
  - At line `10`, update `skills: ["skills/clean-arch-architecture"]` to `skills: ["skills/clean-arch-architecture", "skills/pre-dev-shaping"]` (matching `agentic/context/spawn-contract.md:409`). Keep all loop-engineering / HITL gates intact (`100 HARDENED`).
- **2. `ecosystems/_local/consede-erp/agentic/agents/pm-agent.md`:**
  - At line `9`, update `skills: ["skills/azure-devops-pm"]` to `skills: ["skills/azure-devops-pm", "skills/pre-dev-shaping"]` (matching `agentic/context/spawn-contract.md:409`). Keep all loop-engineering / `REJECTION RULE` gates intact (`100 HARDENED`).
- **3. `ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md`:**
  - Update step `shape-technical-package` (`lines 151-154`) so `description` states clearly that `architect-agent` supplies technical proposals via its report (consumed into the Design Package by `business-analyst-agent`) and writes ONLY ADR drafts under `docs/modules/<module>/adr/` (`spawn-contract.md:305`), and update `rollback` to `"Revert or delete new uncommitted ADR draft files under docs/modules/<module>/adr/; zero docs/design/**, src/**, or agentic/specs/ERP-*.md touched."` (removing `"technical package overlays"`).
- **Mandatory self-checks before returning:**
  - `py -B ecosystems/_local/consede-erp/agentic/tools/loop_auditor.py ecosystems/_local/consede-erp/agentic/agents/architect-agent.md --min-score 90 --json` (`100`)
  - `py -B ecosystems/_local/consede-erp/agentic/tools/loop_auditor.py ecosystems/_local/consede-erp/agentic/agents/pm-agent.md --min-score 90 --json` (`100`)
  - `py -B ecosystems/_local/consede-erp/agentic/tools/hitl_gate_validator.py ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md --json` (`PASS`)
  - `py -B ecosystems/_local/consede-erp/agentic/tools/context_budget_check.py --root ecosystems/_local/consede-erp --json` (`PASS`)
  - `py -B ecosystems/_local/consede-erp/agentic/tools/ref_check.py --root ecosystems/_local/consede-erp --files agentic/agents/pm-agent.md agentic/workflows/pre-dev-to-implementation-plan.md --json` (`exit 0`)

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `architect-agent.md` & `pm-agent.md` include `"skills/pre-dev-shaping"` in frontmatter `skills:` (`loop_auditor` `100`), `pre-dev-to-implementation-plan.md` removes `"technical package overlays"` (`hitl_gate_validator` `PASS`), `context_budget_check.py` `PASS`, `ref_check.py` `0` on `pm-agent.md` & workflow, pure ASCII + LF | Gates & Python check exit `0` |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-AGT-942-obs.json` |

**Acceptance command:**

```bash
py -B ecosystems/_local/consede-erp/agentic/tools/context_budget_check.py --root ecosystems/_local/consede-erp --json
```

## 4. Rollback

Revert the 3 edited lines in `architect-agent.md`, `pm-agent.md`, and `pre-dev-to-implementation-plan.md`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Windows CRLF or context budget regression | LOW | Normalize LF on the 3 files and run `context_budget_check.py` | `cs-agent-designer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `ecosystems/_local/consede-erp/agentic/agents/{architect-agent.md,pm-agent.md}`, `agentic/workflows/pre-dev-to-implementation-plan.md`, `planning/upstream-ai-standard/audits/HUB-AGT-942-obs.json` | Added `"skills/pre-dev-shaping"` to `architect-agent.md:10` and `pm-agent.md:9` (`100 HARDENED`), clarified `shape-technical-package` (`lines 151-154`) removing `"technical package overlays"` (`hitl_gate_validator` `PASS`, `12` steps), pure ASCII LF |

- Result: PASS (`done_pending_sec942`)
- Dispatches: 1/1 (`27b11959-d0dd-4e1b-933c-68cd81c8c4dc`, Phase 4 `success_predicate`; `handoff_envelope_validator.py` `PASS`)
- Checks: `loop_auditor.py --min-score 90` (`100` on `architect-agent.md` & `pm-agent.md`), `hitl_gate_validator.py` (`PASS`), `context_budget_check.py` (`PASS`), `ref_check.py` (`PASS` on `pm-agent.md` & workflow), pre-snap diff exact `3` granted files, LF & pure ASCII -> `planning/upstream-ai-standard/audits/HUB-AGT-942-obs.json`
- Audit: PASS_WITH_RISKS (`planning/upstream-ai-standard/audits/HUB-SEC-942-verdict.md`; `0` CRITICAL/HIGH/MEDIUM, `SEC-941-03b/c` fixed, residual `LOW` `SEC-942-01` diagram line `261`)
- Close reason: Resolved `SEC-941-03b` and `SEC-941-03c` cleanly in one dispatch with zero deviations.
