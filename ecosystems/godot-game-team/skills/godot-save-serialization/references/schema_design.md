## Save Schema Design

What goes in the payload, how to identify things so the identity survives a reload, and the shapes that
make a save impossible to migrate later.

---

## 1. Stable identity is the whole game

| Save this | Not this | Why |
|-----------|----------|-----|
| `room_id: StringName` | a `NodePath` to the room node | Paths change with any scene refactor |
| `entity_id: int` from the spawner | `get_instance_id()` | Instance ids are per-process |
| `item_id: StringName` + `quantity` | a reference to the item `Resource` | Resources move; ids are contracts |
| `checkpoint_id: StringName` | the checkpoint's position | Position changes when the level is edited |
| `rng_seed` + `rng_steps` | a `RandomNumberGenerator` | The object is not serializable; the pair reproduces it |

The rule behind all of them: **save the name of a thing, not a way to reach it.** Names are versionable;
references are not.

---

## 2. Payload layout by owner

```json
"payload": {
  "meta":    { "run_id": 7, "elapsed_seconds": 1843 },
  "world":   { "room_id": "arena_02", "cleared_rooms": ["arena_01"] },
  "player":  { "position": [320, 180], "health": 3, "abilities": ["dash"] },
  "inventory": { "slots": [ {"item_id": "coin", "quantity": 42} ] },
  "rng":     { "seed": 12345, "steps": 9182 }
}
```

Why group by owner:

1. A change in one system touches one sub-dictionary, so a migration is small and reviewable.
2. Each system serializes and restores its own state; no central class knows every field.
3. A missing sub-dictionary is a clear defect, not a mystery key error.

---

## 3. Types

| Category | Types | Notes |
|----------|-------|-------|
| Primitives | `int`, `float`, `bool`, `string`, `string_name` | Prefer `string_name` for enumerated tags |
| Containers | `dict`, `array` | Keys sorted on write for determinism |
| Engine value types | `vector2`, `vector2i`, `color` | Round-trip fine; document the unit (pixels? tiles?) |
| Data resources | `resource_data` | A `Resource`'s **values**, converted to a dictionary - never the object |
| **Forbidden** | `node`, `nodepath`, `object`, `callable`, `signal`, `rid` | Meaningless after reload (validator rule G12) |

Floats deserve a decision: store as float and accept documented precision loss, or store as a scaled int
(`position_x_centipixels`) when exact round-trip matters. Choose once and record it in the pack.

---

## 4. Determinism

```gdscript
# Sorted keys: identical state -> identical bytes
var keys := payload.keys()
keys.sort()
```

Why it matters beyond tidiness:

- The integrity digest is computed over the serialized bytes; unsorted keys make identical states hash
  differently and defeat comparison.
- Diffing two saves during debugging becomes possible.
- Fixture tests can compare bytes instead of parsing.

---

## 5. Enums

| Approach | Migration cost | Recommendation |
|----------|----------------|----------------|
| Store the int value | Reordering the enum silently corrupts every save | Only with a comment pinning the values |
| Store the name as `StringName` | Renaming needs a migration, but nothing corrupts silently | **Default** |

The failure mode with ints is the worst kind: no error, just a save where "poisoned" became "frozen".

---

## 6. What not to save

- Anything derived: totals, computed stats, cached lookups. Recompute on load; a stale derived value is a
  bug that survives reloads.
- Anything the content owns: enemy stats live in `.tres` files, not in the save. Save which enemies exist,
  not what they are.
- Settings. Those live in `user://settings.cfg`, not in a slot - a player should not lose their volume
  when they delete a save.
- Debug state, editor state, and timing.

Every field in a save is a field a future migration must carry. The cheapest migration is the one for a
field that was never saved.

---

## 7. Size discipline

The budget is < 5 MB per slot (`context/performance-budgets.md`). What blows it:

| Cause | Fix |
|-------|-----|
| Saving every tile of a generated map | Save the seed and the diffs |
| Full history of every event | Save aggregates, or cap the history |
| Per-enemy state for a whole level | Save only enemies that differ from the level definition |
| Base64 screenshots per slot | Store the thumbnail as a separate file next to the save |

---

## 8. Anti-patterns

| Anti-pattern | Consequence |
|--------------|-------------|
| One flat dictionary with 80 keys | Every migration touches everything |
| Saving nodes or paths | Breaks on the first scene refactor |
| Enum ints with no pinned values | Silent corruption on reorder |
| Saving derived values | Stale data that survives reloads |
| No version field | Cannot migrate at all - the file is a dead end |
| Version as a string ("1.2.0") | Cannot compare or step; use a monotonic int |
| Saving settings in a slot | Deleting a save loses preferences |

---

## 9. Checklist before handoff

- [ ] Every field is a serializable type (validator G12 clean).
- [ ] Identity is by name/id, never by path or instance id.
- [ ] Payload grouped by owning system.
- [ ] Keys sorted on write; determinism verified by a byte-comparison test.
- [ ] Enums stored as names, or ints with pinned values documented.
- [ ] No derived values, no content data, no settings.
- [ ] Slot size within budget for a worst-case run.
- [ ] `save_schema_migration_validator.py` PASS.
