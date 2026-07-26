---
id: GDT-AAA-000
title: <imperative one-line title, copied from the plan item>
area: AAA
owner: <canonical agent for the area>
plan_task: GDT-AAA-000
milestone: M0
estimate_days: 1
state: proposed
---

# GDT-AAA-000 - <short name>

TEMPLATE: copy to `specs/GDT-<AREA>-<NNN>.md` (the filename is the id). Keep all nine
sections, in this order. Delete the guidance lines in angle brackets as you fill them.
Validate with `spec_validator.py` before assigning the item.

## Goal

<One paragraph. The outcome in player- or developer-observable terms, not the
implementation. If you cannot state the outcome, the plan item is not ready to be a spec.>

## Context to read (Phase 1, read-only)

<Files the owning agent must read before writing anything. They must exist - the validator
checks with --project-root. Always include the area's context pack.>

- context/godot-engine-facts.md
- context/project-structure-conventions.md
- context/definition-of-done.md
- <the area pack: performance-budgets / render-pipeline-facts / save-format-spec / ...>

## Scope

**In:** <the behaviors and files this item delivers.>

**Out:** <what this item explicitly does NOT do. NEVER empty - this is the line that stops
scope creep, and the validator rejects an empty Out.>

## Acceptance criteria (machine-checkable)

<Numbered. Each one is a command, a numeric threshold, or a validator verdict. A criterion a
machine truly cannot settle keeps a leading "MANUAL:" marker - declaring it is honest,
leaving it vague is not. Include the DoD rows that apply to this change type
(context/definition-of-done.md).>

1. `<tool>.py <paths>` reports zero BLOCKING findings.
2. GUT test `<test_file>.gd` passes and covers <the behavior>.
3. 60 s T1 capture: <category> p99 <= <ms> ms and zero stutters.
4. MANUAL: <what a human must observe, and what "good" looks like>.

## Affected paths

<Exhaustive. Anything not listed is out of scope; discovering a needed extra file returns
this item to MANIFEST (Phase 2) rather than being added silently.>

- create: <path>
- modify: <path>
- delete: <path, if any>

## Verification commands

<The exact commands, with real paths. The agent and CI run these verbatim.>

```bash
python skills/<skill>/scripts/<tool>.py <paths>
godot --headless -s res://addons/gut/gut_cmdln.gd -gtest=res://tests/integration/<test>.gd -gexit
```

## Exit conditions

<All six canonical types with concrete values; thresholds default to
context/exit-condition-taxonomy.md.>

- `max_iterations`: 3 self-review-and-fix cycles, then escalate.
- `no_progress`: 2 consecutive cycles with the same failing checks -> stop and report.
- `oscillation`: the same A-B-A-B fix pattern within a window of 4 -> stop and escalate.
- `budget`: <N> tool calls / <N> minutes wall-clock for this item.
- `success_predicate`: every acceptance criterion above passes.
- `escalation_trigger`: ambiguity, a gated file, or the cap above -> escalate to
  godot-tech-lead (human-reviewer for gate decisions and anything touching player data).

## Risks and rollback

**Risk:** <what could go wrong.> Mitigation: <what reduces it.>

**Rollback:** <exactly how to undo this change: which files to delete, which to git checkout,
whether any data migration is involved. If a rollback is not possible, say so - that makes
this item irreversible and it needs a HUMAN GATE before Phase 4.>

## Handoff

<What the report must contain, and who receives it. Default: the agent output contract
(manifest diff with empty deviations, every criterion's result, exit condition reached, open
risks), then the adversarial audit by godot-code-auditor.>
