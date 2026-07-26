---
name: "work-item-and-spec-format-context"
version: "1.1.0"
description: "Work-item id scheme, the canonical plan artifact shape, required spec sections, estimate and state vocabulary, and the plan-to-spec-to-test traceability rule."
type: "context"
---

> READ-ONLY GROUND TRUTH for how an idea becomes executable work. The tech lead produces artifacts
> in exactly these shapes; `plan_dag_validator.py`, `spec_validator.py`, and
> `spec_traceability_matrix.py` check them mechanically.
>
> Marked **REVIEW**: area codes, estimate unit, and milestone names are defaults the human confirms
> in the Wave 1 gate.

## Work-item ids

Format: `GDT-<AREA>-<NNN>` - fixed prefix, area code, zero-padded sequence.

| Area code | Domain | Default owner agent |
|-----------|--------|---------------------|
| `PLN` | Planning, specs, coordination | `godot-tech-lead` |
| `ARC` | Architecture, patterns, ADRs | `godot-architecture-agent` |
| `GPL` | Gameplay systems and content behavior | `godot-gameplay-agent` |
| `PRF` | Performance, memory, threading | `godot-performance-agent` |
| `GFX` | Shaders, batching, viewports, import | `godot-graphics-agent` |
| `SAV` | Save, serialization, migrations, crypto | `godot-persistence-agent` |
| `TOL` | Editor tools, plugins, gizmos | `godot-tooling-agent` |
| `QA` | Tests and testability | `godot-qa-agent` |
| `OPS` | Git/LFS, CI/CD, builds, releases | `godot-devops-agent` |

Facts:

1. Ids are **never reused** and never renumbered, including for dropped items.
2. The area code reflects the **owner**, not the topic: a shader used by gameplay is `GFX` if the
   graphics agent writes it.
3. An item that needs two owners is split into two items with a `depends_on` edge. One item, one
   owner, always.

## The plan artifact (`PLAN.md`)

`PLAN.md` carries markdown for humans plus **one fenced `json` block** as the machine-readable
plan. The JSON block is the authority; prose that contradicts it is a defect.

```json
{
  "name": "vertical-slice",
  "version": "1.0.0",
  "milestones": [
    { "id": "M1", "title": "vertical slice", "exit_criteria": "one level playable end to end at 60 FPS on T1" }
  ],
  "tasks": [
    {
      "id": "GDT-ARC-001",
      "title": "Define component contract and event bus baseline",
      "area": "ARC",
      "owner": "godot-architecture-agent",
      "milestone": "M1",
      "estimate_days": 2,
      "depends_on": [],
      "acceptance": [
        "coupling_scanner.py reports zero BLOCKING findings over scripts/",
        "signal-bus-contract.md updated and approved for every new event"
      ],
      "risk": "Pattern churn if the gameplay loop changes after this lands"
    }
  ]
}
```

Field rules:

| Field | Rule |
|-------|------|
| `id` | Matches `GDT-<AREA>-<NNN>`; unique within the plan |
| `title` | Imperative, one line, no ambiguity ("Add", "Define", "Migrate") |
| `area` | One of the area codes above; must agree with `owner` |
| `owner` | Exactly one agent name |
| `milestone` | An id declared in `milestones` |
| `estimate_days` | Integer **ideal engineering days**, 1-3. An item over 3 days is decomposed (**REVIEW** the unit and cap) |
| `depends_on` | Array of task ids in this plan. The graph must be **acyclic** and every referenced id must exist |
| `acceptance` | >= 1 entry, each **machine-checkable**: a command, a numeric threshold, or a validator verdict. "Works well" is rejected |
| `risk` | One line, or `""` when genuinely none |

Structural rules checked by `plan_dag_validator.py`:

1. No cycles; no dangling `depends_on` references; no orphan task outside every milestone.
2. Every milestone has at least one task and a testable `exit_criteria`.
3. No task without acceptance criteria; no acceptance criterion without a check.
4. Leaf coverage: the sum of a milestone's tasks must cover its `exit_criteria` (100%-rule proxy);
   an uncovered exit criterion is a finding.

## Default milestones (REVIEW)

| Id | Milestone | Exit criteria shape |
|----|-----------|---------------------|
| M0 | Foundations | Project skeleton, autoloads, conventions enforced by linters, CI green on an empty build |
| M1 | Vertical slice | One level playable end to end, on-budget on T1, saveable and loadable |
| M2 | Systems complete | Every core system shipped and tested; no placeholder logic |
| M3 | Content complete | All planned content in; only bugs and polish remain |
| M4 | Release candidate | Budgets green on all tiers, save migration proven, export matrix green, no blocking defects |

