# HUB-ARC-942 - Add BA Area to consede-erp spawn-contract.md

| Field | Value |
|---|---|
| Work item | `HUB-ARC-942` (`ecosystems/_local/consede-erp/agentic/context/spawn-contract.md`) |
| Engagement / wave | `upstream-ai-standard` / `W4.1` |
| Single owner | `cs-agentic-system-architect` (`0` dispatches) |
| Work class | `S` (1-line surgical clarification resolving `SEC-941-03a`) |
| Delegation reason | lane ownership (`agentic/context/**` belongs to `cs-agentic-system-architect` per `planning/upstream-ai-standard/lanes-w4-product.md`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.1.md` (`"commits hechos, procede con 4.1"`, `2026-12-08`) |
| Phase authorized | `4` |
| Gated files | `ecosystems/_local/consede-erp/agentic/context/spawn-contract.md` |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `0` dispatches, single verification pass |

## 0. Original request

> "commits hechos, procede con 4.1"
> - `2026-12-08`, `chat (W4 Final Gate)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "commits hechos, procede con 4.1" | Remediate `HUB-SEC-941` finding `SEC-941-03a` by adding `BA` to the `work_item` area list in `ecosystems/_local/consede-erp/agentic/context/spawn-contract.md:231`, keeping line count `<= 500`, pure ASCII, LF endings, and `context_budget_check.py` `PASS`. |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/agentic/context/spawn-contract.md`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars, all other files.

## 2. Content

- Update line `231` of `ecosystems/_local/consede-erp/agentic/context/spawn-contract.md` from `(areas: TL, ARC, BE, FE, BRG, QA, OPS, SEC, PM)` to `(areas: TL, BA, ARC, BE, FE, BRG, QA, OPS, SEC, PM)`.
- Ensure LF newlines, pure ASCII, `<= 500` lines (`CB6`), and `context_budget_check.py --json` `PASS`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `spawn-contract.md:231` includes `BA`, file is `<= 500` lines LF pure ASCII, and `context_budget_check.py --json` exits `0` (`PASS`) | Python + `context_budget_check.py` exit `0` |

| Observation | Value |
|---|---|
| Observation | `exempt: context` |

**Acceptance command:**

```bash
py -B ecosystems/_local/consede-erp/agentic/tools/context_budget_check.py --root ecosystems/_local/consede-erp --json
```

## 4. Rollback

Revert line `231` in `ecosystems/_local/consede-erp/agentic/context/spawn-contract.md`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Edit changes CRLF or line count | LOW | Normalize LF and assert `<= 500` lines in Python check | `cs-agentic-system-architect` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `ecosystems/_local/consede-erp/agentic/context/spawn-contract.md` | Added `BA` to `work_item` area list at line `231` (`491 <= 500` lines, LF, pure ASCII, `context_budget_check.py` `PASS`) |

- Result: PASS (`done_pending_sec942`)
- Dispatches: 0/0 (orchestrator lane)
- Checks: `context_budget_check.py --root ecosystems/_local/consede-erp --json` (`exit 0`, `status: PASS`), Python LF/ASCII/line-231 check (`lines=491`)
- Audit: PASS_WITH_RISKS (`planning/upstream-ai-standard/audits/HUB-SEC-942-verdict.md`; `0` CRITICAL/HIGH/MEDIUM, `SEC-941-03a` `CONFIRMED-FIXED`, `D-CLOSE-1` `PASS`)
- Close reason: Resolved `SEC-941-03a` cleanly within `CB6` ceiling.
