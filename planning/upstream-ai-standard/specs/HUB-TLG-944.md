# HUB-TLG-944 - Remediate F-SEC-01..F-SEC-05 in Hub Tooling and Tests

| Field | Value |
|---|---|
| Work item | `HUB-TLG-944` (`scripts/{design_package_compiler,design_package_validator,predev_bench}.py` and `tests/test_{design_package_validator,design_package_compiler,predev_bench}.py`) |
| Engagement / wave | `upstream-ai-standard` / `W4.3` (Hub Development Plane only; ZERO writes to `ecosystems/**`) |
| Single owner | `cs-tooling-engineer` |
| Work class | `L` (Hub security & genericity remediation of `HUB-SEC-943` `F-SEC-01`, `F-SEC-02`, `F-SEC-04`, `F-SEC-05`) |
| Delegation reason | lane ownership (`scripts/**` and `tests/**` belong to `cs-tooling-engineer` per `context/agent-lanes.md` section 2 & 5) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.3.md` approved at Gate G1 on `2026-12-08` |
| Phase authorized | `4` |
| Gated files | `scripts/design_package_compiler.py`, `scripts/design_package_validator.py`, `scripts/predev_bench.py`, `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_predev_bench.py` |
| Depends on | `HUB-ARC-944` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls (`30` child + `10` parent verification), `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "ok vamos con 4.3"
> - `2026-12-08`, `chat (W4.2 Final Gate -> W4.3)`

