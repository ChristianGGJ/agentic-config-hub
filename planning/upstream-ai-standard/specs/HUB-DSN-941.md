# HUB-DSN-941 - Consede ERP CONI/CONE Module Anchor, CONI Pre-US Loop & Telemetry Pilot

| Field | Value |
|---|---|
| Work item | `HUB-DSN-941` (`docs/design/reconciliations/module-anchor.json`, `coni-us-01-pre-us-loop.json`, `telemetry/predev-events.jsonl` under `ecosystems/_local/consede-erp/`) |
| Engagement / wave | `upstream-ai-standard` / `W4` (Product plane pilot on git-ignored `ecosystems/_local/consede-erp`) |
| Single owner | `cs-solution-designer` |
| Work class | `L` (real product-plane Module Anchor covering CONI + CONE, first CONI Pre-US Loop, and telemetry pilot) |
| Delegation reason | lane ownership (`ecosystems/_local/consede-erp/docs/design/**` belongs to `cs-solution-designer` per `planning/upstream-ai-standard/lanes-w4-product.md`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` approved at Gate G1 on `2026-12-08` |
| Phase authorized | `4` |
| Gated files | `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json`, `ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json`, `ecosystems/_local/consede-erp/docs/design/reconciliations/telemetry/predev-events.jsonl` (approved at Wave 4 Gate G1 on `2026-12-08`) |
| Depends on | `HUB-ARC-941`, `HUB-AGT-941`, `HUB-TLG-941` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls (`30` child + `10` parent verification), `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "opcion C, interactua cada dev antes de comensar a desarrollar una historia de usuario, si el modulo de consiliaciones. genera un doc con el alcance y hasta ahi lo dejamos solo centremonos en definir bien el alcance"
> - `2026-12-07`, `chat (scope.md)`

> "(Recommended) Contratos funcionales de pantalla estructurados en JSON (rutas, acciones visibles/habilitadas por estado FSM y permiso, estados obligatorios loading/empty/error/read-only/confirmación destructiva, pickers/dependencias y validaciones de formulario) + verificación de tokens/patrones existentes contra design-system.md (si falta un patrón nuevo, dispara design-change-proposal antes de implementar)"
> - `2026-12-07`, `grill-me Q5`

> "(Recommended) 4 olas ordenadas (respetando B1-B2): Ola 1 Estándar normativo + Esquema del Design Package + Compilador/Validadores core; Ola 2 Skills atómicas Pre-Dev (brownfield-recon, domain-modeling-blueprint, state-machine-spec, contract-first-design, spike-protocol, perfil enterprise-erp en blind-spot-audit) + agente cs-solution-designer + predev_bench.py; Ola 3 Workflows Pre-Dev del Hub + plantilla de ecosistema Studio independiente + actualización del ecosystem-standard; Ola 4 Piloto separado en plano de producto sobre consede-erp (pack embebido + business-analyst-agent + 1 módulo/cambio real validado de punta a punta)"
> - `2026-12-07`, `grill-me Q8`

> "ok procede"
> - `2026-12-08`, `gate G1 (W4)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "el modulo de consiliaciones" | Author `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json` (`DP-RECON-ANCHOR-001`, `scale: "module_anchor"`, `work_class: "L"`, `profile: "enterprise-erp"`, `target_ecosystem: "consede-erp"`) covering joint `CONI` + `CONE` Reconciliations grounded in real `consede-erp` brownfield facts (`project-dictionary.md`, `boards/06-taxonomia.md`, `permissions-manifest.json` 0-permissions gap, `tenant-defense.md`, `admin-list-standard.md`). |
| S2 | "Ola 4 Piloto separado en plano de producto sobre consede-erp (pack embebido + business-analyst-agent + 1 módulo/cambio real validado de punta a punta)" | Author `ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json` (`DP-CONI-US01`, `scale: "pre_us_loop"`, real `US-CONI-01` N:M BanBajio credit vs CFDI invoice confirmation & audited reversal, with `read_only_probe` `EXP-001`/`OBS-001`) plus `ecosystems/_local/consede-erp/docs/design/reconciliations/telemetry/predev-events.jsonl`; validate both packages `--strict` and verify OS-temp `--adapter consede-erp` compilation + `--check` with zero writes to `agentic/specs/` or `compiled/` inside the repo. |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/telemetry/predev-events.jsonl`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars (`standards/`, `skills/`, `agents/`, `workflows/`, `scripts/`, `context/`, `tests/`, `.claude/`, `.agents/`, `docs/`), `consede-erp/agentic/**`, `consede-erp/docs/design/reconciliations/compiled/**` (compiled cleanly by `HUB-CTX-941` after `HUB-DSN-941`), any file under `consede-erp/agentic/specs/`, and any git write (`S1`).

## 2. Content

- Read `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json` FIRST as your exact schema reference, plus `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json`, `ecosystems/_local/consede-erp/agentic/context/project-dictionary.md`, `ecosystems/_local/consede-erp/agentic/context/boards/06-taxonomia.md` (`1-160`), and `ecosystems/_local/consede-erp/agentic/context/boards/03-redaccion-pbi.md` (`1-90`).
- **Strictly pure ASCII (`ord <= 127`), LF endings (`\n`), zero `../../` or `ecosystems/_local` strings inside every written file.**
- **1. `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json` (`DP-RECON-ANCHOR-001`):**
  - `scale: "module_anchor"`, `work_class: "L"`, `profile: "enterprise-erp"`, `target_ecosystem: "consede-erp"`.
  - `as_is_inventory` cites real `consede-erp` repo-relative paths (`agentic/context/project-dictionary.md`, `agentic/context/boards/06-taxonomia.md`, `agentic/context/permissions-manifest.json` documenting explicitly `0` reconciliation permission keys currently provisioned, `agentic/context/tenant-defense.md`, `agentic/context/admin-list-standard.md`).
  - Covers joint `CONI` (`IncomeReconciliation` aggregate, `/erp/reconciliations/income/*`) and `CONE` (`ExpenseReconciliation` aggregate, `/erp/reconciliations/expense/*`) boundaries: both `TenantAwareEntity` (`CompanyId` from JWT), local FKs (`BankMovementId`, `InvoiceId`/`ExpenseId`/`DisbursementId`), `UserRef` audit ref, zero `/cnd/*` local routes, deterministic FSMs (`Pending -> Matched -> Confirmed -> Reversed`) with guards & negative transitions mapped to `illegal_transition` `AC-*`, `reconciliation_workbench` UI contracts with `RequireCompanyOrNotify` aggregated-view readonly enforcement + all mandatory UI states, RBAC permission provisioning slice, ADR drafts, closed business actor names (`Tesoreria`, `Contabilidad / Administrativo`, `Aprobador de pagos`) with `0` `PBI_TECH_LEAK` tokens, and `0` unresolved `BLOCKING` hot spots (`HS-*`).
- **2. `ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json` (`DP-CONI-US01`):**
  - `scale: "pre_us_loop"`, `work_class: "L"`, `profile: "enterprise-erp"`, `target_ecosystem: "consede-erp"`.
  - Real `US-CONI-01` story: Confirm and reverse N:M BanBajio bank credit movement vs. stamped CFDI invoice match within 0.50 MXN tolerance, audited reversal releasing pending balances, active-company `CompanyId` isolation, and `reconciliation_workbench` interactive states + RBAC permission guard. Includes `EXP-001`/`OBS-001` (`mode: "read_only_probe"` verifying `permissions-manifest.json` gap and local FK rules).
- **3. `ecosystems/_local/consede-erp/docs/design/reconciliations/telemetry/predev-events.jsonl`:**
  - Pure ASCII JSONL lines recording Wave 4 pilot telemetry events (questions, Gate 1/Gate 2 checks, escalation triage `S->M->L`, `AI-DoR` first pass, `EXP-001` probe).
- **Mandatory self-checks before returning:**
  - Run `py ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py` (`--profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json`) on BOTH JSONs (`"passed": true`, `0` errors).
  - Run `py ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py` (`--adapter consede-erp --profile ...`) + `--check` on BOTH JSONs inside a temporary directory via Python `tempfile.TemporaryDirectory()` so zero compiled files or scratch leftovers remain in the repo!

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `module-anchor.json` (`DP-RECON-ANCHOR-001`, `scale: "module_anchor"`) and `coni-us-01-pre-us-loop.json` (`DP-CONI-US01`, `scale: "pre_us_loop"`) pass `design_package_validator.py --profile .../enterprise-erp.profile.json --strict --json` (`"passed": true`, `0` errors) | Strict validator exits `0` on both JSONs |
| A2 | `S2` | `design_package_compiler.py --adapter consede-erp` + `--check` pass on both packages (tested in OS temp dir), `telemetry/predev-events.jsonl` parses as valid ASCII JSONL, and `0` files were written to `agentic/specs/` | Compiler round-trip & JSONL check exit `0` |
| A3 | `guard` | Pure ASCII (`ord <= 127`), LF endings, zero `../../` or `ecosystems/_local` strings, zero `agentic/specs/` writes | Python check exits `0` |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-DSN-941-obs.json` (parent re-runs `design_package_validator.py --strict --json` + OS-temp `design_package_compiler.py --check` on both packages) |

**Acceptance command:**

```bash
py ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json
```

## 4. Rollback

Delete `ecosystems/_local/consede-erp/docs/design/reconciliations/`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Domain JSON package triggers `PBI_TECH_LEAK` or schema error (`BLOCKING_OPEN_QUESTION`, `FSM_DEAD_END`, `DOMAIN_WRITE_OWNER_COLLISION`) | MEDIUM | Model directly from `coni-minimal-design-package.json`, keep all technical terms out of `pbi_drafts`/`business_flows`, and run `design_package_validator.py --strict` on both packages before handoff | `cs-solution-designer` |
| R2 | Non-ASCII Spanish characters (`ó`, `í`, `ñ`) or CRLF leak into pilot JSON/JSONL | LOW | Check all 3 files with pure ASCII + LF Python assertion before returning | `cs-solution-designer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->
- Result: PASS (`done_pending_sec941`)
- Dispatches: 1/1 (`3bac7e46-3c9a-4ade-8fcf-b9c70e3f02ce`, Phase 4 `success_predicate`; `handoff_envelope_validator.py` `PASS`, `counts: {}`)
- Checks: `design_package_validator.py --strict --json` (`exit 0`, `0` errors / `0` warnings on `module-anchor.json` + `coni-us-01-pre-us-loop.json`); `design_package_compiler.py --adapter consede-erp --check --json` in OS temp (`15` + `11` files, `0` mismatches); `telemetry/predev-events.jsonl` (`12` valid ASCII JSONL lines); pre-snap diff exact (`3` granted files only, `0` `agentic/specs/` writes, pure ASCII, LF only); evidence `planning/upstream-ai-standard/audits/HUB-DSN-941-obs.json`
- Audit: PASS_WITH_RISKS (`planning/upstream-ai-standard/audits/HUB-SEC-941-verdict.md`; `0` CRITICAL, `0` HIGH, `1` MEDIUM `SEC-941-01`, `4` LOW `SEC-941-02..05`)
- Close reason: Both real `consede-erp` Reconciliations Pre-Dev Design Packages (`CONI` + `CONE`) and pilot telemetry validated strictly against `enterprise-erp` profile and compiled deterministically with zero boundary or parity defects.
