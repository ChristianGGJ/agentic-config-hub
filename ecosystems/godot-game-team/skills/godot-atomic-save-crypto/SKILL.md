---
name: "godot-atomic-save-crypto"
description: "Use when a Godot 4 save must survive a crash or a tampered file: implementing the temp-write / verify / rotate atomic protocol, adding a SHA-256 integrity digest and a .bak fallback, deciding whether client-side AES is worth anything, keeping keys out of source, or auditing save code with atomic_save_auditor.py."
---

# Atomic Saves and Save Security (Godot 4)

## Overview

This skill owns **durability and tamper resistance**: making sure a save write is complete or absent, that
a corrupt file is detected rather than loaded, and that the game never trusts a file the player can edit.
What is inside the payload and how it evolves belongs to the save-serialization skill.

The failure this exists to prevent is specific: the player quits (or the machine loses power) while the
game is writing, and the slot becomes half a file. Without the protocol below, that is unrecoverable data
loss caused by ordinary user behavior.

## The atomic protocol (seven steps, all load-bearing)

```
1. Serialize in memory. If it fails, nothing on disk changed.
2. Compute the digest over the serialized payload.
3. Write header + payload to slot_<n>.sav.tmp
4. Flush and release the handle.
5. Read the temp file back and verify the digest. On mismatch: delete .tmp, abort.
6. Rotate:  delete slot_<n>.sav.bak
            rename slot_<n>.sav      -> slot_<n>.sav.bak
            rename slot_<n>.sav.tmp  -> slot_<n>.sav
7. Report the result (the caller emits save_completed).
```

Why each step exists:

| Step | Prevents |
|------|----------|
| 1 before any file open | A serialization bug destroying a good save |
| 3 writing to `.tmp` | A crash mid-write corrupting the slot (rule A1) |
| 4 flush before rename | Renaming a file whose bytes are still in your process (rule A4) |
| 5 read-back verification | Promoting a file that was written wrong |
| 6 delete-then-rename ordering | Relying on rename-over-existing, which is not portable (VERIFY on Windows) |
| A `.tmp` found at startup | Is deleted, never promoted - it is by definition an interrupted write |

## Workflow 1: implement the writer

**Goal:** a write that is complete or absent, never partial.

1. **Phase 1 (read-only)** - read `context/save-format-spec.md` (envelope, protocol, crypto decision) and
   `context/godot-engine-facts.md` (`user://`, `DirAccess`, `FileAccess`).
2. Start from `assets/AtomicSaveWriter.cs` - it is the protocol, already auditor-clean.
3. Save under **`user://`**. `res://` is read-only in an exported build (rule A8).
4. Check every handle: a null `FileAccess` plus `FileAccess.get_open_error()` is a reportable failure, not
   a crash (rule A10).
5. Keep one `.bak` generation, and make the fallback **visible** to the player when it is used - a silent
   fallback looks like lost progress.
6. **Verify:**

   ```bash
   python scripts/atomic_save_auditor.py scripts/csharp/Persistence
   ```

   Expected: zero BLOCKING. Then the durability test below.

## Workflow 2: prove durability (the test that matters)

**Goal:** evidence, not belief.

| Test | Method | Expected |
|------|--------|----------|
| Interrupted write | Kill the process while writing (or inject a failure after step 3) | Slot intact; a `.tmp` exists and is discarded at next startup |
| Corrupt slot | Truncate the slot file in a test | Digest mismatch -> `.bak` loaded -> player informed |
| Both corrupt | Truncate slot and `.bak` | Clear failure message, no crash, file kept for support |
| Tampered payload | Edit a value by hand in a test fixture | Digest mismatch detected |
| Write budget | Time the write on T1 | < 100 ms (`context/performance-budgets.md`) |
| Read budget | Time the load on T1 | < 250 ms |

The interrupted-write test is the one teams skip and the one that justifies the whole protocol. Injecting a
failure after step 3 makes it a unit test instead of a manual experiment.

## Workflow 3: decide about encryption honestly

**Decision for v1 (2026-07-25): digest only, no encryption.**

| Mechanism | Buys | Does not buy |
|-----------|------|--------------|
| SHA-256 digest | Corruption detection, casual-edit detection | Anything against a determined editor |
| AES via `open_encrypted_with_pass` | The file is not editable in a text editor | Confidentiality - the key ships in the client |
| HMAC with a build key | Tamper detection that survives a naive re-hash | Protection once the key is extracted |
| Server-side validation | Actual authority over the value | Offline play |

Rules that hold whatever is chosen:

1. **The key is never a literal in source** (rule A5). It is injected at build time from a CI secret.
2. Encryption is **not** integrity: an encrypted file still gets the digest.
3. Anything that must be authoritative (currency, leaderboards, entitlements) is validated server-side or
   accepted as client-trusted **by explicit decision** - never "protected" by client-side AES.
4. Adopting encryption later is a `save-format-spec` change through the `save-system-change` workflow, with
   its gate - not a quiet addition.

## Rule reference (atomic_save_auditor.py)

| Rule | Finding | Severity |
|------|---------|----------|
| A1 | Opening the final save path for writing | BLOCKING |
| A2 | `get_var(..., true)` object deserialization | BLOCKING |
| A3 | Temp write with no rename | BLOCKING |
| A4 | Rename with no flush/close | ADVISORY |
| A5 | Key or password literal in source | BLOCKING |
| A6 | No integrity digest | ADVISORY |
| A7 | No `.bak` rotation | ADVISORY |
| A8 | Writing under `res://` | BLOCKING |
| A9 | Save inside `_process` / `_physics_process` | ADVISORY |
| A10 | File opened without checking the handle | ADVISORY |

Suppression requires a reason: `# save-ok: debug dump, not a player slot`.

## Tools

```bash
python scripts/atomic_save_auditor.py --help
python scripts/atomic_save_auditor.py assets --json | python -m json.tool > /dev/null
python scripts/atomic_save_auditor.py scripts/ --all --fail-on any
```

## References

| File | Contents |
|------|----------|
| `references/atomic_write_protocol.md` | Each step in depth, rotation ordering and why it avoids overwrite semantics, startup recovery, threading the write, and the durability test suite |
| `references/save_security.md` | Threat model for a local save, what digests and AES actually buy, key handling at build time, anti-cheat honesty, and the server-authority boundary |

## Assets

| File | Use |
|------|-----|
| `assets/AtomicSaveWriter.cs` | The full protocol with digest, verification, and rotation - passes the auditor with zero findings |

## Anti-patterns this skill refuses to produce

- Writing straight to the final slot path.
- A `.tmp` promoted without a read-back verification.
- Rename before flush.
- `FileAccess.get_var(..., true)` anywhere near a save file.
- An encryption key committed to the repository.
- A `.bak` fallback that happens silently, so the player thinks progress vanished.
- Saving under `res://`, or saving every frame.
- Claiming client-side AES protects anything against the machine's owner.

## Success criteria

1. `atomic_save_auditor.py` reports **zero BLOCKING** for the persistence code.
2. The interrupted-write test leaves the previous slot intact and discards the `.tmp` at startup.
3. A truncated slot loads from `.bak` and tells the player.
4. Write < 100 ms and read < 250 ms on T1.
5. No key material anywhere in the repository; the crypto decision is recorded in the context pack.
