---
name: "tooling-editor-facts-context"
version: "1.0.0"
description: "Editor-time execution facts: @tool semantics, EditorPlugin lifecycle, plugin.cfg, undo/redo requirements, 2D gizmo APIs, and the ways editor code destroys work."
type: "context"
---

> READ-ONLY GROUND TRUTH for code that runs **inside the Godot editor**. Editor code operates on
> the developer's unsaved work: a bug here does not crash a game session, it destroys authored
> content. Every fact below exists because of that asymmetry.
>
> Facts marked **VERIFY** must be confirmed against the installed Godot 4.5 build before Wave 5.

## What makes a script run in the editor

| Language | Marker | Effect |
|----------|--------|--------|
| GDScript | `@tool` as the **first** line | The script executes in the editor as well as at runtime |
| C# | `[Tool]` attribute on the class (**VERIFY** exact attribute) | Same, but requires a successful build and an assembly reload |

Guard fact: `Engine.is_editor_hint()` is `true` while running in the editor. Any behavior that must
not happen at edit time (spawning, damage, timers, audio, disk writes) is wrapped in
`if Engine.is_editor_hint(): return` or its inverse.

Facts:

- A `@tool` script's `_ready()`, `_enter_tree()`, and (when processing is enabled) `_process()` run
  in the editor - **VERIFY** `_process` behavior in 4.5.
- An infinite loop or a blocking call in a `@tool` script **freezes the editor**; unsaved scene
  changes can be lost. There is no watchdog.
- A `@tool` script that instantiates nodes at edit time adds them to the edited scene and they will
  be **saved into the scene file** if they have an `owner` set.
- Reverting a bad edit-time mutation is only possible if it went through the editor's undo system
  (below) or if the scene had not been saved.

## `plugin.cfg`

An editor plugin lives in `addons/<plugin_name>/` and is declared by `plugin.cfg`:

```
[plugin]
name="Level Painter"
description="Paints level tiles from a palette resource."
author="team"
version="1.0.0"
script="plugin.gd"
```

Facts: all five keys are required; `script` points at a `@tool` script extending `EditorPlugin`;
the folder name is the plugin identity and is used for enable/disable state in `project.godot`.

## EditorPlugin lifecycle

| Method | When |
|--------|------|
| `_enter_tree()` | Plugin enabled: register docks, custom types, inspector plugins here |
| `_exit_tree()` | Plugin disabled: **unregister everything registered in `_enter_tree()`** |
| `_handles(object)` | Return true if this plugin edits the selected object |
| `_edit(object)` | The selection changed to an object this plugin handles |
| `_make_visible(visible)` | Show/hide the plugin's own UI |
| `_forward_canvas_gui_input(event)` | 2D viewport input; return `true` to consume the event |
| `_forward_canvas_draw_over_viewport(overlay)` | Draw handles/gizmos on the 2D viewport overlay |
| `_forward_canvas_force_draw_over_viewport(overlay)` | Same, forced redraw path |

Registration APIs used from `_enter_tree()`: `add_custom_type`, `add_inspector_plugin`,
`add_control_to_dock`, `add_control_to_container`, `add_autoload_singleton`,
`add_tool_menu_item`. Every one has a matching `remove_*` that MUST be called in `_exit_tree()`;
a plugin that leaks a dock or a custom type corrupts the editor session.

Editor access facts:

- `EditorInterface` provides `get_selection()`, `get_edited_scene_root()`, `get_editor_settings()`
  - **VERIFY** whether it is reached as a singleton or via `get_editor_interface()` in 4.5.
- `EditorInterface` APIs exist only in the editor; a shipped game never calls them.

## Undo/redo is mandatory

| Rule | Statement |
|------|-----------|
| U1 | Every edit-time mutation of a node, property, or resource goes through `EditorUndoRedoManager` (obtained with `get_undo_redo()` from the plugin). |
| U2 | The pattern is: `create_action("Describe the change")` -> `add_do_method(...)` / `add_do_property(...)` -> `add_undo_method(...)` / `add_undo_property(...)` -> `commit_action()`. |
| U3 | The undo branch must restore the **exact** previous value; capturing it before the mutation is part of the action. |
| U4 | A mutation performed outside an undo action is a **blocking defect**: the developer cannot undo it, and Ctrl+Z will desynchronize the editor state. |
| U5 | Bulk operations are one action, not N actions, so one Ctrl+Z reverts the whole operation. |

## Configuration warnings

- `_get_configuration_warnings() -> PackedStringArray` returns human-readable problems shown as the
  yellow warning triangle in the scene tree.
- `update_configuration_warnings()` re-evaluates them after a property changes.
- Rule: any component with a required exported reference implements a configuration warning for the
  unset case. This is the cheapest possible feedback loop for level designers.

## Custom inspectors

- `EditorInspectorPlugin` with `_can_handle(object)`, `_parse_begin`, `_parse_property`,
  `_parse_end`, and `add_custom_control(control)`.
- `_get_property_list()` / `_set` / `_get` on a `@tool` script drive dynamic properties.
- `@export_group`, `@export_subgroup`, `@export_range`, `@export_enum`, `@export_file` shape the
  default inspector without any plugin at all - the correct first choice.

## 2D gizmos and handles

| Fact | Detail |
|------|--------|
| Drawing surface | The `overlay: Control` passed to `_forward_canvas_draw_over_viewport(overlay)`; draw with `overlay.draw_circle`, `draw_line`, `draw_rect` |
| Coordinate conversion | Node-local -> editor-viewport coordinates uses the node's global transform composed with the viewport and canvas transforms; the transform is recomputed each draw, never cached across frames |
| Input | `_forward_canvas_gui_input(event)` receives `InputEventMouse*`; returning `true` consumes it and prevents the editor's own selection/drag |
| Hit testing | Handles use a pixel-radius hit test in viewport space so zoom does not change usability |
| Redraw | `update_overlays()` requests a redraw after state changes |
| Undo | Dragging a handle commits ONE undo action on mouse release, not one per motion event (U5) |

## The ways editor code destroys work (checked by the tooling linter)

1. Missing `Engine.is_editor_hint()` guard -> gameplay logic runs while authoring.
2. Mutation without `EditorUndoRedoManager` -> unundoable change.
3. Disk writes at edit time (`FileAccess.open` in a `@tool` script) -> files written from a
   half-configured editor state; forbidden unless the spec explicitly approves it at a gate.
4. `queue_free()` / `free()` of edited-scene nodes at edit time -> deletes authored content.
5. Registration in `_enter_tree()` without the matching removal in `_exit_tree()` -> editor leak.
6. Long or unbounded loops -> editor freeze, unsaved work lost.
7. `_process` doing work every editor frame -> the editor becomes sluggish while authoring.

## VERIFY / REVIEW list

1. **VERIFY** the C# tool attribute name and whether C# plugins are acceptable given assembly
   reload behavior (the language policy currently assigns tooling to GDScript).
2. **VERIFY** `_process` execution for `@tool` scripts in 4.5.
3. **VERIFY** how `EditorInterface` is accessed in 4.5 (singleton vs `get_editor_interface()`).

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest naming
this file; every change bumps the version.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1). | cs-agentic-system-architect |
