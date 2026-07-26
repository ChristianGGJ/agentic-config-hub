---
name: "godot-object-pooling"
description: "Use when Godot 4 gameplay stutters from spawning: replacing per-frame instantiate()/queue_free() for projectiles, particles, enemies or damage numbers with a prewarmed object pool, deriving pool sizes from spawn rate and lifetime, writing the reset contract for a reusable instance, or removing C# per-frame allocations that feed the garbage collector."
---

# Object Pooling and Allocation Churn in Godot 4

## Overview

`instantiate()` allocates nodes, resolves scene resources, and adds them to the tree; `queue_free()`
defers deletion to the end of the frame and, in C#, leaves managed objects for the garbage collector.
Do both dozens of times per second and the result is the symptom every player notices and no average
FPS number reveals: **stutter** - occasional frames far over budget while the frame *average* looks
fine.

Pooling removes the allocation entirely: instances are created once at load, then activated and
deactivated. This skill owns pooling and per-frame allocation churn. Measurement and budget verdicts
belong to the profiling skill; this one is about the fix.

## The rule that drives everything

From `context/performance-budgets.md`:

> **Steady-state gameplay: 0 node instantiations and 0 `queue_free()` calls per frame.**
> (Steady state = no level load, no scene transition.)

Level loading may allocate freely. Gameplay may not.

## What to pool (and what not to)

| Pool it | Why |
|---------|-----|
| Projectiles, bullets, arrows | Highest spawn rate in the game |
| Hit sparks, muzzle flashes, dust puffs | Short lifetime, high frequency |
| Damage numbers / floating text | One per hit, often several per frame |
| Enemies in a wave / horde game | Bursts of dozens at once |
| Audio players used for one-shots | Node creation plus stream setup |

| Do NOT pool | Why |
|-------------|-----|
| The player | One instance, created once |
| Level geometry / tilemaps | Created at load, lives for the level |
| UI screens | Instantiated on transition, not in steady state |
| Anything spawned less than once per second | The pool is more complexity than the allocation costs |
| Objects whose reset is more expensive than construction | Reset must be cheap and total, or pooling loses |

The threshold question: **does this get created during steady-state gameplay?** If no, do not pool it.

## Workflow 1: introduce a pool for a spawn-heavy scene

**Goal:** zero steady-state allocations for that entity.

1. **Phase 1 (read-only)** - measure or estimate spawn rate and lifetime. Read
   `context/performance-budgets.md` for the ceilings.
2. Size the pool from behavior, not intuition:

   ```bash
   python scripts/pool_sizing_calculator.py --name player_bullet \
       --spawn-rate 12 --lifetime 1.5 --burst 8 --bytes-per-instance 2048
   ```

   The recommended size accounts for the burst plus a safety margin, because a pool that runs dry falls
   back to `instantiate()` - the exact spike being removed.
3. Make the scene poolable: implement the **reset contract**
   (`configure()` / `activate()` / `deactivate()`), see `assets/poolable_projectile.gd`.
4. Register the pool with `PoolService` (autoload, see `context/project-structure-conventions.md`) and
   **prewarm** it at load time.
5. Replace the spawner's `instantiate()` with `pool.acquire(scene)` and the entity's `queue_free()` with
   `pool.release(self)`.
6. **Verify:**

   ```bash
   python scripts/instantiation_churn_scanner.py scripts/ --fail-on blocking
   ```

   Then take a 60-second capture on T1 and confirm 0 instantiations and 0 frees per frame in steady
   state, with no new stutters.

## Workflow 2: remove C# allocation churn from a hot path

**Goal:** zero managed allocations per frame in `_Process` / `_PhysicsProcess`.

1. Scan:

   ```bash
   python scripts/instantiation_churn_scanner.py scripts/csharp --fail-on any
   ```

2. Fix by category (rules P3, P6, P7):
   - `new X(...)` -> reuse a field, or use a value type / `struct`.
   - LINQ -> an explicit `for` over a cached list.
   - String interpolation / `GD.Print` -> build outside the loop, rate-limit, or strip in release.
   - Closures capturing locals -> a method group or a `Callable` created once.
3. Pre-allocate the containers the loop needs, in `_Ready()`, and `Clear()` them per frame instead of
   creating new ones.
4. **Verify:** scanner clean, and a capture shows the GC-related spikes gone (a flat p99 is the proof,
   not a lower average).

## Workflow 3: diagnose "the pool did not help"

