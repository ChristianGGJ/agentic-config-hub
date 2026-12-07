# HUB-TLG-913 - Upstream Standard Gate Integration into scripts/validate_repo.py

| Field | Value |
|---|---|
| Work item | `HUB-TLG-913` (`scripts/`, `tests/` lane; gated `scripts/validate_repo.py`) |
| Engagement / wave | `upstream-ai-standard` / `W1` |
| Single owner | `cs-tooling-engineer` |
| Work class | `M` (gated control-plane integration with positive and negative gate unit tests) |
| Delegation reason | lane ownership (`scripts/` and `tests/` belong to `cs-tooling-engineer`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w1.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `scripts/validate_repo.py` (`context/agent-lanes.md` section 3; approved in `manifest-w1.md` at Gate G1) |
| Depends on | `HUB-TLG-911`, `HUB-TLG-912` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `60` tool calls, `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "Hay que agregar tambien el paradicma ampliado de Organic-Driven Development"
> - `2026-12-07`, `chat`

> "ok procede con las recomendaciones"
> - `2026-12-07`, `gate G1`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo" | Wire deterministic conformance validation and compiler round-trip checks for `standards/upstream-agentic-standard/` into `scripts/validate_repo.py`. |
| S2 | "tener una excelente y solida base antes de proseder" | Fail closed in `validate_repo.py` whenever any upstream schema, profile, valid fixture, invalid fixture, or compiler `--check` round-trip drifts or fails. |
| S3 | "ok procede con las recomendaciones" | Add positive and negative unit tests for the new gate to `tests/test_validate_repo_gates.py` and keep `validate_repo.py`, `unittest`, and `--strict` linter green. |

## 1. Scope

**Files written by the owner:** `scripts/validate_repo.py`, `tests/test_validate_repo_gates.py`.
**Written by someone else:** `none`.
**Out of scope:** `standards/**`, `planning/**`, `context/**`, `skills/**`, `agents/**`, `ecosystems/**`, `scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, any other repository file, and any git write.

## 2. Content

- Read `scripts/validate_repo.py`, `tests/test_validate_repo_gates.py`, `scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, and `standards/upstream-agentic-standard/conformance/README.md`.
- Preserve all existing checks, flags (`--json`, `--help`), exit codes, and report keys in `scripts/validate_repo.py`.
- Add `check_upstream_standard(repo_root)` to `scripts/validate_repo.py`, returning `(passed, details)`:
  - Fail closed if `standards/upstream-agentic-standard/conformance/`, `conformance/profiles/enterprise-erp.json`, `scripts/design_package_validator.py`, or `scripts/design_package_compiler.py` is missing, or if any expected fixture folder (`valid/`, `invalid/`) has zero `.json` fixtures.
  - Parse all `.json` files under `conformance/schemas/`, `conformance/profiles/`, and `conformance/tests/`.
  - Validate every `.json` under `conformance/tests/valid/` with `design_package_validator.py --profile conformance/profiles/enterprise-erp.json --strict` (must pass with exit `0`).
  - Validate every `.json` under `conformance/tests/invalid/` with `design_package_validator.py --profile conformance/profiles/enterprise-erp.json --strict` (must fail with exit `1` and `set(actual_codes) == set(expected_errors)`).
  - Run a deterministic compiler + `--check` round-trip on every `valid/*.json` fixture in a `tempfile.TemporaryDirectory()` (`--adapter consede-erp --profile conformance/profiles/enterprise-erp.json`, verify `agentic/specs/` is never created, and verify `--check` exits `0`).
  - Wire `check_upstream_standard(repo_root)` into `main(argv=None)` (`overall_passed`, `"upstream_standard"` key in `--json`, and a printed human section in `validate_repo.py` stdout, keeping pure ASCII output per `C4`).
- Extend `tests/test_validate_repo_gates.py`:
  - Add fail-closed negative tests for `check_upstream_standard(repo_root)` (missing conformance tree, malformed JSON fixture, valid fixture failing validation, invalid fixture not matching `expected_errors`, compiler `--check` mismatch) and a positive test running against `REPO_ROOT` (`passed == True`).
- Adhere strictly to Script Contract `C1`-`C8`: stdlib-only Python 3.8+, pure ASCII stdout/stderr, English prose/identifiers, zero errors/warnings on `scripts/script_contract_linter.py scripts/validate_repo.py tests/test_validate_repo_gates.py --strict`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1`, `S2` | Repository quality gate passes with new upstream standard section (`--json` includes `"upstream_standard"`) | `py scripts/validate_repo.py --json` exits `0` |
| A2 | `S3` | Full `unittest` suite including positive and negative upstream gate tests passes | `py -m unittest discover -s tests` exits `0` |
| A3 | `guard` | Strict Script Contract linter passes on both modified files with 0 errors and 0 warnings | `py scripts/script_contract_linter.py scripts/validate_repo.py tests/test_validate_repo_gates.py --strict` exits `0` |

**Acceptance command:**

```bash
py scripts/validate_repo.py; if ($LASTEXITCODE -eq 0) { py scripts/validate_repo.py --json }; if ($LASTEXITCODE -eq 0) { py -m unittest discover -s tests }; if ($LASTEXITCODE -eq 0) { py scripts/script_contract_linter.py scripts/validate_repo.py tests/test_validate_repo_gates.py --strict }
```

## 4. Rollback

Copy `planning/upstream-ai-standard/baseline-w1/scripts__validate_repo.py` back to `scripts/validate_repo.py` and `planning/upstream-ai-standard/baseline-w1/tests__test_validate_repo_gates.py` back to `tests/test_validate_repo_gates.py` (SHA-256 verified against `baseline-w1/SHA256SUMS`).

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Breaking existing `validate_repo.py --json` keys or `test_validate_repo_gates.py` / `test_validate_repo_registration.py` tests | MEDIUM | Preserve all existing report keys untouched, only adding `"upstream_standard"`, and run full `unittest discover -s tests` | `cs-tooling-engineer` |
| R2 | Temporary files or `__pycache__` leaked during `check_upstream_standard` execution | LOW | Use `tempfile.TemporaryDirectory()` for compiler round-trip and avoid mutating fixture dirs | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `scripts/validate_repo.py` | `check_upstream_standard(repo_root)` wired into `main()` and `--json` (`"upstream_standard"`) |
| S2 | `scripts/validate_repo.py`, `planning/upstream-ai-standard/audits/HUB-TLG-913-obs.json` | Fail-closed schema parse, 1 valid + 5 invalid fixture parity, and `consede-erp` compiler `--check` round-trip (`UPSTREAM STANDARD`) |
| S3 | `tests/test_validate_repo_gates.py` | `UpstreamStandardGateTests` positive and fail-closed negative gate tests + full 953-test `unittest` suite |

- Result: PASS (closed, awaiting W1 Final Gate)
- Dispatches: 1/3 (`415bfaf7-18e4-4009-b8a2-be408116e6bd`)
- Checks: `handoff_envelope_validator.py` PASS (0 findings); git snapshot unchanged (`HEAD`, refs, hooks, config); `py scripts/validate_repo.py` PASS (`UPSTREAM STANDARD`: 14 JSON, 1 valid, 5 invalid, 1 round-trip); `py scripts/validate_repo.py --json` PASS (`planning/upstream-ai-standard/audits/HUB-TLG-913-obs.json`); `py -m unittest discover -s tests` PASS (953 tests OK); `py scripts/script_contract_linter.py ... --strict` PASS (0 errors, 0 warnings); SHA-256 verified (`70231ce4...` & `e98cdefe...`)
- Audit: `HUB-SEC-912` `PASS_WITH_RISKS` (`audits/HUB-SEC-912-verdict.md`; 0 CRITICAL/HIGH; LOW item `SEC912-04` noted for Wave 2)
- Close reason: Implementation complete, parent-verified, and audited (`HUB-SEC-912`); awaiting Wave 1 Final Gate
