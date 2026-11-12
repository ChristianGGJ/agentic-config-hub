# HUB-ARC-843 - the standard restates the class guards; the parent's checks test meaning, not presence

| Field | Value |
|---|---|
| Work item | `HUB-ARC-843` |
| Engagement / wave | `paradigm-convergence` / W4 (hub plane), amendment A-W4-1 |
| Single owner | `cs-agentic-system-architect` |
| Work class | M (a standard every ecosystem consumes and the gates of this wave: high-risk items 3 and 6; an item the orchestrator owns is never class S) |
| Delegation reason | none: the orchestrator's own lane (`standards/**`, `planning/<engagement>/**`); audited by HUB-SEC-842 |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` section 7b approved at the W4 final gate on `2026-11-09` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | HUB-SEC-841 (findings SEC841-01, 02, 08, 09; open question 1) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 30 tool calls; `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-09, chat: "Vamos a continuar con la mejora del hub y los estandares de ecosistemas,"
>
> 2026-11-09, W4 final gate, option A (amendment A-W4-1): "A"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "los estandares de ecosistemas" | SEC841-08: `standards/ecosystem-standard.md` section 4 states that discovery never lowers a class without the owner, that an item the orchestrator owns is never class S, and that the class S gate reply is recorded in the words of record; version 1.0.1 |
| S2 | "A" | The parent's checks prove meaning: `checks/HUB-AGT-841.py` A1 requires the contract's resume test (SEC841-01 gap); `checks/HUB-AGT-842.py` A2 forbids every git write verb in the whole workflow file (SEC841-02 gap); `checks/HUB-ARC-841.py` docstring names A1..A4 (SEC841-09); `checks/HUB-TLG-841.py` A2 reads the latest frozen asset hashes; `checks/verify_return.py` flags a child's touched path under `checks/`, `specs/` or `baseline*/` (open question 1) |

## 1. Scope

**Files written by the owner:** `standards/ecosystem-standard.md`; `planning/paradigm-convergence/checks/HUB-ARC-841.py`, `HUB-AGT-841.py`, `HUB-AGT-842.py`, `HUB-TLG-841.py`, `verify_return.py`; new `checks/HUB-ARC-843.py`.
**Out of scope:** every other file. Each check is copied with sha256 to `baseline-w4b/` before its edit (done: `baseline-w4b/SHA256SUMS`).

## 2. Content

1. Standard section 4: the three clauses above, worded as in `context/spawn-contract.md` section 11; Change Log row 1.0.1.
2. `HUB-AGT-841.py` A1: the work-classes template contains "not in the session", "diff" and "session's reasoning".
3. `HUB-AGT-842.py` A2: no `git checkout`, `git restore`, `git reset`, `git clean`, `git revert`, `git commit`, `git push` or `git stash` anywhere in the workflow file, prose or JSON.
4. `HUB-TLG-841.py` A2: reads `audits/HUB-AGT-843-asset-hashes.json` when it exists, else the 841 file.
5. `verify_return.py`: the touched-path exemption is a function; it exempts only `audits/` and the top-level `manifest*.md` and `handoff*.md` of the engagement.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | the standard contains the three clauses and `| 1.0.1 |`; ASCII; every 1.0.0 line kept except section 4's edited lines | `checks/HUB-ARC-843.py` A1 |
| A2 | S2 | the widened rows are in the check sources; widened `HUB-AGT-841.py --child` and `HUB-AGT-842.py --child` exit 1 on the current tree (detection power, before HUB-AGT-843) or the HUB-AGT-843 asset hashes are frozen (after it) | same, A2 |
| A3 | S2 | `verify_return.outside_scope` flags `checks/`, `specs/` and `baseline-w4b/` paths and exempts `audits/` and `manifest-w4.md` | same, A3 |
| A4 | guard | `HUB-ARC-841.py` exit 0; docstring names A1..A4 | same, A4 |

**Acceptance command:**

```bash
py planning/paradigm-convergence/checks/HUB-ARC-843.py
```

Proven FAIL before the change (stored at `audits/HUB-ARC-843-red.txt`).

| Observation | Value |
|---|---|
| Observation | exempt: standard and parent checks (their detection power is A2) |

## 4. Rollback

Copy `baseline-w4b/` back over the five checks and the standard; delete `checks/HUB-ARC-843.py`. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The orchestrator writes the checks that judge its specialists and itself | HIGH | HUB-SEC-842 rules on the widened checks |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-09 | Issued |

## 7. Closure

Filled at `done`.

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | standard | `standards/ecosystem-standard.md` section 4 and Change Log 1.0.1; not guarded by a test (prose; the engagement check `checks/HUB-ARC-843.py` A1 is not a lasting home) |
| S2 | none | the widened checks are engagement tooling under `planning/paradigm-convergence/checks/`, not durable hub gates; the lasting lesson (check meaning, not presence) goes to the W4 handoff |
