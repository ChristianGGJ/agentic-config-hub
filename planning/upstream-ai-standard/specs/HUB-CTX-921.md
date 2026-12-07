# HUB-CTX-921 - Bootstrap context/agent-lanes.md for cs-solution-designer and W2 Pre-Dev Skills

| Field | Value |
|---|---|
| Work item | `HUB-CTX-921` (`context/` gated lane) |
| Engagement / wave | `upstream-ai-standard` / `W2` |
| Single owner | `cs-agentic-system-architect` |
| Work class | `L` (orchestrator-owned gated `context/` update; never Class S) |
| Delegation reason | lane ownership (`context/**` belongs to `cs-agentic-system-architect`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w2.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `context/agent-lanes.md` (`context/boundaries.md` F6; approved in `manifest-w2.md` at Gate G1) |
| Depends on | `Wave 2 Gate G1` |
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
| S1 | "Crear un especialista nuevo en el Hub" | Register `cs-solution-designer` (`DSN`) in `context/agent-lanes.md` section 1 (Roles), section 2 (Write lanes), and section 5 (Routing). |
| S2 | "dueño de modelado de dominio, FSM, contratos y brownfield-recon" | Register the 5 Pre-Dev skills in `context/agent-lanes.md` section 4 with temporary W2 authoring ownership assigned to `cs-agent-designer` (`Also loaded by: cs-solution-designer`) prior to `HUB-CTX-922` transfer. |
| S3 | "aprovado y comits hechos" | Apply gated `context/agent-lanes.md` changes under approved `manifest-w2.md` Gate G1 and keep `py scripts/validate_repo.py` green. |

## 1. Scope

**Files written by the owner:** `context/agent-lanes.md`.
**Written by someone else:** `none`.
**Out of scope:** `agents/**`, `skills/**`, `scripts/**`, `tests/**`, `CLAUDE.md`, `ecosystems/**`, and any git write.

## 2. Content

- Bump `context/agent-lanes.md` version (`1.2.0 -> 1.3.0`) and append Change Log entry (`HUB-CTX-921`).
- Add `cs-solution-designer` (`specialist`, `Spawns: no`, `Area code: DSN`) in section 1, `planning/<engagement>/design/**` + owned skills (excl. `*.py`) in section 2, routing row in section 5, and temporary W2 bootstrap skill ownership (`cs-agent-designer` owns, `Also loaded by: cs-solution-designer`) in section 4 for `brownfield-recon`, `domain-modeling-blueprint`, `state-machine-spec`, `contract-first-design`, and `exploratory-spike-protocol`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1`, `S2` | `context/agent-lanes.md` lists `cs-solution-designer` (`DSN`) in sections 1, 2, and 5 plus all 5 Pre-Dev skills in section 4 | Python verification exits `0` |
| A2 | `guard` | `context/agent-lanes.md` is pure ASCII (`ord(c) <= 127`) and `py scripts/validate_repo.py` passes | `py scripts/validate_repo.py` exits `0` |

| Observation | Value |
|---|---|
| Observation | `exempt: context` (orchestrator-owned ground-truth governance file; verified independently by `HUB-SEC-921`) |

**Acceptance command:**

```bash
py -c "import pathlib; t=pathlib.Path('context/agent-lanes.md').read_text(encoding='utf-8'); assert all(ord(c)<=127 for c in t); assert 'cs-solution-designer' in t and 'DSN' in t and 'brownfield-recon' in t and 'exploratory-spike-protocol' in t" && py scripts/validate_repo.py
```

## 4. Rollback

Copy `planning/upstream-ai-standard/baseline-w2/context__agent-lanes.md` back to `context/agent-lanes.md`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Skill ownership parser (`briefing_lib.py`) misparses temporary bootstrap rows | MEDIUM | Verify immediately with `spawn_brief_builder.py` on `HUB-AGT-921` | `cs-agentic-system-architect` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued and applied |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `context/agent-lanes.md` | Registered `cs-solution-designer` (`DSN`) in sections 1, 2, and 5 |
| S2 | `context/agent-lanes.md` | Registered all 5 Pre-Dev skills in section 4 under temporary W2 `cs-agent-designer` ownership |
| S3 | `planning/upstream-ai-standard/manifest-w2.md` | Applied Gate G1-approved `context/` update; `py scripts/validate_repo.py` PASS |

- Result: PASS (`HUB-CTX-921` applied; pending `HUB-SEC-921` audit)
- Dispatches: 0/3 (orchestrator-owned `context/` item)
- Checks: ASCII check PASS; `context/agent-lanes.md` symbol assertions PASS; `py scripts/validate_repo.py` PASS (exit `0`)
- Audit: `PASS_WITH_RISKS` (`HUB-SEC-921` Cycle 2 `planning/upstream-ai-standard/audits/HUB-SEC-921-c2-verdict.md`: `context/agent-lanes.md` & `D-CLOSE-1` verified, `0` findings on this item)
- Close reason: `context/agent-lanes.md` bootstrap complete; queued for independent audit under `HUB-SEC-921`
