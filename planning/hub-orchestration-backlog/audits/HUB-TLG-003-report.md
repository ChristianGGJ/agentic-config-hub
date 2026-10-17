## Summary
I closed C10-03 and C10-06 of HUB-TLG-003 in `scripts/validate_repo.py`, with tests in both directions in `tests/test_validate_repo_registration.py`. The acceptance command `py planning/hub-orchestration-backlog/checks/HUB-TLG-003.py` printed `HUB-TLG-003 A1-A5 PASS`. It runs A1 to A4 itself, including the full unit suite, so I did not run the linter or the suite separately.

- **C10-03:**
  - I removed the dead seeding branch that copied `harness/compile-report.json`, its comment and the unused `shutil` import.
  - The `check_registration` docstring now states the deliberate deviation from "exit 0 only". A compiler exit passes only when its sole drift is the temporary report missing.
  - Tests mock the compiler run: report-only drift passes, report missing plus a drifted agent output fails, and a compiler error fails.
- **C10-06:**
  - `check_registration` now lists every `*.md` under `.claude/agents/` and `.agents/agents/`. It fails on a compiled agent with no `agents/<name>.md` source.
  - A new `read_allowed_spawners` reads the `context/spawn-contract.md` section 1 table (rows whose second cell starts with Yes, names in backticks). `check_spawn_tool` fails when the `agent_spawn` holder is not named there.
  - If `context/spawn-contract.md` is absent, as in the older temp-folder tests, the contract check is skipped, so existing tests behave as before. Tests with temporary folders prove both new checks can fail and pass.

## Files written
- `scripts/validate_repo.py`: sha256 `4b1c9f4ee91bb57d9d39692b0ba59f16448716268844dfe53bf31c8090b7f424`
- `tests/test_validate_repo_registration.py`: sha256 `68b54920742a4fb777e891ede568ee85aa8bc2412359c84011f9c412501278b8`

## Acceptance
A1 to A5 all PASS. I made no deviations and no git writes.

## Open risks
None.

## Awaiting a human order
None.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-003", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/validate_repo.py", "sha256": "4b1c9f4ee91bb57d9d39692b0ba59f16448716268844dfe53bf31c8090b7f424"}, {"path": "tests/test_validate_repo_registration.py", "sha256": "68b54920742a4fb777e891ede568ee85aa8bc2412359c84011f9c412501278b8"}], "checks_run": [{"command": "py planning/hub-orchestration-backlog/checks/HUB-TLG-003.py", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```