**Goal:** find why stutter survived pooling.

| Symptom | Likely cause | Check |
|---------|--------------|-------|
| Spikes remain at the same frequency | The pool runs dry and falls back to `instantiate()` | Log dry-pool events; re-run the sizing calculator with the real burst |
| Spikes moved to release time | `deactivate()` is doing expensive work (rebuilding state, re-creating children) | Reset must be O(1)-ish: reposition, re-enable, clear timers |
| Memory grows over a session | Released instances are not returned, or the pool grows unbounded on demand | Assert pool size stays at prewarm count; look for a missing `release` path |
| First use of each entity still spikes | Prewarm did not actually instantiate (lazy pool) | Prewarm must create instances at load, not on first `acquire` |
| Objects behave wrong after reuse | Reset is incomplete: leftover velocity, timers, connected signals | Reset every field the entity mutates; disconnect one-shot connections |
| Frame time worse than before | The pooled scene is heavy and all instances stay in the tree processing | Deactivate means `set_process(false)`, `set_physics_process(false)`, `visible = false`, monitoring off |

## The reset contract (non-negotiable)

A poolable instance implements exactly three entry points:

| Method | Responsibility |
|--------|----------------|
| `configure(...)` | Receive every dependency and parameter for this use, in **one** call (composition root pattern) |
| `activate()` | Enable processing, visibility, collision monitoring; start the lifetime timer |
| `deactivate()` | Disable all of the above, clear transient state, and release back to the pool |

Rules:

1. `deactivate()` clears **every** field the instance mutates. A missed field is a bug that appears
   only after reuse - the hardest class of bug to reproduce.
2. One-shot signal connections made in `activate()` are disconnected in `deactivate()`.
3. A pooled instance never calls `queue_free()` on itself. It releases.
4. Deactivated instances stay in the tree but must cost nothing: no `_process`, no `_physics_process`,
   no monitoring, not visible.
5. `configure()` never reads the world (no `get_node`, no group queries) - everything arrives as
   arguments.

## Tools

| Tool | Purpose |
|------|---------|
| `scripts/pool_sizing_calculator.py` | Derive pool size from spawn rate x lifetime + burst + margin; `--spec` for many pools at once; ceilings via `--max-pool` / `--max-bytes` |
| `scripts/instantiation_churn_scanner.py` | Find per-frame allocation churn (P1-P8): instantiate/free/load/duplicate in hot paths, C# `new`, LINQ, string building, and instantiate+free churn pairs |

```bash
python scripts/pool_sizing_calculator.py --help
python scripts/pool_sizing_calculator.py --spec pools.json --json
python scripts/instantiation_churn_scanner.py --help
python scripts/instantiation_churn_scanner.py scripts/ scenes/ --json | python -m json.tool > /dev/null
```

## References

| File | Contents |
|------|----------|
| `references/pooling_patterns.md` | Pool topologies (per-scene, shared, tiered), prewarm strategies, dry-pool policies, parenting and transform rules, pooling with physics bodies, testing a pool |
| `references/gc_and_allocation.md` | Where allocations come from in GDScript and C#, RefCounted vs Object, struct-vs-class decisions, buffer reuse, measuring allocation, and what is safe to ignore |

## Assets

| File | Use |
|------|-----|
| `assets/node_pool.gd` | A pool: prewarm, acquire, release, dry-pool policy, statistics for debugging |
| `assets/poolable_projectile.gd` | A projectile implementing the full reset contract (configure / activate / deactivate) |

## Anti-patterns this skill refuses to produce

- `instantiate()` or `queue_free()` inside `_process` / `_physics_process`.
- A pool that grows without bound on demand (that is an allocator with extra steps).
- A lazy pool that "prewarms" on first use, moving the spike instead of removing it.
- `deactivate()` that only hides the node while it keeps processing and colliding.
- A poolable instance that reads the world in `configure()`.
- A pool whose size was chosen because "64 looks fine".
- Pooling the player, the level, or anything created once.

## Success criteria

1. `instantiation_churn_scanner.py` reports **zero BLOCKING** findings over `scripts/` and `scenes/`.
2. A 60-second T1 capture in steady state shows **0** instantiations and **0** `queue_free` calls per
   frame, and **zero** stutters (>= 33.3 ms frames).
3. Every pool's size comes from `pool_sizing_calculator.py`, with its inputs recorded in the work-item
   spec.
4. Pool size after 10 minutes of play equals the prewarm count (no silent growth).
