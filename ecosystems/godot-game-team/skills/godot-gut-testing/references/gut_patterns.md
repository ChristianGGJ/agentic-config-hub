## GUT Patterns

Lifecycle, assertions, doubles, signal testing, scene tests, and the headless invocation. VERIFY the flag
names against the installed GUT version (`context/ci-build-facts.md`).

---

## 1. Lifecycle hooks

| Hook | Runs | Use for |
|------|------|---------|
| `before_all()` | Once per file | Expensive shared fixtures (a loaded resource) |
| `before_each()` | Before every test | Building the subject; the default place |
| `after_each()` | After every test | Releasing references; `autofree` handles nodes |
| `after_all()` | Once per file | Releasing shared fixtures |

Rule: **state is built in `before_each`, never at file scope.** A subject created once and reused across
tests carries state between them, and the failure appears in whichever test runs second.

---

## 2. Assertions worth knowing

| Assertion | Use |
|-----------|-----|
| `assert_eq(a, b, msg)` / `assert_ne` | Values; always pass the message - a bare failure teaches nothing |
| `assert_true` / `assert_false` | Predicates |
| `assert_almost_eq(a, b, tolerance)` | Floats; never `assert_eq` on a float |
| `assert_null` / `assert_not_null` | References |
| `assert_has` / `assert_does_not_have` | Arrays, dictionaries |
| `assert_freed(obj, "name")` | Proving teardown actually freed something |
| `assert_signal_emitted(obj, "name")` | After `watch_signals(obj)` |
| `assert_signal_emitted_with_parameters(obj, "name", [args])` | Payload contract |
| `assert_signal_emit_count(obj, "name", n)` | "exactly once" - the death-signal test |
| `pending("reason")` | A test that is not written yet, with the reason |

A message on every assertion is the cheapest debugging investment: the failure output becomes a sentence
instead of "expected 7 to equal 10".

---

## 3. Node lifetime in tests

```gdscript
var subject: HealthComponent

func before_each() -> void:
    subject = add_child_autofree(HealthComponent.new())   # freed automatically
    subject.max_health = 10
    subject._ready()                                      # explicit: no scene ran it
```

| Helper | Effect |
|--------|--------|
| `add_child_autofree(node)` | Adds to the test scene and frees after the test |
| `autofree(obj)` | Frees a non-node object after the test |
| `autoqfree(node)` | `queue_free` after the test (when deferred freeing matters) |

Calling `_ready()` by hand is normal in a test: nothing added the node to a running scene, so the engine
never called it. That is also a design signal - if `_ready()` needs the whole tree, the subject is coupled.

---

## 4. Doubles and spies

```gdscript
var fake_health := double(HealthComponent).new()
stub(fake_health, "take_damage").to_return(3)
var hurtbox: HurtboxComponent = add_child_autofree(HurtboxComponent.new())
hurtbox.health = fake_health

assert_eq(hurtbox.receive_hit(5, 1), 3)
assert_called(fake_health, "take_damage")
```

Guidance:

1. Double the **collaborator**, never the subject.
2. Prefer a real collaborator when it is cheap (a `HealthComponent` is cheap); doubles are for slow,
   external, or not-yet-written things.
3. `assert_called` proves the interaction contract, which is what an injected dependency exists to make
   testable.

---

## 5. Scene tests

```gdscript
func test_player_scene_instantiates_standalone() -> void:
    var player: Node = add_child_autofree(load("res://scenes/actors/player_actor.tscn").instantiate())
    assert_not_null(player.get_node_or_null("StateMachine"))
    assert_eq(player.state_machine.current_id, &"Idle")
```

This test is the acceptance criterion for the decoupling rules: a scene that cannot be instantiated alone
depends on something outside itself. When it fails, the fix is in the scene, not in the test.

---

## 6. Physics and frames

```gdscript
func test_projectile_moves_at_speed() -> void:
    var p: PoolableProjectile = add_child_autofree(PoolableProjectile.new())
    p.configure(Vector2.ZERO, Vector2.RIGHT, 1, 0, Callable())
    p.activate()

    # Drive the logic directly: deterministic, no waiting, no frame dependency.
    for _i in 60:
        p._physics_process(1.0 / 60.0)

    assert_almost_eq(p.global_position.x, p.speed, 1.0)
```

Prefer driving `_physics_process` explicitly over awaiting real frames. When a real frame is unavoidable,
await a **fixed count** of `get_tree().physics_frame`, never a wall-clock timer.

---

## 7. Parameterized tests

```gdscript
var damage_cases := [
    {"amount": 1, "expected": 9},
    {"amount": 10, "expected": 0},
    {"amount": 999, "expected": 0},
]

func test_damage_cases() -> void:
    for case in damage_cases:
        var h: HealthComponent = add_child_autofree(HealthComponent.new())
        h.max_health = 10
        h._ready()
        h.take_damage(case["amount"], 0)
        assert_eq(h.get_current(), case["expected"], "amount %d" % case["amount"])
```

Include the case in the message: a loop failure without it tells you the loop failed, not which case.

---

## 8. Headless invocation

```bash
godot --headless -s res://addons/gut/gut_cmdln.gd \
      -gdir=res://tests -ginclude_subdirs -gexit
```

Facts that decide whether CI is honest:

1. **`-gexit` (or the equivalent) is required** for a non-zero exit code on failure. Without it, CI reports
   green on a red suite - VERIFY the flag for the installed GUT version and assert the behavior once by
   breaking a test on purpose.
2. Tests that need rendering are excluded from the default job and marked.
3. The suite must not depend on the working directory; use `res://` paths everywhere.

---

## 9. Checklist before handoff

- [ ] Subject built in `before_each` with `add_child_autofree`.
- [ ] Every assertion carries a message; floats use `assert_almost_eq`.
- [ ] Signals asserted through `watch_signals` (emitted, payload, count).
- [ ] Logic driven directly instead of awaiting real time.
- [ ] Doubles only for collaborators that are slow or absent.
- [ ] Scene tests prove standalone instantiation.
- [ ] Headless run returns non-zero on failure (verified by breaking a test).
- [ ] `gut_suite_linter.py` reports zero BLOCKING.
