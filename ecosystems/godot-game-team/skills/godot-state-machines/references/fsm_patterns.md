# FSM Patterns in Godot 4

Everything an implementer needs after the spec passes the validator: which FSM flavor to build, how
states own their side effects, how hierarchy removes duplication, and how to migrate an actor that is
currently a pile of booleans.

---

## 1. The problem, stated precisely

```gdscript
# The defect, at the third boolean
func _physics_process(delta):
    if is_dead:
        return
    if is_stunned:
        velocity = Vector2.ZERO
    elif is_attacking:
        if can_move:               # who set this, and when?
            velocity.x *= 0.2
    elif Input.is_action_pressed("move_right"):
        velocity.x = speed
```

Three booleans allow **eight** combinations. The code intends four. The other four are bugs waiting to
be reported as "sometimes the player attacks while dead". No test enumerates them, because nobody
knows they exist.

An FSM replaces 2^n implicit combinations with n explicit states, and makes the illegal ones
unrepresentable.

---

## 2. Node-based FSM (default in Godot)

Each state is a child node with a script; the machine is their parent.

```
PlayerActor (CharacterBody2D)
+-- StateMachine (Node)          <- assets/state_machine.gd
|   +-- Idle    (Node)           <- extends assets/state.gd
|   +-- Walk    (Node)
|   +-- Jump    (Node)
|   +-- Attack  (Node)
|   +-- Hurt    (Node)
|   `-- Dead    (Node)
+-- AnimatedSprite2D
`-- HealthComponent
```

Why this is the default:

- States are **visible in the editor**; a designer can see which states exist.
- A state can hold its own `@export` tuning values (dash speed, attack window) editable per actor.
- The machine finds its states as children once, in `_ready()`, and never again.
- Adding a state is adding a file plus a node - no edit to a central `match` block.

Cost: one node per state. For an actor with 6 states that is 6 nodes - irrelevant against the 1500-node
budget in `context/performance-budgets.md`.

## 3. Class-based FSM (for C# subsystems)

When the machine drives a **non-visual** subsystem (a turn resolver, a wave director) and lives in C#,
states are plain classes:

```csharp
public interface IState
{
    void Enter();
    void Exit();
    void PhysicsUpdate(double delta);
}
```

Use it when: no per-state editor tuning is needed, the machine is unit-tested engine-free, and the
states have no scene presence. Do not mix flavors inside one actor.

---

## 4. The state contract

Every state implements the same five members (see `assets/state.gd`):

| Member | Responsibility |
|--------|----------------|
| `enter(msg: Dictionary)` | Turn things on: animation, collision layer, timers, buffered input. Receives optional transition data. |
| `exit()` | Turn off exactly what `enter` turned on. Symmetry is the rule. |
| `update(delta)` | Frame logic that is not physics (timers, animation checks). |
| `physics_update(delta)` | Movement and collision. Called by the machine from `_physics_process`. |
| `handle_input(event)` | Input that only matters in this state. |

Transitions are **requested**, never performed by the state:

```gdscript
# inside Walk
func physics_update(delta: float) -> void:
    if not actor.is_on_floor():
        transition_requested.emit("Jump")     # the machine decides and performs
```

This keeps one place - the machine - responsible for `exit()` then `enter()` ordering, and makes an
illegal transition impossible to sneak in.

### Ordering guarantee

On a transition the machine runs, in this exact order:

1. `current.exit()`
2. swap `current`
3. `current.enter(msg)`

Never `enter` before `exit`: two states would have their effects active simultaneously, which is
exactly the bug class the FSM exists to remove.

---

## 5. Hierarchical FSM (the fix for F11)

When 12+ states share transitions, group them:

```
Grounded (parent state)
+-- Idle
+-- Walk
`-- Crouch
Airborne (parent state)
+-- Jump
`-- Fall
Reacting (parent state)
+-- Hurt
`-- Stunned
```

Rules:

1. The parent owns transitions shared by all children: `damaged -> Reacting.Hurt` is declared once on
   `Grounded`, not on each of its three children.
2. The parent may hold shared `enter`/`exit` effects (gravity on/off for `Airborne`).
3. A child transition overrides the parent's for the same trigger; the override is explicit in the
   spec, never implicit.
4. Depth stops at two levels. A third level means the actor is doing two jobs and needs two machines.

The validator's `F11` warning is the trigger; the transition count after the split should be visibly
lower than before, and that reduction is the proof the hierarchy earned its complexity.

---

## 6. Two machines for two dimensions

Movement mode and weapon mode change independently. One FSM over their product needs
`IdleWithSword`, `WalkWithSword`, `IdleWithBow`... - a combinatorial explosion.

Correct: `MovementStateMachine` and `WeaponStateMachine`, siblings, each with its own spec file. They
communicate through the actor or a signal, never by reading each other's `current_state` to branch -
that recreates the product.

Test for "is this one machine or two?": **can both change in the same frame for unrelated reasons?**
If yes, two machines.

---

## 7. Animation coupling

Animation belongs in `enter()`, and the animation-finished signal is a **trigger**, not a state:

```gdscript
func enter(_msg := {}) -> void:
    actor.sprite.play("attack")
    actor.sprite.animation_finished.connect(_on_finished, CONNECT_ONE_SHOT)

func _on_finished() -> void:
    transition_requested.emit("Idle")
```

Rules:

- One animation per state; if a state needs three animations in sequence, it is three states or an
  animation-player-driven sequence.
- `CONNECT_ONE_SHOT` prevents a stale connection from firing after the state exited.
- `exit()` disconnects anything still connected. An animation callback arriving in the wrong state is a
  classic "the attack fires twice" bug.

---

## 8. Common state catalogs (starting points, not prescriptions)

**Platformer player:** `Idle`, `Walk`, `Run`, `Jump`, `Fall`, `Dash`, `Attack`, `Hurt`, `Dead`.
Terminal: `Dead`. Watch: coyote time and jump buffering live in `Jump`/`Fall` `enter`, not as global
booleans.

**Melee enemy:** `Patrol`, `Alert`, `Chase`, `Attack`, `Recover`, `Hurt`, `Dead`. `Recover` exists so
the enemy is punishable - a missing recovery state is why enemies feel unfair.

**Interactable:** `Locked`, `Idle`, `Active`, `Cooldown`, `Spent`. `Spent` is terminal.

Every catalog above ends with a terminal state and has a path back to the initial state from every
non-terminal state - the two properties `F6` and `F8` check.

---

## 9. Migrating boolean soup to an FSM

1. **Inventory the booleans.** Each one that changes behavior is a candidate state or a guard.
2. **Enumerate the combinations that actually occur** by reading the code, and mark which are intended.
   The intended ones become states; the rest are the bugs you are removing.
3. **Write the spec** and validate it. Do not touch code yet.
4. **Add the machine alongside** the old code, driving nothing (shadow mode), and log the state it
   would be in for a play session.
5. **Move behavior state by state**, deleting each boolean as its state takes over. The boolean is
   deleted, never left "for compatibility" - two sources of truth is the original defect.
6. **Verify:** validator PASS, no boolean remains, and the existing tests plus one test per transition
   are green.

---

## 10. Checklist before handoff

- [ ] `fsm_spec_validator.py` PASS for the actor's spec.
- [ ] One script per spec state id, named identically; no extra states in code.
- [ ] No mode booleans remain anywhere for this actor.
- [ ] `enter`/`exit` are symmetric; every connection made in `enter` is dropped in `exit`.
- [ ] States request transitions; only the machine performs them.
- [ ] No state runs its own `_physics_process`.
- [ ] A GUT test drives every transition at least once.
