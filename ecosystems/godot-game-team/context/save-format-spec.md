---
name: "save-format-spec-context"
version: "1.1.0"
description: "Save file layout, schema versioning and migration contract, the atomic-write protocol, integrity checks, and the honest limits of client-side encryption."
type: "context"
---

> READ-ONLY GROUND TRUTH for persistence. Every save/load change is measured against this pack.
> A save change that corrupts or silently drops existing player data is the most expensive defect
> this team can ship: it is unrecoverable for the player.

## File locations

| Item | Path |
|------|------|
| Save root | `user://saves/` |
| Slot file | `user://saves/slot_<n>.sav` |
| In-progress write | `user://saves/slot_<n>.sav.tmp` |
| Previous good copy | `user://saves/slot_<n>.sav.bak` |
| Settings (not a save) | `user://settings.cfg` |
| Crash/debug logs | `user://logs/` |

Facts:

- `user://` resolves to the OS user data directory (`OS.get_user_data_dir()`); on Windows it is
  under `AppData/Roaming`. It is the only writable location in an exported game.
- `res://` is **read-only** in an exported build. Nothing is ever saved there.
- Save files are per-slot and independent: a corrupt slot never prevents loading another slot.

## Envelope layout

Every save file is an envelope: a small plaintext-shaped header plus the payload.

| Field | Type | Purpose |
|-------|------|---------|
| `format` | string | Constant identifier, e.g. `"godot-game-team.save"` |
| `schema_version` | int | Monotonic integer. Bumped on any payload shape change. |
| `engine_version` | string | Godot version that wrote the file (diagnostics only) |
| `game_version` | string | Build version that wrote the file (diagnostics only) |
| `created_utc` / `saved_utc` | int (unix seconds) | Diagnostics and slot listing |
| `payload` | dictionary | The actual game state |
| `integrity` | string | Digest over the serialized payload (see Integrity) |

Rules:

1. The header is readable **without** decrypting or migrating the payload, so a loader can decide
   what to do before touching the payload.
2. `schema_version` is a single integer for the whole file. Per-subsystem versions are recorded
   inside the payload if needed, never replacing the envelope version.

## What may and may not be serialized

| Allowed | Forbidden |
|---------|-----------|
| Primitives, `Vector2`, arrays, dictionaries | `Node` references or instance ids |
| Stable ids (`entity_id`, `StringName` keys) | `NodePath`s into a live scene |
| Enum values stored as ints **with** a name mapping, or as `StringName` | Raw `get_instance_id()` values |
| Data-only `Resource` state, converted to a dictionary | Engine objects, `Callable`s, signals |
| Deterministic RNG seed + step count | A live `RandomNumberGenerator` object |

Hard rules:

1. **`FileAccess.get_var(allow_objects = true)` is forbidden.** Deserializing objects from a file
   permits arbitrary class instantiation from data the player can edit. Payloads are plain data
   (dictionaries/arrays) and are reconstructed by explicit code.
2. Dictionary iteration order is not a contract: serialization sorts keys so two identical states
   produce identical bytes (needed for the integrity digest and for diffing).
3. Floating-point state that must round-trip exactly is stored as an int in a fixed scale, or the
   subsystem accepts documented precision loss.

## Atomic write protocol (the contract)

A save write is complete or absent - never partial.

```
1. Serialize the payload in memory. If serialization fails, abort: nothing on disk changed.
2. Compute the integrity digest over the serialized payload.
3. Write header + payload to slot_<n>.sav.tmp.
4. Flush and close the temporary file (data is on the OS side, handle released).
5. Read slot_<n>.sav.tmp back and verify the digest. If it fails, delete the .tmp and abort.
6. Rotate:  delete slot_<n>.sav.bak (if any)
            rename slot_<n>.sav      -> slot_<n>.sav.bak   (if the slot exists)
            rename slot_<n>.sav.tmp  -> slot_<n>.sav
7. Emit save_completed(slot, success, error).
```

Facts and rules:

1. Step 6 uses **rename**, never a re-write in place. Rename over an existing file is not portable
   (**VERIFY** `DirAccess.rename` behavior on Windows when the destination exists) - the rotation
   above removes/renames in an order that avoids relying on overwrite semantics.
2. A `.tmp` file found at startup means a previous write was interrupted: it is deleted, never
   promoted.
