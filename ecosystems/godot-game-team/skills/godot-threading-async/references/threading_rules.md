# Threading Rules in Godot 4

The main-thread rule, the primitives, the deferred hop, and how to debug a race you cannot reproduce.

---

## 1. The rule

**Only the main thread may touch the SceneTree, Nodes, and most Resources.**

Violations do not raise a clean error at the point of the mistake. They produce:

- crashes minutes later, in unrelated code,
- scenes that behave differently on one machine than another,
- "impossible" states (a freed node that still processes),
- bugs that vanish when you add a `print`, because timing changed.

That asymmetry - cheap to break, expensive to diagnose - is why the linter treats every tree touch inside
a thread body as BLOCKING rather than advisory.

---

## 2. Choosing a primitive

| Primitive | Use for | Notes |
|-----------|---------|-------|
| `WorkerThreadPool.add_task(callable)` | A discrete unit of work | Returns a task id; the pool is engine-managed. **Default choice.** |
| `WorkerThreadPool.add_group_task(...)` | The same work over a range (N chunks) | Parallel fan-out with one wait |
| `Thread` | Long-running work with its own loop (streaming) | You own its lifetime: `wait_to_finish()` is mandatory |
| `Mutex` | Guarding shared mutable state | Lock the smallest possible region |
| `Semaphore` | Producer/consumer handoff | Pair with a worker loop; avoids busy-waiting |
| `ResourceLoader.load_threaded_request/get` | Loading resources | The only sanctioned way to load off the main thread |
| C# `Task.Run` + `CallDeferred` | C#-side offload | See `csharp_async_rules.md` |

`WorkerThreadPool` beats a raw `Thread` for anything task-shaped: no thread creation cost, no lifetime to
manage beyond the id, and the engine already sizes the pool to the machine.

---

## 3. The deferred hop

```gdscript
# On the thread: compute only.
func _work(snapshot: Dictionary) -> void:
    var result := _compute(snapshot)          # plain data in, plain data out
    call_deferred("_apply", result)           # the ONLY way back

# On the main thread: apply.
func _apply(result: PackedInt32Array) -> void:
    _spawn_from(result)                        # tree access is legal here
```

Mechanics worth knowing:

- `call_deferred` queues the call to run on the main thread at the next safe point (idle time).
- `Object.set_deferred("property", value)` is the property equivalent.
- Arguments are copied/marshalled - pass plain data, not references to things the thread still mutates.
- Deferred calls run **after** the current frame's processing, so a result produced mid-frame lands next
  frame. Design for that one-frame latency instead of fighting it.
- Emitting a signal from a thread does **not** defer: listeners run on the calling thread. That is why
  signal emission inside a thread body is a BLOCKING finding (T3); emit through `call_deferred`.

---

## 4. Shared state: guard it or transfer it

Two acceptable models, in order of preference:

**Ownership transfer (preferred).** The thread owns its data, and hands it over exactly once in the
deferred call. No lock is needed because no two threads ever see it at the same time.

**Guarded sharing.** When the main thread must read progress or partial results:

```gdscript
var _mutex := Mutex.new()
var _progress: float = 0.0

# thread
_mutex.lock()
_progress = done / float(total)
_mutex.unlock()

# main thread
_mutex.lock()
var p := _progress
_mutex.unlock()
```

Rules:

1. Lock the smallest region: never hold a lock across a computation.
2. Never lock in `_process` for longer than a read.
3. Never call into unknown code while holding a lock (deadlock risk).
4. One mutex per piece of state; two mutexes acquired in different orders is a deadlock waiting for load.
5. `PackedArray` types copy on assignment, which makes handing a snapshot over cheap and safe.

---

## 5. Determinism

Threading makes ordering non-deterministic, which breaks replays, tests, and "same seed, same result"
promises. Keep determinism by construction:

- Seed every generator on the main thread and pass the seed into the task (rule T8).
- Never let two tasks write into the same output in a racy order; give each a disjoint range
  (`add_group_task` does this naturally).
- Merge partial results in a fixed order on the main thread, not in completion order.
- Do not read the clock inside a task and use it as data.

If a test cannot be made deterministic with a threaded system, the test drives the synchronous path
(compute the same function inline) and a separate test asserts the threaded path produces the same result.

---

## 6. Teardown ordering (the failure that ships)

The classic crash: the player changes scene while a task is running; the task finishes and its deferred
call lands on a freed object.

Defenses, all of them:

1. Keep the task id and `wait_for_task_completion()` in `_exit_tree()` (T5/T7).
2. In the deferred handler, check `is_instance_valid(self)` before touching anything (cheap insurance).
3. Prefer tasks whose duration is bounded and short enough that waiting at teardown is not a visible
   stall.
4. For `Thread`, `wait_to_finish()` is not optional - the engine warns when a running thread is freed, and
   the behavior after that is undefined.
5. Test it explicitly: start the work, immediately change scene, assert no errors. That test finds this
   bug class before players do.

---

## 7. Debugging a race

| Symptom | Likely cause | Probe |
|---------|--------------|-------|
| Crash in unrelated code, minutes later | Tree touched off-thread earlier | Run the linter; audit every thread body |
| Works in the editor, crashes in the export | Timing differences expose the race | Same test with `--headless`; add teardown test |
| Result sometimes empty | Main thread read before the task wrote | Guard with a mutex or wait for completion |
| Value occasionally stale by one frame | Deferred latency (expected) | Design for it, or wait for the task |
| Two runs with the same seed differ | Randomness or completion-order merging inside the task | Move seeding out; merge in fixed order |
| Deadlock/freeze on quit | `wait_to_finish` while the thread waits on the main thread | Never block the main thread on a thread that needs it |

The linter finds the *cause class* statically; these probes narrow the specific instance.

---

## 8. Checklist before handoff

- [ ] The work was proven expensive by a capture before it was threaded.
- [ ] Inputs are snapshotted as plain data on the main thread.
- [ ] Thread body touches no node, emits no signal, awaits nothing, loads nothing.
- [ ] Results return via `call_deferred`; handlers validate `is_instance_valid`.
- [ ] Shared state is either transferred once or guarded by a mutex with minimal scope.
- [ ] Seeds and merge order are fixed, so results are reproducible.
- [ ] Task ids kept; `wait_for_task_completion` / `wait_to_finish` at teardown.
- [ ] A "change scene while running" test passes with no errors.
- [ ] `thread_safety_linter.py` clean (no BLOCKING).
