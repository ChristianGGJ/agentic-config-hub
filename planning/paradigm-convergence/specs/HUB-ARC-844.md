# HUB-ARC-844 - recompile the registration after the A-W4-1 template and scaffolder changes

| Field | Value |
|---|---|
| Work item | `HUB-ARC-844` |
| Engagement / wave | `paradigm-convergence` / W4 (hub plane), amendment A-W4-1 |
| Single owner | `cs-agentic-system-architect` |
| Work class | M (the generated registration other harnesses consume: high-risk item 3; an item the orchestrator owns is never class S) |
| Delegation reason | none: the compile run is the orchestrator's (`context/agent-lanes.md` section 3) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` section 7b approved at the W4 final gate on `2026-11-09`; issued before step a |
| Phase authorized | `4` |
| Gated files | `.claude/skills/**`, `.agents/skills/**` and `planning/hub-orchestration/compile-report.json` (generated only by `scripts/agent_compiler.py`) |
| Depends on | step a: `HUB-AGT-843`; step b: `HUB-TLG-842` |
| Ledger state at issue | `assigned` |
| Budget | 12 tool calls; `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-09, W4 final gate, option A (amendment A-W4-1): "A"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "A" | The registered copies of the `agentic-system-architect` skill match its source after each producer step, with nothing else written; after step a the three changed asset hashes are frozen for `checks/HUB-TLG-841.py` A2 |

## 1. Scope

**Files written by the owner:** the compiler's output for `cs-agentic-system-architect`, `cs-agent-designer` and `cs-agent-security-auditor`; `planning/paradigm-convergence/audits/ARC-844*`; `planning/paradigm-convergence/audits/HUB-AGT-843-asset-hashes.json`; `planning/paradigm-convergence/baseline/ARC-844*/**`.
**Written by someone else:** none.
**Out of scope:** every source file.

## 2. Content

Step a: `py -B planning/paradigm-convergence/checks/recompile.py ARC-844a cs-agentic-system-architect cs-agent-designer cs-agent-security-auditor`, then freeze the sha256 of the four ecosystem assets to `audits/HUB-AGT-843-asset-hashes.json` (same keys as the 841 file). Step b: the recompile with `ARC-844b`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | `extra` and `missing` empty and `git_unchanged` true in each diff file; `agent_compiler.py --check` exit 0 afterwards; `checks/HUB-TLG-841.py --child` exit 0 after step a | `audits/ARC-844a-diff.json`, `audits/ARC-844b-diff.json` |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py -B planning/paradigm-convergence/checks/recompile.py ARC-844a cs-agentic-system-architect cs-agent-designer cs-agent-security-auditor
```

| Observation | Value |
|---|---|
| Observation | exempt: generated registration |

## 4. Rollback

`recompile.py` copies each existing target to `baseline/<STEP>/` before compiling; rollback is copying them back. Delete `audits/HUB-AGT-843-asset-hashes.json`.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The compile writes outside the dry-run list | MEDIUM | `recompile.py` refuses and the diff file shows it |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-09 | Issued before step a |

## 7. Closure

Filled at issue: a generated registration has no durable knowledge of its own.

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | none | generated output; `agent_compiler.py --check` (run by `validate_repo.py`) guards drift |
