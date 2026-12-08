# Break-Glass and Backup Procedure

- Plan: harness-native-standards, Phase 3, task t-1-2-2. Writer: the planner. Written on 2026-10-07.
- Who: the owner, with admin rights. The planner never touches a system path or an installed file.

## 1. Backups before any install (PC-02, PC-04)

1. Create `C:\Users\Chris\harness-probes\backups\`.
2. If `C:\Program Files\ClaudeCode\managed-settings.json` exists, copy it there with the date in its
   name. Copy the Antigravity user-level settings files of the Antigravity profile 5.1 there too.
3. Restore test: copy each backup to a scratch name and compare the two with `Get-FileHash`; the
   hashes must be equal.

## 2. Install (PC-02)

1. Run `python validate_managed_settings.py managed-settings.draft.json` (this folder); it must print
   VALID.
2. Check that no server-managed settings and no HKLM `SOFTWARE\Policies\ClaudeCode` policy exist
   (`key-shapes.md` 1).
3. In an elevated PowerShell, copy the draft to `C:\Program Files\ClaudeCode\managed-settings.json`.
4. Start a terminal session and run OB-CC-08. Then open a new desktop Code session at once: if it
   fails to start, break glass (section 3) and tell the planner, since `disableSideloadFlags` may block
   a surface that spawns the CLI with the flags it rejects (F-41).

## 3. Break glass (a surface locked out, a lock that blocks needed work, or anything unexpected)

1. Close every Claude Code session, desktop and terminal.
2. In an elevated PowerShell, rename the file to `managed-settings.json.disabled`.
3. Start a terminal session: it must start, and bypass mode is offered again (the locks are gone).
4. Append a record to the probe log with `probe` set to `BREAK-GLASS`, and tell the planner.

## 4. Restore after a break glass or a tamper probe

1. Validate the file (section 2, step 1), then rename it back.
2. Start a session and re-run OB-CC-08 before the next probe (observation plan 2.1).
