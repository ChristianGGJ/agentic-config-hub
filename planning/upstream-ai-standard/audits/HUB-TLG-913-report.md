## 1. Summary

Implemented work item `HUB-TLG-913` in Phase 4 (`IMPLEMENTATION`):
- Added `check_upstream_standard(repo_root)` and supporting helpers (`_ascii`, `_parse_json_report`, `_validate_upstream_valid_fixtures`, `_validate_upstream_invalid_fixtures`, `_round_trip_upstream_compiler`, `_print_upstream_standard_section`) to `scripts/validate_repo.py` and wired it into `main(argv=None)` (`overall_passed`, `--json` `"upstream_standard"` key, and ASCII human report section) while preserving all existing checks, flags, exit codes, and report keys.
- `check_upstream_standard(repo_root)` fails closed if `standards/upstream-agentic-standard/conformance/`, `conformance/profiles/enterprise-erp.json`, `scripts/design_package_validator.py`, or `scripts/design_package_compiler.py` is missing or if `conformance/tests/valid/` or `conformance/tests/invalid/` has zero `.json` fixtures; parses all `.json` files under `conformance/schemas/`, `conformance/profiles/`, and `conformance/tests/`; validates every `valid/*.json` with `design_package_validator.py --profile ... --strict --json` (exit `0` and 64-hex `profile_sha256`); validates every `invalid/*.json` (exit `1`, `passed == False`, `set(actual_codes) == set(expected_errors)`); and runs a `design_package_compiler.py --adapter consede-erp --profile ...` compile + `--check` round-trip in `tempfile.TemporaryDirectory()`, asserting `agentic/specs/` is never created and `--check` exits `0`.
- Extended `tests/test_validate_repo_gates.py` (test-first, observing 11 failures before implementing `scripts/validate_repo.py`) with `UpstreamStandardGateTests` covering positive `REPO_ROOT` execution, `main(["--json"])` wiring, and fail-closed negative tests (missing conformance tree, missing profile, missing validator/compiler scripts, empty `valid/`/`invalid/` folders, malformed JSON fixture and schema, valid fixture failing validation, invalid fixture error-code mismatch, compiler `--check` mismatch, and compiler creating `agentic/specs/`).

## 2. Files written

- `scripts/validate_repo.py` (`sha256`: `70231ce47b553eeb4ea347942da42640841db04a2ba8b2b19be82378eae2dd32`)
- `tests/test_validate_repo_gates.py` (`sha256`: `e98cdefebd8cec137f381702b65a047535b27e654fde74e37fb14eaf18ba3c14`)

## 3. Checks run

- `py scripts/validate_repo.py` -> exit `0` (expected `0`); `UPSTREAM STANDARD` section reports `JSON parsed: 14   Valid: 1   Invalid: 5   Round-trips: 1`, `[PASS] upstream standard`, `OVERALL (incl. script contract): PASS`.
- `py scripts/validate_repo.py --json` -> exit `0` (expected `0`); `"passed": true`, includes `"upstream_standard"` with `"passed": true`, `json_files_parsed: 14`, 1 valid fixture, 5 invalid fixtures, and 1 `consede-erp` compiler round-trip (`files_written: 10`, `files_checked: 10`).
- `py scripts/validate_repo.py --help` -> exit `0` (expected `0`).
- `py -m unittest tests/test_validate_repo_gates.py tests/test_validate_repo_registration.py` -> exit `0` (expected `0`); 41 tests ran, `OK`.
- `py -m unittest discover -s tests` -> exit `0` (expected `0`); 953 tests ran in 101.603s, `OK`.
- `py scripts/script_contract_linter.py scripts/validate_repo.py tests/test_validate_repo_gates.py --strict` -> exit `0` (expected `0`); `Files: 2   Errors: 0   Warnings: 0`.
- `py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict` -> exit `0` (expected `0`); `Files: 56   Errors: 0   Warnings: 0`.

## 4. Acceptance

- `A1` (`py scripts/validate_repo.py --json` exits `0` with `"upstream_standard"`): **PASS** - `py scripts/validate_repo.py` and `py scripts/validate_repo.py --json` both exited `0` with `"upstream_standard.passed": true`.
- `A2` (`py -m unittest discover -s tests` exits `0`): **PASS** - full suite ran 953 tests and exited `0`, including all 11 new tests in `UpstreamStandardGateTests`.
- `A3` (`py scripts/script_contract_linter.py scripts/validate_repo.py tests/test_validate_repo_gates.py --strict` exits `0`): **PASS** - 0 errors, 0 warnings across both modified files.

## 5. Deviations

None. Only the two granted paths (`scripts/validate_repo.py` and `tests/test_validate_repo_gates.py`) were modified.

## 6. Open risks

None identified. All existing report keys are preserved, temporary compiler artifacts remain confined to `tempfile.TemporaryDirectory()`, and `run_command` sets `PYTHONDONTWRITEBYTECODE="1"`.

## 7. Awaiting a human order

- Commit `scripts/validate_repo.py` and `tests/test_validate_repo_gates.py` for `HUB-TLG-913` (not executed per S1). Rollback: `git revert` of that commit or restore from `planning/upstream-ai-standard/baseline-w1/`.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-913", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/validate_repo.py", "sha256": "70231ce47b553eeb4ea347942da42640841db04a2ba8b2b19be82378eae2dd32"}, {"path": "tests/test_validate_repo_gates.py", "sha256": "e98cdefebd8cec137f381702b65a047535b27e654fde74e37fb14eaf18ba3c14"}], "checks_run": [{"command": "py scripts/validate_repo.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/validate_repo.py --json", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/validate_repo.py --help", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -m unittest tests/test_validate_repo_gates.py tests/test_validate_repo_registration.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -m unittest discover -s tests", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py scripts/validate_repo.py tests/test_validate_repo_gates.py --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS", "reason": "py scripts/validate_repo.py and py scripts/validate_repo.py --json exited 0 with upstream_standard.passed=true (14 JSON parsed, 1 valid, 5 invalid, 1 consede-erp round-trip)."}, {"row": "A2", "result": "PASS", "reason": "py -m unittest discover -s tests exited 0 (953 tests OK), including all 11 new UpstreamStandardGateTests cases in tests/test_validate_repo_gates.py."}, {"row": "A3", "result": "PASS", "reason": "py scripts/script_contract_linter.py scripts/validate_repo.py tests/test_validate_repo_gates.py --strict exited 0 with 0 errors and 0 warnings."}], "deviations": [], "open_risks": [], "awaiting_human_order": [{"action": "git commit of scripts/validate_repo.py and tests/test_validate_repo_gates.py for HUB-TLG-913", "rollback": "git revert of that commit or restore from planning/upstream-ai-standard/baseline-w1/"}]}
```
