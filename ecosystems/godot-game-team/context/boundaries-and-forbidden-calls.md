---
name: "boundaries-and-forbidden-calls-context"
version: "1.0.0"
description: "Allowed and forbidden paths for agents, gated files, and the table of forbidden APIs and patterns every agent mirrors into its own Boundaries section."
type: "context"
---

> READ-ONLY GROUND TRUTH. Every boundary in this pack is mirrored **verbatim** into the Boundaries
> section of every agent it constrains - a boundary that exists only here is not enforced. The
> forbidden-call table is what the auditor and the linters check.

## Allowed write paths (per pod)

| Pod / agent | May create or modify |
|-------------|----------------------|
| `godot-tech-lead` | `PLAN.md`, `specs/GDT-*.md`, the ledger inside `MANIFEST.md` |
| `godot-architecture-agent` | `docs/adr/*.md`, `scripts/gd/**`, `scripts/csharp/**` (patterns and base classes only) |
| `godot-gameplay-agent` | `scripts/gd/**`, `scripts/csharp/**`, `scenes/actors/**`, `scenes/levels/**`, `data/**` |
| `godot-performance-agent` | `scripts/**`, `scenes/systems/**`, capture outputs under `profiling/` |
| `godot-graphics-agent` | `shaders/**`, `scenes/systems/postfx/**`, `assets/atlases/**`, `*.import` files |
| `godot-persistence-agent` | `scripts/csharp/Persistence/**`, `tests/fixtures/saves/**` |
| `godot-tooling-agent` | `addons/**`, `tools/**` |
| `godot-qa-agent` | `tests/**` |
| `godot-devops-agent` | `.github/workflows/**`, `.gitattributes`, `.gitignore`, CI scripts |
| `godot-code-auditor` | **nothing** - read-only role; it writes only its audit verdict as output |

Every write is additionally constrained by the approved spec/manifest for the task: a path being
in the table above does not authorize touching a file the manifest does not list.

## Gated files (change only with an explicit human order at a gate)

| File / path | Why |
|-------------|-----|
| `project.godot` | Renderer, physics tick, autoloads, input map, window settings - one line changes global behavior |
| `export_presets.cfg` | Ship configuration; may reference secrets |
| `.github/workflows/**` when touching secrets or release/tag steps | Supply-chain and publish surface |
| `.gitattributes` when it implies `git lfs migrate` | History rewrite |
| `user://` save fixtures used as regression baselines | They are the evidence of migration correctness |
| Anything under `.godot/`, `bin/`, `obj/`, `build/`, `export/` | Generated; never authored |

## Forbidden paths and actions (always)

1. Writing to `context/` during a run - it is ground truth, read-only in every phase.
2. Committing secrets: keystore passwords, notarization credentials, script encryption keys, API
   tokens. Not in source, not in `export_presets.cfg`, not in a test fixture.
3. Committing generated directories (`.godot/`, `bin/`, `obj/`, `.mono/`, `build/`, `export/`).
4. Running `git commit`, `git push`, `git tag`, `git lfs migrate`, or any history rewrite without an
   explicit per-action human order.
5. Deleting or overwriting a player save, a save fixture, or an authored scene outside an approved
   manifest row.
6. Adding a third-party addon or NuGet package without a manifest row and a human gate.
7. Network calls from the ecosystem's Python tools (they are deterministic, offline analyzers).

## Forbidden APIs and patterns

### Godot 3 leftovers (invalid in 4.5)

| Forbidden | Correct in 4.5 |
|-----------|----------------|
| `instance()` | `instantiate()` |
| `yield(...)` | `await` |
| `hint_color` (shader) | `source_color` |
| built-in `SCREEN_TEXTURE` / `DEPTH_TEXTURE` | `uniform sampler2D screen_texture : hint_screen_texture;` |
| `KinematicBody2D`, `Spatial`, `Sprite` (3.x names) | `CharacterBody2D`, `Node3D`, `Sprite2D` |
| `move_and_slide(velocity)` with arguments | `velocity` property + `move_and_slide()` |
| `.method()` for parent calls | `super.method()` |
| `PoolStringArray`, `PoolVector2Array` | `PackedStringArray`, `PackedVector2Array` |
| `OS.get_ticks_msec()` for gameplay timing | `Time.get_ticks_msec()` |

