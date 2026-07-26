---
name: "godot-csharp-gdscript-interop"
description: "Use when C# and GDScript must meet in a Godot 4 project: choosing which language owns a subsystem, exposing a C# system to GDScript (or the reverse) with [Export] / [Signal], passing collections across the boundary, replacing string-based Call(\"method\") bridges, fixing per-frame marshalling costs, handling async/await plus CallDeferred, or scanning the boundary with interop_boundary_scanner.py."
---

# C# / GDScript Interop for Godot 4

## Overview

A mixed-language Godot project earns real benefits - typed, testable, engine-free core logic in C#;
fast-iterating scene glue and editor tooling in GDScript - and pays for them in exactly one place:
**the boundary**. Every crossing marshals data through `Variant`, loses compile-time checking when it
goes through strings, and costs allocations when containers convert.

This skill owns the boundary: where it is, how to cross it correctly, and how to keep it out of hot
paths. Which subsystem uses which language is ground truth in
`context/language-split-policy.md`; this skill implements that policy.

## The four facts that shape every decision

1. **No cross-language inheritance.** A GDScript class cannot extend a C# class and vice versa. The
   engine does not support it (rule I8). Composition and signals are the only legal bridges.
2. **Every crossing marshals through `Variant`.** Cost scales with argument count and type complexity.
   Godot-native types (`int`, `float`, `String`, `StringName`, `Vector2`, `Godot.Collections.*`,
   `Resource`) cross cheaply; BCL types (`List<T>`, `Dictionary<K,V>`) do not cross at all without a
   converting copy.
3. **String-based calls have no compile-time checking.** `obj.Call("do_thing")` compiles, ships, and
   fails at runtime after a rename. It is the last resort, confined to one bridge file.
4. **C# `async`/`await` does not guarantee returning to the main thread.** Touching Nodes after an
   `await` requires marshalling back with `CallDeferred`.

## Workflow 1: expose a C# system to GDScript

**Goal:** a typed, discoverable surface with no string calls.

1. **Phase 1 (read-only)** - read `context/language-split-policy.md` to confirm the subsystem's owner
   language, and `context/godot-engine-facts.md` for the C# rules (`partial`, `[Export]`, `[Signal]`).
2. Keep the **logic** in a plain C# class with no `Node` in it (testable engine-free).
3. Add a thin **facade node** (`public partial class CombatFacade : Node`) whose only job is to expose
   the logic to the engine:
   - inputs as `[Export]` properties or typed methods with Godot-native parameters,
   - outputs as `[Signal]` declarations, emitted with `EmitSignal(SignalName.X, ...)` (never a string
     literal, rule I2).
4. GDScript connects to the facade's signals by name and calls its typed methods directly. No
   `Call("...")` anywhere (rule I1).
5. **Verify:**

   ```bash
   python scripts/interop_boundary_scanner.py scripts/ --fail-on blocking
   ```

   Expected: zero BLOCKING findings. Then build: `dotnet build` must be clean, because a C# change is
   invisible to the editor until it compiles.

## Workflow 2: pass data across the boundary

**Goal:** one conversion at setup, zero per frame.

1. Classify the data: **primitive** (crosses free), **engine-native container** (crosses by reference),
   **BCL container** (does not cross - needs a converting copy), **object** (only `GodotObject`
   subclasses and `Resource` cross).
2. Choose the shape:

   | Case | Do this |
   |------|---------|
   | A handful of values | Pass primitives as method arguments |
   | A structured record | A `Resource` subclass, shared by both languages as data |
   | A list read every frame | Keep it as `Godot.Collections.Array` on both sides - no conversion |
   | A list built in C# and read once | Convert **once**, at setup, and cache the result |
   | A stream of per-frame values | Do not cross. Compute on the side that consumes it |

3. Never convert inside `_Process` / `_PhysicsProcess` (rule I3 escalates to BLOCKING there).
4. Cache `StringName` and `NodePath` in `static readonly` fields; constructing them per frame is a
   BLOCKING finding (rule I4).
5. **Verify:** scanner clean, and the frame budget unchanged (see the profiling skill).

## Workflow 3: async work that touches the scene

