# Wave 4.2 Handoff - Hub Backport of Wave 4.1 Hardening

- **Engagement / Wave:** `upstream-ai-standard` / `W4.2` (Hub Development Plane backport)
- **Manifest:** `planning/upstream-ai-standard/manifest-w4.2.md` (`State: AWAITING_FINAL_GATE`)
- **Dispatch Budget:** `2 / 2` used (`HUB-TLG-943` + `HUB-SEC-943`; `HUB-ARC-943` ran on orchestrator lane at `0` dispatches)
- **Boundary Compliance:** `0` changes across all `3516` files under `ecosystems/**`; `0` agent git write commands (`S1`)

## 1. Summary of Changes (`9` Hub Files)

### 1.1 `HUB-ARC-943` (`cs-agentic-system-architect`, `0` dispatches, `done`)
- `standards/upstream-agentic-standard/conformance/schemas/profile.schema.json`: added optional `"pbi_prose_forbidden_patterns"` (`array` of `string`).
- `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`: added generic enterprise-ERP `"pbi_prose_forbidden_patterns"` (`13` patterns covering Clean Architecture / DDD / RBAC / multi-word PascalCase C# leaks with zero single-client hardcoding).
- `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json`: cleaned `AC-005.given` (`CompanyId = 0` -> `without an active company`).

### 1.2 `HUB-TLG-943` (`cs-tooling-engineer`, dispatch `1/2`, `done`)
- `scripts/design_package_validator.py`: extended `validate_pbi_tech_leak` to scan PBI-linked `acceptance_criteria[]` (`given`, `when`, `then`) and business prose against `pbi_forbidden_patterns` + optional `pbi_prose_forbidden_patterns`, while scanning `commands` and `domain_events` against `pbi_forbidden_patterns` only (Hub docstrings preserved).
- `scripts/design_package_compiler.py`: updated `_render_ado_briefs` to emit `- **Origen:**` (`origen_detail` with `original_request` fallback) and added `_resolve_cm_target_entity` for multi-root ER Mermaid context routing (Hub `_banner()` and docstrings preserved).
- `scripts/predev_bench.py`: updated `measure_owner_questions` to deduplicate telemetry events by `(package_id, hot_spot_id)` and unscoped `hot_spot_id` against `hot_spots`.
- `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_predev_bench.py`: added regression tests covering PBI AC/prose tech-leak checks, `- **Origen:**`, multi-root ER Mermaid routing, `--check` parity, and `hot_spot_id`/`hs_id` deduplication.

### 1.3 `HUB-SEC-943` (`cs-agent-security-auditor`, dispatch `2/2`, `done`)
- **Verdict:** `VERDICT: PASS_WITH_RISKS` (`0` CRITICAL, `0` HIGH, `2` MEDIUM, `4` LOW; `planning/upstream-ai-standard/audits/HUB-SEC-943-verdict.md`).
- **Supplemental Evidence (`D-HASH-1`):** `planning/upstream-ai-standard/audits/HUB-SEC-943-evidence.md`.
- **Resolved in W4.2 (`F-SEC-06` LOW):** aligned `planning/upstream-ai-standard/specs/HUB-TLG-943.md` Section 7 with `HUB-TLG-943-obs.json` by removing the unstored `"985 full suite"` parenthetical.
- **Open Accepted Risks Queued for `W4.3+`:**
  - `F-SEC-01` (`MEDIUM`): `_resolve_cm_target_entity()` in `scripts/design_package_compiler.py:535-547` retains pilot-specific CONI/CONE entity names/keywords (`IncomeReconciliation`, `ExpenseReconciliation`, `income`, `invoice`, `expense`, `disbursement`) instead of generic `aggregate_roots` token matching.
  - `F-SEC-02` (`MEDIUM`): optional compiler inputs `origen_detail` and `target_entity` are not yet defined in `design-package.schema.json` / `domain-data-model.schema.json` or checked by `validate_pbi_tech_leak()` / `ORPHAN_REFERENCE`, and `_resolve_cm_target_entity()` lines `531-533` carry a dead branch.
  - `F-SEC-03` (`LOW`): `enterprise-erp.json:42` suffix alternation includes CONI-shaped suffixes (`Reconciliation|Movement|Confirmed|Reversed`).
  - `F-SEC-04` (`LOW`): `scripts/predev_bench.py:333-371` mixed package-scoped vs unscoped telemetry `hot_spot_id` deduplication edge case.
  - `F-SEC-05` (`LOW`): early return on invalid `pbi_prose_forbidden_patterns` in `scripts/design_package_validator.py:1104-1122` and missing `pbi_prose_forbidden_patterns` scan assertion in `tests/test_design_package_compiler.py:199`.

## 2. Parent-Verified Quality Gates

- `py -B scripts/validate_repo.py` -> `exit 0` (`OVERALL (incl. script contract): PASS`; `Files: 123, Errors: 0, Warnings: 57`; `JSON parsed: 14, Valid: 1, Invalid: 5, Round-trips: 1`).
- `py -B -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_predev_bench tests.test_validate_repo_gates` -> `Ran 77 tests in 18.444s`, `OK`.
- `py -B scripts/script_contract_linter.py --strict scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py` (`HUB-TLG-943-obs.json`) -> `Files: 6, Errors: 0, Warnings: 0, RESULT: PASS`.
- Digest parity after final spec/manifest edits: `10/10` non-spec SHA-256 digests (`9` modified Hub files + `HUB-TLG-943-obs.json`) in `HUB-SEC-943-files.txt` matched 100%, and all `3516` `ecosystems/**` files remained unchanged.

## 3. Owner Git Commit Commands (Single-Line Copy-Paste)

**Commit 1 - Hub implementation (`9` W4.2 files only; excludes pre-existing untracked files and `ecosystems/**`):**

```powershell
git reset; git add -- standards/upstream-agentic-standard/conformance/schemas/profile.schema.json standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py; git commit -m "feat(pre-dev): backport Wave 4.1 validator, compiler, and bench hardening to Hub"
```

**Commit 2 - Wave 4.2 planning, specs, audits & Wave 4.1 closure (`15` files):**

```powershell
git reset; git add -- planning/upstream-ai-standard/manifest-w4.1.md planning/upstream-ai-standard/manifest-w4.2.md planning/upstream-ai-standard/handoff-w4.2.md planning/upstream-ai-standard/specs/HUB-ARC-943.md planning/upstream-ai-standard/specs/HUB-TLG-943.md planning/upstream-ai-standard/specs/HUB-SEC-943.md planning/upstream-ai-standard/audits/HUB-TLG-943-brief.md planning/upstream-ai-standard/audits/HUB-TLG-943-pre-snap.json planning/upstream-ai-standard/audits/HUB-TLG-943-report.md planning/upstream-ai-standard/audits/HUB-TLG-943-obs.json planning/upstream-ai-standard/audits/HUB-SEC-943-brief.md planning/upstream-ai-standard/audits/HUB-SEC-943-files.txt planning/upstream-ai-standard/audits/HUB-SEC-943-pre-snap.json planning/upstream-ai-standard/audits/HUB-SEC-943-verdict.md planning/upstream-ai-standard/audits/HUB-SEC-943-evidence.md; git commit -m "docs(planning): close Wave 4.1 and record Wave 4.2 Hub backport handoff"
```
