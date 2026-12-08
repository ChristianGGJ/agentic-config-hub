# HUB-TLG-943 - Backport Pre-Dev Validator, Compiler, and Predev Bench Hardening to Hub

| Field | Value |
|---|---|
| Work item | `HUB-TLG-943` (`scripts/{design_package_validator,design_package_compiler,predev_bench}.py` and `tests/test_{design_package_validator,design_package_compiler,predev_bench}.py`) |
| Engagement / wave | `upstream-ai-standard` / `W4.2` (Hub Development Plane only; ZERO writes to `ecosystems/**`) |
| Single owner | `cs-tooling-engineer` |
| Work class | `L` (Hub script & conformance test backport of verified W4.1 tooling improvements) |
| Delegation reason | lane ownership (`scripts/**` and `tests/**` belong to `cs-tooling-engineer` per `context/agent-lanes.md` section 2 & 5) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.2.md` approved at Gate G1 on `2026-12-08` |
| Phase authorized | `4` |
| Gated files | `scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, `scripts/predev_bench.py`, `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_predev_bench.py` |
| Depends on | `HUB-ARC-943` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls (`30` child + `10` parent verification), `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "1"
> - `2026-12-08`, `chat (W4.1 next steps)`

> "ok procede"
> - `2026-12-08`, `gate G1 (W4.2)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "1" | Backport the 4 verified W4.1 hardening improvements from `ecosystems/_local/consede-erp/agentic/tools/{design_package_validator,design_package_compiler,predev_bench}.py` cleanly into Hub `scripts/` and `tests/` (keeping Hub `scripts/` docstrings & `_banner()`, Python 3.8+ stdlib only, `script_contract_linter.py --strict` `0` errors, all Hub unit tests & `validate_repo.py` `PASS`, zero edits to `ecosystems/**`). |

## 1. Scope

**Files written by the owner:**
- `scripts/design_package_validator.py`
- `scripts/design_package_compiler.py`
- `scripts/predev_bench.py`
- `tests/test_design_package_validator.py`
- `tests/test_design_package_compiler.py`
- `tests/test_predev_bench.py`
**Written by someone else:** `none`.
**Out of scope:** `ecosystems/**`, `standards/**`, `agents/`, `skills/`, `workflows/`, `context/`, any git write (`S1`).

## 2. Content

- **Pure Python 3.8+ stdlib only (`C1`-`C8`), pure ASCII (`ord <= 127`), LF newlines (`\n`), ZERO modifications inside `ecosystems/**` (only read `ecosystems/_local/consede-erp/agentic/tools/` as implementation reference if helpful — DO NOT copy `agentic/tools/` banner strings into Hub `scripts/`!).**
- **1. `scripts/design_package_validator.py`:**
  - Keep Hub module docstring & `Usage:` citing `scripts/design_package_validator.py` and `standards/upstream-agentic-standard/...` intact!
  - Port `validate_pbi_tech_leak` hardening cleanly:
    - Keep `pbi_forbidden_patterns` (`compiled_base`). Also validate optional `profile["pbi_prose_forbidden_patterns"]` (`PROFILE_VIOLATION` if present and not list of strings, regex compile error handled identically) into `compiled_prose_extra`.
    - Scan `pbi_drafts` (`title`, `actor`, `want`, `so_that`, `why`), `requirements` (`ears_text`), `business_flows` prose (`title`, `actors`, `policies`, `main_steps`, `alternate_flows`, `exception_flows`), `business_rules` (`description`), AND every PBI-referenced `acceptance_criteria[]` entry (`given`, `when`, `then`, collected from `pbi_drafts[].ac_ids`) against `compiled_base + compiled_prose_extra`.
    - Scan `business_flows[].commands` and `business_flows[].domain_events` ONLY against `compiled_base` so domain PascalCase command/event IDs remain allowed there.
    - Keep backward compatibility when `profile` is `None` or omits `pbi_prose_forbidden_patterns`.
- **2. `scripts/design_package_compiler.py`:**
  - Keep Hub module docstring & `_banner()` citing `scripts/design_package_compiler.py` intact!
  - Port `_render_ado_briefs()` `- **Origen:**` emission: under each `### FL-...`, emit `- **Origen:** %s` using `"%s (%s)" % (fl.get("origen", ""), fl.get("origen_detail"))` when `origen_detail` is non-empty, else `"%s (%s %s)" % (fl.get("origen", "POR_DEFINIR"), orig.get("l1_id", "L1"), orig.get("date", ""))` from `original_request`.
  - Port `_resolve_cm_target_entity()` and update `_render_er_mermaid()` so `primary_entity_name` picks the first `AggregateRoot` (not overwriting with later roots) and multi-root `context_map` entries resolve to their matching `AggregateRoot` (`target_entity` -> context/relationship name matching -> fallback to first `AggregateRoot`).
