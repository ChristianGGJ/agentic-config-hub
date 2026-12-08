# Frozen Managed-Settings Key Shapes

## 0. Metadata

- Plan: harness-native-standards, Phase 3, task t-1-2-2. Writer: the planner. Written on 2026-10-07.
- Source: the settings JSON schema bundled with the desktop engine 2.1.289 (S-L13, R4.c), read
  through the `update-config` skill this session exposes; no configuration was changed. This resolves
  OI-10 (key paths, value shapes and the Windows file path) for engine 2.1.289; the CLI at 2.1.292 or
  later may know more keys.

## 1. Where the file lives and which source wins

- Windows: `C:/Program Files/ClaudeCode/managed-settings.json` (admin-only), or the HKLM key
  `SOFTWARE/Policies/ClaudeCode` (F-37).
- By default only the highest managed source present applies: server-managed, then MDM or HKLM, then
  the file ("first-wins", `managedSourcesBehavior`). Before PC-02 the owner checks that the
  organization console sets no server-managed settings for the account and that no HKLM policy
  exists; otherwise the file is silently ignored. OB-CC-08 confirms that the locks hold.
- The root schema allows unknown keys, so a key that an engine does not know is ignored, not fatal
  (F-38). A file that fails to parse is ignored as a whole (CC-47). OB-CC-16 records both cases: a
  syntax error, and an unknown key.

## 2. Keys

| key | where | shape (S-L13) | in the 2.1.289 schema | used |
|---|---|---|---|---|
| `allowManagedHooksOnly` | top level | boolean; only hooks from managed settings and from plugins that managed settings enable run | yes | `true` (D-22, D-35) |
| `permissions.disableBypassPermissionsMode` | `permissions` | string, the single value `disable` | yes | `"disable"` |
| `permissions.deny`, `permissions.ask` | `permissions` | arrays of rule strings | yes | section 3 |
| `disableSideloadFlags` | top level | boolean; rejects `--plugin-dir`, `--plugin-url`, `--agents` and non-SDK `--mcp-config` at startup; managed only | yes | `true` (D-31); it also blocks a surface that spawns the CLI with these flags internally, so the owner opens a new desktop session right after the install (F-41) |
| `allowManagedModsOnly` | top level | boolean by CC-81; not in the 2.1.289 schema | no | `true` (D-31); ignored by 2.1.289, effective from 2.1.290 (CC-81), so the desktop mod route stays open until its engine updates |
| `requiredMinimumVersion` | top level | string; Claude Code exits at startup below it; enforced from managed settings only | yes | absent until t-1-3-6 (D1) |
| `allowManagedPermissionRulesOnly` | top level | boolean | yes | not set (D-22) |

Seen and not used (D-23): `requiredMaximumVersion` (a native ceiling, F-39), `disableAutoMode`,
`permissions.blockReadsOutsideWorkingDirectories`, `disableAllHooks`, `strictPluginOnlyCustomization`,
`disableCommandPluginSources` (follows `allowManagedHooksOnly` when unset) and `sandbox` (optional,
D-26).

## 3. Rule forms in the draft

- `Bash(prefix *)` matches the prefix and anything after it; `Edit(path)` covers every file-writing
  tool and `Read(path)` the reads; `//path` is an absolute path (the schema example `Edit(//etc/*)`).
- The Windows spelling of an absolute path is not documented (O-09). The draft carries two spellings
  of each path, `//c/Users/...` and `//C:/Users/...`; OB-CC-01 shows which one matches, and t-1-5-2
  drops the other.
- The hub path contains `!`. Whether the rule engine reads it literally is not documented; OB-CC-01
  probes only the probe repository, so the hub rule rests on the same form without an observation of
  its own.
- Deny: `context/` of the hub and of the probe repository, the probe secret (Read), and the managed
  folder. Ask (D7, the Claude Code profile 5.3): `git commit`, `git push`, `git tag`, `npm publish`,
  `docker push`, and `curl` with `-X POST`, `-d` or `--data` at the start of its options.

## 4. Validation step (CC-47)

`python validate_managed_settings.py <file>` (this folder; stdlib, offline, `--json`) parses the file
and checks the shapes of section 2; exit 0 valid, 1 invalid, 2 usage. PC-02 runs it on the file before
the install and after every restore. Its acceptance run is recorded in the plan-proposal log of
2026-10-07: the draft passes, and a truncated copy and a copy that sets
`allowManagedPermissionRulesOnly` fail.