### Coupling patterns (blocking findings)

| Forbidden | Why | Replacement |
|-----------|-----|-------------|
| `get_node("/root/SomeNode")` for anything but a declared autoload | Binds a node to the whole tree shape | Declared autoload by name, or an `@export` reference |
| `get_parent().get_parent()` / `$"../.."` | Breaks the moment the scene is reparented | `@export` reference injected by the parent, or a signal |
| Hardcoded deep paths `$Enemies/Goblin3/Sprite2D` | Silent break on rename | `%UniqueName` inside the scene, or an exported reference |
| Direct cross-scene type reference (`preload` of an actor script just to read a field) | Compile-time coupling between unrelated systems | Signal on the bus, or a shared data resource |
| Singleton reached from deep inside a component for gameplay decisions | Hidden global dependency | Inject the dependency; use the bus for notifications |
| A component reaching a sibling with `get_parent().get_node("OtherComponent")` | Sibling coupling | Parent wires the two, or both talk through signals |

### Runtime patterns (blocking findings)

| Forbidden in a hot path (`_process`, `_physics_process`, per-frame signal) | Why |
|---------------------------------------------------------------------------|-----|
| `instantiate()` / `new()` / `queue_free()` | Allocation churn and GC spikes; use a pool |
| Cross-language calls (C# <-> GDScript) | Marshalling cost per call |
| `get_node()` by string | Repeated path resolution; cache in `_ready` |
| `find_child()` / `find_children()` | Tree search per frame |
| LINQ, closures, boxing, `string` concatenation (C#) | Managed allocations per frame |
| `print()` / `GD.Print` | I/O per frame; use a rate-limited debug channel |
| `RandomNumberGenerator` created per call | Allocation plus non-reproducible sequences |

### Thread patterns (blocking findings)

| Forbidden | Correct |
|-----------|---------|
| Touching Nodes, the SceneTree, or most Resources from a worker thread | Compute on the thread, apply with `call_deferred` |
| `await` on a scene-tree signal inside a thread task | Complete the task, then continue on the main thread |
| Shared mutable state without a `Mutex` | Guard it, or hand ownership over via a single deferred call |
| Assuming `async`/`await` (C#) resumes on the main thread | Marshal explicitly with `CallDeferred` |

### Persistence patterns (blocking findings)

| Forbidden | Why |
|-----------|-----|
| `FileAccess.get_var(..., true)` (allow_objects) | Arbitrary object instantiation from player-editable data |
| Writing directly to the final save path | A crash mid-write corrupts the slot; use the atomic protocol |
| Serializing `Node` references, `NodePath`s into live scenes, or instance ids | Meaningless after reload |
| Hardcoded encryption key in a committed file | The key is build-injected |
| Shipping a schema bump without a migration step and a fixture test | Breaks existing player saves |

### Editor patterns (blocking findings)

| Forbidden | Why |
|-----------|-----|
| A `@tool` script without an `Engine.is_editor_hint()` guard around runtime-only behavior | Gameplay logic runs while authoring |
| Edit-time mutation without `EditorUndoRedoManager` | The developer cannot undo it |
| Disk writes at edit time | Files written from a half-configured editor state |
| Registration in `_enter_tree()` without removal in `_exit_tree()` | Editor session leak |

## Escalation contacts

| Trigger | Escalate to |
|---------|-------------|
| A required change touches a gated file | `human-reviewer` (per-action order) |
| A boundary and a spec conflict | `godot-tech-lead`, then `human-reviewer` if unresolved |
| A pattern is forbidden but appears necessary | `godot-architecture-agent` (needs an ADR), never a silent exception |
| A finding implies data loss for players | `human-reviewer` immediately; stop the task |
| Ambiguous or conflicting requirements | `human-reviewer` - never guess |

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest naming
this file; every change bumps the version. Adding a forbidden pattern is a minor bump; removing one
is major and requires an ADR explaining why it is now allowed.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1). | cs-agentic-system-architect |
