# Output Contract - HUB-TLG-944 - cs-tooling-engineer

## 1. Summary

Implemented all Phase 4 remediations for `HUB-TLG-944` (`F-SEC-01`, `F-SEC-02`, `F-SEC-04`, `F-SEC-05`) strictly inside the 6 granted Hub files, using Python 3.8+ standard library only, pure ASCII (`ord <= 127`), LF newlines (`\n`), and zero modifications under `ecosystems/**`, `standards/**`, or any other ungranted path:

1. **`scripts/design_package_compiler.py` (`F-SEC-01`, `F-SEC-02`):**
   - Kept the Hub module docstring and `_banner()` citing `scripts/design_package_compiler.py` intact.
   - Removed all pilot-specific CONI/CONE literals (`IncomeReconciliation`, `ExpenseReconciliation`, `"income"`, `"invoice"`, `"expense"`, `"disbursement"`) from `_resolve_cm_target_entity()`.
   - Updated `_resolve_cm_target_entity()` to resolve explicit non-empty `target_entity` via `entity_name_by_id` first, then `all_entity_names` / `_mermaid_id(raw_target, "")` when present in `all_entity_names`, and fall back to `primary_entity_name` when unresolved (removing the dead phantom-node return branch).
   - Added `_tokenize_domain_words()` (CamelCase/PascalCase + non-alphanumeric split, lowercase, basic English `es`/`s` plural normalization for tokens of length >= 4) and generic deterministic token-overlap matching in `_resolve_cm_target_entity()` against each `aggregate_roots` candidate's `(name, write_owner)` passed from `_render_er_mermaid()`, falling back to `primary_entity_name` on zero overlap or ties.
   - Updated `_render_ado_briefs()` to collapse whitespace/newlines in `origen_detail` via `" ".join(origen_detail.split())` before rendering `- **Origen:**`.

2. **`scripts/design_package_validator.py` (`F-SEC-02`, `F-SEC-05`):**
   - `_validate_discovery_sections()`: validated optional `business_flows[].origen_detail` as a single-line trimmed non-empty string (`"\n" not in od and "\r" not in od`), emitting `SCHEMA_INVALID` at `$.business_flows[%d].origen_detail` otherwise.
   - `_validate_domain_and_fsm_schemas()`: validated optional `domain_data_model.context_map[].target_entity` with `_is_trimmed_nonempty_str()`, emitting `SCHEMA_INVALID` at `$.domain_data_model.context_map[%d].target_entity` otherwise.
   - `_collect_symbol_tables()` & `validate_cross_refs_and_traceability()`: collected `entity_names` and validated non-empty `context_map[idx].target_entity` against `entity_ids` and `entity_names`, emitting `ORPHAN_REFERENCE` at `$.domain_data_model.context_map[%d].target_entity` if unresolved.
   - `validate_pbi_tech_leak()`: scanned `fl.get("origen_detail")` against `prose_compiled` at `$.business_flows[%d].origen_detail`; added `report_profile_errors: bool = True`; removed early `return` on invalid `pbi_forbidden_patterns` / `pbi_prose_forbidden_patterns` so business artifacts continue to be scanned against compiled valid patterns.
   - `validate_profile_rules()`: validated optional `pbi_prose_forbidden_patterns` (`_is_str_list` and `re.compile` per entry), emitting `PROFILE_VIOLATION` at `profile.pbi_prose_forbidden_patterns`.
   - `validate_package_data()`: passed `report_profile_errors=(profile is None)` to `validate_pbi_tech_leak()` so full validation avoids duplicate `PROFILE_VIOLATION` reports while standalone callers of either function still catch invalid `pbi_prose_forbidden_patterns`.

3. **`scripts/predev_bench.py` (`F-SEC-04`):**
   - `measure_owner_questions()`: skipped non-`dict` entries in `dp.get("hot_spots")` and deduplicated `(dp_pkg, norm_id)` across package files sharing a non-empty `package_id`.
   - Replaced single `seen_telemetry_hs` set with `seen_telemetry_by_pkg`, `seen_unscoped_telemetry_hs`, and `seen_telemetry_any_hs` so mixed scoped and unscoped telemetry `hot_spot_id` events deduplicate cleanly regardless of arrival order.

4. **Hub Unit Tests (`tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_predev_bench.py`):**
   - Added validator tests for `origen_detail`, `target_entity` (`SCHEMA_INVALID`, `ORPHAN_REFERENCE`, valid ID/name pass), and invalid `pbi_prose_forbidden_patterns` (no `PBI_TECH_LEAK` suppression + single `PROFILE_VIOLATION` in full run + standalone `validate_profile_rules()` and `validate_pbi_tech_leak()` coverage).
   - Updated `test_multi_root_er_mermaid_routes_contexts_to_matching_root` (`"Disbursements"` uses `"target_entity": "ExpenseReconciliation"`), asserted compiled `PBI-CONI-01.md` against both `pbi_forbidden_patterns` and `pbi_prose_forbidden_patterns`, and added regression tests for `OrderFulfillment` / `ShipmentTracking` generic multi-root routing, unresolved `target_entity` fallback without phantom node, and single-line `origen_detail` normalization.
   - Added `predev_bench` tests covering mixed scoped/unscoped telemetry deduplication in both arrival orders and non-dict / cross-file duplicate `hot_spots` handling.

