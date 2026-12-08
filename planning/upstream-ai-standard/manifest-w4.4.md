# Manifest: upstream-ai-standard W4.4 - Sync Wave 4.3 Hardening to consede-erp

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `upstream-ai-standard`, wave `W4.4` (Product Plane sync of Wave 4.3 hardening into `ecosystems/_local/consede-erp/`; boundaries `B1`-`B2` & `F10`-`F11`: **ZERO** writes to Hub root pillars `standards/`, `skills/`, `agents/`, `workflows/`, `scripts/`, `context/`, `tests/`, `.claude/`, `.agents/`, `docs/`; **ZERO** agent git writes `S1`) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | Wave 4.3 Hub remediation (`planning/upstream-ai-standard/manifest-w4.3.md`, `HUB-SEC-944` `VERDICT: PASS`, commits on `main`: `f5f31b6`, `9428e28`) |
| Prerequisite | Wave 4.3 `manifest-w4.3.md` `CLOSED_APPROVED` (`2026-12-08`; commits on `main`: `f5f31b6`, `9428e28`) |
| State | `AWAITING_FINAL_GATE` (Phase 5 SELF-REVIEW complete; `3/3` dispatches used; `HUB-SEC-945` `VERDICT: PASS`) |
| Briefing Config | `planning/upstream-ai-standard/briefing-config.w4.json` (product lanes in `planning/upstream-ai-standard/lanes-w4-product.md`) |
| Dispatch Budget | `3` dispatches (`HUB-TLG-945` + `HUB-DSN-945` + `HUB-SEC-945`) |

---

## 0a. Owner's words of record (verbatim, append-only)

| Date | Channel | Words |
|---|---|---|
| 2026-12-07 | chat (`scope.md`) | "Vamos a investigar una base para un estandar del desarrollo con IA, enfocado en el proceso inicial como diseño y modelado y todo lo que va antes del desarrollo ejecutado con los agentes de IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo" |
| 2026-12-07 | chat (`scope.md`) | "opcion C, interactua cada dev antes de comensar a desarrollar una historia de usuario, si el modulo de consiliaciones. genera un doc con el alcance y hasta ahi lo dejamos solo centremonos en definir bien el alcance" |
| 2026-12-07 | `grill-me` Q3 | "(Recommended) Artefactos estructurados canónicos en JSON (requisitos/reglas, FSM, modelo de datos, contratos, slices) + un compilador determinístico stdlib que genera las vistas Markdown legibles para revisión humana (incluyendo el implementation-plan listo para consede-erp), con verificación anti-edición manual (como agent_compiler.py)" |
| 2026-12-07 | `grill-me` Q8 | "(Recommended) 4 olas ordenadas (respetando B1-B2): Ola 1 Estándar normativo + Esquema del Design Package + Compilador/Validadores core; Ola 2 Skills atómicas Pre-Dev (brownfield-recon, domain-modeling-blueprint, state-machine-spec, contract-first-design, spike-protocol, perfil enterprise-erp en blind-spot-audit) + agente cs-solution-designer + predev_bench.py; Ola 3 Workflows Pre-Dev del Hub + plantilla de ecosistema Studio independiente + actualización del ecosystem-standard; Ola 4 Piloto separado en plano de producto sobre consede-erp (pack embebido + business-analyst-agent + 1 módulo/cambio real validado de punta a punta)" |
| 2026-12-08 | chat (W4 Final Gate) | "commits hechos, procede con 4.1" |
| 2026-12-08 | chat (W4.1 next steps) | "cuales son mis siguientes pasos naturales?" |
| 2026-12-08 | chat (W4.1 next steps) | "1" |
| 2026-12-08 | gate G1 (W4.2) | "ok procede" |
| 2026-12-08 | chat (W4.2 Final Gate -> W4.3) | "ok vamos con 4.3" |
| 2026-12-08 | gate G1 (W4.3) | "ok procede" |
| 2026-12-08 | chat (W4.3 Final Gate -> W4.4) | "comits hechos, vamos con la sincronizacion a consede-erp" |
| 2026-12-08 | gate G1 (W4.4) | "ok procede" |

---

## 1. Exact Scope (`ecosystems/_local/consede-erp/` ONLY; Zero Writes to Hub Root Pillars)

### 1.1 `HUB-TLG-945` (`cs-tooling-engineer`, dispatch `1/3`, class `L` - `7` files under `ecosystems/_local/consede-erp/agentic/tools/`)
1. `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/design-package.schema.json`:
   - Add optional `origen_detail` (`{ "type": "string", "minLength": 1 }`) on `business_flows.items.properties`.
2. `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/domain-data-model.schema.json`:
   - Add optional `target_entity` (`{ "type": "string", "minLength": 1 }`) on `context_map.items.properties`.
3. `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json`:
   - Preserve all existing `consede-erp` `pbi_prose_forbidden_patterns` entries and append the Wave 4.3 generic PascalCase suffix pattern from `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`.
4. `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py`:
   - Sync Wave 4.3 `_tokenize_domain_words()`, generic `_resolve_cm_target_entity()` (zero CONI/CONE literals, no dead phantom-node branch), and single-line `origen_detail` normalization, preserving local `agentic/tools/design_package_compiler.py` `_banner()` and docstrings (zero Hub-relative path leakage).
