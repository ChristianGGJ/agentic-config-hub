---
name: "godot-state-machines"
description: "Use when a Godot 4 actor or AI needs explicit behavior over time: replacing chained if/else or boolean flags (is_attacking, can_move) with a finite state machine, designing player states (idle/walk/jump/attack/hurt/dead), building enemy AI as a behavior tree, choosing between an FSM and a BT, splitting an overgrown FSM into a hierarchy, or validating a state/behavior spec with fsm_spec_validator.py before implementing it."
---

# State Machines and Behavior Trees for Godot 4

## Overview

Behavior over time is the second-largest source of spaghetti after node coupling. It starts with two
booleans (`is_attacking`, `can_move`), grows a third (`is_stunned`), and by the fifth the code is a
truth table nobody can read - and combinations exist that were never intended (attacking while dead
while stunned).

An FSM makes the truth table explicit and **finite**: one active state, declared transitions, illegal
combinations impossible by construction. A behavior tree makes *decision priority* explicit: try to
flee, else chase, else patrol - re-evaluated every tick.

This skill owns **when behavior changes and what is legal**. It does not own capability containers
(the component skill) or wiring (the decoupled-architecture skill).

## When to use which

| Situation | Use | Why |
|-----------|-----|-----|
| An actor is in exactly one mode at a time (idle / walk / jump / attack / hurt / dead) | **FSM** | One active state; transitions are the contract |
| Behavior is a **priority list** re-evaluated every tick (flee > chase > patrol) | **Behavior tree** | Priority and fallback are the structure |
| Two independent dimensions change at once (movement mode AND weapon mode) | **Two FSMs**, one per dimension | One FSM per orthogonal concern; never a product of both |
| 12+ states with families that share transitions (all grounded states can jump) | **Hierarchical FSM** | Parent state owns the shared transitions |
| A long scripted sequence (cutscene, tutorial step) | Neither - a sequence/tween or a workflow | A cutscene is a script, not a state graph |
| One boolean, one behavior change, no interactions | Neither - a boolean is fine | An FSM for one bit is ceremony |

The trigger to introduce an FSM: **the third boolean, or the first illegal combination found in a bug
report.**

## Workflow 1: design an FSM (spec first, code second)

**Goal:** a validated state graph before any node exists.

1. **Phase 1 (read-only)** - read `context/godot-engine-facts.md` (lifecycle, `_physics_process`
   semantics) and the actor's existing script.
2. List the **modes** the actor can be in. Each mode is a state; each state has an id.
3. For every state, list its **outgoing transitions** as `(trigger, guard, target)`. A trigger is an
   event (`jump_pressed`, `damaged`, `animation_finished`); a guard is a boolean condition
   (`is_on_floor`, `health_le_zero`).
4. Mark end states `"terminal": true` (usually `dead`). Everything else must have a way out **and** a
   path back to the initial state.
5. Write the spec to `specs/fsm/<actor>.json` using `assets/fsm-spec.example.json` as the shape.
6. **Validate before implementing:**

   ```bash
   python scripts/fsm_spec_validator.py specs/fsm/player.json --max-states 12
   ```

   Expected: `VERDICT: PASS`. Fix every ERROR on paper - unreachable states and nondeterministic
   triggers are far cheaper to fix here than after five scripts exist.
7. Implement with `assets/state_machine.gd` + `assets/state.gd`: one script per state, named exactly
   after its spec id.
8. **Verify:** the validator still passes, and a GUT test drives each transition at least once.

## Workflow 2: design a behavior tree for AI

**Goal:** priority-ordered AI whose decisions are inspectable.

1. Write the priority list in plain words, highest first: "flee when hurt, else chase when the player
   is visible, else patrol".
2. Translate: each priority is a child of a **selector** (first child that succeeds wins). A priority
   with preconditions is a **sequence** (`condition` then `action`).
3. Keep leaves dumb: a `condition` answers a question, an `action` does one thing and reports
   success/failure/running. Leaves never contain their own `if` chains - that is a hidden FSM.
4. Write `specs/bt/<actor>.json` from `assets/bt-spec.example.json` and validate:

   ```bash
   python scripts/fsm_spec_validator.py specs/bt/goblin.json --max-depth 6
   ```

5. Implement with `assets/bt_nodes.gd`. The blackboard (shared data) is injected, never fetched with a
   path lookup.
6. **Verify:** validator PASS, plus a test per leaf and one test per priority path.

## Workflow 3: split an overgrown FSM

**Goal:** stop transition duplication without changing behavior.

1. Run the validator; `F11` (state count over `--max-states`) is the signal.
2. Group states into families that share transitions ("grounded": idle/walk/crouch; "airborne":
   jump/fall; "reacting": hurt/stunned).
3. Give each family a **parent state** that owns the shared transitions (`damaged -> hurt` applies to
   every grounded child once, not five times).
