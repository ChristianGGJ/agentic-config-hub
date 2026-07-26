# Composition Recipes for Godot 4 Actors

Ready-made decompositions. Each recipe lists the components, the wiring the actor performs, and the
signals that cross between them. Use them as starting points and delete what the game does not need -
an unused component is coupling waiting to happen.

---

## 1. Damageable actor (player, enemy, destructible prop)

```
EnemyActor (CharacterBody2D)
+-- HealthComponent           capability: hit points
+-- HurtboxComponent (Area2D) capability: receives hits  -> @export health
+-- StateMachine              behavior over time (see the state-machines skill)
+-- AnimatedSprite2D
`-- CollisionShape2D
```

Actor wiring:

```gdscript
func _ready() -> void:
    health.died.connect(_on_died)
    hurtbox.hit_received.connect(_on_hit_received)

func _on_hit_received(amount: int, _source_id: int, from_direction: Vector2) -> void:
    knockback.apply(from_direction * stats.knockback_strength)
    state_machine.transition_to(&"Hurt", {"amount": amount})

func _on_died(source_id: int) -> void:
    state_machine.transition_to(&"Dead")
    EventBus.entity_died.emit(entity_id, global_position, stats.kind)
```

Note what the actor does: **reactions and identity**. Note what it does not do: arithmetic on hit
points, overlap detection, animation state selection.

---

## 2. Attacker (weapon swing, projectile, trap)

```
Weapon (Node2D)
+-- HitboxComponent (Area2D)  capability: deals hits
`-- AnimationPlayer           drives activate()/deactivate() via animation tracks
```

The hitbox is opened by the attack animation, not by a timer in code:

| Animation frame | Track call |
|-----------------|------------|
| Swing start | `hitbox.activate()` |
| Swing end | `hitbox.deactivate()` |

That keeps the damage window and the visuals in one editable place, which is what makes attacks tunable
without a code change.

### The hitbox / hurtbox protocol

```
HitboxComponent.area_entered(area)
   -> area is HurtboxComponent ?             (capability type, never an actor type)
   -> hurtbox.receive_hit(damage, source_id, direction) -> applied: int
        -> health.take_damage(...)           (injected, not looked up)
        -> hurtbox.hit_received / hit_ignored
   -> hitbox.hit_landed / hit_blocked
   -> EventBus.damage_dealt                  (global fact: HUD, audio, analytics)
```

Rules that keep this reusable:

1. The hitbox knows only `HurtboxComponent`. It never asks "whose hurtbox is this?"
2. `receive_hit` **returns** the applied amount so the attacker can react (hit stop) without listening
   to the target.
3. Collision layers do the filtering (player hitbox -> enemy hurtbox layer). Filtering by actor type in
   code is the defect this recipe exists to avoid.
4. `once_per_activation` prevents the same swing from hitting twice on consecutive frames - the most
   common damage bug in 2D action games.

---

## 3. Mover (shared movement capability)

```
MovementComponent (Node)
  @export var body: CharacterBody2D      injected: the body it drives
  @export var stats: CharacterStats      data: speed, acceleration, friction
  signal landed(impact_speed: float)
  signal left_ground()
  func move(direction: Vector2, delta: float) -> void
```

Boundary: the component applies acceleration, friction, gravity, and calls `move_and_slide()`. It does
**not** read `Input` - the caller (a player state, or an AI action) passes a direction. That single rule
is what lets the same component serve the player, a patrolling enemy, and a knocked-back crate.

---

## 4. Ability user (cooldowns and costs)

```
AbilityComponent (Node)
  @export var cooldown_sec: float
  @export var cost: int
  signal ability_used()
  signal ability_ready()
  signal ability_refused(reason: StringName)
  func try_use() -> bool
```

Recipe notes:

- One component per ability **kind**, not per ability. Dash, blink, and roll are three instances of the
  same component with different data if their rules match; if their rules differ, they are different
  components.
- `ability_refused(reason)` carries `&"cooldown"` / `&"cost"` / `&"state"` so the HUD can explain the
  refusal instead of a silent failure - one of the cheapest game-feel wins available.
- The component never plays the ability's animation or spawns its effect; it grants permission. The
  state or the actor performs it.

---

## 5. Pickup (item on the ground)

```
Pickup (Area2D)
+-- CollectibleComponent      capability: what it grants, and to whom
`-- Sprite2D
```

```gdscript
class_name CollectibleComponent
extends Node

signal collected(item_id: StringName, quantity: int)

@export var item_id: StringName = &"coin"
@export var quantity: int = 1
@export var collector_group: StringName = &"collector"

func try_collect(collector: Node) -> bool:
    if not collector.is_in_group(collector_group):
        return false
    collected.emit(item_id, quantity)
    EventBus.item_picked_up.emit(item_id, quantity)
    return true
```

Group membership (`&"collector"`) is the filter, not a type check - which is why the same pickup works
for the player, a pet, and a magnet ability.

---

## 6. Destructible prop (the reuse proof)

```
Crate (StaticBody2D)
+-- HealthComponent           <- the SAME file the player uses
+-- HurtboxComponent          <- the SAME file the player uses
`-- Sprite2D
```

Actor wiring is three lines:

```gdscript
func _ready() -> void:
    health.died.connect(_on_died)

func _on_died(_source_id: int) -> void:
    EventBus.entity_died.emit(get_instance_id(), global_position, &"crate")
    queue_free()
```

If the crate needs a single change inside `HealthComponent` to work, the component was coupled to actors
and the decomposition failed. This recipe is therefore also the **acceptance test** for rules K1-K3.

---

## 7. Anti-recipes (decompositions that look right and are not)

| Anti-recipe | Why it fails | Correct shape |
|-------------|--------------|---------------|
| `PlayerHealthComponent` + `EnemyHealthComponent` | Duplicated arithmetic, drifting rules | One `HealthComponent`; differences live in `CharacterStats` |
| `ActorManagerComponent` coordinating other components | A god object with a component's name | The actor coordinates, or a state machine does |
| `AnimationComponent` that decides which animation plays | Animation selection is behavior, i.e. state | States call `sprite.play()` in `enter()` |
| `InputComponent` that also moves the body | Two capabilities; untestable without input | Input reads intent; the mover applies it |
| `HealthComponent` that plays sounds and flashes | Reactions inside a fact-reporter | Emit; the actor reacts |
| A component that adds itself to the actor at runtime | Composition invisible in the scene | Compose in the scene, in the editor |

---

## 8. Checklist for a composed actor

- [ ] The actor script contains wiring (`_ready` connections) and reactions only.
- [ ] Every capability is a child node with `class_name <Thing>Component`.
- [ ] Cross-component dependencies are `@export`ed and assigned in the scene.
- [ ] Tunables live in a `CharacterStats` (or equivalent) resource, one per actor kind.
- [ ] At least one component in the scene is also used by an unrelated actor.
- [ ] `component_contract_linter.py` and `coupling_scanner.py` are both clean for the touched files.
- [ ] The actor scene instantiates standalone in a GUT test.
