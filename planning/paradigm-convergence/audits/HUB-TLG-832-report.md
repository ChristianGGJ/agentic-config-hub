HUB-TLG-832 done. For a class S spec, the builder now refuses a bare `Acceptance command` label, an empty block and a placeholder block (exit 2). I did not run `validate_repo.py` (A4, the parent's step).

**Change**
- `check_work_class` now takes the first fenced block after the `Acceptance command` label. Its first non-blank line must exist and must not match `<[^<>]+>`.
- It refuses otherwise, with a message naming the Acceptance command.
- Classes M, L and IRREVERSIBLE are unchanged.

**Tests**
- Three new tests in `WorkClassTests`: label without a block, empty block, placeholder block. Each expects exit 2 and "Acceptance command" in the output.
- I changed the `classed()` helper in `WorkClassTests`. It used to insert only the label, so the S fixture had no real command. It now inserts a fenced real command, `py check.py`, by default. That is the fixture the new rule requires, not a weakened assertion.
- No existing test was removed.

**Files written**
- `skills/subagent-briefing/scripts/spawn_brief_builder.py`, sha256 `c4f7773dc8c59e4848c26edaeb69dfe063523d4cad0ece28166358531ea0018d`
- `tests/test_subagent_briefing.py`, sha256 `b13c268abf1d2270f747085c568d4b3eddb514c676f1d438bea4c21cd4c3ff24`

**Checks run**
- `py -B planning/paradigm-convergence/checks/HUB-TLG-832.py --child` exited 0, and the pass code is 0. A1, A2 and A3 passed. A1 fixture codes were label_only 2, empty_block 2, placeholder 2, real 0, l_unchanged 0. A2 showed 3 new tests and linter `--strict` clean on both files. A3 showed the full suite green, with no failures outside the registration-drift test. A4 was skipped in `--child` mode.
- Observation, run by me on the real spec: `py -B -I skills/subagent-briefing/scripts/spawn_brief_builder.py --parent cs-agentic-system-architect --role cs-agent-designer --work-item HUB-AGT-832 --spec planning/paradigm-convergence/specs/HUB-AGT-832.md --phase 4 --paths agents/cs-agentic-system-architect.md --task observe` exited 0. I sent stdout to `/dev/null`; the parent re-runs it and stores it at `audits/HUB-TLG-832-observation.txt`.

**Acceptance:** A1 PASS, A2 PASS, A3 PASS, A4 NOT_APPLICABLE because it is the parent's step after HUB-ARC-834.

**Deviations:** none. **Open risks:** none new. **Awaiting human order:** none; I ran no git write.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-832", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/subagent-briefing/scripts/spawn_brief_builder.py", "sha256": "c4f7773dc8c59e4848c26edaeb69dfe063523d4cad0ece28166358531ea0018d"}, {"path": "tests/test_subagent_briefing.py", "sha256": "b13c268abf1d2270f747085c568d4b3eddb514c676f1d438bea4c21cd4c3ff24"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-TLG-832.py --child", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -I skills/subagent-briefing/scripts/spawn_brief_builder.py --parent cs-agentic-system-architect --role cs-agent-designer --work-item HUB-AGT-832 --spec planning/paradigm-convergence/specs/HUB-AGT-832.md --phase 4 --paths agents/cs-agentic-system-architect.md --task observe", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "NOT_APPLICABLE", "reason": "parent-only step after HUB-ARC-834; skipped in --child mode"}], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```