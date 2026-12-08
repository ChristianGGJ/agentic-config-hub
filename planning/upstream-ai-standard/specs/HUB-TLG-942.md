# HUB-TLG-942 - Harden Consede ERP Pre-Dev Validator, Compiler, Predev Bench & Unit Tests

| Field | Value |
|---|---|
| Work item | `HUB-TLG-942` (`enterprise-erp.profile.json`, `design_package_validator.py`, `design_package_compiler.py`, `predev_bench.py`, `test_predev_pack.py` under `ecosystems/_local/consede-erp/agentic/tools/`) |
| Engagement / wave | `upstream-ai-standard` / `W4.1` |
| Single owner | `cs-tooling-engineer` |
| Work class | `L` (remediates `SEC-941-01`, `SEC-941-02`, `SEC-941-04`, `SEC-941-06c/d`) |
| Delegation reason | lane ownership (`ecosystems/_local/consede-erp/agentic/tools/**` belongs to `cs-tooling-engineer` per `planning/upstream-ai-standard/lanes-w4-product.md`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.1.md` (`"commits hechos, procede con 4.1"`, `2026-12-08`) |
| Phase authorized | `4` |
| Gated files | `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json`, `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py`, `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py`, `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py`, `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py` |
| Depends on | `HUB-ARC-942`, `HUB-AGT-942` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls (`30` child + `10` parent verification), `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "commits hechos, procede con 4.1"
> - `2026-12-08`, `chat (W4 Final Gate)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "commits hechos, procede con 4.1" | Remediate `SEC-941-01` (extend `validate_pbi_tech_leak` and `enterprise-erp.profile.json` to catch C#/code/architecture tokens inside PBI-linked `acceptance_criteria` and `business_flows` prose without breaking `commands`/`domain_events`), `SEC-941-02` (emit `- **Origen:**` provenance in `design_package_compiler.py` `_render_ado_briefs`), `SEC-941-04` (update vendored banners/docstrings from `scripts/` to `agentic/tools/`), `SEC-941-06c` (fix multi-root ER Mermaid target), `SEC-941-06d` (deduplicate `predev_bench.py` `owner_questions` on `hot_spot_id`), and add regression unit tests in `test_predev_pack.py`. |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json`
- `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py`
- `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py`
- `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py`
- `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars, `docs/design/**` JSONs (owned by `HUB-DSN-942`), `agentic/specs/**`, `.claude/**`, any git write (`S1`).

## 2. Content

- **Pure Python stdlib only, pure ASCII (`ord <= 127`), LF (`\n`) newlines, zero `../../` or `ecosystems/_local` strings inside any edited file, always invoke Python with `-B` so `__pycache__` is never created!**
- **1. `agentic/tools/predev-schemas/enterprise-erp.profile.json` (`SEC-941-01`):**
  - Keep existing `pbi_forbidden_patterns` intact AND add optional list `"pbi_prose_forbidden_patterns"` matching technical/C# identifiers that must never leak into PBI business prose or PBI acceptance criteria: `TenantAwareEntity`, `RequireCompanyOrNotify`, `CompanyId`, `UserRef`, `\\bJWT\\b`, `\\bbackend\\b`, `\\bLocalFK\\b`, `\\bTypedRef\\b`, `\\b[A-Z][a-z]+(?:[A-Z][a-z0-9]+)+\\b`? WAIT - do NOT match ordinary Spanish words, ONLY match PascalCase identifiers cleanly: specifically include explicit ERP/technical PascalCase names and `CamelCase` multi-word technical names such as `TenantAwareEntity`, `RequireCompanyOrNotify`, `CompanyId`, `UserRef`, `IncomeReconciliation`, `ExpenseReconciliation`, `BankMovement`, `PaymentComplement`, `ConfirmIncomeMatch`, `IncomeReconciliationConfirmed`, `\\bInvoice\\b`, `\\bExpense\\b`, `\\bDisbursement\\b`, `\\bJWT\\b`, `\\bbackend\\b` (use exact patterns compatible with `MINIMAL_PACKAGE` in `test_predev_pack.py` so existing `MINIMAL_PACKAGE` passes cleanly — note `MINIMAL_PACKAGE` uses `BankMovement` and `Invoice` only in `as_is_inventory` and `ConfirmIncomeReconciliation`/`IncomeReconciliationConfirmed` only in `commands`/`domain_events`, NOT in prose or `acceptance_criteria`! Also verify lines 161-260 of `test_predev_pack.py` first!).
- **2. `agentic/tools/design_package_validator.py` (`SEC-941-01`, `SEC-941-04`):**
  - Update module docstrings/usage comments referencing `scripts/design_package_validator.py` or `standards/upstream-agentic-standard/...` to `agentic/tools/design_package_validator.py` and `agentic/tools/predev-schemas/...` (`SEC-941-04`).
  - Update `validate_pbi_tech_leak`:
    - Scan `pbi_drafts` (`title`, `actor`, `want`, `so_that`, `why`), `requirements` (`ears_text`), `business_flows` prose (`title`, `actors`, `policies`, `main_steps`, `alternate_flows`, `exception_flows`), `business_rules` (`description`), AND every PBI-referenced `acceptance_criteria[]` entry (`given`, `when`, `then` — collect `ac_id` set from `pbi_drafts[].ac_ids`) against BOTH `pbi_forbidden_patterns` AND `profile.get("pbi_prose_forbidden_patterns", [])`.
    - Scan `business_flows[].commands` and `business_flows[].domain_events` ONLY against `pbi_forbidden_patterns` (so valid PascalCase domain command/event IDs like `ConfirmIncomeReconciliation` in `business_flows.commands` remain allowed).
    - Also ensure backward compatibility when `profile` is `None` (no `pbi_prose_forbidden_patterns`).
- **3. `agentic/tools/design_package_compiler.py` (`SEC-941-02`, `SEC-941-04`, `SEC-941-06c`):**
  - Update `_banner()` (`lines 84-93`) and module docstrings (`lines 12-14` + any usage hints) to say `agentic/tools/design_package_compiler.py` (replacing `scripts/design_package_compiler.py`). Keep `DO_NOT_EDIT_MARKER` unchanged so `--check` parity works cleanly.
  - In `_render_ado_briefs()` (`lines 1182-1192`), emit `- **Origen:** %s` under each rendered `### FL-...` business flow: if `fl.get("origen_detail")` is non-empty, emit `"%s (%s)" % (fl.get("origen", ""), fl.get("origen_detail"))`; otherwise emit `"%s (%s %s)" % (fl.get("origen", "POR_DEFINIR"), orig.get("l1_id", "L1"), orig.get("date", ""))` from `original_request`!
  - In `_render_domain_er_mermaid()` (`lines 525-568`), pick the **first** `AggregateRoot` (not overwriting with later `AggregateRoot`s) as default `primary_entity_name`, AND for each `context_map` entry, infer owning root from `cm.get("target_entity")` or context/relationship matching (`Income`/`Invoice` -> `IncomeReconciliation` if present, `Expense`/`Disbursement` -> `ExpenseReconciliation` if present, fallback to first `AggregateRoot`), instead of routing `Invoices` to `ExpenseReconciliation`!
- **4. `agentic/tools/predev_bench.py` (`SEC-941-04`, `SEC-941-06d`):**
  - Update docstrings/usage comments referencing `scripts/predev_bench.py` to `agentic/tools/predev_bench.py`.
  - When counting `owner_questions` (`lines 265-285` and aggregation), deduplicate telemetry `owner_question` events whose `hot_spot_id` (normalized uppercase) already exists in collected `hot_spots` IDs (or count unique question keys), so `HS-001`..`HS-003` are not double-counted across `hot_spots` and `predev-events.jsonl`!
- **5. `agentic/tools/tests/test_predev_pack.py`:**
  - Update any banner assertion if needed (`agentic/tools/design_package_compiler.py`) and add regression tests for:
    1. `PBI_TECH_LEAK` catching `CompanyId`, `JWT`, `RequireCompanyOrNotify`, `IncomeReconciliation` in PBI-linked `acceptance_criteria` (`given`/`when`/`then`) and `business_flows[].main_steps`, while allowing valid `commands`/`domain_events` in `MINIMAL_PACKAGE` and clean Spanish business prose.
    2. Compiled `ado-briefs/PBI-*.md` containing `- **Origen:**` provenance and banner referencing `agentic/tools/design_package_compiler.py` (never `scripts/design_package_compiler.py`).
    3. Multi-root ER Mermaid linking `Invoices` context to `IncomeReconciliation` (and `Expenses` to `ExpenseReconciliation`) rather than tying `Invoices` to the last aggregate root.
    4. `predev_bench.py` deduplicating `owner_question` telemetry events sharing a `hot_spot_id` with `hot_spots`.
- **Mandatory self-checks before returning (always with `py -B`!):**
  - `py -B scripts/script_contract_linter.py --strict ecosystems/_local/consede-erp/agentic/tools/schema_lite.py ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/agentic/tools/predev_bench.py ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py` (`0` errors / `0` warnings)
  - `py -B -m unittest ecosystems._local.consede-erp.agentic.tools.tests.test_context_budget_check ecosystems._local.consede-erp.agentic.tools.tests.test_registration_check ecosystems._local.consede-erp.agentic.tools.tests.test_subagent_briefing ecosystems._local.consede-erp.agentic.tools.tests.test_predev_pack` (`OK`, `0` failures, `0` `__pycache__`)

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | All 5 files remediate `SEC-941-01/02/04/06c/06d`, pass `script_contract_linter.py --strict` (`0` errors) and all unit tests via `py -B -m unittest` (`OK`, `0` `__pycache__`), with pure ASCII LF and zero `../../` or `ecosystems/_local` strings | Linter + unittest exit `0` |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-TLG-942-obs.json` |

**Acceptance command:**

```bash
py -B -m unittest ecosystems._local.consede-erp.agentic.tools.tests.test_predev_pack ecosystems._local.consede-erp.agentic.tools.tests.test_context_budget_check ecosystems._local.consede-erp.agentic.tools.tests.test_registration_check ecosystems._local.consede-erp.agentic.tools.tests.test_subagent_briefing
```

## 4. Rollback

Restore the 5 files from `.rollback/consede-erp-w4/` or W4 state.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Over-broad prose regex triggers false positive on `MINIMAL_PACKAGE` | MEDIUM | Test `MINIMAL_PACKAGE` and Spanish clean prose against updated profile + validator inside `test_predev_pack.py` before handoff | `cs-tooling-engineer` |
| R2 | Test without `-B` creates `__pycache__` breaking `test_no_bytecode_left_behind` | LOW | Run every command with `py -B` and assert zero `__pycache__` directories | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `ecosystems/_local/consede-erp/agentic/tools/{predev-schemas/enterprise-erp.profile.json,design_package_validator.py,design_package_compiler.py,predev_bench.py,tests/test_predev_pack.py}`, `planning/upstream-ai-standard/audits/HUB-TLG-942-obs.json` | Extended `validate_pbi_tech_leak` & profile to scan PBI ACs/prose (`SEC-941-01`), added `- **Origen:**` in `_render_ado_briefs` (`SEC-941-02`), replaced `scripts/` banners/docstrings (`SEC-941-04`), fixed multi-root Mermaid targeting (`SEC-941-06c`), deduplicated `predev_bench.py` questions (`SEC-941-06d`), added 4 regression tests (`232` tests OK) |

- Result: PASS (`done_pending_sec942`)
- Dispatches: 1/1 (`febaa2ba-789a-459a-a37e-38c213f2e39d`, Phase 4 `success_predicate`; `handoff_envelope_validator.py` `PASS`)
- Checks: `script_contract_linter.py --strict` (`5` files, `0` errors, `0` warnings); `py -B -m unittest` across all `4` test modules (`Ran 232 tests in 30.739s OK`, `0` `__pycache__`); pre-snap diff exact `5` granted files, pure ASCII & LF -> `planning/upstream-ai-standard/audits/HUB-TLG-942-obs.json`
- Audit: PASS_WITH_RISKS (`planning/upstream-ai-standard/audits/HUB-SEC-942-verdict.md`; `0` CRITICAL/HIGH/MEDIUM, `SEC-941-01/02/04/06c/06d` `CONFIRMED-FIXED`, `HUB-TLG-942-obs.json` confirmed in `HUB-SEC-942-evidence.md`)
- Close reason: Remediated all Pre-Dev tooling findings cleanly with regression coverage and zero contract warnings.
