# HUB-ARC-941 - Consede ERP Pre-Dev Context Charter & Contract Integration

| Field | Value |
|---|---|
| Work item | `HUB-ARC-941` (`AGENTS.md`, `agentic/README.md`, `agentic/context/predev-charter.md`, `agentic/context/spawn-contract.md`, `agentic/context/README.md`, `agentic/agents/tech-lead-agent.md` under `ecosystems/_local/consede-erp/`) |
| Engagement / wave | `upstream-ai-standard` / `W4` (Product plane pilot on git-ignored `ecosystems/_local/consede-erp`) |
| Single owner | `cs-agentic-system-architect` |
| Work class | `L` (ecosystem governance charter + spawn contract + orchestrator routing update) |
| Delegation reason | Architecture & ecosystem governance lane (`HUB-ARC-*`, 0 dispatches) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` approved at Gate G1 on `2026-12-08` |
| Phase authorized | `4` |
| Gated files | `none` (writes confined strictly to git-ignored `ecosystems/_local/consede-erp/`) |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | Orchestrator lane execution; `max_iterations` 3 |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "(Recommended) Agregar 1 rol liviano dedicado al negocio/modelado funcional (p. ej. business-analyst-agent o product-modeler-agent) que trabaje en par con architect-agent (técnico/datos/C4/ADRs) y pm-agent (ADO Briefs/PBIs), manteniendo el presupuesto de contexto limpio y la frontera negocio vs código intacta"
> - `2026-12-07`, `grill-me Q2`

> "ok procede"
> - `2026-12-08`, `gate G1 (W4)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo" | Create `agentic/context/predev-charter.md` (`<= 110` lines, T1) and integrate `docs/design/` + Pre-Dev lifecycle into `AGENTS.md` (`<= 60` lines), `agentic/README.md`, and `agentic/context/README.md` without writing `agentic/specs/`. |
| S2 | "Agregar 1 rol liviano dedicado al negocio/modelado funcional ... manteniendo el presupuesto de contexto limpio" | Add `business-analyst-agent` (`docs/design/**`, area `BA`) and `pre-dev-shaping/` ownership to `agentic/context/spawn-contract.md` (keeping `<= 500` lines!) and `tech-lead-agent.md` (`## Routing` + `## Context loads <= 1,500` lines, `100 HARDENED`). |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/AGENTS.md`
- `ecosystems/_local/consede-erp/agentic/README.md`
- `ecosystems/_local/consede-erp/agentic/context/predev-charter.md`
- `ecosystems/_local/consede-erp/agentic/context/spawn-contract.md`
- `ecosystems/_local/consede-erp/agentic/context/README.md`
- `ecosystems/_local/consede-erp/agentic/agents/tech-lead-agent.md`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars (`standards/`, `skills/`, `agents/`, `workflows/`, `scripts/`, `context/`, `tests/`), `business-analyst-agent.md`, `architect-agent.md`, `pm-agent.md`, `agentic/tools/`, `docs/design/`, and any git write (`S1`).

## 2. Content

- Create `agentic/context/predev-charter.md` (`<= 110` lines, pure ASCII, LF endings) defining two-scale GPD Pre-Dev (`MODULE_ANCHOR` + `PRE_US_LOOP`), `AGENT-SPEC-BOUNDARY` (`docs/design/**` only, never `agentic/specs/`), Business Gate 1 & Technical Gate 2, deterministic `AI-DoR` validation, and bridge handoff into `execute-implementation-plan.md` via `pm-agent` & `architect-agent`.
- Update `agentic/context/spawn-contract.md` (`v1.10.0`) keeping line count `<= 500` (`heavy_file_lines: 500`, `CB6`): add `business-analyst-agent` to section `1`, section `11` (`### business-analyst-agent` lane `docs/design/**` + `agentic/specs/ERP-BA-*/business-analyst-agent-report.md`), and section `13` (`pre-dev-shaping/`).
- Update `AGENTS.md` (`<= 60` lines, `CB10`), `agentic/README.md`, `agentic/context/README.md` (exact `nl` counts, summary `<= 160` chars), and `agentic/agents/tech-lead-agent.md` (`## Routing` area `BA` + `## Context loads <= 1,500`).

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `AGENTS.md` `<= 60` lines, `predev-charter.md` `<= 110` lines, pure ASCII, zero `../../` or `ecosystems/_local` | Python check exits `0` |
| A2 | `S2` | `spawn-contract.md` `<= 500` lines and `context_budget_check.py --root ecosystems/_local/consede-erp` exits `0` (`0` findings across `CB1`-`CB10`) | `py ecosystems/_local/consede-erp/agentic/tools/context_budget_check.py --root ecosystems/_local/consede-erp` |
| A3 | `guard` | `loop_auditor.py` scores `100 HARDENED` on `tech-lead-agent.md` (`--min-score 90`) | `loop_auditor.py` JSON check exits `0` |

