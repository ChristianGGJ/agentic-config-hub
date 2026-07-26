---
name: "godot-editor-tooling"
description: "Use when building tools inside the Godot 4 editor: @tool scripts that preview data in the viewport, EditorPlugins with docks or custom types, 2D gizmos and drag handles, custom inspectors, configuration warnings, or auditing editor code for undo support and edit-time safety with tool_script_safety_linter.py."
---

# Editor Tooling for Godot 4 (@tool, plugins, gizmos)

## Overview

Professional game teams do not tune games by editing numbers in a script; they build the tool that makes
the tuning visible. A room-extent handle a designer can drag, a dialogue editor, an inspector that shows
what a stat block means - each one pays for itself the second time it is used.

The asymmetry that shapes every rule here: **editor code operates on the developer's unsaved work.** A
runtime bug costs a session; an editor bug deletes authored content, leaves an unundoable change, or
freezes the editor with no watchdog.

## The five rules of editor code

1. **Guard runtime behavior.** `if Engine.is_editor_hint(): return` (or its inverse) separates authoring
   from gameplay. Without it, spawning, damage, timers and audio run while a designer edits (rule O1).
2. **Every mutation is undoable.** `EditorUndoRedoManager`: `create_action` -> `add_do_*` / `add_undo_*` ->
   `commit_action`, with the undo branch restoring the exact previous value (rule O3).
3. **One action per gesture.** A drag commits on release, not once per motion event - otherwise one Ctrl+Z
   undoes one pixel.
4. **No disk writes at edit time** (rule O2). Files written from a half-configured editor state are the
   worst kind of side effect.
5. **Register in `_enter_tree`, remove in `_exit_tree`** (rule O5). A leaked dock or custom type corrupts
   the editor session, and the developer blames Godot.

## Workflow 1: a `@tool` node that previews its data

**Goal:** designers see what they are configuring, with no gameplay side effects.

1. **Phase 1 (read-only)** - read `context/tooling-editor-facts.md` (semantics, hazards) and
   `context/project-structure-conventions.md` (placement).
2. Add `@tool` as the **first** line. Everything below now runs in the editor too.
3. Draw the preview in `_draw()`, guarded by `Engine.is_editor_hint()` so a shipped build never draws it.
4. Give every exported property a setter that calls `queue_redraw()` and, where relevant,
   `update_configuration_warnings()`.
5. Implement `_get_configuration_warnings()` for every required value (rule O9) - the cheapest feedback
   loop in the engine.
6. **Verify:**

   ```bash
   python scripts/tool_script_safety_linter.py addons/ tools/
   ```

   Expected: zero BLOCKING. Then open a **copy** of a real scene and confirm the preview updates and
   nothing else changes.

## Workflow 2: an EditorPlugin with a 2D gizmo

**Goal:** a draggable handle that behaves like the engine's own.

1. Create `addons/<plugin_name>/` with `plugin.cfg` (all five keys - rule O8) and a `@tool` script
   extending `EditorPlugin`.
2. Register in `_enter_tree()`; remove the same things in `_exit_tree()`.
3. Implement `_handles(object)` and `_edit(object)` so the plugin only acts on what it understands.
4. Draw in `_forward_canvas_draw_over_viewport(overlay)`; recompute the transform every draw (a cached
   transform is why a gizmo drifts after a zoom).
5. Handle input in `_forward_canvas_gui_input(event)`; return `true` only when consuming, or the editor's
   own selection breaks.
6. Commit the change through `get_undo_redo()` on mouse **release**, capturing the previous value first.
7. **Verify:** linter clean; enable and disable the plugin twice in one session with no leftovers; Ctrl+Z
   restores the exact previous value.

## Workflow 3: a custom inspector

**Goal:** show data the default inspector cannot.

1. Try the **cheap options first**: `@export_group`, `@export_range`, `@export_enum`, `@export_file`
   shape the default inspector with no plugin at all.
2. When that is not enough, add an `EditorInspectorPlugin` with `_can_handle` and `_parse_property`, and
   register it in `_enter_tree()`.
3. Custom controls emit their change through the same UndoRedo path as everything else.
4. **Verify:** linter clean; the inspector works on a scene it did not author; undo works from the custom
   control.

## Rule reference (tool_script_safety_linter.py)

| Rule | Finding | Severity |
|------|---------|----------|
| O1 | `@tool` script mutating with no `is_editor_hint()` guard | BLOCKING |
| O2 | Disk write at edit time | BLOCKING |
| O3 | EditorPlugin mutation without UndoRedo | BLOCKING |
| O4 | `queue_free()` / `free()` in a `@tool` script | BLOCKING |
| O5 | Registration with no matching removal | BLOCKING |
| O6 | `_process` in a `@tool` script | ADVISORY |
| O7 | `while` loop in a `@tool` script | ADVISORY |
| O8 | `plugin.cfg` missing a required key | BLOCKING |
| O9 | Exported references with no configuration warnings | ADVISORY |
| O10 | `EditorInterface` outside a `@tool` script | BLOCKING |

Suppression requires a reason: `# tool-ok: only removes preview nodes this script created`.

## Tools

```bash
python scripts/tool_script_safety_linter.py --help
python scripts/tool_script_safety_linter.py assets --json | python -m json.tool > /dev/null
python scripts/tool_script_safety_linter.py addons/ --fail-on any
```

## References

| File | Contents |
|------|----------|
| `references/tool_script_rules.md` | `@tool` execution semantics, the guard patterns, configuration warnings, the seven ways editor code destroys work, and the safe-testing procedure |
| `references/plugin_and_gizmo_patterns.md` | EditorPlugin lifecycle, registration pairs, undo/redo recipes, 2D gizmo transforms and hit testing, docks and inspectors, and debugging an editor plugin |

## Assets

| File | Use |
|------|-----|
| `assets/plugin.cfg` | The five required keys with the folder-identity caveat |
| `assets/editor_plugin.gd` | An EditorPlugin with a 2D drag handle, one undo action per gesture, and clean teardown |
| `assets/room_marker.gd` | A `@tool` node with editor-only drawing, guarded runtime API, and configuration warnings |

## Anti-patterns this skill refuses to produce

- A `@tool` script whose gameplay logic runs while authoring.
- An edit-time change that Ctrl+Z cannot undo.
- One undo action per mouse-motion event.
- Files written to disk from a `@tool` script.
- `queue_free()` on edited-scene nodes.
- `add_*` in `_enter_tree()` with no `remove_*` in `_exit_tree()`.
- An unbounded loop or per-frame work in editor code.
- Testing a new tool directly on the real, authored scene.

## Success criteria

1. `tool_script_safety_linter.py` reports **zero BLOCKING** for `addons/` and `tools/`.
2. Every edit-time mutation is one undoable action per user gesture, verified by Ctrl+Z.
3. Enabling and disabling the plugin twice in one session leaves no leftovers.
4. Every required exported reference has a configuration warning.
5. The tool was first exercised on a **copy** of a real scene, never on authored content.
