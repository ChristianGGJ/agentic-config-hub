---
name: "godot-component-architecture"
description: "Use when an actor script in Godot 4 is growing into a god object: splitting behavior into component nodes (HealthComponent, HitboxComponent, HurtboxComponent, movement, ability), deciding what is a component vs a state vs a data Resource, defining a component's outward signal contract, sharing a capability across player and enemies, or linting components with component_contract_linter.py."
---

# Component Architecture for Godot 4 (Composition over Inheritance)

## Overview

The inheritance instinct - `Actor -> Character -> Enemy -> FlyingEnemy -> ExplodingFlyingEnemy` -
collapses the first time a designer asks for a destructible crate that also has hit points, or a
flying enemy that does not explode. Deep hierarchies force capabilities into ancestors that most
descendants do not want.

Composition inverts it: **capabilities are nodes you attach.** Anything that needs hit points gets a
`HealthComponent`. Anything that can be hit gets a `HurtboxComponent`. A crate, the player, and a boss
use the same two nodes, and none of them inherits from a common "damageable" base.

This skill owns **capability decomposition and the component contract**. It does not own wiring
(decoupled-architecture) or behavior over time (state-machines).

## What is and is not a component

| Thing | Pillar | Test |
|-------|--------|------|
| **Component** (`HealthComponent`) | A child node with a capability | "Would three unrelated actors want this?" |
| **State** (`Attack`) | A node under a StateMachine | "Is this a mode the actor is IN?" |
| **Data** (`CharacterStats`) | A `Resource` | "Is it values with no behavior?" |
| **Service** (`SaveService`) | An autoload | "Is it process-wide and stateless per actor?" |
| **Actor** (`player_actor.tscn`) | A scene composing components | "Does it own an identity in the game world?" |

The decisive question for a component is reuse across **unrelated** actors. `HealthComponent` passes:
player, goblin, crate. `PlayerJumpBuffer` fails - it is player-specific, so it is a state or part of
the player's movement component.

## The component contract (5 rules)

1. **One capability.** A component does one thing whose name fits in one noun. `HealthComponent`
   holds hit points; it does not also play the hurt animation.
2. **Reports outward with signals.** The component announces facts (`died`, `damaged`,
   `health_changed`); the actor decides consequences (animation, state change, knockback).
3. **Never reaches a sibling.** A component that needs another component receives it by `@export`,
   assigned in the actor scene. `get_parent().get_node("Other")` is a blocking defect (K1).
4. **Never types its parent.** `get_parent() as PlayerActor` deletes the reuse that justified the
   component (K2). The component must work under any owner.
5. **Never mutates the owner.** A component does not write `owner.speed`; it emits and the actor
   applies (K3). The actor owns its own properties.

Corollary: a correctly built component can be instantiated in a bare test scene with no actor at all.
That is the acceptance test.

## Workflow 1: decompose a god actor into components

**Goal:** an actor script that only wires and reacts, with capabilities in components.

1. **Phase 1 (read-only)** - read the actor script and
   `context/project-structure-conventions.md` (placement, naming).
2. List every responsibility in the script. Mark each: capability (component), mode (state), data
   (resource), or actor-specific glue (stays).
3. For each capability, check the reuse question. If only this actor would want it, it is not a
   component yet - leave it.
4. Extract one capability at a time:
   - New file `scripts/gd/components/<name>_component.gd`, `class_name <Name>Component`.
   - Move the fields and methods; **declare the outward signals** the actor will listen to.
   - Add `_get_configuration_warnings()` for every required `@export`.
5. In the actor scene, add the component node and wire it in the actor's `_ready()`:

   ```gdscript
   func _ready() -> void:
       health.died.connect(_on_died)
       hurtbox.hit_received.connect(_on_hit_received)
   ```

6. Delete the moved code from the actor. Two sources of truth is the defect you are removing.
7. **Verify:**

   ```bash
   python scripts/component_contract_linter.py scripts/gd/components --max-lines 150
   ```

   Expected: zero BLOCKING findings. Then run the actor's GUT tests.

## Workflow 2: author a new component

**Goal:** a capability three unrelated actors can use tomorrow.

1. Name it as a noun + `Component`, and write its **signal list first** - the signals are the public
   API, and writing them first prevents the component from reaching outward later.
