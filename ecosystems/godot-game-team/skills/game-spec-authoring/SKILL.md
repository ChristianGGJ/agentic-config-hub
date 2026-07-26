---
name: "game-spec-authoring"
description: "Use when an approved plan item must become an executable contract for an agent: writing the nine-section spec (goal, context, scope in/out, machine-checkable acceptance criteria, affected paths, verification commands, exit conditions, risks and rollback, handoff), rewriting vague criteria into commands or thresholds, or checking specs and their plan-to-spec-to-test traceability with spec_validator.py and spec_traceability_matrix.py."
---

# Game Spec Authoring (plan -> executable contract)

## Overview

A plan item says *what* and *who*. A spec says exactly what "done" means, which files may be touched,
which commands prove it, and when to stop trying. It is the contract an autonomous agent executes
against - and every ambiguity left in it becomes a deviation, a scope creep, or an audit failure.

This skill owns **plan item -> spec**, plus the traceability that keeps plan, spec, and test aligned.
Producing the plan is the planning skill's job; executing the spec belongs to the owning pod agent.

## The nine sections (all mandatory, in order)

| # | Section | What makes it correct |
|---|---------|-----------------------|
| 1 | **Goal** | One paragraph, player-observable outcome. Not implementation. |
| 2 | **Context to read** | Files the agent must read in Phase 1. They must exist. |
| 3 | **Scope** | `In:` behaviors and files. `Out:` never empty - that is what stops creep. |
| 4 | **Acceptance criteria** | Numbered, each a command, a threshold, a validator verdict, or marked `MANUAL:`. |
| 5 | **Affected paths** | Exhaustive `create:` / `modify:` / `delete:` list. Anything unlisted is out of scope. |
| 6 | **Verification commands** | A fenced block the agent and CI both run, verbatim. |
| 7 | **Exit conditions** | `max_iterations`, `no_progress`, `oscillation`, `budget`, `success_predicate`, escalation target. |
| 8 | **Risks and rollback** | Named risks with mitigations, and how to undo the change completely. |
| 9 | **Handoff** | What the report must contain, and who receives it next. |

Frontmatter carries `id`, `title`, `area`, `owner`, `plan_task`, `milestone`, `estimate_days`, `state`.
The filename is the id.

## Workflow 1: turn an approved plan item into a spec

**Goal:** a contract that two different agents would execute identically.

1. **Phase 1 (read-only)** - read the plan item, `context/work-item-and-spec-format.md`,
   `context/definition-of-done.md` (which DoD rows apply to this change type), and the area's own
   context pack.
2. Copy `assets/spec-template.md` to `specs/GDT-<AREA>-<NNN>.md`; fill the frontmatter from the plan
   item verbatim (id, owner, milestone, estimate must match - the matrix tool checks it).
3. Write **Scope: Out first**. It is easier to say what a task is not, and it is what prevents the
   agent from wandering.
4. Convert every plan acceptance criterion into a **checkable** one:

   | Vague | Checkable |
   |-------|-----------|
   | "the code is clean" | `coupling_scanner.py <paths>` reports zero BLOCKING findings |
   | "it performs well" | 60 s T1 capture: script p99 <= 4.0 ms, zero stutters |
   | "saves work" | GUT test loads the v1 fixture and asserts the migrated payload |
   | "no regressions" | the existing suite passes headless with a non-zero exit on failure |
   | "a designer likes it" | `MANUAL:` a designer plays the room and reports no stuck state |

   Anything a machine truly cannot settle keeps the `MANUAL:` marker. Declaring it is honest; leaving
   it vague is not.
5. List **every** path the work may touch. Discovering a missing one mid-implementation returns the
   item to MANIFEST (Phase 2) - by design.
6. Copy the exact verification commands into the fenced block, with real paths.
7. Validate:

   ```bash
   python scripts/spec_validator.py specs/ --project-root .
   ```

8. **Verify:** validator PASS, and the spec's frontmatter agrees with the plan (next workflow).

## Workflow 2: keep plan, specs, and tests in agreement

