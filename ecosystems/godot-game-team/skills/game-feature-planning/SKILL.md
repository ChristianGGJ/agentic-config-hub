---
name: "game-feature-planning"
description: "Use when a user's game idea must become an executable plan: running a bounded elicitation loop over a vague brief, decomposing a feature or milestone into owned work items with dependencies, sizing and sequencing them into a DAG with a critical path, detecting forgotten concern domains (input, save migration, accessibility, build, exclusions), or validating a PLAN.md with plan_dag_validator.py before any spec is written."
---

# Game Feature Planning (idea -> plan)

## Overview

A user's idea is a sentence: *"a 2D action game where one hit kills, and it should feel snappy on my
old laptop."* A plan is a DAG of owned, sized, checkable work items whose completion is verifiable.
Everything between those two things is this skill.

Two failure modes it exists to prevent:

1. **Inventing requirements.** The brief did not say how many enemies per room, so the plan must ask
   or record an assumption - never quietly decide.
2. **Forgetting domains.** No brief mentions save migration, input remapping, accessibility, or the
   build pipeline. They are discovered at the worst possible moment unless something checks for them.

This skill owns **idea -> plan**. Turning a plan item into an executable contract is the
spec-authoring skill; running the team is the tech lead's workflow.

## Workflow 1: elicit until saturation, then stop

**Goal:** enough ground truth to plan, with the unknowns named rather than guessed.

1. **Phase 1 (read-only)** - read the brief, plus `context/work-item-and-spec-format.md` (ids,
   milestones, estimate unit) and `context/performance-budgets.md` (what "snappy" has to mean).
2. Run the **coverage check first**, before asking anything:

   ```bash
   python scripts/scope_coverage_checker.py brief.md
   ```

   It reports which required domains the brief never mentions, and which prerequisites its own words
   imply (a leaderboard implies data handling; a checkpoint implies save migration).
3. Ask questions **in batches of at most 5**, highest-impact first: the ones whose answer changes the
   plan's shape (platform, target hardware, save model, content volume). Never ask what the brief
   already answers - that is what the coverage report is for.
4. Stop at **saturation**: a full batch that produces no change to the plan's shape. Remaining unknowns
   become recorded assumptions, not more questions.
5. Write the **assumptions** and the **declared exclusions** into the plan. A missing domain is a
   defect; a declared exclusion is a decision, and the checker distinguishes them.
6. **Verify:** the coverage checker reports zero ERROR (every required domain covered or excluded).

Bounded loop: **maximum 3 question batches**. Hitting the cap means the idea is not ready to plan, and
that is escalated to the human rather than papered over with assumptions.

## Workflow 2: decompose into a validated DAG

**Goal:** a `PLAN.md` whose JSON block passes the validator.

1. Choose **milestones** first, from `context/work-item-and-spec-format.md` (M0 Foundations,
   M1 Vertical slice, ...). Each needs a **testable** exit criterion.
