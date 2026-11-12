# HUB-ARC-846 - the return gate checks its own inputs: a pinned snapshot, exact exempt names, no in-tree bytecode

| Field | Value |
|---|---|
| Work item | `HUB-ARC-846` |
| Engagement / wave | `paradigm-convergence` / W4 (hub plane), amendment A-W4-3 |
| Single owner | `cs-agentic-system-architect` |
| Work class | M (the parent's return gate: high-risk items 2 and 6; an item the orchestrator owns is never class S) |
| Delegation reason | none: the orchestrator's own lane (`planning/<engagement>/**`); audited by HUB-SEC-844 |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` section 7d approved at the W4 final gate on `2026-11-09` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | HUB-SEC-843 (findings SEC843-01, 02, 03) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 20 tool calls; `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-09, W4 final gate, third presentation, option B (amendment A-W4-3): "B"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "B" | SEC843-01, 02 and 03: a child cannot hide its writes by rewriting the before-snapshot or another file of its own item, cannot run planted bytecode inside the parent's re-run, and a verdict item's envelope is validated against the phase it was briefed for |

## 1. Scope

**Files written by the owner:** `planning/paradigm-convergence/checks/verify_return.py`, `planning/paradigm-convergence/checks/HUB-ARC-843.py`, `planning/paradigm-convergence/checks/HUB-ARC-845.py`, new `planning/paradigm-convergence/checks/HUB-ARC-846.py`.
**Out of scope:** every other file, including `checks/snap.py`. The three edited checks copied with sha256 to `baseline-w4d/` before the edit (done; `HUB-ARC-843.py` needed no change in the end).

## 2. Content

1. `--snapshot-sha256` is required; `snapshot_ok` refuses a missing snapshot or a different hash before anything else runs. The parent records the hash in its own context right after `snap.py take`.
2. `outside_scope(touched, scope, item, snapshot, suffix)` exempts by exact name only: the snapshot given, `audits/<item>-report<suffix>.md` and `audits/<item>-evidence<suffix>.md`. A `.pyc` file inside a `__pycache__` path segment stays exempt; any other path containing the substring is flagged.
3. `run()` gives every command a new empty `PYTHONPYCACHEPREFIX` outside the repository, so in-tree bytecode is never read during a re-run.
4. `--phase` (default 4) goes to the envelope validator.
5. `HUB-ARC-845.py` follows the new signature: the snapshot is passed; an unsuffixed run no longer exempts `evidence-c2`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | 15 fixed cases: the snapshot, the report and the evidence exempt; a suffixed evidence without the suffix, the red file, the verdict, the brief, another snapshot, the freeze, the manifest, checks, a `__pycache__` substring and a non-`.pyc` file inside `__pycache__` flagged; an in-tree `.pyc` exempt; suffixed names exempt with the suffix | `checks/HUB-ARC-846.py` A1 |
| A2 | S1 | `snapshot_ok` true only on the matching hash; the argument is required; `main` refuses first | same, A2 |
| A3 | S1 | a command run through `run()` sees `PYTHONPYCACHEPREFIX` outside the repository, empty | same, A3 |
| A4 | S1 | `--phase` exists and reaches `--expect-phase` | same, A4 |
| A5 | guard | `HUB-ARC-843.py` and `HUB-ARC-845.py` exit 0; linter `--strict` clean | same, A5 |

**Acceptance command:**

```bash
py planning/paradigm-convergence/checks/HUB-ARC-846.py
```

Proven FAIL before the change (stored at `audits/HUB-ARC-846-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `parent`: the HUB-SEC-844 return is verified with `--snapshot-sha256` and `--phase 1` (`audits/HUB-SEC-844-evidence.md`) |

## 4. Rollback

Copy `baseline-w4d/checks/` back; delete `checks/HUB-ARC-846.py`. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The orchestrator narrows its own gate and judges it | HIGH | HUB-SEC-844 |
| R2 | `snap.py` and `verify_return.py` themselves live in `checks/`: a child that rewrote them would be flagged only by the tools it rewrote | MEDIUM | the parent records their sha256 next to the snapshot hash and compares them on return, by hand (disclosed to HUB-SEC-844) |
| R3 | `run()` leaves one empty temporary directory per command | LOW | operating-system temp cleanup |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-09 | Issued |

## 7. Closure

Filled at `done`.

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | none | engagement tooling (`planning/paradigm-convergence/checks/verify_return.py`, not a hub gate); the lesson, that a return gate must pin its own inputs (the snapshot, the bytecode cache, the tools) and exempt only exact names, goes to the W4 handoff as a candidate rule for `skills/subagent-briefing/` |
