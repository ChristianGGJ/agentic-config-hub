# HUB-AGT-931 - Pre-Dev Workflow (idea-to-design-package.md) & cs-solution-designer Alignment

| Field | Value |
|---|---|
| Work item | `HUB-AGT-931` (`workflows/idea-to-design-package.md`, `agents/cs-solution-designer.md`) |
| Engagement / wave | `upstream-ai-standard` / `W3` |
| Single owner | `cs-agent-designer` |
| Work class | `L` (new Hub flagship Pre-Dev workflow + hardened agent LOW audit fixes) |
| Delegation reason | lane ownership (`workflows/**` and `agents/**` belong to `cs-agent-designer`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w3.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-ARC-931` |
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
| S1 | "Workflows Pre-Dev del Hub" | Create `workflows/idea-to-design-package.md` orchestrating GPD Pre-Dev (`MODULE_ANCHOR` + `PRE_US_LOOP`, `S`/`M`/`L`/`IRREVERSIBLE` triage, bounded brownfield recon, optional human-gated `EXP-SPIKE`, DDD/FSM/API/UX contracts, `AI-DoR` validation, Business Gate 1, Technical Gate 2, read-only bridge handoff) passing `hitl_gate_validator.py --json` (`"result": "PASS"`, `0` violations). |
| S2 | "tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA" | Resolve Wave 2 carried LOW audit items `SEC921-03b` and `SEC921-05b` in `agents/cs-solution-designer.md` while maintaining `loop_auditor.py --min-score 90` at `100/100 HARDENED`. |

## 1. Scope

**Files written by the owner:** `workflows/idea-to-design-package.md`, `agents/cs-solution-designer.md`.
**Written by someone else:** `none`.
**Out of scope:** `context/**`, `standards/**`, `skills/**`, `scripts/**`, `tests/**`, `.claude/**`, `.agents/**`, `ecosystems/**`, and any git write.

## 2. Content

- Read `workflows/README.md`, `workflows/project-planning-pipeline.md`, `agents/cs-solution-designer.md`, and `standards/upstream-agentic-standard/` (as needed for exact tool/gate/contract alignment).
- Create `workflows/idea-to-design-package.md` following the canonical Hub workflow structure (`YAML frontmatter`, `Purpose`, `Actors`, `Gate Map`, `Rollback Plan`, `Escalation`, and first fenced `json` schema passing `hitl_gate_validator.py --json` with `0` CRITICAL/HIGH/MEDIUM/LOW violations under rules `R1`-`R6`):
  - Steps covering:
    1. Triage Work Class (`S` / `M` / `L` / `IRREVERSIBLE`) & operating mode (`MODULE_ANCHOR` vs `PRE_US_LOOP`).
    2. Bounded brownfield recon (`AML.T0051` untrusted-data isolation, `S2`, `F2`/`S6`), `EXP-PROBE`, and logging `hot_spots` / `L1`/`L#` quotes.
    3. Optional human-gated `EXP-SPIKE` (`type: "gate"` before `irreversible: true` scratch experiment with explicit `OS temp` / spec-granted scratch cleanup rollback, followed by `SPIKE_NOT_DISCARDED` / `code_discarded: true` check).
    4. Domain modeling, FSM, and API/UX contract authoring (`brownfield-recon`, `domain-modeling-blueprint`, `state-machine-spec`, `contract-first-design`).
    5. Deterministic `AI-DoR` validation (`design_package_validator.py --strict` + `design_package_compiler.py`).
    6. Human-gated **Business Gate 1** (`business-review.md`, zero `PBI_TECH_LEAK`) and **Technical Gate 2** (`technical-review.md`, `AGENT-SPEC-BOUNDARY` enforcing zero writes to `agentic/specs/` or `planning/<engagement>/specs/`).
    7. Final `type: "check"` self-review & handoff (`design_package_compiler.py --check`, clean diff verification, `R6` compliance).
  - Actors block names `cs-agentic-system-architect`, `cs-solution-designer`, `cs-project-planner` (for optional `blind-spot-audit` / WBS handoff), `cs-agent-security-auditor` (for gate audit), and `human-reviewer`.
- Edit `agents/cs-solution-designer.md`:
  - Fix `SEC921-03b` (lines `148`, `156-160`, `402`): align scratch-path wording with `skills/exploratory-spike-protocol/SKILL.md` so gated `EXP-SPIKE` code runs inside an OS temp directory outside the repository OR an explicitly git-ignored path granted in the work-item spec's scope rows (`S4`), and is deleted with `code_discarded: true`.
  - Fix `SEC921-05b` (line `124`): clarify `(30 child tool calls; 40 total in spec including 10 reserved for parent verification)` matching `context/spawn-contract.md` section 6.
- Verify pure ASCII (`ord <= 127`) across both files, `hitl_gate_validator.py workflows/idea-to-design-package.md --json` = `"result": "PASS"` (`0` violations), and `loop_auditor.py agents/cs-solution-designer.md --min-score 90 --json` = `100/100 HARDENED`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `hitl_gate_validator.py workflows/idea-to-design-package.md --json` returns `"result": "PASS"` with `0` violations across R1-R6 | Validator JSON check exits `0` |
| A2 | `S2` | `loop_auditor.py agents/cs-solution-designer.md --min-score 90 --json` passes with score >= 90 `HARDENED` and `SEC921-03b` / `SEC921-05b` remediated | `loop_auditor.py` exits `0` + marker check PASS |
| A3 | `guard` | Both files are pure ASCII (`ord <= 127`) and respect `AGENT-SPEC-BOUNDARY` | Python ASCII check exits `0` |

| Observation | Value |
|---|---|
| Observation | `py skills/agentic-system-architect/scripts/hitl_gate_validator.py workflows/idea-to-design-package.md --json` + `py skills/agentic-system-architect/scripts/loop_auditor.py agents/cs-solution-designer.md --min-score 90 --json` stored in `planning/upstream-ai-standard/audits/HUB-AGT-931-obs.json` |

**Acceptance command:**

```bash
py skills/agentic-system-architect/scripts/hitl_gate_validator.py workflows/idea-to-design-package.md --json; if ($LASTEXITCODE -eq 0) { py skills/agentic-system-architect/scripts/loop_auditor.py agents/cs-solution-designer.md --min-score 90 --json }
```

## 4. Rollback

Remove `workflows/idea-to-design-package.md` and restore `agents/cs-solution-designer.md` from `planning/upstream-ai-standard/baseline-w3/`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Workflow JSON steps trigger `hitl_gate_validator.py` R1-R6 findings (`irreversible` vs `gate`, final `type: check`) | MEDIUM | Model every irreversible step (`EXP-SPIKE` execution and downstream handoff release) behind explicit `type: gate` ancestors with non-null rollbacks and end with `type: check` | `cs-agent-designer` |
| R2 | Editing `agents/cs-solution-designer.md` lowers its `loop_auditor.py` score below 100 | LOW | Run `loop_auditor.py --min-score 90 --json` immediately and preserve all existing hardened sections | `cs-agent-designer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `workflows/idea-to-design-package.md`, `planning/upstream-ai-standard/audits/HUB-AGT-931-obs.json` | Canonical 13-step Hub GPD Pre-Dev workflow (`MODULE_ANCHOR` + `PRE_US_LOOP`, `EXP-PROBE`/`EXP-SPIKE`, `AI-DoR`, Business Gate 1, Technical Gate 2, `hitl_gate_validator.py` `"result": "PASS"`, `0` violations) |
| S2 | `agents/cs-solution-designer.md`, `planning/upstream-ai-standard/audits/HUB-AGT-931-obs.json` | Remediated `SEC921-03b` (`OS temp` or spec-granted scratch path `S4`) and `SEC921-05b` (`30 child tool calls; 40 total in spec incl. 10 reserved for parent`), `100/100 HARDENED` |

- Result: PASS (`HUB-AGT-931` verified; pending `HUB-SEC-931` audit)
- Dispatches: 1/3 (`880861d3-d6a4-4a53-987c-9594b9f2b0c6`)
- Checks: git snapshot & SHA-256 verified (`54587b1d...`, `8e9ff8ad...`); pure ASCII PASS; `SEC921-03b`/`05b` markers verified; `hitl_gate_validator.py --json` PASS (`13` steps, `0` violations); `loop_auditor.py --min-score 90 --json` PASS (`100/100 HARDENED`, saved at `planning/upstream-ai-standard/audits/HUB-AGT-931-obs.json`)
- Audit: `planning/upstream-ai-standard/audits/HUB-SEC-931-verdict.md` (`VERDICT: PASS`, `SEC921-03b` and `SEC921-05b` `CONFIRMED-FIXED`, `D-CLOSE-1` verified)
- Close reason: Workflow created and `cs-solution-designer.md` LOW backlog items fixed cleanly; queued for `HUB-SEC-931` audit