| Observation | Value |
|---|---|
| Observation | `exempt: context` (decision D-3: context packs and charter docs have no runtime execution; verified via `context_budget_check.py`, `loop_auditor.py`, and `ref_check.py`) |

**Acceptance command:**

```bash
py ecosystems/_local/consede-erp/agentic/tools/context_budget_check.py --root ecosystems/_local/consede-erp --json
```

## 4. Rollback

Restore modified files from git-ignored `.rollback/consede-erp-w4/` and delete `agentic/context/predev-charter.md`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | `spawn-contract.md` exceeds `500`-line `CB6` heavy-file limit | HIGH | Compact redundant line breaks while keeping all sections/rules intact (`<= 500` lines) | `cs-agentic-system-architect` |
| R2 | `ref_check.py` flags forward reference to `pre-dev-shaping` before `HUB-AGT-941` runs | LOW | Re-run `ref_check.py` after `HUB-AGT-941` completes so full cross-ecosystem refs resolve cleanly | `cs-agentic-system-architect` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `ecosystems/_local/consede-erp/agentic/context/predev-charter.md`, `AGENTS.md`, `agentic/README.md`, `agentic/context/README.md` | Created `57`-line `predev-charter.md` (`T1`), kept `AGENTS.md` at `60` lines (`CB10`), indexed `10` agents / `11` skills / `11` workflows, and verified exact `README.md` counts (`53` lines) |
| S2 | `ecosystems/_local/consede-erp/agentic/context/spawn-contract.md`, `ecosystems/_local/consede-erp/agentic/agents/tech-lead-agent.md` | Updated `spawn-contract.md` `v1.10.0` at `491` lines (`<= 500`, `CB6`) adding `business-analyst-agent` lane `docs/design/**` & `pre-dev-shaping/` ownership; updated `tech-lead-agent.md` (`1,350 <= 1,500`, `100 HARDENED`) |

- Result: PASS (`HUB-ARC-941` verified; pending `HUB-SEC-941` audit)
- Dispatches: 0/3 (orchestrator lane)
- Checks: `context_budget_check.py --root ecosystems/_local/consede-erp --json` PASS (`0` findings across `CB1`-`CB10`); `loop_auditor.py tech-lead-agent.md --min-score 90` `100 HARDENED`; pure ASCII & zero `../../`/`ecosystems/_local` verified (`ref_check.py` runs end-to-end after `HUB-AGT-941` creates referenced `business-analyst-agent` & `pre-dev-shaping`)
- Audit: PASS_WITH_RISKS (`planning/upstream-ai-standard/audits/HUB-SEC-941-verdict.md`; `0` CRITICAL, `0` HIGH, `1` MEDIUM `SEC-941-01`, `4` LOW `SEC-941-02..05`)
- Close reason: Charter, contract v1.10.0, AGENTS.md, READMEs, and tech-lead-agent routing integrated within strict context-budget ceilings; queued for HUB-SEC-941
