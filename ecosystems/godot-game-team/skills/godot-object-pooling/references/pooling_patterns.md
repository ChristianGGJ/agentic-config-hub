# Pooling Patterns in Godot 4

Topologies, prewarm strategies, dry-pool policies, and the details that decide whether a pool actually
removes stutter or just moves it.

---

## 1. Topologies

| Topology | Shape | Use when |
|----------|-------|----------|
| **Per-scene pool** | One `NodePool` node per poolable scene, owned by the system that spawns it | Default. Simple, obvious ownership, easy to size |
| **Registry (`PoolService`)** | One autoload holding a `Dictionary[PackedScene, NodePool]`; `acquire(scene)` routes | Many spawners share entities (bullets fired by player and enemies) |
| **Tiered** | Separate pools for the same scene by usage class (player bullets vs enemy bullets) | Bursts are independent and one class must never starve the other |
| **Per-level** | Pools created at level load, released at teardown | Entities that only exist in one level; keeps memory flat between levels |

Ownership rule: exactly **one** pool owns an instance. An instance released to the wrong pool is a leak
plus a corruption; the pool template refuses instances it did not hand out.

---

## 2. Prewarm: at load, or not at all

```gdscript
func _ready() -> void:
    prewarm(prewarm_count)      # every instance created before gameplay starts
```

- Prewarm happens on the loading screen, where a 40 ms hitch is invisible.
- A "lazy" pool that creates on first `acquire()` produces exactly the spike pooling was meant to
  remove, only later and harder to attribute.
- Prewarm cost is measurable: instantiating 200 bullet scenes is a one-time cost on the load budget
  (`< 2 s` per `context/performance-budgets.md`), not on the frame budget.
- Verify prewarm actually ran: `total_count() == prewarm_count` before the first spawn.

---

## 3. Dry-pool policy (choose per pool, in the spec)

| Policy | Behavior | Right for |
|--------|----------|-----------|
| `GROW` | Allocate one more, log a warning | Development default: the warning tells you the size was wrong |
| `REUSE` | Steal the oldest active instance | Cosmetic entities (sparks, damage numbers) where losing the oldest is invisible |
| `REFUSE` | Return `null`; caller skips the spawn | Gameplay-critical entities where a wrong-looking recycle is worse than a missing spawn |

Whatever the policy, **count dry events**. A shipped build with dry events per minute has an undersized
pool, and that number is the evidence for resizing - not a feeling that "it stutters sometimes".

---

## 4. Parenting, transforms, and the tree

Decisions that bite later:

1. **Deactivated instances stay in the tree**, parented to the pool's container. Removing and re-adding
   nodes costs tree operations and can trip the "flushing queries" error during physics.
2. Reparenting an active instance is avoided: it invalidates transforms and can break `Area2D`
   monitoring for a frame. Spawn under the container and use global coordinates.
3. `global_position` is set in `configure()`, before `activate()`, so the instance never renders one
   frame at its stale position - a classic single-frame ghost at the previous location.
4. During physics processing, `add_child` is deferred; a prewarmed pool avoids that path entirely.
5. `visible = false` alone is not deactivation: a hidden node still processes, still collides, and still
   costs. Deactivation turns off processing, physics, and monitoring too.

---

## 5. Pooling physics bodies and areas

- `Area2D`: `monitoring = false` and `monitorable = false` on deactivate. A "hidden" area that still
  monitors produces phantom hits from off-screen instances - a bug that reads as random damage.
- `CharacterBody2D` / `RigidBody2D`: zero the velocity on deactivate; a `RigidBody2D` additionally needs
  its forces cleared and often `freeze = true` while pooled.
- Collision shapes stay; disabling the shape per use is more expensive than disabling monitoring.
- Collision layers/masks are configured once in the scene, not per acquire.

---

## 6. Sizing in practice

The calculator gives `ceil((rate * lifetime + burst) * (1 + margin))`. Getting the **inputs** right is
the real work:

| Input | How to get it honestly |
|-------|------------------------|
| `spawn_rate` | Fire rate x number of simultaneous shooters, at the worst intended configuration |
| `lifetime` | The projectile's `lifetime_sec`, or measured average time to impact - whichever is longer |
| `burst` | The largest simultaneous spawn: a shotgun's pellet count, a wave's enemy count, a death explosion's particle count |
| `margin` | 0.25 default; 0.5 for cosmetic entities where dry events look bad and memory is cheap |

Record the inputs in the work-item spec. When the pool is resized later, the diff of inputs explains
why - which is what turns a magic number into a decision.

---

## 7. Testing a pool

```gdscript
func test_pool_reuses_instances_without_allocating() -> void:
    var pool: NodePool = add_child_autofree(NodePool.new())
    pool.scene = load("res://scenes/actors/projectiles/bullet.tscn")
    pool.prewarm_count = 4
    pool._ready()

    var first: Node = pool.acquire()
    pool.release(first)
    var second: Node = pool.acquire()

    assert_eq(first, second, "release then acquire must hand back the same instance")
    assert_eq(pool.total_count(), 4, "the pool must not grow")
    assert_eq(pool.get_stats()["dry_events"], 0)

func test_reset_clears_state_between_uses() -> void:
    # The single most valuable pool test: prove no state survives reuse.
    var p: PoolableProjectile = pool.acquire()
    p.configure(Vector2(100, 0), Vector2.RIGHT, 5, 1, Callable())
    p.activate()
    pool.release(p)
    assert_eq(p._damage, 0)
    assert_eq(p._time_left, 0.0)
    assert_false(p.monitoring)
```

The second test is the one that catches the real bug class. Write it for every poolable scene.

---

## 8. Checklist before handoff

- [ ] Pool size derived with `pool_sizing_calculator.py`; inputs recorded in the spec.
- [ ] Prewarm happens at load; `total_count() == prewarm_count` before the first spawn.
- [ ] Dry policy chosen explicitly and dry events counted.
- [ ] `deactivate()` disables processing, physics, and monitoring, and clears every mutated field.
- [ ] No pooled instance calls `queue_free()` on itself.
- [ ] `instantiation_churn_scanner.py` clean over the touched paths.
- [ ] A T1 capture shows 0 instantiations / 0 frees per frame in steady state and no stutters.
- [ ] Reuse test proves no state survives release -> acquire.