> "ok procede"
> - `2026-12-08`, `gate G1 (W4.3)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "ok vamos con 4.3" | Remediate `F-SEC-01`, `F-SEC-02`, `F-SEC-04`, and `F-SEC-05` in the 6 granted Hub `scripts/` and `tests/` files cleanly (Python 3.8+ stdlib only, pure ASCII LF, keeping Hub `_banner()` and docstrings, `script_contract_linter.py --strict` `0` errors / `0` warnings, all Hub unit tests & `validate_repo.py` `PASS`, zero edits to `ecosystems/**` or `standards/**`). |

## 1. Scope

**Files written by the owner:**
- `scripts/design_package_compiler.py`
- `scripts/design_package_validator.py`
- `scripts/predev_bench.py`
- `tests/test_design_package_validator.py`
- `tests/test_design_package_compiler.py`
- `tests/test_predev_bench.py`
**Written by someone else:** `none`.
**Out of scope:** `ecosystems/**`, `standards/**`, `agents/`, `skills/`, `workflows/`, `context/`, `planning/`, any git write (`S1`).

## 2. Content

- **Pure Python 3.8+ stdlib only (`C1`-`C8`), pure ASCII (`ord <= 127`), LF newlines (`\n`), ZERO modifications inside `ecosystems/**` or `standards/**`.**
- **1. `scripts/design_package_compiler.py` (`F-SEC-01`, `F-SEC-02`):**
  - Keep Hub module docstring & `_banner()` citing `scripts/design_package_compiler.py` intact.
  - In `_resolve_cm_target_entity()`:
    - Completely remove all pilot-specific CONI/CONE entity & keyword literals (`IncomeReconciliation`, `ExpenseReconciliation`, `"income"`, `"invoice"`, `"expense"`, `"disbursement"`).
    - If `cm.get("target_entity")` is a non-empty trimmed string: resolve against `entity_name_by_id` first, then exact match in `all_entity_names` (or sanitized `_mermaid_id(raw_target, "")` if non-empty and in `all_entity_names`); if unresolved, fall back to `primary_entity_name` (remove the dead branch at lines `531-533` so no phantom Mermaid node is emitted).
    - Otherwise, implement generic deterministic token matching: tokenize `cm.get("context")` + `cm.get("relationship")` (split CamelCase/PascalCase boundaries and non-alphanumeric separators, lowercase, strip basic English plural suffix `es`/`s` for tokens of length >= 4), and compare against tokens extracted from each `aggregate_roots` candidate's entity name + its `write_owner` (passed from `_render_er_mermaid()`). Pick the unique `aggregate_roots` candidate with maximum positive token overlap; on zero overlap or tie, fall back deterministically to `primary_entity_name`.
  - In `_render_ado_briefs()`: collapse any whitespace/newlines in `origen_detail` (`" ".join(origen_detail.split())`) before rendering `- **Origen:**`.
- **2. `scripts/design_package_validator.py` (`F-SEC-02`, `F-SEC-05`):**
  - In `_validate_discovery_sections()` (`business_flows`): if optional `"origen_detail"` is present, require a trimmed non-empty string with `"\n" not in val and "\r" not in val`, else emit `SCHEMA_INVALID` at `$.business_flows[%d].origen_detail`.
  - In `_validate_domain_and_fsm_schemas()` (`context_map`): if optional `"target_entity"` is present, require `_is_trimmed_nonempty_str(val)`, else emit `SCHEMA_INVALID` at `$.domain_data_model.context_map[%d].target_entity`.
  - In `validate_cross_refs_and_traceability()` (`ORPHAN_REFERENCE`): when `context_map[idx].target_entity` is a trimmed non-empty string, verify it matches either a declared entity `id` or a declared entity `name` (collect `entity_names` in `_collect_symbol_tables()`), else emit `ORPHAN_REFERENCE` at `$.domain_data_model.context_map[%d].target_entity`.
  - In `validate_pbi_tech_leak()`:
    - Scan `fl.get("origen_detail")` against `prose_compiled` at `$.business_flows[%d].origen_detail`.
    - Add optional `report_profile_errors: bool = True`. When `pbi_prose_forbidden_patterns` is non-list or contains an invalid regex, emit `PROFILE_VIOLATION` only if `report_profile_errors` is True, and **do NOT `return` early** — continue scanning all business artifacts with `compiled_base` + valid compiled prose patterns!
  - In `validate_profile_rules()`: validate optional `pbi_prose_forbidden_patterns` (must be `_is_str_list` and every regex must compile with `re.compile`, else emit `PROFILE_VIOLATION` at `profile.pbi_prose_forbidden_patterns`).
  - In `validate_package_data()`: call `validate_pbi_tech_leak(pkg, profile, add_error, report_profile_errors=(profile is None))` so `validate_profile_rules()` is the sole reporter during full validation (no duplicate `PROFILE_VIOLATION`), while standalone calls to either function both detect invalid `pbi_prose_forbidden_patterns`.
- **3. `scripts/predev_bench.py` (`F-SEC-04`):**
  - In `measure_owner_questions()`: count only `dict` entries in `dp.get("hot_spots")` and deduplicate duplicate `(dp_pkg, norm_id)` pairs across package files sharing a non-empty `package_id`.
  - Maintain `seen_telemetry_by_pkg` (`(pkg_key, norm_hs_id)`), `seen_unscoped_telemetry_hs` (`norm_hs_id`), and `seen_telemetry_any_hs` (`norm_hs_id`):
    - When `pkg_key == ""` (unscoped): skip if `norm_hs_id in seen_telemetry_any_hs`, else add to `seen_unscoped_telemetry_hs` and `seen_telemetry_any_hs`.
    - When `pkg_key != ""` (scoped): skip if `(pkg_key, norm_hs_id) in seen_telemetry_by_pkg` or `norm_hs_id in seen_unscoped_telemetry_hs`, else add `(pkg_key, norm_hs_id)` to `seen_telemetry_by_pkg` and `norm_hs_id` to `seen_telemetry_any_hs`.
- **4. Hub Unit Tests (`tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_predev_bench.py`):**
  - `test_design_package_validator.py`: test `origen_detail` (`PBI_TECH_LEAK`, multiline/empty `SCHEMA_INVALID`), `target_entity` (`ORPHAN_REFERENCE`, valid entity id/name pass, non-string/empty `SCHEMA_INVALID`), and invalid `pbi_prose_forbidden_patterns` (does NOT suppress `PBI_TECH_LEAK` in full run + standalone `validate_profile_rules()` reports `PROFILE_VIOLATION`).
  - `test_design_package_compiler.py`: update `test_multi_root_er_mermaid_routes_contexts_to_matching_root` so `"Disbursements"` specifies `"target_entity": "ExpenseReconciliation"` (testing name resolution alongside `"target_entity": "ENT-CONE-ROOT"` ID resolution and token match on `"Expenses"`), AND add regression tests for generic multi-root ER Mermaid routing on a non-reconciliation domain (`OrderFulfillment` / `ShipmentTracking`), unresolved `target_entity` fallback without phantom Mermaid node, single-line normalization of `origen_detail`, and asserting compiled `PBI-CONI-01.md` against both `pbi_forbidden_patterns` and `pbi_prose_forbidden_patterns`.
  - `test_predev_bench.py`: test mixed package-scoped vs unscoped telemetry `hot_spot_id` deduplication in both arrival orders (scoped-first and unscoped-first) plus non-dict / duplicate `hot_spots` handling.
- **Mandatory self-checks before returning (`py -B`):**
  - `py -B scripts/script_contract_linter.py --strict scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py` (`0` errors, `0` warnings)
  - `py -B -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_predev_bench tests.test_validate_repo_gates` (`OK`)
  - `py -B scripts/validate_repo.py` (`exit 0`, `OVERALL (incl. script contract): PASS`)

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | All `F-SEC-01`, `F-SEC-02`, `F-SEC-04`, `F-SEC-05` fixes implemented in the 6 granted Hub files, zero CONI/CONE literals in `design_package_compiler.py`, `script_contract_linter.py --strict` (`0` errors / `0` warnings), all 4 Hub test suites + `validate_repo.py` exit `0`, pure ASCII LF, zero writes to `ecosystems/**` or `standards/**` | Linter, unittest & `validate_repo.py` exit `0` |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-TLG-944-obs.json` |

**Acceptance command:**

```bash
py -B -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_predev_bench tests.test_validate_repo_gates
```

## 4. Rollback

`git checkout -- scripts/design_package_compiler.py scripts/design_package_validator.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py`

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Token-overlap matching ties or fails on existing `test_multi_root_er_mermaid_routes_contexts_to_matching_root` | LOW | Split CamelCase/PascalCase + plural stripping cleanly and keep existing test assertions green alongside new generic domain test | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `scripts/{design_package_compiler,design_package_validator,predev_bench}.py`, `tests/test_{design_package_validator,design_package_compiler,predev_bench}.py`, `planning/upstream-ai-standard/audits/HUB-TLG-944-obs.json` | Remediated `F-SEC-01`, `F-SEC-02`, `F-SEC-04`, and `F-SEC-05` in the 6 granted Hub files (`0` CONI/CONE literals in compiler, `83` unit tests `OK`, linter `0` errors / `0` warnings, `validate_repo.py` `exit 0`, `3516` `ecosystems/**` files untouched) |

- Result: PASS (`done`)
- Dispatches: 1/1 (`f8059dc4-85b5-45b4-9e8b-1189055fb54d`, Phase 4 `success_predicate`; `handoff_envelope_validator.py` `PASS`)
- Checks: `script_contract_linter.py --strict` (`6` files, `0` errors, `0` warnings); `py -B -m unittest` (`Ran 83 tests in 22.065s OK`); `py -B scripts/validate_repo.py` (`exit 0`, `OVERALL (incl. script contract): PASS`); `3516` `ecosystems/**` files unchanged -> `planning/upstream-ai-standard/audits/HUB-TLG-944-obs.json`
- Audit: PASS (`HUB-SEC-944`, `planning/upstream-ai-standard/audits/HUB-SEC-944-verdict.md`; `F-SEC-01`, `F-SEC-02`, `F-SEC-04`, `F-SEC-05`, `F-SEC-06` `CONFIRMED-FIXED`)
- Close reason: Remediated all tooling/test findings cleanly with zero deviations, zero CONI/CONE pilot literals in the compiler, and full Hub validation passing.
