---
name: "godot-threading-async"
description: "Use when heavy work must leave the main thread in Godot 4: procedural generation, save/load IO, pathfinding batches or asset streaming with WorkerThreadPool, Thread/Mutex/Semaphore, threaded resource loading, or C# async/await plus CallDeferred - and when a threaded change must be proven safe with thread_safety_linter.py."
---

# Threading and Async Work in Godot 4

## Overview

One rule governs every threaded change in Godot: **only the main thread may touch the SceneTree, Nodes,
and most Resources.** Break it and the failure is not a clean exception - it is a crash minutes later, a
corrupted scene, or a bug that appears on one machine out of five.

This skill owns offloading work safely: which work qualifies, which primitive to use, how results come
back, and how the linter proves it. Deciding *whether* something is slow enough to need a thread is the
profiling skill's job - threading a system that costs 0.3 ms adds risk and buys nothing.

## What qualifies for a thread

| Good candidate | Why |
|----------------|-----|
| Procedural generation (map, dungeon, noise) | Pure computation over data, no node access |
| Save serialization / file IO | Bounded, self-contained, must not stall the frame |
| Batch pathfinding or line-of-sight precomputation | Data in, data out |
| Asset streaming (via `load_threaded_request`) | Engine-supported threaded path |
| Expensive analysis (level validation, statistics) | Read-only over data snapshots |

| Poor candidate | Why |
|----------------|-----|
| Anything that must touch nodes throughout | Every touch needs a deferred hop; the hops cost more than the work |
| Per-frame gameplay logic | Synchronization overhead exceeds the win; determinism suffers |
| Physics or movement | The engine owns the physics thread model already |
| Work under ~1 ms | Thread setup and marshalling dominate |
| Anything whose result is needed this frame | You will block, which is worse than doing it inline |

## The offload pattern (the only shape this skill ships)

```
1. Main thread: snapshot the inputs into plain data (no Node references).
2. Thread:      compute. Touch nothing from the tree. Produce plain data.
3. Main thread: apply the result via call_deferred / CallDeferred.
4. Teardown:    wait for the task (wait_for_task_completion / WaitToFinish) before the owner dies.
```

Every step is load-bearing. Step 1 is what makes step 2 legal; step 4 is what stops a thread from
outliving the object it writes into.

## Workflow 1: offload a heavy computation (GDScript)

**Goal:** the frame stays inside budget while the work happens elsewhere.

1. **Phase 1 (read-only)** - confirm with a capture that the work is actually expensive (profiling skill),
   and read `context/godot-engine-facts.md` (thread rules).
2. Snapshot inputs on the main thread into a `Dictionary` / `Array` of primitives.
3. Start the task and **keep the id**:

   ```gdscript
   _task_id = WorkerThreadPool.add_task(_generate.bind(snapshot))
   ```

4. In the task body: no `get_node`, no `get_tree`, no signal emission, no `await`, no `load()`.
   Compute and return data.
5. Apply on the main thread:

   ```gdscript
   call_deferred("_apply_result", result)
   ```

6. Wait at teardown:

   ```gdscript
   func _exit_tree() -> void:
       if _task_id != -1:
           WorkerThreadPool.wait_for_task_completion(_task_id)
   ```

7. **Verify:**

   ```bash
   python scripts/thread_safety_linter.py scripts/ --fail-on blocking
   ```

   Expected: zero BLOCKING findings. Then re-capture: the frame spike must be gone, not moved.

## Workflow 2: async work in C#

**Goal:** background work whose results reach the tree safely.

