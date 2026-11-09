# HUB-ARC-831 - spawn contract 1.5.0: work classes, proportional gates and audit depth, delegation for a named reason

| Field | Value |
|---|---|
| Work item | `HUB-ARC-831` |
| Engagement / wave | `paradigm-convergence` / W3 |
| Single owner | `cs-agentic-system-architect` |
| Work class | L (a contract others consume: high-risk item 3) |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at gate 3 on `2026-11-08` (`manifest-w3.md`) |
| Phase authorized | `4` (the orchestrator's own lane; no child is briefed from this spec) |
| Gated files | `context/spawn-contract.md`, named by row HUB-ARC-831 of `manifest-w3.md` |
| Depends on | `none` |
| Ledger state at issue | `assigned` |
| Budget | orchestrator calls only, metered in the engagement budget |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, gate 3 (W3), defaults D-1 (a), D-2 (b), D-4 yes, Q-4 yes, Q-5 yes, Q-6 8 dispatches / 650 calls: "Ok procede con las recomendaciones"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | The protocol's cost follows the work's risk: a class decides gate, artifacts, executor, audit depth and done, and every invariant holds for every class (IMP-15, IMP-16) |
| S2 | "Ok procede con las recomendaciones" | The owner's decisions are the contract's rules: S is gated by an explicit reply to an inline manifest (D-1 a), executed by one delegated child with the parent re-running the acceptance (D-2 b), and closed on deterministic checks without an auditor (D-4); a child is spawned only for a named reason (IMP-17) |

## 1. Scope

**Files written by the owner:** `context/spawn-contract.md` (gated).
**Written by someone else:** none.
**Out of scope:** every other file; sections 1-10 keep their numbers (citations point at them).

## 2. Content

A new `## 11. Work classes` section, after section 10:

1. **The class table** S / M / L / IRREVERSIBLE: test, artifacts, gate, executor, audit depth, done.
2. **The six high-risk items** and the resume test; "when unclear, the higher class"; the orchestrator proposes, the owner confirms at the gate; reclassification after discovery, never downward without the owner.
3. **Invariants for every class:** an irreversible effect is gated per action, whatever the class; an S item never closes without the parent's acceptance re-run (the second party).
4. **Delegation for a named reason** (IMP-17): lane ownership, auditor independence, parallel writers on disjoint files, exploration beyond the parent's evidence budget, the long-session context backstop; the spec names it; read-only explorers return a bounded summary with `path:line` and the parent spot-checks.
5. **Version** 1.5.0 in the frontmatter and the Change Log.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | section 11 exists after section 10; sections 1-10 keep their headings | `checks/HUB-ARC-831.py` A1 |
| A2 | S1 | the four classes, the resume test, the six high-risk items and "when unclear" are present | same, A2 |
| A3 | S2 | D-1 (a), D-2 (b) and D-4 rules are stated with their decision ids; the second-party re-run and the per-action gate for irreversible effects hold for every class | same, A3 |
| A4 | S2 | the five named delegation reasons are present | same, A4 |
| A5 | guard | version 1.5.0 equals the newest Change Log row; no new non-ASCII line; `tests.test_stale_rules` green; `validate_repo.py` exit 0 | same, A5 |

**Acceptance command:**

```bash
py planning/paradigm-convergence/checks/HUB-ARC-831.py
```

Proven FAIL before the change (stored at `audits/HUB-ARC-831-red.txt`).

| Observation | Value |
|---|---|
| Observation | exempt: context/ (D-3) |

## 4. Rollback

Copy `baseline-w3/context/spawn-contract.md` back. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The orchestrator writes the rules that decide how much of its own work is audited | HIGH | HUB-SEC-831; the owner at the final gate |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-831), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | context/ | `context/spawn-contract.md` 1.5.0 section 11 (classes, resume test, high-risk items); clause text guarded by `tests/test_stale_rules.py` REQUIRED (`When unclear, the higher class`) |
| S2 | context/ | `context/spawn-contract.md` 1.5.0 section 11 (D-1 a, D-2 b, D-4, named delegation reasons); guarded by REQUIRED (`An S item never closes without the second party`) and by the builder's class and reason refusals (`tests/test_subagent_briefing.py`) |
