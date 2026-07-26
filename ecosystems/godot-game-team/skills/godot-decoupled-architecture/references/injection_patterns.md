# Injection Patterns in Godot 4 (IoC / DI without a container)

Godot has no dependency-injection container, and it does not need one. It has three primitives that
cover every case: exported properties, a composition root that assigns them, and signals. This
reference is the expert knowledge behind those three.

---

## 1. Why path lookups are the enemy

```gdscript
# The defect
var boss := get_node("/root/World/Enemies/Boss")
```

That single line asserts, at runtime, that:

- there is a node named `World` directly under the root,
- it has a child named `Enemies`,
- which has a child named `Boss`,
- and it exists **at the moment this line runs**.

None of those facts is checked by the editor. All four break under renaming, reparenting, level
streaming, or instantiating the scene in a test. The failure mode is a null dereference far away from
the cause.

The alternative is not "a better path". It is **not needing a path**: the node is handed to you.

---

## 2. Mechanism 1: `@export` reference (default choice)

```gdscript
class_name EnemyActor
extends CharacterBody2D

@export var health: Node                 # a HealthComponent
@export var hurtbox: Area2D
@export var stats: CharacterStats        # a data Resource
@export var patrol_path: Path2D          # may be null: optional

func _ready() -> void:
    assert(health != null, "health must be assigned")
    health.died.connect(_on_died)
```

Properties:

- **Visible**: a designer sees the dependency in the inspector and can rewire it without code.
- **Checked early**: `_get_configuration_warnings()` turns a missing reference into an editor warning
  instead of a runtime crash.
- **Free at runtime**: no lookup, no string, no tree walk.
- **Testable**: a GUT test assigns a double and instantiates the scene standalone.

Guidance:

- Type the export as narrowly as the code needs (`Area2D`, not `Node`) unless the type lives in
  another language (cross-language typing is not possible - see the interop skill).
- Group related exports with `@export_group` so the inspector stays readable.
- An export that is genuinely optional is documented as optional in a comment; everything else gets a
  configuration warning.

### C# equivalent

```csharp
public partial class EnemyActor : CharacterBody2D
{
    [Export] public Node Health { get; set; }
    [Export] public Area2D Hurtbox { get; set; }
    [Export] public CharacterStats Stats { get; set; }

    public override void _Ready()
    {
        if (Health == null) { GD.PushError("Health must be assigned"); return; }
    }
}
```

---

## 3. Mechanism 2: the composition root

Some dependencies are only known when the object is created: the projectile's shooter, the enemy's
target, the pooled instance's return-to-pool callback. A **composition root** - a spawner, factory, or
level script - creates the instance and assigns them immediately.

```gdscript
class_name ProjectileSpawner
extends Node2D

@export var projectile_scene: PackedScene
@export var pool: Node                 # PoolService or a local pool

func spawn(from: Node2D, direction: Vector2, damage: int) -> void:
    var p := pool.acquire(projectile_scene)     # or projectile_scene.instantiate()
    p.configure(from.global_position, direction, damage, from.get_instance_id())
    add_child(p)                                 # or call_deferred during physics
```

Rules:

1. The created object never reaches back for what it needs; the root **hands** it over
   (`configure(...)`), ideally in one call with all required arguments.
2. `configure(...)` validates its arguments and is the only place the object learns about the world.
3. The root is the only node that knows both sides. That is its job, and it is the correct place for
   that knowledge.
4. During physics processing, adding to the tree is deferred (`call_deferred("add_child", p)`) - see
   `context/godot-engine-facts.md`.

This is constructor injection expressed in engine terms, and it is what makes pooling possible: the
pool hands out an instance, the root configures it, and nothing did a tree lookup.

---

## 4. Mechanism 3: declared autoload services

An autoload is legitimate when the dependency is a **process-wide service** whose identity is not in
question: saving, pooling, scene routing, settings, and the event bus. The registry in
`context/project-structure-conventions.md` is exhaustive; anything else needs an architecture decision.

```gdscript
SaveService.request_save(slot)      # correct: a service by global name
get_node("/root/SaveService")       # wrong: path form of the same thing (C2)
```

