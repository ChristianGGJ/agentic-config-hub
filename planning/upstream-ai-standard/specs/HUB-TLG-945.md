# HUB-TLG-945 - Sync Wave 4.3 Pre-Dev Tooling, Schemas & Profile Hardening to consede-erp

| Field | Value |
|---|---|
| Work item | `HUB-TLG-945` (`ecosystems/_local/consede-erp/agentic/tools/` schemas, profile, scripts & `test_predev_pack.py`) |
| Engagement / wave | `upstream-ai-standard` / `W4.4` (Product Plane sync into `ecosystems/_local/consede-erp/`; ZERO writes to Hub root pillars) |
| Single owner | `cs-tooling-engineer` |
| Work class | `L` (Product Plane sync of verified Wave 4.3 tooling, schemas, profile pattern, and unit tests) |
| Delegation reason | lane ownership (`ecosystems/_local/consede-erp/agentic/tools/**` belongs to `cs-tooling-engineer` per `planning/upstream-ai-standard/lanes-w4-product.md`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.4.md` approved at Gate G1 on `2026-12-08` |
| Phase authorized | `4` |
| Gated files | `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/design-package.schema.json`, `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/domain-data-model.schema.json`, `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json`, `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py`, `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py`, `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py`, `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py` |
| Depends on | `none` |
| Ledger state at issue | `in_progress`, cycles `0/3`, score `-` |
| Budget | `40` tool calls (`30` child + `10` parent verification), `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "comits hechos, vamos con la sincronizacion a consede-erp"
> - `2026-12-08`, `chat (W4.3 Final Gate -> W4.4)`

> "ok procede"
> - `2026-12-08`, `gate G1 (W4.4)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "comits hechos, vamos con la sincronizacion a consede-erp" | Sync Wave 4.3 schema, profile, validator, compiler, predev_bench, and test improvements from the Hub into the `7` granted files under `ecosystems/_local/consede-erp/agentic/tools/` cleanly (Python 3.8+ stdlib only, pure ASCII LF, keeping local `agentic/tools/` docstrings & `_banner()` with zero Hub-relative `scripts/` or `standards/` path leakage, `script_contract_linter.py --strict` `0` errors / `0` warnings, `test_predev_pack.py` `OK`, `validate_repo.py` `exit 0`, zero writes to Hub root pillars). |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/design-package.schema.json`
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/domain-data-model.schema.json`
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json`
- `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py`
- `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py`
- `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py`
- `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars (`standards/`, `scripts/`, `tests/`, `skills/`, `agents/`, `workflows/`, `context/`, `.claude/`, `.agents/`, `docs/`), `ecosystems/_local/consede-erp/docs/design/**`, `planning/`, any git write (`S1`).

## 2. Content

- **Pure Python 3.8+ stdlib only (`C1`-`C8`), pure ASCII (`ord <= 127`), LF newlines (`\n`), ZERO writes to Hub root pillars or `docs/design/**`.**
- **1. `predev-schemas/design-package.schema.json` & `domain-data-model.schema.json`:**
  - Sync optional `"origen_detail": { "type": "string", "minLength": 1 }` on `business_flows.items.properties` and `"target_entity": { "type": "string", "minLength": 1 }` on `context_map.items.properties` from Hub `standards/upstream-agentic-standard/conformance/schemas/` (reference read-only).
- **2. `predev-schemas/enterprise-erp.profile.json`:**
  - Preserve ALL existing `consede-erp` `pbi_prose_forbidden_patterns` entries AND append the Wave 4.3 generic PascalCase suffix pattern `"\\b[A-Z][a-z]+(?:[A-Z][a-z0-9]+)*(?:Id|Dto|Entity|Repository|Controller|Service|Handler|Command|Event|Query|Reconciliation|Movement|Order|Invoice|Payment|Confirmed|Reversed|Created|Updated|Deleted)\\b"` (avoid duplicates; keep JSON valid).
- **3. `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py`:**
  - Preserve local `agentic/tools/design_package_compiler.py` module docstring, `_banner()`, and `agentic/tools/predev-schemas/...` usage text intact (zero `scripts/design_package_compiler.py` or `standards/` references!).
  - Sync Wave 4.3 `_tokenize_domain_words()`, generic `_resolve_cm_target_entity()` (ZERO CONI/CONE literals: no `IncomeReconciliation`, `ExpenseReconciliation`, `"income"`, `"invoice"`, `"expense"`, `"disbursement"`; unresolved `target_entity` falls back safely to `primary_entity_name` with no dead phantom-node branch), updated `_render_er_mermaid()` passing `(ename, write_owner)` tuples, and single-line `origen_detail` normalization (`" ".join(origen_detail.split())`) in `_render_ado_briefs()`.
- **4. `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py`:**
  - Preserve local `agentic/tools/design_package_validator.py` docstring & `agentic/tools/predev-schemas/...` references intact (zero `scripts/` or `standards/` references!).
  - Sync Wave 4.3 optional `business_flows[].origen_detail` (trimmed non-empty single-line string) and `context_map[].target_entity` schema validation, `ORPHAN_REFERENCE` check on `context_map[].target_entity` against `entity_ids`/`entity_names`, `PBI_TECH_LEAK` scan of `origen_detail`, `report_profile_errors: bool = True` + non-early-return in `validate_pbi_tech_leak()`, `validate_profile_rules()` `pbi_prose_forbidden_patterns` validation, and `validate_package_data(..., report_profile_errors=(profile is None))` deduplication.
- **5. `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py`:**
  - Preserve local `agentic/tools/predev_bench.py` docstring intact (zero `scripts/friction_bench.py` leakage!).
  - Sync Wave 4.3 non-dict / duplicate `(dp_pkg, norm_id)` `hot_spots` filtering and mixed scoped/unscoped telemetry `hot_spot_id` deduplication in both arrival orders (`seen_telemetry_by_pkg`, `seen_unscoped_telemetry_hs`, `seen_telemetry_any_hs`).
- **6. `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py`:**
  - Update `test_multi_root_er_mermaid_routes_contexts_to_matching_root` so `"Disbursements"` declares `"target_entity": "ExpenseReconciliation"`.
  - Add regression tests covering `origen_detail` (`PBI_TECH_LEAK`, multiline `SCHEMA_INVALID`, single-line whitespace normalization), `target_entity` (`SCHEMA_INVALID`, `ORPHAN_REFERENCE`, valid entity ID/name pass, unresolved fallback without phantom node), generic non-reconciliation multi-root ER Mermaid routing (`OrderFulfillment` / `ShipmentTracking`), invalid `pbi_prose_forbidden_patterns` non-suppression + single `PROFILE_VIOLATION` + standalone `validate_profile_rules()`, mixed scoped/unscoped telemetry `hot_spot_id` dedup in both arrival orders + duplicate/non-dict `hot_spots`, and zero Hub-relative path leakage in the synced tools.
- **Mandatory self-checks before returning (`py -B`):**
  - `py -B scripts/script_contract_linter.py --strict ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/agentic/tools/predev_bench.py ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py` (`0` errors, `0` warnings)
  - `py -B -m unittest ecosystems._local.consede-erp.agentic.tools.tests.test_predev_pack` (`OK`)
  - `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json` (`exit 0`)
  - `py -B scripts/validate_repo.py` (`exit 0`, `OVERALL (incl. script contract): PASS`)

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | All `7` granted `agentic/tools/` files match Wave 4.3 behavior with zero CONI/CONE literals in compiler and zero Hub-relative path leakage, `script_contract_linter.py --strict` (`0` errors / `0` warnings), `test_predev_pack.py` `OK`, `coni-us-01-pre-us-loop.json` `--strict` exit `0`, `validate_repo.py` exit `0`, pure ASCII LF, zero writes to Hub root pillars or `docs/design/**` | Linter, `test_predev_pack`, `--strict`, & `validate_repo.py` exit `0` |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-TLG-945-obs.json` |

**Acceptance command:**

```bash
py -B -m unittest ecosystems._local.consede-erp.agentic.tools.tests.test_predev_pack
```

## 4. Rollback

Restore `ecosystems/_local/consede-erp/agentic/tools/` from `.rollback/` or prior backup (git-ignored directory).

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Copying Hub script headers overwrites local `agentic/tools/` paths/banners | MEDIUM | Preserve local banners/docstrings and test zero `scripts/`/`standards/` leakage inside `test_predev_pack.py` | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `ecosystems/_local/consede-erp/agentic/tools/{predev-schemas/{design-package.schema.json,domain-data-model.schema.json,enterprise-erp.profile.json},design_package_compiler.py,design_package_validator.py,predev_bench.py,tests/test_predev_pack.py}`, `planning/upstream-ai-standard/audits/HUB-TLG-945-obs.json` | Synced Wave 4.3 schema, profile, validator, generic compiler (`0` CONI/CONE literals, local `_banner()`), predev_bench, and `15`-test `test_predev_pack.py` cleanly inside `consede-erp` with `0` Hub root pillar edits |

- Result: PASS (`done`)
- Dispatches: 1/1 (`cddfc205-3c84-44f5-87bc-1d05d5b2e12d`, Phase 4 `success_predicate`; `handoff_envelope_validator.py` `PASS`)
- Checks: `script_contract_linter.py --strict` (`4` files, `0` errors, `0` warnings); `py -B -m unittest ecosystems._local.consede-erp.agentic.tools.tests.test_predev_pack` (`Ran 15 tests in 4.875s OK`); `py -B scripts/validate_repo.py` (`exit 0`, `OVERALL (incl. script contract): PASS`); `7/7` exact granted files modified in `ecosystems/` & `0` Hub root edits -> `planning/upstream-ai-standard/audits/HUB-TLG-945-obs.json`
- Audit: PASS (`HUB-SEC-945`, `planning/upstream-ai-standard/audits/HUB-SEC-945-verdict.md`)
- Close reason: Wave 4.3 tooling, schemas, profile, and tests cleanly synced to `consede-erp` with zero Hub leakage or drift.
