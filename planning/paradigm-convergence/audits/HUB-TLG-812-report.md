HUB-TLG-812: I wrote tests/test_stale_rules.py. The child acceptance run (`py -B planning/paradigm-convergence/checks/HUB-TLG-812.py --child`) exits 0 (RESULT: PASS). A1-A6 pass; A7 is skipped in --child mode, so it is yours to run.

**Summary**
- The module has the `REQUIRED` and `FORBIDDEN` tables at module level, and a `scan(root)` function that returns finding strings.
- Missing files are reported as findings, not crashes. Files are read as UTF-8 with CRLF normalized.
- Lines under a `## Change Log` heading are exempt from `FORBIDDEN`.
- The docstring says it "proves text, not compliance".
- It has four tests: clean repo, forbidden literal injected, required literal removed, and the Change Log exemption. The three probe tests run on a temp copy.
- `FORBIDDEN` uses globs for `context/*.md` and `agents/cs-*.md`.

**Decision for you:** `REQUIRED` literals are matched with whitespace collapsed. The clause "never summarized, reordered, merged or omitted" wraps across lines in agents/cs-agentic-system-architect.md (line 110 onward), so an exact match failed A3 on the real tree. I judged this a precision fix, not a weakened assertion. A required clause that is rewrapped still counts as present, but a changed word does not.

**Files written**
- tests/test_stale_rules.py, sha256 b7dcd6384d808e54d9c3a42319690178da0b88e943a8dd5b922eb4d3245f4a4d. Its hash changed after my last read of the file; the hash above is from my final run.

**Checks run** (all passed with exit 0)
- The acceptance script above.
- Inside it, `python -B -m unittest tests.test_stale_rules` and `python -m unittest discover -s tests`.
- Inside it, `script_contract_linter.py tests/test_stale_rules.py --strict`.

**Acceptance:** A1 PASS, A2 PASS, A3 PASS, A4 PASS, A5 PASS, A6 PASS, A7 NOT_APPLICABLE (parent only).

**Deviations:** none.

**Open risks:** none beyond the stated limit that the guard proves text, not compliance.

**Awaiting a human order:** none; no git write was executed.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-812", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "tests/test_stale_rules.py", "sha256": "b7dcd6384d808e54d9c3a42319690178da0b88e943a8dd5b922eb4d3245f4a4d"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-TLG-812.py --child", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "NOT_APPLICABLE", "reason": "parent only (child mode skips validate_repo.py)"}], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```