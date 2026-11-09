# HUB-ARC-826 - spawn contract 1.4.1: the spec names who runs the observation

| Field | Value |
|---|---|
| Work item | `HUB-ARC-826` |
| Engagement / wave | `paradigm-convergence` / W2, amendment A-W2-3 |
| Single owner | `cs-agentic-system-architect` |
| Issued by | `cs-agentic-system-architect`, from amendment A-W2-3 approved at the W2 final gate on `2026-11-08` (`manifest-w2.md` section 7d) |
| Phase authorized | `4` (the orchestrator's own lane; no child is briefed from this spec) |
| Gated files | `context/spawn-contract.md`, named by the A-W2-3 row of HUB-ARC-826 |
| Depends on | `none` |
| Ledger state at issue | `assigned` |
| Budget | orchestrator calls only, metered in the engagement budget |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, final gate W2 (second presentation), option B (amendment A-W2-3, SEC823-01): "B"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "B" | D-OBS-1 can be met by every role: it binds a child only when the spec names the child as the runner; an observation that is a dispatch is the parent's, run after the return (HUB-SEC-823 SEC823-01) |

## 1. Scope

**Files written by the owner:** `context/spawn-contract.md` (gated).
**Written by someone else:** none.
**Out of scope:** every other file.

## 2. Content

1. **Section 7 step 4.** Replace the D-OBS-1 sentence: a writing child whose spec's Observation row names the child as its runner runs it on the real input and lists it in `checks_run`; the parent re-runs it; without that entry the child cannot declare `success_predicate` (decision D-OBS-1). An observation that is a dispatch - of an agent or a workflow - names the parent as its runner; the parent runs it after the return and records it, and the child's `success_predicate` does not wait for it. A row that names no runner is the child's when the artifact is a script or tool, and the parent's otherwise.
2. **Version** 1.4.1 in the frontmatter and the Change Log.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | step 4 names both runners, the default, D-OBS-1, and that the child does not wait for a dispatch | `checks/HUB-ARC-826.py` A1 |
| A2 | S1 | frontmatter and Change Log at 1.4.1 | same, A2 |
| A3 | guard | no new non-ASCII line; `tests.test_stale_rules` green | same, A3 |
| A4 | guard | `validate_repo.py` exit 0 | same, A4 |

**Acceptance command:**

```bash
py planning/paradigm-convergence/checks/HUB-ARC-826.py
```

Proven FAIL before the change (stored at `audits/HUB-ARC-826-red.txt`).

| Observation | Value |
|---|---|
| Observation | exempt: context/ (D-3) |

## 4. Rollback

Copy `baseline-w2c/context/spawn-contract.md` back. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The orchestrator writes the clause that governs its own verification | MEDIUM | HUB-SEC-824; human-reviewer |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-824), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | context/ | `context/spawn-contract.md` 1.4.1 section 7 step 4 (the runner sentences, D-OBS-1); the decision label is guarded by `tests/test_stale_rules.py` REQUIRED, the runner wording is not (W3, SEC823-02) |
