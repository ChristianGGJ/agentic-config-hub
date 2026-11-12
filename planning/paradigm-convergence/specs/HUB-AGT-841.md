# HUB-AGT-841 - four ecosystem templates and a rationale field in the agent template

| Field | Value |
|---|---|
| Work item | `HUB-AGT-841` |
| Engagement / wave | `paradigm-convergence` / W4 (hub plane) |
| Single owner | `cs-agent-designer` |
| Work class | M (templates every generated ecosystem consumes: high-risk item 3) |
| Delegation reason | lane ownership (the `agentic-system-architect` skill's content is cs-agent-designer's lane, `context/agent-lanes.md` section 4) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` section 3 approved at gate G4 on `2026-11-09` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-ARC-841` (`standards/ecosystem-standard.md` 1.0.0, done) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (50 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-09, chat: "Vamos a continuar con la mejora del hub y los estandares de ecosistemas,"
>
> 2026-11-09, W4 pre-gate decisions (D-9 (c), D-6 (a), Q-5 (a), budget): "ok procede con las recomendaciones"
>
> 2026-11-09, gate G4: "si procede"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "los estandares de ecosistemas" | Four new templates carry what `standards/ecosystem-standard.md` section 2 requires of `MANIFEST.md`, `HANDOFF.md`, `context/operating-envelope.md` and `context/work-classes.md` (blueprint IMP-18, IMP-20) |
| S2 | "ok procede con las recomendaciones" | The templates are layout-neutral and self-contained (D-9 (c)): no path back into the hub, no `../`, no layout-specific root |
| S3 | "si procede" | The agent spec template gains a rationale per design decision (IMP-19), the lossless gate relay and the read-back rule, by addition only |

## 1. Scope

**Files written by the owner:** `skills/agentic-system-architect/assets/operating-envelope-template.md`, `skills/agentic-system-architect/assets/ecosystem-manifest-template.md`, `skills/agentic-system-architect/assets/ecosystem-handoff-template.md`, `skills/agentic-system-architect/assets/work-classes-pack-template.md`, `skills/agentic-system-architect/assets/agent-spec-template.md`, `skills/agentic-system-architect/SKILL.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step HUB-ARC-842a).
**Out of scope:** every other file, including `scripts/ecosystem_scaffolder.py` (HUB-TLG-841) and every other asset. In `agent-spec-template.md` and `SKILL.md`, add lines only: every existing line stays byte for byte. If the change needs another file, stop and report it.

## 2. Content

Read first: `standards/ecosystem-standard.md` (sections 2 to 6) and `context/spawn-contract.md` section 11. English, ASCII only. The token `__NAME__` is the ecosystem name the scaffolder substitutes; it is the only `__UPPER__` token allowed. Places the ecosystem author fills are written `<...>`.

1. **`operating-envelope-template.md`** - headings `## Design conditions`, `## Exit signals` (a table: signal, the observation that detects it, the response), `## Minimal-risk condition` (stop, report, hand to the owner), and `## Ties` (how this pack binds `boundaries`, `escalation_trigger` and the human gate). Title line names `__NAME__`.
2. **`ecosystem-manifest-template.md`** - frontmatter with `status: draft`; `## 0. Original request` (the owner's words verbatim, immutable); `## Component inventory` (columns include `Work class` and `S#`); `## Design decisions` (columns include `Rationale`); `## Fitness criteria` (the patterns that judge fitness for purpose); `## Budget`; `## Rollback`; `## Words of record`.
3. **`ecosystem-handoff-template.md`** - headings in this order: `## 1. Summary`, `## 2. Gate status`, `## 3. Manifest diff`, `## 4. Verification results`, `## 5. Ledger`, `## 6. Budget`, `## 7. Open risks`, `## 8. Observation`, `## 9. Items awaiting a human order`, `## 10. Proposed atomic commits`. Section 10 says the commits are proposals and no agent executes them.
4. **`work-classes-pack-template.md`** - the four classes as a table with rows `**S**`, `**M**`, `**L**`, `**IRREVERSIBLE**`; the resume test; the six high-risk items numbered 1 to 6; the intent chain written `L1 -> S# -> A# -> dod_rows -> verdict`; the three layers of done named `Conformance`, `Independent verdict`, `Observation`; "every irreversible action is gated per action, whatever the class"; "nobody audits their own work". It restates the rules; it does not cite hub files.
5. **`agent-spec-template.md`** - add a `Rationale` element per design decision (a subsection or table under the identity or boundaries section); in the HITL gates section add the lossless gate relay (options and a child's words relayed whole, never summarized, reordered, merged or omitted) and the read-back rule (every write to the ledger, a spec or the manifest is read back before it counts as done). Additions only.
6. **`SKILL.md`** - add one row per new asset to the assets table (the one listing `assets/agent-spec-template.md`). Additions only.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | each new template exists with the headings, columns and literals of section 2 items 1 to 4 | `planning/paradigm-convergence/checks/HUB-AGT-841.py` A1 |
| A2 | S2 | the four new templates are ASCII only, contain `__NAME__` at least once and no other `__UPPER__` token, and contain no `../`, `spawn-contract`, `ecosystems/` or `agentic/` | same, A2 |
| A3 | S3 | `agent-spec-template.md` contains `Rationale`, `lossless` and `read back` (or `read-back`); every baseline line of it and of `SKILL.md` is still present; no new non-ASCII line; `loop_auditor.py --json` score of the template is not lower than at baseline; `SKILL.md` names the four new assets | same, A3 |
| A4 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after HUB-ARC-842a) | same, A4 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-841.py
```

Proven FAIL before the change (stored at `audits/HUB-AGT-841-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `parent (dispatch)`: the templates run when the scaffolder renders them, observed in HUB-TLG-841 |

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-AGT-841.py --child` (A4 skipped; decision D-ESC-1). Declare `success_predicate` only if that exits 0 AND `deviations` is empty; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. End the report with the envelope in a fenced json block. Run Python with `-B`.

## 4. Rollback

The two existing files are copied with sha256 under `planning/paradigm-convergence/baseline-w4/`. Rollback is copying them back, deleting the four new files and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | Template text and the standard drift apart | MEDIUM | A1 checks the standard's names; HUB-SEC-841 compares them |
| R2 | The scaffolder needs a token the templates do not carry | LOW | HUB-TLG-841 renders these files unchanged except `__NAME__` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-09 | Issued |

## 7. Closure

Filled at `done`.

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | the four templates themselves; their rendering is guarded by `tests/test_ecosystem_scaffolder.py` (HUB-TLG-841); their content against `standards/ecosystem-standard.md` by no test (HUB-SEC-841 reads it) |
| S2 | test | `tests/test_ecosystem_scaffolder.py` (no `../`, `spawn-contract`, `ecosystems/` or `agentic/` in any generated file: HUB-TLG-842, amendment A-W4-1; before it only `../../` was guarded, SEC841-10) |
| S3 | template | `skills/agentic-system-architect/assets/agent-spec-template.md` sections 1 and 7; not guarded by a test |
