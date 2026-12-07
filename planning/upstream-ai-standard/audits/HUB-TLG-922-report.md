# Phase 4 Implementation Report - HUB-TLG-922

## 1. Summary

Implemented `HUB-TLG-922` (Wave 2 security hardening `SEC912-02`..`04` and upstream repository gate extensions) strictly within the 6 granted paths:

- **`SEC912-02` (`scripts/design_package_validator.py`, `scripts/design_package_compiler.py`):**
  - Anchored all `RE_*_ID` regexes and `RE_L1_ID` in `scripts/design_package_validator.py` with `\Z` instead of `$` so trailing newlines (e.g. `"DP-CONI-001\n"`, `"PBI-CONI-01\n"`, `"L1\n"`, `"REQ-001\n"`) are rejected.
  - Added `_validate_rel_output_path` in `scripts/design_package_compiler.py` and wired it into both `build_compiled_outputs` and `write_compiled_outputs`, pre-validating every relative path before creating directories or writing files, and rejecting `..`, `\`, leading `/`, drive prefixes, `agentic/specs` / `agentic/`, or any path resolving outside `os.path.abspath(out_dir)` via `os.path.commonpath`.
  - Added `_targets_agentic_specs` in `scripts/design_package_compiler.py` and rejected explicit `--out` paths matching `agentic/specs` (any consecutive segment pair across raw or resolved path) at the top of `main()` with `AGENT-SPEC-BOUNDARY` and exit code `2` before any validation or write.
- **`SEC912-03` (`scripts/design_package_validator.py`):**
  - Updated `validate_profile_rules` to validate presence and exact types for all 10 `REQUIRED_PROFILE_KEYS` (`profile_id`, `version`, `description` as trimmed non-empty strings; 5 boolean enforcement flags as strict `bool`; `forbidden_local_route_prefixes` and `pbi_forbidden_patterns` as string lists), raising `PROFILE_VIOLATION` on type mismatch rather than falling back silently. Also guarded `validate_ux_contracts` boolean profile lookups against non-bool values.
  - Restricted `GlobalCatalog` ADR exemption in `validate_profile_rules` to non-superseded ADRs (`status != "superseded"`) using word-boundary / identifier-boundary matching (`\bGlobalCatalog\b` and `_matches_entity_token` with `(?<![A-Za-z0-9_-])...(?![A-Za-z0-9_-])`) instead of unanchored substrings.
- **`SEC912-04` & `predev_bench.py` Gate (`scripts/validate_repo.py`):**
  - Extracted `_has_valid_sha256` and enforced non-null 64-hex `profile_sha256` in `_validate_upstream_invalid_fixtures` just like `_validate_upstream_valid_fixtures`.
  - Required `scripts/predev_bench.py` inside `check_upstream_standard` prerequisites (fail-closed if missing) and added `_check_upstream_predev_bench` to run `planning/upstream-ai-standard --json` when present (verifying exit `0`, valid JSON, `tool == "predev_bench"`, and non-empty `metrics`) or `--help` inside minimal temp roots.
- **Unit Tests (`tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_validate_repo_gates.py`):**
  - Added `SCRIPT_CONTRACT_EXEMPT = {"C2": "unittest module, not a CLI tool", "C3": "unittest module, not a CLI tool"}` to `tests/test_design_package_validator.py` and `tests/test_design_package_compiler.py`.
  - Added test-first unit tests (verified failing before the script edits, then passing after) covering `\Z` trailing-newline rejection, profile field type mismatches raising `PROFILE_VIOLATION`, non-superseded `GlobalCatalog` ADR word-boundary exemption, `write_compiled_outputs` traversal rejection and atomic refusal, `--out` targeting `agentic/specs` rejection, missing/failing `predev_bench.py` fail-closed behavior, and invalid-fixture missing `profile_sha256` fail-closed behavior.

## 2. Files written

| Path | sha256 |
|---|---|
| `scripts/design_package_validator.py` | `b72c06cc57ddc8c41ca9699f9d5cb3affd4252a1fc72f7822d49eea20f73348f` |
| `scripts/design_package_compiler.py` | `5b6e715fd6b3ed67e3640d301d1044a23e8c27549fc0e6d2b18d9c5d2543d9c2` |
| `scripts/validate_repo.py` | `298cdfb102ffb81c5598173494244eda5228db802e7456c3f5027a6ad5775e0a` |
| `tests/test_design_package_validator.py` | `c0d05ad1ae53c2c49f044fb5fadfc9de7c6dc472892a8fa69bf1d30b2b9621a4` |
| `tests/test_design_package_compiler.py` | `69c89ea306453ab25132c8d05970abb71c5c8f36015ff828167aa196ffda03e1` |
| `tests/test_validate_repo_gates.py` | `d80dbd6f103c707469b54003716762b03fe6bd769e615521dbd0b9156f578230` |

## 3. Checks run

1. `py -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_validate_repo_gates tests.test_predev_bench` -> exit `0` (expected `0`): 69 tests ran, OK.
2. `py -c "import importlib.util, pathlib; sp=importlib.util.spec_from_file_location('vr','scripts/validate_repo.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); ok, det = m.check_upstream_standard(pathlib.Path('.')); assert ok, det; print('GATE_OK')"` -> exit `0` (expected `0`): printed `GATE_OK`.
3. `py scripts/script_contract_linter.py scripts/design_package_validator.py scripts/design_package_compiler.py scripts/validate_repo.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_validate_repo_gates.py --strict` -> exit `0` (expected `0`): 6 files, 0 errors, 0 warnings, `RESULT: PASS`.
4. `py -B scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict` -> exit `0` (expected `0`): 58 files, 0 errors, 0 warnings, `RESULT: PASS`.
5. `py -B scripts/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --strict --json` -> exit `0` (expected `0`, real-input observation).
6. `py -B -c "import pathlib, scripts.validate_repo as vr; ok, det = vr.check_upstream_standard(pathlib.Path('.')); print('UPSTREAM_OK', ok, 'PREDEV', det['predev_bench'])"` -> exit `0` (expected `0`): `UPSTREAM_OK True PREDEV {'mode': 'json', 'target': 'planning/upstream-ai-standard', 'passed': True, 'error': ''}`.
7. `py -B scripts/validate_repo.py` -> exit `1`: `UPSTREAM STANDARD` PASS (`JSON parsed: 14, Valid: 1, Invalid: 5, Round-trips: 1, predev_bench (json): planning/upstream-ai-standard`), `SCRIPT CONTRACT` PASS (`Files: 123, Errors: 0, Warnings: 57`), `python_compilation` PASS, `agent_audits` PASS, `workflow_validation` PASS, `spawn_tool` PASS; `REGISTRATION` FAIL on `agents/cs-project-planner.md` and `agents/cs-solution-designer.md` (expected per spec sequencing note until `HUB-CTX-922` compiles).

## 4. Acceptance

- **A1:** `PASS` - `py -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_validate_repo_gates tests.test_predev_bench` exited `0` (69 tests OK).
- **A2:** `PASS` - `validate_repo.check_upstream_standard(Path('.'))` returned `(True, ...)` (`GATE_OK`, exit `0`), enforcing invalid-fixture `profile_sha256` and `predev_bench.py` on `planning/upstream-ai-standard`.
- **A3:** `PASS` - `scripts/script_contract_linter.py ... --strict` exited `0` on all 6 modified files with `0` errors and `0` warnings.

## 5. Deviations

None. Only the 6 granted scope files were modified.

## 6. Open risks

- `REGISTRATION` gate drift currently affects `agents/cs-project-planner.md` and `agents/cs-solution-designer.md` in `scripts/validate_repo.py` until `HUB-CTX-922` compiles them via `scripts/agent_compiler.py` (`LOW`, owner: `cs-agentic-system-architect`).
- 9 of 19 normative error codes (`SEC911-10(2)` / `SEC912-04`) remain covered in `tests/test_design_package_validator.py` rather than standalone `conformance/tests/invalid/*.json` fixtures (`LOW`, owner: `cs-agentic-system-architect`).

## 7. Awaiting a human order

- Stage and commit the 6 modified files (`scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, `scripts/validate_repo.py`, `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_validate_repo_gates.py`) -> rollback: `git revert` of that commit (or restore from `planning/upstream-ai-standard/baseline-w2/`).

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-922", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/design_package_validator.py", "sha256": "b72c06cc57ddc8c41ca9699f9d5cb3affd4252a1fc72f7822d49eea20f73348f"}, {"path": "scripts/design_package_compiler.py", "sha256": "5b6e715fd6b3ed67e3640d301d1044a23e8c27549fc0e6d2b18d9c5d2543d9c2"}, {"path": "scripts/validate_repo.py", "sha256": "298cdfb102ffb81c5598173494244eda5228db802e7456c3f5027a6ad5775e0a"}, {"path": "tests/test_design_package_validator.py", "sha256": "c0d05ad1ae53c2c49f044fb5fadfc9de7c6dc472892a8fa69bf1d30b2b9621a4"}, {"path": "tests/test_design_package_compiler.py", "sha256": "69c89ea306453ab25132c8d05970abb71c5c8f36015ff828167aa196ffda03e1"}, {"path": "tests/test_validate_repo_gates.py", "sha256": "d80dbd6f103c707469b54003716762b03fe6bd769e615521dbd0b9156f578230"}], "checks_run": [{"command": "py -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_validate_repo_gates tests.test_predev_bench", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -c \"import importlib.util, pathlib; sp=importlib.util.spec_from_file_location('vr','scripts/validate_repo.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); ok, det = m.check_upstream_standard(pathlib.Path('.')); assert ok, det; print('GATE_OK')\"", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py scripts/design_package_validator.py scripts/design_package_compiler.py scripts/validate_repo.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_validate_repo_gates.py --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --strict --json", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -c \"import pathlib, scripts.validate_repo as vr; ok, det = vr.check_upstream_standard(pathlib.Path('.')); print('UPSTREAM_OK', ok, 'PREDEV', det['predev_bench'])\"", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "REGISTRATION check in scripts/validate_repo.py currently fails on pre-existing drift in agents/cs-project-planner.md and agents/cs-solution-designer.md until HUB-CTX-922 compiles with scripts/agent_compiler.py", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "9 of 19 normative error codes remain covered in tests/test_design_package_validator.py rather than standalone conformance/tests/invalid/*.json fixtures", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": [{"action": "git add and git commit of scripts/design_package_validator.py, scripts/design_package_compiler.py, scripts/validate_repo.py, tests/test_design_package_validator.py, tests/test_design_package_compiler.py, and tests/test_validate_repo_gates.py", "rollback": "git revert of that commit (or restore from planning/upstream-ai-standard/baseline-w2/)"}]}
```
