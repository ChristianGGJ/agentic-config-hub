---
name: "exit-condition-taxonomy-context"
version: "1.0.0"
description: "The six canonical loop exit-condition types with the concrete thresholds every agent in this ecosystem must declare."
type: "context"
---

> READ-ONLY GROUND TRUTH. This pack is the single source of truth for loop exit conditions in the
> godot-game-team ecosystem. Every agent file references it when declaring its own Exit Conditions
> table. Where an agent restates a threshold that disagrees with this pack, **this pack wins**.

## Purpose

Every autonomous loop in this ecosystem declares its exit conditions from the six canonical types
below. A loop with no declared exit condition is UNSAFE-FOR-AUTONOMY and never ships.

## The six canonical types

| Type | Fires when | Concrete default in this ecosystem |
|------|-----------|-----------------------------------|
| `max_iterations` | Hard cap on loop count reached | 3 self-review/remediation cycles per work item; 3 audit cycles per artifact |
| `no_progress` | Consecutive iterations without measurable state change | 2 consecutive iterations with the same failing checks and no new resolved files -> stop and report |
| `oscillation` | The loop revisits previously seen states | Same A-B-A-B decision within a window of 4, or one artifact bounced between two roles twice -> stop and escalate |
| `budget` | A declared per-task ceiling is exhausted | Declared before the task starts: default **40 tool calls** and **15 minutes** wall-clock per work item; profiling captures declare their own |
| `success_predicate` | The verifiable done-condition is met | Every acceptance criterion in the spec passes AND every applicable `definition-of-done.md` row is reported PASS |
| `escalation_trigger` | A condition needing human judgment appears | A Red Line hit, a gated file required, ambiguous or conflicting requirements, potential player-data loss, or `max_iterations` reached -> hand control to the named contact |

## Rules

1. Every loop declares at least one exit condition drawn from exactly these six names.
2. `max_iterations` is a hard cap. Reaching it does not restart the loop with a new counter; it
   fires `escalation_trigger`.
3. `no_progress` compares **measurable** state: failing check ids, file count, score. "Feels closer"
   is not progress.
4. `oscillation` never resets its counter through a rephrase of the same two options.
5. `budget` is declared **before** the loop starts. An undeclared budget means the loop is unbounded
   in cost, which is itself a defect.
6. `success_predicate` is machine-checkable or the loop cannot know it is done. Acceptance criteria
   that are not checkable are rewritten before work starts (see `work-item-and-spec-format.md`).
7. `escalation_trigger` names a contact: `godot-tech-lead` for craft and scope, `human-reviewer` for
   gates, Red Lines, and anything touching player data.
8. Firing an exit condition is reported in the handoff, including which one fired and the state at
   that moment.

## Team-scope equivalents

| Type | Team-scope definition |
|------|----------------------|
| `max_iterations` | 3 audit cycles per artifact, then the human decides |
| `no_progress` | A full team cycle closes zero work items -> stop and escalate |
| `oscillation` | The same artifact bounced between producer and auditor twice -> the human decides |
| `budget` | Declared per milestone in `PLAN.md`; the tech lead halts the team when exhausted |
| `success_predicate` | Every work item `done` and the integration audit green |
| `escalation_trigger` | Any Red Line hit or 3 failed audit cycles |

## Outcome table

| Type | Category | Outcome on firing |
|------|----------|-------------------|
| `max_iterations` | Bound | Stop the loop, escalate |
| `no_progress` | Stall detection | Stop and report the stall |
| `oscillation` | Cycle detection | Stop and escalate |
| `budget` | Resource ceiling | Abort and report what remains |
| `success_predicate` | Goal reached | Stop (success), hand off |
| `escalation_trigger` | Human judgment needed | Stop and escalate to the named contact |

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest naming
this file; every change bumps the version.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1). | cs-agentic-system-architect |
