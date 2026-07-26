## @tool Script Rules

What changes the moment a script runs in the editor, the guard patterns, and the procedure for testing a
tool without risking authored content.

---

## 1. What `@tool` actually turns on

```gdscript
@tool           # must be the FIRST line
extends Node2D
```

With it, the editor executes: `_init`, `_enter_tree`, `_ready`, `_draw`, property setters, and (depending
on the version - VERIFY) `_process`. Without it, the script only runs in a game.

Consequences that surprise people:

| Fact | Consequence |
|------|-------------|
| Setters run while a designer types in the inspector | A setter with side effects fires on every keystroke |
| `_ready` runs when the scene opens | Anything it spawns becomes part of the edited scene |
| Nodes created at edit time with an `owner` are **saved into the scene file** | The tool silently adds content |
| An infinite loop freezes the editor | No watchdog; unsaved work can be lost |
| `_draw` runs in the editor viewport | Free previews - the best reason to use `@tool` |

---

## 2. The guard patterns

**Early return (most common):**

```gdscript
func _ready() -> void:
    if Engine.is_editor_hint():
        queue_redraw()
        return
    _start_gameplay()
```

**Editor-only block:**

```gdscript
func _draw() -> void:
    if not Engine.is_editor_hint():
        return
    draw_arc(Vector2.ZERO, room_extent, 0.0, TAU, 48, editor_outline_color, 2.0)
```

**Guarded public API** (so a runtime caller cannot fire it during authoring):

```gdscript
func notify_player_entered() -> void:
    if Engine.is_editor_hint():
        return
    room_entered.emit(room_id)
```

Rule: the guard lives at the **top of the function**, not around one line inside it. A guard buried in the
middle is a guard someone will step over during a refactor.

---

## 3. Setters that behave in the inspector

```gdscript
@export_range(8.0, 4096.0, 1.0) var room_extent: float = 128.0:
    set(value):
        room_extent = maxf(8.0, value)
        queue_redraw()                    # cheap, idempotent
```

Rules for a `@tool` setter:

1. **Cheap and idempotent.** It runs on every keystroke.
2. **No allocation of nodes, no file access, no signal emission** that gameplay listens to.
3. `queue_redraw()` for visuals; `update_configuration_warnings()` when validity changed.
4. Clamp instead of rejecting: a designer typing "1" on the way to "128" should not see an error.

---

## 4. Configuration warnings

```gdscript
func _get_configuration_warnings() -> PackedStringArray:
    var warnings: PackedStringArray = []
    if room_id == &"":
        warnings.append("room_id is required: the save system stores this id, not the node path.")
    if room_extent < 16.0:
        warnings.append("room_extent below 16 px is probably a mistake.")
    return warnings
```

Why this is the highest-value ten lines in a tool script: the designer sees a yellow triangle in the scene
tree **while authoring**, instead of a null dereference during a playtest. Every required export gets a
warning, and so does every structural requirement (a missing child node, a missing shape).

Call `update_configuration_warnings()` from the setter whose change can fix or break the condition.

---

## 5. The seven ways editor code destroys work

| # | Mistake | Result |
|---|---------|--------|
| 1 | Missing `is_editor_hint()` guard | Gameplay logic runs while authoring; timers, audio, spawns |
| 2 | Mutation without `EditorUndoRedoManager` | Unundoable change; Ctrl+Z desynchronizes the editor state |
| 3 | Disk write at edit time | Files written from a half-configured state |
| 4 | `queue_free()` on edited-scene nodes | Authored content deleted |
| 5 | Registration without removal | Editor session leaks a dock, type, or singleton |
| 6 | Unbounded loop | Editor freeze, unsaved work lost |
| 7 | Per-frame `_process` work | Editor becomes sluggish; nobody knows why |

The linter checks all seven. They are BLOCKING (except 6 and 7, which are ADVISORY) because the cost lands
on a human's unsaved work, not on a test run.

---

## 6. Safe testing procedure

1. **Never** exercise a new tool on the real scene first. Duplicate it (`scenes/levels/arena_02.tscn` ->
   `arena_02_toolcheck.tscn`) and work there.
2. Save and commit before enabling a new plugin, so the editor state has a known-good point.
3. Test the pair: enable the plugin, use it, undo everything, disable the plugin. Then repeat once. The
   second cycle finds the leaks the first one hides.
4. Watch for content the tool added: check the scene diff in git (`.tscn` is text) after using the tool.
   Unexpected nodes in the diff mean rule 4 or the `owner` fact bit.
5. Only after the copy behaves, run it on real content.

Step 4 is what separates "the tool works" from "the tool did not quietly change my level".

---

## 7. GDScript over C# for tooling

`context/language-split-policy.md` assigns editor tooling to GDScript. The reason is mechanical: a C#
`[Tool]` script needs a successful build plus an assembly reload before the editor sees a change, and
editor hot reload for C# is limited (a VERIFY item). Iterating on a tool is a tight loop; a build step in
that loop turns a ten-second change into a minute.

Use C# for the tool's **logic** only if that logic is already a tested C# subsystem, and expose it through
a thin GDScript tool script.

---

## 8. Checklist before handoff

- [ ] `@tool` on the first line; every runtime behavior guarded.
- [ ] Setters cheap, idempotent, and free of side effects.
- [ ] `_get_configuration_warnings()` covers every required value.
- [ ] No disk writes, no `queue_free`, no unbounded loops, no `_process`.
- [ ] Every edit-time mutation goes through UndoRedo (see the plugin reference).
- [ ] Tool exercised on a copy; scene diff reviewed for unexpected nodes.
- [ ] Enable/disable cycle run twice with no leftovers.
- [ ] `tool_script_safety_linter.py` reports zero BLOCKING.
