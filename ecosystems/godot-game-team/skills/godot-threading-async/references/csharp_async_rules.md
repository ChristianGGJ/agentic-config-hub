# C# async/await Rules Inside a Godot 4 Process

.NET async habits learned in ASP.NET or WPF do not transfer cleanly to a game engine. This reference is
the delta: what Godot does not provide, what that changes, and the shapes that work.

---

## 1. The missing piece: no SynchronizationContext guarantee

In a UI framework, `await` resumes on the UI thread because the framework installs a
`SynchronizationContext`. **Godot does not guarantee that.** After an `await`, the continuation may run on
a thread-pool thread.

Consequence: everything after an `await` is suspect until proven main-thread.

```csharp
var data = await Task.Run(() => Compute());   // continuation may be off the main thread
AddChild(node);                               // BLOCKING defect (T1)
CallDeferred(MethodName.Apply, data);         // correct: hop back explicitly
```

Rule: **after an await, marshal before touching the tree.** `CallDeferred` is the marshal.

---

## 2. `async void` is banned

| Problem | Consequence |
|---------|-------------|
| Cannot be awaited | Nothing can wait for it at teardown |
| Exceptions are unobserved | The failure disappears; the game continues in a broken state |
| No cancellation handle | The work runs to completion after the scene is gone |

Return `Task` instead. If a caller genuinely cannot await (a signal handler), the method still returns
`Task`, and the handler wraps it:

```csharp
private void OnButtonPressed()
{
    _ = SafeRunAsync();     // explicit discard, with try/catch inside
}

private async Task SafeRunAsync()
{
    try { await DoWorkAsync(); }
    catch (Exception e) { GD.PushError($"work failed: {e.Message}"); }
}
```

---

## 3. Sync-over-async is banned

`.Result`, `.Wait()`, `GetAwaiter().GetResult()` on the main thread either stall the frame (visible
stutter) or deadlock. There is no "quick" version of this: if the value is needed synchronously, the work
belongs inline, not in a task.

---

## 4. Cancellation is part of the design, not an extra

Every task that can outlive a scene needs a `CancellationTokenSource`:

```csharp
private CancellationTokenSource _cts;

public async Task StartAsync()
{
    _cts?.Cancel();
    _cts = new CancellationTokenSource();
    await LoopAsync(_cts.Token);
}

private async Task LoopAsync(CancellationToken token)
{
    while (!token.IsCancellationRequested)
    {
        await Task.Delay(16, token).ConfigureAwait(false);
    }
}

public override void _ExitTree()
{
    _cts?.Cancel();
    _cts?.Dispose();
    _cts = null;
}
```

`ConfigureAwait(false)` documents that the continuation does not need a captured context - which in Godot
is true anyway, and stating it prevents a false expectation.

---

## 5. `await ToSignal(...)` vs `await Task`

| Form | Runs on | Use for |
|------|---------|---------|
| `await ToSignal(timer, Timer.SignalName.Timeout)` | Main thread (engine-driven) | Waiting for game events: animations, timers, scene signals |
| `await Task.Run(() => ...)` | Thread pool | CPU work that must leave the main thread |
| `await Task.Delay(ms)` | Thread pool continuation | Polling loops; never for gameplay timing (use a `Timer`) |

`ToSignal` is the correct way to wait for *game* time; `Task.Delay` is wall-clock and ignores
`Engine.TimeScale`, pausing, and frame rate - using it for gameplay timing produces bugs that only appear
when the game is paused or slowed.

---

## 6. Exceptions

- Inside `Task.Run`, an exception is captured in the task and rethrown at the `await`. Without an `await`
  or a `try/catch`, it is silently lost.
- Godot does not print unobserved task exceptions the way it prints script errors. Always wrap the outer
  call.
- Log with `GD.PushError` so the message lands in the engine log alongside script errors, not only in
  stdout.

---

## 7. Thread-pool starvation

A game process has few cores and the engine already uses several. Rules:

1. Do not spawn many concurrent `Task.Run` calls - use `WorkerThreadPool.AddTask` (engine-managed sizing)
   or bound concurrency with a `SemaphoreSlim`.
2. Never do blocking IO inside `Task.Run` on a hot path; prefer the engine's threaded loader for resources.
3. Long-running loops belong on a dedicated `Thread` (with `Join` at teardown), not on a pool thread.

---

## 8. What to test

| Test | Proves |
|------|--------|
| Start work, immediately change scene | No deferred call lands on a freed object; cancellation works |
| Start work twice quickly | The second call cancels or refuses; no double-apply |
| Force the task to throw | The failure is logged, and the game stays consistent |
| Compute the same input inline vs threaded | Same result (determinism) |
| Capture during the work | No frame over budget on the main thread |

---

## 9. Checklist before handoff

- [ ] No `async void`; every async method returns `Task`.
- [ ] No `.Result` / `.Wait()` / `GetAwaiter().GetResult()`.
- [ ] Every await that precedes tree access is followed by `CallDeferred`.
- [ ] `CancellationTokenSource` created per run and cancelled in `_ExitTree`.
- [ ] Outer calls wrapped in try/catch with `GD.PushError`.
- [ ] Gameplay timing uses `ToSignal`/`Timer`, not `Task.Delay`.
- [ ] Concurrency bounded (engine pool or `SemaphoreSlim`).
- [ ] `thread_safety_linter.py` and `interop_boundary_scanner.py` both clean; `dotnet build` clean.
