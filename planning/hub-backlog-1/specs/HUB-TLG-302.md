# HUB-TLG-302 - the contract linter refuses a run that checked nothing; the hub SKILL.md names the mandatory grant section

| Field | Value |
|---|---|
| Work item | `HUB-TLG-302` |
| Engagement / wave | `hub-backlog-1` / W1 |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `scripts/script_contract_linter.py`, `skills/subagent-briefing/SKILL.md` (the skill's folder belongs to the owner; the linter is a gate tool): named by row HUB-TLG-302 of `planning/hub-backlog-1/manifest.md`, approved at the gate on 2026-10-18 (D-1) |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 50 tool calls (40 child + 10 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/script_contract_linter.py`, `tests/test_script_contract_linter.py`, `skills/subagent-briefing/SKILL.md`.
**Written by someone else:** `planning/hub-backlog-1/**` - the orchestrator.
**Out of scope:** `scripts/validate_repo.py` (it must keep passing unchanged), the subagent-briefing scripts, every other file. If the fix needs another file, stop and report it in the envelope instead of writing it.

## 2. Content

1. **SEC103-05.** The standalone linter prints `RESULT: PASS` and exits 0 on a run that checked 0 files, even
   under `--strict` (reproduced 2026-10-18: an empty folder, and a folder holding only a README, both exit 0).
   Required: a run whose targets yield no `.py` file at all exits 2 with a one-line error on stderr, with or without
   `--strict` and `--json`. A target that yields no `.py` file next to other targets that do is named on stderr as a
   warning and does not change the exit code. `validate_repo.py` keeps passing unchanged.
2. **SEC201-07, hub copy.** `skills/subagent-briefing/SKILL.md` gains one clause in the paragraph that describes the
   write-permission statement of a briefing: every generated briefing carries a `### Granted paths` section, listing
   `none` outside phase 4, and the auditor fires SB4 when a generated briefing lacks it (the game copy carries the
   same clause since its commit abce687).
3. New tests in `tests/test_script_contract_linter.py` cover 1 and fail on today's linter (keep its `SCRIPTS_DIR` line
   unchanged so the parent's check can retarget it). Existing tests stay green and are not weakened. Script contract C1-C8.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | a run over targets with no `.py` file exits 2, with and without `--strict` and `--json` | `planning/hub-backlog-1/checks/HUB-TLG-302.py` A1 |
| A2 | an empty target next to a real one is named on stderr; the real one is linted | same script, A2 |
| A3 | `validate_repo.py` still passes its script-contract section | same script, A3 |
| A4 | SKILL.md names the `### Granted paths` section and SB4 in one paragraph | same script, A4 |
| A5 | the linter suite is green, gained tests, and fails against the baseline linter | same script, A5 |
| A6 | script contract (`--strict`) on the linter and its test file | same script, A6 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-backlog-1/checks/HUB-TLG-302.py
```

## 4. Rollback

The three files are tracked; baseline copies under `planning/hub-backlog-1/baseline/`. Rollback is copying them back (or the owner's `git restore`). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | A caller passes an optional folder that may hold no script and now gets exit 2 | LOW | HUB-SEC-301 (the only in-repo caller, validate_repo.py, passes folders that hold scripts) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
