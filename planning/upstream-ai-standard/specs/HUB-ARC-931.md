# HUB-ARC-931 - Ecosystem Standard Upstream Pre-Dev Modes & Workflows Index

| Field | Value |
|---|---|
| Work item | `HUB-ARC-931` (`standards/ecosystem-standard.md`, `workflows/README.md`) |
| Engagement / wave | `upstream-ai-standard` / `W3` |
| Single owner | `cs-agentic-system-architect` |
| Work class | `L` (normative standard extension + pillar workflow index update) |
| Delegation reason | lane ownership (`standards/**` and pillar docs belong to `cs-agentic-system-architect`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w3.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | Orchestrator lane execution; `max_iterations` 3 |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "(Recommended) 4 olas ordenadas (respetando B1-B2): ... Ola 3 Workflows Pre-Dev del Hub + plantilla de ecosistema Studio independiente + actualización del ecosystem-standard"
> - `2026-12-07`, `grill-me Q8`

> "ok procede"
> - `2026-12-07`, `gate G1 (W3)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "actualización del ecosystem-standard" | Extend `standards/ecosystem-standard.md` (`v1.0.1` -> `v1.1.0`) with Section `8. Upstream Pre-Development Modes` defining portable `standard`, `pre-dev-studio`, and `pre-dev-pack` outputs, `AGENT-SPEC-BOUNDARY`, and `AI-DoR` + gate checks. |
| S2 | "Workflows Pre-Dev del Hub" | Index `workflows/idea-to-design-package.md` and `workflows/project-planning-pipeline.md` in `workflows/README.md` without breaking its validated JSON workflow block or introducing non-ASCII text. |

## 1. Scope

**Files written by the owner:** `standards/ecosystem-standard.md`, `workflows/README.md`.
**Written by someone else:** `none`.
**Out of scope:** `workflows/idea-to-design-package.md`, `agents/**`, `skills/**`, `scripts/**`, `tests/**`, `context/**`, `ecosystems/**`, and any git write.

## 2. Content

- Edit `standards/ecosystem-standard.md`:
  - Add `## 8. Upstream Pre-Development Modes` defining `--mode standard | pre-dev-studio | pre-dev-pack` in `ecosystem_scaffolder.py`, required portable artifacts (`context/predev-charter.md`, `agents/solution-designer.md` or `agents/business-analyst-agent.md`, `workflows/idea-to-design-package.md` or `workflows/pre-us-design-loop.md`, `design/README.md`), zero hub back-references (`../../`), `AGENT-SPEC-BOUNDARY`, and `AI-DoR` + `loop_auditor` / `hitl_gate_validator` gates.
  - Append `1.1.0` row to `## Change Log` citing `upstream-ai-standard W3 HUB-ARC-931`.
- Edit `workflows/README.md`:
  - Add `project-planning-pipeline.md` and `idea-to-design-package.md` rows to `## Workflow Index` keeping the first fenced JSON block intact (`hitl_gate_validator.py` `"result": "PASS"`).
- Verify pure ASCII on `standards/ecosystem-standard.md` and added lines of `workflows/README.md`, and verify `hitl_gate_validator.py workflows/README.md --json` returns `"result": "PASS"`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `standards/ecosystem-standard.md` contains `## 8. Upstream Pre-Development Modes` (`pre-dev-studio`, `pre-dev-pack`, `AGENT-SPEC-BOUNDARY`, `AI-DoR`), `1.1.0` Change Log, and pure ASCII | Python check exits `0` |
| A2 | `S2` | `workflows/README.md` indexes both `idea-to-design-package.md` and `project-planning-pipeline.md` cleanly | `Select-String` / Python check exits `0` |
| A3 | `guard` | `hitl_gate_validator.py workflows/README.md --json` returns `"result": "PASS"` (`0` CRITICAL/HIGH violations) | Validator JSON check exits `0` |

| Observation | Value |
|---|---|
| Observation | `exempt: standard_and_docs` (decision D-3: standards and markdown index docs have no runtime execution; verified via validator & ASCII checks) |

**Acceptance command:**

```bash
py skills/agentic-system-architect/scripts/hitl_gate_validator.py workflows/README.md --json
```

## 4. Rollback

Restore `standards/ecosystem-standard.md` and `workflows/README.md` from `planning/upstream-ai-standard/baseline-w3/`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Portable ecosystem docs accidentally reference hub paths (`standards/`, `context/spawn-contract.md`, `../../`) | LOW | Restate portable rules directly inside ecosystem-standard Section 8 and forbid `../../` back-references | `cs-agentic-system-architect` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `standards/ecosystem-standard.md` | Section `8. Upstream Pre-Development Modes` (`standard`, `pre-dev-studio`, `pre-dev-pack`, `AGENT-SPEC-BOUNDARY`, portable `AI-DoR` & gates) and `v1.1.0` Change Log |
| S2 | `workflows/README.md` | `Workflow Index` updated cleanly with `idea-to-design-package.md` and `project-planning-pipeline.md`; validated minimal JSON block preserved (`hitl_gate_validator` `PASS`) |

- Result: PASS (`HUB-ARC-931` verified; pending `HUB-SEC-931` audit)
- Dispatches: 0/3 (orchestrator lane)
- Checks: ASCII check PASS on `standards/ecosystem-standard.md` and new `workflows/README.md` rows; markers verified (`pre-dev-studio`, `pre-dev-pack`, `AGENT-SPEC-BOUNDARY`, `AI-DoR`, `1.1.0`); `py skills/agentic-system-architect/scripts/hitl_gate_validator.py workflows/README.md --json` PASS (`"result": "PASS"`)
- Audit: `planning/upstream-ai-standard/audits/HUB-SEC-931-verdict.md` (`VERDICT: PASS`, `D-CLOSE-1` verified; non-blocking LOW `SEC931-02` duplicate Change Log table separator at line 108)
- Close reason: Standard and workflow index updated cleanly inside orchestrator lane; queued for independent audit under `HUB-SEC-931`