1. `await Task.Run(() => ...)` for the computation; the lambda touches no Godot node.
2. **Never** `async void`; return `Task` so failures are observable (the interop skill's rule I6).
3. **Never** block with `.Result` / `.Wait()` (rule I7) - on the main thread that is a stall or a deadlock.
4. After the await, marshal back before touching anything:

   ```csharp
   var result = await Task.Run(() => Generate(snapshot));
   CallDeferred(MethodName.ApplyResult, result);
   ```

5. Guard shared state with `lock` / `Interlocked`, or transfer ownership once (preferred: the thread owns
   its data and hands it over in a single deferred call).
6. Cancel at teardown: keep a `CancellationTokenSource`, cancel it in `_ExitTree`.
7. **Verify:** linter clean, `dotnet build` clean, and no scene errors during a teardown-while-running test
   (start the work, change scene immediately).

## Workflow 3: threaded resource loading

**Goal:** load without freezing, without touching resources off-thread yourself.

1. Request from the **main thread**:

   ```gdscript
   ResourceLoader.load_threaded_request(path)
   ```

2. Poll status in `_process` and read only when complete:

   ```gdscript
   var status := ResourceLoader.load_threaded_get_status(path, progress)
   if status == ResourceLoader.THREAD_LOAD_LOADED:
       var res := ResourceLoader.load_threaded_get(path)
   ```

3. Do **not** call `ResourceLoader.load()` from your own thread (rule T6): the engine's threaded API exists
   precisely so you do not have to reason about resource thread-safety.
4. Show progress from the `progress` array - a loading screen that moves is why this pattern exists.
5. **Verify:** linter clean; loading a level shows no frame over 33.3 ms (`context/performance-budgets.md`).

## Rule reference (thread_safety_linter.py)

| Rule | Finding | Severity | Fix |
|------|---------|----------|-----|
| T1 | Node/SceneTree API in a thread body | BLOCKING | Compute, then `call_deferred` |
| T2 | `await` in a thread body | BLOCKING | Await only on the main thread |
| T3 | Signal emitted in a thread body | BLOCKING | Emit through `call_deferred` |
| T4 | A thread body writes shared state with no `Mutex`/`lock`/`Interlocked` in the file | ADVISORY | Guard shared state, or transfer ownership once |
| T5 | Fire-and-forget task: id never kept and the call is not awaited | ADVISORY | Keep the id and wait at teardown, or await it |
| T6 | `ResourceLoader.load()` in a thread body | ADVISORY | `load_threaded_request` from the main thread |
| T7 | `Thread.start()` without `wait_to_finish()` | BLOCKING | Join in `_exit_tree` |
| T8 | Randomness in a thread body | ADVISORY | Pass a seeded generator, or generate on the main thread |

Suppression requires a reason: `# thread-ok: value snapshotted before the task started`.

## Tools

| Tool | Purpose |
|------|---------|
| `scripts/thread_safety_linter.py` | Detect thread entry points (WorkerThreadPool, `Thread.start`, `Task.Run`, inline lambdas) and lint their bodies for T1-T8; `--json` for CI |

```bash
python scripts/thread_safety_linter.py --help
python scripts/thread_safety_linter.py scripts/gd scripts/csharp
python scripts/thread_safety_linter.py scripts/ --json | python -m json.tool > /dev/null
```

## References

| File | Contents |
|------|----------|
| `references/threading_rules.md` | The main-thread rule, `WorkerThreadPool` vs `Thread`, Mutex/Semaphore patterns, deferred hop mechanics, determinism, teardown ordering, debugging a race |
| `references/csharp_async_rules.md` | Task-based offload, no `SynchronizationContext` guarantee, cancellation, exception handling, `CallDeferred` marshalling, and the C# pitfalls that only appear in a Godot process |

## Assets

| File | Use |
|------|-----|
| `assets/worker_task.gd` | The GDScript offload pattern end to end: snapshot, task, deferred apply, teardown wait |
| `assets/AsyncResourceLoader.cs` | Threaded load with progress reporting, cancellation, and `CallDeferred` marshalling |

## Anti-patterns this skill refuses to produce

- Any `get_node`, `add_child`, `queue_free`, or property assignment on a node inside a thread body.
- Emitting a signal from a thread (listeners then run off the main thread).
- `await` inside a thread body.
- A `Thread` started and never joined, or a `WorkerThreadPool` task whose id is discarded.
- Blocking the main thread on a task result to "keep it simple".
- Threading a system that the profiler never showed as expensive.
- Sharing a mutable array between a thread and the main thread with no guard and no ownership transfer.

## Success criteria

1. `thread_safety_linter.py` reports **zero BLOCKING** findings across `scripts/`.
2. Every thread body operates on plain data; every result lands through `call_deferred` / `CallDeferred`.
3. Every task or thread is waited for (or cancelled) at teardown; changing scene while work runs produces
   no errors.
4. A capture proves the spike is gone, not relocated (profiling skill verdict IMPROVED).