3. Load order on a corrupt or failing slot: `slot_<n>.sav` -> `slot_<n>.sav.bak` -> report failure
   to the player. Loading the `.bak` is always reported in the UI, never silent.
4. Exactly **one** `.bak` generation is kept per slot.
5. Writing runs off the main thread where possible; the payload is snapshotted on the main thread
   first (the SceneTree is not thread-safe - see `godot-engine-facts.md`).

## Integrity

| Item | Value |
|------|-------|
| Digest | SHA-256 over the serialized payload bytes (`HashingContext` / `FileAccess.get_sha256` - **VERIFY** the API name in 4.5) |
| Tamper detection | Optional HMAC-SHA256 (`Crypto.hmac_digest`) keyed with the build key |
| On mismatch at load | Refuse the file, fall back to `.bak`, report to the player |

## Encryption - and its honest limits

**Decision (2026-07-25): save files in v1 are NOT encrypted.** Integrity is the SHA-256 digest
above; that is what detects corruption and casual editing. Encryption is documented here as a
deliberate future option, and adopting it is a `save-format-spec` change through the
`save-system-change` workflow - never a quiet addition.

| Fact | Statement |
|------|-----------|
| API (if adopted later) | `FileAccess.open_encrypted_with_pass(path, mode, password)` (**VERIFY** the cipher and mode used by 4.5) |
| What it buys | Casual tamper resistance: the file is not editable with a text editor, and accidental corruption is detected |
| What it does NOT buy | **Confidentiality against the machine's owner.** The key ships inside the client; a determined player will extract it. Encryption is not anti-cheat and not a security boundary. |
| Rule | The key is never a literal in a committed source file. It is injected at build time (CI secret / environment variable) and referenced indirectly. |
| Rule | Anything that must be authoritative (currency, leaderboards, entitlements) is validated server-side or accepted as client-trusted by explicit decision - it is never "protected" by client-side AES. |
| Rule | An encrypted save still gets the digest check: encryption is not integrity. |

## Schema versioning and migration

| Rule | Statement |
|------|-----------|
| M1 | `schema_version` increases by exactly 1 per shipped shape change; versions are never reused or reordered. |
| M2 | Every version bump ships a migration step `N -> N+1`. The chain from the oldest supported version to current has no gaps. |
| M3 | A migration is a pure function: `payload(N) -> payload(N+1)`. It never touches disk and never depends on the live SceneTree. |
| M4 | Migrations run in ascending order at load and produce the current shape in memory; the file on disk is only rewritten by the next normal save (atomic protocol above). |
| M5 | Unknown fields in a payload are **preserved**, not dropped, so a save from a newer build degrades instead of losing data (**REVIEW** with the human: preserve vs reject). |
| M6 | A payload with `schema_version` greater than the build's current version is **refused** with a clear message; it is never guessed at. |
| M7 | Oldest supported version is declared here: **1** (REVIEW at each release). |
| M8 | Every migration ships with a legacy save fixture in `tests/fixtures/saves/v<N>.sav` and a test that loads it. |

## Save-triggering facts

| Trigger | Behavior |
|---------|----------|
| Checkpoint reached | Autosave to the run slot |
| Player-requested save | Explicit slot write |
| Quit / window close (`NOTIFICATION_WM_CLOSE_REQUEST`) | Attempt one final autosave; must respect the 100 ms budget |
| Crash | No save; the `.bak` plus the last autosave are the recovery path |

## VERIFY / REVIEW list

1. **VERIFY** `DirAccess.rename` overwrite behavior on Windows.
2. **VERIFY** the exact SHA-256 helper available in 4.5 and the cipher used by
   `open_encrypted_with_pass`.
3. **REVIEW** M5 (preserve unknown fields vs refuse) and M7 (oldest supported version).
4. ~~REVIEW whether encryption is used for v1~~ - **RESOLVED 2026-07-25**: no encryption in v1;
   SHA-256 digest only. HMAC and AES stay documented as future options.

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest naming
this file. Any change to the envelope, the atomic protocol, or the migration rules is a **major**
version bump and requires the `save-system-change` workflow with its human gate.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1). | cs-agentic-system-architect |
| 1.1.0 | 2026-07-25 | Crypto decision resolved at the Wave 1 gate: v1 ships digest-only, no encryption. | cs-agentic-system-architect |
