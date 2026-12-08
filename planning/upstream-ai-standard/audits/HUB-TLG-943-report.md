# HUB-TLG-943 Phase 4 Implementation Report (`cs-tooling-engineer`)

## 1. Summary

Backported the 4 verified W4.1 hardening improvements from `ecosystems/_local/consede-erp/agentic/tools/` into the Hub development plane (`scripts/` and `tests/`) for work item `HUB-TLG-943` with zero edits outside the 6 granted paths (Python 3.8+ stdlib only, pure ASCII, LF newlines, Hub docstrings and banners preserved):

1. `scripts/design_package_validator.py`: Updated `validate_pbi_tech_leak()` to validate optional `profile["pbi_prose_forbidden_patterns"]` (`PROFILE_VIOLATION` on non-str-list or invalid regex), scan `pbi_drafts`, `requirements`, `business_flows` prose, `business_rules`, and PBI-referenced `acceptance_criteria[]` (`given`/`when`/`then` collected via `pbi_drafts[].ac_ids`) against `compiled_base + compiled_prose_extra`, scan `business_flows[].commands` and `business_flows[].domain_events` only against `compiled_base`, and preserve full backwards compatibility when `profile` is `None` or omits `pbi_prose_forbidden_patterns`. Hub module docstring and `Usage:` preserved.
2. `scripts/design_package_compiler.py`: Updated `_render_ado_briefs()` to emit `- **Origen:**` under each `### FL-...` using `origen_detail` when non-empty or `(l1_id date)` from `original_request`; added `_resolve_cm_target_entity()` and updated `_render_er_mermaid()` so `primary_entity_name` keeps the first `AggregateRoot` and multi-root `context_map` edges resolve cleanly (`target_entity` -> context/relationship name matching -> first `AggregateRoot` fallback). Hub module docstring and `_banner()` citing `scripts/design_package_compiler.py` preserved.
3. `scripts/predev_bench.py`: Updated `measure_owner_questions()` to collect `hot_spot_ids` (and `(package_id, hot_spot_id)` pairs when `package_id` is available) from `design_packages[].hot_spots[]`, skip matching telemetry elicitation/owner-question events (`hot_spot_id` or `hs_id`), and deduplicate repeated telemetry `hot_spot_id` entries. Hub module docstring citing `scripts/friction_bench.py` and `--json` behavior preserved.
4. `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_predev_bench.py`: Added targeted regression tests covering PBI/AC/flow prose tech-leak scanning, `commands`/`domain_events` allowance, `pbi_prose_forbidden_patterns` `PROFILE_VIOLATION` and omission fallback, `ado-briefs/PBI-*.md` `- **Origen:**` + Hub banner, multi-root ER Mermaid context routing with `--check` parity, and `predev_bench` `hot_spot_id`/`hs_id` telemetry deduplication.

## 2. Files written

- `scripts/design_package_validator.py` (sha256: `6080c827b6aacce6b9a2a7716db0ce260db9211ac3b33e0ebe5050ed36817522`, ASCII, LF)
- `scripts/design_package_compiler.py` (sha256: `5e0113b71173fa709a7c4017843cea2ba8086d137713c7c79593d9df31a2053e`, ASCII, LF)
- `scripts/predev_bench.py` (sha256: `c4cbef39f3c845203cc9f014521f074fd663fb3e0e390b68b140ba361aa37a5e`, ASCII, LF)
- `tests/test_design_package_validator.py` (sha256: `5224b1e8758ad905d8e4c4f98dc5c29016a47bf1844f872e6787f16aad580e9c`, ASCII, LF)
- `tests/test_design_package_compiler.py` (sha256: `f935be7e49531a3830ac5e35f8833deb44b31414d7c87f6ef0117b2594e6269d`, ASCII, LF)
- `tests/test_predev_bench.py` (sha256: `1e01c15d63a8764e43c23af964d408db3908c155935227ea2bea309a9263d512`, ASCII, LF)

## 3. Checks run