**Goal:** background work whose results reach the tree safely.

1. Do the work with `Task`/`await` (C#) or `WorkerThreadPool` (see the threading skill).
2. **Never** `async void` (rule I6): return `Task`, or wrap the body in try/catch - an unobserved
   exception in `async void` disappears.
3. **Never** block on a task (`.Result`, `.Wait()`, `GetAwaiter().GetResult()`, rule I7). On the main
   thread it stutters the game and can deadlock.
4. After the await, marshal back before touching Nodes:

   ```csharp
   var data = await LoadAsync(path);              // off the main thread
   CallDeferred(nameof(ApplyLoadedData), data);   // back on the main thread
   ```

5. **Verify:** scanner clean; a GUT/integration test proves the result lands and the scene stays valid.

## Rule reference (interop_boundary_scanner.py)

| Rule | Finding | Severity | Fix |
|------|---------|----------|-----|
| I1 | `obj.Call("method")` / `obj.call("method")` | ADVISORY (BLOCKING in a hot path) | Signal or typed reference; confine strings to one bridge |
| I2 | `EmitSignal("name")` / `emit_signal("name")` | ADVISORY | `SignalName.X` (C#) or `x.emit()` (GDScript) |
| I3 | Container conversion across the boundary | ADVISORY (BLOCKING in a hot path) | Convert once at setup, or stay engine-native |
| I4 | `new StringName(...)` in a hot path | BLOCKING | Cache in a `static readonly` field |
| I5 | `Variant` conversion in a hot path | ADVISORY | Pass primitives; convert outside the loop |
| I6 | `async void` | BLOCKING | Return `Task` |
| I7 | `.Result` / `.Wait()` / `GetAwaiter().GetResult()` | BLOCKING | `await`, then `CallDeferred` |
| I8 | GDScript extends a `.cs` script | BLOCKING | Composition + signals (the engine forbids it) |
| I9 | `[Signal]` declared, never emitted | ADVISORY | Emit it or delete it |

Suppression requires a reason: `// interop-ok: single bridge file, tracked by GDT-ARC-009`.

## Tools

| Tool | Purpose |
|------|---------|
| `scripts/interop_boundary_scanner.py` | Scan `.cs`/`.gd` for I1-I9 with hot-path escalation; `--json` for CI, `--extra-hot` for project-specific per-frame functions |

```bash
python scripts/interop_boundary_scanner.py --help
python scripts/interop_boundary_scanner.py scripts/csharp scripts/gd
python scripts/interop_boundary_scanner.py scripts/ --json | python -m json.tool > /dev/null
```

## References

| File | Contents |
|------|----------|
| `references/interop_rules.md` | Marshalling cost model, type crossing table, `partial`/`[Export]`/`[Signal]` rules, build and reload facts, testability split, C# hot-path allocation sources |
| `references/bridging_patterns.md` | The four sanctioned bridges (facade node, signal bridge, data resource, buffer read-once), when each applies, and the anti-bridges to refuse |

## Assets

| File | Use |
|------|-----|
| `assets/CombatFacade.cs` | Facade node: engine-free C# logic exposed through `[Export]` + typed `[Signal]` emission |
| `assets/facade_listener.gd` | GDScript side: connects to the facade's signals and calls typed methods, no string calls |

## Anti-patterns this skill refuses to produce

- A GDScript class attempting to extend a C# class (or the reverse).
- `Call("method_name")` used as the normal way to talk between languages.
- `List<T>` <-> `Godot.Collections.Array` conversion inside `_Process` / `_PhysicsProcess`.
- `new StringName("...")` or `new NodePath("...")` per frame.
- `async void` anywhere, or `.Result` on the main thread.
- The same subsystem implemented in both languages "because it was easier here".
- A C# class that cannot be constructed without a `Node` (untestable core).

## Success criteria

1. `interop_boundary_scanner.py` reports **zero BLOCKING** findings across `scripts/`.
2. Every cross-language surface is typed: `[Export]` properties, typed methods, `SignalName` emission.
3. Zero conversions and zero `StringName` allocations inside hot paths.
4. The C# core of each subsystem has at least one test that runs with no `Node` present.