**Goal:** no orphan work and no unverified spec.

1. Build the matrix:

   ```bash
   python scripts/spec_traceability_matrix.py --plan PLAN.md --specs specs/ --tests tests/
   ```

2. Read the two coverage numbers: tasks specced, and tasks tested. Both should reach 100% before a
   milestone closes.
3. Fix what it reports: a planned task with no spec (X1), a spec pointing at a non-existent task (X2),
   two specs for one task (X3), a spec with no test naming its id (X4), a test naming an unknown id
   (X5), and metadata drift in milestone or owner (X6/X7).
4. Make tests traceable: put the item id in the test filename or a header comment
   (`# GDT-GPL-001 - covers the player state machine`). That one line is what makes coverage
   measurable instead of asserted.
5. Before declaring an item `done`, check X8: a spec marked done while a dependency is not is a lie the
   matrix catches.
6. **Verify:** matrix PASS with `--require-tests` for every change type whose DoD demands a test.

## Workflow 3: reject a malformed handoff without burning an audit cycle

**Goal:** protect the audit budget from contract violations.

1. Run the validator on the spec before any work starts. A spec missing a required field is rejected
   **on sight** - it does not consume one of the three audit cycles
   (`context/exit-condition-taxonomy.md`).
2. Report which rule failed (V1-V14) and return it to the author.
3. Two malformed specs from the same role escalate to the human.
4. **Verify:** the corrected spec passes, and the audit cycle counter is untouched.

## Rule reference

**`spec_validator.py`** (V1-V14): missing/unparseable frontmatter, missing required key, bad id or
filename, invalid state, non-canonical owner, missing section, out-of-order sections, no acceptance
items, uncheckable criterion without `MANUAL:`, empty `Scope: Out`, no affected paths, no fenced
verification block, incomplete exit conditions, and a `Context to read` file that does not exist.

**`spec_traceability_matrix.py`** (X1-X8): task without a spec, spec without a task, duplicate specs
per task, spec without a test, test with an unknown id, milestone drift, owner drift, and a done spec
with an unfinished dependency.

## Tools

```bash
python scripts/spec_validator.py --help
python scripts/spec_validator.py specs/ --project-root . --json | python -m json.tool > /dev/null
python scripts/spec_traceability_matrix.py --plan PLAN.md --specs specs/ --tests tests/ --require-tests
```

## References

| File | Contents |
|------|----------|
| `references/spec_authoring_rules.md` | Each section in depth, the vague-to-checkable conversion catalog, scope-out discipline, rollback design, and how exit conditions are chosen per change type |
| `references/traceability_and_states.md` | The state machine of a work item, who may change what, the plan-spec-test chain, audit-cycle accounting, and the rejection rule |

## Assets

| File | Use |
|------|-----|
| `assets/spec-template.md` | The blank nine-section contract with inline guidance |
| `assets/GDT-GPL-001.example.md` | A worked spec (7 criteria, 1 declared MANUAL) - passes the validator with zero findings |

## Anti-patterns this skill refuses to produce

- An acceptance criterion nobody can settle ("it feels responsive") and that is not marked `MANUAL:`.
- An empty `Scope: Out`.
- A partial `Affected paths` list, which turns every discovery into an unapproved write.
- Verification "commands" written in prose instead of a fenced block.
- A spec whose frontmatter disagrees with the plan item it claims.
- A spec with no exit conditions, so the agent has no stopping rule.
- Two specs for one plan task, or a spec for work that no plan task covers.
- Marking an item `done` because the code was written rather than because the criteria passed.

## Success criteria

1. `spec_validator.py` reports **PASS** with zero ERROR for every file in `specs/`.
2. `spec_traceability_matrix.py` reports **PASS**: 100% of plan tasks specced, and every spec verified
   by a test where its change type requires one.
3. Every criterion is a command, a threshold, a validator verdict, or an explicit `MANUAL:`.
4. Every spec names its exit conditions and its escalation target.
5. No audit cycle was consumed by a malformed spec.