2. Decide its dependencies: usually none, sometimes one other component (a hurtbox needs health).
   Declare them as `@export` with configuration warnings.
3. Decide its data: tunables that designers change go in a `Resource` (see
   `assets/character_stats.gd`), not as scattered exports.
4. Implement. Keep it under 150 lines; over that the linter asks whether it is two capabilities (K7).
5. Write a GUT test that instantiates **the component alone** - no actor, no scene - and drives its
   public methods.
6. **Verify:** linter clean, test green, and the component works under a second, unrelated actor
   (that is the reuse proof).

## Workflow 3: share a capability between player and enemies

**Goal:** one implementation, two very different owners.

1. Identify what actually differs: usually **data and reactions**, not the capability.
2. Push the differences out:
   - Data -> a `CharacterStats` resource per actor kind.
   - Reactions -> the actor's own signal handlers.
   - Behavior variants -> a state machine, not an `if is_player` branch inside the component.
3. If the component still needs `if owner_is_player`, the decomposition is wrong: that branch is the
   actor's decision, and it belongs in the actor's handler.
4. **Verify:** the component file contains zero references to any actor type (K2 clean), and both
   actors' tests pass with the same component file.

## Rule reference (component_contract_linter.py)

| Rule | Finding | Severity | Fix |
|------|---------|----------|-----|
| K1 | Sibling reach via parent/owner | BLOCKING | The actor wires the two components |
| K2 | Concrete parent typing | BLOCKING | Depend on signals or an injected reference |
| K3 | Direct mutation of parent/owner | BLOCKING | Emit; the actor applies |
| K4 | No outward signal declared | ADVISORY | Declare the facts this capability reports |
| K5 | Required export without configuration warnings | ADVISORY | Implement `_get_configuration_warnings()` |
| K6 | Missing / non-conforming `class_name` | ADVISORY | `class_name <Thing>Component` |
| K7 | Over `--max-lines` (default 150) | ADVISORY | Split: probably two capabilities |
| K8 | `get_tree()` inside a component | ADVISORY | Receive it instead of querying the world |

Suppression requires a reason on the line: `# component-ok: legacy shim, removed in GDT-ARC-004`.
Every suppression appears in the report, so the auditor sees the debt instead of losing it.

## Tools

| Tool | Purpose |
|------|---------|
| `scripts/component_contract_linter.py` | Lint component files against K1-K8; `--all` to treat every file as a component; `--json` for CI |

```bash
python scripts/component_contract_linter.py --help
python scripts/component_contract_linter.py scripts/gd/components --fail-on any
python scripts/component_contract_linter.py scripts/ --json | python -m json.tool > /dev/null
```

## References

| File | Contents |
|------|----------|
| `references/component_contracts.md` | The contract in depth, signal-API design, dependency injection between components, configuration warnings, testing a component standalone, sizing and splitting |
| `references/composition_recipes.md` | Ready decompositions: damageable actor, attacker, mover, ability user, pickup, destructible; plus the hitbox/hurtbox protocol and the data-resource pattern |

## Assets

| File | Use |
|------|-----|
| `assets/health_component.gd` | Hit points with `damaged` / `healed` / `died` / `health_changed` signals (linter-clean) |
| `assets/hurtbox_component.gd` | Area that receives hits, feeds an injected `HealthComponent`, reports `hit_received` |
| `assets/hitbox_component.gd` | Area that deals hits, talks only to `HurtboxComponent`, emits the global `damage_dealt` event |
| `assets/character_stats.gd` | Data-only `Resource` for tunables, with the shared-resource caveat documented |

## Anti-patterns this skill refuses to produce

- An actor script over ~200 lines that owns health, movement, combat, and animation.
- A component that calls `get_parent().get_node("OtherComponent")`.
- A component with `if owner is PlayerActor` anywhere.
- A component that writes to the actor's properties instead of emitting.
- An inheritance chain used to share a capability (`Enemy extends Damageable`).
- A "manager" component that coordinates other components - that is the actor's job, or a workflow.
- Tunable numbers duplicated across ten scenes instead of living in one `Resource`.

## Success criteria

1. `component_contract_linter.py` reports **zero BLOCKING** findings over `scripts/gd/components`.
2. Every component can be instantiated **alone** in a GUT test and driven through its public methods.
3. At least one component is used by two unrelated actors (the reuse proof).
4. The actor script contains wiring and reactions only - no capability implementation.