- **3. `scripts/predev_bench.py`:**
  - Keep Hub module docstring citing `scripts/friction_bench.py` and `--json` behavior intact!
  - Port `hot_spot_id` deduplication in `measure_owner_questions()`: collect `hot_spot_ids` (and `(pkg_id, hs_id)` pairs when `package_id` is available) from `design_packages[].hot_spots[]`, and skip telemetry `owner_question` / elicitation events whose `hot_spot_id` or `hs_id` already exists in `hot_spot_ids` (plus deduplicate repeated `hot_spot_id` across events cleanly).
- **4. Hub Unit Tests (`tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_predev_bench.py`):**
  - Update any existing assertion affected cleanly (if any) and add focused regression tests verifying:
    - `test_design_package_validator.py`: `PBI_TECH_LEAK` catches `CompanyId`, `JWT`, `RequireCompanyOrNotify`, PascalCase domain entity names inside PBI-linked `acceptance_criteria` & `business_flows` prose while passing `commands`/`domain_events` and clean business prose (plus `PROFILE_VIOLATION` if `pbi_prose_forbidden_patterns` is invalid, and `coni-minimal-design-package.json` `--strict` PASS).
    - `test_design_package_compiler.py`: `ado-briefs/PBI-*.md` contains `- **Origen:**` and keeps Hub `scripts/design_package_compiler.py` banner; multi-root ER Mermaid routes context edges cleanly to their owning root (preserving `--check` parity!).
    - `test_predev_bench.py`: deduplicates `owner_question` telemetry JSONL events sharing `hot_spot_id` / `hs_id` with `hot_spots`.
- **Mandatory self-checks before returning (`py -B`):**
  - `py -B scripts/script_contract_linter.py --strict scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py` (`0` errors, `0` warnings)
  - `py -B -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_predev_bench tests.test_validate_repo_gates` (`OK`)
  - `py -B scripts/validate_repo.py` (`exit 0`, `OVERALL (incl. script contract): PASS`)

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | All 6 files backport the W4.1 hardening cleanly, `script_contract_linter.py --strict` (`0` errors / `0` warnings), all 4 Hub test suites + `validate_repo.py` exit `0`, pure ASCII LF, zero writes to `ecosystems/**` | Linter, unittest & `validate_repo.py` exit `0` |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-TLG-943-obs.json` |

**Acceptance command:**

```bash
py -B -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_predev_bench tests.test_validate_repo_gates
```

## 4. Rollback

`git checkout -- scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py`

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | New tests use syntax newer than Python 3.8 or leave non-ASCII | LOW | Enforce `script_contract_linter.py --strict` on all 6 files before handoff | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `scripts/{design_package_validator,design_package_compiler,predev_bench}.py`, `tests/test_{design_package_validator,design_package_compiler,predev_bench}.py`, `planning/upstream-ai-standard/audits/HUB-TLG-943-obs.json` | Backported `validate_pbi_tech_leak` (`pbi_prose_forbidden_patterns` + PBI ACs/prose), `_render_ado_briefs` `- **Origen:**`, `_resolve_cm_target_entity` multi-root ER Mermaid, and `predev_bench.py` `(package_id, hot_spot_id)` deduplication with regression tests (`77` target tests `OK`, linter `0` errors, `validate_repo.py` `0`, `3516` `ecosystems/**` files untouched) |

- Result: PASS (`done`)
- Dispatches: 1/1 (`5ebf9221-435a-429a-848e-428b32aea07b`, Phase 4 `success_predicate`; `handoff_envelope_validator.py` `PASS`)
- Checks: `script_contract_linter.py --strict` (`6` files, `0` errors, `0` warnings); `py -B -m unittest` (`Ran 77 tests in 18.169s OK`); `py -B scripts/validate_repo.py` (`exit 0`, `OVERALL (incl. script contract): PASS`); `3516` `ecosystems/**` files unchanged -> `planning/upstream-ai-standard/audits/HUB-TLG-943-obs.json`
- Audit: PASS_WITH_RISKS (`HUB-SEC-943`, `planning/upstream-ai-standard/audits/HUB-SEC-943-verdict.md`; F-SEC-01/F-SEC-02 MEDIUM & F-SEC-04/F-SEC-05 LOW queued for W4.3+; F-SEC-06 resolved in W4.2)
- Close reason: Backported all 4 W4.1 hardening improvements cleanly to Hub tooling and tests with zero regressions or cross-plane drift.
