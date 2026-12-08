# HUB-DSN-945 - Update module-anchor.json target_entity and Recompile consede-erp Pilot Packages

| Field | Value |
|---|---|
| Work item | `HUB-DSN-945` (`module-anchor.json` `context_map[].target_entity` + recompilation of `compiled/module-anchor/**` and `compiled/coni-us-01/**`) |
| Engagement / wave | `upstream-ai-standard` / `W4.4` (Product Plane sync into `ecosystems/_local/consede-erp/`; ZERO writes to Hub root pillars) |
| Single owner | `cs-solution-designer` |
| Work class | `M` (Pre-Dev pilot JSON enrichment & deterministic artifact recompilation) |
| Delegation reason | lane ownership (`ecosystems/_local/consede-erp/docs/design/**` belongs to `cs-solution-designer` per `planning/upstream-ai-standard/lanes-w4-product.md`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.4.md` approved at Gate G1 on `2026-12-08` |
| Phase authorized | `4` |
| Gated files | `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/INDEX.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/PBI-CONE-01.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/PBI-CONI-01.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/PBI-RECON-01.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/SL-001-tasks.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/SL-002-tasks.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/SL-003-tasks.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/adr-drafts/ADR-CONI-001.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/adr-drafts/ADR-CONI-002.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/adr-drafts/INDEX.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/business-review.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/compile-manifest.json`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/implementation-plan.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/slice-acceptance-checklist.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/technical-review.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/ado-briefs/INDEX.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/ado-briefs/PBI-CONI-01.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/ado-briefs/SL-001-tasks.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/adr-drafts/ADR-CONI-001.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/adr-drafts/ADR-CONI-002.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/adr-drafts/INDEX.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/business-review.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/compile-manifest.json`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/implementation-plan.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/slice-acceptance-checklist.md`, `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/technical-review.md` |
| Depends on | `HUB-TLG-945` |
| Ledger state at issue | `in_progress`, cycles `0/3`, score `-` |
| Budget | `40` tool calls (`30` child + `10` parent verification), `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "comits hechos, vamos con la sincronizacion a consede-erp"
> - `2026-12-08`, `chat (W4.3 Final Gate -> W4.4)`

> "ok procede"
> - `2026-12-08`, `gate G1 (W4.4)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "comits hechos, vamos con la sincronizacion a consede-erp" | Update `module-anchor.json` (`Invoices` -> `ENT-CONI-ROOT`, `Disbursements` -> `ENT-CONE-ROOT` in `context_map[]`), validate both `module-anchor.json` and `coni-us-01-pre-us-loop.json` with `--strict --json`, recompile both `compiled/module-anchor` and `compiled/coni-us-01` using the synced Wave 4.3 compiler/profile, verify `--check --json` (`passed: true`) on both, and confirm `technical-review.md` preserves all 4 multi-root ER Mermaid edges. |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/INDEX.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/PBI-CONE-01.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/PBI-CONI-01.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/PBI-RECON-01.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/SL-001-tasks.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/SL-002-tasks.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/SL-003-tasks.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/adr-drafts/ADR-CONI-001.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/adr-drafts/ADR-CONI-002.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/adr-drafts/INDEX.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/business-review.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/compile-manifest.json`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/implementation-plan.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/slice-acceptance-checklist.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/technical-review.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/ado-briefs/INDEX.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/ado-briefs/PBI-CONI-01.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/ado-briefs/SL-001-tasks.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/adr-drafts/ADR-CONI-001.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/adr-drafts/ADR-CONI-002.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/adr-drafts/INDEX.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/business-review.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/compile-manifest.json`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/implementation-plan.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/slice-acceptance-checklist.md`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/technical-review.md`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars (`standards/`, `scripts/`, `tests/`, `skills/`, `agents/`, `workflows/`, `context/`, `.claude/`, `.agents/`, `docs/`), `ecosystems/_local/consede-erp/agentic/tools/**`, `coni-us-01-pre-us-loop.json`, `planning/`, any git write (`S1`).

## 2. Content

- **1. `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json`:**
  - Under `domain_data_model.context_map[]`:
    - Add `"target_entity": "ENT-CONI-ROOT"` to the `"Invoices"` entry.
    - Add `"target_entity": "ENT-CONE-ROOT"` to the `"Disbursements"` entry.
  - Keep existing UTF-8 JSON structure, LF newlines (`\n`), and Spanish prose intact. Do NOT alter `coni-us-01-pre-us-loop.json` (read-only).
- **2. Strict validation (`py -B`):**
  - `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json` (`exit 0`, `"passed": true`, `"errors": []`)
  - `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json` (`exit 0`, `"passed": true`, `"errors": []`)
- **3. Deterministic Recompilation & `--check` Parity (`py -B`):**
  - `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json --out ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor --adapter consede-erp --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --json`
  - `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json --out ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor --adapter consede-erp --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --check --json` (`exit 0`, `"passed": true`)
  - `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json --out ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01 --adapter consede-erp --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --json`
  - `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json --out ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01 --adapter consede-erp --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --check --json` (`exit 0`, `"passed": true`)
- **4. Verify compiled outputs:**
  - Confirm `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/technical-review.md` contains `Banking ||--o{ IncomeReconciliation`, `Invoices ||--o{ IncomeReconciliation`, `Expenses ||--o{ ExpenseReconciliation`, and `Disbursements ||--o{ ExpenseReconciliation`, and uses `agentic/tools/design_package_compiler.py` banners (zero `scripts/design_package_compiler.py`).

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `module-anchor.json` declares `target_entity` on `Invoices` and `Disbursements`, both pilot packages pass `--strict --json` (`passed: true`), both compiled directories pass `--check --json` (`passed: true`), and `compiled/module-anchor/technical-review.md` preserves all 4 expected multi-root ER Mermaid edges | Validator `--strict`, compiler `--check`, & Mermaid edges PASS |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-DSN-945-obs.json` |

**Acceptance command:**

```bash
py -B ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json --out ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor --adapter consede-erp --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --check --json
```

## 4. Rollback

Restore `ecosystems/_local/consede-erp/docs/design/reconciliations/` from `.rollback/` or prior backup.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Compiled files retain stale timestamps/files if output dir is dirty | LOW | Re-run `--check --json` immediately after recompiling both directories | `cs-solution-designer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `ecosystems/_local/consede-erp/docs/design/reconciliations/{module-anchor.json,compiled/module-anchor/,compiled/coni-us-01/}`, `planning/upstream-ai-standard/audits/HUB-DSN-945-obs.json` | Updated `module-anchor.json` (`Invoices` -> `ENT-CONI-ROOT`, `Disbursements` -> `ENT-CONE-ROOT`), validated both packages `--strict` (`errors: []`), recompiled & verified `--check` (`15` + `11` files, `mismatches: []`), confirmed all 4 Mermaid edges & local banners, and verified `predev_bench` (`hot_spots=7 elicitation=0`) |

- Result: PASS (`done`)
- Dispatches: 1/1 (`8c1b10e1-538f-4fc6-9ec3-f453dfe784d9`, Phase 4 `success_predicate`; `handoff_envelope_validator.py` `PASS`)
- Checks: `design_package_validator.py --strict --json` on both pilot packages (`passed: true`); `design_package_compiler.py --check --json` on `compiled/module-anchor` (`15` files) & `compiled/coni-us-01` (`11` files) (`passed: true`, `mismatches: []`); `predev_bench.py` (`owner_questions=7, blocking_open_questions=0`); `0` Hub pillar mutations -> `planning/upstream-ai-standard/audits/HUB-DSN-945-obs.json`
- Audit: PASS (`HUB-SEC-945`, `planning/upstream-ai-standard/audits/HUB-SEC-945-verdict.md`)
- Close reason: Pilot packages updated with explicit `target_entity` mappings and deterministically recompiled against Wave 4.3 consede-erp tooling.
