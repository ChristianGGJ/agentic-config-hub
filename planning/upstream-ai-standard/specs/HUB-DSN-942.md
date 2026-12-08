# HUB-DSN-942 - Remediate Consede ERP Pilot Prose, Provenance, SoD Invariant, and Telemetry (SEC-941-01/02/06)

| Field | Value |
|---|---|
| Work item | `HUB-DSN-942` (`module-anchor.json`, `coni-us-01-pre-us-loop.json`, `telemetry/predev-events.jsonl` under `ecosystems/_local/consede-erp/docs/design/reconciliations/`) |
| Engagement / wave | `upstream-ai-standard` / `W4.1` |
| Single owner | `cs-solution-designer` |
| Work class | `L` (remediates `SEC-941-01`, `SEC-941-02`, `SEC-941-06b`, `SEC-941-06d` in both real `consede-erp` pilot packages) |
| Delegation reason | lane ownership (`ecosystems/_local/consede-erp/docs/design/**` belongs to `cs-solution-designer` per `planning/upstream-ai-standard/lanes-w4-product.md`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.1.md` (`"commits hechos, procede con 4.1"`, `2026-12-08`) |
| Phase authorized | `4` |
| Gated files | `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json`, `ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json`, `ecosystems/_local/consede-erp/docs/design/reconciliations/telemetry/predev-events.jsonl` |
| Depends on | `HUB-TLG-942` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls (`30` child + `10` parent verification), `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "commits hechos, procede con 4.1"
> - `2026-12-08`, `chat (W4 Final Gate)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "commits hechos, procede con 4.1" | Remediate `SEC-941-01` (rewrite `business_flows` prose and `acceptance_criteria` in pure Spanish business language with `0` `PBI_TECH_LEAK` against hardened `enterprise-erp.profile.json`), `SEC-941-02` (add `origen_detail` with person/date/source on every `FL-*`), `SEC-941-06b` (add explicit `ReversedByUserRef != ConfirmedByUserRef` four-eyes SoD invariant + rule + closure target), and `SEC-941-06d` (add `hot_spot_id` to `predev-events.jsonl` `owner_question` lines so `predev_bench.py` deduplicates to `owner_questions=7`). |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/telemetry/predev-events.jsonl`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars, `consede-erp/agentic/**`, `consede-erp/docs/design/reconciliations/compiled/**` (recompiled by `HUB-CTX-942`), `agentic/specs/**`, any git write (`S1`).

## 2. Content

- **Pure ASCII (`ord <= 127`), LF endings (`\n`), zero `../../` or `ecosystems/_local` strings inside every written file, always run Python with `-B` so `__pycache__` is never created!**
- First inspect `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json` and run `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ... --strict --json` on both packages to list all exact `PBI_TECH_LEAK` locations.
- **1. Both `module-anchor.json` (`DP-RECON-ANCHOR-001`) and `coni-us-01-pre-us-loop.json` (`DP-CONI-US01`):**
  - **`SEC-941-01` (pure Spanish business prose):** Rewrite ALL `business_flows[].{title,main_steps,alternate_flows,exception_flows}` AND ALL `acceptance_criteria[].{given,when,then}` in clean Spanish business terminology — ZERO technical/C# identifiers (`IncomeReconciliation`, `ExpenseReconciliation`, `BankMovement`, `PaymentComplement`, `ConfirmIncomeMatch`, `ConfirmExpenseMatch`, `ReverseIncomeMatch`, `ReverseExpenseMatch`, `StageIncomeMatch`, `ClearIncomeMatch`, `IncomeReconciliationConfirmed`, `ExpenseReconciliationConfirmed`, `Invoice`, `Expense`, `Disbursement`, `BankAccountId`, `InvoiceId`, `ExpenseId`, `DisbursementId`, `CompanyId`, `UserRef`, `TenantAwareEntity`, `InheritedFromRoot`, `RequireCompanyOrNotify`, `RequiresActiveTenantBehavior`, `LocalFK`, `TypedRef`, `ReadModel`, `AggregateRoot`, `JWT`, `backend`). Replace them with clean domain business wording (`conciliacion de ingresos`, `conciliacion de egresos`, `movimiento bancario`, `factura emitida (CFDI)`, `gasto`, `desembolso`, `empresa activa`, `usuario sin empresa activa`, `sistema`, `servidor rechazando la solicitud`). Keep `domain_data_model`, `state_machine`, `contracts_and_ui`, and `business_flows[].{commands,domain_events}` intact!
  - **`SEC-941-02` (explicit `Origen` provenance):** Keep `"origen"` inside `"gathered"` / `"proposed_validated"`, AND add `"origen_detail": "levantado con Product Owner / Tesoreria el 2026-12-08 (chat y agentic/context/boards/06-taxonomia.md)"` (or specific board doc/owner source matching each flow) on EVERY `business_flows[]` entry in both packages!
  - **`SEC-941-06b` (four-eyes SoD invariant):** Add an explicit domain invariant on `IncomeReconciliation` & `ExpenseReconciliation` (`ReversedByUserRef != ConfirmedByUserRef` on confirmed-to-reversed transition when four-eyes SoD policy is enabled / tracked) + matching business rule / `closure_targets[]` so every `BR-*` and `INV-*` has a clean `closure_targets[]` entry and passes `--strict`!
- **2. `telemetry/predev-events.jsonl` (`SEC-941-06d`):**
  - Tag each `owner_question` event corresponding to `HS-001`..`HS-003` with `"hot_spot_id": "HS-001"` / `"HS-002"` / `"HS-003"` (keep pure ASCII LF JSONL) so `predev_bench.py` deduplicates `owner_questions` (`owner_questions: 7`, zero double-count).
- **Mandatory self-checks before returning (always with `py -B`!):**
  - `design_package_validator.py --profile .../enterprise-erp.profile.json --strict --json` on BOTH packages (`exit 0`, `"passed": true`, `0` errors, `0` warnings).
  - Compile BOTH packages in an OS `TemporaryDirectory()` via `design_package_compiler.py --adapter consede-erp --profile ...` + `--check --json` (`exit 0`, `0` mismatches) AND assert inside the temp dir that compiled `ado-briefs/PBI-*.md` contain `- **Origen:**`, reference `agentic/tools/design_package_compiler.py` (never `scripts/design_package_compiler.py`), and contain zero technical leak tokens (`CompanyId`, `JWT`, `IncomeReconciliation`, `RequireCompanyOrNotify`).
  - `predev_bench.py ecosystems/_local/consede-erp/docs --json` (`exit 0`, `blocking_open_questions: 0`, `owner_questions: 7`).
  - Verify `0` files in `agentic/specs/` (only `.gitignore`, `TEMPLATE.md`), `0` files in `compiled/`, `0` `__pycache__` directories, pure ASCII (`ord <= 127`), LF (`0` `\r` bytes), zero `../../` or `ecosystems/_local`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | Both `module-anchor.json` & `coni-us-01-pre-us-loop.json` pass hardened `design_package_validator.py --strict --json` (`0` `PBI_TECH_LEAK`), OS-temp `design_package_compiler.py --check --json` passes with `- **Origen:**` & `agentic/tools/` banner, `predev_bench.py` reports `owner_questions: 7` & `blocking_open_questions: 0`, SoD invariant present, pure ASCII LF, zero `agentic/specs/` writes | Strict validator, compiler, bench, and Python guard exit `0` |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-DSN-942-obs.json` |

**Acceptance command:**

```bash
py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json
```

## 4. Rollback

Revert the 3 files under `ecosystems/_local/consede-erp/docs/design/reconciliations/`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Remaining English/C# token triggers `PBI_TECH_LEAK` on strict run | MEDIUM | Re-run strict validator after final edit on both packages until `0` errors | `cs-solution-designer` |
| R2 | Spanish accented character leaks into JSON | LOW | Use ASCII spellings (`Tesoreria`, `Conciliacion`, `confirmacion`, `razon`) and verify `ord <= 127` | `cs-solution-designer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `ecosystems/_local/consede-erp/docs/design/reconciliations/{module-anchor.json,coni-us-01-pre-us-loop.json,telemetry/predev-events.jsonl}`, `planning/upstream-ai-standard/audits/HUB-DSN-942-obs.json` | Rewrote `FL-*`/`AC-*` in pure Spanish business language (`0` `PBI_TECH_LEAK`), added `origen_detail` (`- **Origen:**` verified), added four-eyes `ReversedByUserRef != ConfirmedByUserRef` SoD invariants/rules/closure targets, and tagged `hot_spot_id` (`owner_questions=7`) |

- Result: PASS (`done_pending_sec942`)
- Dispatches: 1/1 (`b50a5c52-dc1e-4e81-9200-23ad1de6bc1d`, Phase 4 `success_predicate`; `handoff_envelope_validator.py` `PASS`)
- Checks: Hardened `design_package_validator.py --strict --json` (`0` errors, `0` warnings on both packages); OS-temp `design_package_compiler.py --adapter consede-erp --check --json` (`15` + `11` files, `0` mismatches, `- **Origen:**` + `agentic/tools/design_package_compiler.py` banner + zero tech tokens in `ado-briefs/PBI-*.md`); `predev_bench.py` (`owner_questions=7`, `blocking_open_questions=0`); `0` `agentic/specs/` writes; pure ASCII LF -> `planning/upstream-ai-standard/audits/HUB-DSN-942-obs.json`
- Audit: PASS_WITH_RISKS (`planning/upstream-ai-standard/audits/HUB-SEC-942-verdict.md`; `0` CRITICAL/HIGH/MEDIUM, `SEC-941-01/02/06b/06d` `CONFIRMED-FIXED`, `HUB-DSN-942-obs.json` confirmed in `HUB-SEC-942-evidence.md`)
- Close reason: Remediated all pilot JSON prose, provenance, SoD, and telemetry findings with zero schema or boundary defects.
