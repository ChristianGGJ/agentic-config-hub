# HUB-TLG-931 - Scaffolder Modes, Design Package Compiler Symlink/Spec Boundary (SEC921-02) & Tests

| Field | Value |
|---|---|
| Work item | `HUB-TLG-931` (`skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`, `scripts/design_package_compiler.py`, `tests/test_ecosystem_scaffolder.py`, `tests/test_design_package_compiler.py`) |
| Engagement / wave | `upstream-ai-standard` / `W3` |
| Single owner | `cs-tooling-engineer` |
| Work class | `L` (stdlib tooling feature + Wave 2 SEC921-02 security fix + tests + real scratch observation) |
| Delegation reason | lane ownership (`scripts/`, `tests/`, and `skills/*/scripts/` belong to `cs-tooling-engineer`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w3.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-AGT-932` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls, `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "(Recommended) 4 olas ordenadas (respetando B1-B2): ... Ola 3 Workflows Pre-Dev del Hub + plantilla de ecosistema Studio independiente + actualización del ecosystem-standard"
> - `2026-12-07`, `grill-me Q8`

> "ok procede"
> - `2026-12-07`, `gate G1 (W3)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "plantilla de ecosistema Studio independiente" | Extend `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py` with `--mode {standard,pre-dev-studio,pre-dev-pack}` (default `standard` 100% backwards-compatible) rendering the 5 new Pre-Dev templates from `assets/`, respecting `--pillars`, `--dry-run`, `--force`, and `--json`, and capture a real OS-temp scratch scaffold observation (`loop_auditor >= 90` + `hitl_gate_validator` PASS) in `planning/upstream-ai-standard/audits/HUB-TLG-931-obs.json`. |
| S2 | "tener una excelente y solida base antes de proseder con el desarrollo" | Remediate Wave 2 deferred LOW finding `SEC921-02` in `scripts/design_package_compiler.py` (`os.path.realpath` symlink/junction rejection inside `out_dir` in `write_compiled_outputs` & `check_compiled_outputs`, plus blocking `--out` targeting `planning/<engagement>/specs` alongside `agentic/specs`), add comprehensive tests in `tests/test_ecosystem_scaffolder.py` & `tests/test_design_package_compiler.py`, and keep `script_contract_linter.py --strict` at `0` errors / `0` warnings. |

## 1. Scope

**Files written by the owner:** `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`, `scripts/design_package_compiler.py`, `tests/test_ecosystem_scaffolder.py`, `tests/test_design_package_compiler.py`.
**Written by someone else:** `none`.
**Out of scope:** `skills/agentic-system-architect/assets/**`, `skills/agentic-system-architect/SKILL.md`, `scripts/design_package_validator.py`, `scripts/validate_repo.py`, `workflows/**`, `agents/**`, `context/**`, `standards/**`, `.claude/**`, `.agents/**`, `ecosystems/**`, and any git write.

## 2. Content

- Read `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`, the 5 new `skills/agentic-system-architect/assets/predev-*.md` templates, `scripts/design_package_compiler.py` (`SEC921-02`), `tests/test_ecosystem_scaffolder.py`, and `tests/test_design_package_compiler.py`.
- Update `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`:
  - Add `--mode` CLI flag with `choices=("standard", "pre-dev-studio", "pre-dev-pack")` and `default="standard"`.
  - Keep `"standard"` 100% backwards-compatible (12 default files; all existing `tests/test_ecosystem_scaffolder.py` assertions unchanged; `--json` continues to emit `created`, `root`, `dry_run` and adds `mode`).
  - For `pre-dev-studio`: emit the 12 base files plus `context/predev-charter.md` (`predev-charter-template.md`), `agents/solution-designer.md` (`predev-solution-designer-template.md`), `workflows/idea-to-design-package.md` (`predev-workflow-template.md`), and `design/README.md` (`predev-design-readme-template.md`).
  - For `pre-dev-pack`: emit the 12 base files plus `context/predev-charter.md` (`predev-charter-template.md`), `agents/business-analyst-agent.md` (`predev-business-analyst-template.md`), `workflows/pre-us-design-loop.md` (`predev-workflow-template.md`), and `design/README.md` (`predev-design-readme-template.md`).
  - Respect `--pillars` cleanly: `design/README.md` (and `context/`/`agents/`/`workflows/` Pre-Dev files) respect pillar filtering (include `design/README.md` when `--pillars` is omitted or explicitly requested, or keep `design/README.md` emitted cleanly when all pillars / `design` / full studio or pack is scaffolded; ensure `--pillars agents` test on `standard` remains exact). Document `--mode` in docstring/help, stay pure stdlib + pure ASCII, `0` linter errors/warnings.
- Update `scripts/design_package_compiler.py` (`SEC921-02`):
  - Resolve `out_dir` and candidate output paths with `os.path.realpath` alongside `os.path.commonpath` inside `_validate_rel_output_path`, `write_compiled_outputs`, and `check_compiled_outputs`, explicitly rejecting any pre-existing symlink or Windows junction inside `out_dir` (checking ancestor segments between `out_dir` and target using `os.path.islink` / `realpath` mismatch relative to resolved `out_dir` root so normal OS temp symlinks *above* `out_dir` never break tests!).
  - Extend `_targets_agentic_specs` (or companion guard in `main()`) to reject explicit `--out` targeting `planning/<engagement>/specs` (segment sequence `planning`, `<any>`, `specs`) alongside `agentic/specs` with exit `2`.
- Update `tests/test_ecosystem_scaffolder.py` & `tests/test_design_package_compiler.py`:
  - Add unit tests for `pre-dev-studio` and `pre-dev-pack` (`--dry-run --json`, real temp scaffold files, `--force` preservation, pure ASCII, zero `../../` back-refs, `loop_auditor >= 90` on generated Pre-Dev agents, `hitl_gate_validator` `PASS` on generated Pre-Dev workflows, `--mode` invalid exits `1`).
  - Add unit tests for `SEC921-02` (`--out planning/foo/specs` rejected with exit `2`; symlink/junction inside `out_dir` rejected without writing, while normal OS temp root continues working).
- Run a real observation command against BOTH `pre-dev-studio` and `pre-dev-pack` in an OS temp directory (deleted cleanly after verifying!) proving both generated agents score `>= 90 HARDENED` and both generated workflows pass `hitl_gate_validator --json`, recording the JSON output in `checks_run` (parent saves to `planning/upstream-ai-standard/audits/HUB-TLG-931-obs.json`).

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1`, `S2` | `py -m unittest tests.test_ecosystem_scaffolder tests.test_design_package_compiler` exits `0` covering `--mode` and `SEC921-02` | `unittest` exits `0` |
| A2 | `S1` | Real OS-temp scratch scaffold (`pre-dev-studio` & `pre-dev-pack`) passes `loop_auditor >= 90` and `hitl_gate_validator` `PASS` with temp cleaned | Real observation exits `0` (saved in `audits/HUB-TLG-931-obs.json`) |
| A3 | `guard` | `py scripts/script_contract_linter.py skills/agentic-system-architect/scripts/ecosystem_scaffolder.py scripts/design_package_compiler.py tests/test_ecosystem_scaffolder.py tests/test_design_package_compiler.py --strict` exits `0` with `0` errors and `0` warnings | Strict linter exits `0` |

| Observation | Value |
|---|---|
| Observation | `py skills/agentic-system-architect/scripts/ecosystem_scaffolder.py ... --mode pre-dev-studio` & `--mode pre-dev-pack` in OS temp + `loop_auditor` / `hitl_gate_validator` -> `planning/upstream-ai-standard/audits/HUB-TLG-931-obs.json` |

**Acceptance command:**

```bash
py -m unittest tests.test_ecosystem_scaffolder tests.test_design_package_compiler; if ($LASTEXITCODE -eq 0) { py scripts/script_contract_linter.py skills/agentic-system-architect/scripts/ecosystem_scaffolder.py scripts/design_package_compiler.py tests/test_ecosystem_scaffolder.py tests/test_design_package_compiler.py --strict }
```

## 4. Rollback

Restore all 4 modified files from `planning/upstream-ai-standard/baseline-w3/` (`SHA256SUMS` verified).

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Windows temp dirs sometimes have user-profile symlinks/8.3 paths breaking naive `realpath != abspath` checks | MEDIUM | Anchor comparison at `real_root = os.path.realpath(out_dir)` and verify each relative parent/target resolves inside `real_root` without `islink` inside `out_dir` | `cs-tooling-engineer` |
| R2 | Adding `mode` field breaks strict equality tests on `--json` output | LOW | Only add `"mode"` key alongside existing `created`, `root`, `dry_run` keys and verify all existing tests in `test_ecosystem_scaffolder.py` pass | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`, `planning/upstream-ai-standard/audits/HUB-TLG-931-obs.json` | `--mode {standard,pre-dev-studio,pre-dev-pack}` (`standard` 12 files unchanged; studio/pack emit 16 files validated in OS temp with `100 HARDENED` & `PASS`, `temp_cleaned: true`) |
| S2 | `scripts/design_package_compiler.py`, `tests/test_ecosystem_scaffolder.py`, `tests/test_design_package_compiler.py` | `SEC921-02` (`os.path.realpath`, `_is_symlink_or_junction` NTFS junction/symlink rejection inside `out_dir`, `--out planning/*/specs` rejection); `32/32` tests OK, `0` linter errors/warnings |

- Result: PASS (`HUB-TLG-931` verified; pending `HUB-SEC-931` audit)
- Dispatches: 1/3 (`a9f2b94a-2029-4544-a946-6b9be7e10ad7`)
- Checks: `handoff_envelope_validator.py` verified; git snapshot & `SKILL.md` unchanged; all 4 SHA-256 verified; `py -m unittest tests.test_ecosystem_scaffolder tests.test_design_package_compiler` PASS (`Ran 32 tests in 6.640s OK`); strict linter PASS (`0` errors, `0` warnings); parent-executed live scratch obs PASS (`pre-dev-studio` & `pre-dev-pack`, saved at `planning/upstream-ai-standard/audits/HUB-TLG-931-obs.json`)
- Audit: `planning/upstream-ai-standard/audits/HUB-SEC-931-verdict.md` (`VERDICT: PASS`, `SEC921-02` `CONFIRMED-FIXED`, `D-CLOSE-1` verified; non-blocking LOWs `SEC931-01`, `SEC931-03`)
- Close reason: Scaffolder Pre-Dev modes, `SEC921-02` compiler hardening, tests, and live scratch observation verified cleanly; queued for `HUB-CTX-931` recompile and `HUB-SEC-931` audit
