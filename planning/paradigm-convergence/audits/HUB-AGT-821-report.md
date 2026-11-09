HUB-AGT-821: both scope rows are written and the child acceptance check passes. `py planning/paradigm-convergence/checks/HUB-AGT-821.py --child` exits 0 with A1-A5 PASS, and A6 skipped as the spec directs (D-ESC-1). `validate_repo.py` was not run; A6 is left to the parent after ARC-823.

**Summary:** I added `## 7. Closure` to the template and a Closure step to the skill. Nothing from W1 was touched.

**Files written**
- `templates/work-item-spec.md`, sha256 `72d7d763da4915401b4328a828090daf5a54fc79da8cee69e4d5e3ecc106ecfa`. The new `## 7. Closure` section follows `## 6. Revisions`. It has a per-S# table with columns S#, "Durable knowledge lives in" and Pointer. The pointer options are test, validator, `context/`, ADR or none. The section ends with the D-5 retention sentence naming `planning/<engagement>/specs/`, product ecosystem and purge.
- `skills/spec-driven-workflow/SKILL.md`, sha256 `518ff0a680f582dbd66d94c1c2cfa227414d11c360aa003913fe6811b43d45d9`. The new `## Closure Step` comes after the Self-Review Checklist. It says to record, for each requirement, where its `durable knowledge` now lives: a test, a validator rule, a ground-truth document, a decision record, or none with a reason. It adds no `templates/`, `../` or hub-path references and no non-ASCII lines.

**Checks run**
- `py planning/paradigm-convergence/checks/HUB-AGT-821.py --child` exited 0, and 0 is the pass code.
- That script runs the W1 check `HUB-AGT-811.py --child` for A5, and it still passes.
- I also ran `git diff --stat` on the two files. It shows 16 added lines in the skill and 15 in the template, with no deletions.

**Acceptance**

| Row | Result | Reason |
|---|---|---|
| A1 | PASS | |
| A2 | PASS | |
| A3 | PASS | |
| A4 | PASS | |
| A5 | PASS | |
| A6 | NOT_APPLICABLE | Parent only, after ARC-823. |

**Deviations:** none.

**Open risks**
- LOW, owner `cs-agentic-system-architect`: the skill is compiled into the registration, so it must be recompiled (ARC-823) before `validate_repo.py` runs.
- LOW, owner `cs-agentic-system-architect`: git warns that LF will become CRLF in both files on the next git touch. I did not investigate it.

**Awaiting a human order:** none.

```json
{"envelope_version": "1.0", "work_item": "HUB-AGT-821", "producer": "cs-agent-designer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "templates/work-item-spec.md", "sha256": "72d7d763da4915401b4328a828090daf5a54fc79da8cee69e4d5e3ecc106ecfa"}, {"path": "skills/spec-driven-workflow/SKILL.md", "sha256": "518ff0a680f582dbd66d94c1c2cfa227414d11c360aa003913fe6811b43d45d9"}], "checks_run": [{"command": "py planning/paradigm-convergence/checks/HUB-AGT-821.py --child", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "NOT_APPLICABLE", "reason": "parent only, after ARC-823 recompiles the registration (D-ESC-1)"}], "deviations": [], "open_risks": [{"risk": "skill compiled into registration; recompile (ARC-823) needed before validate_repo.py", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "git warns LF will become CRLF in both files on next git touch; not investigated", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```