Boundaries that keep autoloads from becoming a service locator:

| Allowed | Forbidden |
|---------|-----------|
| Calling a service method (`SaveService.request_save`) | Fetching **gameplay objects** out of a global (`GameState.player`) |
| Connecting to a bus signal | Reading gameplay state from a global to make a local decision |
| Reading immutable settings (`GameSettings.master_volume`) | Storing per-run state in a global with no `reset()` |

The distinction: a **service** does something for you; a **locator** hands you other objects. The
second is a path lookup wearing a nicer hat, and it produces the same hidden coupling.

### A note on C# DI containers

A C# container (`Microsoft.Extensions.DependencyInjection`) can be used **inside** a pure-C# subsystem
that has no `Node` in its object graph: rules engines, formulas, save serializers. It must not manage
`Node` lifetimes - the SceneTree already owns those, and two owners is a defect. The bridge stays a
thin facade node that resolves its collaborators once and exposes them to the engine side.

---

## 5. Mechanism 4: signals (see also `event_bus_design.md`)

Signals invert the dependency direction: the emitter declares that something happened and knows
nothing about the reaction. Use a **direct signal** when the two nodes already legitimately know each
other, and a **bus event** when they do not.

```gdscript
# Direct: the component belongs to this actor; the actor already holds a reference
health.died.connect(_on_died)

# Bus: the HUD, audio, achievements, and analytics all care, and none of them is our business
EventBus.entity_died.emit(entity_id, global_position, kind)
```

---

## 6. Rule-to-refactor table (matches coupling_scanner.py)

| Rule | Symptom | Refactor | Notes |
|------|---------|----------|-------|
| C1 | `get_node("/root/X/Y")` | Inject `@export`, or emit an event the other side listens to | If the target is truly global, it belongs in the autoload registry - that is an architecture decision |
| C2 | `get_node("/root/EventBus")` | `EventBus.<signal>` directly | Mechanical, always safe |
| C3 | `get_parent().get_parent()` | The grandparent injects the reference at spawn (composition root) | If the child needs the grandparent's identity, the responsibility is probably misplaced |
| C4 | `get_parent().get_node("Sibling")` | Parent wires both children (`a.target = b`), or they exchange signals | Most common defect in component-based actors |
| C5 | `$A/B/C` | `%UniqueName` for in-scene nodes, `@export` across scenes | Scene-unique names survive reparenting inside the scene |
| C6 | `$A/B` | Same as C5 | Advisory: still fragile, cheaper to fix early |
| C7 | `find_child("Hat")` | Resolve once in `_ready` and cache; better, inject | In a hot path this is a per-frame tree walk - blocking |
| C8 | `get_tree().get_nodes_in_group(...)` per frame | Maintain a cached list, updated on `tree_entered`/`tree_exited` or a bus event | Group queries allocate and walk |
| C9 | `get_parent()` outside setup | Inject the collaborator instead of assuming the parent | Sometimes legitimate (adding a child to the parent); then suppress with a reason |

---

## 7. Testability consequence

The real proof that wiring is decoupled is a standalone test:

```gdscript
# tests/integration/test_enemy_actor.gd
func test_enemy_dies_when_health_reaches_zero() -> void:
    var actor: Node = add_child_autofree(load("res://scenes/actors/enemy_actor.tscn").instantiate())
    actor.health = FakeHealth.new()       # injected double, no scene tree needed
    actor.stats = load("res://data/enemies/goblin_stats.tres")
    ...
```

If a scene cannot be instantiated without building the rest of the game around it, it is not
decoupled - whatever the code looks like. That test is the acceptance criterion, and it is why the
scanner treats path lookups as defects rather than style.

---

## 8. Checklist before handoff

- [ ] Every dependency is an `@export`, a composition-root assignment, a registered autoload service,
      or a signal.
- [ ] No path lookup outside the node's own subtree; no lookup at all in a hot path.
- [ ] Required exports have configuration warnings.
- [ ] New global events were added to the bus contract **before** use.
- [ ] `coupling_scanner.py` exits 0 on the touched paths.
- [ ] Each touched scene instantiates standalone in a test.
