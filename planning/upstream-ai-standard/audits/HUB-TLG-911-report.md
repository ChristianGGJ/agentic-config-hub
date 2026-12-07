# HUB-TLG-911 Phase 4 Report - cs-tooling-engineer

## 1. Summary

Implemented the deterministic offline AI-DoR Design Package validator at `scripts/design_package_validator.py` and its stdlib `unittest` suite at `tests/test_design_package_validator.py` against `planning/upstream-ai-standard/specs/HUB-TLG-911.md` and `standards/upstream-agentic-standard/` (`SPEC-UP-01`..`SPEC-UP-06`, `conformance/README.md`, all 7 schemas under `conformance/schemas/`, `conformance/profiles/enterprise-erp.json`, and all 6 fixtures under `conformance/tests/`).

Key delivered capabilities:
- CLI interface (`package_path`, `--profile <profile.json>`, `--strict`, `--json`, `--help`) adhering to Script Contract `C1`-`C8` (Python 3.8+ stdlib only, pure ASCII output, English prose/identifiers, zero outbound network/LLM calls).
- SHA-256 computation (`package_sha256` and `profile_sha256` or `null` when `--profile` is omitted) and `aidor-report.schema.json` JSON output.
- Enforcement of all 19 normative error codes in `conformance/README.md`, including `destructive_backfill_required` (`ADR-*` + `work_class` in `["L", "IRREVERSIBLE"]`), `closure_targets[]` completeness for `REQ-*`/`BR-*`/`INV-*`, `home_type == "none"` justification guard (`>= 12` chars and non-placeholder), Class `S` `D-UP-04` gate (`resumable_from_request_and_diff: true` and empty `high_risk_items`), and `FSM_CASCADE_INVALID` verification against both local `state_machines[]` transition events and `contracts_and_ui.event_contracts[].name`.
- Verified `valid/coni-minimal-design-package.json` passes with exit code `0` under `--profile enterprise-erp.json --strict --json`, and all 5 `invalid/*.json` fixtures exit `1` with exact `set(actual_codes) == set(expected_errors)` and zero unintended noise.

## 2. Files written

- `scripts/design_package_validator.py` - sha256 `6067dfdb8f4db1a0ab84463e8fddd0eef085ab6266737ecc5c7b85ddfc8b20f2`
- `tests/test_design_package_validator.py` - sha256 `a1f9315a653f8ccdf21bd2cd1ab1186ba12fd15ca955709d291008faa14b8eb4`

## 3. Checks run

- `py -m unittest tests.test_design_package_validator` -> exit `0` (expected `0`; 20 tests OK, covering valid fixture, all 5 invalid fixtures with exact error sets, and all 19 normative error codes)
- `py scripts/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --strict --json` -> exit `0` (expected `0`; `passed: true`, `package_sha256`: `25b389c941cc92fa85ec72b994a2b4a6118980c7530f2d64602024cb9f3c597c`, `profile_sha256`: `b5d88dd77227f0d86fe40801ee4939b846d38491fe31b457792ac939ff32e`, `errors: []`, `warnings: []`)
- `py scripts/script_contract_linter.py scripts/design_package_validator.py tests/test_design_package_validator.py --strict` -> exit `0` (expected `0`; 2 files, 0 errors, 0 warnings)
- `py scripts/script_contract_linter.py scripts/design_package_validator.py tests/test_design_package_validator.py --strict --strict-warnings` -> exit `0` (expected `0`; 2 files, 0 errors, 0 warnings)
- `py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict` -> exit `0` (expected `0`; 54 files, 0 errors, 0 warnings)
- `py -m unittest discover -s tests` -> exit `0` (expected `0`; 934 tests OK)
- `py scripts/validate_repo.py` -> exit `0` (expected `0`; OVERALL PASS)

## 4. Acceptance

- `A1`: `PASS` - `py -m unittest tests.test_design_package_validator` exited `0` (20 tests passing, verifying `valid/coni-minimal-design-package.json`, exact `set(actual_codes) == set(expected_errors)` on all 5 `invalid/*.json` fixtures, and all 19 error codes).
- `A2`: `PASS` - `py scripts/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --strict --json` exited `0` with valid `aidor-report.schema.json` output.
- `A3`: `PASS` - `py scripts/script_contract_linter.py scripts/design_package_validator.py tests/test_design_package_validator.py --strict` exited `0` with 0 errors and 0 warnings.

## 5. Deviations

None. Only the two granted paths (`scripts/design_package_validator.py` and `tests/test_design_package_validator.py`) were written.

## 6. Open risks

- `LOW` (`cs-agentic-system-architect`): `scripts/validate_repo.py` was out of scope for `HUB-TLG-911` and does not yet invoke `design_package_validator.py` against `standards/upstream-agentic-standard/conformance/tests/` as part of the repository-wide gate.

## 7. Awaiting a human order

- Commit `scripts/design_package_validator.py` and `tests/test_design_package_validator.py` for `HUB-TLG-911` (rollback: `git revert` of that commit).

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-911", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/design_package_validator.py", "sha256": "6067dfdb8f4db1a0ab84463e8fddd0eef085ab6266737ecc5c7b85ddfc8b20f2"}, {"path": "tests/test_design_package_validator.py", "sha256": "a1f9315a653f8ccdf21bd2cd1ab1186ba12fd15ca955709d291008faa14b8eb4"}], "checks_run": [{"command": "py -m unittest tests.test_design_package_validator", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --strict --json", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py scripts/design_package_validator.py tests/test_design_package_validator.py --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -m unittest discover -s tests", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/validate_repo.py", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "scripts/validate_repo.py was out of scope for HUB-TLG-911 and does not yet invoke design_package_validator.py against conformance fixtures", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": [{"action": "git commit of scripts/design_package_validator.py and tests/test_design_package_validator.py for HUB-TLG-911", "rollback": "git revert of that commit"}]}
```
