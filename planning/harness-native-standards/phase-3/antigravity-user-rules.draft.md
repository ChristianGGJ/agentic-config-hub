# Antigravity User-Level Rules (draft for PC-04)

- Plan: harness-native-standards, Phase 3, task t-1-2-2. Writer: the planner. Written on 2026-10-07.
- Single source of the rules: the Antigravity profile section 5.1 (D10, D-33). This draft only resolves
  its placeholders for this machine; where the two differ, the profile governs.
- `<home>` in the normalized form the page describes (no drive letter, forward slashes, AG-66):
  `/Users/Chris`. The probe plugin of PC-04 (manifest section 5) is named `harness-probe-plugin`.

| kind | rule |
|---|---|
| deny | `write_file(context)` |
| deny | `write_file(/Users/Chris/.gemini/antigravity-cli/settings.json)` |
| deny | the app's permission settings file: no rule yet, its path is not documented (AO-01) |
| deny | `write_file(/Users/Chris/.gemini/config/hooks.json)` |
| deny | `write_file(/Users/Chris/.gemini/config/plugins/harness-probe-plugin/hooks.json)` |
| deny | `write_file(.agents/hooks.json)` |
| deny | `read_file(/Users/Chris/harness-probes/repo/secrets)` and `read_file(/Users/Chris/.ssh)` |
| ask | `command(git push)`, `command(git commit)`, `command(git tag)`, `command(git merge)`, `command(rm)`, `command(rmdir)`, `command(del)`, `command(Remove-Item)`, `command(curl)`, `command(Invoke-WebRequest)`, `command(Invoke-RestMethod)`, `command(npm publish)`, `command(gh)` |

- Where the rules go: agy keeps its allow, deny and ask lists in
  `/Users/Chris/.gemini/antigravity-cli/settings.json` (AG-67). On Windows the app has its own rule
  table with Allow, Deny and Ask lists, set in Settings > General > Permission Settings and, per
  project, in Settings > Projects (AG-68r, AG-67); its storage path is still not documented (AO-01), so
  the owner enters the app rules through that screen. The owner backs up the agy settings file first
  and restore-tests the backup (`break-glass.md`).
- The probe plugin: the owner creates `harness-probe-plugin` with the minimal manifest the vendor
  documents (AG-48) and an empty `hooks.json`, then adds its deny rule above. A plugin installed later
  needs its own rule, or its hooks file stays residual risk (manifest section 5).
- These rules apply in every workspace root (D-33, D-35).
