# HUB-TLG-922 - Security Hardening (SEC912-02..04) and Upstream Repo Gate Extensions

| Field | Value |
|---|---|
| Work item | `HUB-TLG-922` (`scripts/`, `tests/` lane; gated `scripts/validate_repo.py`) |
| Engagement / wave | `upstream-ai-standard` / `W2` |
| Single owner | `cs-tooling-engineer` |
| Work class | `M` (gated control-plane hardening + Wave 1 audit backlog remediation) |
| Delegation reason | lane ownership (`scripts/` and `tests/` belong to `cs-tooling-engineer`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w2.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `scripts/validate_repo.py` (`context/agent-lanes.md` section 3; approved in `manifest-w2.md` at Gate G1) |
| Depends on | `HUB-TLG-921`, `HUB-PLN-921`, `HUB-AGT-922` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `60` tool calls, `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "ok procede con las recomendaciones"
> - `2026-12-07`, `gate G1`

> "aprovado y comits hechos"
> - `2026-12-07`, `gate G1`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo" | Remediate `HUB-SEC-912` defense-in-depth findings `SEC912-02` and `SEC912-03` in `scripts/design_package_validator.py` and `scripts/design_package_compiler.py`. |
| S2 | "ok procede con las recomendaciones" | Enforce `SEC912-04` (`profile_sha256` 64-hex assertion on invalid fixtures inside `scripts/validate_repo.py:check_upstream_standard`, plus `SCRIPT_CONTRACT_EXEMPT` symmetry across W1/W2 unittest modules) and add `predev_bench.py` smoke check inside `check_upstream_standard`. |
| S3 | "aprovado y comits hechos" | Add unit tests for all new guards in `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, and `tests/test_validate_repo_gates.py`, keeping Script Contract `C1`-`C8` at 0 errors and 0 warnings. |

## 1. Scope

**Files written by the owner:** `scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, `scripts/validate_repo.py`, `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_validate_repo_gates.py`.
**Written by someone else:** `none`.
**Out of scope:** `scripts/predev_bench.py`, `tests/test_predev_bench.py`, `context/**`, `standards/**`, `agents/**`, `skills/**`, `.claude/**`, `.agents/**`, `ecosystems/**`, and any git write.

## 2. Content

- Read `scripts/design_package_validator.py`, `scripts/design_package_compiler.py`, `scripts/validate_repo.py`, `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_validate_repo_gates.py`, `planning/upstream-ai-standard/audits/HUB-SEC-912-verdict.md` (`SEC912-02`..`04`), and `scripts/predev_bench.py`.
- Implement `SEC912-02` in `scripts/design_package_validator.py` & `scripts/design_package_compiler.py`:
  - Anchor ID regexes in `scripts/design_package_validator.py` (`RE_*_ID` etc.) with `\Z` instead of `$` so trailing newlines (e.g. `"PBI-1\n"`) are rejected cleanly.
  - Inside `scripts/design_package_compiler.py:write_compiled_outputs`, reject any `rel_path` containing `..`, `\`, leading `/`, or resolving outside `os.path.abspath(out_dir)` via `os.path.commonpath`.
  - Inside `scripts/design_package_compiler.py:main()`, reject an explicit `--out` path targeting `agentic/specs` (any path segment pair or suffix matching `agentic/specs`).
- Implement `SEC912-03` in `scripts/design_package_validator.py`:
  - Inside `validate_profile_rules`, validate field types for all `REQUIRED_PROFILE_KEYS` (and `forbidden_local_route_prefixes` / `pbi_forbidden_patterns` when present) raising `PROFILE_VIOLATION` on type mismatch rather than falling back silently.
  - Restrict the `GlobalCatalog` ADR exemption to non-superseded ADRs (`status != "superseded"`) using word-boundary matching instead of unanchored substrings.
- Implement `SEC912-04` and `predev_bench.py` check in `scripts/validate_repo.py:check_upstream_standard`:
  - Assert a non-null 64-hex `profile_sha256` on invalid-fixture runs inside `check_upstream_standard` just like valid fixtures.
  - Check `scripts/predev_bench.py` exists and succeeds on `planning/upstream-ai-standard --json` (or `--help` inside minimal temp trees, keeping isolated temp-tree tests in `tests/test_validate_repo_gates.py` backwards-compatible if `predev_bench.py` is optional/checked safely, or creating `scripts/predev_bench.py` in negative/positive unit fixtures as appropriate; fail closed on `REPO_ROOT` if `scripts/predev_bench.py` is missing).
- Update unit tests:
  - Add `SCRIPT_CONTRACT_EXEMPT = {"C2": "unittest module, not a CLI tool", "C3": "unittest module, not a CLI tool"}` to `tests/test_design_package_validator.py` and `tests/test_design_package_compiler.py`.
  - Add tests covering `\Z` trailing-newline rejection, profile field type mismatch raising `PROFILE_VIOLATION`, non-superseded `GlobalCatalog` ADR word-boundary check, `write_compiled_outputs` traversal rejection, `--out` targeting `agentic/specs` rejection, and `validate_repo.py` invalid-fixture `profile_sha256` & `predev_bench.py` fail-closed negative cases.
- Important sequencing note: `agents/cs-solution-designer.md` and `skills/blind-spot-audit/` have not yet been recompiled by `HUB-CTX-922` (`scripts/agent_compiler.py`), so `py scripts/validate_repo.py` `REGISTRATION` check is expected to report drift until `HUB-CTX-922` compiles. Verify `check_upstream_standard(Path('.'))`, all 4 unit test modules, and `script_contract_linter.py --strict` directly!

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1`, `S3` | All 4 upstream/gate unit test modules pass covering `SEC912-02`..`04` hardening | `py -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_validate_repo_gates tests.test_predev_bench` exits `0` |
| A2 | `S2` | `validate_repo.check_upstream_standard(Path('.'))` passes (`passed == True`, enforcing invalid-fixture `profile_sha256` and `predev_bench.py`) | Python check calling `check_upstream_standard(Path('.'))` exits `0` |
| A3 | `guard` | Strict Script Contract linter passes on all 6 modified files with 0 errors and 0 warnings | `py scripts/script_contract_linter.py scripts/design_package_validator.py scripts/design_package_compiler.py scripts/validate_repo.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_validate_repo_gates.py --strict` exits `0` |

**Acceptance command:**

```bash
py -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_validate_repo_gates tests.test_predev_bench; if ($LASTEXITCODE -eq 0) { py -c "import importlib.util, pathlib; sp=importlib.util.spec_from_file_location('vr','scripts/validate_repo.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); ok, det = m.check_upstream_standard(pathlib.Path('.')); assert ok, det; print('GATE_OK')" }; if ($LASTEXITCODE -eq 0) { py scripts/script_contract_linter.py scripts/design_package_validator.py scripts/design_package_compiler.py scripts/validate_repo.py tests/test_design_package_validator.py tests/test_design_package_compiler.py tests/test_validate_repo_gates.py --strict }
```

## 4. Rollback

Restore all 6 files from `planning/upstream-ai-standard/baseline-w2/` (`SHA256SUMS` verified).

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Existing tests in `tests/test_validate_repo_gates.py` create minimal temp roots without `scripts/predev_bench.py` | MEDIUM | Update/keep fixture helpers in `test_validate_repo_gates.py` consistent with any new required file in `check_upstream_standard` and run full `test_validate_repo_gates.py` | `cs-tooling-engineer` |
| R2 | `\Z` regex change breaks valid multiline or padded fields | LOW | Verify all 6 conformance fixtures and all existing unit tests remain green | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `scripts/design_package_validator.py`, `scripts/design_package_compiler.py` | `SEC912-02` (`\Z` ID anchoring, `write_compiled_outputs` & `build_compiled_outputs` traversal rejection, `--out` `agentic/specs` block) & `SEC912-03` (`REQUIRED_PROFILE_KEYS` strict type enforcement, non-superseded `GlobalCatalog` ADR word-boundary exemption) |
| S2 | `scripts/validate_repo.py` | `SEC912-04` (64-hex `profile_sha256` assertion on invalid fixtures inside `check_upstream_standard`) + mandatory `scripts/predev_bench.py` gate |
| S3 | `tests/test_design_package_validator.py`, `tests/test_design_package_compiler.py`, `tests/test_validate_repo_gates.py` | Unit tests covering `\Z`, traversal, `agentic/specs` boundary, profile type mismatches, `GlobalCatalog` ADR status/boundary, `profile_sha256` & `predev_bench.py` fail-closed guards; `SCRIPT_CONTRACT_EXEMPT` symmetry; 0 linter errors/warnings |

- Result: PASS (`HUB-TLG-922` verified; pending `HUB-SEC-921` audit)
- Dispatches: 1/3 (`45bb1d65-3b66-472d-a7be-50ae6c18784f`)
- Checks: `handoff_envelope_validator.py` PASS (`0` findings); git snapshot & pre-tracked hashes unchanged outside the 6 granted paths; SHA-256 verified against `HUB-TLG-922-report.md`; `py -m unittest tests.test_design_package_validator tests.test_design_package_compiler tests.test_validate_repo_gates tests.test_predev_bench` PASS (`Ran 69 tests in 15.592s OK`); `check_upstream_standard(Path('.'))` PASS (`Valid: 1, Invalid: 5, Round-trips: 1, predev_bench: passed`); `py scripts/script_contract_linter.py ... --strict` PASS (`0` errors, `0` warnings)
- Audit: `PASS_WITH_RISKS` (`HUB-SEC-921` Cycle 2 `planning/upstream-ai-standard/audits/HUB-SEC-921-c2-verdict.md`: `SEC912-03`, `SEC912-04`, and `SEC921-04` `CONFIRMED-FIXED`; `SEC921-02` `LOW` deferred to W3)
- Close reason: `SEC912-02..04` hardening and upstream gate extensions verified by parent; full repo `validate_repo.py` + `discover -s tests` gated cleanly on `HUB-CTX-922` compile; queued for independent audit under `HUB-SEC-921`
