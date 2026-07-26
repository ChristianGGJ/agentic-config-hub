# Component Contracts in Godot 4

The rules that make a component reusable, and the reasoning behind each one. A component that follows
all of them can be dropped onto an actor nobody had in mind when it was written - that is the entire
return on the pattern.

---

## 1. The signal API is the public interface

Write the signals **before** the implementation. They force the question "what does this capability
report?" and they are what keeps the component from reaching outward later.

```gdscript
class_name HealthComponent
extends Node

signal health_changed(current: int, maximum: int)   # continuous state, for HUD
signal damaged(amount: int, source_id: int)         # discrete event, for reactions
signal healed(amount: int)
signal died(source_id: int)                         # terminal fact
```

Design guidance:

| Signal kind | Shape | Consumer |
|-------------|-------|----------|
| State changed | current + maximum values | HUD, bars, AI thresholds |
| Discrete event | what happened + who caused it | animation, audio, VFX, analytics |
| Terminal fact | the final cause | state machine, drops, score |

Rules:

1. Signals report **facts**, past tense, never commands.
2. Signal payloads are values and ids - never node references (they may be freed before a listener
   runs).
3. A component emits `health_changed` on **every** change including the initial one in `_ready()`, so a
   HUD connecting later does not need a separate "give me the current value" call.
4. A component never connects to its owner's signals; the owner connects to the component's. The arrow
   points outward, always.

---

## 2. Dependencies between components

Some components legitimately need another: a hurtbox needs the health it feeds. The dependency is
**injected**, and the actor scene is where it happens.

```gdscript
class_name HurtboxComponent
extends Area2D

@export var health: HealthComponent      # assigned in the actor scene, in the inspector
```

Never:

```gdscript
# Blocking defects
var health = get_parent().get_node("HealthComponent")   # K1: sibling reach
var health = owner.health                               # K1/K3: owner internals
var player = get_parent() as PlayerActor                # K2: parent typing
```

Why the injected form wins beyond style: the component becomes testable alone (assign a double), the
dependency is visible in the inspector, and the actor is free to name and place its nodes however it
wants.

**Depth rule:** a component depends on at most one other component. If it needs three, the coordination
belongs to the actor - or the three are really one capability that was split too finely.

---

## 3. Configuration warnings: fail in the editor, not at runtime

```gdscript
func _get_configuration_warnings() -> PackedStringArray:
    var warnings: PackedStringArray = []
    if health == null:
        warnings.append("health is required: assign the actor's HealthComponent.")
    var has_shape := false
    for child in get_children():
        if child is CollisionShape2D:
            has_shape = true
            break
    if not has_shape:
        warnings.append("add a CollisionShape2D child so the hurtbox has an area.")
    return warnings
```

This is the cheapest quality mechanism in the engine: the level designer sees a yellow triangle in the
scene tree the moment the component is misconfigured, instead of a null dereference during playtest.
Every required `@export` gets a warning (rule K5), and so does every structural requirement (a shape, a
sprite).

Call `update_configuration_warnings()` from a setter when a property change can fix or break the
condition.

---

## 4. Who decides what: the reaction boundary

The most common design mistake is a component that does the reacting.

| Fact (component's job) | Reaction (actor's job) |
|------------------------|------------------------|
| `damaged` emitted | Play hurt animation, flash the sprite, apply knockback |
| `died` emitted | Transition the state machine to `Dead`, spawn drops, award score |
| `hit_received` emitted | Camera shake, hit stop, controller rumble |
| `health_changed` emitted | Update the HUD bar |

The component emitting `damaged` must not know that this actor flashes red and that one plays a crack
sound. That knowledge lives in the actor's handler:

```gdscript
# player_actor.gd
func _ready() -> void:
    health.damaged.connect(_on_damaged)
    health.died.connect(_on_died)

func _on_damaged(amount: int, source_id: int) -> void:
    sprite.material.set_shader_parameter("flash_amount", 1.0)
    state_machine.transition_to(&"Hurt", {"amount": amount})

func _on_died(_source_id: int) -> void:
    state_machine.transition_to(&"Dead")
```

If the actor's handler is trivial for every owner, that is the moment to ask whether the reaction is
actually part of the capability. Usually it is not: the crate does not flash.

---

## 5. Data belongs in a Resource

Tunables that designers change (max health, speed, damage, cooldowns) go into a `Resource`
(`assets/character_stats.gd`), not into a dozen exports across a dozen scenes.

```gdscript
@export var stats: CharacterStats

func _ready() -> void:
    _maximum = stats.max_health if stats != null else max_health
```

Two facts to respect (`context/godot-engine-facts.md`):

1. **Resources are shared references.** Two actors with the same `.tres` share one instance; writing to
   it affects both. Runtime-mutable per-instance data is `duplicate()`d or kept in the component.
2. A resource used as a **fixture** in tests is loaded from `tests/fixtures/`, never authored inline in
   the test, so the test and the game read the same shape.

---

## 6. Sizing and splitting

The linter warns over 150 lines (K7). Size is a proxy; the real signals that a component is two:

- Its name needs "and" to describe it ("health and armor and shields").
- It has two unrelated signal families with no shared state.
- Two different actors each use only half of it.
- Its test file has two `describe`-style sections that never share setup.

How to split without breaking scenes:

1. Create the second component; move the fields and methods.
2. Keep the old component's signals as-is for one step, re-emitted from the new one (a temporary
   forward), so scenes keep working.
3. Rewire the actor scenes to the new component.
4. Delete the forward. Leaving it is how a decomposition turns into two coupled components.

---

## 7. Testing a component standalone

The acceptance test for the whole pattern:

```gdscript
# tests/integration/test_health_component.gd
extends GutTest

var health: HealthComponent

func before_each() -> void:
    health = add_child_autofree(HealthComponent.new())
    health.max_health = 10
    health._ready()                                  # explicit: no scene, no actor

func test_damage_reduces_health_and_emits() -> void:
    watch_signals(health)
    var applied := health.take_damage(3, 0)
    assert_eq(applied, 3)
    assert_eq(health.get_current(), 7)
    assert_signal_emitted(health, "damaged")

func test_death_emits_once_and_clamps() -> void:
    watch_signals(health)
    health.take_damage(999, 0)
    assert_eq(health.get_current(), 0)
    assert_signal_emit_count(health, "died", 1)
    assert_eq(health.take_damage(5, 0), 0, "damage after death is ignored")
```

If this test needs an actor scene, a level, or an autoload, the component violated the contract -
whatever the linter says.

---

## 8. Checklist before handoff

- [ ] One capability; the name is a noun with no "and".
- [ ] Outward signals declared, past tense, value payloads.
- [ ] Dependencies injected with `@export`; at most one other component.
- [ ] `_get_configuration_warnings()` covers every required reference and structural requirement.
- [ ] Zero references to any actor type; zero writes to `owner` / `get_parent()`.
- [ ] Under 150 lines, or the split is justified in the change manifest.
- [ ] A GUT test drives the component with no actor present.
- [ ] `component_contract_linter.py` clean (no BLOCKING).
