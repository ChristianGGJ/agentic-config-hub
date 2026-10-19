HUB-TLG-301 is implemented in `scripts/agent_compiler.py` and `tests/test_agent_compiler.py`. The acceptance script exits 0 (parts A to I all PASS), the compiler suite passes, and the linter `--strict` passes on both files.

## 1. Summary
- **Line endings (SEC203-04).** Skill files are now hashed, compared and recorded with CRLF read as LF. Text skill files are written LF. A file containing a NUL byte is treated as binary and copied and recorded byte for byte.
- **Migration (Q-2).** A registered file whose recorded hash matches under any of three forms (raw, normalised, or its CRLF form) counts as the compiler's own. The next compile rewrites the report with normalised hashes. A real hand edit is still refused.
- **Report and journal (SEC103-03).** A new `report_link_problems` runs before the report is read. It applies the link check to the report and `<report>.pending` paths. Both under the root and outside it, a link or junction is refused with `E-OUTPUT-FOREIGN`, and nothing is written behind it.
- **Source skill folders (SEC103-04).**
  - A source skill folder that is a link or junction is refused with `E-SKILL-MISSING`, and the message names it. I reused that existing code rather than add a new one.
  - A link inside a source skill is still skipped and never copied. It is now reported as warning `W-SKILL-LINK`, which names it.
- **Test hygiene (SEC103-09).** The three Python subprocess calls in the test file now pass `-B`.
- **Tests.** 9 new tests in `TestLineEndingsAndReportLinks`, 172 in total against 163 before. Against the baseline compiler, 7 of the 172 fail.

## 2. Files written
- `scripts/agent_compiler.py`: `41a396e3f57ec11ffe8a5f0fa78cac2b1fcaeedac614902fe217fc7868b688a6`
- `tests/test_agent_compiler.py`: `f6ad9b3d900d76139855466590cc3d8a70f3d511576b4b447f2c78bd76dff8f1`

## 3. Checks run (expected exit code 0 for each)
- `py -B -m unittest tests.test_agent_compiler`: exit 0 (172 tests OK).
- `py -B scripts/script_contract_linter.py scripts/agent_compiler.py tests/test_agent_compiler.py --strict`: exit 0.
- `py -B planning/hub-backlog-1/checks/HUB-TLG-301.py`: exit 0, run twice. The first run printed the part-by-part PASS output. The second run confirmed the exit code.
- I did not run the repo-wide `python -m unittest discover -s tests` or `validate_repo.py`, and I never ran the compiler against the hub root.

## 4. Acceptance
A1 to A9: all PASS.

No existing test was changed or weakened. None of them pinned the old raw-byte behaviour.

## 5. Deviations
None.

## 6. Open risks
- **Low, owner `cs-agentic-system-architect`:** the hub's own `.claude/` and `.agents/` skill copies and `compile-report.json` hold raw-byte hashes. The next compile migrates them. That recompile is the parent's, as the spec states.
- **Low, owner `cs-tooling-engineer`:** the early `E-OUTPUT-FOREIGN` return for a linked report path emits no per-agent rows in the result. Existing early aborts behave the same way.

## 7. Awaiting a human order
None. I made no git writes.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-301", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/agent_compiler.py", "sha256": "41a396e3f57ec11ffe8a5f0fa78cac2b1fcaeedac614902fe217fc7868b688a6"}, {"path": "tests/test_agent_compiler.py", "sha256": "f6ad9b3d900d76139855466590cc3d8a70f3d511576b4b447f2c78bd76dff8f1"}], "checks_run": [{"command": "py -B -m unittest tests.test_agent_compiler", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py scripts/agent_compiler.py tests/test_agent_compiler.py --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B planning/hub-backlog-1/checks/HUB-TLG-301.py", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "PASS"}, {"row": "A9", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "Hub's own .claude/.agents skill copies and compile-report.json hold raw-byte hashes; the next compile migrates them (the parent's recompile)", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "The early E-OUTPUT-FOREIGN return for a linked report path emits no per-agent rows in the result, like existing early aborts", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```