# Phase 4 Implementation Report - HUB-TLG-942

## 1. Summary

Implemented all Wave 4.1 security-audit remediations for the Consede ERP Pre-Dev tooling pack under `HUB-TLG-942` (Phase 4 only, zero out-of-grant writes, zero `__pycache__` created):

- **`SEC-941-01` (`enterprise-erp.profile.json`, `design_package_validator.py`):**
  - Added `"pbi_prose_forbidden_patterns"` to `enterprise-erp.profile.json` while keeping `"pbi_forbidden_patterns"` intact, catching technical/C# identifiers (`TenantAwareEntity`, `InheritedFromRoot`, `RequireCompanyOrNotify`, `RequiresActiveTenantBehavior`, `CompanyId`, `UserRef`, `IncomeReconciliation`, `ExpenseReconciliation`, `BankMovement`, `BankAccountId`, `InvoiceId`, `ExpenseId`, `DisbursementId`, `PaymentComplement`, `ConfirmIncomeMatch`, `ConfirmExpenseMatch`, `ReverseIncomeMatch`, `ReverseExpenseMatch`, `StageIncomeMatch`, `ClearIncomeMatch`, `IncomeReconciliationConfirmed`, `ExpenseReconciliationConfirmed`, `\bInvoice\b`, `\bExpense\b`, `\bDisbursement\b`, `\bLocalFK\b`, `\bTypedRef\b`, `\bReadModel\b`, `\bAggregateRoot\b`, `\bJWT\b`, `\b[Bb]ackend\b`).
  - Updated `validate_pbi_tech_leak` in `design_package_validator.py` to scan `pbi_drafts`, `requirements.ears_text`, `business_flows` prose (`title`, `actors`, `policies`, `main_steps`, `alternate_flows`, `exception_flows`), `business_rules.description`, and every PBI-referenced `acceptance_criteria[]` entry (`given`, `when`, `then`, collected from `pbi_drafts[].ac_ids`) against both `pbi_forbidden_patterns` and `profile.get("pbi_prose_forbidden_patterns", [])`.
  - Kept `business_flows[].commands` and `business_flows[].domain_events` scanned only against `pbi_forbidden_patterns`, and kept full backward compatibility when `profile` is `None` or omits `pbi_prose_forbidden_patterns`.
- **`SEC-941-02` (`design_package_compiler.py`):**
  - Updated `_render_ado_briefs()` to emit `- **Origen:** %s` under each `### FL-...` business flow (`"<origen> (<origen_detail>)"` when `origen_detail` is non-empty; otherwise `"<origen> (<l1_id> <date>)"` from `original_request`).
- **`SEC-941-04` (`design_package_validator.py`, `design_package_compiler.py`, `predev_bench.py`):**
  - Replaced Hub `scripts/` and `standards/upstream-agentic-standard/...` docstring/usage/banner references with `agentic/tools/...` and `agentic/tools/predev-schemas/...`, preserving `DO_NOT_EDIT_MARKER` (`DO NOT HAND-EDIT`).
- **`SEC-941-06c` (`design_package_compiler.py`):**
  - Fixed `_render_er_mermaid()` to select the **first** `AggregateRoot` (instead of overwriting with later ones) as `primary_entity_name` and added `_resolve_cm_target_entity()` so `context_map` entries honor `target_entity` or infer the matching root (`Income`/`Invoice` -> `IncomeReconciliation`, `Expense`/`Disbursement` -> `ExpenseReconciliation`, fallback to first `AggregateRoot`).
- **`SEC-941-06d` (`predev_bench.py`):**
  - Updated `measure_owner_questions()` to deduplicate telemetry `owner_question` / elicitation events carrying `hot_spot_id` or `hs_id` (normalized uppercase) against collected `hot_spots` IDs and repeated `(package_id, hs_id)` keys.
- **Regression Tests (`test_predev_pack.py`):**
  - Updated `MINIMAL_PACKAGE` `AC-005` `given` from `(CompanyId = 0)` to `without an active company` (since `CompanyId` in PBI-linked `acceptance_criteria` is now flagged by `SEC-941-01`).
  - Added 4 regression tests covering `PBI_TECH_LEAK` on PBI-linked ACs and `business_flows` prose (plus clean Spanish prose, allowed `commands`/`domain_events`, and `profile=None`), compiled `ado-briefs/PBI-*.md` `- **Origen:**` and `agentic/tools/design_package_compiler.py` banner, multi-root ER Mermaid context routing, and `predev_bench.py` `owner_question` hot-spot deduplication.

## 2. Files written

- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json` (`sha256`: `7d597dcce4d58cf2287938e8d2883235b01314d3f9891855b6a9b2682a710e05`)
- `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py` (`sha256`: `68bd9c87766e8637485746529acc1a24eb971d32390f96b65e15e6e71bb3857c`)
- `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py` (`sha256`: `0208f08053cd5da25619d48e4b911d107905d55ed6a6295db912f8d21bd950c4`)
- `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py` (`sha256`: `6657687a940ffd6bcf1b23b74a4109ad130f1ec8e6ec8ec7473cd8a4f15bdd23`)
- `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py` (`sha256`: `aca56cf9651251bd01794ed865f8122cbb2323e433f43a9823620aa0e9b8b440`)

## 3. Checks run

1. `py -B scripts/script_contract_linter.py --strict ecosystems/_local/consede-erp/agentic/tools/schema_lite.py ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/agentic/tools/predev_bench.py ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py`
   - Exit code: `0` (expected `0`) — `Files: 5   Errors: 0   Warnings: 0   RESULT: PASS`.
2. `py -B -m unittest ecosystems._local.consede-erp.agentic.tools.tests.test_predev_pack ecosystems._local.consede-erp.agentic.tools.tests.test_context_budget_check ecosystems._local.consede-erp.agentic.tools.tests.test_registration_check ecosystems._local.consede-erp.agentic.tools.tests.test_subagent_briefing`
   - Exit code: `0` (expected `0`) — `Ran 232 tests in 32.829s`, `OK`.
3. `py -B ecosystems/_local/consede-erp/agentic/tools/predev_bench.py ecosystems/_local/consede-erp/docs --json` (real-input observation, read-only)
   - Exit code: `0` (expected `0`) — `owner_questions: 7` (`ids=0 section_items=0 hot_spots=7 elicitation=0`; `predev-events.jsonl` `HS-001`/`HS-002` events deduplicated cleanly).
4. `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json` (real-input observation, read-only)
   - Exit code: `1` (expected `1` prior to `HUB-DSN-942` cleanup) — detected 16 `PBI_TECH_LEAK` findings in `business_flows` and `acceptance_criteria` (`CompanyId`, `IncomeReconciliation`, `ExpenseReconciliation`, `Expense`, `ConfirmIncomeMatch`, `ConfirmExpenseMatch`, `BankMovement`, `Backend`, `RequireCompanyOrNotify`).
5. Byte, encoding, path-leak, and `__pycache__` checks via `py -B`:
   - All 5 written files: `crlf: False`, `nonascii: False`, `leak: False`.
   - `PYCACHE: []` under `ecosystems/_local/consede-erp`.

## 4. Acceptance

- **A1:** `PASS` — All 5 files remediate `SEC-941-01/02/04/06c/06d`, pass `script_contract_linter.py --strict` (`0` errors, `0` warnings) and `py -B -m unittest` (`232` tests `OK`, `0` `__pycache__`), with pure ASCII LF and zero `../..` or `ecosystems/_local` strings. (Observation artifact `planning/upstream-ai-standard/audits/HUB-TLG-942-obs.json` is outside this child's granted paths and left for the parent verification step.)

## 5. Deviations

None.

## 6. Open risks

- **MEDIUM (`cs-solution-designer`):** Existing pilot design JSONs under `ecosystems/_local/consede-erp/docs/design/reconciliations/` (`module-anchor.json`, `coni-us-01-pre-us-loop.json`) currently fail `PBI_TECH_LEAK` and have compiled Markdown using the prior `scripts/` banner until `HUB-DSN-942` updates and recompiles them.

## 7. Awaiting a human order

None (`ecosystems/_local/` is git-ignored per `F11`; zero git writes executed per `S1`).

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-942", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json", "sha256": "7d597dcce4d58cf2287938e8d2883235b01314d3f9891855b6a9b2682a710e05"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py", "sha256": "68bd9c87766e8637485746529acc1a24eb971d32390f96b65e15e6e71bb3857c"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py", "sha256": "0208f08053cd5da25619d48e4b911d107905d55ed6a6295db912f8d21bd950c4"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/predev_bench.py", "sha256": "6657687a940ffd6bcf1b23b74a4109ad130f1ec8e6ec8ec7473cd8a4f15bdd23"}, {"path": "ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py", "sha256": "aca56cf9651251bd01794ed865f8122cbb2323e433f43a9823620aa0e9b8b440"}], "checks_run": [{"command": "py -B scripts/script_contract_linter.py --strict ecosystems/_local/consede-erp/agentic/tools/schema_lite.py ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/agentic/tools/predev_bench.py ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest ecosystems._local.consede-erp.agentic.tools.tests.test_predev_pack ecosystems._local.consede-erp.agentic.tools.tests.test_context_budget_check ecosystems._local.consede-erp.agentic.tools.tests.test_registration_check ecosystems._local.consede-erp.agentic.tools.tests.test_subagent_briefing", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B ecosystems/_local/consede-erp/agentic/tools/predev_bench.py ecosystems/_local/consede-erp/docs --json", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json", "exit_code": 1, "expected_exit_code": 1}], "dod_rows": [{"row": "A1", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "Existing pilot design JSONs under ecosystems/_local/consede-erp/docs/design/reconciliations/ currently fail PBI_TECH_LEAK and have compiled Markdown with legacy scripts/ banners until HUB-DSN-942 updates and recompiles them", "severity": "MEDIUM", "owner": "cs-solution-designer"}], "awaiting_human_order": []}
```
