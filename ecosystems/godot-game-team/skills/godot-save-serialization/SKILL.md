---
name: "godot-save-serialization"
description: "Use when designing or changing what a Godot 4 game saves: choosing the save payload shape, deciding what may and may not be serialized (never nodes or NodePaths), bumping schema_version with a migration step, writing migrations as pure functions with legacy fixtures, or validating the schema history with save_schema_migration_validator.py."
---

# Save Serialization and Schema Evolution (Godot 4)

## Overview

The save file is the only artifact a player owns. A bug in a shader is annoying; a bug in the save format
erases someone's twenty hours. That asymmetry drives every rule here.

This skill owns **what** is saved and **how the shape evolves**: payload design, serializable types,
`schema_version` discipline, and migrations as pure functions with fixtures. Durability (atomic writes,
digests, backups) belongs to the atomic-save skill - this one assumes the write succeeds and asks whether
the *content* survives a year of updates.

## The three rules that prevent data loss

1. **Serialize data, never engine objects.** Nodes, `NodePath`s, instance ids, and `Callable`s are
   meaningless after a reload; ids and values are not (rule G12).
2. **One version step, one migration.** `schema_version` increases by exactly 1 per shipped shape change,
   and every step from the oldest supported version to current has a migration (rule G4).
3. **Every supported version has a fixture and a test that loads it** (rule G7). A migration nobody
   exercised against a real old file is a hypothesis.

## Workflow 1: design the payload

**Goal:** a shape that can grow without breaking.

1. **Phase 1 (read-only)** - read `context/save-format-spec.md` (envelope, allowed types, policies) and
   the systems whose state is being saved.
2. List the state to persist. For each item choose the **stable identity**: `room_id` (a `StringName`),
   not a node; `entity_id` from the spawner, not `get_instance_id()`.
3. Group by owner: each system contributes its own sub-dictionary, so a change in one system touches one
   part of the payload.
4. Make it deterministic: sort keys on write so identical state produces identical bytes (which is what
   makes the digest and diffing possible).
5. Store the RNG as **seed + step count**, never the generator object - that is what makes a run
   reproducible after load.
6. Declare the schema in `save_schema.json` and validate:

   ```bash
   python scripts/save_schema_migration_validator.py save_schema.json --project-root .
   ```

7. **Verify:** validator PASS; no forbidden type in any version; the payload round-trips in a test.

## Workflow 2: change the shape (bump + migrate)

**Goal:** existing saves keep working.

1. Copy the current schema entry, bump `current_version` by 1, and edit the **new** version only.
2. Write the migration `N -> N+1` as a **pure function**: `payload(N) -> payload(N+1)`. No disk, no
   SceneTree, no globals (rule M3 of the spec).
3. Declare every field change explicitly in the migration's `changes` array (`add` / `rename` /
   `convert` / `remove`). A type change with no `convert` entry is rule G9 - the validator catches the
   silent case where an int became a float and every old save loads wrong.
4. Add a fixture: save one file with the previous build, commit it as `tests/fixtures/saves/v<N>.sav`,
   and write the test that loads it through the chain.
5. Decide the unknown-field policy once, in the pack: `preserve` (a newer save degrades gracefully) or
   `reject` (explicit refusal). The validator warns when a field disappears under `reject` (rule G10).
6. **HUMAN GATE** before any migration runs against real player saves - this is an irreversible action
   (`context/ecosystem-overview.md`).
7. **Verify:** validator PASS, every fixture loads, and a save written by the new build loads in the new
   build (round-trip).

## Workflow 3: load defensively

**Goal:** a corrupt or future file never crashes the game.

1. Read the **header only** first: `format`, `schema_version`. Decide before touching the payload.
2. `schema_version` greater than current -> **refuse** with a clear message (spec rule M6). Never guess.
3. `schema_version` below `oldest_supported` -> refuse with the reason, and say which build could read it.
4. Run the migration chain in ascending order, in memory. The file on disk is only rewritten by the next
   normal save.
5. Validate the migrated payload against the current schema before handing it to systems; a field that
   should exist and does not is a defect in the migration, not in the game.
6. **Verify:** tests for each refusal path (too new, too old, truncated, wrong format) - the failure paths
   are the ones players hit.

## Rule reference (save_schema_migration_validator.py)

| Rule | Finding | Severity |
|------|---------|----------|
| G1 | Malformed spec | ERROR |
| G2 | Duplicate or non-contiguous versions | ERROR |
| G3 | `current_version` without a schema | ERROR |
| G4 | Gap in the migration chain | ERROR |
| G5 | Migration spanning more than one version | ERROR |
| G6 | Migration impl file missing | WARN |
| G7 | Supported version with no fixture | ERROR |
| G8 | Fixture file missing on disk | WARN |
| G9 | Type change with no convert step | ERROR |
| G10 | Field removed under `reject` policy | WARN |
| G11 | Invalid unknown-field policy | ERROR |
| G12 | Unserializable field type | ERROR |

## Tools

```bash
python scripts/save_schema_migration_validator.py --help
python scripts/save_schema_migration_validator.py assets/save_schema.example.json --json | python -m json.tool > /dev/null
```

## References

| File | Contents |
|------|----------|
| `references/schema_design.md` | Payload shape, stable identity, determinism, RNG state, what each type costs, and the anti-patterns that make a save unmigratable |
| `references/migration_playbook.md` | Writing a migration as a pure function, the change-op vocabulary, fixture discipline, testing the refusal paths, and the rollback story |

## Assets

| File | Use |
|------|-----|
| `assets/save_schema.example.json` | Three versions with a complete chain and fixtures - passes the validator with zero findings |
| `assets/MigrationChain.cs` | The chain runner plus two example migrations: pure functions, no disk, no SceneTree |

## Anti-patterns this skill refuses to produce

- Serializing a `Node`, a `NodePath` into a live scene, or `get_instance_id()`.
- `FileAccess.get_var(..., true)` - object instantiation from a player-editable file.
- A version bump with no migration, or a migration that skips versions.
- A migration that reads the disk, touches the SceneTree, or depends on load order.
- A type change (int -> float, string -> StringName) with no declared conversion.
- Shipping a schema change with no fixture from the previous version.
- Guessing at a save whose `schema_version` is newer than the build.

## Success criteria

1. `save_schema_migration_validator.py` reports **PASS** with zero ERROR.
2. Every supported version has a fixture and a test that loads it through the chain.
3. Zero unserializable types in any schema version.
4. Refusal paths (too new, too old, truncated) are tested, not assumed.
5. Any migration touching real player saves passed a HUMAN GATE first.
