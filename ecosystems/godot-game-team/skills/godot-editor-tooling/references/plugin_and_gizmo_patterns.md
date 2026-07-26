## EditorPlugin and Gizmo Patterns

Lifecycle, registration pairs, undo recipes, 2D gizmo transforms, and how to debug a plugin that misbehaves.

---

## 1. Lifecycle and the registration contract

| Method | Responsibility |
|--------|----------------|
| `_enter_tree()` | Register everything: custom types, docks, inspector plugins, menu items |
| `_exit_tree()` | Remove **exactly** what `_enter_tree` registered |
| `_handles(object)` | Return true only for objects this plugin understands |
| `_edit(object)` | Selection changed to a handled object; cache it, request a redraw |
| `_make_visible(visible)` | Show/hide the plugin's own UI; clear cached state when hidden |
| `_forward_canvas_gui_input(event)` | 2D viewport input; return `true` only when consuming |
| `_forward_canvas_draw_over_viewport(overlay)` | Draw gizmos on the overlay |

Registration pairs (rule O5 checks each one):

| Register | Remove |
|----------|--------|
| `add_custom_type` | `remove_custom_type` |
| `add_control_to_dock` | `remove_control_from_docks` |
| `add_control_to_container` | `remove_control_from_container` |
| `add_inspector_plugin` | `remove_inspector_plugin` |
| `add_autoload_singleton` | `remove_autoload_singleton` |
| `add_tool_menu_item` | `remove_tool_menu_item` |
| `add_control_to_bottom_panel` | `remove_control_from_bottom_panel` |

A leak here is invisible until the developer disables the plugin and the dock stays, or re-enables it and
gets two.

---

## 2. Undo recipes

**Property change:**

```gdscript
var undo_redo := get_undo_redo()
undo_redo.create_action("Resize room marker")
undo_redo.add_do_property(marker, "room_extent", new_value)
undo_redo.add_undo_property(marker, "room_extent", previous_value)
undo_redo.commit_action()
```

**Method-based change (when a setter must run):**

```gdscript
undo_redo.create_action("Resize room marker")
undo_redo.add_do_method(marker, "set_room_extent", new_value)
undo_redo.add_undo_method(marker, "set_room_extent", previous_value)
undo_redo.add_do_method(self, "update_overlays")
undo_redo.add_undo_method(self, "update_overlays")
undo_redo.commit_action()
```

**Bulk operation - ONE action, not N:**

```gdscript
undo_redo.create_action("Align 12 markers")
for marker in selection:
    undo_redo.add_do_property(marker, "position", snapped_position(marker))
    undo_redo.add_undo_property(marker, "position", marker.position)
undo_redo.commit_action()
```

Rules: capture the previous value **before** mutating; one action per user gesture; the undo branch must
restore the exact previous value (not a recomputed approximation); and the action name is what appears in
the editor's undo history, so it should read like a sentence a designer would recognize.

---

## 3. 2D gizmo transforms

Screen position of a point that lives in a node's local space:

```gdscript
var xform := node.get_viewport_transform() * node.get_canvas_transform()
var screen_pos := xform * (node.global_position + local_offset) - overlay.global_position
```

And back, for input:

```gdscript
var world_pos: Vector2 = xform.affine_inverse() * screen_pos
```

Rules that prevent the classic bugs:

1. **Recompute the transform every draw and every input event.** A cached transform is why a gizmo drifts
   after a zoom or a pan.
2. Hit-test in **screen pixels** (a radius of ~6-10 px), so usability does not change with zoom.
3. Subtract `overlay.global_position` when drawing on the overlay Control.
4. Return `true` from `_forward_canvas_gui_input` **only** while actually handling the event; returning true
   unconditionally steals selection and box-select from the editor.
5. Commit on mouse release; motion events update a preview via `update_overlays()` only.

---

## 4. Docks, panels, and inspectors

| Surface | API | Use for |
|---------|-----|---------|
| Dock | `add_control_to_dock(DOCK_SLOT_*, control)` | Persistent tool panels (a palette, a list) |
| Bottom panel | `add_control_to_bottom_panel(control, "Name")` | Log-like or timeline-like tools |
| Inspector | `add_inspector_plugin(EditorInspectorPlugin)` | Custom property editors |
| Menu item | `add_tool_menu_item("Do the thing", callable)` | One-shot project-wide operations |

Cheapest first: `@export_group`, `@export_range`, `@export_enum`, `@export_file` cover most inspector needs
with zero plugin code. Reach for `EditorInspectorPlugin` only when the data genuinely needs a custom
control (a curve editor, a palette picker).

---

## 5. Debugging an editor plugin

| Symptom | Likely cause | Check |
|---------|--------------|-------|
| Plugin does nothing after enabling | `plugin.cfg` incomplete or `script` path wrong (rule O8) | The five keys; the script path |
| Gizmo drawn in the wrong place | Cached transform, or missing `overlay.global_position` | Recompute per draw |
| Gizmo offset only after zooming | Same as above | Same |
| Editor selection stopped working | `_forward_canvas_gui_input` returns `true` always | Return true only when consuming |
| Ctrl+Z undoes one pixel of a drag | One action per motion event | Commit on release |
| Ctrl+Z leaves the scene inconsistent | Undo branch does not restore exactly | Capture before mutating |
| Two docks after re-enabling | Missing `remove_*` in `_exit_tree` (rule O5) | The registration table |
| Editor sluggish while a scene is open | `_process` in a tool script (rule O6) | Move to event-driven updates |
| Unexpected nodes in the scene diff | Tool created nodes with an `owner` | The `owner` fact; guard creation |

---

## 6. Anti-patterns

| Anti-pattern | Consequence |
|--------------|-------------|
| Mutating in `_forward_canvas_gui_input` on every motion event | Undo history full of pixel steps |
| A plugin that edits any selected node without `_handles` | Breaks unrelated scenes |
| `EditorInterface` calls in shipped (non-`@tool`) code | The API does not exist at runtime (rule O10) |
| Storing editor state in an autoload | Editor state leaks into the game |
| A tool that writes files "for convenience" | Rule O2; unpredictable side effects |
| Registering in `_ready` instead of `_enter_tree` | Registration happens at the wrong time and is not paired |

---

## 7. Checklist before handoff

- [ ] `plugin.cfg` complete; folder name is the plugin identity.
- [ ] Every `add_*` in `_enter_tree()` paired with its `remove_*` in `_exit_tree()`.
- [ ] `_handles` narrows to objects the plugin understands.
- [ ] Transforms recomputed per draw and per input; hit test in screen pixels.
- [ ] One undo action per gesture; previous values captured before mutation.
- [ ] `_forward_canvas_gui_input` returns `true` only when consuming.
- [ ] Enable/disable cycle twice: no leftovers, no duplicates.
- [ ] `tool_script_safety_linter.py` reports zero BLOCKING.
