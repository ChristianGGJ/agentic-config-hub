---
name: "godot-engine-facts-context"
version: "1.0.0"
description: "Pinned Godot 4.5 engine facts: versions, node lifecycle, main-loop order, signals, autoloads, free semantics, resource sharing, and thread rules."
type: "context"
---

> READ-ONLY GROUND TRUTH. This pack is the single source of truth for engine behavior in this
> ecosystem. Agents never invent an API: if a signature is not in this pack, they read the
> installed engine documentation or an existing working file before writing code.
>
> Facts marked **VERIFY** must be confirmed against the installed Godot version before Wave 5
> closes. A VERIFY fact is never used as the basis of a generated code path until confirmed.

## Pinned versions

| Item | Value |
|------|-------|
| Engine | Godot **4.5 stable**, .NET/Mono build (required for C#) |
| Dimension | 2D (3D nodes and 3D-only APIs are out of scope for this ecosystem) |
| Languages | GDScript 2.0 + C# |
| .NET target | `net8.0` - **VERIFY** against the installed Godot 4.5 .NET build |
| Renderer | Declared in `render-pipeline-facts.md` (project setting `rendering/renderer/rendering_method`) |
| Physics tick | 60 ticks/second (`physics/common/physics_ticks_per_second`), `max_physics_steps_per_frame` default 8 |

## Node lifecycle (order is a fact, not a preference)

1. `_init()` - object construction; the node is NOT in the tree; `get_node()` is invalid here.
2. `_enter_tree()` - the node entered the tree; parents exist; children may not be ready.
3. `@onready` variable initialization - resolved immediately before `_ready()`.
4. `_ready()` - called **bottom-up**: every child's `_ready()` runs before its parent's.
5. `_process(delta)` - once per rendered frame; `delta` is variable.
6. `_physics_process(delta)` - fixed step; may run 0, 1, or several times per rendered frame.
7. `_exit_tree()` - the node left the tree (may re-enter later).
8. `_notification(what)` - low-level hook (`NOTIFICATION_WM_CLOSE_REQUEST`, `NOTIFICATION_PREDELETE`, ...).

Additional facts:

- `_process` and `_physics_process` are only called when enabled; `set_process(false)` /
  `set_physics_process(false)` disable them per node. A node with both disabled still exists and
  still renders.
- `delta` is affected by `Engine.time_scale`.
- Input callbacks: `_input(event)` -> `_gui_input(event)` (Control) -> `_unhandled_input(event)`.
- `_draw()` runs only when the CanvasItem is redrawn; `queue_redraw()` schedules it.

## Freeing objects

| API | Semantics |
|-----|-----------|
| `queue_free()` | Deletion is deferred to the end of the current frame. Safe from inside signal handlers and physics callbacks. |
| `free()` | Immediate deletion. Unsafe while the object is in use (mid-signal, mid-physics). |
| `is_instance_valid(obj)` | True while the object still exists. Required before touching any stored reference that may have been freed. |
| `is_queued_for_deletion()` | True after `queue_free()` and before actual deletion. |

Facts:

- Accessing a freed object raises an error; a stored reference does **not** become `null`
  automatically.
- Signal connections are removed automatically when either side is freed.
- Node references held across frames must be validated with `is_instance_valid()` or held as
  weak references.

## Tree mutation during physics and signals

- Adding, removing, or reparenting nodes while the physics server is flushing queries fails with
  "Can't change this state while flushing queries".
- The rule: inside a physics callback or a signal emitted from physics, mutate the tree through
  `call_deferred("add_child", node)` / `call_deferred("queue_free")` / `set_deferred(...)`.
- `add_child(node)` sets ownership for the tree only; `owner` must be set explicitly for a node
  to be saved into a scene file.

## Signals

- Declaration: `signal damage_dealt(amount: int, source: Node)`.
- Emission: `damage_dealt.emit(amount, source)` (GDScript) / `EmitSignal(SignalName.DamageDealt, ...)` (C#).
- Connection: `signal_name.connect(callable)` with a `Callable`; flags include
  `CONNECT_ONE_SHOT`, `CONNECT_DEFERRED`, `CONNECT_PERSIST`.
- `await` suspends on a signal: `await get_tree().process_frame`, `await timer.timeout`.
- `yield` does not exist in GDScript 2.0 (Godot 3 only).
- Signals are synchronous by default: the emitter blocks until every listener returns, in
  connection order. `CONNECT_DEFERRED` moves the call to idle time.

## Autoloads (singletons)

- Configured in Project Settings; each autoload becomes a child of the root **before** the main
  scene loads, and is reachable by its configured global name.
- Autoload order is the configured order; an autoload must not depend on an autoload declared
  after it.
- Autoloads live for the whole process; they are the correct host for a global signal bus
  (see `signal-bus-contract.md`) and the wrong host for per-run gameplay state unless it is
  explicitly reset.

## Scenes and resources

| Fact | Detail |
|------|--------|
| Instantiation | `PackedScene.instantiate()` (Godot 4). `instance()` is Godot 3 and does not exist. |
| Preloading | `preload("res://...")` is GDScript-only and resolves at parse time. |
| Loading | `load()` / `ResourceLoader.load()` at runtime; `ResourceLoader.load_threaded_request()` for background loading. |
| Resource sharing | Resources are **shared references** by default. An `@export var stats: Resource` assigned in the editor is the SAME instance across every node using that scene unless `duplicate()` is called or `resource_local_to_scene` is set. |
| Unique names | `%NodeName` resolves a scene-unique node; it is stable against reparenting inside the scene. |
| Paths | `$Child/Grandchild` is `get_node("Child/Grandchild")`. Absolute paths (`/root/...`) couple a node to the whole tree. |
| File formats | `.tscn` / `.scn` scenes, `.tres` / `.res` resources, `.gdshader` shaders, `.uid` script identity files - **VERIFY** `.uid` behavior for the installed version. |

## Threads and thread safety

- The **SceneTree, Nodes, and most Resources are not thread-safe**. Only the main thread may
  touch them.
- Work on another thread hops back with `call_deferred(...)` / `Object.set_deferred(...)`.
- `WorkerThreadPool.add_task(callable)` returns a task id; `wait_for_task_completion(id)` blocks;
  `add_group_task(...)` fans out over a range.
- `Thread`, `Mutex`, and `Semaphore` exist for manual control; shared mutable state between
  threads requires a `Mutex`.
- Threaded resource loading: `ResourceLoader.load_threaded_request(path)` then
  `load_threaded_get_status(path)` and `load_threaded_get(path)`.
- C#: `async`/`await` uses .NET's scheduler and does **not** guarantee a return to the main
  thread; marshal back with `CallDeferred(...)`.

## Performance monitors (measurement facts)

`Performance.get_monitor(...)` exposes runtime counters used by the frame-budget tooling:

| Monitor | Meaning |
|---------|---------|
| `TIME_FPS` | Frames per second |
| `TIME_PROCESS` | Seconds spent in `_process` and idle logic last frame |
| `TIME_PHYSICS_PROCESS` | Seconds spent in physics last frame |
| `RENDER_TOTAL_DRAW_CALLS_IN_FRAME` | Draw calls last frame - **VERIFY** exact constant name in 4.5 |
| `RENDER_TOTAL_OBJECTS_IN_FRAME` | Objects submitted last frame - **VERIFY** |
| `MEMORY_STATIC` | Static memory in use |
| `OBJECT_NODE_COUNT` | Live node count |

The in-editor Profiler and the Monitors tab are the authoritative measurement surface; exported
counters above exist so builds can log the same numbers.

## GDScript 2.0 facts that change generated code

- Annotations: `@export`, `@export_range(0, 100)`, `@export_group`, `@onready`, `@tool`, `@rpc`.
- Typed arrays: `var enemies: Array[Node2D] = []`.
- Lambdas: `var f := func(x): return x * 2`.
- `super()` calls the parent implementation; `.method()` (Godot 3) is invalid.
- String names and paths are `StringName` / `NodePath` where declared as such.
- `CharacterBody2D` uses the `velocity` property plus `move_and_slide()` with no arguments.
- Godot 3 nodes do not exist: `KinematicBody2D` -> `CharacterBody2D`, `Spatial` -> `Node3D`.

## C# facts that change generated code

- Every class deriving from a Godot type must be declared `partial`:
  `public partial class Player : CharacterBody2D`.
- Members are exposed with `[Export]`; signals with
  `[Signal] public delegate void DamageDealtEventHandler(int amount);`.
- Lifecycle methods are PascalCase overrides: `_Ready()`, `_Process(double delta)`,
  `_PhysicsProcess(double delta)`. `delta` is a `double`.
- Emission uses `EmitSignal(SignalName.DamageDealt, amount)`.
- Marshalling between C# and the engine goes through `Variant`; `Godot.Collections.Array` and
  `Godot.Collections.Dictionary` are engine-backed containers, distinct from `System.Collections`.
- **Cross-language script inheritance is not supported**: a GDScript class cannot extend a C#
  class and vice versa. Composition and signals are the only legal bridges.
- C# code must be built before the editor or a run sees changes; editor C# hot reload is limited
  (**VERIFY** the exact behavior for the installed version).

## VERIFY list (must be resolved before Wave 5)

1. `.NET` target framework of the installed Godot 4.5 build.
2. `.uid` file semantics and whether they are committed.
3. Exact `Performance` monitor constant names for draw calls and objects in 4.5.
4. C# editor hot-reload behavior in 4.5.
5. Renderer-specific 2D batching details (tracked in `render-pipeline-facts.md`).

## Change Policy

Read-only ground truth. Agents load it, never edit it. Changes happen only through the 5-Phase
Protocol with an approved manifest naming this file, and every change bumps the version. If
observed engine behavior contradicts this pack, the agent reports the contradiction and stops -
it never silently picks a side.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1). | cs-agentic-system-architect |
