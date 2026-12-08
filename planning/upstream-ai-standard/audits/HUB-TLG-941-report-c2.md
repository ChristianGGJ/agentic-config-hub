# Phase 4 Implementation Report - HUB-TLG-941

## 1. Summary

Implemented work item `HUB-TLG-941` in Phase 4 (`IMPLEMENTATION`) inside `ecosystems/_local/consede-erp/`:
- Installed the 4 self-contained offline Python stdlib Pre-Dev scripts (`schema_lite.py`, `design_package_validator.py`, `design_package_compiler.py`, `predev_bench.py`) into `ecosystems/_local/consede-erp/agentic/tools/` with LF line endings.
- Installed the 7 JSON schemas plus `enterprise-erp.profile.json` (8 files) into `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/` with LF line endings.
- Updated `ecosystems/_local/consede-erp/agentic/harness/settings.json` with the 3 new Pre-Dev tool `allow` rules (`design_package_compiler.py *`, `design_package_validator.py *`, `predev_bench.py *`) and synced `ecosystems/_local/consede-erp/.claude/settings.json` byte-identically with LF line endings.
- Authored `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py` verifying CLI `--help`/`--json`, offline validate + compile + `--check` + manual-edit drift detection + `AGENT-SPEC-BOUNDARY` (`exit 2`), `predev_bench.py` offline execution, `settings.json` byte-parity and allow rules, `spawn_brief_builder.py` + `spawn_prompt_auditor.py --strict` for `business-analyst-agent` in Phases 1 and 4 without assuming `docs/design/` on disk, and zero Hub `../../` or `ecosystems/_local` path leakage.

## 2. Files written

- `ecosystems/_local/consede-erp/agentic/tools/schema_lite.py` (`c7831bd00b04ba6466d460ee9a5e4498f1ac6a50e197691756095eaa35ff0d45`)
- `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py` (`b72c06cc57ddc8c41ca9699f9d5cb3affd4252a1fc72f7822d49eea20f73348f`)
- `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py` (`5879e6c8377f7f1d9c9c8f2eb55f8b588a9078f15df3610e2971a966cb94a98a`)
- `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py` (`ef6b2670c9e9d5abc3d2de4296561f1e3e253284387aff3d7b94862e52e0b234`)
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/aidor-report.schema.json` (`0d05712c055a5b76eaf5affb13c0758133a81920f45f188e4c0781edab00ebe3`)
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/contracts-ui.schema.json` (`7ae0ddf25bf305472136f26eae65991c121592f70f9132a7528cae4783011fda`)
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/design-package.schema.json` (`19d68b47dc733392dee4d539603ff6ae74ce83459ca3b572d07749181907abe9`)
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/domain-data-model.schema.json` (`5fc7bcc956bd0daffb20f0e4dfb99613dafe43e152038d68e102c2727f0940f8`)
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/profile.schema.json` (`006384a9e2200e8d051a0c7dfe8c7d469c5df8b562a69284d53d67206c762a58`)
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/spike-record.schema.json` (`5ef2f9beb6b01d37fe80acacb0c584bf81ca70888b981b7e2fa14a14212d83b1`)
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/state-machine.schema.json` (`0c53bdb9ba71c245d9fb01728ea36de6ae9561ef51b1fb5bdbeee527ec8f31fe`)
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json` (`b5d88dd77227f0d86fe40801ee4939b846d38491fe31b457792ac89c939ff32e`)
- `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py` (`00cbe9d069b3d05875cd3b4fb0afb21f4618a6c09f9d2b114b6b2cb61b43390e`)
- `ecosystems/_local/consede-erp/agentic/harness/settings.json` (`3fb804949b36c52575a03de72cdf557fb1370575efd04ca121efe72fa1e4e998`)
- `ecosystems/_local/consede-erp/.claude/settings.json` (`3fb804949b36c52575a03de72cdf557fb1370575efd04ca121efe72fa1e4e998`)

## 3. Checks run

- `py -m unittest agentic.tools.tests.test_predev_pack agentic.tools.tests.test_context_budget_check agentic.tools.tests.test_subagent_briefing` (from `ecosystems/_local/consede-erp`): exit `0` (expected `0`) — `Ran 206 tests in 25.493s — OK`.
- `py -B -m unittest -v agentic.tools.tests.test_predev_pack` (from `ecosystems/_local/consede-erp`): exit `0` (expected `0`) — `Ran 6 tests in 1.259s — OK`.
- `py scripts/script_contract_linter.py ecosystems/_local/consede-erp/agentic/tools/schema_lite.py ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/agentic/tools/predev_bench.py ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py --strict`: exit `0` (expected `0`) — `Files: 5   Errors: 0   Warnings: 0   RESULT: PASS`.
- `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json`: exit `0` (expected `0`).
- `py -B ecosystems/_local/consede-erp/agentic/tools/predev_bench.py planning/upstream-ai-standard --json`: exit `0` (expected `0`).
- `py scripts/validate_repo.py`: exit `0` (expected `0`) — `OVERALL (incl. script contract): PASS`.

