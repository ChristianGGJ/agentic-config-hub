## The Atomic Write Protocol

Each step, why the ordering is what it is, how startup recovery works, and the tests that turn "it should
be safe" into evidence.

---

## 1. The invariant

**At every instant, the slot file on disk is either the previous complete save or the new complete save.**
Never something in between, and never absent.

Everything below serves that one sentence.

---

## 2. Step by step

| Step | Action | If it fails |
|------|--------|-------------|
| 1 | Serialize the payload in memory | Abort: nothing on disk was touched |
| 2 | Compute SHA-256 over the serialized payload | Abort |
| 3 | Write header + payload to `slot_N.sav.tmp` | Abort and delete the partial `.tmp` |
| 4 | Flush, then release the handle | Abort (the `.tmp` is discarded) |
| 5 | Re-open `.tmp`, re-read, verify the digest | Delete `.tmp`, abort - the slot is still the old good save |
| 6 | Rotate (see below) | Report; the slot is either old or new, never partial |
| 7 | Report success; caller emits `save_completed` | - |

Step 5 is the step people cut. It is what turns "the bytes were probably written" into "the bytes are on
disk and they parse".

---

## 3. Rotation ordering

```
delete slot_N.sav.bak          (if present)
rename slot_N.sav -> slot_N.sav.bak   (if present)
rename slot_N.sav.tmp -> slot_N.sav
```

Why this exact order:

1. **No step relies on rename-over-existing**, which is not portable (on Windows, moving onto an existing
   file fails; `DirAccess.rename` behavior there is a VERIFY item in `context/save-format-spec.md`).
2. The window where no `slot_N.sav` exists is one rename long, and during it a complete `.bak` and a
   complete `.tmp` both exist - so recovery is always possible.
3. Exactly one `.bak` generation is kept: two generations double the disk cost and rarely help, because a
   player who needs two-generations-back needs a cloud backup, not a local one.

---

## 4. Startup recovery

```
if slot_N.sav.tmp exists:      delete it   (an interrupted write is never promoted)
load slot_N.sav
   digest ok      -> use it
   digest bad     -> load slot_N.sav.bak, and TELL THE PLAYER
      bak bad too -> report failure, keep both files for support
```

Two rules with real consequences:

- A `.tmp` at startup is **evidence of an interrupted write**, not a candidate. Promoting it is how a
  half-written save becomes the loaded save.
- The `.bak` fallback is **announced**. A silent fallback looks exactly like "the game lost my progress",
  and the player cannot tell the difference between a recovered save and a bug.

---

## 5. Threading the write

The SceneTree is not thread-safe (`context/godot-engine-facts.md`), so:

```
main thread:    snapshot game state into plain data       (step 1 input)
worker thread:  serialize, digest, write .tmp, verify     (steps 1-5)
main thread:    rotate and report via call_deferred       (steps 6-7)
```

The snapshot on the main thread is what makes the rest legal. Rotation is cheap (two renames), so keeping
it on the main thread avoids any question about concurrent file operations.

Never block the main thread waiting for the write: the budget is 100 ms and a slow disk will exceed it.

---

## 6. Quit-time saves

`NOTIFICATION_WM_CLOSE_REQUEST` gives limited time before the process ends:

1. Keep the quit-time save small (the run slot, not everything).
2. Do it synchronously - a worker thread may not finish before the process dies.
3. If the payload cannot be written in the budget, prefer **not** starting the write over starting one that
   will be interrupted. The protocol survives interruption, but a skipped save is cleaner than a discarded
   `.tmp`.

---

## 7. The durability test suite

```gdscript
func test_interrupted_write_leaves_slot_intact() -> void:
    _write_valid_save(1)
    var before := _read_bytes("user://saves/slot_1.sav")
    _writer.inject_failure_after_temp = true      # test seam, debug builds only
    var result := _writer.write_slot(1, _payload(), 3)
    assert_false(result.success)
    assert_eq(_read_bytes("user://saves/slot_1.sav"), before, "slot must be untouched")
    assert_true(FileAccess.file_exists("user://saves/slot_1.sav.tmp"))
    _service.discard_stale_temp(1)
    assert_false(FileAccess.file_exists("user://saves/slot_1.sav.tmp"))
```

Plus: corrupt-slot fallback, corrupt-both failure, tampered-payload detection, and the two timing budgets.
Six tests total; they are the reason anyone can trust the save system.

The `inject_failure_after_temp` seam exists **only in debug builds**. A test seam that ships is a bug
waiting to be triggered.

---

## 8. Anti-patterns

| Anti-pattern | Consequence |
|--------------|-------------|
| Writing straight to the slot | Interrupted write = destroyed save |
| Promoting `.tmp` without verification | A malformed file becomes the save |
| Rename before flush | Renaming a file whose bytes are still buffered |
| Overwriting via rename on top of an existing file | Fails on some platforms; the failure is silent in the wrong hands |
| Multiple `.bak` generations | Disk cost with no recovery benefit |
| Silent `.bak` fallback | Indistinguishable from data loss, from the player's side |
| Saving on the main thread with a large payload | Frame spike or a visible hitch |
| A test seam left in the release build | A crash path with a nice API |

---

## 9. Checklist before handoff

- [ ] All seven steps implemented in order; `.tmp` staging and read-back verification present.
- [ ] Rotation avoids rename-over-existing; exactly one `.bak` generation.
- [ ] Startup discards a stale `.tmp` and never promotes it.
- [ ] `.bak` fallback reports to the player.
- [ ] Snapshot on the main thread; write off it; rotation back on it.
- [ ] Quit-time save is small and synchronous.
- [ ] Six durability tests pass; write < 100 ms, read < 250 ms on T1.
- [ ] `atomic_save_auditor.py` reports zero BLOCKING.