- `py -B scripts/script_contract_linter.py --strict scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py`: exit `0` (expected `0`) — `Files: 6   Errors: 0   Warnings: 0   RESULT: PASS`.
- `py -B -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_predev_bench tests.test_validate_repo_gates`: exit `0` (expected `0`) — `Ran 77 tests in 18.601s`, `OK`.
- `py -B scripts/validate_repo.py`: exit `0` (expected `0`) — `OVERALL (incl. script contract): PASS` (`UPSTREAM STANDARD`: 14 JSON parsed, 1 valid, 5 invalid, 1 compiler `--check` round-trip, `predev_bench` PASS).
- `py -B -m unittest discover -s tests`: exit `0` (expected `0`) — `Ran 985 tests in 117.641s`, `OK`.
- Real-input observation (`design_package_validator.py`): `py -B scripts/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --strict --json` -> exit `0` (expected `0`), `"passed": true`, `"package_id": "DP-CONI-001"`.
- Real-input observation (`predev_bench.py`): `py -B scripts/predev_bench.py planning/upstream-ai-standard --json` -> exit `0` (expected `0`), `"tool": "predev_bench"`, `owner_questions=12`, `gate_review_rounds=12`.
- Real-input observation (`design_package_compiler.py` compile + `--check` in cleaned OS temp dir): `py -B scripts/design_package_compiler.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --out <os_temp> --adapter consede-erp --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --check --json` -> exit `0` (expected `0`), `"passed": true`, `mismatches: []`.

## 4. Acceptance

- **A1:** `PASS` — All 6 granted files backport the W4.1 hardening cleanly with Hub banners/docstrings intact, `script_contract_linter.py --strict` reports 0 errors / 0 warnings, all 4 target unittest modules (`77` tests) + full test suite (`985` tests) + `validate_repo.py` exit `0`, pure ASCII (`non_ascii=0`) and LF (`cr=False`), zero writes outside the 6 granted paths.

## 5. Deviations

None.

## 6. Open risks

None.

## 7. Awaiting a human order

- Commit of `HUB-TLG-943` changes (`scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, `scripts/predev_bench.py`, `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_predev_bench.py`) — rollback: `git revert <commit_sha>` or `git checkout -- <paths>` prior to commit.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-943", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/design_package_validator.py", "sha256": "6080c827b6aacce6b9a2a7716db0ce260db9211ac3b33e0ebe5050ed36817522"}, {"path": "scripts/design_package_compiler.py", "sha256": "5e0113b71173fa709a7c4017843cea2ba8086d137713c7c79593d9df31a2053e"}, {"path": "scripts/predev_bench.py", "sha256": "c4cbef39f3c845203cc9f014521f074fd663fb3e0e390b68b140ba361aa37a5e"}, {"path": "tests/test_design_package_validator.py", "sha256": "5224b1e8758ad905d8e4c4f98dc5c29016a47bf1844f872e6787f16aad580e9c"}, {"path": "tests/test_design_package_compiler.py", "sha256": "f935be7e49531a3830ac5e35f8833deb44b31414d7c87f6ef0117b2594e6269d"}, {"path": "tests/test_predev_bench.py", "sha256": "1e01c15d63a8764e43c23af964d408db3908c155935227ea2bea309a9263d512"}], "checks_run": [{"command": "py -B scripts/script_contract_linter.py --strict scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_predev_bench tests.test_validate_repo_gates", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/validate_repo.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest discover -s tests", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --strict --json", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/predev_bench.py planning/upstream-ai-standard --json", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/design_package_compiler.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --out <os_temp> --adapter consede-erp --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --check --json", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}], "deviations": [], "open_risks": [], "awaiting_human_order": [{"action": "git commit of HUB-TLG-943 (scripts/design_package_validator.py, scripts/design_package_compiler.py, scripts/predev_bench.py, tests/test_design_package_validator.py, tests/test_design_package_compiler.py, tests/test_predev_bench.py)", "rollback": "git revert <commit_sha> or git checkout -- scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py prior to commit"}]}
```
