# HUB-TLG-921 Phase 4 Report - cs-tooling-engineer

## 1. Summary

Implemented `scripts/predev_bench.py` (Python 3.8+ stdlib-only offline Pre-Dev friction benchmark, sibling to `scripts/friction_bench.py`) and `tests/test_predev_bench.py` (`unittest` suite) for work item `HUB-TLG-921` (`planning/upstream-ai-standard/specs/HUB-TLG-921.md`, `SPEC-UP-06` section 4).

Key delivered behavior:
- CLI interface: positional `engagement_dir`, optional `--design-report <path>` (repeatable), `--execution-report <friction_bench.json>`, `--json`, and `--help`, adhering strictly to Script Contract `C1`-`C8` (ASCII stdout/stderr, English-only prose/identifiers, zero network or LLM calls).
- Reports the 9 separate deterministic metrics without any composite score (`owner_questions`, `gate_review_rounds`, `blocking_open_questions`, `class_escalation_rate`, `aidor_first_pass_rate`, `spike_count`, `spike_disposal_rate`, `post_handoff_design_defects`, `scope_deviations`), reporting explicit `"n/a"` plus `metric_sources` detail/sources whenever an underlying artifact is absent rather than guessing `0`.
- When `--execution-report` is supplied, validates the `friction_bench.py` JSON shape and emits `execution_comparison` keyed by `engagement_id` comparing Pre-Dev and execution metrics side by side.
- Skips malformed/undecodable files inside `engagement_dir` under `skipped` while exiting `2` on missing `engagement_dir` or invalid explicit `--design-report` / `--execution-report` inputs.

## 2. Files written

- `scripts/predev_bench.py` - sha256 `ef6b2670c9e9d5abc3d2de4296561f1e3e253284387aff3d7b94862e52e0b234`
- `tests/test_predev_bench.py` - sha256 `a58aa641ba38692e00f4fed7294f44acb91aef74374708c9a626259a04256ed4`

## 3. Checks run

- `py -m unittest tests.test_predev_bench` -> exit `0` (expected `0`; 11 tests OK covering `--help`, missing `engagement_dir`, invalid `--execution-report` / `--design-report`, unmatched `--execution-report`, all-`"n/a"` empty dir, partial dir, full synthetic engagement with design package + spikes + AI-DoR rounds + elicitation + `--execution-report`, malformed input skip, no composite words, ASCII table output, and real-input `planning/upstream-ai-standard` determinism).
- `py scripts/predev_bench.py planning/upstream-ai-standard --json` -> exit `0` (expected `0`; `engagement_id: "upstream-ai-standard"`, `owner_questions: 12`, `gate_review_rounds: 6`, `blocking_open_questions: "n/a"`, `class_escalation_rate: 0.0`, `aidor_first_pass_rate: "n/a"`, `spike_count: "n/a"`, `spike_disposal_rate: "n/a"`, `post_handoff_design_defects: 0`, `scope_deviations: 0`, `skipped: []`).
- `py scripts/script_contract_linter.py scripts/predev_bench.py tests/test_predev_bench.py --strict` -> exit `0` (expected `0`; `Files: 2   Errors: 0   Warnings: 0   RESULT: PASS`).
- `py scripts/script_contract_linter.py scripts/predev_bench.py tests/test_predev_bench.py --strict --strict-warnings` -> exit `0` (expected `0`; `Files: 2   Errors: 0   Warnings: 0   RESULT: PASS`).
- `py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict` -> exit `0` (expected `0`; `Files: 58   Errors: 0   Warnings: 0   RESULT: PASS`).
- `py scripts/validate_repo.py` -> exit `1` (expected `0`): `scripts/predev_bench.py` and `tests/test_predev_bench.py` passed compilation and `SCRIPT CONTRACT` (`123` files, `0` errors), `SPAWN TOOL` passed, and `UPSTREAM STANDARD` passed; overall failed solely at `REGISTRATION` on pre-existing Wave 2 drift in `agents/cs-project-planner.md` and `agents/cs-solution-designer.md` awaiting `HUB-CTX-922` (`agent_compiler.py` recompile).
- `py -m unittest discover -s tests` -> exit `1` (expected `0`): ran `964` tests (`963` passed, `1` pre-existing failure in `tests/test_validate_repo_registration.py::RegistrationTests::test_real_tree_has_no_drift` for the same pre-existing uncompiled `agents/cs-project-planner.md` and `agents/cs-solution-designer.md`).

## 4. Acceptance

- `A1`: `PASS` - `py -m unittest tests.test_predev_bench` exited `0` (11/11 tests passing).
- `A2`: `PASS` - `py scripts/predev_bench.py planning/upstream-ai-standard --json` exited `0` with deterministic JSON metrics and explicit `"n/a"` for unobserved dimensions.
- `A3`: `PASS` - `py scripts/script_contract_linter.py scripts/predev_bench.py tests/test_predev_bench.py --strict` exited `0` with `0` errors and `0` warnings.

## 5. Deviations

None. Only the two granted paths (`scripts/predev_bench.py` and `tests/test_predev_bench.py`) were written.

## 6. Open risks

- `LOW` (`cs-agentic-system-architect`): Pre-existing Wave 2 agent registration drift on `agents/cs-project-planner.md` and `agents/cs-solution-designer.md` causes `scripts/validate_repo.py` (`REGISTRATION`) and `tests/test_validate_repo_registration.py::test_real_tree_has_no_drift` to fail until `HUB-CTX-922` runs `scripts/agent_compiler.py`.
- `LOW` (`cs-tooling-engineer`): `scripts/validate_repo.py` does not yet check `scripts/predev_bench.py` inside `check_upstream_standard` (out of scope for `HUB-TLG-921`; scheduled in `manifest-w2.md` under `HUB-TLG-922`).

## 7. Awaiting a human order

- Commit `scripts/predev_bench.py` and `tests/test_predev_bench.py` for `HUB-TLG-921` (rollback: `git revert` of that commit).

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-921", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/predev_bench.py", "sha256": "ef6b2670c9e9d5abc3d2de4296561f1e3e253284387aff3d7b94862e52e0b234"}, {"path": "tests/test_predev_bench.py", "sha256": "a58aa641ba38692e00f4fed7294f44acb91aef74374708c9a626259a04256ed4"}], "checks_run": [{"command": "py -m unittest tests.test_predev_bench", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/predev_bench.py planning/upstream-ai-standard --json", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py scripts/predev_bench.py tests/test_predev_bench.py --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py scripts/predev_bench.py tests/test_predev_bench.py --strict --strict-warnings", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/validate_repo.py", "exit_code": 1, "expected_exit_code": 0}, {"command": "py -m unittest discover -s tests", "exit_code": 1, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "Pre-existing Wave 2 agent registration drift on agents/cs-project-planner.md and agents/cs-solution-designer.md causes validate_repo.py REGISTRATION and test_validate_repo_registration.py::test_real_tree_has_no_drift to fail until HUB-CTX-922 runs scripts/agent_compiler.py", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "scripts/validate_repo.py does not yet run predev_bench.py inside check_upstream_standard (out of scope for HUB-TLG-921; scheduled for HUB-TLG-922)", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": [{"action": "git commit of scripts/predev_bench.py and tests/test_predev_bench.py for HUB-TLG-921", "rollback": "git revert of that commit"}]}
```
