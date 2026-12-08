# HUB-AGT-932 - Portable Pre-Dev Scaffolder Templates & Architect Skill Documentation

| Field | Value |
|---|---|
| Work item | `HUB-AGT-932` (`skills/agentic-system-architect/assets/predev-*.md`, `skills/agentic-system-architect/SKILL.md`) |
| Engagement / wave | `upstream-ai-standard` / `W3` |
| Single owner | `cs-agent-designer` |
| Work class | `L` (portable ecosystem scaffolder templates + skill mode documentation) |
| Delegation reason | lane ownership (`skills/agentic-system-architect` non-Python content belongs to `cs-agent-designer`) |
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
| S1 | "plantilla de ecosistema Studio independiente" | Create 5 portable, pure-ASCII scaffolder templates (`predev-charter-template.md`, `predev-solution-designer-template.md`, `predev-business-analyst-template.md`, `predev-workflow-template.md`, `predev-design-readme-template.md`) under `skills/agentic-system-architect/assets/` supporting both `pre-dev-studio` and `pre-dev-pack`. |
| S2 | "complementar los ecosistemas para planificar, diseñar y modelar" | Update `skills/agentic-system-architect/SKILL.md` to document `ecosystem_scaffolder.py --mode {standard,pre-dev-studio,pre-dev-pack}` while keeping `skill_validator.py --json` passing (`errors: []`), `loop_auditor` >= 90 on both agent templates, `hitl_gate_validator` `PASS` on the workflow template, and zero `../../` hub back-refs. |

## 1. Scope

**Files written by the owner:** `skills/agentic-system-architect/assets/predev-charter-template.md`, `skills/agentic-system-architect/assets/predev-solution-designer-template.md`, `skills/agentic-system-architect/assets/predev-business-analyst-template.md`, `skills/agentic-system-architect/assets/predev-workflow-template.md`, `skills/agentic-system-architect/assets/predev-design-readme-template.md`, `skills/agentic-system-architect/SKILL.md`.
**Written by someone else:** `none`.
**Out of scope:** `skills/agentic-system-architect/scripts/**` (written by `cs-tooling-engineer` in `HUB-TLG-931`), `workflows/**`, `agents/**`, `context/**`, `standards/**`, `scripts/**`, `tests/**`, `.claude/**`, `.agents/**`, `ecosystems/**`, and any git write.

## 2. Content

- Read existing templates under `skills/agentic-system-architect/assets/` (`agent-spec-template.md`, `workflow-template.md`, `context-pack-template.md`, `ecosystem-manifest-template.md`), `skills/agentic-system-architect/SKILL.md`, and `standards/ecosystem-standard.md` (Section 8).
- Author 5 portable, pure-ASCII templates under `skills/agentic-system-architect/assets/` using ONLY `__NAME__` as the placeholder token and containing ZERO `../../` hub back-references or `F1` cross-skill links:
  1. `predev-charter-template.md` -> rendered as `context/predev-charter.md` in `pre-dev-studio` and `pre-dev-pack`: portable charter restating GPD Pre-Dev disciplines (`I-UP-01`..`04`), work classes (`S`/`M`/`L`/`IRREVERSIBLE`), Two-Scale model (`MODULE_ANCHOR` vs `PRE_US_LOOP`), `AGENT-SPEC-BOUNDARY`, untrusted-data isolation (`AML.T0051` + secret exclusion `S2`), and `EXP-PROBE`/`EXP-SPIKE` scratch hygiene (`code_discarded: true`).
  2. `predev-solution-designer-template.md` -> rendered as `agents/solution-designer.md` in `pre-dev-studio`: must score `>= 90` (`HARDENED`) on `loop_auditor.py --min-score 90`, carry 5-phase protocol, 6 exit conditions, bounded tool use (NO `agent_spawn`), self-reflection, and explicit escalation triggers (`__NAME__` placeholder).
  3. `predev-business-analyst-template.md` -> rendered as `agents/business-analyst-agent.md` in `pre-dev-pack`: lightweight functional shaping role paired with target architect/PM agents (strict business-vs-code `PBI_TECH_LEAK` and `AGENT-SPEC-BOUNDARY` guards), NO `agent_spawn`, must score `>= 90` (`HARDENED`) on `loop_auditor.py --min-score 90`.
  4. `predev-workflow-template.md` -> rendered as `workflows/idea-to-design-package.md` (`pre-dev-studio`) or `workflows/pre-us-design-loop.md` (`pre-dev-pack`): portable gated Pre-Dev workflow whose FIRST fenced `json` block passes `hitl_gate_validator.py --json` (`"result": "PASS"`, `0` CRITICAL/HIGH violations under R1-R6).
  5. `predev-design-readme-template.md` -> rendered as `design/README.md`: portable guide to `design/` workspace artifacts (`design-package.json`, `DESIGN-LOG.md`, `business-review.md`, `technical-review.md`, bridge exports) and gate checks.
