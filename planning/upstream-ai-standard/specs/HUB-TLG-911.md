# HUB-TLG-911 - Deterministic AI-DoR Design Package Validator and Unit Tests

| Field | Value |
|---|---|
| Work item | `HUB-TLG-911` (`scripts/`, `tests/` lane) |
| Engagement / wave | `upstream-ai-standard` / `W1` |
| Single owner | `cs-tooling-engineer` |
| Work class | `L` (deterministic conformance gate implementing all 19 normative error codes) |
| Delegation reason | lane ownership (`scripts/` and `tests/` belong to `cs-tooling-engineer`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w1.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `none` (`scripts/design_package_validator.py` and `tests/test_design_package_validator.py` are new files in `cs-tooling-engineer` lane) |
| Depends on | `HUB-ARC-911`, `HUB-SEC-911` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls, `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "Hay que agregar tambien el paradicma ampliado de Organic-Driven Development"
> - `2026-12-07`, `chat`

> "ok procede con las recomendaciones"
> - `2026-12-07`, `gate G1`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo" | Build `scripts/design_package_validator.py` as an offline deterministic AI-DoR gate verifying discovery, modeling, FSMs, contracts/UX, slicing, and traceability before downstream development begins. |
| S2 | "agregar tambien el paradicma ampliado de Organic-Driven Development" | Enforce Expanded ODD invariants (work-class proportionality, verbatim intent chain, lossless blocking open questions, domain ownership `write_owner`, `EXP->OBS` `code_discarded` check, and `closure_targets` completeness). |
| S3 | "ok procede con las recomendaciones" | Enforce all 19 error codes in `conformance/README.md`, emit `aidor-report.schema.json` reports with `package_sha256` and `profile_sha256`, pass `valid/coni-minimal-design-package.json` and all 5 `invalid/*.json` fixtures cleanly, and test all 19 error codes in `tests/test_design_package_validator.py`. |

## 1. Scope

**Files written by the owner:** `scripts/design_package_validator.py`, `tests/test_design_package_validator.py`.
**Written by someone else:** `none`.
**Out of scope:** `standards/**`, `planning/**`, `context/**`, `skills/**`, `agents/**`, `ecosystems/**`, `scripts/validate_repo.py`, `scripts/design_package_compiler.py`, any other repository file, and any git write.

## 2. Content

- Read `standards/upstream-agentic-standard/conformance/README.md`, `standards/upstream-agentic-standard/spec/spec-up-01-proportional-discovery-brownfield.md`..`spec-up-06-profiles-compilation-conformance.md`, all schemas under `standards/upstream-agentic-standard/conformance/schemas/`, `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`, and all fixtures under `standards/upstream-agentic-standard/conformance/tests/`.
- Adhere strictly to repository Script Contract `C1`-`C8`: Python 3.8+ standard library only (zero third-party packages, zero network/LLM calls), `--help` and `--json` support, pure ASCII stdout/stderr (`C4`), English-only prose/identifiers (`C7`/`C8`), zero linter warnings on `scripts/script_contract_linter.py --strict`.
- Implement `scripts/design_package_validator.py`:
  - CLI options: positional `package_path`, `--profile <profile.json>`, `--strict`, `--json`, `--help`.
  - Compute SHA-256 digests (`package_sha256` and `profile_sha256` when `--profile` is supplied, else `None`) and emit valid `aidor-report.schema.json` output (`passed`, `package_id`, `package_sha256`, `work_class`, `profile`, `profile_sha256`, `checks_run`, `errors`, `warnings`) where each error/warning has `{code, location, message}`.
  - Enforce all 19 normative error codes defined in `conformance/README.md` (`SCHEMA_INVALID`, `INTENT_CHAIN_BROKEN`, `BLOCKING_OPEN_QUESTION`, `UNCONFIRMED_BUSINESS_FLOW`, `PBI_TECH_LEAK`, `DOMAIN_WRITE_OWNER_COLLISION`, `FSM_UNREACHABLE_STATE`, `FSM_DEAD_END`, `FSM_TRANSITION_INCOMPLETE`, `FSM_CASCADE_INVALID`, `FSM_PROHIBITED_UNTESTED`, `UX_AGGREGATED_MUTATION_FORBIDDEN`, `UX_DESIGN_SYSTEM_GAP_UNGATED`, `ORPHAN_REFERENCE`, `CROSS_REF_CONTRADICTION`, `TRACEABILITY_GAP`, `SLICE_CYCLE`, `SPIKE_NOT_DISCARDED`, `PROFILE_VIOLATION`).
  - Include the `SCHEMA_INVALID` rules for `destructive_backfill_required` (requires linked `ADR-*` and `work_class` in `["L", "IRREVERSIBLE"]`), missing `closure_targets[]` rows for any `REQ-*`/`BR-*`/`INV-*`, and `home_type == "none"` justification guard (`pointer` length < 12 or bare `"none"`/`"n/a"`/`"see notes"`), and accept `FSM_CASCADE_INVALID` targets against either `state_machines[]` transition events or declared `contracts_and_ui.event_contracts[].name`.
  - Cleanly isolate fixture defects in `--strict` mode so every shipped `invalid/*.json` fixture emits `set(actual_codes) == set(expected_errors)` with zero unintended `SCHEMA_INVALID` or `TRACEABILITY_GAP` noise.
- Implement `tests/test_design_package_validator.py`:
  - Offline stdlib `unittest` suite testing `valid/coni-minimal-design-package.json` exits `0` in `--strict` with `--profile` (`package_sha256` and `profile_sha256` are 64-hex strings), all 5 `invalid/*.json` fixtures exit `1` with exact `set(actual_codes) == set(expected_errors)`, plus synthetic unit tests exercising all remaining normative error codes not triggered by the 5 shipped invalid fixtures, `--help`, and `--json` mode.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S3` | Unit tests pass covering valid fixture, all 5 invalid fixtures (`set == expected_errors`), and all 19 error codes | `py -m unittest tests.test_design_package_validator` exits `0` |
| A2 | `S1`, `S2` | `coni-minimal-design-package.json` validates cleanly under `enterprise-erp.json` in `--strict --json` mode | `py scripts/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --strict --json` exits `0` |
| A3 | `guard` | Strict Script Contract linter passes with 0 errors and 0 warnings | `py scripts/script_contract_linter.py scripts/design_package_validator.py tests/test_design_package_validator.py --strict` exits `0` |

**Acceptance command:**

```bash
py -m unittest tests.test_design_package_validator; if ($LASTEXITCODE -eq 0) { py scripts/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --strict --json }; if ($LASTEXITCODE -eq 0) { py scripts/script_contract_linter.py scripts/design_package_validator.py tests/test_design_package_validator.py --strict }
```

## 4. Rollback

Remove `scripts/design_package_validator.py` and `tests/test_design_package_validator.py` (`HUB-TLG-911` creates new files only).

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Validator emits spurious `SCHEMA_INVALID` or `TRACEABILITY_GAP` on `invalid/*.json` fixtures | MEDIUM | Cross-check fixture structures carefully before finishing and assert exact `set(codes) == set(expected_errors)` in `test_design_package_validator.py` | `cs-tooling-engineer` |
| R2 | Script contract `C7`/`C8` flags domain strings or test fixture strings | LOW | Keep all identifiers and strings pure ASCII English in both scripts and run `script_contract_linter.py --strict` | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `scripts/design_package_validator.py` | Offline deterministic AI-DoR Design Package validator CLI (`--profile`, `--strict`, `--json`, `--help`) |
| S2 | `scripts/design_package_validator.py`, `standards/upstream-agentic-standard/conformance/README.md` | Expanded ODD checks (`work_class` proportionality, intent chain, blocking open questions, `write_owner`, `code_discarded`, `closure_targets`) |
| S3 | `tests/test_design_package_validator.py`, `planning/upstream-ai-standard/audits/HUB-TLG-911-obs.json` | 20/20 unit tests covering all 19 error codes and SHA-256 `aidor-report` observation |

- Result: PASS (closed, awaiting W1 Final Gate)
- Dispatches: 1/3 (`c69395fc-30c5-4515-9e97-ff4f9e9ceca5`)
- Checks: `handoff_envelope_validator.py` PASS (0 findings); git snapshot unchanged (`HEAD`, refs, hooks, config); `py -m unittest tests.test_design_package_validator` PASS (20 tests); `py scripts/design_package_validator.py ... --profile enterprise-erp.json --strict --json` PASS (`planning/upstream-ai-standard/audits/HUB-TLG-911-obs.json`); `py scripts/script_contract_linter.py ... --strict` PASS (0 errors, 0 warnings); SHA-256 verified (`6067dfdb...` & `a1f9315a...`)
- Audit: `HUB-SEC-912` `PASS_WITH_RISKS` (`audits/HUB-SEC-912-verdict.md`; 0 CRITICAL/HIGH; LOW items `SEC912-02`..`04` queued for Wave 2)
- Close reason: Implementation complete, parent-verified, and audited (`HUB-SEC-912`); awaiting Wave 1 Final Gate
