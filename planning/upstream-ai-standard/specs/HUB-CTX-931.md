# HUB-CTX-931 - Agent Compilation, Docs Generation & Full Repository Validation

| Field | Value |
|---|---|
| Work item | `HUB-CTX-931` (`.claude/**`, `.agents/**`, `planning/hub-orchestration/compile-report.json`, `docs/**`) |
| Engagement / wave | `upstream-ai-standard` / `W3` |
| Single owner | `cs-agentic-system-architect` |
| Work class | `M` (deterministic compilation, docs generation & full repo verification) |
| Delegation reason | lane ownership (running deterministic compilers/generators belongs to `cs-agentic-system-architect`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w3.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `.claude/**`, `.agents/**`, `docs/**` (generated deterministically by `agent_compiler.py` & `generate-docs.py`) |
| Depends on | `HUB-TLG-931` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | Orchestrator lane execution; `max_iterations` 3 |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "ok procede"
> - `2026-12-07`, `gate G1 (W3)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo" | Recompile all 7 canonical `cs-*.md` agents cleanly via `scripts/agent_compiler.py` (`--check` 0 drift) and regenerate documentation via `scripts/generate-docs.py --json`. |
| S2 | "ok procede" | Pass full `py scripts/validate_repo.py` (`OVERALL PASS` stored at `planning/upstream-ai-standard/audits/HUB-CTX-931-obs.json`), `script_contract_linter.py --strict`, and full `py -m unittest discover -s tests`. |

## 1. Scope

**Files written by the owner:** `.claude/**`, `.agents/**`, `planning/hub-orchestration/compile-report.json` *(via `agent_compiler.py`)*, `docs/**`, `mkdocs.yml` *(via `generate-docs.py`)*.
**Written by someone else:** `none`.
**Out of scope:** `agents/**`, `skills/**`, `scripts/**`, `tests/**`, `standards/**`, `workflows/**`, `context/**`, `ecosystems/**`, and any git write.

## 2. Content

- Run generators BEFORE verification:
  - `py scripts/agent_compiler.py --agent ... --target all --report planning/hub-orchestration/compile-report.json` and `--check` (exit `0`, 0 drift across 7 agents).
  - `py scripts/generate-docs.py --json` (exit `0`).
- Verify full repository suite:
  - `py scripts/validate_repo.py` and save clean UTF-8 `--json` output to `planning/upstream-ai-standard/audits/HUB-CTX-931-obs.json` (`OVERALL (incl. script contract): PASS`).
  - `py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ skills/*/scripts/ --strict` (exit `0`, 0 errors).
  - `py -m unittest discover -s tests` (exit `0`).

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `agent_compiler.py --check` exits `0` (`0` drift across 7 agents) and `generate-docs.py --json` exits `0` | Compiler `--check` & docs exit `0` |
| A2 | `S2` | `py scripts/validate_repo.py` exits `0` (`OVERALL PASS`, JSON saved in `audits/HUB-CTX-931-obs.json`) and strict linter has `0` errors | `validate_repo.py` exits `0` |
| A3 | `guard` | Full `py -m unittest discover -s tests` passes 100% | `unittest` exits `0` |

| Observation | Value |
|---|---|
| Observation | `exempt: context` (verification output stored in `planning/upstream-ai-standard/audits/HUB-CTX-931-obs.json`; audited under `HUB-SEC-931`) |

**Acceptance command:**

```bash
py scripts/validate_repo.py && py -m unittest discover -s tests
```

## 4. Rollback

Re-run `py scripts/agent_compiler.py` and `py scripts/generate-docs.py` against `baseline-w3/`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | `generate-docs.py` counts new `workflows/idea-to-design-package.md` page and updates nav | LOW | Verify `generate-docs.py --json` exits `0` and check `git status` for expected `docs/` updates | `cs-agentic-system-architect` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `.claude/**`, `.agents/**`, `planning/hub-orchestration/compile-report.json`, `docs/**` | Recompiled all `7` canonical `cs-*.md` agents (`0` errors, `0` drift on `--check`); regenerated `59` doc pages via `generate-docs.py --json` (`46` skills, `7` agents, `6` commands) |
| S2 | `planning/upstream-ai-standard/audits/HUB-CTX-931-obs.json` | `validate_repo.py` `OVERALL (incl. script contract): PASS` across all `7` gates; `script_contract_linter.py --strict` `123` files `0` errors; `py -m unittest discover -s tests` `Ran 980 tests in 114.180s OK` |

- Result: PASS (`HUB-CTX-931` verified; pending `HUB-SEC-931` audit)
- Dispatches: 0/3 (orchestrator lane)
- Checks: `agent_compiler.py` & `--check` PASS (`7` agents, `0` errors, `0` drift); `generate-docs.py --json` PASS (`59` pages); `py scripts/validate_repo.py` PASS (`OVERALL PASS`, saved to `planning/upstream-ai-standard/audits/HUB-CTX-931-obs.json`); `script_contract_linter.py --strict` PASS (`123` files, `0` errors); `py -m unittest discover -s tests` PASS (`980` tests OK)
- Audit: `planning/upstream-ai-standard/audits/HUB-SEC-931-verdict.md` (`VERDICT: PASS`, `7/7` repo gates verified via `HUB-CTX-931-obs.json`, `D-CLOSE-1` verified)
- Close reason: Compilation, doc regeneration, and full repository validation completed cleanly; queued for `HUB-SEC-931` audit
