# Manifest: upstream-ai-standard W4.2 - Hub Backport of Wave 4.1 Hardening

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `upstream-ai-standard`, wave `W4.2` (Hub Development Plane backport of `W4.1` hardening; boundaries `B1`-`B2` & `F10`-`F11`: **ZERO** writes to `ecosystems/**`; **ZERO** agent git writes `S1`) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | Wave 4.1 pilot hardening (`ecosystems/_local/consede-erp/agentic/tools/`) and `planning/upstream-ai-standard/handoff-w4.1.md` (`HUB-SEC-942` verified `SEC-941-01/02/06c/06d`) |
| Prerequisite | Wave 4.1 `manifest-w4.1.md` `CLOSED_APPROVED` (`2026-12-08`; commits on `main`: `c521908`, `b317df8`) |
| State | `CLOSED_APPROVED` (2026-12-08; commits on `main`: `f5d02df`, `d3b11e3`; owner: `"ok vamos con 4.3"`) |
| Dispatch Budget | `2` dispatches (`HUB-TLG-943` + `HUB-SEC-943`; `HUB-ARC-943` runs at `0` dispatches on orchestrator lane) |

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

---

## 1. Exact Scope (`9` Hub Files, Zero Writes to `ecosystems/**`)

### 1.1 `HUB-ARC-943` (`cs-agentic-system-architect`, `0` dispatches, class `M`)
1. `standards/upstream-agentic-standard/conformance/schemas/profile.schema.json`:
   - Document optional `"pbi_prose_forbidden_patterns": { "type": "array", "items": { "type": "string" } }`.
2. `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`:
   - Add generic enterprise-ERP `"pbi_prose_forbidden_patterns"` (`TenantAwareEntity`, `InheritedFromRoot`, `RequireCompanyOrNotify`, `RequiresActiveTenantBehavior`, `CompanyId`, `UserRef`, `\bLocalFK\b`, `\bTypedRef\b`, `\bReadModel\b`, `\bAggregateRoot\b`, `\bJWT\b`, `\b[Bb]ackend\b`, and generic multi-word PascalCase C# suffix pattern `\b[A-Z][a-z]+(?:[A-Z][a-z0-9]+)*(?:Id|Dto|Entity|Repository|Controller|Reconciliation|Movement|Confirmed|Reversed)\b`) with zero single-client hardcoding.
3. `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json`:
   - Clean `AC-005.given` (`without an active company`, replacing `CompanyId = 0`) so the Hub canonical valid fixture passes the hardened validator cleanly.

### 1.2 `HUB-TLG-943` (`cs-tooling-engineer`, dispatch `1/2`, class `L`)
4. `scripts/design_package_validator.py`:
   - Extend `validate_pbi_tech_leak` to scan PBI-referenced `acceptance_criteria[]` (`given`, `when`, `then`) and business prose against `pbi_forbidden_patterns` + optional `pbi_prose_forbidden_patterns` (keeping `business_flows[].{commands,domain_events}` on `pbi_forbidden_patterns` only, and keeping Hub `scripts/design_package_validator.py` docstrings).
5. `scripts/design_package_compiler.py`:
   - In `_render_ado_briefs()`, emit `- **Origen:**` using `fl.get("origen_detail")` with deterministic fallback to `original_request` (`l1_id`, `date`), and port `_resolve_cm_target_entity()` multi-root ER Mermaid context targeting (preserving Hub `scripts/design_package_compiler.py` banner/docstrings).
6. `scripts/predev_bench.py`:
   - Deduplicate `owner_questions` on `(package_id, hot_spot_id)` / `hot_spot_id` between `hot_spots` and telemetry/elicitation JSONL (keeping Hub `scripts/predev_bench.py` docstrings).
7. `tests/test_design_package_validator.py`:
   - Add regression tests proving PBI-linked `acceptance_criteria` and business prose tech-leak detection + clean Spanish pass + backward compatibility with `profile=None`.
8. `tests/test_design_package_compiler.py`:
   - Add regression tests proving `- **Origen:**` provenance rendering in `ado-briefs/PBI-*.md` and multi-root ER Mermaid context targeting.
9. `tests/test_predev_bench.py`:
   - Add regression tests proving `(package_id, hot_spot_id)` / `hot_spot_id` deduplication across `hot_spots` and JSONL telemetry/elicitation logs.

### 1.3 `HUB-SEC-943` (`cs-agent-security-auditor`, dispatch `2/2`, class `L`)
- Independent Phase 1 audit of all `9` modified Hub files plus both W4.2 work-item specs (`D-CLOSE-1`), confirming `0` regressions, full Hub unit tests `PASS`, `script_contract_linter.py --strict` `0` errors, `validate_repo.py` `exit 0`, and `0` writes under `ecosystems/**`.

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
| `HUB-ARC-943` | `cs-agentic-system-architect` | `M` | `done` | 0/3 | `PASS_WITH_RISKS (HUB-SEC-943)` | `exempt: context` | `profile.schema.json`, generic `enterprise-erp.json` prose rules, clean `coni-minimal-design-package.json` `AC-005` (`strict` PASS; F-SEC-03 LOW queued W4.3+) |
| `HUB-TLG-943` | `cs-tooling-engineer` | `L` | `done` | 1/3 | `PASS_WITH_RISKS (HUB-SEC-943)` | `planning/upstream-ai-standard/audits/HUB-TLG-943-obs.json` | Validator/compiler/predev_bench backport + `3` test suites (`77` OK, linter `0` err, `validate_repo.py` `0`, `0` eco changes; F-SEC-01/02 MEDIUM & F-SEC-04/05 LOW queued W4.3+; F-SEC-06 resolved W4.2) |
| `HUB-SEC-943` | `cs-agent-security-auditor` | `L` | `done` | 1/3 | `PASS_WITH_RISKS` | `planning/upstream-ai-standard/audits/HUB-SEC-943-verdict.md` | Independent Phase 1 audit (`0` CRITICAL, `0` HIGH, `2` MEDIUM `F-SEC-01`/`F-SEC-02`, `3` LOW `F-SEC-03`..`F-SEC-05` queued W4.3+; `F-SEC-06` resolved W4.2) |

---

## 4. Wave 4.2 Gate G1 Decision Requested from Owner

Awaiting explicit owner approval at **Wave 4.2 Gate G1** (`"ok procede"`) to:
1. Backport the 4 Wave 4.1 hardening improvements strictly into the **Hub Development Plane** (`9` files across `standards/`, `scripts/`, `tests/`) with **zero writes inside `ecosystems/**`**.
2. Authorize the `2`-dispatch budget (`HUB-TLG-943` + `HUB-SEC-943`; `HUB-ARC-943` uses `0` dispatches).
