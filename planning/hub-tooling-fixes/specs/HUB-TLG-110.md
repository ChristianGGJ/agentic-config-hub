# HUB-TLG-110 - the compiler names failed restores and refuses links (SEC101-07, -08)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-110` |
| Engagement / wave | `hub-tooling-fixes` / `W2` (gate 2, decision D-2) |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at gate 2 on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `none` (`scripts/agent_compiler.py` is in the owner's lane; its outputs under `.claude/` and `.agents/` are never written by hand and are not in scope) |
| Depends on | `none` |
| Ledger state at issue | r2: `remediation`, cycle 2/3 (HUB-SEC-102 FAIL on SEC102-01; gate 3, decision D-3) |
| Budget | 70 tool calls (55 child + 15 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/agent_compiler.py`, `tests/test_agent_compiler.py`.
**Written by someone else:** `planning/hub-tooling-fixes/**` - the orchestrator.
**Out of scope:** the hub's own `.claude/`, `.agents/` and `planning/hub-orchestration/compile-report.json`, the schemas and tables under `scripts/harness/`, `tests/fixtures/**`, every other file. Never run the compiler against the hub root. If the fix needs another file, stop and report it in the envelope instead of writing it.

## 2. Content

Findings of HUB-SEC-101 on HUB-TLG-102 (manifest section 13).

1. **SEC101-07.** `commit()` swallows a failed restore (`except OSError: pass`) and then reports "every file of this run
   was rolled back". Reproduced 2026-10-18 by the parent's check: the restore of `.claude/skills/fx-skill/SKILL.md` is
   made to fail and the message still claims a full rollback. Required: collect every restore or re-creation that fails
   and name each path (relative to the root) in the `E-WRITE-FAILED` message, which then says the rollback is
   incomplete; when every restore succeeds the message is unchanged.
2. **SEC101-08 (raised to HIGH by the parent).** Reproduced 2026-10-18: `.claude/skills/fx-skill` replaced by a Windows
   junction to a folder outside the root that holds byte-identical files; after a source file is removed, one compile
   exits 0, deletes the orphan **outside the root, through the junction**, and removes the junction. On this machine
   (Python 3.12) `os.path.islink()` is False for a junction, `os.path.isjunction()` is True, and `os.walk()` enters a
   junction given as its top folder. Required: before reading, writing or removing, refuse with `E-OUTPUT-FOREIGN` any
   recorded skill folder, any agent output and any of their parent folders under the root that is a symbolic link or a
   junction (`os.path.islink`, plus `os.path.isjunction` where it exists, plus a resolved-path check that the real path
   stays under the root, which also covers Python versions without `isjunction`); nothing is written or removed through
   it and the link itself stays.
3. **Cycle 2 (r2, decision D-3).** HUB-SEC-102 found the r1 fix incomplete, and the parent confirmed it:
   - **SEC102-01 (HIGH).** The link check runs on the skill folder and the folders above it, never on the folders
     inside it. With `.claude/skills/fx-skill/references` made a junction to a folder outside the root, one compile
     exited 0, deleted `notes.md` outside the root through it and removed the junction. `skill_files` skips a subfolder
     only on `os.path.islink`, which is False for a junction. Required: every read, write and removal target is checked
     (the target and each folder between the root and it), and the walk of a recorded folder - and of a source skill
     folder - refuses or skips any subfolder that is a link, a junction, or whose real path is not where its plain path
     says; the compile then fails with `E-OUTPUT-FOREIGN`, nothing behind the link changes and the link stays.
   - **SEC102-02.** Where `os.path.isjunction` does not exist (Python 3.8-3.11) the only defence is "the real path stays
     under the root", so a junction pointing INSIDE the root passes; the parent's check reproduces it by removing the
     attribute: the mirrored files were deleted. Required: refuse any path whose real path differs from its plain path
     (case-normalised), with or without `isjunction`.
4. New tests cover the r1 and r2 cases, including a real junction when `mklink /J` is available (skip with a reason otherwise); the r2 tests fail on the cycle-1 compiler (`planning/hub-tooling-fixes/baseline/HUB-TLG-110-c2/`). Existing tests when `mklink /J` is available (skip with a reason otherwise); they
   stay green and are not weakened; HUB-TLG-102's acceptance still passes. Script contract C1-C8.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | a failed restore is named in `E-WRITE-FAILED` and the message no longer claims a full rollback | `planning/hub-tooling-fixes/checks/HUB-TLG-110.py` part A |
| A2 | a recorded skill folder that is a junction is refused with `E-OUTPUT-FOREIGN`; nothing behind it changes and the junction stays | same script, part B |
| A3 | both behaviours fail against the baseline compiler | same script, part C |
| A4 | the compiler suite is green and has more tests than the cycle-2 baseline; HUB-TLG-102's acceptance passes | same script, part D |
| A5 | `scripts/agent_compiler.py` passes the script contract (`--strict`) | same script, part E |
| A6 | a junction one level below a recorded skill folder is refused; nothing behind it changes; it stays | same script, part F |
| A7 | a recorded skill folder that is a junction pointing inside the root is refused, with and without `os.path.isjunction` | same script, part G |
| A8 | parts F and G fail against the cycle-1 compiler | same script, part H |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-tooling-fixes/checks/HUB-TLG-110.py
```

## 4. Rollback

Both files are tracked and unchanged since HEAD b7f51ff; baseline copies under `planning/hub-tooling-fixes/baseline/HUB-TLG-110/`. Rollback is copying them back (or the owner's `git restore`). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The link refusal blocks a legitimate setup that registers skills through a link | LOW | cs-agentic-system-architect (the hub registers none; documented in the envelope) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
| r2 | 2026-10-18 | Cycle 2 (D-3): SEC102-01, SEC102-02; acceptance A6-A8; A4 against the cycle-2 baseline |
