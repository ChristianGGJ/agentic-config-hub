# HUB-ARC-821 - the friction baseline of record is stored append-only with its limits and its validity checks

| Field | Value |
|---|---|
| Work item | `HUB-ARC-821` |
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
| S1 | "ok aprobado, procede con W2" | The hub records what its protocol cost, so W3 decides from the hub's own data (blueprint IMP-12) |

## 1. Scope

**Files written by the owner:** `planning/paradigm-convergence/bench/baseline.json`, `planning/paradigm-convergence/bench/baseline.txt`, `planning/paradigm-convergence/bench/README.md`.
**Written by someone else:** none.
**Out of scope:** every other file.

## 2. Content

See the manifest row of HUB-ARC-821 in `manifest-w2.md` section 3 and amendment A-W2-1 (section 7b); the delivered files are the content of record.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | the bench ran on the real `planning/` with exit 0 and its output is stored with the command and the tool sha256 | `bench/README.md`, run of record table |
| A2 | S1 | every metric column is cross-checked by hand on at least one engagement per recorded format before it is called valid (A-W2-1) | `bench/README.md`, validity section |
| A3 | guard | a later run is appended as a new file, never overwrites | `bench/README.md`, append-only rule |

**Acceptance command:**

```bash
py scripts/friction_bench.py --planning planning --json
```

Not applicable before the change: the files did not exist.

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
| S1 | none | a measurement of record, not a requirement: `bench/baseline-2026-11-08b.json` and `bench/README.md` are the data W3 reads; append-only by the README's own rule |