## The spec artifact (`specs/GDT-<AREA>-<NNN>.md`)

One file per work item: the frontmatter block plus **nine** fixed sections, in the order below.
`spec_validator.py` rejects a missing section, a wrong owner, an empty `Scope: Out`, or a
non-checkable acceptance criterion.

```markdown
---
id: GDT-GPL-014
title: Add dash ability with cooldown to the player controller
area: GPL
owner: godot-gameplay-agent
plan_task: GDT-GPL-014
milestone: M1
estimate_days: 2
state: approved
---

## Goal
One paragraph: the outcome, in player-observable terms.

## Context to read (Phase 1, read-only)
- context/godot-engine-facts.md
- context/signal-bus-contract.md
- context/performance-budgets.md
- (existing files the agent must read before writing)

## Scope
**In:** explicit list of behaviors and files.
**Out:** explicit list of things this item does NOT do (prevents scope creep).

## Acceptance criteria (machine-checkable)
1. `fsm_spec_validator.py specs/fsm/player.json` reports zero findings.
2. `coupling_scanner.py scripts/gd/actors/player/` reports zero BLOCKING findings.
3. GUT test `test_player_dash.gd` passes: dash consumes cooldown, cannot re-trigger during cooldown.
4. 60 s T1 capture: script budget <= 4.0 ms, zero stutters.

## Affected paths
- create: scripts/gd/states/player/dash_state.gd
- modify: scenes/actors/player_actor.tscn
- (every path the manifest may touch; anything else is out of scope)

## Verification commands
```bash
godot --headless -s res://addons/gut/gut_cmdln.gd -gtest=res://tests/integration/test_player_dash.gd -gexit
```

## Exit conditions
max_iterations 3 self-review cycles; budget 40 tool calls / 15 min; success_predicate = all
acceptance criteria pass; escalate to godot-tech-lead on ambiguity.

## Risks and rollback
Risk: dash breaks collision assumptions in tight corridors. Rollback: revert the two files listed
above; no data migration involved.

## Handoff
Report per the agent's output contract, plus the capture file path.
```

Section rules:

| Rule | Statement |
|------|-----------|
| S1 | All nine sections are present, in this order. A missing section is a contract violation and the spec is rejected without consuming an audit cycle. |
| S2 | Every acceptance criterion is a command, a numeric threshold, or a validator verdict - or it carries a leading `MANUAL:` marker declaring that a human must sign it off. An unmarked, uncheckable criterion is rejected. |
| S3 | `Affected paths` is exhaustive: a path not listed is out of scope for the implementing agent. |
| S4 | `Scope: Out` is never empty - naming what is excluded is what prevents scope creep. |
| S5 | `Context to read` names actual files that exist. |
| S6 | One spec, one owner, one plan task. |

## State vocabulary

| State | Meaning |
|-------|---------|
| `proposed` | Written, not yet approved at the plan gate |
| `approved` | Human-approved; the owner may start Phase 1 |
| `in-progress` | Owner is in Phase 4 against an approved manifest |
| `in-audit` | Delivered; the auditor holds it |
| `remediation` | Audit FAIL; back with the producer (cycle counter incremented) |
| `done` | Audit PASS and every DoD row for its change type reported |
| `dropped` | Cancelled; the id is retired and never reused |

## Traceability rule

```
plan task id  ->  spec file (frontmatter plan_task)  ->  test name containing the id  ->  handoff report
```

1. Every plan task has exactly one spec.
2. Every spec names at least one verification command; where a test exists it embeds the item id in
   its name or a header comment (`# GDT-GPL-014`).
3. `spec_traceability_matrix.py` reports gaps in either direction: a plan task without a spec, a spec
   without a plan task, a spec without a test where its change type requires one (see
   `definition-of-done.md`).
4. A handoff report cites the item id. Work without an id is not tracked and is not accepted.

## VERIFY / REVIEW list

1. **REVIEW** area codes and whether more are needed (audio, narrative, art).
2. **REVIEW** the estimate unit (ideal days) and the 3-day decomposition cap.
3. **REVIEW** milestone names and exit criteria against the actual production plan.

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest naming
this file; every change bumps the version. Changing the id scheme is a **major** bump and requires a
migration note for existing ids.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1), created by the planning/spec amendment approved at the manifest gate. | cs-agentic-system-architect |
| 1.1.0 | 2026-07-26 | Wave 2c: section count corrected to nine, and the `MANUAL:` marker added to rule S2 so a criterion needing human sign-off is declared instead of failing silently. | cs-agentic-system-architect |
