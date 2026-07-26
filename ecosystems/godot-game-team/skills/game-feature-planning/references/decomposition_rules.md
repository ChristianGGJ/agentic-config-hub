# Decomposition Rules for Game Work

How to cut an idea into work items that a team of agents can execute in parallel, and how to know the
cut is good before anyone starts.

---

## 1. Deliverables, not activities

| Activity (rejected) | Deliverable (accepted) |
|---------------------|------------------------|
| "Work on the player" | "Player controller states implemented from the approved FSM spec" |
| "Improve performance" | "Projectiles and hit sparks pooled; 0 instantiations per frame in a T1 capture" |
| "Set up the project" | "CI runs the test suite and every static linter, and fails the build on a BLOCKING finding" |
| "Polish the game" | "Hit flash, hit stop, and screen shake wired to damage_dealt, budget unchanged" |

The test: **can the item be finished?** An activity can always absorb more time; a deliverable has an
observable end. Every item's title starts with a verb whose completion is checkable.

---

## 2. The 100% rule (and its proxy)

The sum of a milestone's items must cover its exit criterion - no more, no less. Two failure shapes:

- **Under-coverage:** the exit criterion mentions "saveable and loadable" but no item touches saving.
  `plan_dag_validator.py` rule D12 catches this by comparing the criterion's key terms against the
  milestone's task titles and criteria (a stemmed keyword proxy, not semantics - it flags candidates,
  the human confirms).
- **Over-coverage:** items exist that no exit criterion needs. They are either scope creep, or the
  criterion is understated. Both are fixed in the plan, before work starts.

---

## 3. Vertical slice first

Sequence by **risk retirement**, not by architectural layers:

1. **M0 Foundations** - the project builds, tests run, linters gate. Nothing playable, everything
   verifiable.
2. **M1 Vertical slice** - one room, one enemy, one weapon, playable end to end, on budget, saveable.
   Every subsystem is touched thinly.
3. **M2+** - breadth: more content, more systems, using patterns the slice proved.

Why: a vertical slice exposes the integration problems (input feel, save shape, frame budget) while
they are still cheap. Building all of the movement system, then all of the combat system, defers every
integration risk to the end - which is where schedules die.

---

## 4. Item sizing

| Rule | Reason |
|------|--------|
| 1-3 ideal engineering days per item | Bigger numbers hide unknowns; the cap forces the unknown into the open |
| One owner per item | Two owners means no owner, and a handoff nobody wrote down |
| One area code per item | The area determines the owner; mixed areas mean the item is two items |
| An item over the cap is decomposed, not re-estimated | "It is really 5 days" is a decomposition request |

Estimates are **ideal engineering days**: uninterrupted work by the owning agent, excluding review,
audit cycles, and gate waiting. That makes them comparable; wall-clock never is.

---

## 5. Dependencies and parallelism

```
GDT-ARC-001 (contract) ---> GDT-ARC-002 (FSM spec) ---> GDT-GPL-001 (states) ---> GDT-SAV-001 (save)
        |                                                       |
        +---> GDT-GPL-002 (health) ---> GDT-PRF-001 (pooling)   +---> GDT-QA-001 (suite)
        |                          \--> GDT-GFX-001 (flash)
        +---> GDT-TOL-001 (editor tool)
GDT-OPS-001 (CI) ------------------------------------------------> GDT-OPS-002 (export)
```

Rules:

1. An edge means "cannot start before". If the later item could start with a stub, there is no edge -
   invent the stub instead and keep the parallelism.
2. The **critical path** is the plan's real duration. `plan_dag_validator.py` prints it.
3. If the critical path is nearly the whole plan, the team is serialized: split the long chain, or
   introduce interface stubs so downstream work starts earlier.
4. Two items that will touch the same file are a **hidden dependency**. Either sequence them, or split
   the file's responsibilities first (which is usually the better design anyway).
5. Never create a cycle to express "these two need each other". That means one item, or a missing third
   item that both depend on.

---

## 6. Milestone design

A milestone needs: an id, a title, and an exit criterion that someone could **test**.

| Weak criterion | Testable criterion |
|----------------|--------------------|
| "The game is fun" | "One room playable end to end at 60 FPS on T1 with zero stutters, saveable and loadable" |
| "Systems are done" | "Every core system has a GUT suite; no placeholder logic remains (grep for TODO returns nothing in scripts/)" |
| "Ready to ship" | "Budgets green on T1 and T2, save migration proven against v1 fixtures, Windows export launches from a clean machine" |

The exit criterion is what the milestone's items must add up to - which is exactly what makes the
100%-rule check possible.

---

## 7. What belongs in the plan vs the spec

| Plan item | Spec |
|-----------|------|
| Title, area, owner, milestone | The same, in frontmatter, verbatim |
| Estimate and dependencies | Not repeated - the plan owns sequencing |
| 1-3 acceptance criteria, sketch level | The full checkable list, with commands |
| One-line risk | Risks with mitigations and a rollback plan |
| - | Affected paths, context to read, exit conditions, handoff |

The plan is the map; the spec is the contract. Duplicating spec detail into the plan makes both stale.

---

## 8. Anti-patterns

| Anti-pattern | Why it fails |
|--------------|--------------|
| Layered milestones ("all systems", then "all content") | Defers integration risk to the end |
| A single "polish" item at the end | Polish is many small deliverables, each verifiable |
| Items sized 5-10 days | Hidden unknowns; no visible progress for a week |
| "Research X" with no output artifact | Make the artifact the deliverable (an ADR, a spike report) |
| Dependencies drawn from org chart rather than technical need | Serializes work that could run in parallel |
| Acceptance criteria copied identically across items | Nobody wrote them; they will not discriminate done from not-done |
| A milestone with one giant item | The milestone is the item; drop one level |

---

## 9. Checklist before the plan gate

- [ ] Every item is a deliverable with a completable title and one owner.
- [ ] Every item is 1-3 ideal days; larger ones decomposed.
- [ ] Every milestone has a testable exit criterion, and its items cover it (D12 clean).
- [ ] Dependencies are technical, acyclic, and leave visible parallelism.
- [ ] The critical path and total effort are stated.
- [ ] Assumptions and declared exclusions are written down.
- [ ] `plan_dag_validator.py` PASS and `scope_coverage_checker.py` zero ERROR.
