---
name: "language-split-policy-context"
version: "1.0.0"
description: "The canonical C# vs GDScript boundary per subsystem, interop cost facts, and the hard rules that keep the two languages from meeting in a hot path."
type: "context"
---

> READ-ONLY GROUND TRUTH. This pack states WHICH language owns WHICH subsystem and what crossing
> the boundary costs. It is the authority an agent cites when choosing a language for a new file.
> Marked **REVIEW**: the split below is the recommended professional default for a Godot 4.5
> C#+GDScript project; the human confirms or edits it in the Wave 1 gate.

## Principle

One subsystem, one language. The language is chosen by the subsystem's dominant property:

- **Determinism, heavy data, arithmetic, testability outside the engine -> C#.**
- **Scene wiring, editor-facing behavior, short glue, rapid iteration -> GDScript.**

## Canonical split (REVIEW)

| Subsystem | Language | Why |
|-----------|----------|-----|
| Core simulation / rules (damage formulas, economy, progression math) | **C#** | Deterministic, unit-testable without the engine, strongly typed |
| Save / load, serialization, migrations, encryption | **C#** | Needs precise types, versioned schemas, and stream control |
| Inventory, crafting, stat systems (data-heavy models) | **C#** | Collections and struct-heavy data benefit from typed containers |
| Object pools and allocation-sensitive systems | **C#** | Explicit control of allocation; measurable GC pressure |
| Threaded work (procedural generation, batch IO) | **C#** | `Task`/`WorkerThreadPool` ergonomics and cancellation |
| Automated tests of the core | **C#** | Test runner integration; engine-free assertions |
| Scene glue (wiring nodes, playing animations, camera follow) | **GDScript** | Short, iterated constantly, lives next to the scene |
| State machine nodes and behavior-tree leaves that only drive nodes | **GDScript** | Editor-visible, hot-reloadable, tiny |
| UI controllers and HUD | **GDScript** | Signals + node paths, iteration speed dominates |
| `@tool` scripts, editor plugins, gizmos, custom inspectors | **GDScript** | No build step, no assembly reload while editing |
| Shader code | `.gdshader` | Godot Shading Language only |
| Deterministic tests of node behavior in-engine | **GDScript (GUT)** | Runs inside the SceneTree |

## Hard rules (checkable)

1. **No cross-language call inside a hot path.** `_process`, `_physics_process`, per-frame
   signal handlers, and any loop over more than ~100 items must not call across the C#/GDScript
   boundary. Cross-language traffic happens at setup time, on discrete events, or through a
   buffer read once per frame.
2. **No cross-language inheritance.** The engine does not support it. Bridging is composition
   plus signals plus exported references only.
3. **Signals are the default bridge.** A C# system publishes results by emitting a signal or
   writing to a plain data object; GDScript listens. The reverse holds too.
4. **String-based dynamic invocation (`Call("method_name")` / `call("method_name")`) is a last
   resort.** It defeats compile-time checking and is slower than a signal. Every occurrence in
   generated code must be justified in the change manifest.
5. **Data crossing the boundary is `Variant`-compatible.** Godot-native types (`int`, `float`,
   `String`, `Vector2`, `Godot.Collections.Array`, `Godot.Collections.Dictionary`, `Resource`)
   cross safely. `System.Collections.Generic` types do **not** cross without conversion, and the
   conversion allocates.
6. **A subsystem never exists in both languages.** Two implementations of one rule is a defect,
   not redundancy.
7. **C# public surface reachable from GDScript is declared explicitly** with `[Export]`,
   `[Signal]`, or a documented public method, and its shape is stated in the work-item spec.

## Interop cost facts

| Operation | Cost class | Note |
|-----------|-----------|------|
| C# method call from GDScript (or reverse) | Marshalling per call | Cost scales with argument count and type complexity |
| Passing `Godot.Collections.Array` | Engine-backed, no copy of the container | Element access still marshals |
| Converting `List<T>` <-> `Godot.Collections.Array` | Allocation + per-element conversion | Never per frame |
| `String` <-> `StringName` | Conversion cost | Cache `StringName` in a static field for repeated use |
| Signal emission with 0-2 simple args | Cheap enough for discrete events | Not for per-frame streams |
| `Call("name", ...)` by string | Most expensive path | Avoid; prefer a signal or an exported reference |

## Directory consequence

- C# files live under `scripts/csharp/<Subsystem>/` with `PascalCase.cs` names matching the class.
- GDScript files live under `scripts/gd/<area>/` with `snake_case.gd` names.
- The exact tree is fixed by `project-structure-conventions.md`; this pack only fixes the
  language choice.

## Consequences for tests

- C# subsystems are tested engine-free where possible: pure classes, no `Node` in the logic path,
  dependencies injected.
- GDScript node behavior is tested in-engine with GUT.
- A C# class that cannot be constructed without a `Node` is a testability defect and is reported.

## VERIFY / REVIEW list

1. **REVIEW** the whole split table with the human in the Wave 1 gate.
2. **VERIFY** the installed .NET target framework and whether the project uses NativeAOT or the
   standard runtime (affects allowed C# features).
3. **REVIEW** whether GUT-only testing is acceptable for node behavior or a C# test runner
   (gdUnit4 / GoDotTest) is also adopted - recorded in `ci-build-facts.md`.

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest
naming this file; every change bumps the version. A subsystem's language is not changed by an
implementing agent - it escalates to the architect.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1), split table marked REVIEW. | cs-agentic-system-architect |