4. Rewrite the spec with the parent states, re-validate, then move scripts under the new parents.
5. **Verify:** the validator passes with fewer transitions than before, and every existing test still
   passes - a split is a refactor, not a redesign.

## FSM rules the validator enforces

| Rule | Finding | Severity | Meaning |
|------|---------|----------|---------|
| F1 | Malformed spec | ERROR | Missing `name` / `initial` / `states`, or a state without an id |
| F2 | Duplicate state id | ERROR | Ids are the contract |
| F3 | `initial` not declared | ERROR | The machine has no entry point |
| F4 | Transition to unknown state | ERROR | Typo or missing state |
| F5 | Unreachable state | ERROR | Dead code that will never run |
| F6 | Dead end (no exit, not terminal) | ERROR | The actor gets stuck forever |
| F7 | Nondeterminism | ERROR | Two transitions share a trigger without distinguishing guards |
| F8 | Trap (no path back to initial) | WARN | Usually a missing recovery transition |
| F9 | No `on_enter` / `on_exit` | WARN | Entry/exit effects are implicit and drift |
| F10 | Self-transition without a guard | WARN | Re-enters the state every tick |
| F11 | State count over the threshold | WARN | Time for a hierarchy |

Behavior-tree rules B1-B11 cover unknown kinds, childless composites, leaves with children,
decorators without exactly one child, unknown or shared children (a tree node has one parent), cycles,
unreachable nodes, excessive depth, and single-child composites.

## Implementation rules (non-negotiable)

1. **One active state.** The machine holds `current_state`; nothing else tracks mode. A boolean that
   duplicates state (`is_attacking`) is deleted, not kept in sync.
2. **Transitions are declared, not scattered.** A state requests a change
   (`transition_requested.emit("walk")`); the machine performs it. A state never assigns the machine's
   current state directly.
3. **`on_enter` / `on_exit` own the side effects** - animation, collision layers, timers. Symmetry is
   the rule: whatever `on_enter` turns on, `on_exit` turns off.
4. **Physics work lives in the state's `physics_update(delta)`**, called by the machine from
   `_physics_process`. No state runs its own `_physics_process`.
5. **The spec is the source of truth.** A transition that exists in code but not in the spec is a
   defect; the spec is updated first, re-validated, then implemented.
6. **States are injected, not found.** The machine receives its states as children or exported
   references - no `get_node("States/Idle")` (rule C5 of the coupling scanner).
7. **Behavior-tree leaves are pure**: a `condition` has no side effects; an `action` has no branching
   over other conditions.

## Tools

| Tool | Purpose |
|------|---------|
| `scripts/fsm_spec_validator.py` | Validate an FSM or BT JSON spec (F1-F11 / B1-B11); prints the full transition table; `--json` for CI |

```bash
python scripts/fsm_spec_validator.py --help
python scripts/fsm_spec_validator.py specs/fsm/player.json
python scripts/fsm_spec_validator.py specs/bt/goblin.json --fail-on any --json
```

## References

| File | Contents |
|------|----------|
| `references/fsm_patterns.md` | Node-based vs class-based FSMs, hierarchical states, transition tables, animation coupling, common state catalogs, migration from boolean soup |
| `references/behavior_tree_patterns.md` | Node kinds and tick semantics, blackboards, selector/sequence idioms, FSM-vs-BT boundary, debugging a tree |

## Assets

| File | Use |
|------|-----|
| `assets/state_machine.gd` | The machine: owns the current state, performs transitions, forwards updates |
| `assets/state.gd` | Base state: `enter` / `exit` / `update` / `physics_update` / `handle_input` contract |
| `assets/bt_nodes.gd` | Behavior-tree node kinds (selector, sequence, inverter, condition, action) with tick semantics |
| `assets/fsm-spec.example.json` | A validated 6-state player FSM (passes the validator) |
| `assets/bt-spec.example.json` | A validated goblin behavior tree (passes the validator) |

## Anti-patterns this skill refuses to produce

- Booleans that encode mode (`is_attacking`, `can_move`) alongside a state machine.
- A state that sets the machine's `current_state` directly, bypassing the transition path.
- A chained `if/elif` over three or more mode booleans inside `_physics_process`.
- A state graph with a dead end that is not terminal - the actor freezes and the bug looks random.
- Two transitions from one state on the same trigger with no guard (last-one-wins nondeterminism).
- A BT leaf that contains a nested decision tree (a hidden, unvalidated FSM).
- Code whose transitions do not match the committed spec.

## Success criteria

1. `fsm_spec_validator.py` reports **PASS** for every spec in `specs/fsm/` and `specs/bt/`.
2. Zero mode booleans remain for any actor that has a machine.
3. Every state id in the spec has exactly one script named after it, and vice versa.
4. A GUT test exercises every transition (FSM) or every priority path (BT) at least once.
