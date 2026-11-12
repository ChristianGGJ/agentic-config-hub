# HUB-ARC-842 - recompile the registration after the template and scaffolder changes

| Field | Value |
|---|---|
| Work item | `HUB-ARC-842` |
| Engagement / wave | `paradigm-convergence` / W4 (hub plane) |
| Single owner | `cs-agentic-system-architect` |
| Work class | M (the generated registration other harnesses consume: high-risk item 3; an item the orchestrator owns is never class S) |
| Delegation reason | none: the compile run is the orchestrator's (`context/agent-lanes.md` section 3) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` section 3 approved at gate G4 on `2026-11-09`; issued before step a |
| Phase authorized | `4` |
| Gated files | `.claude/skills/**`, `.agents/skills/**` and `planning/hub-orchestration/compile-report.json` (generated only by `scripts/agent_compiler.py`) |
| Depends on | step a: `HUB-AGT-841`; step b: `HUB-TLG-841` |
| Ledger state at issue | `assigned` |
| Budget | 10 tool calls; `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-09, gate G4: "si procede"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "si procede" | The registered copies of the `agentic-system-architect` skill match its source after each producer step, with nothing else written |

## 1. Scope

**Files written by the owner:** the compiler's output for `cs-agentic-system-architect`, `cs-agent-designer` and `cs-agent-security-auditor` (the agents whose frontmatter loads the skill); `planning/paradigm-convergence/audits/ARC-842*`; `planning/paradigm-convergence/baseline/ARC-842*/**`.
**Written by someone else:** none.
**Out of scope:** every source file.

## 2. Content

Step a: `py -B planning/paradigm-convergence/checks/recompile.py ARC-842a cs-agentic-system-architect cs-agent-designer cs-agent-security-auditor`. Step b: the same with `ARC-842b`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | `extra` and `missing` empty and `git_unchanged` true in each diff file; `--check` exit 0 afterwards | `audits/ARC-842a-diff.json`, `audits/ARC-842b-diff.json` |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py -B planning/paradigm-convergence/checks/recompile.py ARC-842a cs-agentic-system-architect cs-agent-designer cs-agent-security-auditor
```

| Observation | Value |
|---|---|
| Observation | exempt: generated registration |

## 4. Rollback

`recompile.py` copies each existing target to `baseline/<STEP>/` before compiling; rollback is copying them back.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The compile writes an unrelated pending change of another engagement | LOW | the dry-run list is recorded and compared |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-09 | Issued before step a |

## 7. Closure

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | none | a generated copy holds no knowledge of its own; `agent_compiler.py --check` in `validate_repo.py` keeps it equal to the source |