## 4. Acceptance

- `A1`: **PASS** — All 4 Python tools, 8 `predev-schemas/` JSON files, and `test_predev_pack.py` exist; `agentic/harness/settings.json` and `.claude/settings.json` are byte-identical (`3fb80494...`), LF-only, with the 3 new Pre-Dev allow rules and zero duplicates.
- `A2`: **PASS** — `py -m unittest agentic.tools.tests.test_predev_pack agentic.tools.tests.test_context_budget_check agentic.tools.tests.test_subagent_briefing` passed all 206 tests (`exit 0`).
- `A3`: **PASS** — `script_contract_linter.py --strict` passed all 5 Python files (`0` errors, `0` warnings) and `test_zero_hub_relative_or_local_ecosystem_paths` confirmed zero `../../` or `ecosystems/_local` strings across all Pre-Dev files.

## 5. Deviations

None.

## 6. Open risks

None.

## 7. Awaiting a human order

None.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-941", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "ecosystems/_local/consede-erp/agentic/tools/schema_lite.py", "sha256": "c7831bd00b04ba6466d460ee9a5e4498f1ac6a50e197691756095eaa35ff0d45"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py", "sha256": "b72c06cc57ddc8c41ca9699f9d5cb3affd4252a1fc72f7822d49eea20f73348f"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py", "sha256": "5879e6c8377f7f1d9c9c8f2eb55f8b588a9078f15df3610e2971a966cb94a98a"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/predev_bench.py", "sha256": "ef6b2670c9e9d5abc3d2de4296561f1e3e253284387aff3d7b94862e52e0b234"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/predev-schemas/aidor-report.schema.json", "sha256": "0d05712c055a5b76eaf5affb13c0758133a81920f45f188e4c0781edab00ebe3"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/predev-schemas/contracts-ui.schema.json", "sha256": "7ae0ddf25bf305472136f26eae65991c121592f70f9132a7528cae4783011fda"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/predev-schemas/design-package.schema.json", "sha256": "19d68b47dc733392dee4d539603ff6ae74ce83459ca3b572d07749181907abe9"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/predev-schemas/domain-data-model.schema.json", "sha256": "5fc7bcc956bd0daffb20f0e4dfb99613dafe43e152038d68e102c2727f0940f8"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/predev-schemas/profile.schema.json", "sha256": "006384a9e2200e8d051a0c7dfe8c7d469c5df8b562a69284d53d67206c762a58"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/predev-schemas/spike-record.schema.json", "sha256": "5ef2f9beb6b01d37fe80acacb0c584bf81ca70888b981b7e2fa14a14212d83b1"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/predev-schemas/state-machine.schema.json", "sha256": "0c53bdb9ba71c245d9fb01728ea36de6ae9561ef51b1fb5bdbeee527ec8f31fe"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json", "sha256": "b5d88dd77227f0d86fe40801ee4939b846d38491fe31b457792ac89c939ff32e"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py", "sha256": "00cbe9d069b3d05875cd3b4fb0afb21f4618a6c09f9d2b114b6b2cb61b43390e"}, {"path": "ecosystems/_local/consede-erp/agentic/harness/settings.json", "sha256": "3fb804949b36c52575a03de72cdf557fb1370575efd04ca121efe72fa1e4e998"}, {"path": "ecosystems/_local/consede-erp/.claude/settings.json", "sha256": "3fb804949b36c52575a03de72cdf557fb1370575efd04ca121efe72fa1e4e998"}], "checks_run": [{"command": "py -m unittest agentic.tools.tests.test_predev_pack agentic.tools.tests.test_context_budget_check agentic.tools.tests.test_subagent_briefing", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/script_contract_linter.py ecosystems/_local/consede-erp/agentic/tools/schema_lite.py ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/agentic/tools/predev_bench.py ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest -v agentic.tools.tests.test_predev_pack", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B ecosystems/_local/consede-erp/agentic/tools/predev_bench.py planning/upstream-ai-standard --json", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/validate_repo.py", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```
