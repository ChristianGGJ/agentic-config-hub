# Behavior Tree Patterns in Godot 4

A behavior tree answers a different question than an FSM. An FSM answers "what mode am I in?"; a BT
answers "given everything true right now, what is the most important thing to do?" - re-asked every
tick. This reference covers node kinds and their tick semantics, blackboards, the idioms that keep a
tree readable, and how to debug one.

---

## 1. Tick semantics (the whole model)

Every node returns one of three statuses:

| Status | Meaning |
|--------|---------|
| `SUCCESS` | The node finished and achieved its goal |
| `FAILURE` | The node cannot achieve its goal now |
| `RUNNING` | The node needs more ticks (an in-progress action) |

The root is ticked once per decision cycle - typically from `_physics_process`, or on a timer for
expensive AI. Each composite decides what to do with its children's statuses. That is the entire
mechanism; everything else is composition.

---

## 2. Node kinds

| Kind | Children | Returns |
|------|----------|---------|
| `selector` | 2+ | First child that returns SUCCESS or RUNNING; FAILURE only if every child failed. **Priority / fallback.** |
| `sequence` | 2+ | Runs children in order; FAILURE on the first failure; SUCCESS when all succeeded. **Precondition chain.** |
| `parallel` | 2+ | Ticks all children; policy decides (all-succeed or any-succeed). Use sparingly. |
| `inverter` | exactly 1 | Flips SUCCESS <-> FAILURE; RUNNING passes through. |
| `repeater` | exactly 1 | Re-ticks the child N times or until failure. |
| `succeeder` | exactly 1 | Always SUCCESS - useful to make an optional step non-blocking. |
| `condition` | 0 | SUCCESS / FAILURE from a pure query. **No side effects.** |
| `action` | 0 | Does one thing; may return RUNNING across ticks. |

The validator enforces these arities (B2, B3, B4) because a childless selector or a leaf with children
is always a modeling mistake, not a style choice.

---

## 3. The canonical shape

```
root_selector                 (priority: first viable branch wins)
+-- flee_sequence             (highest priority)
|   +-- is_low_health         condition
|   `-- flee                  action
+-- chase_sequence
|   +-- can_see_player        condition
|   `-- chase                 action
`-- patrol                    action (the always-available fallback)
```

Read it aloud: "flee if hurt; else chase if you can see the player; else patrol." That readability IS
the value of the pattern - if the tree cannot be read aloud in one sentence per branch, it is too
clever.

Two idioms carry most AI:

1. **Guarded action** = `sequence(condition, action)`. The condition is the precondition; the action is
   the behavior.
2. **Priority list** = `selector(guarded_action_1, guarded_action_2, ..., fallback_action)`. The last
   child has no guard so the tree never returns FAILURE at the root.

---

## 4. Blackboard (shared data)

Leaves need data: the target, the last known position, the home point. That lives in a **blackboard** -
one dictionary or a small typed object owned by the tree and **injected** into each leaf.

```gdscript
# tree setup
blackboard = {
    "actor": actor,
    "target": null,
    "home": actor.global_position,
    "last_seen_at": Vector2.ZERO,
}
```

Rules:

1. Leaves read and write the blackboard; they never reach into the scene tree (`get_node`) for data.
2. Keys are declared in one place, documented in the spec's `blackboard` section, and never invented
   ad hoc by a leaf.
3. The blackboard holds **data**, not node references, with one exception: `actor` (the owner), because
   the tree's lifetime is the actor's lifetime.
4. A key written by one leaf and read by another is a coupling between them - name it and document it,
   because it is now a contract.

---

## 5. Cost control

A tree that walks 30 nodes every physics tick for 40 enemies is 1200 node visits per tick. Against the
3.0 ms physics budget in `context/performance-budgets.md`, that matters.

| Technique | Effect |
|-----------|--------|
| Tick on a timer (5-10 Hz) instead of every physics frame | Linear reduction; most AI decisions do not need 60 Hz |
| Stagger tick phases across enemies (offset by index) | Removes the spike where every enemy thinks on the same frame |
| Cache expensive conditions (line of sight, pathfinding) with a short TTL | Raycasts and path queries dominate leaf cost |
| Keep depth <= 6 (validator B10) | Depth multiplies visits per tick |
| Run RUNNING actions without re-descending the whole tree | Remember the running leaf and resume it |

The action's movement still happens every physics frame; only the **decision** is throttled. Mixing
those two rates is the standard mistake: throttled movement looks stuttery.

---

## 6. FSM or BT? (the boundary, restated)

| Signal | Answer |
|--------|--------|
| "The actor is in exactly one mode; transitions are events" | FSM |
| "Priorities are re-evaluated constantly against world state" | BT |
| "Designers need to see and reorder priorities" | BT (the tree is the document) |
| "Animation states map 1:1 to behavior" | FSM |
| "There are 20 possible behaviors but only a few are ever valid at once" | BT with guards |

A common professional combination: **BT for decisions, FSM for animation/motion.** The BT decides
"chase"; the movement FSM owns walk/run/turn transitions and their animations. Each stays small, and
neither duplicates the other. What is never acceptable is a BT leaf containing its own `if/elif` chain
over modes - that is an unvalidated FSM hiding inside a leaf (validator cannot see it; the reviewer
must).

---

## 7. Debugging a tree

Symptom-driven, in order:

| Symptom | Likely cause | Check |
|---------|--------------|-------|
| The AI never leaves the fallback | A guard condition always fails | Log each condition's status for one tick |
| The AI flips between two branches every tick | Two guards oscillate around a threshold | Add hysteresis: enter at 30% health, leave at 45% |
| An action never finishes | It returns RUNNING forever with no exit | Every RUNNING action needs a timeout or a completion predicate |
| The AI reacts a second late | Tick rate too low for the behavior | Raise the rate for that branch only, or event-drive it |
| Behavior changed after adding a branch | A new child was inserted above an existing priority | Priority order is the semantics - review child order on every edit |
| Two enemies act identically at the same instant | All ticks land on the same frame | Stagger tick phase by instance index |

Instrumentation that pays for itself: record the path of nodes visited on the last tick and expose it
in a debug overlay. "Why is it patrolling?" becomes a readable answer instead of a guess.

---

## 8. Anti-patterns

| Anti-pattern | Why it hurts |
|--------------|--------------|
| A `condition` with side effects | The tree's meaning depends on evaluation order that composites are free to change |
| An `action` that branches over other conditions | A hidden FSM; the tree no longer documents behavior |
| A `parallel` used to "run two things" without a policy | Undefined success semantics; usually two branches are wanted |
| A shared child node (one node with two parents) | Not a tree; state from one branch leaks into another (validator B9) |
| Depth 10+ | Nobody can predict the outcome; extract subtrees |
| Blackboard keys invented per leaf | Undocumented coupling; renames break silently |
| One giant tree for every enemy type | Per-type trees are smaller and testable; share leaves, not trees |

---

## 9. Checklist before handoff

- [ ] `fsm_spec_validator.py` PASS on the BT spec (`--max-depth 6`).
- [ ] Every branch reads aloud as one sentence; the last selector child is an unguarded fallback.
- [ ] Conditions are pure; actions do one thing and can report RUNNING with a timeout.
- [ ] No leaf contains a decision tree of its own.
- [ ] Blackboard keys are declared in the spec and written by exactly one owner.
- [ ] Decision tick rate is declared and staggered across instances; movement stays per-physics-frame.
- [ ] A test exists per leaf and per priority path.
