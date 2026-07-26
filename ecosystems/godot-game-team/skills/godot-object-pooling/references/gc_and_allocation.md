# Allocation and Garbage Collection in Godot 4 (GDScript + C#)

Where per-frame allocations come from, which ones matter, and how to remove them. Pooling nodes is the
big win; this reference covers everything else that allocates while the game runs.

---

## 1. Two different memory models

| Side | Model | Failure mode |
|------|-------|--------------|
| **GDScript / engine objects** | `RefCounted` objects are reference-counted and freed deterministically; `Object`/`Node` are manually freed (`free`, `queue_free`) | Leaks (never freed) and spikes from many frees in one frame |
| **C#** | .NET garbage collector; managed objects are collected in generations | GC pauses - a frame where the collector runs is a frame over budget |

Consequence: in GDScript the enemy is **churn** (create/destroy traffic); in C# it is churn **plus** the
collector's response to it. Both show up as stutter, never as a lower average FPS. Judge on p99 and
stutter count (`context/performance-budgets.md`).

---

## 2. GDScript allocation sources

| Source | Cost | Fix |
|--------|------|-----|
| `Scene.instantiate()` | High: object graph + resource resolution | Pool |
| `X.new()` on an `Object`/`RefCounted` subclass | Medium | Reuse a preallocated instance |
| `Array`/`Dictionary` literal inside a loop | Medium | Preallocate and `clear()`; or `resize()` once |
| `duplicate()` on a Resource | High: deep copy | Duplicate once at setup |
| `load()` per frame | Very high (cache lookup or disk) | `preload()` at parse time, or load once in `_ready` |
| String formatting (`%`, `+`) | Medium | Build outside the loop |
| Lambdas created per frame | Medium | Create once, store in a field |
| `get_nodes_in_group()` | Medium (builds an array) | Cache the list, update on tree changes |

`RefCounted` is the right base class for a short-lived helper: it is freed the moment the last reference
drops, with no `queue_free()` and no leak risk. `Object` requires manual freeing and is a leak waiting to
be forgotten.

---

## 3. C# allocation sources

| Source | Why it allocates | Fix |
|--------|------------------|-----|
| `new` on any class | Heap object | Pool, reuse a field, or use a `struct` |
| LINQ (`Where`, `Select`, `OrderBy`, `ToList`) | Enumerators, closures, result collections | Explicit `for` over a cached list |
| Closures capturing locals | A display class per capture | Method group, or a `Callable` created once |
| `string` interpolation / concatenation | New string per call | Build outside the loop; rate-limit logs |
| Boxing a value type into `object` / `Variant` | A heap box | Keep the typed path |
| `foreach` over an interface-typed collection | Enumerator allocation for some types | Index a `List<T>` or iterate the concrete type |
| `new List<T>()` per frame | Backing array | Preallocate in `_Ready`, `Clear()` per frame |
| `Godot.Collections.Array` conversions | Copy + per-element marshalling | Stay engine-native across the boundary |
| `params` arrays / varargs | Array per call | Fixed-arity overloads |

### struct vs class

Use a `struct` when the type is small (a few fields), immutable in practice, and short-lived: damage
results, grid coordinates, spawn parameters. It lives on the stack and never sees the collector. Use a
`class` when identity matters, when it is large, or when it is stored long-term.

Caveat: a `struct` boxed into `Variant` to cross the boundary allocates anyway - so keep boundary
payloads primitive.

---

## 4. The buffer-reuse pattern (the single highest-value C# habit)

```csharp
// Allocated ONCE. Never re-created.
private readonly List<Node2D> _visible = new(64);
private readonly Godot.Collections.Array _bridgeBuffer = new();

public override void _PhysicsProcess(double delta)
{
    _visible.Clear();                  // reuse, no allocation
    for (int i = 0; i < _candidates.Count; i++)
    {
        if (IsVisible(_candidates[i]))
        {
            _visible.Add(_candidates[i]);
        }
    }
}
```

Applies equally in GDScript with a member `Array` plus `clear()`. The rule: **containers used every frame
are created once and cleared, never re-created.**

---

## 5. Measuring instead of guessing

| Question | Instrument |
|----------|-----------|
| Is memory growing? | `Performance.get_monitor(Performance.MEMORY_STATIC)` sampled every second; growth > 5% over 10 minutes is a leak until proven otherwise |
| Are nodes leaking? | `Performance.OBJECT_NODE_COUNT` should be flat in steady state |
| Are we allocating per frame? | Node count flat + `instantiation_churn_scanner.py` clean + no frames over budget in the capture |
| Is the GC the cause of a spike? | Spikes at irregular intervals that disappear when the allocations in the hot path are removed |
| Which system allocates? | Bisect: disable systems one at a time in a capture; the profiler's script timings point at the frame, the churn scanner points at the line |

The engine profiler shows time, not allocations. That is why the static scanner exists: it finds the
cause on paper, and the capture confirms the effect.

---

## 6. What is safe to ignore

Optimizing these wastes the effort that the real fixes need:

- Allocations during **level load** or scene transition (they are on the load budget, not the frame
  budget).
- One-time setup allocations in `_ready` / `_Ready`.
- A handful of allocations on discrete gameplay events (one string per level-up).
- Micro-optimizing arithmetic while the same function still instantiates nodes.
- Object pooling for entities spawned less than once per second.

The order of operations is always: **remove per-frame node churn -> remove per-frame allocations ->
then, and only then, consider arithmetic.**

---

## 7. Checklist before handoff

- [ ] No `instantiate()` / `queue_free()` / `load()` in a hot path.
- [ ] Containers used per frame are preallocated and cleared, never re-created.
- [ ] No LINQ, closures, boxing, or string building in C# hot paths.
- [ ] Short-lived C# helpers are `struct`s or pooled; long-lived ones have one clear owner.
- [ ] `MEMORY_STATIC` and `OBJECT_NODE_COUNT` are flat across a 10-minute session.
- [ ] `instantiation_churn_scanner.py --fail-on any` reviewed; every remaining ADVISORY has a reason.