5. `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py`:
   - Sync Wave 4.3 `origen_detail` & `target_entity` schema validation, `ORPHAN_REFERENCE` check on `context_map[].target_entity`, `PBI_TECH_LEAK` scan on `origen_detail`, non-early-return `report_profile_errors`, and `validate_profile_rules()` `pbi_prose_forbidden_patterns` check, preserving local `agentic/tools/` docstrings.
6. `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py`:
   - Sync Wave 4.3 mixed scoped/unscoped telemetry `hot_spot_id` deduplication and non-dict / duplicate `hot_spots` filtering, preserving local `agentic/tools/predev_bench.py` docstring.
7. `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py`:
   - Add regression tests covering all synced Wave 4.3 behaviors (`origen_detail`, `target_entity`, generic multi-root Mermaid routing, invalid `pbi_prose_forbidden_patterns` non-suppression, mixed scoped/unscoped `hot_spot_id` dedup, and zero Hub-relative path leakage).

### 1.2 `HUB-DSN-945` (`cs-solution-designer`, dispatch `2/3`, class `M` - `ecosystems/_local/consede-erp/docs/design/reconciliations/`)
8. `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json`:
   - Add explicit `"target_entity": "ENT-CONE-ROOT"` to `Disbursements` and `"target_entity": "ENT-CONI-ROOT"` to `Invoices` in `context_map[]` so multi-root ER Mermaid routing remains deterministic under the generic Wave 4.3 compiler without CONI/CONE literals.
9. Recompile `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/**` and `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/**` using `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py` with the updated `enterprise-erp.profile.json`, verifying `--strict` validation (`exit 0`), `--check --json` (`passed: true`), and multi-root Mermaid edges (`Expenses`/`Disbursements` -> `ExpenseReconciliation`, `Banking`/`Invoices` -> `IncomeReconciliation`).

### 1.3 `HUB-SEC-945` (`cs-agent-security-auditor`, dispatch `3/3`, class `L`)
- Independent Phase 1 read-only audit verifying Wave 4.3 parity inside `ecosystems/_local/consede-erp/`, zero CONI/CONE literals in `agentic/tools/design_package_compiler.py`, zero Hub-relative path leakage, clean compiled `--check` & tool tests (`PASS`), zero mutations in Hub root pillars, and `D-CLOSE-1`.

---

## 2. Verification Gates (Phase 4 & 5)

- `py -B -m unittest ecosystems._local.consede-erp.agentic.tools.tests.test_predev_pack`
- `py -B scripts/script_contract_linter.py --strict ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/agentic/tools/predev_bench.py ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py`
- `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json`
- `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json --profile ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json`
- `py -B ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py ... --check --json` on both `compiled/module-anchor` and `compiled/coni-us-01`
- `py -B scripts/validate_repo.py` (`exit 0`, `OVERALL (incl. script contract): PASS`) and zero mutations in Hub root pillars (`B2`).

---

## 3. Shared Iteration Ledger (Orchestrator-Only Writer)

| Work Item | Owner | Class | State | Cycles | Audit Verdict | Observation | Notes |
|---|---|---|---|---|---|---|---|
| `HUB-TLG-945` | `cs-tooling-engineer` | `L` | `done` | 1/3 | `PASS (HUB-SEC-945)` | `planning/upstream-ai-standard/audits/HUB-TLG-945-obs.json` | Synced Wave 4.3 schemas, merged ERP profile, generic compiler/validator/bench & `test_predev_pack` (`15` OK, linter `0` err, `validate_repo` `0`, `0` CONI literals) |
| `HUB-DSN-945` | `cs-solution-designer` | `M` | `done` | 1/3 | `PASS (HUB-SEC-945)` | `planning/upstream-ai-standard/audits/HUB-DSN-945-obs.json` | Added `target_entity` (`Invoices`/`Disbursements`) in `module-anchor.json`, `--strict` PASS, recompiled & `--check` PASS (`15` + `11` files, `4` Mermaid edges) |
| `HUB-SEC-945` | `cs-agent-security-auditor` | `L` | `done` | 1/3 | `PASS` | `planning/upstream-ai-standard/audits/HUB-SEC-945-verdict.md` | Independent Phase 1 audit (`VERDICT: PASS`; `0` CRIT/HIGH/MED/LOW; `2` `INFO`; `16/16` digests matched; `0` Hub root edits) |

---

## 4. Wave 4.4 Gate G1 Decision Requested from Owner

Awaiting explicit owner approval at **Wave 4.4 Gate G1** (`"ok procede"`) to:
1. Sync Wave 4.3 hardening into `ecosystems/_local/consede-erp/` (`HUB-TLG-945` tooling/schemas + `HUB-DSN-945` `module-anchor.json` `target_entity` + recompilation) with **zero writes to Hub root pillars (`B2`)**.
2. Authorize the `3`-dispatch budget (`HUB-TLG-945` + `HUB-DSN-945` + `HUB-SEC-945`).
