# HUB-ARC-822 - spawn contract 1.3.x and the spec lifecycle standard: observation in done, exit conditions with a FAIL row, retention

| Field | Value |
|---|---|
| Work item | `HUB-ARC-822` |
| Engagement / wave | `paradigm-convergence` / W2 |
| Single owner | `cs-agentic-system-architect` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-11-08` (`manifest-w2.md`); issued after the fact on 2026-11-08 under amendment A-W2-1 (HUB-SEC-821 SEC821-09) |
| Phase authorized | `4` (the orchestrator's own lane; no child is briefed from this spec) |
| Gated files | `context/spawn-contract.md` only for HUB-ARC-822, named by its manifest row; otherwise `none` |
| Depends on | `none` |
| Ledger state at issue | `done` before issue (see the ledger of `manifest-w2.md`) |
| Budget | orchestrator calls only, metered in the engagement budget |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, gate 2 (W2): "ok aprobado, procede con W2"
>
> 2026-11-08, amendment A-W2-1: "ok aprobado, procede con la enmienda"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "ok aprobado, procede con W2" | Done includes an observation of what runs; a child with a failing row never claims success; closed specs retire without losing knowledge (IMP-13, IMP-14, IMP-24) |

## 1. Scope

**Files written by the owner:** `context/spawn-contract.md` (gated), `standards/spec-lifecycle.md`, `standards/CLAUDE.md`.
**Written by someone else:** none.
**Out of scope:** every other file.

## 2. Content

See the manifest row of HUB-ARC-822 in `manifest-w2.md` section 3 and amendment A-W2-1 (section 7b); the delivered files are the content of record.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1-A8 | S1 | as in `planning/paradigm-convergence/checks/HUB-ARC-822.py` (observation row, IMP-24 rule, C1 wording, Change Log, standard, ASCII, suites, A-W2-1 wording) | `py planning/paradigm-convergence/checks/HUB-ARC-822.py` |

**Acceptance command:**

```bash
py planning/paradigm-convergence/checks/HUB-ARC-822.py
```

Proven FAIL on the pre-W2 baseline: `audits/HUB-ARC-822-red.txt` (A1-A6 and A8 FAIL; A7 guard PASS).

**Observation (D-3):** exempt for HUB-ARC-822 (`exempt: context/standards`); HUB-ARC-821's runnable artifact is the bench, observed in HUB-ARC-821 itself.

## 4. Rollback

Copy the `baseline-w2/` copies back, or delete the new files. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The orchestrator wrote the item and its check | MEDIUM | HUB-SEC-821, HUB-SEC-822; human-reviewer |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued after the fact (HUB-SEC-821 SEC821-09; amendment A-W2-1) |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-823), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | context/ | `context/spawn-contract.md` section 6 `success_predicate` and section 8 'Which exit condition to declare'; guarded by `tests/test_stale_rules.py` REQUIRED (`observation of it running on real input`, `declares the exit condition that`) |
