---
name: "godot-gut-testing"
description: "Use when testing a Godot 4 project: writing GUT tests for nodes and components, engine-free unit tests for C# logic, making tests deterministic (fixed seed, fixed tick, no wall clock), testing signals and pooled objects, running the suite headless in CI, or linting the suite with gut_suite_linter.py."
---

# Testing for Godot 4 (GUT + engine-free unit tests)

## Overview

A game's test suite has one job: **make a broken change loud**. Most game test suites fail at it, not
because the tests are wrong but because they cannot fail - no assertion, a leaked node that makes the next
test pass by accident, or a timing dependency that turns red on a slow machine and gets re-run until it is
green.

This skill owns test **construction and trustworthiness**. Running them in CI belongs to the CI skill;
what counts as "done" per change type is in `context/definition-of-done.md`.

## Two layers, two runners

| Layer | Lives in | Runner | Test looks like |
|-------|----------|--------|-----------------|
| **Engine-free logic** (rules, formulas, serialization, migrations) | C#, no `Node` | `dotnet test` (or gdUnit4 - REVIEW) | Construct the class, call it, assert the result |
| **In-engine behavior** (components, states, scenes, signals) | GDScript | **GUT**, headless | Instantiate the node alone, drive it, assert signals and state |

The split is the payoff of `context/language-split-policy.md`: the logic that decides damage is testable
without the engine, and the node that reacts to it is testable without the game.

## The four properties of a test worth keeping

1. **It can fail.** Every test asserts (rule U1). The proof is mutation: break the behavior on purpose and
   watch the test turn red.
2. **It is isolated.** Nodes are created through `add_child_autofree` and torn down in `after_each`
   (rule U3). A leaked node makes the next test's result meaningless.
3. **It is deterministic.** Fixed seed, fixed tick, no wall clock (rules U4, U5). A flaky test is worse
   than no test: it trains the team to ignore red.
4. **It runs headless.** No display, no editor (`context/ci-build-facts.md`). A test that needs a window
   cannot run in CI and will rot.

## Workflow 1: test a component in isolation

**Goal:** the component's contract, proven without the game around it.

1. **Phase 1 (read-only)** - read the component, its spec, and `context/definition-of-done.md` row F.
2. Create `tests/integration/test_<subject>.gd` extending `GutTest`, with the work-item id in a header
   comment so the traceability matrix can link it.
3. `before_each`: build the subject **alone** with `add_child_autofree`, set its exports, call `_ready()`
   explicitly if the test needs the initialized state.
4. Write one test per behavior, named `test_<behavior>`: happy path, boundary, and at least one failure
   path (damage after death, heal past maximum, zero maximum).
5. Use `watch_signals(subject)` plus `assert_signal_emitted` / `assert_signal_emit_count` - signals are the
   component's public API, so they are what the test asserts.
6. **Verify:**

   ```bash
   python scripts/gut_suite_linter.py tests/
   godot --headless -s res://addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
   ```

   Then the mutation check: break one behavior and confirm the matching test fails.

## Workflow 2: make a timing-dependent test deterministic

**Goal:** the same result on every machine, every run.

| Dependency | Replace with |
|------------|--------------|
| `randf()` / `randi()` | A seeded `RandomNumberGenerator` injected into the subject |
| `OS.get_ticks_msec()` deadlines | An injected time source, or explicit step counts |
| `await get_tree().create_timer(0.5).timeout` | Drive the subject's update directly: `subject.physics_update(1.0 / 60.0)` N times |
| Animation-finished waits | Call the state's exit path directly, or assert the request instead of the outcome |
| Frame waits for physics | `await get_tree().physics_frame` a **fixed** number of times, or step the logic manually |

The general move: **give the subject its time and randomness instead of letting it reach for them.** That
is the same injection rule the architecture skill applies to nodes, and it is why testable code and
decoupled code are the same thing.

## Workflow 3: test pooled and state-machine code

**Goal:** cover the two constructs most likely to break silently.

**Pooled objects** - the highest-value test in a pooled game:

```gdscript
func test_reset_clears_state_between_uses() -> void:
    var p: PoolableProjectile = pool.acquire()
    p.configure(Vector2(100, 0), Vector2.RIGHT, 5, 1, Callable())
    p.activate()
    pool.release(p)
    assert_eq(p._damage, 0, "no state survives release")
    assert_false(p.monitoring)
    assert_eq(pool.total_count(), pool.prewarm_count, "the pool must not grow")
```

**State machines** - one test per declared transition, driven through the machine, never by setting
`current_state`:

```gdscript
func test_walk_to_jump_on_input() -> void:
    machine.transition_to(&"Walk")
    walk_state.request(&"Jump")
    assert_eq(machine.current_id, &"Jump")
```

A transition that no test drives is a transition that will break unnoticed - which is why the FSM spec's
transition table is also the test checklist.

## Rule reference (gut_suite_linter.py)

| Rule | Finding | Severity |
|------|---------|----------|
| U1 | Test with no assertion | BLOCKING |
| U2 | File name GUT will not collect | BLOCKING |
| U3 | Node created with no autofree/free | BLOCKING |
| U4 | Unseeded randomness | BLOCKING |
| U5 | Wall-clock dependency | ADVISORY |
| U6 | `await` with no timeout guard | ADVISORY |
| U7 | Tests without `extends GutTest` | BLOCKING |
| U8 | `pending()` with no reason | ADVISORY |
| U9 | Multiple tests with no `before_each` | ADVISORY |
| U10 | Asserting function GUT will not collect | ADVISORY |

Suppression requires a reason: `# test-ok: the animation length IS the contract here`.

## Tools

```bash
python scripts/gut_suite_linter.py --help
python scripts/gut_suite_linter.py assets --json | python -m json.tool > /dev/null
python scripts/gut_suite_linter.py tests/ --fail-on any
```

## References

| File | Contents |
|------|----------|
| `references/gut_patterns.md` | GUT lifecycle and assertions, doubles and spies, signal testing, scene tests, parameterized tests, and the headless invocation |
| `references/testability_rules.md` | What makes game code testable, injection of time and randomness, the mutation check, what not to test, and suite runtime discipline |

## Assets

| File | Use |
|------|-----|
| `assets/test_health_component.gd` | Seven tests over a component in isolation - passes the linter with zero findings |

## Anti-patterns this skill refuses to produce

- A test with no assertion, or one that only asserts the test framework works.
- A node created in a test and never freed.
- `randf()` without a seed, or an assertion on wall-clock time.
- `await` on a signal that may never arrive, with no timeout.
- A test that needs the whole game scene tree to instantiate its subject.
- A suite whose file names GUT does not collect (so it always "passes").
- `pending()` with no reason, left for months.
- Re-running a red test until it is green instead of fixing the flakiness.

## Success criteria

1. `gut_suite_linter.py` reports **zero BLOCKING** for `tests/`.
2. The suite runs **headless** and returns a non-zero exit code when a test fails.
3. Every component and every FSM transition has at least one test that drives it.
4. The mutation check passes: breaking a behavior on purpose turns exactly the expected test red.
5. Suite runtime stays inside the CI budget declared in `context/ci-build-facts.md`.
