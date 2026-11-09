HUB-TLG-824 Phase 4 done. The acceptance check `py -B planning/paradigm-convergence/checks/HUB-TLG-824.py --child` exits 0 (A1-A8 PASS, A9 skipped in --child mode).

**Summary**
- `briefing_lib.py`: added `is_placeholder()`. `owner_quotes()` now drops placeholder-only quotes (`<...>`, with or without backticks). `quote_cells()` skips placeholder cells and returns `(id, None)` for any other cell without straight double quotes (bare text, typographic quotes). Docstrings updated. `owner_words_check.py` is untouched; it now also stops counting placeholder quotes, because it shares `owner_quotes()`.
- `spawn_brief_builder.py`: refuses with exit 2 when section 0 holds no owner quote (the message names `0. Original request`). It also refuses an S# claim that is `None` or not a substring of an owner quote, naming the S#.
- `tests/test_stale_rules.py`:
  - REQUIRED literals are now matched against `_checked_lines` output (comments stripped, Change Log table rows exempt), so a clause that survives only in a Change Log row is reported missing.
  - Six REQUIRED rows added for D-OBS-1, D-HASH-1 and D-CLOSE-1, as the spec lists them.
  - One FORBIDDEN row added: `Filled when the item closes` in `templates/work-item-spec.md`.
  - `_mirror()` copies the new files without change. `scan(ROOT) == []` still holds.
- New tests: 3 in `tests/test_subagent_briefing.py` (no owner quote, placeholder-only quote, bare/typographic S# cell with a placeholder not refused) and 1 in `tests/test_stale_rules.py` (REQUIRED clause kept only in a Change Log row is reported). No existing test was removed or weakened. Non-ASCII test data is built with `chr()`.

**Files written (sha256)**
- `skills/subagent-briefing/scripts/spawn_brief_builder.py`: e4a1e62d9d0ac15875eb6140995d81dc0da527e8b957051bc50eb3e061cef7e4
- `skills/subagent-briefing/scripts/briefing_lib.py`: 8d4bf7948cc52e36d988d251294659fe6ff084648999eecce283960229fabd24
- `tests/test_subagent_briefing.py`: bd38b6bc5a0c94125f9cf95d17b8e5809d0e48664e76de665c222e3ace83a3ef
- `tests/test_stale_rules.py`: 5ac6dae671e7687c3e74ce490bad5b815951079aba27cbdb0aeadd708e1553a7

**Checks run**
- `py -B planning/paradigm-convergence/checks/HUB-TLG-824.py --child`: exit 0, pass = 0.
- `py -I scripts/script_contract_linter.py <the four files> --strict`: exit 0 and no findings, after I removed two C8 warnings from my first test draft.
- `py -B -m unittest tests.test_subagent_briefing tests.test_stale_rules`: exit 0 (71 tests).
- `py -B -m unittest discover -s tests`: no failures outside registration drift. The registration-drift test in `test_validate_repo_registration` failed in an earlier run, as expected for `--child`; the check tolerates only that one failure.
- Observation 1: `py -I skills/subagent-briefing/scripts/spawn_brief_builder.py --parent cs-agentic-system-architect --role cs-agent-designer --work-item HUB-AGT-823 --spec planning/paradigm-convergence/specs/HUB-AGT-823.md --phase 4 --paths agents/cs-agent-security-auditor.md --task observe`: exit 0, pass = 0.
- Observation 2: `py -B -m unittest tests.test_stale_rules`: exit 0, pass = 0.

**Acceptance:** A1 to A8 PASS. A9 is NOT_APPLICABLE: it is parent-only, after HUB-ARC-825, and `validate_repo.py` was not run.

**Deviations:** none.

**Open risks**
- LOW, owner cs-agentic-system-architect: the compiled copies under `.claude/skills` and `.agents/skills` are stale until the registration is recompiled (HUB-ARC-825).
- LOW, owner cs-agentic-system-architect: the same `owner_quotes` change reaches the `owner_words_check.py` behaviour. A placeholder-only quote now counts as "no quote" there. This is consistent with the spec, but the SKILL.md prose for that tool was not updated because it is out of scope.

**Awaiting a human order:** none. No git write was run.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-824", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/subagent-briefing/scripts/spawn_brief_builder.py", "sha256": "e4a1e62d9d0ac15875eb6140995d81dc0da527e8b957051bc50eb3e061cef7e4"}, {"path": "skills/subagent-briefing/scripts/briefing_lib.py", "sha256": "8d4bf7948cc52e36d988d251294659fe6ff084648999eecce283960229fabd24"}, {"path": "tests/test_subagent_briefing.py", "sha256": "bd38b6bc5a0c94125f9cf95d17b8e5809d0e48664e76de665c222e3ace83a3ef"}, {"path": "tests/test_stale_rules.py", "sha256": "5ac6dae671e7687c3e74ce490bad5b815951079aba27cbdb0aeadd708e1553a7"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-TLG-824.py --child", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -I scripts/script_contract_linter.py skills/subagent-briefing/scripts/spawn_brief_builder.py skills/subagent-briefing/scripts/briefing_lib.py tests/test_subagent_briefing.py tests/test_stale_rules.py --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest tests.test_subagent_briefing tests.test_stale_rules", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -I -B skills/subagent-briefing/scripts/spawn_brief_builder.py --parent cs-agentic-system-architect --role cs-agent-designer --work-item HUB-AGT-823 --spec planning/paradigm-convergence/specs/HUB-AGT-823.md --phase 4 --paths agents/cs-agent-security-auditor.md --task observe", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest tests.test_stale_rules", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "PASS"}, {"row": "A9", "result": "NOT_APPLICABLE", "reason": "parent-only after HUB-ARC-825; skipped in --child mode"}], "deviations": [], "open_risks": [{"risk": "Compiled copies in .claude/skills and .agents/skills are stale until registration is recompiled", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "owner_words_check.py now treats a placeholder-only quote as no quote via the shared owner_quotes(); SKILL.md prose not updated (out of scope)", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```