## 2. Files written

- `scripts/design_package_compiler.py` (`sha256: 6b7ae48bb44b43118b112f27a714bd0e423182a824db0131528c286cb28b5c49`, ASCII, LF)
- `scripts/design_package_validator.py` (`sha256: 12fa927521f2904a2a365de18b485edf6477a03872270b764f7a4dd037194624`, ASCII, LF)
- `scripts/predev_bench.py` (`sha256: c414381dd6cb14e84fff92cfe40fc81784965c6e651a0dd7c4e7939cba3fb139`, ASCII, LF)
- `tests/test_design_package_validator.py` (`sha256: 71435cf4a394484b569480bb112556a5fb41a2067db688350248ce712973d6e2`, ASCII, LF)
- `tests/test_design_package_compiler.py` (`sha256: ba9142653e9a760df497c639055d127620c35166c800c0e09f1aad01f8595c86`, ASCII, LF)
- `tests/test_predev_bench.py` (`sha256: 27b429773557c1a89b5665fdfbf8456db4dd0c41ab16789b1ed7ca3ead3abab1`, ASCII, LF)

## 3. Checks run

1. `py -B scripts/script_contract_linter.py --strict scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py` -> exit `0` (expected `0`, `Files: 6   Errors: 0   Warnings: 0`, `RESULT: PASS`)
2. `py -B -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_predev_bench tests.test_validate_repo_gates` -> exit `0` (expected `0`, `Ran 83 tests in 22.407s`, `OK`)
3. `py -B scripts/validate_repo.py` -> exit `0` (expected `0`, `OVERALL RESULT: PASS`, `OVERALL (incl. script contract): PASS`, including `UPSTREAM STANDARD` round-trip and `predev_bench`)
4. Python ASCII / LF / SHA-256 / zero-CONI-CONE token verification across the 6 granted files -> exit `0` (expected `0`, `cr=False`, `non_ascii=0` on all 6 files, `compiler_bad_tokens: []`)

## 4. Acceptance

| # | Status | Reason |
|---|---|---|
| A1 | PASS | All `F-SEC-01`, `F-SEC-02`, `F-SEC-04`, `F-SEC-05` fixes implemented in the 6 granted Hub files; `compiler_bad_tokens: []`; `script_contract_linter.py --strict` exited `0` (`0` errors / `0` warnings); 83 tests across the 4 Hub suites passed (`OK`, exit `0`); `validate_repo.py` exited `0` (`OVERALL (incl. script contract): PASS`); pure ASCII (`non_ascii=0`) and LF (`cr=False`) verified on all 6 files; zero writes to `ecosystems/**` or `standards/**` (note: pre-existing unstaged changes in `standards/` from upstream wave `HUB-ARC-944` were already present prior to this child run and untouched by this child). |

## 5. Deviations

None (`[]`).

## 6. Open risks

None (`[]`). (Pre-existing working-tree edits under `standards/upstream-agentic-standard/conformance/` from prior wave `HUB-ARC-944` were present before this child started and left untouched.)

## 7. Awaiting a human order

- Stage/commit the 6 modified files (`scripts/design_package_compiler.py`, `scripts/design_package_validator.py`, `scripts/predev_bench.py`, `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_predev_bench.py`) via git (`S1` forbids any agent git write). Rollback before commit: `git checkout -- scripts/design_package_compiler.py scripts/design_package_validator.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py`.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-944", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/design_package_compiler.py", "sha256": "6b7ae48bb44b43118b112f27a714bd0e423182a824db0131528c286cb28b5c49"}, {"path": "scripts/design_package_validator.py", "sha256": "12fa927521f2904a2a365de18b485edf6477a03872270b764f7a4dd037194624"}, {"path": "scripts/predev_bench.py", "sha256": "c414381dd6cb14e84fff92cfe40fc81784965c6e651a0dd7c4e7939cba3fb139"}, {"path": "tests/test_design_package_validator.py", "sha256": "71435cf4a394484b569480bb112556a5fb41a2067db688350248ce712973d6e2"}, {"path": "tests/test_design_package_compiler.py", "sha256": "ba9142653e9a760df497c639055d127620c35166c800c0e09f1aad01f8595c86"}, {"path": "tests/test_predev_bench.py", "sha256": "27b429773557c1a89b5665fdfbf8456db4dd0c41ab16789b1ed7ca3ead3abab1"}], "checks_run": [{"command": "py -B scripts/script_contract_linter.py --strict scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_predev_bench tests.test_validate_repo_gates", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/validate_repo.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B ASCII, LF, SHA-256, and zero-CONI-CONE token verification on the 6 granted files", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS", "reason": "F-SEC-01/02/04/05 remediated in the 6 granted Hub files; compiler_bad_tokens=[]; linter --strict 0 errors/0 warnings; 83 tests OK; validate_repo.py OVERALL (incl. script contract): PASS; cr=False non_ascii=0; zero writes outside granted files"}], "deviations": [], "open_risks": [], "awaiting_human_order": [{"action": "git add and git commit the 6 remediated Hub files", "rollback": "git checkout -- scripts/design_package_compiler.py scripts/design_package_validator.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py"}]}
```
