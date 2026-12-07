# HUB-CTX-922 - Ownership Handoff, CLAUDE.md Counts, Agent Compiler & Docs Generation

| Field | Value |
|---|---|
| Work item | `HUB-CTX-922` (`context/`, `CLAUDE.md`, compiled `.claude/` / `.agents/`, generated `docs/` / `mkdocs.yml`) |
| Engagement / wave | `upstream-ai-standard` / `W2` |
| Single owner | `cs-agentic-system-architect` |
| Work class | `M` (gated ownership handoff + status counts + deterministic generators) |
| Delegation reason | lane ownership (`context/**`, `CLAUDE.md`, and running deterministic compilers belong to `cs-agentic-system-architect`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w2.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `context/agent-lanes.md`, `CLAUDE.md` (plus deterministic generation of `.claude/**`, `.agents/**`, `docs/**`, `mkdocs.yml`) |
| Depends on | `HUB-TLG-922` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | Orchestrator lane execution; `max_iterations` 3 |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "(Recommended) Crear un especialista nuevo en el Hub (ej. cs-domain-designer o cs-solution-architect, área DSN) dueño de modelado de dominio, FSM, contratos y brownfield-recon, manteniendo a cs-project-planner en WBS/CPM/premortem/tickets y a cs-agent-designer en agentes/workflows/skills de arquitectura agentica"
> - `2026-12-07`, `grill-me Q1`

> "aprovado y comits hechos"
> - `2026-12-07`, `gate G1`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "dueño de modelado de dominio, FSM, contratos y brownfield-recon" | Transfer `context/agent-lanes.md` section 4 ownership of `brownfield-recon`, `domain-modeling-blueprint`, `state-machine-spec`, `contract-first-design`, and `exploratory-spike-protocol` from `cs-agent-designer` to `cs-solution-designer`. |
| S2 | "Crear un especialista nuevo en el Hub" | Update `CLAUDE.md` status summary (`41 skills, 6 hardened agents` -> `46 skills, 7 hardened agents`) and recompile `.claude/**` and `.agents/**` via `py scripts/agent_compiler.py`. |
| S3 | "aprovado y comits hechos" | Regenerate `docs/**` and `mkdocs.yml` via `py scripts/generate-docs.py --json`, then pass `agent_compiler.py --check`, `validate_repo.py`, `unittest discover -s tests`, and `script_contract_linter.py --strict`. |

## 1. Scope

**Files written by the owner:** `context/agent-lanes.md`, `CLAUDE.md`, `.claude/**`, `.agents/**` *(via `agent_compiler.py`)*, `docs/**`, `mkdocs.yml` *(via `generate-docs.py`)*.
**Written by someone else:** `none`.
**Out of scope:** `agents/**`, `skills/**`, `scripts/**`, `tests/**`, `ecosystems/**`, and any git write.

## 2. Content

- Update `context/agent-lanes.md` section 4 (`Skill ownership`): transfer the 5 Pre-Dev skills (`brownfield-recon`, `domain-modeling-blueprint`, `state-machine-spec`, `contract-first-design`, `exploratory-spike-protocol`) from `cs-agent-designer` to `cs-solution-designer` (`Also loaded by: cs-agentic-system-architect`) and update Change Log `1.3.0` description to note `HUB-CTX-922` ownership handoff.
- Update `CLAUDE.md` status line (`41 skills, 6 hardened agents` -> `46 skills, 7 hardened agents`).
- Run `py scripts/agent_compiler.py` (then `py scripts/agent_compiler.py --check`) and `py scripts/generate-docs.py --json` BEFORE verification (`context/spawn-contract.md` section 7 checking order).
- Verify `py scripts/validate_repo.py` (`--json` stored at `planning/upstream-ai-standard/audits/HUB-TLG-922-obs.json`), `py -m unittest discover -s tests`, and `py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ skills/*/scripts/ --strict`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1`, `S2` | `agent_compiler.py --check` exits `0` (`0` drift across 7 agents and compiled skills) | `py scripts/agent_compiler.py --check` exits `0` |
| A2 | `S2`, `S3` | `py scripts/validate_repo.py` exits `0` (`OVERALL PASS`, incl. `REGISTRATION` and `UPSTREAM STANDARD`) | `py scripts/validate_repo.py --json` exits `0` |
| A3 | `S3`, `guard` | Full `unittest` suite and strict linter pass (`0` errors, `0` warnings on all W1/W2 Python files) | `py -m unittest discover -s tests` exits `0` |

| Observation | Value |
|---|---|
| Observation | `exempt: context` (verification runs saved at `planning/upstream-ai-standard/audits/HUB-TLG-922-obs.json`; audited under `HUB-SEC-921`) |

**Acceptance command:**

```bash
py scripts/agent_compiler.py --check && py scripts/validate_repo.py && py -m unittest discover -s tests
```

## 4. Rollback

Restore `context/agent-lanes.md` and `CLAUDE.md` from `planning/upstream-ai-standard/baseline-w2/`, and re-run `py scripts/agent_compiler.py` and `py scripts/generate-docs.py`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | `generate-docs.py` or `agent_compiler.py` fails on newly added skill README-less layouts | MEDIUM | Run both generators cleanly and inspect exit code + `agent_compiler.py --check` before verification | `cs-agentic-system-architect` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |
| r2 | `2026-12-07` | Remediate `SEC921-04` / `SEC921-05a` (`CLAUDE.md:17,32` 41->46) and recompile `.claude/**` / `.agents/**` & `docs/**` after `HUB-DSN-921` |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `context/agent-lanes.md` | Section 4 Skill ownership transferred for all 5 Pre-Dev skills (`brownfield-recon`, `domain-modeling-blueprint`, `state-machine-spec`, `contract-first-design`, `exploratory-spike-protocol`) from `cs-agent-designer` to `cs-solution-designer` (`Also loaded by: cs-agentic-system-architect`); Change Log `1.3.0` updated |
| S2 | `CLAUDE.md`, `.claude/**`, `.agents/**`, `planning/hub-orchestration/compile-report.json` | Status and scope counts updated (`46` skills on lines `17, 32, 258`; `7 hardened agents`); `agent_compiler.py` compiled all 7 canonical `cs-*.md` agents incl. `HUB-DSN-921` skill updates (`0` errors, `0` drift on `--check`) |
| S3 | `docs/**`, `mkdocs.yml`, `planning/upstream-ai-standard/audits/HUB-TLG-922-obs.json` | `generate-docs.py --json` (`46` skills, `7` agents, `59` total pages); `validate_repo.py` `OVERALL PASS`; `unittest discover -s tests` `972` tests `OK`; `script_contract_linter.py --strict` `0` errors across `123` files |

- Result: PASS (`HUB-CTX-922` verified; pending `HUB-SEC-921` audit)
- Dispatches: 0 (orchestrator lane)
- Checks: `py scripts/agent_compiler.py --agent ... --target all --report planning/hub-orchestration/compile-report.json` & `--check` PASS (`7` agents, `0` errors, `0` drift); `py scripts/generate-docs.py --json` PASS (`59` pages); `py scripts/validate_repo.py` PASS (`OVERALL PASS`, incl. `registration` & `upstream standard`, JSON saved at `planning/upstream-ai-standard/audits/HUB-TLG-922-obs.json`); `py -m unittest discover -s tests` PASS (`Ran 972 tests in 105.689s OK`); `py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ skills/*/scripts/ --strict` PASS (`Files: 123, Errors: 0`, `0` warnings on W1/W2 files)
- Audit: `PASS_WITH_RISKS` (`HUB-SEC-921` Cycle 2 `planning/upstream-ai-standard/audits/HUB-SEC-921-c2-verdict.md`: `SEC921-05a` & all 7 `validate_repo.py` gates `CONFIRMED-FIXED`, `0` `D-CLOSE-1` gaps)
- Close reason: Ownership transfer, compiler/docs regeneration, and full repository validation completed cleanly; queued for `HUB-SEC-921` final W2 audit
