# HUB-TLG-941 - Consede ERP Offline Pre-Dev Tools, Schemas, Harness Settings & Tests

| Field | Value |
|---|---|
| Work item | `HUB-TLG-941` (`agentic/tools/schema_lite.py`, `design_package_validator.py`, `design_package_compiler.py`, `predev_bench.py`, `predev-schemas/**`, `agentic/tools/tests/test_predev_pack.py`, `agentic/harness/settings.json`, `.claude/settings.json` under `ecosystems/_local/consede-erp/`) |
| Engagement / wave | `upstream-ai-standard` / `W4` (Product plane pilot on git-ignored `ecosystems/_local/consede-erp`) |
| Single owner | `cs-tooling-engineer` |
| Work class | `L` (self-contained offline product-plane Pre-Dev CLI pack + schemas + harness permissions + tests) |
| Delegation reason | lane ownership (`agentic/tools/**` and tool settings/tests inside `ecosystems/_local/consede-erp/` belong to `cs-tooling-engineer` per `planning/upstream-ai-standard/lanes-w4-product.md`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` approved at Gate G1 on `2026-12-08` |
| Phase authorized | `4` |
| Gated files | `ecosystems/_local/consede-erp/agentic/tools/schema_lite.py`, `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py`, `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py`, `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py`, `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/aidor-report.schema.json`, `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/contracts-ui.schema.json`, `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/design-package.schema.json`, `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/domain-data-model.schema.json`, `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/profile.schema.json`, `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/spike-record.schema.json`, `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/state-machine.schema.json`, `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json`, `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py`, `ecosystems/_local/consede-erp/agentic/harness/settings.json`, `ecosystems/_local/consede-erp/.claude/settings.json` (approved at Wave 4 Gate G1 on `2026-12-08`) |
| Depends on | `HUB-ARC-941`, `HUB-AGT-941` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls (`30` child + `10` parent verification), `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "(Recommended) Artefactos estructurados canónicos en JSON (requisitos/reglas, FSM, modelo de datos, contratos, slices) + un compilador determinístico stdlib que genera las vistas Markdown legibles para revisión humana (incluyendo el implementation-plan listo para consede-erp), con verificación anti-edición manual (como agent_compiler.py)"
> - `2026-12-07`, `grill-me Q3`

> "(Recommended) Crear un módulo/script hermano offline (predev_bench.py) con el mismo contrato que friction_bench.py (sin puntaje compuesto, métricas separadas y n/a explícito) que mida: preguntas al dueño, rondas de revisión por gate, ítems POR DEFINIR bloqueantes, tasa de escalación S->M->L, defectos de diseño escapados a ejecución (post-handoff) y desviaciones de alcance — y enlazar ambos reportes para comparar Pre-Dev vs Ejecución en un mismo engagement"
> - `2026-12-07`, `grill-me Q7`

> "ok procede"
> - `2026-12-08`, `gate G1 (W4)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "un compilador determinístico stdlib que genera las vistas Markdown legibles para revisión humana (incluyendo el implementation-plan listo para consede-erp), con verificación anti-edición manual" | Install self-contained offline Python stdlib scripts (`schema_lite.py`, `design_package_validator.py`, `design_package_compiler.py`) and local `predev-schemas/` (7 JSON schemas + `enterprise-erp.profile.json`) inside `ecosystems/_local/consede-erp/agentic/tools/`, plus byte-identical `agentic/harness/settings.json` & `.claude/settings.json` allow rules (`LF`). |
| S2 | "Crear un módulo/script hermano offline (predev_bench.py)" | Install `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py` and author `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py` verifying CLI `--help`/`--json`, validate+compile+`--check` round-trip in OS temp dir, `AGENT-SPEC-BOUNDARY`, `settings.json` parity, `briefing-config.erp.json` briefing build+audit for `business-analyst-agent`, and zero Hub `../../` or `ecosystems/_local` strings. |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/agentic/tools/schema_lite.py`
- `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py`
- `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py`
- `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py`
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/aidor-report.schema.json`
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/contracts-ui.schema.json`
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/design-package.schema.json`
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/domain-data-model.schema.json`
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/profile.schema.json`
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/spike-record.schema.json`
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/state-machine.schema.json`
- `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json`
- `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py`
- `ecosystems/_local/consede-erp/agentic/harness/settings.json`
- `ecosystems/_local/consede-erp/.claude/settings.json`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars (`standards/`, `skills/`, `agents/`, `workflows/`, `scripts/`, `context/`, `tests/`, `.claude/`, `.agents/`, `docs/`), `consede-erp/agentic/agents/**`, `consede-erp/agentic/context/**`, `consede-erp/docs/design/**`, and any git write (`S1`).

## 2. Content

- Copy exact stdlib scripts from Hub `scripts/` into `ecosystems/_local/consede-erp/agentic/tools/`:
  - `scripts/schema_lite.py` -> `ecosystems/_local/consede-erp/agentic/tools/schema_lite.py`
  - `scripts/design_package_validator.py` -> `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py`
  - `scripts/design_package_compiler.py` -> `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py`
  - `scripts/predev_bench.py` -> `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py`
  (Check docstrings/output messages so zero broken `../../` or `ecosystems/_local` paths are introduced; keep Python 3.8+ stdlib only, zero network/LLM calls, ASCII stdout, LF endings.)
- Copy the 7 JSON schemas from `standards/upstream-agentic-standard/conformance/schemas/` (`aidor-report.schema.json`, `contracts-ui.schema.json`, `design-package.schema.json`, `domain-data-model.schema.json`, `profile.schema.json`, `spike-record.schema.json`, `state-machine.schema.json`) into `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/` (verbatim filenames, LF endings).
- Copy `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json` -> `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json` (intentionally renamed to `.profile.json` to match `predev-charter.md:52` and `pre-dev-shaping/SKILL.md:143`; LF endings).
- Update `ecosystems/_local/consede-erp/agentic/harness/settings.json` adding these 3 exact `allow` entries alongside existing `agentic/tools/` entries (preserving LF line endings and zero duplicate rules across allow/deny/ask):
  - `"Bash(py agentic/tools/design_package_compiler.py *)"`
  - `"Bash(py agentic/tools/design_package_validator.py *)"`
  - `"Bash(py agentic/tools/predev_bench.py *)"`
- Copy `ecosystems/_local/consede-erp/agentic/harness/settings.json` **byte-identically** (`LF` line endings) to `ecosystems/_local/consede-erp/.claude/settings.json` (intentionally syncing the 4 pre-existing `agentic/harness/settings.json` allow rules `next_id.py`, `proc_check.py`, `work_time.py`, `date -Iseconds` alongside the 3 new Pre-Dev allow rules per `agentic/harness/README.md`).
- Author `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py` (pure Python stdlib `unittest`, cleaning all OS temp directories via `tempfile.TemporaryDirectory`) asserting:
  1. `--help` exits `0` on `design_package_validator.py`, `design_package_compiler.py`, `predev_bench.py`.
  2. Round-trip validate (`--profile agentic/tools/predev-schemas/enterprise-erp.profile.json --strict --json`) + compile (`--adapter consede-erp`) + `--check` PASS on a valid minimal package fixture inside an OS temp dir, and `AGENT-SPEC-BOUNDARY` exit `2` when `--out` targets `agentic/specs` (without creating anything in `agentic/specs/`).
  3. Byte-identity of `agentic/harness/settings.json` == `.claude/settings.json` (LF, zero CRLF) + presence of the 3 new allow rules.
  4. `agentic/skills/subagent-briefing/scripts/spawn_brief_builder.py` + `spawn_prompt_auditor.py --strict` with `--config agentic/skills/subagent-briefing/assets/briefing-config.erp.json` builds and passes (`exit 0`, `0` findings) for `business-analyst-agent` in Phase 1 and Phase 4 using a temp spec / fixture path without assuming `docs/design/` already exists on disk! Note: inspect existing `agentic/tools/tests/test_subagent_briefing.py` briefly to reuse valid ERP spec fixture patterns if needed!
  5. Zero `../../` or `ecosystems/_local` strings across all copied/authored files under `agentic/tools/design_package_*.py`, `predev_bench.py`, `schema_lite.py`, `agentic/agents/business-analyst-agent.md`, `agentic/skills/pre-dev-shaping/SKILL.md`, `agentic/workflows/pre-dev-to-implementation-plan.md`, and `agentic/context/predev-charter.md`.
- Run `unittest` on `test_predev_pack`, `test_context_budget_check`, and `test_subagent_briefing` inside `ecosystems/_local/consede-erp` (all passing `exit 0`).

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `design_package_validator.py`, `design_package_compiler.py`, `schema_lite.py`, `predev_bench.py`, `predev-schemas/` (8 JSON files) exist under `agentic/tools/`; `agentic/harness/settings.json` == `.claude/settings.json` byte-for-byte with LF endings and 3 new allow rules | Python check exits `0` |
| A2 | `S2` | `py -m unittest agentic.tools.tests.test_predev_pack agentic.tools.tests.test_context_budget_check agentic.tools.tests.test_subagent_briefing` exits `0` from `ecosystems/_local/consede-erp` | `unittest` exits `0` |
| A3 | `guard` | `script_contract_linter.py` passes on the 5 Python files under `ecosystems/_local/consede-erp/agentic/tools/` (`0` errors) and zero `../../`/`ecosystems/_local` strings exist in Pre-Dev files | Strict linter + Python check exit `0` |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-TLG-941-obs.json` (child lists test/CLI runs; parent re-runs `unittest` + `script_contract_linter.py` + `settings.json` parity) |

**Acceptance command:**

```bash
py -m unittest agentic.tools.tests.test_predev_pack agentic.tools.tests.test_context_budget_check agentic.tools.tests.test_subagent_briefing
```

## 4. Rollback

Restore `agentic/harness/settings.json` and `.claude/settings.json` from `.rollback/consede-erp-w4/` and delete `agentic/tools/schema_lite.py`, `design_package_validator.py`, `design_package_compiler.py`, `predev_bench.py`, `agentic/tools/predev-schemas/`, and `agentic/tools/tests/test_predev_pack.py`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | `spawn_brief_builder.py` fails on `business-analyst-agent` if an `erp` spec fixture lacks `briefing-config.erp.json` headings or `Next_id` format | MEDIUM | Test `spawn_brief_builder.py` + `spawn_prompt_auditor.py --strict` in `test_predev_pack.py` matching existing `test_subagent_briefing.py` patterns in OS temp dir | `cs-tooling-engineer` |
| R2 | Windows line endings break byte-identity between `agentic/harness/settings.json` and `.claude/settings.json` | LOW | Write both files with binary/LF encoding (`newline="\n"`) and assert identical SHA-256 without CRLF | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |
| r2 | `2026-12-08` | Cycle 2: fix actual 7 schema names from `conformance/schemas/`, copy `conformance/profiles/enterprise-erp.json` -> `predev-schemas/enterprise-erp.profile.json`, confirm full byte-identical `.claude/settings.json` sync, and use temp fixture in `test_predev_pack.py` |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `ecosystems/_local/consede-erp/agentic/tools/{schema_lite.py,design_package_validator.py,design_package_compiler.py}`, `agentic/tools/predev-schemas/*.json`, `agentic/harness/settings.json`, `.claude/settings.json` | Installed offline stdlib validator/compiler/`schema_lite`, all `7` schemas + `enterprise-erp.profile.json`, and synced byte-identical LF `settings.json` (`3fb80494...`) with 3 Pre-Dev allow rules |
| S2 | `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py`, `agentic/tools/tests/test_predev_pack.py`, `planning/upstream-ai-standard/audits/HUB-TLG-941-obs.json` | Installed `predev_bench.py` and authored `test_predev_pack.py`; `206/206` unit tests OK and `script_contract_linter --strict` `5/5` files `0` errors / `0` warnings |

- Result: PASS (`HUB-TLG-941` verified in Cycle 2; pending `HUB-SEC-941` audit)
- Dispatches: 2/3 (`c3ff72ae-95fb-41e2-ac65-ff07fb66bd60` C1 read-only escalation on schema filenames; `2cc820cb-3889-43d2-b95c-3eed583cf10c` C2 `success_predicate`)
- Checks: `handoff_envelope_validator.py` C2 PASS (`0` findings); pre/post git snapshot & 15 files verified; `settings.json` byte-identical & LF; `script_contract_linter.py --strict` PASS (`5` files, `0` errors); `py -B -m unittest agentic.tools.tests.test_predev_pack agentic.tools.tests.test_context_budget_check agentic.tools.tests.test_subagent_briefing` PASS (`Ran 206 tests in 25.651s OK`) -> `planning/upstream-ai-standard/audits/HUB-TLG-941-obs.json`
- Audit: PASS_WITH_RISKS (`planning/upstream-ai-standard/audits/HUB-SEC-941-verdict.md`; `0` CRITICAL, `0` HIGH, `1` MEDIUM `SEC-941-01`, `4` LOW `SEC-941-02..05`)
- Close reason: Offline Pre-Dev CLI pack, 8 schema/profile JSONs, harness settings parity, and test suite delivered cleanly; queued for `HUB-DSN-941` and `HUB-SEC-941`
