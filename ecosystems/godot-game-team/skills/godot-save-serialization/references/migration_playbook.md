## Migration Playbook

How to change a save format without breaking anyone's progress: the pure-function rule, the change-op
vocabulary, fixtures, and the failure paths that must be tested.

---

## 1. The pure-function rule

```csharp
public Godot.Collections.Dictionary Apply(Godot.Collections.Dictionary payload)
{
    var next = payload.Duplicate();
    if (!next.ContainsKey("checkpoint_id")) { next["checkpoint_id"] = "room_start"; }
    return next;
}
```

A migration:

- takes a payload and returns a payload,
- reads no disk, touches no SceneTree, consults no global,
- is deterministic: same input, same output, on any machine, in any order,
- never throws for a *missing* field (it supplies the default) and always throws or reports for a
  *corrupt* one.

That shape is what makes a fixture test possible, and a fixture test is the only evidence a migration
works.

---

## 2. Change-op vocabulary

Declared in the schema spec so the validator can check the diff against the intent:

| Op | Meaning | Validator use |
|----|---------|---------------|
| `add` | New field with a default | Explains a field appearing in N+1 |
| `remove` / `drop` | Field deliberately dropped | Suppresses the G10 warning |
| `rename` | Same data, new key | Explains a field vanishing and another appearing |
| `convert` | Same key, new type | **Required** when a type changes (G9) |
| `split` / `merge` | One field becomes several, or the reverse | Document both sides |

The rule: **the diff between two schema versions must be fully explained by the change ops.** Anything
unexplained is either a forgotten migration step or a documentation gap - both worth an error.

---

## 3. Defaults are decisions

```csharp
next["checkpoint_id"] = "room_start";   // not "" and not null
```

A default is gameplay: "players mid-run when this shipped restart the room at its beginning". Write the
reasoning into the migration as a comment, because in six months the value looks arbitrary and someone
will "clean it up".

Defaults that cause trouble: `0` for an id (collides with a real id), `""` for an enum (never a valid
value), `null` for anything the game then dereferences.

---

## 4. Fixture discipline

| Rule | Reason |
|------|--------|
| One fixture per supported version, committed | The only real evidence the chain works |
| Produced by the **actual old build**, not hand-written | Hand-written fixtures encode today's assumptions |
| Includes a mid-run state, not a fresh start | Fresh saves migrate trivially; mid-run ones expose the bugs |
| Small (a few KB) | Committed, diffable, fast to load in tests |
| Named `v<N>.sav` under `tests/fixtures/saves/` | The validator and the traceability matrix both find them |

The test per fixture asserts three things: the load succeeds, the migrated payload matches the current
schema, and one meaningful value survived (the room, the health, an inventory item).

---

## 5. Failure paths (the ones players hit)

| Situation | Required behavior | Test |
|-----------|-------------------|------|
| `schema_version` > current | Refuse with "save from a newer build" | Fixture with a bumped version |
| `schema_version` < oldest supported | Refuse, naming which build could read it | Fixture with version 0 |
| Truncated file | Digest mismatch -> fall back to `.bak`, report to the player | Truncate a fixture in the test |
| Corrupt JSON | Refuse, report, keep the file for support | Fixture with broken syntax |
| Missing field a migration expects | Supply the default; never crash | Fixture with the field removed |
| Migration throws | Report which step failed; do not write anything | A migration stubbed to throw |

An untested refusal path is a crash waiting for a player. These six tests cost an hour and prevent the
support tickets nobody can reproduce.

---

## 6. Sequencing a format change

```
1. Schema entry for N+1 added; current_version bumped.
2. Migration N -> N+1 written as a pure function, with declared change ops.
3. Fixture for N committed (produced by the previous build).
4. Test loads the fixture through the chain and asserts the outcome.
5. Validator PASS.
6. HUMAN GATE - this is the point of no return for real player saves.
7. Ship. The next normal save rewrites the file in the new shape.
```

Step 6 is not ceremony: after the migration ships, a save that has been migrated cannot be read by the old
build. That is why the gate exists and why the rollback story below matters.

---

## 7. Rollback

Migrations are **forward-only**. Rolling back a shipped migration means:

- players who saved after the update have files the old build cannot read,
- so a rollback needs either a reverse migration (rarely written) or an accepted data loss window.

The honest options, in order of preference:

1. **Fix forward**: ship N+2 that repairs whatever N+1 got wrong.
2. **Keep the `.bak`**: the pre-migration backup is one generation deep, which covers the first load only.
3. **Accept the window** and say so in the release notes.

Because of this, a save migration is classified irreversible in `context/ecosystem-overview.md` and always
requires the gate.

---

## 8. Checklist before handoff

- [ ] `current_version` bumped by exactly 1; one migration step added.
- [ ] Migration is pure: no disk, no SceneTree, no globals.
- [ ] Every field diff explained by a declared change op (no G9/G10 findings).
- [ ] Defaults justified in a comment.
- [ ] Fixture from the previous build committed, plus a test that loads it.
- [ ] All six failure paths tested.
- [ ] Validator PASS and the atomic-save auditor clean for the writer.
- [ ] HUMAN GATE passed before anything ran against real player saves.
