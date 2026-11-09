# HUB-AGT-831 - the architect classifies and delegates for a named reason, the auditor audits by class, the template and the design workflow carry the class

| Field | Value |
|---|---|
| Work item | `HUB-AGT-831` |
| Engagement / wave | `paradigm-convergence` / W3 |
| Single owner | `cs-agent-designer` |
| Work class | L (agent files and a template other roles consume: high-risk item 3) |
| Delegation reason | lane ownership (agents, templates and workflows are cs-agent-designer's lane) |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at gate 3 on `2026-11-08` (`manifest-w3.md`) |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-ARC-831` (contract 1.5.0 section 11, done) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, gate 3 (W3), defaults D-1 (a), D-2 (b), D-4 yes, Q-4 yes, Q-5 yes, Q-6 8 dispatches / 650 calls: "Ok procede con las recomendaciones"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | The roles that run the protocol apply section 11: the architect proposes a class per item, names a delegation reason per spec, and runs S as the contract says; the auditor's depth follows the class (IMP-15, 16, 17) |
| S2 | "Ok procede con las recomendaciones" | The template and the design workflow carry the class, so every new spec and every ecosystem manifest records it (D-1 a, D-2 b, D-4) |

## 1. Scope

**Files written by the owner:** `agents/cs-agentic-system-architect.md`, `agents/cs-agent-security-auditor.md`, `templates/work-item-spec.md`, `workflows/design-ecosystem.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step HUB-ARC-832).
**Out of scope:** every other file; every frontmatter stays byte for byte; every W1 and W2 clause stays; in the template only the two new header rows are added. If the change needs another file, stop and report it.

## 2. Content

Read first: `context/spawn-contract.md` section 11 (1.5.0). Plain prose; backticks only for identifiers, paths and literal tokens (SEC822-06).

1. **Architect, `## The 5-Phase Protocol`, Phase 2 bullet.** Add: every work item in the manifest carries a work class (S, M, L or IRREVERSIBLE, `context/spawn-contract.md` section 11) that the owner confirms at the gate; when unclear, the higher class. For class S the manifest is inline in chat and the owner's explicit reply is the gate, recorded in the words of record (D-1).
2. **Architect, `## Subagent Delegation`, "What it delegates".** Add: every spec names its delegation reason, one of the five of section 11; class S is still delegated to one child of the owning role with a short briefing, and the parent re-runs the acceptance as the second party (D-2); a class S item closes on deterministic checks and that re-run, without an auditor dispatch (D-4).
3. **Auditor.** Add an `### Audit depth` subsection under `## Own Safety Controls`: depth follows the item's work class - M gets a focused lens (the lens the spec names), L and IRREVERSIBLE a full adversarial review; class S is not dispatched to the auditor (passive tier, D-4) unless the owner asks; the auditor never audits its own work at any depth.
4. **Template header table.** Add two rows after `Single owner`: `| Work class | ... |` (S, M, L or IRREVERSIBLE per `context/spawn-contract.md` section 11, with the high-risk item that decided it; class S needs only sections 0, 1 and 3) and `| Delegation reason | ... |` (one of the five named reasons). Nothing else in the template changes.
5. **`workflows/design-ecosystem.md`.** The `manifest` step's description adds that every component gets a work class (section 11); the prose that explains the manifest says the same. Every irreversible step keeps `requires_approval` or its gate; the json block still passes `hitl_gate_validator.py`.
6. Both agents keep `loop_auditor.py --min-score 90`; no new non-ASCII line.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | architect Phase 2: work class, section 11, owner confirms, higher class, inline manifest and explicit reply for S, D-1 | `planning/paradigm-convergence/checks/HUB-AGT-831.py` A1 |
| A2 | S1 | architect Subagent Delegation: delegation reason, second party, D-2, D-4 | same, A2 |
| A3 | S1 | auditor `### Audit depth`: focused, full adversarial, passive, D-4, own work | same, A3 |
| A4 | S2 | template: the two header rows after Single owner; no other line changed | same, A4 |
| A5 | S2 | workflow: the manifest step names the work class; the irreversible steps and their gates unchanged; `hitl_gate_validator.py` PASS | same, A5 |
| A6 | guard | loop_auditor >= 90 on both agents; frontmatters unchanged; no new non-ASCII line; the earlier checks `HUB-AGT-821/822/823/824.py --child` exit 0 | same, A6 |
| A7 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after HUB-ARC-832) | same, A7 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-831.py
```

Proven FAIL before the change (stored at `audits/HUB-AGT-831-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `parent (dispatch)`: the architect's and the auditor's class rules are observed in HUB-SEC-831 (the auditor's depth) and in the next class-S journey (the architect's inline gate), recorded in the ledger; the template is exempt: template; the workflow by `hitl_gate_validator.py` on the real file (A5) |

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-AGT-831.py --child` (A7 skipped: the agents are compiled into the registration, which the parent recompiles; decision D-ESC-1). Declare `success_predicate` only if that exits 0 AND `deviations` is empty; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. End the report with the envelope in a fenced json block. Run Python with `-B`.

## 4. Rollback

The four files are copied with sha256 under `planning/paradigm-convergence/baseline-w3/`. Rollback is copying them back and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The designer edits the orchestrator's own rules on how much of its work is audited | HIGH | HUB-SEC-831; the owner at the final gate |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-831), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | agent | `agents/cs-agentic-system-architect.md` (Phase 2 class, Subagent Delegation reason) and `agents/cs-agent-security-auditor.md` (`### Audit depth`); not guarded by a test beyond the contract clauses (W3 backlog, SEC823-02 class) |
| S2 | template | `templates/work-item-spec.md` header rows Work class and Delegation reason, read by the builder (`tests/test_subagent_briefing.py`); `workflows/design-ecosystem.md` manifest step, validated by `hitl_gate_validator.py` |
