# Manifest: upstream-ai-standard W4.3 - Hub Security & Genericity Remediation

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `upstream-ai-standard`, wave `W4.3` (Hub Security & Genericity Remediation of `HUB-SEC-943` `F-SEC-01`..`F-SEC-05`; boundaries `B1`-`B2` & `F10`-`F11`: **ZERO** writes to `ecosystems/**`; **ZERO** agent git writes `S1`) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | `planning/upstream-ai-standard/audits/HUB-SEC-943-verdict.md` (`PASS_WITH_RISKS`: `F-SEC-01`, `F-SEC-02` MEDIUM; `F-SEC-03`, `F-SEC-04`, `F-SEC-05` LOW; plus `conformance/README.md` doc note in `F-SEC-06`) |
| Prerequisite | Wave 4.2 `manifest-w4.2.md` `CLOSED_APPROVED` (`2026-12-08`; commits on `main`: `f5d02df`, `d3b11e3`) |
| State | `CLOSED_APPROVED` (2026-12-08; commits on `main`: `f5f31b6`, `9428e28`; owner: `"comits hechos, vamos con la sincronizacion a consede-erp"`) |
| Dispatch Budget | `2` dispatches (`HUB-TLG-944` + `HUB-SEC-944`; `HUB-ARC-944` runs at `0` dispatches on orchestrator lane) |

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

---

## 1. Exact Scope (`10` Hub Files, Zero Writes to `ecosystems/**`)

### 1.1 `HUB-ARC-944` (`cs-agentic-system-architect`, `0` dispatches, class `M`)
1. `standards/upstream-agentic-standard/conformance/schemas/design-package.schema.json`:
   - Document optional `origen_detail` (`{ "type": "string", "minLength": 1 }`) on `business_flows.items.properties` (`F-SEC-02`).
2. `standards/upstream-agentic-standard/conformance/schemas/domain-data-model.schema.json`:
   - Document optional `target_entity` (`{ "type": "string", "minLength": 1 }`) on `context_map.items.properties` (`F-SEC-02`).
3. `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`:
   - Broaden `pbi_prose_forbidden_patterns` PascalCase suffix alternation (`Id|Dto|Entity|Repository|Controller|Service|Handler|Command|Event|Query|Reconciliation|Movement|Order|Invoice|Payment|Confirmed|Reversed|Created|Updated|Deleted`) so it covers generic ERP / Clean Architecture leaks rather than CONI-only suffixes (`F-SEC-03`), verified clean against `coni-minimal-design-package.json`.
4. `standards/upstream-agentic-standard/conformance/README.md`:
   - Update `PBI_TECH_LEAK` row (line 25) to document `pbi_prose_forbidden_patterns`, PBI-linked `acceptance_criteria[]`, and `business_flows[].origen_detail` (`F-SEC-06` doc follow-up).

### 1.2 `HUB-TLG-944` (`cs-tooling-engineer`, dispatch `1/2`, class `L`)
5. `scripts/design_package_compiler.py`:
   - Remove all CONI/CONE pilot literals (`IncomeReconciliation`, `ExpenseReconciliation`, `income`, `invoice`, `expense`, `disbursement`) from `_resolve_cm_target_entity()` and implement generic deterministic token matching against `aggregate_roots` names + `write_owner` tokens (`F-SEC-01`).
   - Remove the dead branch at lines `531-533` so an unresolved `target_entity` falls back safely to `primary_entity_name` without emitting phantom Mermaid nodes (`F-SEC-02`).
   - Normalize whitespace/newlines in `_render_ado_briefs()` when rendering `origen_detail` (`F-SEC-02`).
6. `scripts/design_package_validator.py`:
   - Schema-validate optional `business_flows[].origen_detail` (trimmed non-empty single-line string) and `domain_data_model.context_map[].target_entity` (trimmed non-empty string) (`F-SEC-02`).
   - Validate `context_map[].target_entity` against declared `entity.id` / `entity.name` (`ORPHAN_REFERENCE`) (`F-SEC-02`).
   - Scan `business_flows[].origen_detail` in `validate_pbi_tech_leak()` (`F-SEC-02`).
   - Stop returning early on invalid `pbi_prose_forbidden_patterns` in `validate_pbi_tech_leak()` (still run `PBI_TECH_LEAK` with `compiled_base` + valid prose patterns) and also validate `pbi_prose_forbidden_patterns` in `validate_profile_rules()` without emitting duplicate `PROFILE_VIOLATION` entries (`F-SEC-05`).
