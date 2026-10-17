# HUB-TLG-003 - validate_repo.py: an honest registration check and orphan detection (C10-03, C10-06)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-003` |
| Engagement / wave | `hub-orchestration-backlog` / single wave |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on 2026-10-16 |
| Phase authorized | 4 (implementation) |
| Gated files | `scripts/validate_repo.py` (a gate tool, context/agent-lanes.md section 3; named in the approved manifest row) |
| Depends on | HUB-TLG-001 of hub-orchestration; finding C10-03 and C10-06 of `planning/hub-orchestration/audits/HUB-SEC-010-verdict.md` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (control plane: 50 child turns headless + 10 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/validate_repo.py`, `tests/test_validate_repo_registration.py`.
**Written by someone else:** none.
**Out of scope:** every other file, in particular `scripts/agent_compiler.py`, `context/**`, `agents/**`, `.claude/**`, `.agents/**`.

## 2. Content

Read the C10-03 and C10-06 rows of `planning/hub-orchestration/audits/HUB-SEC-010-verdict.md` first.

1. **C10-03.** In the registration-drift check, remove the dead seeding branch that copies a report
   from `scripts/harness/compile-report.json` (the file does not exist; the tree's report lives
   elsewhere) and its comment. Keep the rule that a compiler exit counts as PASS only when its sole
   drift is the temporary report being missing, and state that rule in the function's docstring as
   a deliberate deviation from "exit 0 only". Prove it in both directions with tests that mock the
   compiler run: report-only drift passes; report missing plus a drifted agent output fails; any
   compiler error fails.
2. **C10-06.** The registration check also lists every `*.md` under `.claude/agents/` and
   `.agents/agents/` and fails on a compiled agent whose name has no `agents/<name>.md` source. The
   spawn-tool check also reads the spawn table of `context/spawn-contract.md` section 1 (the rows whose
   second cell starts with Yes name the allowed spawners in backticks) and fails when the agent
   holding `agent_spawn` is not named there. Tests with temporary folders prove both can fail and pass.

The existing checks keep their behavior and no assertion of an existing test is weakened. Python 3.8+
standard library only, ASCII output, `--help` and `--json` kept.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | The repository gate passes on the real tree | `py scripts/validate_repo.py` exits 0 |
| A2 | The registration tests pass | `py -m unittest tests.test_validate_repo_registration` exits 0 |
| A3 | The script contract holds | `py scripts/script_contract_linter.py scripts/validate_repo.py tests/test_validate_repo_registration.py --strict` exits 0 |
| A4 | Nothing else regressed | `py -m unittest discover -s tests` exits 0 |
| A5 | The dead seed path is gone and the new behaviors are tested | the acceptance script finds no `harness/compile-report.json` in `scripts/validate_repo.py`, and finds `only_report_missing`, `spawn-contract` and `.agents` in the test file |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-orchestration-backlog/checks/HUB-TLG-003.py
```

## 4. Rollback

`.rollback/hub-orchestration-backlog-pre-2026-10-16.tar.gz` holds both files as they were before the item.

## 5. Risks

| id | Risk | Severity (CRITICAL / HIGH / MEDIUM / LOW) | Owner |
|---|---|---|---|
| R1 | An existing check weakened, or the report-only excuse widened | HIGH | cs-agent-security-auditor (verdict) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-16 | Issued |
