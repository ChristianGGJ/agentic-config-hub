# HUB-AGT-922 - Create contract-first-design and exploratory-spike-protocol Skills

| Field | Value |
|---|---|
| Work item | `HUB-AGT-922` (`skills/` lane) |
| Engagement / wave | `upstream-ai-standard` / `W2` |
| Single owner | `cs-agent-designer` |
| Work class | `L` (2 atomic self-contained Pre-Dev skill packages enforcing U4 UX depth and EXP->OBS spikes) |
| Delegation reason | lane ownership (W2-bootstrapped skills belong to `cs-agent-designer` prior to `HUB-CTX-922` transfer) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w2.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `none` (skills bootstrapped in `context/agent-lanes.md` via `HUB-CTX-921`) |
| Depends on | `HUB-AGT-921` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls, `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "(Recommended) Contratos funcionales de pantalla estructurados en JSON (rutas, acciones visibles/habilitadas por estado FSM y permiso, estados obligatorios loading/empty/error/read-only/confirmación destructiva, pickers/dependencias y validaciones de formulario) + verificación de tokens/patrones existentes contra design-system.md (si falta un patrón nuevo, dispara design-change-proposal antes de implementar)"
> - `2026-12-07`, `grill-me Q5`

> "(Recommended) Dos modos acotados: (a) Read-only Probe (queries/inspección/lectura sin tocar código, sin gate extra si respeta evidence budget) y (b) Throwaway Code Spike (código descartable en carpeta scratch/worktree aislado con presupuesto de turnos y timebox, aprobado por humano; entrega solo un registro OBS-* inmutable que alimenta ADRs/diseño y el código del spike se descarta obligatoriamente antes de entrar a ejecución normativa)"
> - `2026-12-07`, `grill-me Q6`

> "aprovado y comits hechos"
> - `2026-12-07`, `gate G1`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "Contratos funcionales de pantalla estructurados en JSON" | Author self-contained skill package `skills/contract-first-design/` (`SKILL.md`, `references/contracts_and_ux_guide.md`, `assets/contracts-ui.template.json`) aligned with `SPEC-UP-04` and `contracts-ui.schema.json` (API/event contracts, routes, FSM/permission-gated actions, mandatory states incl. `aggregated_view_readonly`, pickers, validations, `design_system_gap` gate). |
| S2 | "Throwaway Code Spike" | Author self-contained skill package `skills/exploratory-spike-protocol/` (`SKILL.md`, `references/spike_protocol_guide.md`, `assets/spike-record.template.json`) aligned with `SPEC-UP-01` and `spike-record.schema.json` (`EXP-* -> OBS-*`, `read_only_probe` vs `throwaway_code_spike`, evidence budget/S9, human timebox gate, mandatory `code_discarded: true`, no git worktree writes `S1`). |
| S3 | "aprovado y comits hechos" | Keep all 6 files pure ASCII English (`ord(c) <= 127`), zero cross-skill references (`F1`), zero legacy paths (`F9`), and zero writes outside granted scope. |

## 1. Scope

**Files written by the owner:** `skills/contract-first-design/SKILL.md`, `skills/contract-first-design/references/contracts_and_ux_guide.md`, `skills/contract-first-design/assets/contracts-ui.template.json`, `skills/exploratory-spike-protocol/SKILL.md`, `skills/exploratory-spike-protocol/references/spike_protocol_guide.md`, `skills/exploratory-spike-protocol/assets/spike-record.template.json`.
**Written by someone else:** `none`.
**Out of scope:** `agents/**`, `skills/brownfield-recon/**`, `skills/domain-modeling-blueprint/**`, `skills/state-machine-spec/**`, `context/**`, `scripts/**`, `.claude/**`, `.agents/**`, `ecosystems/**`, and any git write.

## 2. Content

- Read `skills/CLAUDE.md`, `standards/upstream-agentic-standard/spec/spec-up-01-proportional-discovery-brownfield.md`, `standards/upstream-agentic-standard/spec/spec-up-04-ux-contracts-traceability.md`, `standards/upstream-agentic-standard/conformance/schemas/contracts-ui.schema.json`, and `standards/upstream-agentic-standard/conformance/schemas/spike-record.schema.json`.
- Create `skills/contract-first-design/`:
  - `SKILL.md`: quoted `name: "contract-first-design"`, quoted `description: "Use when ..."`, clear workflow for REST/OpenAPI + AsyncAPI/event contracts + UI screen UX contracts (routes, justified archetype, actions gated by FSM state & permission, `allowed_in_aggregated_view: false` for mutations, mandatory states including `aggregated_view_readonly`, pickers, validations, `design_system_gap.proposal_required`), and never emitting `agentic/specs/`.
  - `references/contracts_and_ux_guide.md`: concrete contract design rules and common UX/API anti-patterns (`UX_AGGREGATED_MUTATION_FORBIDDEN`, `UX_DESIGN_SYSTEM_GAP_UNGATED`).
  - `assets/contracts-ui.template.json`: valid JSON template matching `contracts-ui.schema.json`.
- Create `skills/exploratory-spike-protocol/`:
  - `SKILL.md`: quoted `name: "exploratory-spike-protocol"`, quoted `description: "Use when ..."`, defining `read_only_probe` vs `throwaway_code_spike`, explicit timebox/turn budget, human approval gate for throwaway spikes in isolated git-ignored scratch dirs (never agent git worktrees `S1`), immutable `EXP-* -> OBS-*` hypothesis ledger, and mandatory `code_discarded: true` cleanup (`SPIKE_NOT_DISCARDED`).
  - `references/spike_protocol_guide.md`: Expanded ODD spike discipline, S9 evidence budget, promotion criteria into ADRs/design packages, and anti-patterns.
  - `assets/spike-record.template.json`: valid JSON template matching `spike-record.schema.json`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1`, `S2`, `S3` | All 6 files exist, are pure ASCII (`ord(c) <= 127`), both `.json` templates parse cleanly, and both `SKILL.md` files declare quoted `name` and `"Use when..."` descriptions | Python verification exits `0` |
| A2 | `guard` | Zero cross-skill references (`skills/<other>`) inside both skill folders (`F1`) | Python cross-skill scan exits `0` |

**Acceptance command:**

```bash
py -c "import json, pathlib, re; files=['skills/contract-first-design/SKILL.md','skills/contract-first-design/references/contracts_and_ux_guide.md','skills/contract-first-design/assets/contracts-ui.template.json','skills/exploratory-spike-protocol/SKILL.md','skills/exploratory-spike-protocol/references/spike_protocol_guide.md','skills/exploratory-spike-protocol/assets/spike-record.template.json']; assert all(pathlib.Path(f).is_file() for f in files); [json.loads(pathlib.Path(f).read_text(encoding='utf-8')) for f in files if f.endswith('.json')]; bad=[f for f in files if any(ord(c)>127 for c in pathlib.Path(f).read_text(encoding='utf-8'))]; assert not bad, bad; bad_f1=[f for f in files if any(ref!=f.split('/')[1] for ref in re.findall(r'skills/([a-z0-9-]+)', pathlib.Path(f).read_text(encoding='utf-8')))]; assert not bad_f1, bad_f1; assert all('description: \"Use when' in pathlib.Path(f).read_text(encoding='utf-8') for f in files if f.endswith('SKILL.md')); print('ALL_6_OK')"
```

## 4. Rollback

Remove `skills/contract-first-design/` and `skills/exploratory-spike-protocol/`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Cross-skill reference accidentally introduced (`F1`) | MEDIUM | Compose only at `cs-solution-designer.md`; keep zero sibling `skills/` references inside skill files | `cs-agent-designer` |
| R2 | Template JSON keys drift from `contracts-ui.schema.json` or `spike-record.schema.json` | LOW | Read both canonical schemas directly before writing templates | `cs-agent-designer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `skills/contract-first-design/` | U4 UX screen contracts, API/event contracts, `aggregated_view_readonly`, `design_system_gap` gate (`SKILL.md`, guide, JSON template) |
| S2 | `skills/exploratory-spike-protocol/` | `EXP-* -> OBS-*` spike protocol (`read_only_probe` vs human-gated `throwaway_code_spike` with `code_discarded: true`, no git worktrees `S1`) |
| S3 | `skills/contract-first-design/`, `skills/exploratory-spike-protocol/` | Pure ASCII English across all 6 files, zero cross-skill refs (`F1`), `skill_validator.py` `80.0 GOOD` |

- Result: PASS (`HUB-AGT-922` verified; pending `HUB-SEC-921` audit)
- Dispatches: 1/3 (`78e73100-fa91-4393-a4e6-efaf188d63f6`)
- Checks: `handoff_envelope_validator.py` PASS (0 findings); git snapshot unchanged; all 6 SHA-256 verified; ASCII/JSON/`F1` checks PASS; `skill_validator.py` PASS (`80.0 GOOD`, 0 errors on both skills)
- Audit: `PASS_WITH_RISKS` (`HUB-SEC-921` Cycle 2 `planning/upstream-ai-standard/audits/HUB-SEC-921-c2-verdict.md`: `SEC921-01` & `SEC921-03a` remediated in `HUB-DSN-921`; `0` open findings on both skills)
- Close reason: Implementation complete and parent-verified; queued for independent audit under `HUB-SEC-921`