7. `scripts/predev_bench.py`:
   - Harden `measure_owner_questions()` against mixed package-scoped vs unscoped telemetry `hot_spot_id` double-counting and non-dict / duplicate `hot_spots` entries (`F-SEC-04`).
8. `tests/test_design_package_validator.py`:
   - Add regression tests for `origen_detail` (`PBI_TECH_LEAK`, multiline `SCHEMA_INVALID`), `target_entity` (`ORPHAN_REFERENCE`, valid id/name, non-string `SCHEMA_INVALID`), and non-early-return + standalone `validate_profile_rules()` for invalid `pbi_prose_forbidden_patterns`.
9. `tests/test_design_package_compiler.py`:
   - Add regression tests for generic multi-root ER Mermaid routing on a non-reconciliation domain (`OrderFulfillment` / `ShipmentTracking`), safe fallback on unresolved `target_entity`, single-line `origen_detail`, and asserting compiled `PBI-CONI-01.md` against both `pbi_forbidden_patterns` and `pbi_prose_forbidden_patterns` (`F-SEC-01`, `F-SEC-02`, `F-SEC-05`).
10. `tests/test_predev_bench.py`:
   - Add regression tests for mixed scoped/unscoped telemetry `hot_spot_id` deduplication (both orders) and non-dict / duplicate `hot_spots` handling (`F-SEC-04`).

### 1.3 `HUB-SEC-944` (`cs-agent-security-auditor`, dispatch `2/2`, class `L`)
- Independent Phase 1 audit verifying full disposition of `F-SEC-01`..`F-SEC-05` (`VERDICT: PASS` target) across all `10` modified Hub files + both W4.3 specs (`D-CLOSE-1`) + `HUB-TLG-944-obs.json`, confirming `0` mutations under `ecosystems/**`, `script_contract_linter --strict` `0` errors, and `validate_repo.py` `exit 0`.

---

## 2. Verification Gates (Phase 4 & 5)

- `py -B -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_predev_bench tests.test_validate_repo_gates`
- `py -B scripts/script_contract_linter.py --strict scripts/design_package_validator.py scripts/design_package_compiler.py scripts/predev_bench.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_predev_bench.py`
- `py -B scripts/validate_repo.py` (`exit 0`, `OVERALL (incl. script contract): PASS`)
- Verify `git status --porcelain=v1 -uall ecosystems` unchanged (`0` writes to `ecosystems/**`).

---

## 3. Shared Iteration Ledger (Orchestrator-Only Writer)

| Work Item | Owner | Class | State | Cycles | Audit Verdict | Observation | Notes |
|---|---|---|---|---|---|---|---|
| `HUB-ARC-944` | `cs-agentic-system-architect` | `M` | `done` | 0/3 | `PASS (HUB-SEC-944)` | `exempt: context` | Schemas (`origen_detail`, `target_entity`), generic ERP prose suffixes (`F-SEC-03`), `conformance/README.md` (`F-SEC-06`; `--strict` PASS) |
| `HUB-TLG-944` | `cs-tooling-engineer` | `L` | `done` | 1/3 | `PASS (HUB-SEC-944)` | `planning/upstream-ai-standard/audits/HUB-TLG-944-obs.json` | Remediated `F-SEC-01/02/04/05` across 6 files (`0` CONI/CONE literals, `83` tests OK, linter `0` err, `validate_repo.py` `0`, `0` eco changes) |
| `HUB-SEC-944` | `cs-agent-security-auditor` | `L` | `done` | 1/3 | `PASS` | `planning/upstream-ai-standard/audits/HUB-SEC-944-verdict.md` | Independent Phase 1 audit (`F-SEC-01`..`F-SEC-06` `CONFIRMED-FIXED`; `0` CRIT/HIGH/MED/LOW; `2` `INFO`) |

---

## 4. Wave 4.3 Gate G1 Decision Requested from Owner

Awaiting explicit owner approval at **Wave 4.3 Gate G1** (`"ok procede"`) to:
1. Remediate `F-SEC-01`..`F-SEC-05` + `conformance/README.md` strictly inside the **Hub Development Plane** (`10` files across `standards/`, `scripts/`, `tests/`) with **zero writes inside `ecosystems/**`**.
2. Authorize the `2`-dispatch budget (`HUB-TLG-944` + `HUB-SEC-944`; `HUB-ARC-944` uses `0` dispatches).
