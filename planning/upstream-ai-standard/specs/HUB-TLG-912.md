# HUB-TLG-912 - Deterministic Design Package Compiler and Round-Trip Check Tests

| Field | Value |
|---|---|
| Work item | `HUB-TLG-912` (`scripts/`, `tests/` lane) |
| Engagement / wave | `upstream-ai-standard` / `W1` |
| Single owner | `cs-tooling-engineer` |
| Work class | `L` (deterministic compiler generating Business/Technical reviews, ADO briefs, slices, and anti-edit `--check` oracle) |
| Delegation reason | lane ownership (`scripts/` and `tests/` belong to `cs-tooling-engineer`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w1.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `none` (`scripts/design_package_compiler.py` and `tests/test_design_package_compiler.py` are new files in `cs-tooling-engineer` lane) |
| Depends on | `HUB-TLG-911` |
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
| S1 | "para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo" | Build `scripts/design_package_compiler.py` to deterministically compile canonical Design Package JSON into Gate 1 Business review, Gate 2 Technical Mermaid review, implementation plan, ADR drafts, and `A#` slice checklists. |
| S2 | "complementar los ecosistemas para planificar, diseñar y modelar" | Support `--adapter <generic|consede-erp>` while never generating `agentic/specs/`, keeping ADO PBI briefs clean of technical implementation tokens, and preserving the verbatim intent chain in compiled views. |
| S3 | "ok procede con las recomendaciones" | Enforce `--check` anti-manual-edit drift detection via `compile-manifest.json`, adhere to Script Contract `C1`-`C8`, and test all behaviors in `tests/test_design_package_compiler.py`. |

## 1. Scope

**Files written by the owner:** `scripts/design_package_compiler.py`, `tests/test_design_package_compiler.py`.
**Written by someone else:** `none`.
**Out of scope:** `standards/**`, `planning/**`, `context/**`, `skills/**`, `agents/**`, `ecosystems/**`, `scripts/validate_repo.py`, `scripts/design_package_validator.py`, any other repository file, and any git write.

## 2. Content

- Read `standards/upstream-agentic-standard/spec/spec-up-05-slicing-handoff-aidor.md`, `standards/upstream-agentic-standard/spec/spec-up-06-profiles-compilation-conformance.md`, `standards/upstream-agentic-standard/conformance/README.md`, `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`, `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json`, and `scripts/design_package_validator.py`.
- Adhere strictly to repository Script Contract `C1`-`C8`: Python 3.8+ standard library only (zero third-party deps, zero network/LLM calls), `--help` and `--json`, pure ASCII stdout/stderr (`C4`), English-only prose/identifiers (`C7`/`C8`), zero errors and zero warnings on `scripts/script_contract_linter.py --strict`.
- Implement `scripts/design_package_compiler.py`:
  - CLI options: positional `package_path`, `--out <output_dir>` (required for compile/`--check` unless `--help`), `--adapter <generic|consede-erp>` (default `generic`), `--profile <profile.json>`, `--check`, `--json`, `--help`.
  - Refuses to compile (exits non-zero) if AI-DoR validation (via `scripts/design_package_validator.py`) fails for the package + optional profile, returning deterministic JSON diagnostics under `--json`.
  - Deterministically compiles canonical JSON into `--out <dir>`:
    - `business-review.md` (Gate 1 Business view: verbatim request quotes, requirements traceability, business flows/rules, PBI drafts clean of forbidden technical patterns, hot spots/decisions)
    - `technical-review.md` (Gate 2 Technical view: Mermaid `stateDiagram-v2` per FSM, Mermaid `erDiagram` for entities and relationships, permissions/ownership matrix, API/event/UI contracts summary, closure targets)
    - `implementation-plan.md` (ordered slice plan obeying dependency DAG, slice IDs, owning domain, ACs and negative transition ACs)
    - `ado-briefs/` (clean PBI and Task briefs separated cleanly per `PBI-*` / slice)
    - `adr-drafts/` (one Markdown draft per `ADR-*` or explicit index if none)
    - `slice-acceptance-checklist.md` (`A#` acceptance checklist per slice linking `REQ-*`/`BR-*`/`INV-*` and `AC-*`)
    - `compile-manifest.json` (package SHA-256, profile SHA-256 or null, adapter name, sorted file manifest mapping relative path -> SHA-256)
  - Every generated Markdown file MUST carry a `DO NOT HAND-EDIT` header banner.
  - Compiler MUST NEVER create or write `agentic/specs/` anywhere inside `--out` or outside `--out`.
  - `--check` re-computes the expected deterministic file set/bytes in memory and compares against `--out`, exiting `0` only on byte-for-byte match and exiting `1` with clear mismatch details if any file was hand-edited, deleted, or drifted.
- Implement `tests/test_design_package_compiler.py`:
  - Offline stdlib `unittest` suite using `tempfile.TemporaryDirectory()` covering: compiling `coni-minimal-design-package.json` with `--adapter consede-erp` and `--adapter generic`, verifying all expected outputs (`business-review.md`, `technical-review.md` with `stateDiagram-v2` and `erDiagram`, `implementation-plan.md`, `ado-briefs/`, `adr-drafts/`, `slice-acceptance-checklist.md`, `compile-manifest.json`), verifying `DO NOT HAND-EDIT` banners, asserting `agentic/specs/` is never created, deterministic identical bytes across two consecutive runs, `--check` exits `0` on unmodified output, `--check` exits `1` after tampering a compiled Markdown file or `compile-manifest.json`, refusal on invalid fixture (`blocking-open-question.json`), `--help`, and `--json`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1`, `S3` | Compiler unit tests pass covering deterministic compilation, Mermaid views, `DO NOT HAND-EDIT`, `--check` tamper detection, and no `agentic/specs/` emission | `py -m unittest tests.test_design_package_compiler` exits `0` |
| A2 | `S2`, `S3` | Compiling `coni-minimal-design-package.json` under `--adapter consede-erp` into a temp directory and running `--check` exits `0` | Python temp-dir compile + `--check` smoke command exits `0` |
| A3 | `guard` | Strict Script Contract linter passes with 0 errors and 0 warnings | `py scripts/script_contract_linter.py scripts/design_package_compiler.py tests/test_design_package_compiler.py --strict` exits `0` |

**Acceptance command:**

```bash
py -m unittest tests.test_design_package_compiler; if ($LASTEXITCODE -eq 0) { py -c "import subprocess, tempfile; d=tempfile.mkdtemp(); pkg='standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json'; prof='standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json'; r1=subprocess.run(['py','scripts/design_package_compiler.py',pkg,'--out',d,'--adapter','consede-erp','--profile',prof,'--json'], check=True); r2=subprocess.run(['py','scripts/design_package_compiler.py',pkg,'--out',d,'--adapter','consede-erp','--profile',prof,'--check','--json'], check=True)" }; if ($LASTEXITCODE -eq 0) { py scripts/script_contract_linter.py scripts/design_package_compiler.py tests/test_design_package_compiler.py --strict }
```

## 4. Rollback

Remove `scripts/design_package_compiler.py` and `tests/test_design_package_compiler.py` (`HUB-TLG-912` creates new files only).

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Nondeterminism in dict iteration or timestamps breaks `--check` | MEDIUM | Sort all keys/collections canonically and omit wall-clock timestamps from compiled output and `compile-manifest.json` | `cs-tooling-engineer` |
| R2 | Windows CRLF vs LF mismatch breaks byte comparison in `--check` | LOW | Write and read compiled files explicitly with `newline="\n"` and UTF-8 bytes | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `scripts/design_package_compiler.py` | Deterministic compiler generating `business-review.md`, `technical-review.md` (Mermaid), `implementation-plan.md`, `adr-drafts/`, `slice-acceptance-checklist.md` |
| S2 | `scripts/design_package_compiler.py`, `planning/upstream-ai-standard/audits/HUB-TLG-912-obs.json` | `--adapter <generic|consede-erp>` clean PBI briefs, verbatim intent chain, and `AGENT-SPEC-BOUNDARY` (never emits `agentic/specs/`) |
| S3 | `tests/test_design_package_compiler.py`, `scripts/design_package_compiler.py` | `--check` anti-manual-edit `compile-manifest.json` gate, Script Contract `C1`-`C8`, and 8/8 determinism/tamper unit tests |

- Result: PASS (closed, awaiting W1 Final Gate)
- Dispatches: 1/3 (`b1b7fae3-7279-4450-8d14-074c0a03e1cf`)
- Checks: `handoff_envelope_validator.py` PASS (0 findings); git snapshot unchanged (`HEAD`, refs, hooks, config); `py -m unittest tests.test_design_package_compiler` PASS (8 tests); smoke compile `--adapter consede-erp` + `--check --json` PASS (`planning/upstream-ai-standard/audits/HUB-TLG-912-obs.json`); `py scripts/script_contract_linter.py ... --strict` PASS (0 errors, 0 warnings); SHA-256 verified (`e6b48a59...` & `7a9c771f...`)
- Audit: `HUB-SEC-912` `PASS_WITH_RISKS` (`audits/HUB-SEC-912-verdict.md`; 0 CRITICAL/HIGH; LOW item `SEC912-02` queued for Wave 2)
- Close reason: Implementation complete, parent-verified, and audited (`HUB-SEC-912`); awaiting Wave 1 Final Gate