- Edit `skills/agentic-system-architect/SKILL.md`:
  - Document `--mode standard | pre-dev-studio | pre-dev-pack` cleanly in the scaffolder instructions / CLI examples.
- Run and verify:
  - `py skills/agentic-system-architect/scripts/loop_auditor.py skills/agentic-system-architect/assets/predev-solution-designer-template.md --min-score 90 --json`
  - `py skills/agentic-system-architect/scripts/loop_auditor.py skills/agentic-system-architect/assets/predev-business-analyst-template.md --min-score 90 --json`
  - `py skills/agentic-system-architect/scripts/hitl_gate_validator.py skills/agentic-system-architect/assets/predev-workflow-template.md --json`
  - `py skills/skill-tester/scripts/skill_validator.py skills/agentic-system-architect --json`
  - Pure ASCII + zero `../../` + zero cross-skill `skills/<other>` check across all 6 files.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | Both agent templates score `>= 90 HARDENED` on `loop_auditor.py --min-score 90 --json` and `predev-workflow-template.md` returns `"result": "PASS"` on `hitl_gate_validator.py --json` | Gate scripts exit `0` |
| A2 | `S2` | `skill_validator.py skills/agentic-system-architect --json` passes with `errors: []` and `--mode` (`pre-dev-studio`, `pre-dev-pack`) documented cleanly in `SKILL.md` | `skill_validator.py` exits `0` + marker check PASS |
| A3 | `guard` | All 6 files are pure ASCII (`ord <= 127`) with zero `../../` hub back-refs and zero cross-skill `F1` links | Python portability check exits `0` |

| Observation | Value |
|---|---|
| Observation | `exempt: skill_templates` (decision D-3; live scaffold execution tested in `HUB-TLG-931`; template gates verified directly by parent) |

**Acceptance command:**

```bash
py skills/agentic-system-architect/scripts/loop_auditor.py skills/agentic-system-architect/assets/predev-solution-designer-template.md --min-score 90 --json; if ($LASTEXITCODE -eq 0) { py skills/agentic-system-architect/scripts/loop_auditor.py skills/agentic-system-architect/assets/predev-business-analyst-template.md --min-score 90 --json }; if ($LASTEXITCODE -eq 0) { py skills/agentic-system-architect/scripts/hitl_gate_validator.py skills/agentic-system-architect/assets/predev-workflow-template.md --json }; if ($LASTEXITCODE -eq 0) { py skills/skill-tester/scripts/skill_validator.py skills/agentic-system-architect --json }
```

## 4. Rollback

Remove the 5 new `predev-*-template.md` files under `skills/agentic-system-architect/assets/` and restore `skills/agentic-system-architect/SKILL.md` from `planning/upstream-ai-standard/baseline-w3/`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Agent or workflow template fails `loop_auditor.py` / `hitl_gate_validator.py` when checked in isolation before `__NAME__` substitution | HIGH | Ensure `__NAME__` only appears in prose/descriptions, never breaking YAML frontmatter keys or JSON syntax, and validate every template file directly | `cs-agent-designer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `skills/agentic-system-architect/assets/predev-charter-template.md`, `predev-solution-designer-template.md`, `predev-business-analyst-template.md`, `predev-workflow-template.md`, `predev-design-readme-template.md` | Five portable pure-ASCII Pre-Dev templates (`__NAME__` only, zero `../../`, `100 HARDENED` agents, `PASS` 11-step HITL workflow) |
| S2 | `skills/agentic-system-architect/SKILL.md` | Documents `--mode {standard,pre-dev-studio,pre-dev-pack}` and indexes all 5 new assets (`skill_validator` `97.7 EXCELLENT`, `0` errors) |

- Result: PASS (`HUB-AGT-932` verified; pending `HUB-SEC-931` audit)
- Dispatches: 1/3 (`d01e2067-4171-45ce-bcd1-84c799a908d8`)
- Checks: `handoff_envelope_validator.py` verified; git snapshot & `ecosystem_scaffolder.py` unchanged; all 6 SHA-256 verified; `loop_auditor.py --min-score 90` `100/100 HARDENED` on both agent templates; `hitl_gate_validator.py` `PASS` on workflow template; `skill_validator.py` `97.7 EXCELLENT` (`0` errors); pure ASCII, zero `../../`, zero `F1` verified
- Audit: `planning/upstream-ai-standard/audits/HUB-SEC-931-verdict.md` (`VERDICT: PASS`, zero `../../` back-refs, zero `F1`, pure ASCII, `D-CLOSE-1` verified)
- Close reason: Portable Pre-Dev templates and skill documentation delivered cleanly within lane; queued for `HUB-TLG-931` integration and `HUB-SEC-931` audit