2. Decompose each milestone into work items that are **deliverable-oriented** ("player controller
   states implemented"), never activity-oriented ("work on the player").
3. For each item, fill: `id` (`GDT-<AREA>-<NNN>`), `owner` (one agent, canonical for the area),
   `estimate_days` (1-3; over 3 means decompose), `depends_on`, `acceptance` (machine-checkable, or
   marked `MANUAL:`), `risk`.
4. Sequence: dependencies point from prerequisite to dependent, and the graph stays acyclic.
5. Validate:

   ```bash
   python scripts/plan_dag_validator.py PLAN.md --max-estimate 3
   ```

   It reports id/owner defects, dangling and cyclic dependencies, milestones with no tasks,
   non-checkable criteria, and the **critical path** with a day count.
6. Read the critical path out loud. If it is one long chain, the plan has no parallelism and the team
   cannot work concurrently - re-decompose.
7. **HUMAN GATE:** the plan is approved before any spec is written. No approval, no specs.
8. **Verify:** validator PASS, coverage checker zero ERROR, and the critical path plus total effort
   stated in the handoff.

## Workflow 3: replan when reality lands

**Goal:** absorb a slip without silently moving the deadline.

1. Update the affected items' `estimate_days` and, if scope changed, their `acceptance`.
2. Re-run the validator: the new critical path is the honest new duration.
3. Classify the impact:

   | Situation | Action |
   |-----------|--------|
   | Slack absorbs it (critical path unchanged) | **ABSORB** - record it, keep going |
   | Critical path grew, milestone date matters | **COMPRESS** - cut declared scope, or parallelize by splitting an item |
   | Neither works | **ESCALATE** - the human decides between date, scope, and quality |

4. Never resolve a slip by deleting acceptance criteria. That converts a schedule problem into a
   quality problem and hides it.
5. **Verify:** validator PASS after the edit, and the decision (ABSORB / COMPRESS / ESCALATE) recorded
   in the plan's change log.

## Rule reference

**`plan_dag_validator.py`** (D1-D13): malformed plan or task, duplicate id, bad id format, area/owner
mismatch, dangling dependency, cycle, unknown milestone, empty milestone, vague exit criterion,
non-checkable acceptance criterion, estimate over the cap, uncovered exit-criterion terms
(100%-rule proxy), and a task whose every criterion is `MANUAL:`.

**`scope_coverage_checker.py`** (C1-C5): missing required domain, missing implied prerequisite, absent
optional domain, thin single-mention coverage, and terms that appear **only** inside declared
exclusions (a decision, not a gap).

Required domains checked: core loop, input, platforms, performance target, art pipeline, audio, save
and persistence, UI/UX, accessibility, testing, build/CI, declared exclusions. Conditional
prerequisites: online -> data handling and privacy; multiplayer -> determinism and latency; save ->
migration story; purchases -> legal and storefront; user content -> moderation; kids -> age rating;
controller -> remapping.

## Tools

```bash
python scripts/plan_dag_validator.py --help
python scripts/plan_dag_validator.py PLAN.md --json | python -m json.tool > /dev/null
python scripts/scope_coverage_checker.py brief.md PLAN.md --lenient
python scripts/scope_coverage_checker.py --text "one hit kills, snappy on an old laptop"
```

## References

| File | Contents |
|------|----------|
| `references/decomposition_rules.md` | Deliverable-vs-activity decomposition, the 100% rule, vertical-slice-first sequencing, estimate discipline, parallelism, milestone design, and the anti-patterns |
| `references/elicitation_and_risk.md` | The bounded question loop with saturation and caps, question priority, assumption records, premortem method, and the risk register that feeds the plan |

## Assets

| File | Use |
|------|-----|
| `assets/PLAN.example.md` | A worked plan: 11 tasks, 2 milestones, declared exclusions - passes both tools with zero findings |
| `assets/idea-brief.template.md` | The intake form: what the human fills in before planning starts |

## Anti-patterns this skill refuses to produce

- A plan whose tasks are activities ("work on combat") instead of deliverables.
- An acceptance criterion that no command or threshold can settle, and that is not marked `MANUAL:`.
- A task with two owners, or an owner who is not the canonical agent for its area.
- A dependency chain with no parallelism, which makes a team of nine agents serial.
- Estimates over the decomposition cap, which hide unknowns inside one big number.
- Requirements the brief never stated, invented so the plan looks complete.
- A milestone whose exit criterion cannot be tested ("the game feels good").
- Specs written before the plan passed its HUMAN GATE.

## Success criteria

1. `plan_dag_validator.py` reports **PASS** with zero ERROR for `PLAN.md`.
2. `scope_coverage_checker.py` reports **zero ERROR**: every required domain is covered or explicitly
   excluded, and every implied prerequisite is addressed.
3. Every task has one canonical owner, an estimate within the cap, and at least one checkable
   criterion.
4. The critical path and total effort are stated, and the plan shows real parallelism.
5. The human approved the plan at the gate before any spec existed.
