# HUB-AGT-002 - Order of the delegation loop in the team workflow (finding C10-02)

| Field | Value |
|---|---|
| Work item | `HUB-AGT-002` |
| Engagement / wave | `hub-orchestration` / `W4` (closing, option A approved 2026-10-16) |
| Single owner | `cs-agent-designer` |
| Issued by | `cs-agentic-system-architect`, from the closing gate approval of 2026-10-16 |
| Phase authorized | 4 (implementation) |
| Gated files | none |
| Depends on | HUB-AGT-001; HUB-SEC-010 finding C10-02 |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 30 tool calls (20 child turns headless + 10 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `workflows/team-development.md`.
**Written by someone else:** none.
**Out of scope:** every other file.

## 2. Content

In the numbered delegation loop of `workflows/team-development.md` ("Every work item runs this loop,
in order"), the git snapshot step comes after the dispatch step, while `context/spawn-contract.md`
section 7 takes the snapshot before the spawn. Reorder the loop so that: the brief is generated, the
prompt is audited, the git snapshot is recorded, the child is dispatched, and then, on return, the
parent compares git state with the snapshot, derives the touched files itself and compares them with
the spec's scope rows and the envelope's `files_written` (section 7 steps 2-3), validates the
envelope, re-runs the acceptance command, obtains the auditor's verdict, and only then writes the
ledger. Change only the loop's lines; keep the json HITL block passing; English and ASCII.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | The HITL block still passes | `py skills/agentic-system-architect/scripts/hitl_gate_validator.py workflows/team-development.md` exits 0 |
| A2 | In the loop, the snapshot line comes before the dispatch line | the acceptance script compares their positions |
| A3 | The loop derives the touched files and compares them with the scope | the acceptance script finds `touched files` in the loop |
| A4 | No new non-ASCII byte | the acceptance script counts at most the 6 existing bytes |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py skills/agentic-system-architect/scripts/hitl_gate_validator.py workflows/team-development.md && py planning/hub-orchestration/checks/HUB-AGT-002.py
```

## 4. Rollback

`git checkout -- workflows/team-development.md` by the owner restores the pre-engagement file; the
HUB-AGT-001 version is saved by the parent at `.rollback/HUB-AGT-002-team-development.md.bak`.

## 5. Risks

| id | Risk | Severity (CRITICAL / HIGH / MEDIUM / LOW) | Owner |
|---|---|---|---|
| R1 | The reorder drops a step of the loop | MEDIUM | cs-agentic-system-architect (acceptance A2-A3 and diff review) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-16 | Issued |
