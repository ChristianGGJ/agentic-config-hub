## HUB-TLG-108: not complete. The acceptance script exits 1 on A4, and I fired `escalation_trigger`.

### 1. Summary
- **Syntax check.** `check_python_syntax()` in `scripts/validate_repo.py` now uses an in-process `compile(bytes, path, "exec")`, so it writes no `.pyc`. The set of files checked is unchanged. A syntax error still fails the check and names the file.
- **Fail-closed contract check.** `check_script_contract()` now fails when `errors` is missing or not an integer, and the message says so. `errors: 0` passes, `errors > 0` fails, and warnings never fail.
- **Second `.pyc` source, not in the spec.** The first run of the acceptance script (part A) still left `scripts/__pycache__/schema_lite.cpython-312.pyc`. The cause is `check_registration` running `agent_compiler.py` as a child process, which imports `schema_lite`. I set `PYTHONDONTWRITEBYTECODE=1` in the environment of `run_command`, plus `import os`. This stays inside the granted file. Part A now passes with 0 paths created or changed.
- **Tests.** `tests/test_validate_repo_gates.py` is new. It has 6 tests and loads the module from `HUB_VALIDATE_REPO`, defaulting to the repo's `scripts/validate_repo.py`.

### 2. Files written
- `scripts/validate_repo.py`: `b0f883d769d24e31a0ead89c4a3d095aeb23d27e7c690ad7e10fc88e91021dab`
- `tests/test_validate_repo_gates.py`: `b8aedea01c50da9d5d60689c1903deb9dcc6c4b59eea0525de15c6c07b06a7aa`

### 3. Checks run
- `py -B tests/test_validate_repo_gates.py`: exit 0, expected 0.
- `py -B planning/hub-tooling-fixes/checks/HUB-TLG-108.py`: exit 1, expected 0. Parts A, B, C and E pass. Part D fails.
- `py -B -m unittest tests.test_validate_repo_registration`: 1 failure, `test_real_tree_has_no_drift`.

### 4. Acceptance
- **A1:** PASS.
- **A2:** PASS.
- **A3:** PASS.
- **A5:** PASS.
- **A4:** FAIL. The new test file passes, reads `HUB_VALIDATE_REPO`, and fails against the baseline (`failures=1, errors=1`). The registration suite does not stay green.

### 5. Deviations
- None in written files. The `run_command` env change is the one addition beyond the spec's two defects. It is inside the granted file.

### 6. Why A4 fails
`test_real_tree_has_no_drift` fails because `agent_compiler.py --check` reports drift. The generated copies under `.claude/skills/` and `.agents/skills/` differ from their sources, and `scripts/harness/compile-report.json` is missing. The drifting files are all skill scripts:
- `mcp-server-builder/scripts/openapi_to_mcp.py`
- `skill-tester/scripts/quality_scorer.py` and `skill_validator.py`
- `autoresearch-agent/scripts/log_results.py`, `run_experiment.py` and `setup_experiment.py`
- `subagent-briefing/scripts/spawn_prompt_auditor.py`

I did not edit any of them. My guess is that the sibling children (HUB-TLG-105..107) are editing those sources. I did not confirm that, and I did not run the compiler to regenerate the copies, which would write generated files outside my grant. The failure is probably not caused by my change, but I haven't shown that. Re-running A4 after the siblings finish and the copies are recompiled would settle it.

### 7. Open risks
- A4 stays red until the generated copies are recompiled after the sibling work. Severity MEDIUM, owner `cs-agentic-system-architect`.
- A plain `validate_repo.py` run still exits 1 on this tree because of that drift. This is not new.

### 8. Awaiting a human order
- Running `scripts/agent_compiler.py` to regenerate `.claude/` and `.agents/` once the siblings finish. Rollback: restore the generated copies from git.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-108", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "escalation_trigger", "files_written": [{"path": "scripts/validate_repo.py", "sha256": "b0f883d769d24e31a0ead89c4a3d095aeb23d27e7c690ad7e10fc88e91021dab"}, {"path": "tests/test_validate_repo_gates.py", "sha256": "b8aedea01c50da9d5d60689c1903deb9dcc6c4b59eea0525de15c6c07b06a7aa"}], "checks_run": [{"command": "py -B tests/test_validate_repo_gates.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B planning/hub-tooling-fixes/checks/HUB-TLG-108.py", "exit_code": 1, "expected_exit_code": 0}, {"command": "py -B -m unittest tests.test_validate_repo_registration", "exit_code": 1, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "FAIL", "reason": "new tests pass and fail on baseline, but test_validate_repo_registration test_real_tree_has_no_drift fails: agent_compiler --check reports drift in generated copies of skill scripts, files outside my grant"}, {"row": "A5", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "Registration drift in .claude/.agents copies of skill scripts keeps A4 red until recompiled after sibling edits", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": [{"action": "Run scripts/agent_compiler.py to regenerate .claude/ and .agents/ after sibling work finishes", "rollback": "git checkout of the generated copies"}]}
```