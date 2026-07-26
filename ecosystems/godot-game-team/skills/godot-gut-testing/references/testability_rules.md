## Testability Rules for Game Code

Why some game code is easy to test and some is impossible, how to inject time and randomness, the mutation
check, and what not to test at all.

---

## 1. Testable code is decoupled code

The same properties that make a node testable make it maintainable:

| Property | Testability consequence |
|----------|-------------------------|
| Dependencies injected (`@export`) | The test assigns a double; no scene tree needed |
| No path lookups | The subject does not require a specific tree shape |
| Behavior reported via signals | The test asserts the contract, not internals |
| Time and randomness passed in | The test controls them |
| Logic separated from `Node` (C#) | The test runs with no engine at all |

So a test that needs the whole game to start is not a testing problem: it is the design telling you where
the coupling is. That is why the coupling scanner and this skill agree on what "clean" means.

---

## 2. Injecting time

```gdscript
# Hard to test: the subject reaches for time
func _process(delta: float) -> void:
    if Time.get_ticks_msec() - _last_shot > cooldown_ms:
        _shoot()

# Testable: the subject is given time
func update(delta: float) -> void:
    _cooldown_left = maxf(0.0, _cooldown_left - delta)
    if _cooldown_left == 0.0 and _wants_to_shoot:
        _shoot()
```

The test then drives `update(1.0 / 60.0)` exactly as many times as it needs, with no waiting and no
flakiness. This is also better runtime code: it respects `Engine.time_scale` and pausing for free.

---

## 3. Injecting randomness

```gdscript
@export var rng: RandomNumberGenerator      # injected, seeded by the caller

func roll_critical() -> bool:
    return rng.randf() < critical_chance
```

The game seeds it from the run seed; the test seeds it with a constant and asserts exact outcomes. A
subject that calls global `randf()` can only be tested statistically, which in practice means not tested.

Bonus: an injected, seeded RNG is what makes a **replay** or a seeded run reproducible, which is a feature
players value in roguelikes.

---

## 4. The mutation check (the only proof a suite works)

```
1. Pick a behavior with a test.
2. Break it on purpose (invert a condition, drop a clamp, skip an emit).
3. Run the suite.
4. Exactly the expected test(s) must fail.
5. Revert.
```

If nothing fails, the test does not cover what its name claims. If *everything* fails, the tests are
coupled to each other. Both are findings worth fixing immediately, and both are invisible without this
check.

Do it once per new test file, and once whenever a suite has been green for a suspiciously long time.

---

## 5. What not to test

| Do not test | Why | Test instead |
|-------------|-----|--------------|
| The engine ("does add_child work?") | Not your code | Your use of it, through behavior |
| Exact pixel output of a shader | Brittle, platform-dependent | That the material is assigned and the uniform reaches it |
| Animation timings frame by frame | Changes with every tuning pass | That the state transition fires on `animation_finished` |
| Private helpers directly | They are implementation | The public behavior that uses them |
| Getters and setters with no logic | Nothing can break | Nothing |
| Content data ("goblin has 10 HP") | Designers change it daily | That the loader reads the resource correctly |
| Frame rate | Not deterministic in a test | Capture-based budgets (profiling skill) |

A suite that tests the untestable becomes the reason people stop running it.

---

## 6. Suite runtime discipline

| Budget | Value |
|--------|-------|
| Full suite in CI | Inside the budget in `context/ci-build-facts.md` |
| A single test | Under ~200 ms; anything slower is doing too much |
| Slowest test in the suite | Documented in the spec if it must be slow |

What makes suites slow: awaiting real time (fix by driving logic directly), loading heavy scenes in
`before_each` (fix with `before_all`), and integration tests that could be unit tests.

A slow suite is not a performance problem; it is a **feedback-loop** problem. Developers stop running a
suite that takes minutes, and then it only fails in CI, where the cost of a red build is highest.

---

## 7. Coverage, honestly

Line coverage is a weak signal in game code (most lines are wiring). Better questions:

1. Does every **component** have a test that drives it alone?
2. Does every **FSM transition** in the spec have a test?
3. Does every **failure path** (damage after death, save corrupt, pool dry) have a test?
4. Does every **migration** have a fixture test?
5. Does the mutation check pass for the behaviors that matter?

Those five answered "yes" beat any percentage, and they map directly to the DoD rows in
`context/definition-of-done.md`.

---

## 8. Checklist before handoff

- [ ] Time and randomness are injected, never reached for.
- [ ] The subject can be built in a test without the game around it.
- [ ] Mutation check performed on the new tests.
- [ ] Nothing from the "do not test" table is being tested.
- [ ] Every failure path in the spec has a test.
- [ ] Suite runtime inside the CI budget; no test over ~200 ms without a reason.
- [ ] `gut_suite_linter.py` clean and the headless run exits non-zero on failure.
