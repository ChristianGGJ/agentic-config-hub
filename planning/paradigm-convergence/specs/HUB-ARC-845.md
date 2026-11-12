# HUB-ARC-845 - the return gate exempts only the files of the item it verifies

| Field | Value |
|---|---|
| Work item | `HUB-ARC-845` |
| Engagement / wave | `paradigm-convergence` / W4 (hub plane), amendment A-W4-2 |
| Single owner | `cs-agentic-system-architect` |
| Work class | M (the parent's return gate: high-risk items 2 and 6; an item the orchestrator owns is never class S) |
| Delegation reason | none: the orchestrator's own lane (`planning/<engagement>/**`); audited by HUB-SEC-843 |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` section 7c approved at the W4 final gate on `2026-11-09` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | HUB-SEC-842 (finding SEC842-01) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 15 tool calls; `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-09, W4 final gate, option A (amendment A-W4-1): "A"
>
> 2026-11-09, W4 final gate, second presentation, option B (amendment A-W4-2): "b"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "b" | SEC842-01: `checks/verify_return.py` treats as the parent's only `audits/<ITEM>-*`, the files of the item under verification; a child's write to any other `audits/` path (the asset-hash freezes, other verdicts), to `manifest*.md` or `handoff*.md` (the words of record), or to `checks/`, `specs/` or a baseline is flagged outside scope |

## 1. Scope

**Files written by the owner:** `planning/paradigm-convergence/checks/verify_return.py`, `planning/paradigm-convergence/checks/HUB-ARC-843.py` (A3 follows the new signature), new `planning/paradigm-convergence/checks/HUB-ARC-845.py`.
**Out of scope:** every other file. Both edited checks copied with sha256 to `baseline-w4c/` before the edit (done).

## 2. Content

1. `outside_scope(touched, scope, item)`: a path is the parent's only when it starts with `planning/paradigm-convergence/audits/<item>-`; `main` passes `a.item`.
2. `HUB-ARC-843.py` A3: the same cases, now with an item, and `manifest-w4.md`, `handoff-w4.md` and another item's audit file flagged.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | 14 fixed cases: the item's own audit files exempt (report, snapshot, a cycle suffix), a prefix collision flagged, the freeze, another verdict, both manifests, the handoff, checks, specs and a baseline flagged; a scope path exempt; `main` passes the item | `checks/HUB-ARC-845.py` A1 |
| A2 | guard | `HUB-ARC-843.py` exit 0; linter `--strict` clean on both scripts | same, A2 |

**Acceptance command:**

```bash
py planning/paradigm-convergence/checks/HUB-ARC-845.py
```

Proven FAIL before the change (stored at `audits/HUB-ARC-845-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `parent`: the HUB-SEC-843 return is the first one verified with the narrowed gate (`audits/HUB-SEC-843-evidence.md`) |

## 4. Rollback

Copy `baseline-w4c/checks/` back; delete `checks/HUB-ARC-845.py`. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The orchestrator narrows its own gate and judges it | HIGH | HUB-SEC-843 |
| R2 | A parent write during a child run now reads as the child's | LOW | intended: the parent writes the ledger and its files before the snapshot, or explains the path in the evidence file |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-09 | Issued |

## 7. Closure

Filled at `done`.

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | none | engagement tooling (`planning/paradigm-convergence/checks/verify_return.py`, not a hub gate); the lasting lesson, that a return gate exempts only the item's own files, goes to the W4 handoff as a candidate rule for `skills/subagent-briefing/` |
