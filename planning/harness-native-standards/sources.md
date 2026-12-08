# Sources and Version Timeline - harness-native-standards, Phase 1

- **Plan:** harness-native-standards, Phase 1 (DISCOVERY). Distinct from phases 1-4 of
  the BSP engine, which are closed.
- **Plane:** hub (development). **Pilot:** `ecosystems/_local/al-tiket/` (read-only in
  this phase).
- **Writer:** the cs-project-planner main thread only. Researchers return claims with
  sources in their reports; they never write here.
- **Cut-off date:** 2026-10-04. **Status:** Phase 1 closed on 2026-10-04; open again from 2026-10-06 for the Phase 2
  additions (version log, the W1 delta, new sources).

---

## 1. Reading rule (binds every claim of this plan)

Written before the first research wave, as the owner required. The rule below renders
the owner's Spanish original of 2026-10-04 in English; where the two differ, the
original governs.

**R1 Compliance level**

- **ENFORCED:** a harness mechanism blocks or forces the behaviour, whatever the model
  decides.
- **DOCUMENTED:** it is in the official documentation, but it has not been observed.
- **INSTRUCTED:** it is only text in a prompt or in an agent file. An instruction to the
  model never counts as compliance.
- **UNAVAILABLE:** the harness has no such mechanism.

**R1.1 Agreed reading** (owner's decision at GATE 1, 2026-10-04: "strict"):

- ENFORCED requires first-hand observation (R4) or a run recorded in this repository
  with its evidence.
- A mechanism that a T1 source describes as blocking, but that nobody has observed, is
  DOCUMENTED and carries the tag `blocking per T1`.
- The tag never upgrades the level. Only an observation promotes a claim to ENFORCED.

**R2 Currency against the reference versions** (section 3). Every claim declares the
version range and the surface it applies to (desktop, CLI headless or IDE). States:

- **CURRENT:** a T1 source supports it for the reference version, and no later changelog
  entry contradicts it.
- **OBSOLETE:** it was true in an earlier version, but the changelog changed it at or
  before the reference. The version of the change is recorded and the claim goes to the
  superseded-limitations table (section 7). It is never presented as a current limit.
- **UNVERIFIED:** it cannot be placed against the reference (no version and no date), or
  only T3 or T4 sources support it.

**R2.1 Planner's reading for undated pages** (stated 2026-10-04 at the W2 checkpoint; the
owner may correct it): an official page with no date, read on the access date, describes
the version current on that date. A claim read from it is CURRENT for the reference when
no newer version shipped between the reference and the access date and no changelog
entry contradicts it; otherwise it is UNVERIFIED.

Source tiers:

- **T1:** official documentation, changelog or release notes of the vendor.
- **T2:** official repositories or issues, or vendor staff. Corroborates.
- **T3** (recognised technical blogs) and **T4** (forums): hints only, never the only
  evidence.
- **L** (added by this plan for R4): a first-hand reading on this machine, read-only and
  offline. It supports existence and version at the local install. It supports ENFORCED
  only when it is an observation of the block itself.

**R3** Every claim cites `[S-nn]` from the register (section 4). Every source records
its URL (or local path and command), publisher, the version it applies to, its
publication or update date, the access date and its tier.

**R4 First-hand local evidence, read-only and offline**

- Claude Code: the `version` field of the desktop session JSONL
  (`~/.claude/projects/<project>/<session>.jsonl`) and `claude --version` for the CLI.
- Antigravity: the ProductVersion of
  `%LOCALAPPDATA%\Programs\Antigravity\Antigravity.exe`, read with PowerShell without
  opening the app.
- Both harnesses self-update. If a reading changes during the phase, the new version
  goes to the version log (section 8) and the claims that depend on it are reviewed.

**R4 extension** (approved at GATE 1, 2026-10-04):

- **R4.a** Names only, never contents, of the Antigravity configuration folders and of
  `~/.gemini`.
- **R4.b** `claude --help` of the CLI on PATH.
- **R4.c** The tools and skills this session (desktop engine 2.1.286) exposes, as
  evidence of availability at that version; never of enforcement unless a block is
  observed.

---

## 2. Local evidence (tier L)

| id | Reading | Path or command | Result | Read on |
|---|---|---|---|---|
| S-L01 | Desktop engine of this session | `version` field of `~/.claude/projects/C--Users-Chris-Documents---IA-Proyects-Git-agentic-config-hub/750f78f5-6ec8-4d7d-8000-fab704dd369e.jsonl` | 2.1.286; `permissionMode` auto | 2026-10-04 |
| S-L02 | Local engine timeline | `version`, `entrypoint`, `timestamp`, `permissionMode` and `cwd` fields of the 210 local session JSONL files (488 MB) | Section 3.2 | 2026-10-04 |
| S-L03 | CLI binaries | `claude --version` on `%APPDATA%\npm\claude.cmd` and on `~\.local\bin\claude.exe`; `type -a claude` (Git Bash) and `Get-Command claude -All` (PowerShell -NoProfile) inside this app | npm 2.1.278 is on the user PATH and is what both tool shells resolve, as does `scripts/claude_code_adapter.py` (`shutil.which`); native 2.1.78 (file dated 2026-03-18) is not on the user PATH | 2026-10-04 |
| S-L04 | Antigravity agent app | ProductVersion of `Antigravity.exe` and of `resources\bin\language_server.exe` | 2.19.1.0 (file dated 2026-09-30); the language server declares no version (same date) | 2026-10-04 |
| S-L05 | Second Google product | Paths of running processes; ProductVersion of `%LOCALAPPDATA%\Programs\Antigravity IDE\Antigravity IDE.exe` | Antigravity IDE 2.5.5 (file dated 2026-08-13), with its own `language_server_windows_x64.exe`; running | 2026-10-04 |
| S-L06 | Tool surface of this session (R4.c) | Tools visible to the main thread of a desktop 2.1.286 session | Agent (model alias sonnet, opus, haiku or fable; runs in background by default; `isolation` worktree or remote); Workflow (deterministic multi-agent scripts, the "ultracode" route; default size guideline under 10 agents); SendMessage; TaskStop; Monitor; ScheduleWakeup; CronCreate, CronList, CronDelete; EnterWorktree, ExitWorktree; EnterPlanMode, ExitPlanMode; AskUserQuestion; Skill. Built-in agent types: general-purpose, Explore, Plan, claude-code-guide; Explore and Plan are described without Edit and Write | 2026-10-04 |
| S-L07 | CLI help (R4.b) | `claude --help` on CLI 2.1.278 | Section 3.3 | 2026-10-04 |
| S-L08 | Antigravity configuration names (R4.a) | Names only under `~/.gemini`, `~/.antigravity`, `%APPDATA%\Antigravity`, `%LOCALAPPDATA%\Antigravity`, `%APPDATA%\npm` | Section 3.4 | 2026-10-04 |
| S-L09 | Bundled Workflow documentation (R4.c) | The `workflow-authoring` skill shipped with desktop engine 2.1.286, read through the Skill tool | Section 3.5 | 2026-10-04 |
| S-L10 | Bundled settings documentation and JSON schema (R4.c) | The `update-config` skill shipped with desktop engine 2.1.286, including the full settings JSON schema, read through the Skill tool; no configuration was changed | Section 3.5 | 2026-10-04 |
| S-L11 | Desktop engine at the Phase 2 start | `version` field of the same session JSONL | 2.1.288 (2.1.286 on 2026-10-04) | 2026-10-06 |
| S-L12 | Desktop engine after the session restart, before the Phase 3 manifest | `version` field of the same session JSONL | 2.1.289 (2.1.288 on 2026-10-06) | 2026-10-07 |
| S-L13 | Bundled settings JSON schema at desktop engine 2.1.289 (R4.c) | The `update-config` skill this session exposes, read through the Skill tool; no configuration was changed | Keys and shapes in `phase-3/key-shapes.md`: the Windows managed file `C:/Program Files/ClaudeCode/managed-settings.json`, `requiredMinimumVersion` and `disableSideloadFlags` present, `allowManagedModsOnly` absent, unknown keys allowed at the root | 2026-10-07 |
| S-L14 | CLI on PATH after the owner's update (PC-03) | `claude --version` | 2.1.296 (2.1.278 on 2026-10-07) | 2026-10-09 |
| S-L15 | Desktop engine | `version` field of the same session JSONL | 2.1.295 from 2026-10-10T04:26Z (2.1.289 on 2026-10-07) | 2026-10-09 |
| S-L16 | Antigravity app | ProductVersion of `Antigravity.exe`, read with PowerShell | 2.21.1.0 (2.19.1.0 on 2026-10-07) | 2026-10-09 |
| S-L17 | agy after the owner's install (PC-05) | agy's version as the owner read it in the owner's terminal; agy is not on this session's PATH | 1.3.3 (reported by the owner; not installed before) | 2026-10-09 |
| S-L18 | Installed managed-settings file (PC-02) | `Test-Path`, `Get-FileHash` and `LastWriteTimeUtc` of `C:/Program Files/ClaudeCode/managed-settings.json`, read with PowerShell | present; hash equal to `phase-3/managed-settings.draft.json`; created (installed) 2026-10-10T04:16Z; its LastWriteTime 2026-10-07T18:14Z is the draft's, kept by Copy-Item | 2026-10-09 |
| S-L19 | Tool list of the agy 1.3.3 TUI agent (OI-08) | The owner asked the agy TUI to list every tool it can call and pasted the answer, 2026-10-10 | read view_file; edit replace_file_content; write write_to_file; shell run_command, manage_task, schedule; web read_url_content, search_web; subagents invoke_subagent, define_subagent, manage_subagents, send_message; ask the user ask_question; no local search tool (grep and find run through run_command); the app list was not read and may differ | 2026-10-10 |

---

## 3. Reference versions and timelines

### 3.1 Reference versions (fixed by W1, 2026-10-04)

The rule: the reference of each harness is the newer of the version measured here and
the latest published version W1 found; where the published one is newer, it governs.

| Harness | Surface | Measured (L) | Latest published | Reference | Note |
|---|---|---|---|---|---|
| Claude Code | All surfaces | - | 2.1.292, 2026-10-06 [S-012] | **2.1.292** | Phase 2 reference (D-18); the Phase 1 reference was 2.1.289 (2026-10-03) [S-101, S-212] |
| Claude Code | Desktop app, Code tab engine | 2.1.288 [S-L11] (2.1.286 in Phase 1 [S-L01]) | - | 2.1.292 | 4 version numbers behind; this surface self-updates. The desktop app number (2.19675.0, measured by the owner) is not the harness number |
| Claude Code | CLI headless (`claude -p`, BSP engine) | 2.1.278 [S-L03] | - | 2.1.292 | 14 version numbers behind; installed through npm, a channel that does not auto-update [S-111]. A stale native binary 2.1.78 is also installed (F-02) |
| Antigravity | Agent app | 2.19.1 [S-L04] | 2.19.1, 2026-09-30 [S-401] | **2.19.1** | Measured equals published. Its agent engine (`language_server.exe`, built 2026-09-30) declares no version |
| Antigravity | CLI `agy` (headless, D-05) | not installed here (`%LOCALAPPDATA%\agy\bin` absent) | agy 1.2.14, 2026-09-30 [S-902] | **agy 1.2.14** | Its own version line, installed separately from the app [S-909] |
| Antigravity IDE | IDE | 2.5.5 [S-L05] | - | out of scope | Owner's decision at GATE 1 (F-01) |

R4 readings were re-taken at the W1 and W2 checkpoints and had not changed: desktop
engine 2.1.286, CLI 2.1.278, Antigravity 2.19.1.0. The `agy` reading is of the same kind
as R4, for the surface that D-05 added.

### 3.2 Local Claude Code timeline [S-L02]

Desktop engine versions seen on this machine since the earlier research (2026-09-18):

| Version | First seen (UTC) | Last seen (UTC) | Sessions | Note |
|---|---|---|---|---|
| 2.1.274 | 2026-09-18 17:30 | 2026-09-18 19:28 | 4 | Engine on the day the earlier research was corrected |
| 2.1.275 | 2026-09-18 20:05 | 2026-09-22 16:17 | 10 | |
| 2.1.78 | 2026-09-20 04:56 | 2026-09-20 09:13 | 25 | BSP workers in `.claude/worktrees/*` running the stale native CLI (F-02, F-03) |
| 2.1.278 | 2026-09-20 22:49 | 2026-09-26 00:03 | 66 | BSP workers in `.claude/worktrees/*` running the npm CLI |
| 2.1.280 | 2026-09-22 17:20 | 2026-09-24 19:44 | 9 | |
| 2.1.281 | 2026-09-24 19:21 | 2026-09-28 21:48 | 7 | |
| 2.1.284 | 2026-09-28 22:06 | 2026-10-01 19:50 | 8 | |
| 2.1.286 | 2026-10-01 20:29 | 2026-10-04 (this session) | 10 | Desktop reference |

- Also recorded: entrypoint `cli` 2.1.278 (2026-09-20 04:49, 1 session) and `sdk-cli`
  2.1.278 (2026-09-20 04:54, 1 session in `.claude/worktrees/discovery`).
- Not seen locally between 2.1.274 and 2.1.286: 2.1.276, 2.1.277, 2.1.279, 2.1.282,
  2.1.283, 2.1.285. Auto-update can skip versions; W1 fills them from the changelog.
- Starting permission mode (first recorded per session): `auto` appears from 2.1.177
  (2026-06-18). On 2.1.284 (7 of 8 sessions) and 2.1.286 (6 of 10) every session that
  records a starting mode records `auto`; the rest record none. This is consistent with
  H-CC-01 but does not prove it: the owner may choose auto mode.

### 3.3 CLI 2.1.278 help, highlights [S-L07]

- Present: `-p/--print`; `--output-format` (text, json, stream-json); `--input-format`;
  `--json-schema`; `--max-budget-usd` (print only); `--agent`; `--agents <json>`;
  `--permission-mode` (acceptEdits, auto, bypassPermissions, manual, dontAsk, plan);
  `--permission-prompts` (host, none; with print, `none` denies anything that would
  prompt); `--allowedTools`, `--disallowedTools`, `--tools`; `--settings`,
  `--setting-sources` (user, project, local); `--restricted`; `--safe-mode`; `--bare`;
  `--effort` (low, medium, high, xhigh, max); `--model`, `--fallback-model`;
  `-w/--worktree`; `--bg/--background` with the commands `agents`, `attach`, `logs`,
  `stop`, `rm`, `respawn`; `--resume`, `--continue`, `--fork-session`, `--session-id`,
  `--no-session-persistence`; `--include-hook-events`; `--forward-subagent-text`;
  `--mcp-config`, `--strict-mcp-config`; `--plugin-dir`, `--plugin-url`; `--add-dir`;
  `--system-prompt`, `--append-system-prompt`, `--system-prompt-snapshot`; `--cloud`;
  `--remote-control`. Commands: `mcp`, `plugin`, `auto-mode`, `doctor`, `install`,
  `update`, `ultrareview`, `project`, `import`, `gateway`, `setup-token`.
- Absent from the help: `--max-turns`.
- Stated by the help: in print mode the workspace trust dialog is skipped, and settings
  files that fail validation are silently ignored (F-06).

### 3.4 Antigravity configuration names [S-L08]

Names only; no file was opened. Which product reads which file is not established
locally (W1-C, question C4).

- `~/.gemini/`: `antigravity/`, `antigravity-backup/`, `antigravity-ide/`, `config/`,
  `history/`, `tmp/`, `GEMINI.md`, `google_accounts.json`, `oauth_creds.json`,
  `projects.json`, `settings.json`, `state.json`, `trustedFolders.json`.
- `~/.gemini/config/`: `config.json`, `mcp_config.json`, `projects/<uuid>.json` (6) and
  `projects/outside-of-project.json`, `plugins/` (android-cli-plugin,
  chrome-devtools-plugin, firebase, google-antigravity-sdk with a `SKILL.md`,
  modern-web-guidance-plugin with `gemini-extension.json` and `plugin.json`, science
  with `skills/` and `plugin.json`), `sidecars/`, `.migrated`.
- `~/.gemini/antigravity/`: `annotations/*.pbtxt`, `bin/` (`agentapi.bat`,
  `webm_encoder.exe`), `brain/<uuid>/`, `builtin/skills/`, `code_tracker/`,
  `context_state/`, `conversations/`, `crashes/`, `html_artifacts/`, `implicit/*.pb`,
  `knowledge/` (only `knowledge.lock`), `mcp/ado/`, `playground/`,
  `plugin_data/<plugin>/`, `agyhub_summaries_proto.pb`, `antigravity_state.pbtxt`,
  `browserAllowlist.txt`, `conversation_summaries.db`, `installation_id`,
  `user_settings.pb`.
- `~/.gemini/antigravity-ide/` (IDE state, out of scope): `bin/`, `builtin/`,
  `context_state/`, `implicit/`, `knowledge/`, `mcp/`, `browserAllowlist.txt`,
  `installation_id`, `mcp_config.json`, `user_settings.pb`.
- `%APPDATA%\Antigravity\`: VS Code-style user data (`User\settings.json`,
  `globalStorage\`, `workspaceStorage\`, `History\`, `snippets\`; logs such as
  `agent-window-console.log`, `artifacts.log`, `cloudcode.log`, `ls-main.log`,
  `terminal.log`) and `bin\agy-node.cmd`.
- `~/.antigravity/`: `extensions\` (VS Code extensions) and `argv.json`.
- `%LOCALAPPDATA%\Antigravity\bin\rg_embedded-*.exe`;
  `%LOCALAPPDATA%\Programs\Antigravity\resources\bin\` (`language_server.exe`,
  `webm_encoder.exe`).
- `%APPDATA%\npm\`: `gemini`, `gemini.cmd`, `gemini.ps1` (the Gemini CLI is installed).

### 3.5 Bundled documentation of desktop engine 2.1.286 [S-L09, S-L10]

Vendor text shipped with the running engine and read through the Skill tool (R4.c). It
describes the installed version exactly. Under R1.1 every mechanism below is DOCUMENTED
until observed.

**Workflow tool, the "ultracode" route** [S-L09]

- A workflow is a deterministic JavaScript script built from `agent()`, `parallel()` (a
  barrier), `pipeline()` (no barrier), `phase()`, `log()` and a nested `workflow()` (one
  level only). A run resumes through `resumeFromRunId`, replaying a cached journal.
- `agent()` accepts `model`, `effort`, `isolation: 'worktree'`, `schema` and
  `agentType`. `agentType` selects a custom subagent from the same registry as the Agent
  tool, so a workflow can dispatch the repository's registered agents with a model per
  call. `schema` forces a StructuredOutput call that is validated at the tool-call layer
  and retried on mismatch.
- Caps: at most min(16, CPUs - 2) concurrent agents per workflow, at most 1000 agents per
  workflow, at most 4096 items per `parallel()` or `pipeline()` call. A "+Nk" token
  target is a hard ceiling: once it is spent, further `agent()` calls throw.
- No primitive pauses a workflow for a human decision. Approval happens between workflow
  runs, in the main thread.
- Workflow subagents receive the same CLAUDE.md files as the main thread, except built-in
  types such as Explore and Plan.
- Settings: `enableWorkflows`, `disableWorkflows`, `workflowKeywordTriggerEnabled` (the
  "ultracode" keyword), `ultracode` (session-scoped), `workflowSizeGuideline` (advisory
  only; default "medium", under 10 agents).

**Settings schema** [S-L10]

- Precedence: user < project < local < flag (`--settings`) < policy (managed). Some keys
  are honoured only from managed settings, for example `requiredMinimumVersion`,
  `requiredMaximumVersion`, `allowManagedHooksOnly`, `allowManagedPermissionRulesOnly`
  and `deniedModels`.
- `permissions`: `allow`, `ask` and `deny`; `defaultMode` is one of acceptEdits, auto,
  bypassPermissions, default, dontAsk or plan, with "manual" accepted as an alias of
  "default"; also `disableBypassPermissionsMode`, `disableAutoMode`,
  `blockReadsOutsideWorkingDirectories` and `additionalDirectories`.
- Path rules: `Edit(path)` rules match every file-writing tool and `Read(path)` rules
  match reads; `Write(path)`, `NotebookEdit(path)` and `Glob(path)` rules are not matched
  by file permission checks.
- A broken settings file silently disables every setting in that file, which extends F-06
  beyond print mode.
- Hooks: 33 events, among them PreToolUse, PermissionRequest, PermissionDenied,
  SubagentStart, SubagentStop, TaskCreated, TaskCompleted, WorktreeCreate, ConfigChange,
  InstructionsLoaded and Stop. Hook types: command (with an exec form), prompt, agent,
  http and mcp_tool. A PreToolUse hook can return `permissionDecision` allow, deny or
  ask, and can rewrite the tool input.
- `worktree.baseRef`: "fresh" (default; branches from origin/<default-branch>) or "head"
  (local HEAD). It applies to `--worktree`, EnterWorktree and agent isolation.
  `worktree.bgIsolation: "worktree"` (default) blocks Edit and Write in the main checkout
  for background sessions until EnterWorktree is called.
- `sandbox` (for Bash) is off by default. On native Windows the sandboxed process runs as
  a separate user. `failIfUnavailable` makes a missing sandbox fatal; network and
  filesystem allow and deny lists apply.
- `autoMode` classifier rules: allow, soft_deny, hard_deny ("security boundaries that
  user intent does NOT clear"), environment and classifyAllShell.
  `useAutoModeDuringPlan` defaults to true.
- `askUserQuestionTimeout`: default never. When set to 60s, 5m or 10m, a pending question
  auto-continues with the answers selected so far.
- `teammateMode` includes "in-process", so agent teams can run without tmux.
- Version and model controls: `autoUpdatesChannel` (latest, stable, rc),
  `minimumVersion`, `requiredMinimumVersion` and `requiredMaximumVersion` (managed only),
  `availableModels` and `deniedModels`.
- `agent`: an agent, built-in or custom, for the main thread, applying its system
  prompt, tool restrictions and model.

**Effect on the hypotheses** (W2 confirms against T1):

- H-CC-09 holds only under the default `worktree.baseRef: fresh`.
- The tmux requirement of H-CC-10 is contradicted locally by `teammateMode: in-process`.
- The Phase 1 observation that Ultracode ignores the catalog described behaviour. The
  mechanism to dispatch catalog agents exists (`agentType`), so a script that names its
  agents does not depend on that behaviour.

### 3.6 Published timelines (W1, corrected by W2)

**Claude Code, 2.1.274 to 2.1.289.** T1 rows come from the per-tag release pages, which
W2 read one by one, because the changelog and release-list pages misattributed entries
between tags. Three W1 rows (2.1.282, 2.1.283, 2.1.286) came from T3 trackers and were
wrong.

| Version | Date | Change relevant to limits | Source |
|---|---|---|---|
| 2.1.274 | 2026-09-16 | - | S-203 (T3; UNV) |
| 2.1.275 | 2026-09-17 | - | S-203 (T3; UNV) |
| 2.1.276 | 2026-09-18 | Proxy and gateway fixes; skills and plugin sync | S-203, S-204 (T3; UNV) |
| 2.1.277 | 2026-09-18 | AGENTS.md support added, for a project with no CLAUDE.md | S-516, S-601 (T1) |
| 2.1.278 | - | Version of the CLI on PATH | S-L03 |
| 2.1.279 | - | Reported as never published | S-205 (T4; UNV) |
| 2.1.280 | 2026-09-22 | Opus 5.5 becomes the default Opus model and the default model on Pro and Team Standard (Sonnet before); auto mode stops a turn after ten consecutive non-answers | S-517, S-601 (T1) |
| 2.1.281 | 2026-09-23 | Attribution control; AGENTS.md extended | S-201 (T3 only; UNV) |
| 2.1.282 | 2026-09-24 | The server-side auto mode classifier is used by default (direct API, telemetry off) | S-601 (T1) |
| 2.1.283 | 2026-09-25 | `availableModelsMatch` managed setting; sessions on third-party providers or with telemetry off start in auto mode when no permission mode is configured | S-518, S-601 (T1) |
| 2.1.284 | 2026-09-28 | Interactive terminal and VS Code sessions start in auto mode when no permission mode is configured; Sonnet 5.5 becomes the default Sonnet model | S-213, S-519 (T1) |
| 2.1.285 | 2026-09-29 | A fork runs under its parent's permission mode (plan, dontAsk); print mode and the Python SDK on third-party providers start in auto too | S-601 (T1) |
| 2.1.286 | 2026-09-30 | A failing call sends at most 14 requests; `--bare` stops background commands | S-601 (T1) |
| 2.1.287 | 2026-10-01 | Hooks can make shell writes to files prompt instead of run; 1M context by default on Bedrock, Vertex and Foundry | S-601 (T1) |
| 2.1.288 | 2026-10-02 | An agent spawned by name runs with its own prompt and tools; a hook whose matcher fails now blocks the call; the background command time limit applies only to unattended sessions; nested CLAUDE.md files load on Write and Edit | S-520, S-601 (T1) |
| 2.1.289 | 2026-10-03 | Phase 1 reference. Read deny rules now apply to @-mentioned files; Bash deny or ask rules are no longer skipped under sandbox auto-allow | S-101, S-212, S-601 (T1) |
| 2.1.290 | 2026-10-05 | Hook-rewritten tool input no longer skips permission rules and safety checks; deny and ask rules catch names set by a variable prefix; more Read-deny and outside-directory gaps closed; plan mode restored on terminal resume; plugin (mod) function hooks tool.check, agent.spawn and turn.step | S-013 (T1) |
| 2.1.291 | 2026-10-06 | Fixes a regression since 2.1.288 that lost the last messages on quit | S-014 (T1) |
| 2.1.292 | 2026-10-06 | Latest published. A subagent with permissionMode auto no longer enters auto when settings disable it; UNC reads now prompt under hook approvals and auto mode; rm -rf of home or a drive through 8.3 names is a critical path; a plugin hook allow no longer skips question and plan-approval dialogs; print mode and the SDK wait for background commands | S-015 (T1) |

**Antigravity, agent app 2.0 to 2.19.1 and CLI agy to 1.2.14** [S-902 unless noted;
dates from W2]. Rows marked "W1 reading" were not re-confirmed in W2. W2 refuted two W1
entries (an improved sandbox in 2.10.0, conversation-only undo in 2.15.0) and corrected a
third: hooks exist since 2.0, and 2.5.0 fixed custom hooks that were skipped at the end
of a turn (both W4 audits).

| Version | Date | Change relevant to limits |
|---|---|---|
| 2.0 | 2026-05-19 | Launch: subagents, parallel agents, custom agents, scheduled tasks, hooks, review-driven development, native worktrees (S-406, S-714) |
| 2.1.4 | 2026-06-11 | Nested subagents shown in the overview pane (S-703, S-801) |
| 2.2.1 | 2026-06-25 | Guide skill; audio previews (S-405, T3 only; UNV) |
| 2.3.0 | 2026-07-13 | Archiving stops background tasks |
| 2.3.1 | 2026-07-16 | The app and agy share preferences and permissions (fix) (S-703) |
| 2.4.3 | 2026-07-28 | Approval rules refined; MCP server connection timeout (W1 reading) |
| 2.5.0 | 2026-07-31 | Per-model reasoning effort (low, medium, high); admin policies for browser and MCP allowlists and permission thresholds (Gemini Enterprise); approved permissions remembered for the rest of the conversation; custom hooks now run at the end of a turn instead of being skipped |
| 2.6.0 | 2026-08-07 | A Stop hook that keeps blocking is cut off after repeated blocks |
| 2.7.1 | 2026-08-11 | - |
| 2.8.0 | 2026-08-12 | Terminal layouts and sidebar state persisted (W1 reading) |
| 2.8.1 | 2026-08-13 | - |
| 2.9.1 | 2026-08-20 | Custom agents inherit skills, rules and subagents (`inheritCustomizations`); comments on artifacts reach the model; push notification when agents need input |
| 2.10.0 | 2026-08-24 | Embedded terminal in the sidebar; Git in the Review pane per W2 (W1 placed it in 2.14.0) |
| 2.11.0 | 2026-08-26 | `rules` field in agent frontmatter (S-703); `@` messaging of subagents (W1 reading) |
| 2.12.0 | 2026-09-02 | A failing hook is reported and the turn continues |
| 2.12.2 | 2026-09-03 | Enterprise access to Gemini 3.8 Flash through ADC (W1 reading) |
| 2.13.0 | 2026-09-09 | Virtualized artifact viewer (W1 reading) |
| 2.14.0 | 2026-09-15 | Files over 100 KB fall back to plain text (W1 reading) |
| 2.15.0 | 2026-09-18 | Custom agents can switch off default prompt sections and tools |
| 2.15.1 | 2026-09-19 | File and network sandboxing on Windows supported (preview and opt-in per S-805) |
| 2.16.0 | 2026-09-22 | WSL section in Application Settings; subagent live status cards |
| 2.17.0 | 2026-09-22 | Rules get their own 20,000-token budget; `hooks` in agent frontmatter; Plan Review Policy (renamed) and `/plan`; stale files on rewind fixed |
| 2.18.1 | 2026-09-28 | Edits to .git, .env and .vscode prompt; plugins in the Customizations tab; command highlighting in permission prompts |
| 2.19.1 | 2026-09-30 | Message a subagent from the message box; Confirm Undo can revert the conversation only; custom agents respect global and project rules (S-051) |
| agy 1.2.9 | 2026-09-23 | Headless (`-p`) runs no longer leave daemon processes; `@` messaging of subagents |
| agy 1.2.10 | 2026-09-24 | The agent asks to bypass the terminal sandbox less often |
| agy 1.2.11 | 2026-09-25 | `--effort`; agy sees the agents of workspaces created in the app |
| agy 1.2.14 | 2026-09-30 | Latest agy; malformed `--json-schema` inputs fail at startup instead of silently becoming a string schema |

---

## 4. Source register

Each dispatch numbers its sources in its own range, so ids stay unique and stable
across waves: W1-A `S-101..`, W1-B `S-201..`, W1-C `S-301..`, W1-D `S-401..`; W2 uses
`S-501..` to `S-999`; the W4 correction pass uses `S-001..` for pages it read in the
full texts saved during W2. Local sources (tier L) are in section 2.

Only vendor-owned pages count as T1 or T2. The planner corrected five tiers reported by
W1: S-201 (T1 to T3), S-305 (T2 to T3), S-309 and S-310 (T2 to T4), S-402 (T1 to T4).
Undated documentation pages show "-" and apply to the version current on the access
date.

| id | URL | Publisher | Applies to version | Published or updated | Accessed | Tier | Used for |
|---|---|---|---|---|---|---|---|
| S-001 | https://code.claude.com/docs/en/desktop.md | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Desktop app: shared settings files, permission mode per folder (full text saved in W2; the planner verified the statements) |
| S-002 | https://code.claude.com/docs/en/managed-settings.md | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Managed settings delivery: a `managed-settings.json` file, an MDM profile or a Windows HKLM value, re-checked every 30 minutes (full text saved in W2; read by the planner in W4) |
| S-003 | https://github.com/anthropics/claude-code/releases?page=2 | Anthropic | release list | - | 2026-10-04 | T1 (a paginated list page: attributions between tags were unreliable before, 3.6) | Attributed `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS` to v2.1.271; the per-tag page S-004 places it in 2.1.269 (E-3 resolved) |
| S-004 | https://github.com/anthropics/claude-code/releases/tag/v2.1.269 | Anthropic | 2.1.269 | 2026-09-11 | 2026-10-04 | T1 | `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS` (1 to 256) added, and a fix for `tee` targets (read by the W4-R1 audit; the planner read the saved result) |
| S-011 | https://code.claude.com/docs/en/changelog | Anthropic | 2.1.292 (live) | 2026-10-06 | 2026-10-06 | T1 | Versions after 2.1.289 (Phase 2 W1-A) |
| S-012 | https://github.com/anthropics/claude-code/releases/latest | Anthropic | 2.1.292 | 2026-10-06 | 2026-10-06 | T1 | Latest published version (Phase 2 W1-A) |
| S-013 | https://github.com/anthropics/claude-code/releases/tag/v2.1.290 | Anthropic | 2.1.290 | 2026-10-05 | 2026-10-06 | T1 | Release notes 2.1.290 (Phase 2 W1-A) |
| S-014 | https://github.com/anthropics/claude-code/releases/tag/v2.1.291 | Anthropic | 2.1.291 | 2026-10-06 | 2026-10-06 | T1 | Release notes 2.1.291 (Phase 2 W1-A) |
| S-015 | https://github.com/anthropics/claude-code/releases/tag/v2.1.292 | Anthropic | 2.1.292 | 2026-10-06 | 2026-10-06 | T1 | Release notes 2.1.292 (Phase 2 W1-A) |
| S-016 | https://code.claude.com/docs/en/hooks | Anthropic | 2.1.292 (live, R2.1) | - | 2026-10-06 | T1 | TaskCompleted and exit 2 (Phase 2 W1-A; same page as S-108, S-609) |
| S-017 | https://code.claude.com/docs/en/workflows | Anthropic | 2.1.292 (live, R2.1) | - | 2026-10-06 | T1 | Workflow bounds and the advisory warning (Phase 2 W1-A; same page as S-116, S-505) |
| S-018 | https://code.claude.com/docs/en/sub-agents | Anthropic | 2.1.292 (live, R2.1) | - | 2026-10-06 | T1 | Subagent fields (Phase 2 W1-A; same page as S-110, S-501) |
| S-019 | https://code.claude.com/docs/en/permission-modes | Anthropic | 2.1.292 (live, R2.1) | - | 2026-10-06 | T1 | Modes, --restricted (Phase 2 W1-A; same page as S-514, S-617) |
| S-020 | https://code.claude.com/docs/en/sandboxing | Anthropic | 2.1.292 (live, R2.1) | - | 2026-10-06 | T1 | Native Windows unsandboxed (Phase 2 W1-A; same page as S-611) |
| S-021 | https://code.claude.com/docs/en/headless | Anthropic | 2.1.292 (live, R2.1) | - | 2026-10-06 | T1 | dontAsk scope, background wait (Phase 2 W1-A; same page as S-603) |
| S-051 | https://antigravity.google/docs/changelog | Google | app 2.19.1; agy 1.2.14 | 2026-09-30 | 2026-10-06 | T1 | No release after the references (Phase 2 W1-B; same page as S-401) |
| S-052 | https://antigravity.google/download/ | Google | app 2.19.1; agy 1.2.14 | - | 2026-10-06 | T1 | Download versions (Phase 2 W1-B) |
| S-053 | https://antigravity.google/docs/permissions | Google | 2.19.1; agy 1.2.14 (live) | - | 2026-10-06 | T1 | File rules and sandbox mounts (Phase 2 W1-B; same page as S-802) |
| S-054 | https://antigravity.google/docs/sandbox | Google | 2.19.1; agy 1.2.14 (live) | - | 2026-10-06 | T1 | Mounts, unsandboxed by surface (Phase 2 W1-B; same page as S-805) |
| S-055 | https://antigravity.google/docs/agent-settings | Google | 2.19.1 (live) | - | 2026-10-06 | T1 | Where the preset is set (Phase 2 W1-B; same page as S-803) |
| S-056 | https://antigravity.google/docs/cli/modes | Google | agy 1.2.14 (live) | - | 2026-10-06 | T1 | agy plan mode (Phase 2 W1-B; same page as S-809) |
| S-057 | https://antigravity.google/docs/cli/headless | Google | agy 1.2.14 (live) | - | 2026-10-06 | T1 | --json-schema inputs (Phase 2 W1-B; same page as S-901) |
| S-058 | https://antigravity.google/docs/settings?app=cli | Google | agy 1.2.14 (live) | - | 2026-10-06 | T1 | artifactReviewPolicy (Phase 2 W1-B; same page as S-804) |
| S-059 | https://antigravity.google/docs/artifact-review | Google | 2.19.1 (live) | - | 2026-10-06 | T1 | App review policy (Phase 2 W1-B; same page as S-808) |
| S-060 | https://antigravity.google/docs/plan | Google | 2.19.1; agy 1.2.14 (live) | - | 2026-10-06 | T1 | Plan approval (Phase 2 W1-B; same page as S-807) |
| S-071 | https://code.claude.com/docs/en/plugins/mods/reference | Anthropic | 2.1.290 (the page states "as of v2.1.290") | - | 2026-10-06 | T1 | Mod events, hook shape, mods API methods, limits, managed settings for mods (read in full) |
| S-072 | https://code.claude.com/docs/en/plugins/mods/events | Anthropic | 2.1.292 (live, R2.1) | - | 2026-10-06 | T1 | `tool.call`, `tool.check`, `turn.step` semantics, order, failure behaviour (read in full) |
| S-073 | https://code.claude.com/docs/en/settings-reference | Anthropic | 2.1.292 (live, R2.1) | - | 2026-10-06 | T1 (summary of a table excerpt; same page as S-503 and S-610) | Managed-scope keys, sandbox key names and scopes |
| S-074 | https://code.claude.com/docs/en/sandboxing | Anthropic | 2.1.292 (live, R2.1) | - | 2026-10-06 | T1 (read in full; same page as S-020 and S-611) | Sandbox defaults, WSL2 setup, strict mode, managed enforcement, merging with permission rules |
| S-075 | https://code.claude.com/docs/en/plugins/mods/admin | Anthropic | 2.1.292 (live, R2.1) | - | 2026-10-06 | T1 (read in full) | The built-in guard, organization mods, `allowManagedHooksOnly`, `disableSideloadFlags`, `disableAllHooks` |
| S-091 | https://antigravity.google/docs/hooks | Google | 2.19.1 (live, R2.1) | - | 2026-10-06 | T1 | hook locations, event inputs and outputs, matchers, what the page leaves out (same page as S-707, S-806) |
| S-092 | https://antigravity.google/docs/permissions | Google | 2.19.1; agy 1.2.14 (live, R2.1) | - | 2026-10-06 | T1 | rule syntax and targets, rule storage, Windows statements (same page as S-802, S-053) |
| S-093 | https://antigravity.google/docs/sandbox | Google | 2.19.1; agy 1.2.14 (live, R2.1) | - | 2026-10-06 | T1 | the Windows sandbox toggle, `--sandbox`, restrictions, mounts, `unsandboxed` (same page as S-805, S-054) |
| S-094 | https://antigravity.google/docs/cli/headless | Google | agy 1.2.14 (live, R2.1) | - | 2026-10-06 | T1 | headless flags, soft-deny, what the page leaves out (same page as S-901, S-057) |
| S-095 | https://antigravity.google/docs/settings?app=cli | Google | agy 1.2.14 (live, R2.1) | - | 2026-10-06 | T1 | agy settings keys, defaults, user-level file (same page as S-804, S-304, S-058, S-910) |
| S-096 | https://antigravity.google/docs/agent-settings | Google | 2.19.1 (live, R2.1) | - | 2026-10-06 | T1 | app presets by operating system, Windows presets, what the page leaves out (same page as S-803, S-055) |
| S-101 | https://code.claude.com/docs/en/changelog | Anthropic | 2.1.289 | - | 2026-10-04 | T1 | Latest version |
| S-102 | https://code.claude.com/docs/en/settings | Anthropic | current | - | 2026-10-04 | T1 | Settings scopes and precedence |
| S-103 | https://code.claude.com/docs/en/memory | Anthropic | current | - | 2026-10-04 | T1 | CLAUDE.md, auto memory, AGENTS.md |
| S-104 | https://code.claude.com/docs/en/permissions | Anthropic | current | - | 2026-10-04 | T1 | Permission rules; Bash matching, redirections, read-only commands (full text saved in W2, read by the planner in W4) |
| S-105 | https://code.claude.com/docs/en/permission-modes | Anthropic | current (the page cites 2.1.136 and later) | - | 2026-10-04 | T1 | Permission modes |
| S-106 | https://code.claude.com/docs/en/cli-reference | Anthropic | current | - | 2026-10-04 | T1 | CLI flags |
| S-107 | https://code.claude.com/docs/en/hooks-guide | Anthropic | current | - | 2026-10-04 | T1 | Hooks guide; PermissionDenied `retry` and the PreToolUse decision order (full text saved in W2, read by the planner in W4) |
| S-108 | https://code.claude.com/docs/en/hooks | Anthropic | current | - | 2026-10-04 | T1 | Hooks reference |
| S-109 | https://code.claude.com/docs/en/agent-sdk/overview | Anthropic | current | - | 2026-10-04 | T1 | Agent SDK |
| S-110 | https://code.claude.com/docs/en/sub-agents | Anthropic | current | - | 2026-10-04 | T1 | Subagents; 20 concurrent by default |
| S-111 | https://code.claude.com/docs/en/setup | Anthropic | current | - | 2026-10-04 | T1 | Installation channels and auto-update |
| S-112 | https://code.claude.com/docs/en/mcp | Anthropic | current | - | 2026-10-04 | T1 | MCP |
| S-113 | https://code.claude.com/docs/en/skills | Anthropic | current | - | 2026-10-04 | T1 | Skill frontmatter |
| S-114 | https://code.claude.com/docs/en/worktrees | Anthropic | current | - | 2026-10-04 | T1 | Worktrees |
| S-115 | https://code.claude.com/docs/en/desktop-quickstart | Anthropic | current | - | 2026-10-04 | T1 | Desktop Code tab plans |
| S-116 | https://code.claude.com/docs/en/workflows | Anthropic | 2.1.202 and later | - | 2026-10-04 | T1 | Dynamic workflows |
| S-201 | https://www.claudelog.com/claude-code-changelog/ | claudelog.com | 2.1.281 to 2.1.285 | 2026-09-25 to 2026-09-29 | 2026-10-04 | T3 | Timeline |
| S-202 | https://cc.bruniaux.com/releases/ | bruniaux.com | 2.1.287 | 2026-10-01 | 2026-10-04 | T3 | Timeline |
| S-203 | https://www.havoptic.com/tools/claude-code | havoptic.com | 2.1.274 to 2.1.289 | 2026-09-30 to 2026-10-03 | 2026-10-04 | T3 | Timeline |
| S-204 | https://dev.classmethod.jp/en/articles/20260918-cc-updates-v2-1-276/ | classmethod.jp | 2.1.275 to 2.1.276 | 2026-09-18 | 2026-10-04 | T3 | Timeline |
| S-205 | https://www.aifreeapi.com/en/posts/claude-code-changelog | AI Free API | all | 2026-09-23 | 2026-10-04 | T4 | Timeline (2.1.277, 2.1.279) |
| S-206 | https://techdevnotes.com/releases/claude-code | Tech Dev Notes | all | ongoing | 2026-10-04 | T3 | `--agents` (existence is local: S-L07) |
| S-207 | https://claudelog.com/faqs/what-is-auto-mode-in-claude-code/ | claudelog.com | all | 2026-09 | 2026-10-04 | T4 | Permission modes |
| S-208 | https://www.havoptic.com/r/claude-code-2.1.284 | havoptic.com | 2.1.284 | 2026-09-28 | 2026-10-04 | T3 | Timeline |
| S-209 | https://www.havoptic.com/r/claude-code-2.1.283 | havoptic.com | 2.1.283 | 2026-09-25 | 2026-10-04 | T3 | Timeline |
| S-210 | https://www.havoptic.com/r/claude-code-2.1.282 | havoptic.com | 2.1.282 | 2026-09-24 | 2026-10-04 | T3 | Timeline |
| S-211 | https://www.havoptic.com/r/claude-code-2.1.285 | havoptic.com | 2.1.285 | 2026-09-29 | 2026-10-04 | T3 | Timeline |
| S-212 | https://github.com/anthropics/claude-code/releases | Anthropic | 2.1.289 | 2026-10-03 | 2026-10-04 | T1 (URL not verified) | Latest version (URL as the researcher described it; S-101 carries the claim) |
| S-213 | https://github.com/anthropics/claude-code/releases/tag/v2.1.284 | Anthropic | 2.1.284 | 2026-09-28 | 2026-10-04 | T1 (URL not verified) | Auto mode default (URL as the researcher described it; S-519 is the verified id of the same tag) |
| S-301 | https://www.gradually.ai/en/changelogs/antigravity/ | gradually.ai | up to 2.17.0 | 2026-09-22 | 2026-10-04 | T3 | Discarded for the latest version; S-401 governs |
| S-302 | https://codelabs.developers.google.com/getting-started-google-antigravity | Google | 2.0 and later | 2026-05 | 2026-10-04 | T1 | The app and the IDE are distinct products |
| S-303 | https://antigravity.google/docs/cli/overview | Google | current | - | 2026-10-04 | T1 | CLI; documentation index |
| S-304 | https://antigravity.google/docs/settings?app=cli | Google | current | - | 2026-10-04 | T1 | Settings (CLI view): files, policies, AGENTS.md |
| S-305 | https://medium.com/google-cloud/configuring-mcp-servers-and-skills-for-antigravity-cli-and-ide-a938c7eebb78 | Medium, Google Cloud publication | 2026 | 2026 | 2026-10-04 | T3 | Shared MCP and skills paths (author's staff status not verified) |
| S-306 | https://antigravity.google/docs/subagents | Google | current | - | 2026-10-04 | T1 | Custom subagent files and discovery (same page as S-404) |
| S-307 | https://antigravity.google/docs/cli/commands/agents | Google | current | - | 2026-10-04 | T1 | CLI agent commands |
| S-308 | https://antigravity.google/docs/models | Google | current | - | 2026-10-04 | T1 | Models and plan gating |
| S-309 | https://medium.com/@hsinghungwang/migrating-from-gemini-cli-to-antigravity-cli-agy-af324c10c781 | Medium, individual author | 2026 | 2026-06 | 2026-10-04 | T4 | Gemini CLI to `agy` migration |
| S-310 | https://www.kucoin.com/news/flash/google-to-deprecate-old-gemini-cli-by-june-18-2026-pushes-antigravity-cli | KuCoin News | 2026-06-18 | 2026-05 | 2026-10-04 | T4 | Gemini CLI sunset |
| S-311 | https://antigravity.google/docs/mcp | Google | current | - | 2026-10-04 | T1 | MCP |
| S-312 | https://antigravity.google/docs/skills | Google | current | - | 2026-10-04 | T1 | Skills |
| S-313 | https://antigravity.google/docs/cli/plugins | Google | current | - | 2026-10-04 | T1 | Plugins |
| S-314 | https://eesel.ai/blog/gemini-pricing | eesel.ai | 2026 | 2026 | 2026-10-04 | T3 | Plan pricing |
| S-315 | https://ai.google.dev/gemini-api/docs/models/antigravity-preview-09-2026 | Google | preview-09-2026 | - | 2026-10-04 | T1 | Not used for a claim yet |
| S-401 | https://antigravity.google/docs/changelog | Google | 1.2.9 to 2.19.1 | 2026-09-30 | 2026-10-04 | T1 | Latest version; timeline |
| S-402 | https://discuss.ai.google.dev/t/antigravity-2-0-2-changelog/146835 | Google developer forum | 2.0.2 | 2026-05-21 | 2026-10-04 | T4 | Not used for a claim (author not verified) |
| S-403 | https://www.analyticsvidhya.com/blog/2026/05/google-antigravity-2-0/ | Analytics Vidhya | 2.0 | 2026-05-19 | 2026-10-04 | T3 | Session TTL of Managed Agents (an API surface, not the app) |
| S-404 | https://www.antigravity.google/docs/subagents | Google | current | 2026-05-19 | 2026-10-04 | T1 | `invoke_subagent`, `define_subagent`, `send_message`, workspace modes (same page as S-306) |
| S-405 | https://agentpedia.codes/blog/antigravity-2-2-1-agy-cli-guide | Agentpedia | 2.2.1 | 2026-06-26 | 2026-10-04 | T3 | Timeline (2.2.1) |
| S-406 | https://www.antigravity.google/blog/google-io-2026-feature-deep-dive | Google | 2.0 | 2026-05-19 | 2026-10-04 | T1 | 2.0 launch features |
| S-501 | https://code.claude.com/docs/en/sub-agents | Anthropic | 2.1.289 (live, R2.1) | - | 2026-10-04 | T1 | Subagents (summary read) |
| S-502 | https://code.claude.com/docs/en/settings | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Settings precedence (first 2 KB read) |
| S-503 | https://code.claude.com/docs/en/settings-reference | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Managed-only keys (summary read) |
| S-504 | https://code.claude.com/docs/en/agent-teams | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Agent teams |
| S-505 | https://code.claude.com/docs/en/workflows | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Workflows |
| S-506 | https://code.claude.com/docs/en/worktrees | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Worktrees |
| S-507 | https://code.claude.com/docs/en/model-config | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Model configuration (summary read) |
| S-508 | https://code.claude.com/docs/en/cli-reference | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | CLI reference (same page as S-106, S-602) |
| S-509 | https://code.claude.com/docs/en/sessions | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Sessions and resume |
| S-510 | https://code.claude.com/docs/en/checkpointing | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Checkpointing (same page as S-606) |
| S-511 | https://code.claude.com/docs/en/skills | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Skills (summary read; same page as S-113, S-613) |
| S-512 | https://code.claude.com/docs/en/agent-view | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Background sessions (summary read) |
| S-513 | https://code.claude.com/docs/en/agents | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Agents |
| S-514 | https://code.claude.com/docs/en/permission-modes | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Permission modes; protected paths and the actions no mode auto-approves (full text saved; the planner grepped it, and read those sections in W4) |
| S-515 | https://code.claude.com/docs/en/memory | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Memory (full text saved; the planner grepped it) |
| S-516 | https://github.com/anthropics/claude-code/releases/tag/v2.1.277 | Anthropic | 2.1.277 | 2026-09-18 | 2026-10-04 | T1 | AGENTS.md support |
| S-517 | https://github.com/anthropics/claude-code/releases/tag/v2.1.280 | Anthropic | 2.1.280 | 2026-09-22 | 2026-10-04 | T1 | Default model |
| S-518 | https://github.com/anthropics/claude-code/releases/tag/v2.1.283 | Anthropic | 2.1.283 | 2026-09-25 | 2026-10-04 | T1 | `availableModelsMatch`; auto start (third-party, telemetry off) |
| S-519 | https://github.com/anthropics/claude-code/releases/tag/v2.1.284 | Anthropic | 2.1.284 | 2026-09-28 | 2026-10-04 | T1 | Auto start for all; Sonnet 5.5 (same page as S-213) |
| S-520 | https://github.com/anthropics/claude-code/releases/tag/v2.1.288 | Anthropic | 2.1.288 | 2026-10-02 | 2026-10-04 | T1 | Nested CLAUDE.md on Write and Edit |
| S-521 | https://code.claude.com/docs/en/desktop | Anthropic, read through a search tool | 2.1.289 (live) | - | 2026-10-04 | T1 page, search paraphrase only (UNV support) | Worktree toggle, Tasks pane and Agent map (H-CC-11); the desktop statements of the claims moved to S-001 and the managed-settings statements to S-002 |
| S-522 | https://github.com/anthropics/claude-code/issues/4277 and /67812 | Anthropic repository | - | - | 2026-10-04 | T2 | Titles only: requests for no-progress detection |
| S-601 | https://github.com/anthropics/claude-code/releases/tag/v2.1.{277,280,282,283,285,286,287,288,289} | Anthropic | per tag | 2026-09-18 to 2026-10-03 | 2026-10-04 | T1 | Timeline, read tag by tag |
| S-602 | https://code.claude.com/docs/en/cli-reference | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | `--max-turns`, `--max-budget-usd`, `--json-schema` |
| S-603 | https://code.claude.com/docs/en/headless | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Print mode |
| S-604 | https://code.claude.com/docs/en/agent-sdk/permissions | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Permission evaluation order |
| S-605 | https://code.claude.com/docs/en/auto-mode-config | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Auto mode classifier |
| S-606 | https://code.claude.com/docs/en/checkpointing | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Checkpoints |
| S-607 | https://code.claude.com/docs/en/setup | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Install channels (same page as S-111, read differently: F-08) |
| S-608 | https://code.claude.com/docs/en/github-actions | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | CI |
| S-609 | https://code.claude.com/docs/en/hooks | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Hooks (summary read) |
| S-610 | https://code.claude.com/docs/en/settings-reference | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Managed keys (summary read) |
| S-611 | https://code.claude.com/docs/en/sandboxing | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Sandbox (full text saved; the planner grepped the Windows statements) |
| S-612 | https://code.claude.com/docs/en/agent-sdk/typescript | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | SDK result shape (summary read) |
| S-613 | https://code.claude.com/docs/en/skills | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Skills (summary read) |
| S-614 | https://code.claude.com/docs/en/mcp | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | MCP (summary read) |
| S-615 | https://code.claude.com/docs/en/monitoring-usage | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Telemetry (summary read) |
| S-616 | https://code.claude.com/docs/en/memory | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Memory (same page as S-515) |
| S-617 | https://code.claude.com/docs/en/permission-modes | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Permission modes (same page as S-514) |
| S-618 | https://code.claude.com/docs/en/sub-agents | Anthropic | 2.1.289 (live) | - | 2026-10-04 | T1 | Subagents (same page as S-501) |
| S-701 | https://antigravity.google/docs/subagents (cli and app tabs) | Google | 2.19.1 (live, R2.1) | - | 2026-10-04 | T1 | Subagents (same page as S-306, S-404) |
| S-702 | https://antigravity.google/docs/cli/commands/agents | Google | agy 1.2.14 (live) | - | 2026-10-04 | T1 | agy agent commands (same page as S-307) |
| S-703 | https://antigravity.google/docs/changelog | Google | app 2.0.1 to 2.19.1; agy 1.2.9 to 1.2.14 | 2026-09-30 | 2026-10-04 | T1 | Changelog (same page as S-401) |
| S-704 | https://antigravity.google/docs/models | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Models (same page as S-308) |
| S-705 | https://antigravity.google/docs/settings | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Settings |
| S-706 | https://antigravity.google/docs/rules | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Rules |
| S-707 | https://antigravity.google/docs/hooks | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Hooks |
| S-708 | https://antigravity.google/docs/mcp | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | MCP (same page as S-311) |
| S-709 | https://antigravity.google/docs/skills | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Skills (same page as S-312) |
| S-710 | https://antigravity.google/docs/plugins | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Plugins |
| S-711 | https://antigravity.google/docs/features | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | App features |
| S-712 | https://antigravity.google/docs/cli/features | Google | agy 1.2.14 (live) | - | 2026-10-04 | T1 | agy features |
| S-713 | https://antigravity.google/docs/plans | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Plans and quotas |
| S-714 | https://antigravity.google/blog/google-io-2026-feature-deep-dive | Google | 2.0 | 2026-05-19 | 2026-10-04 | T1 | 2.0 launch (same page as S-406) |
| S-715 | https://antigravity.google/docs/cli/overview | Google | agy 1.2.14 (live) | - | 2026-10-04 | T1 | agy overview (same page as S-303) |
| S-801 | https://antigravity.google/docs/changelog | Google | app 2.0.1 to 2.19.1 | 2026-09-30 | 2026-10-04 | T1 | Changelog (same page as S-401) |
| S-802 | https://antigravity.google/docs/permissions | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Permission rules |
| S-803 | https://antigravity.google/docs/agent-settings | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | App presets |
| S-804 | https://antigravity.google/docs/settings?app=cli | Google | agy 1.2.14 (live) | - | 2026-10-04 | T1 | agy settings (same page as S-304) |
| S-805 | https://antigravity.google/docs/sandbox | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Sandbox |
| S-806 | https://antigravity.google/docs/hooks | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Hooks (same page as S-707) |
| S-807 | https://antigravity.google/docs/plan | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Plan |
| S-808 | https://antigravity.google/docs/artifact-review | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Artifact review |
| S-809 | https://antigravity.google/docs/cli/modes | Google | agy 1.2.14 (live) | - | 2026-10-04 | T1 | agy modes |
| S-810 | https://antigravity.google/docs/projects | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Projects |
| S-811 | https://antigravity.google/docs/subagents | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Subagents (same page as S-306) |
| S-812 | https://antigravity.google/blog/google-io-2026-feature-deep-dive | Google | 2.0 | 2026-05-19 | 2026-10-04 | T1 | 2.0 launch (same page as S-406) |
| S-901 | https://antigravity.google/docs/cli/headless | Google | agy 1.2.14 (live) | - | 2026-10-04 | T1 | agy headless |
| S-902 | https://antigravity.google/docs/changelog | Google | app 2.0.1 to 2.19.1; agy 1.2.9 to 1.2.14 | 2026-09-30 | 2026-10-04 | T1 | Dated versions (same page as S-401) |
| S-903 | https://antigravity.google/docs/rules | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Rules (same page as S-706) |
| S-904 | https://antigravity.google/docs/skills | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Skills (same page as S-312) |
| S-905 | https://antigravity.google/docs/mcp | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | MCP (same page as S-311) |
| S-906 | https://antigravity.google/docs/plugins?tab=cli | Google | agy 1.2.14 (live) | - | 2026-10-04 | T1 | Plugins |
| S-907 | https://antigravity.google/docs/subagents/ | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Subagents (same page as S-306) |
| S-908 | https://antigravity.google/docs/sidecars/ | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Sidecars and agentapi |
| S-909 | https://antigravity.google/docs/cli/install/ | Google | agy 1.2.14 (live) | - | 2026-10-04 | T1 | agy install |
| S-910 | https://antigravity.google/docs/settings?app=cli | Google | agy 1.2.14 (live) | - | 2026-10-04 | T1 | agy settings (same page as S-304) |
| S-911 | https://antigravity.google/docs/sdk/overview/ | Google | SDK (live) | - | 2026-10-04 | T1 | Antigravity SDK |
| S-912 | https://antigravity.google/blog/introducing-google-antigravity-sdk/ | Google | SDK | 2026-05-19 | 2026-10-04 | T1 | Antigravity SDK |
| S-913 | https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/ | Google | Gemini CLI, agy | 2026-05-19 | 2026-10-04 | T1 | Gemini CLI transition |
| S-914 | https://github.com/google-gemini/gemini-cli/discussions/28017 | Google, Gemini CLI team | Gemini CLI | 2026-06-18 | 2026-10-04 | T2 | Gemini CLI stops serving individual users |
| S-915 | https://antigravity.google/docs/cli/credits/ | Google | agy 1.2.14 (live) | - | 2026-10-04 | T1 | Credits |
| S-916 | https://antigravity.google/docs/plans/ | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Plans (same page as S-713) |
| S-917 | https://antigravity.google/docs/slash-commands/ | Google | 2.19.1 (live) | - | 2026-10-04 | T1 | Slash commands |

Repeated pages keep every id their researchers gave them, so each claim's citation stays
traceable to the read that produced it. S-111 and S-607 are the same page read in
opposite ways on npm auto-update (F-08).

### 4.1 Search records (W2 NOT DOCUMENTED rows, with their W4 status)

Each specification's "Not documented" items cite these ids. ND means searched and not
found; an item nobody searched is "not researched". The reporter is the W2 dispatch whose
report held the row (W2-1 to W2-5 in dispatch order; W2-2 rows as carried into the W3
brief).

| id | reporter | question | where searched, as reported | result |
|---|---|---|---|---|
| Q-01 | W2-1 | CLAUDE.md load order and @import depth | memory page, 2 KB readable to the researcher | W4: the saved full text (S-515) gives both: broadest scope first, and imports up to four hops (CC-57) |
| Q-02 | W2-1 | managed settings file paths per OS | managed-settings page (2 KB readable); search paraphrase (S-521) | W4: S-002 gives the file and the HKLM delivery; the Windows file path only in S-L10; the managed CLAUDE.md folders per OS in S-515 (CC-06) |
| Q-03 | W2-1 | agent teams in the desktop app; the desktop default mode | desktop.md (unreadable to the researcher); agents.md and https://code.claude.com/docs/en/platforms.md silent | not found |
| Q-04 | W2-1 | Workflow `agentType` at T1 | workflows page (S-505); agent-sdk/typescript (S-612, truncated) | not found |
| Q-05 | W2-1 | an explicit statement that no-progress or oscillation detection is absent (MP4) | the pages read for W2-1 and W2-2; GitHub issues 4277 and 67812 (S-522) | not found; the issues request detection |
| Q-06 | W2-2 | Bash wildcard and compound-command rules | permissions page, saved and not read in W2 | W4: read in the saved full text (S-104): CC-53, CC-54 |
| Q-07 | W2-2 | the hook event count; whether TaskCompleted honours exit 2 | hooks page (S-609): two W2 passes (31 events); W4 audit re-read (33) | count settled at 33 (CC-22); the W4-R1 audit read on S-609 that TaskCompleted honours exit 2, not re-read by the planner |
| Q-08 | W2-2 | ExitPlanMode approval options; AskUserQuestion inside subagents | skills (S-613) and sub-agents (S-618) pages | W4: the approval options are on S-514 (CC-36); AskUserQuestion inside subagents not found |
| Q-09 | W2-2 | the exit code of each result subtype | headless (S-603) and agent-sdk/typescript (S-612) pages | not found |
| Q-10 | W2-2 | /cost, /usage and status-line fields | statusline page, saved in W2 and not read | not researched |
| Q-11 | W2-3 | a per-agent turn or step cap; permissions beyond `commandExecutionPolicy` | S-701 (all tabs), S-703 | not found |
| Q-12 | W2-3 | the syntax of the hooks, rules and inheritCustomizations fields; agent-driven and agent-assisted modes | S-701, S-703, S-705, S-711 | not found; nearest: the Request Review and Turbo presets and the Plan Review Policy (2.17.0) |
| Q-13 | W2-3 | the parameters of invoke_subagent and define_subagent; the names send_message and manage_subagents | a string check of S-701; manage_subagents appears only in a search excerpt (W1 had manage_task) | not found at T1 |
| Q-14 | W2-3 | a parallel-agent cap; worktree base branch, uncommitted files, merge-back; how a parent waits | S-701, S-711, S-713 | not found |
| Q-15 | W2-3 | `projects/<id>.json`, `user_settings.pb`, `User/settings.json` and `sidecars/` as configuration; effect of Gemini CLI or IDE settings on the app | S-705, S-715 | not found |
| Q-16 | W2-3 | the flash and pro tier mapping; per-subagent effort; a GPT-OSS-120b removal note | S-704, three reads (two found no removal note, one did) | not found; the removal note UNV |
| Q-17 | W2-3 | saved workflows | https://antigravity.google/docs/workflows returned 404 | not found |
| Q-18 | W2-4 | the Off and Auto terminal policy values (W1) | settings, agent-settings and permissions pages; a search for "Off Auto Turbo" | not found |
| Q-19 | W2-4 | the presets agent-driven, agent-assisted, review-driven and custom (W1) | the same pages and artifact-review (S-808) | not found |
| Q-20 | W2-4 | a hook allow against a Deny rule or Turbo; non-zero exits and bad JSON; the cap on Stop blocks | hooks page (S-806), three reads | not found |
| Q-21 | W2-4 | which settings an admin can lock; user override | enterprise page (https://antigravity.google/docs/enterprise, path as reported), permissions and settings pages | not found |
| Q-22 | W2-4 | the Windows sandbox technology; the "2.10.0 improved sandbox" entry | sandbox page (S-805), changelog (S-902) | not found; no such entry |
| Q-23 | W2-4 | the Plan Review Policy default; undo limits; a 2.15.0 undo entry | plan page (S-807), changelog, https://antigravity.google/docs/cli/conversations | not found; the plan page says plan approval uses the project's artifact review policy |
| Q-24 | W2-4 | worktree base branch, uncommitted files, merge-back, conversation worktree cleanup | projects (S-810), subagents (S-811), launch blog (S-812) | not found |
| Q-25 | W2-5 | knowledge items, the context window and compaction | /docs/knowledge returned 404; https://antigravity.google/docs/agent/ names Knowledge only; /docs/settings places items in ~/.gemini/antigravity-ide/ (conflicts with the local ~/.gemini/antigravity/knowledge/, UNV); /docs/models gives no sizes; three searches | not found |
| Q-26 | W2-5 | bin/agy-node.cmd; agy --version and its update command; exit codes beyond 0 and 1 | cli/install (S-909), https://antigravity.google/docs/cli/reference/, cli/overview (S-715) | the first two not found; the W4-R2 re-read of S-901 lists the exit codes (AG-41) |
| Q-27 | W2-5 | agentapi outside sidecars | sidecars (S-908), the SDK post (S-912), one search | not found |
| Q-28 | W2-5 | an MCP store; gemini-extension.json; user-defined slash commands; sidecars in agy | mcp (S-905), plugins?tab=cli (S-906), slash-commands (S-917) | not found |

No W2 question covered G-2, INV-SEC-03, SPEC-02 s3, SPEC-03 s2 or SPEC-04 s3, and none
asked for a cross-skill dependency check (P-2); those rows are "not researched".

---

## 5. Hypotheses to re-verify

Every hypothesis is UNVERIFIED until W2 places it against the reference with T1 or L
evidence.

| id | Hypothesis | Origin | Local evidence so far |
|---|---|---|---|
| H-CC-01 | Since 2.1.283, interactive sessions start in auto mode | Memory note from docs read on 2026-10-03 | Consistent, not proof (3.2) |
| H-CC-02 | Subagent nesting reaches 3 layers and needs Agent in `tools`; the default limit is 20 concurrent subagents (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`) | Memory note, 2026-10-03 | - |
| H-CC-03 | The built-in Explore agent inherits the parent model unless a model is passed | Memory note, 2026-10-03 | - |
| H-CC-04 | `--max-turns` does not exist in 2.1.x | Phase 3 live verification (2026-09-19/20), partly run on 2.1.78 (F-02) | Absent from the 2.1.278 help [S-L07] |
| H-CC-05 | `claude --agent X` makes X the main thread with X's own tool list | Memory note, 2026-10-03 | `--agent` present in 2.1.278 [S-L07] |
| H-CC-06 | Root `agents/`, `skills/` and `commands/` are not auto-discovered; `.claude/agents`, `.claude/skills` and `.claude/commands` are | Memory note, 2026-10-03 | - |
| H-CC-07 | A command with `context: fork` runs in a subagent and cannot pause for a human | Memory note, 2026-10-03 | - |
| H-CC-08 | A PreToolUse hook deny wins even under bypassPermissions; hook exit codes other than 2 fail open | Memory note, 2026-10-03 | - |
| H-CC-09 | A subagent with `isolation: worktree` starts from the default branch, without the session's uncommitted files | Memory note; `prompts/architect-orchestrator/v1.0.0.md` | - |
| H-CC-10 | Agent teams need `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` and tmux, and do not run in the desktop app | `fase-2-especificaciones-claude.md` 7.3 | - |
| H-CC-11 | The desktop Code tab has a worktree toggle, a Tasks pane and an Agent map | `fase-2-especificaciones-claude.md` 7.2 | - |
| H-CC-12 | The subagent frontmatter field `maxTurns` exists and the harness enforces it | Al-Tiket engagement 2 (C3 added `maxTurns: 50`) | - |
| H-AG-01 | Antigravity exposes `define_subagent` and `invoke_subagent`; parallelism happens only when one call carries several entries in `Subagents: [...]`; `Workspace: "branch"` creates a git worktree and `"inherit"` shares the parent's directory | `fase-1-analisis-discovery-orquestacion-paralela.md` 1; `fase-2-especificaciones-gemini.md` 5.1-5.2 | - |
| H-AG-02 | Subagents return through `send_message` (reactive wakeup); `manage_task(Action='kill')` cancels a task | `fase-2-especificaciones-gemini.md` 2 | - |
| H-AG-03 | Security modes: `request-review` (default), `proceed-in-sandbox`, `always-proceed`, `strict` | `fase-2-especificaciones-gemini.md` 7.3 | - |
| H-AG-04 | Configuration lives in `~/.gemini/config/` (`config.json`, `mcp_config.json`, `projects/<id>.json`), shared by the app and the IDE | `fase-2-especificaciones-gemini.md` 7.1 | The names exist; the IDE also keeps its own `~/.gemini/antigravity-ide/` [S-L08] |
| H-AG-05 | The IDE is built on VS Code 1.107.0 and talks to `language_server_windows_x64.exe` over a "Jetski" protocol | `fase-2-especificaciones-gemini.md` 7.1 | IDE out of scope; kept only to separate IDE documentation from app documentation |
| H-AG-06 | The app has an HTML auxiliary pane with five tabs, and supports cron schedules and background tasks | `fase-2-especificaciones-gemini.md` 7.1-7.2 | - |
| H-AG-07 | Reasoning controls: a `thinking_level` enum on Gemini 3.x, and `thought_signature` handling | `fase-2-especificaciones-gemini.md` 4 | API-level; relevant only if the harness exposes it |

### 5.1 Status after W1, and new hypotheses

The table above keeps each hypothesis as first stated. Its status after W1, and the new
hypotheses W1 raised, follow; W2 verifies every row against T1.

| id | Status after W1 |
|---|---|
| H-CC-01 | Corrected by T1: the change came in 2.1.284 and names interactive terminal and VS Code sessions with no permission mode configured [S-213]; the desktop default is not stated. Restated as H-CC-01b |
| H-CC-01b | Since 2.1.284, interactive terminal and VS Code sessions start in auto mode when no permission mode is configured; desktop behaviour to be confirmed [S-213] |
| H-CC-02 | The default of 20 concurrent subagents is documented [S-110]; nesting not yet checked |
| H-CC-04 | Still only local: absent from the 2.1.278 help [S-L07]; no source dates its addition or removal |
| H-CC-05 | The `agent` setting applies an agent's system prompt, tool restrictions and model to the main thread [S-L10] |
| H-CC-07 | `context` is a skill frontmatter field [S-113]; a fix that keeps the parent's plan mode and permissions in fork subagents is reported in 2.1.285 (T3, S-211) |
| H-CC-09 | Holds under the default `worktree.baseRef: fresh`; "head" branches from local HEAD [S-L10] |
| H-CC-10 | The tmux requirement is contradicted by `teammateMode: in-process` [S-L10]; the version of the change is unknown |
| H-CC-13 | New: Claude Code reads AGENTS.md [S-103]; added in 2.1.277 per a T4 source [S-205] |
| H-CC-14 | New: the desktop Code tab requires a Pro, Max, Team or Enterprise plan [S-115] |
| H-CC-15 | New: the native installer auto-updates; npm, WinGet, Homebrew and Linux packages do not [S-111] |
| H-AG-01 | Partly supported [S-404]: `invoke_subagent` spawns a concurrent session with the workspace options inherit, branch and share, and `define_subagent` creates transient subagents. The one-call batching requirement is not found |
| H-AG-02 | `send_message` supported; it wakes idle subagents [S-404]. `manage_task` not found as a tool name |
| H-AG-03 | Not found as modes. T1 documents a terminal execution policy (Off, Auto, Turbo) and an artifact review policy (Always Proceed, Agent Decides, Request Review) [S-304]; two of the four names match review-policy values |
| H-AG-04 | `~/.gemini/config/mcp_config.json` is the global MCP file [S-304] |
| H-AG-06 | Scheduled tasks since 2.0 [S-406]; no "auxiliary pane" by that name |
| H-AG-07 | Per-model reasoning effort (low, medium, high) since 2.5.0 [S-401] |
| H-AG-08 | New: custom subagents are Markdown files with YAML frontmatter (`name` and `description` required), discovered in `.agents/agents/<name>.md`, `~/.gemini/config/agents/<name>.md` and `plugins/<plugin>/agents/` [S-306]; further fields not yet listed |
| H-AG-09 | New: the app reads GEMINI.md and AGENTS.md; AGENTS.md is the cross-tool format [S-304] |
| H-AG-10 | New: shared `~/.gemini/config/agents/` and `~/.gemini/skills`; CLI settings in `~/.gemini/antigravity-cli/settings.json` [S-304; T3 S-305]; none of them exists locally [S-L08] |
| H-AG-11 | New: Gemini 3.8, 3.7, 3.6 and 3.5 Flash and 3.1 Pro on every plan; Claude 4.6 and 5.5 only on Pro or Ultra (Claude 4.6 retires on 2026-11-02); GPT-OSS-120b [S-308] |
| H-AG-12 | New: hooks since 2.0, custom hooks since 2.5.0 and a `hooks` entry in agent frontmatter since 2.17.0; rules have their own 20,000-token budget since 2.17.0; Plan Review Policy and `/plan` since 2.17.0 [S-401, S-406] |
| H-AG-13 | New: the Gemini CLI was sunset for individual users on 2026-06-18, and the Antigravity CLI (`agy`) succeeds it. T4 only [S-309, S-310]: UNVERIFIED. Locally both `agy-node.cmd` and the Gemini CLI shim exist [S-L08] |
| H-AG-14 | New: a Windows file and network sandbox for the terminal arrived in 2.16.0. Reported from S-401, but the quote supplied supports only a WSL settings section: UNVERIFIED |

### 5.2 Status after W2

| id | R2 after W2 | Version | Sources | Note |
|---|---|---|---|---|
| H-CC-01b | CUR, staged | 2.1.283 to 2.1.284 | S-617, S-518, S-519 | The docs make auto the built-in start for interactive terminal and VS Code sessions "with v2.1.283 or later", and earlier only on Pro, Max and Team (2.1.228 or later; 2.1.233 on native Windows). The release notes stage it across 2.1.283 (third-party providers, telemetry off) and 2.1.284 (all). The desktop app takes `permissions.defaultMode`, or the mode remembered per folder. Conflict E-1 |
| H-CC-02 | CUR | 2.1.219 and later | S-501 | Three layers by default (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`); Agent needed in `tools`; 20 concurrent by default (any positive number; not enforced with ultracode, 2.1.217 and later) |
| H-CC-03 | CUR | 2.1.289 | S-501, S-519 | Explore uses the main model (Opus when the main model is Fable) |
| H-CC-04 | REFUTED | 2.1.289 | S-602, S-508 | `--max-turns` exists in print mode; `claude --help` does not list every flag |
| H-CC-05 | CUR | 2.1.289 | S-509 | The main thread keeps the agent's tool restrictions and model |
| H-CC-06 | CUR | 2.1.289 | S-501, S-511 | The location tables list only `.claude/`, `~/.claude/` and plugin folders |
| H-CC-07 | CUR for the default fork | 2.1.289 | S-613, S-606 | A forked skill runs in the background by default and cannot prompt; `background: false` runs it in the foreground |
| H-CC-08 | CUR | 2.1.289 (edge 2.1.288) | S-604, S-609, S-601 | A deny holds under bypassPermissions; exit codes other than 2 and timeouts fail open for most events; since 2.1.288 a failed matcher blocks |
| H-CC-09 | CUR | 2.1.289 | S-501, S-506 | From the remote default branch, not the parent's HEAD; `worktree.baseRef: head` overrides |
| H-CC-10 | UNV | 2.1.289 | S-504 | The environment variable is needed; teammates run in-process by default, so tmux is not; desktop availability not confirmed |
| H-CC-11 | UNV | - | S-521 | Seen only in a search paraphrase |
| H-CC-12 | CUR | 2.1.246 and later | S-501 | `maxTurns` stops the agent; documented as blocking |
| H-CC-13 | CUR | 2.1.277 and later | S-516, S-616 | Alone or alongside CLAUDE.md; not yet on Bedrock, Vertex or Foundry |
| H-CC-14 | UNV | 2.1.289 | S-607 | Setup requires a Pro, Max, Team, Enterprise or Console account; the Code tab requirement was not read on the desktop page |
| H-CC-15 | CUR except npm | 2.1.289 | S-607, S-111 | Native installs auto-update; Homebrew, WinGet and Linux packages do not; npm contested (F-08) |
| H-AG-01 | CUR; third clause REFUTED | 2.19.1 | S-701 | Each `invoke_subagent` call is one concurrent session; no single batched call is needed |
| H-AG-02 | CUR for wake and cancel; `send_message` UNV | 2.19.1 | S-701, S-702 | No page read in W2 names `send_message`; W1 had quoted it |
| H-AG-03 | CUR for agy | agy 1.2.14 | S-804, S-809 | The four names are agy `toolPermission` values; the Windows app offers three of them as presets. W1 had not found them |
| H-AG-04 | CUR for `mcp_config.json`; rest UNV | 2.19.1 | S-708, S-703 | `config.json` is read at startup, path unstated; `projects/<id>.json` not mentioned |
| H-AG-06 | CUR | 2.0 | S-711, S-714 | Cron tasks, app only |
| H-AG-07 | CUR | 2.5.0; agy 1.2.11 | S-703, S-902 | Low, medium and high per model |
| H-AG-08 | CUR | 2.19.1 | S-701, S-702 | Also the folder form `<name>/agent.md` |
| H-AG-09 | CUR for the same function; the cross-tool wording UNV | 2.17.0 and later | S-903 | No Google page calls AGENTS.md "the cross-tool format" |
| H-AG-10 | CUR for agents and agy settings; skills path corrected | 2.19.1 | S-701, S-705, S-904 | Skills live in `~/.gemini/config/skills/` and `~/.gemini/antigravity-cli/skills/`, not `~/.gemini/skills` |
| H-AG-11 | CUR, corrected | 2.19.1 | S-704, S-713 | No 3.5 Flash; Claude 5.5 on Pro (non-trial) and Ultra; Claude 4.6 on Free/Plus and Pro until 2026-11-02 |
| H-AG-12 | CUR for 2.0, 2.6.0, 2.12.0 and 2.17.0; custom hooks in 2.5.0 corrected | - | S-806, S-801, S-902 | Hooks exist since 2.0; the 2.5.0 entry concerns custom hooks at the end of a turn (a fix: custom hooks now run at the end of a turn instead of being skipped) |
| H-AG-13 | CUR | 2026-06-18 | S-913, S-914 | Individual users, AI Pro included |
| H-AG-14 | CUR, corrected | 2.15.1 | S-902, S-805 | A preview, opt-in |

---

## 6. Findings (W0 to W4)

- **F-01** A second Google product, Antigravity IDE 2.5.5, is installed and running. It
  is out of scope by the owner's decision at GATE 1. Its state lives in
  `~/.gemini/antigravity-ide/` [S-L05, S-L08].
- **F-02** 25 BSP worker sessions ran on the stale native CLI 2.1.78 on 2026-09-20,
  04:56 to 09:13 UTC, in `.claude/worktrees/*`; the 66 later ones ran on 2.1.278. CLI
  facts recorded from that verification are UNVERIFIED for the reference until W2 checks
  them [S-L02, S-L03].
- **F-03** The JSONL `entrypoint` field is inherited by child processes: headless
  workers spawned from a desktop session report `claude-desktop`. Only the `version`
  field identifies the engine [S-L02].
- **F-04** `~/.gemini` is shared by Antigravity (`antigravity/`), Antigravity IDE
  (`antigravity-ide/`) and, by its file names, the Gemini CLI, whose npm shim is
  installed (root `settings.json`, `trustedFolders.json`, `GEMINI.md`,
  `oauth_creds.json`, `history/`, `tmp/`). Whether Gemini CLI enters the scope is a
  question for the owner at the W1 checkpoint; the scope is not widened until then
  [S-L08]. The owner put the Gemini CLI out of scope (D-05); `~/.gemini/GEMINI.md` is both
  Antigravity's global rules file (AG-05) and, by name, a Gemini CLI file.
- **F-05** `scripts/agent_compiler.py --target antigravity` already emits
  `.gemini/compiled_subagents.json` (123 KB) from the unverified premise H-AG-01. If the
  premise fails, that artifact governs nothing.
- **F-06** In print mode, CLI 2.1.278 silently ignores settings files that fail
  validation, so a broken policy file fails open in headless runs [S-L07]. The bundled
  documentation of 2.1.286 says the same of any broken settings file [S-L10].
- **F-07** The Claude Code reference moves to 2.1.289, published on 2026-10-03
  [S-101, S-212]. Both local surfaces are behind it: the desktop engine by 3 version
  numbers, the CLI on PATH by 11.
- **F-08** (revised after W2) The CLI on PATH came through npm and stayed at 2.1.278 from
  2026-09-19 to 2026-10-04 while 11 version numbers shipped [S-L02, S-L03]. The cause is
  contested: W1 read the setup page as saying npm installs do not auto-update [S-111],
  and W2 read the same page as saying npm has an auto-updater [S-607]. Either way the
  headless surface drifted, and D-07 checks the version at session start.
- **F-09** (revised after W2) Both harnesses register custom agents as Markdown files with
  YAML frontmatter: Claude Code in `.claude/agents/`, found from the working directory up
  to the repository root [S-501]; Antigravity in `.agents/agents/` or
  `~/.gemini/config/agents/` [S-701]. Both read AGENTS.md: Claude Code on its own or
  alongside CLAUDE.md since 2.1.277 [S-516, S-616], Antigravity as an equivalent of
  GEMINI.md [S-903]. File-based registration on both sides makes a compile path from one
  source plausible (plan-proposal AH-2), and it replaces the premise behind
  `.gemini/compiled_subagents.json` (F-05).
- **F-10** The Claude Code Workflow tool can dispatch registered agents by `agentType`,
  with a model per call [S-L09]. The Phase 1 premise that Ultracode cannot use the
  catalog no longer describes the mechanism.
- **F-11** The Gemini CLI shares `~/.gemini` with Antigravity and is reported as
  superseded by the Antigravity CLI (`agy`) since 2026-06-18, but only T4 sources say so
  [S-309, S-310]. Its scope (EQ-10) goes to the owner at the W1 checkpoint.
- **F-12** Quality of the W1 reports (haiku): three of four gave T1 or T2 to
  third-party pages, two omitted their source tables, and one contradicted the local
  `--help`. Three continuations of the same agents recovered the missing tables, and the
  planner corrected the tiers (section 4). The W2 briefs list the vendor domains that may
  count as T1 or T2.
- **F-13** Agents below the session's starting directory are not registered. Claude Code
  discovers `.claude/agents` from the working directory up to the repository root, so
  agents kept in `ecosystems/_local/al-tiket/` do not load when a session starts at the
  hub root [S-501]. This is the mechanism behind Al-Tiket EF-05.
- **F-14** Version 2.1.289 fixed two deny-rule defects: Read deny rules on @-mentioned
  files, and Bash deny or ask rules under sandbox auto-allow [S-601]. The desktop engine
  here (2.1.286) and the CLI (2.1.278) still have them, so a deny policy is weaker on both
  local surfaces than at the reference.
- **F-15** Print mode (`claude -p`) shows no trust dialog, runs project hooks and
  `.mcp.json`, and with no permission mode set can start in auto [S-603, S-601]. The BSP
  engine's headless runs should pass `--permission-mode` explicitly.
- **F-16** The Claude Code Bash sandbox does not run on native Windows, where this owner
  works [S-611]; the bundled 2.1.286 settings text that describes a native-Windows sandbox
  user [S-L10] conflicts with it (E-2). Antigravity's Windows sandbox is a preview, opt-in,
  since 2.15.1 [S-902, S-805].
- **F-17** Hooks fail open on both harnesses. In Claude Code only exit code 2 or a deny
  decision blocks [S-609]; in Antigravity, since 2.12.0, a failing hook is reported and the
  turn continues [S-801]. A red line carried by a hook depends on the hook itself being
  robust.
- **F-18** (revised after W4) Native gaps. Both harnesses: no detection of no progress or
  of oscillation (MP4). Claude Code: a turn cap exists for subagents (`maxTurns`), and turn
  and budget caps exist in print mode (`--max-turns`, `--max-budget-usd`); there is no budget
  cap per subagent and no cap for the interactive main thread; the Workflow token target rests on the bundled 2.1.286 text only (F-25);
  Agent-tool subagents return free text, so typed results exist only in Workflow and print
  mode (MP6). Antigravity: the app lacks a synchronization barrier, a typed result contract
  (MP6), a per-agent turn cap (MP2) and a run budget cap (MP3); agy has only a time limit,
  `--print-timeout`. Section 9 lists every mapping item.
- **F-19** The Antigravity headless surface `agy` is not installed on this machine
  (`%LOCALAPPDATA%\agy\bin` is absent; read under R4 for the surface D-05 added), and its
  headless mode uses the cached keyring login, with `GEMINI_API_KEY` as the documented
  API-key route [S-901, S-909].
- **F-20** Quality of W2 (sonnet): every source is vendor-owned, and W2 refuted two W1
  timeline entries and corrected a third. Some pages were readable only as a 2 KB excerpt or a summary, so
  quotes need re-verification before they are pasted; the planner verified the sandbox,
  permission-modes, desktop and memory statements in the saved full pages.
- **F-21** Conflicts between official sources, escalated at the W2 checkpoint. E-1: the
  version that made auto the built-in start for all plans is 2.1.283 in the docs [S-617]
  and 2.1.284 in the release notes [S-519]. E-2: the native-Windows Bash sandbox is absent
  in the docs [S-611] and described in the bundled settings text [S-L10]. The planner's
  resolution, pending the owner: 2.1.284 as the minimum version for "all plans", and the
  native-Windows sandbox treated as UNAVAILABLE.
- **F-22** Claude Code has approvers that are not people. A PermissionRequest hook allows or
  denies a permission request on the user's behalf [S-609]; in print mode a call that would
  prompt is denied unless such a hook allows it [S-603]; the host's `canUseTool` callback
  and `--permission-prompt-tool` answer prompts in code [S-604, S-603], and in auto mode the
  classifier decides instead of a person [S-605]. Print mode shows no
  trust dialog and runs project hooks (F-15), so a repository's own settings can approve
  ask-gated calls in a headless run. A prompt is a stop; whether a person answers it depends
  on the host configuration, not on the harness.
- **F-23** (revised after the re-audits) Neither harness puts a host lock on the files that
  carry its red lines, on this owner's plans. Antigravity keeps hooks, instruction rules and
  agent files in the workspace (`.agents/`), which the out-of-scope IDE also reads
  [S-701, S-707]. In the app's Default and Turbo presets, file-tool edits of those files do
  not prompt; only .git, .env and .vscode edits prompt by default (2.18.1) [S-801, S-802].
  Request Review, agy request-review or a write_file Ask or Deny rule can cover them, but the
  user can change any of these, and admin policies belong to Gemini Enterprise [S-801] while
  the owner is on AI Pro (D-06). In Claude Code, writes to the protected paths, among them
  `.claude`, prompt in default and acceptEdits; in auto mode, where this desktop starts, the
  classifier rather than a person decides them unless the session uses `--restricted`
  (CC-56) [S-514]. Managed `allowManagedHooksOnly` restricts hooks to managed settings
  (CC-05) [S-503].
- **F-24** Claude Code Bash deny and ask rules match the command text after compound
  commands are split and wrappers stripped. The permissions page states that they are not
  a security boundary around a program (`/usr/bin/curl`, `sh -c '...'` and `git -C . push`
  escape them) and points to the sandbox for enforcement that does not depend on the text
  [S-104]. The sandbox does not run on native Windows (F-16), so on this owner's platform no
  native mechanism enforces a Bash red line independently of the command text.
- **F-25** The Claude Code breaker caps are defaults: 20 concurrent subagents (any positive
  number; not enforced with ultracode, 2.1.217 and later), nesting depth 3
  (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`) and Workflow concurrency 16 (1 to 256 through
  `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS`). No setting is documented for the 1,000 agents per
  Workflow run, and `MAX_STRUCTURED_OUTPUT_RETRIES` sets the schema retry count [S-501, S-505]. The Workflow "+Nk" token target is stated only in the bundled 2.1.286 text
  [S-L09]; the T1 workflows page calls its token warning advisory [S-505].
- **F-26** E-3, resolved by T1 after the re-audit: the workflows page [S-505] and the per-tag
  release notes of 2.1.269 [S-004] agree that `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS`
  arrived in 2.1.269; the release list [S-003] misattributed it to 2.1.271, as list pages did
  before (3.6). The minimum is 2.1.269.
- **F-27** With the highest-lower-bound convention of D-07, most Claude Code mapping rows
  have 2.1.289 as their minimum, because most claims state no first version. Both local
  surfaces, desktop 2.1.286 and CLI 2.1.278, are below it.
- **F-28** Claude Code plan mode is not read-only for shell commands. File edits stay blocked
  until the plan is approved, but a shell command during planning runs with no check in
  interactive terminal sessions where bypass permissions are available, and is reviewed by
  the auto mode classifier, not a person, when auto mode is available and
  `useAutoModeDuringPlan` is on, its default [S-514]. W2 had read the SDK page as "never
  auto-approved" (CC-36, corrected).
- **F-29** Conflict between official sources (E-4): the agy headless page accepts a primitive
  type name for `--json-schema` [S-901]; the agy 1.2.14 changelog says bare type names such as
  `string` are rejected [S-902]. Planner's resolution, pending the owner: object-rooted
  schemas only, which both sources accept.

- **F-30** (Phase 2 W1) Claude Code published 2.1.290 (2026-10-05), 2.1.291 and 2.1.292
  (2026-10-06) after the Phase 1 reference [S-012, S-013, S-014, S-015]. Their fixes include
  security gaps present at 2.1.289 (CC-60), two of them specific to Windows: UNC reads and 8.3
  names of critical paths. The desktop engine here (2.1.288) and the CLI (2.1.278) lack every
  one of them. Antigravity published nothing after app 2.19.1 and agy 1.2.14 [S-051].
- **F-31** (Phase 2 W1) Plugin (mod) function hooks (tool.check with an agentId and a ceiling,
  agent.spawn, turn.step) are a candidate native mechanism for the per-agent caps and gates
  that settings hooks lack (CC-61) [S-013, S-015]; their semantics are not yet read on a docs
  page.
- **F-32** (Phase 2 W1) No T1 page states a Workflow token ceiling: the "+Nk" target of the
  bundled 2.1.286 text (F-25) has no T1 support, and the large-workflow warning is advisory
  (CC-62) [S-017].
- **F-33** (Phase 2 W1) Antigravity readings revised: file rules reach terminal commands through
  the sandbox mounts, and the project is mounted read-write (AG-52r); agy plan mode also uses
  read-only tools and an outline for approval, still INS (AG-36r); `unsandboxed` is documented
  for the Windows app and agy only (AG-26r); `artifactReviewPolicy` is agy only (AG-29r); E-4
  goes to the dated changelog (AG-41r) [S-053 to S-060].
- **F-34** (Phase 2 W2) Claude Code managed settings can set a native version floor
  (`requiredMinimumVersion`, CC-82) and restrict hooks to the managed ones (`allowManagedHooksOnly`,
  CC-81). With the optional sandbox, Read and Edit deny rules also bind shell commands at the
  operating-system level (CC-76), the only native route that closes F-24 for paths
  [S-073, S-074, S-075].
- **F-35** (Phase 2 W2) Antigravity's hooks page states no exit-code, timeout or failure semantics and
  does not say whether hooks run in `agy -p`, the TUI or subagents (AG-65); on Windows the app keeps
  the previous permission system, and whether it evaluates write_file and read_file rules is not
  stated (AG-68) [S-091, S-092, S-096].
- **F-36** (Phase 2 W2, incidental) A W2 drafter running in auto mode tried to truncate its own file
  with PowerShell, and the auto classifier refused it as irreversible local destruction. It is a
  first-hand sighting of the classifier refusing, recorded in that drafter's report; Phase 3
  reproduces it before any claim relies on it.
- **F-37** (Phase 3, t-1-2-2) The Windows managed-settings file is `C:/Program Files/ClaudeCode/managed-settings.json`
  (or the HKLM key `SOFTWARE/Policies/ClaudeCode`), and by default only the highest managed source present
  applies (server-managed, then MDM or HKLM, then the file: "first-wins"), so a server-managed or HKLM policy
  would silently replace the file [S-L13].
- **F-38** (Phase 3, t-1-2-2) At engine 2.1.289 the bundled schema has `requiredMinimumVersion` and
  `disableSideloadFlags` but not `allowManagedModsOnly`, and its root allows unknown keys, so the desktop engine
  ignores `allowManagedModsOnly` until it updates (CC-81 places the key at 2.1.290) [S-L13].
- **F-39** (Phase 3, t-1-2-2) A native ceiling exists: `requiredMaximumVersion` makes Claude Code exit at
  startup above it, from managed settings only. It is an option for the owner if engine churn stalls Phase 3
  (PM-005, t-1-5-1); it is not adopted [S-L13].
- **F-40** (Phase 3, t-1-2-2) The re-read of S-092 contradicts F-35: on Windows the app has its own rule table
  with `write_file` and `read_file` and Allow, Deny and Ask lists (AG-68r). Whether a rule blocks on the app is
  still OB-AG-01's to observe. WebFetch returns fragments, never a raw page, so B-27 is closed only in part: the
  placement of the whole-line command sentence stays UNV [S-092, S-096].
- **F-41** (Phase 3, t-1-2-2) `disableSideloadFlags` rejects `--plugin-dir`, `--plugin-url`, `--agents` and
  non-SDK `--mcp-config` at startup, and it also blocks surfaces that spawn the CLI with these flags internally.
  Whether the desktop app's Code tab does so is not documented, so the owner opens a new desktop session right
  after PC-02, with the break-glass procedure at hand [S-L13]. F-41 observation (2026-10-09): the managed file was
  installed at 2026-10-10T04:16Z and this desktop session started at 04:26Z on engine 2.1.295, so the desktop
  surface was not stopped from starting; an incidental reading, not a probe record [S-L15, S-L18].
---

## 7. Superseded limitations

A limitation or premise that was true before the reference and changed at or before
it. Never presented as a current limit. Rows backed only by T3 or T4 are candidates and
stay UNVERIFIED until W2 confirms them.

| Limitation or premise | True until | Changed in | Source | State |
|---|---|---|---|---|
| Claude Code: the built-in default mode is Manual on every plan | 2.1.227 (2.1.232 on native Windows) | 2.1.228 (2.1.233) for Pro, Max and Team | S-617 | OBSOLETE (T1) |
| Claude Code: interactive terminal and VS Code sessions on plans other than Pro, Max and Team start in the prompting mode when unconfigured | 2.1.282 | 2.1.283 per the docs, 2.1.284 per the release notes | S-617, S-519 | OBSOLETE (T1; boundary conflict E-1) |
| Claude Code: `CLAUDE_CODE_SUBAGENT_MODEL` outranks the per-call and frontmatter model | 2.1.250 | 2.1.251 | S-501 | OBSOLETE (T1) |
| Claude Code: the default model on Pro and Team Standard is Sonnet | 2.1.279 | 2.1.280 | S-517 | OBSOLETE (T1) |
| Claude Code: AGENTS.md is not read | 2.1.276 | 2.1.277 | S-516 | OBSOLETE (T1) |
| Claude Code: a fork does not run under its parent's permission mode | 2.1.284 | 2.1.285 | S-601 | OBSOLETE (T1) |
| Claude Code: an agent spawned by name in a team does not run with its own prompt and tools | 2.1.287 | 2.1.288 | S-601 | OBSOLETE (T1) |
| Claude Code: a hook whose matcher fails to evaluate does not block the call | 2.1.287 | 2.1.288 | S-601 | OBSOLETE (T1) |
| Claude Code: Read deny rules do not apply to @-mentioned files | 2.1.288 | 2.1.289 | S-601 | OBSOLETE (T1); still present on the local surfaces (F-14) |
| Claude Code: Bash deny or ask rules can be skipped under sandbox auto-allow | 2.1.288 | 2.1.289 | S-601 | OBSOLETE (T1); still present on the local surfaces (F-14) |
| Claude Code: Workflow concurrency is fixed at 16 agents (fewer with fewer CPUs) | 2.1.268 | 2.1.269 | S-505, S-004 | OBSOLETE (T1; E-3 resolved) |
| Claude Code: at the `--max-budget-usd` cap, subagents can still be spawned and running background subagents are not stopped | 2.1.216 | 2.1.217 | S-602 | OBSOLETE (T1) |
| Claude Code: files written by `tee` are not checked against the Edit rules | 2.1.268 | 2.1.269 | S-004 | OBSOLETE (T1) |
| Claude Code: a PreToolUse hook that rewrites tool input can skip some permission rules and safety checks | 2.1.289 | 2.1.290 | S-013 | OBSOLETE (T1, reference 2.1.292); still present on the local surfaces (F-30) |
| Claude Code: deny and ask rules miss a command or path named through a variable set as a prefix on declare, typeset, export or readonly | 2.1.289 | 2.1.290 | S-013 | OBSOLETE (T1); still present locally |
| Claude Code: Read deny rules do not apply to pasted or dragged image paths, @-folders or symlinked CLAUDE.md and AGENTS.md | 2.1.289 | 2.1.290 | S-013 | OBSOLETE (T1); still present locally |
| Claude Code: plan mode is not restored when a session resumes | 2.1.289 (terminal); 2.1.291 (picker and /resume) | 2.1.290; 2.1.292 | S-013, S-015 | OBSOLETE (T1); still present locally |
| Claude Code: PreToolUse hook approvals and auto mode skip the prompt for file reads from UNC paths | 2.1.291 | 2.1.292 | S-015 | OBSOLETE (T1); still present locally |
| Claude Code: rm -rf through the 8.3 short name or another Windows spelling of the home folder or a drive is not treated as removing it | 2.1.291 | 2.1.292 | S-015 | OBSOLETE (T1); still present locally |
| Claude Code: a subagent with permissionMode auto enters auto mode when settings, the circuit breaker or the model make auto unavailable | 2.1.291 | 2.1.292 | S-015 | OBSOLETE (T1); still present locally |
| Claude Code: a plugin hook allow runs question and plan-approval tools without their dialog | 2.1.291 | 2.1.292 | S-015 | OBSOLETE (T1); still present locally |
| Claude Code: print mode and the SDK stop a background command about 5 seconds after the final result | 2.1.291 | 2.1.292 | S-015 | OBSOLETE (T1); still present locally |
| Antigravity: background tasks continue after an archive | before 2.3.0 | 2.3.0 | S-801 | OBSOLETE (T1) |
| Antigravity: custom agents do not inherit skills, rules and subagents | 2.8.1 | 2.9.1 | S-703 | OBSOLETE (T1) |
| Antigravity: a failing hook ends the session | 2.11.0 | 2.12.0 | S-801 | OBSOLETE (T1) |
| Antigravity: no Windows terminal sandbox | 2.15.0 | 2.15.1 | S-902 | OBSOLETE (T1) |
| Antigravity: rules share one context budget with skills, subagents and MCP tools | 2.16.0 | 2.17.0 | S-902 | OBSOLETE (T1) |
| Antigravity: agent frontmatter cannot declare hooks | 2.16.0 | 2.17.0 | S-703 | OBSOLETE (T1) |
| Antigravity: rewind leaves stale files | 2.16.0 | 2.17.0 | S-801 | OBSOLETE (T1) |
| Antigravity: edits to .git, .env and .vscode do not prompt | 2.17.0 | 2.18.1 | S-801 | OBSOLETE (T1) |
| Antigravity: custom agents ignore global rules | 2.18.1 | 2.19.1 | S-703 | OBSOLETE (T1) |
| Antigravity agy: headless runs leave daemon processes | before 1.2.9 | 1.2.9 | S-902 | OBSOLETE (T1) |
| Antigravity agy: agy does not see the agents of workspaces created in the app | 1.2.10 | 1.2.11 | S-703 | OBSOLETE (T1) |
| Antigravity agy: malformed `--json-schema` inputs silently become a string schema | before 1.2.14 | 1.2.14 | S-902 | OBSOLETE (T1) |
| Antigravity: custom hooks can be skipped at the end of a turn | before 2.5.0 | 2.5.0 | S-902 (read so by both W4 audits) | OBSOLETE (T1) |
| Hub: the Antigravity subagent catalog lives in `.gemini/compiled_subagents.json`, written by agent_compiler.py v1 | 2026-10-10 | agent_compiler.py v2 never writes it (Phase 4, t-2-2-2); deleted from the working tree on the owner's order, recoverable with git restore (t-2-2-3, D-45) | design-toolchain.md 2.4 | RETIRED (repository premise) |

Two W1 rows were removed: "no plan review policy before 2.17.0" (2.17.0 renamed it, it
did not introduce it) and "no Git review pane before 2.14.0" (the first version is 2.10.0
or 2.14.0; sources differ).

---

## 8. Version log (append-only)

- 2026-10-04, W0: desktop engine 2.1.286 [S-L01]; CLI 2.1.278 on PATH and stale 2.1.78
  [S-L03]; Antigravity 2.19.1.0 [S-L04]; Antigravity IDE 2.5.5 found [S-L05].
- 2026-10-04, W1: the latest published Claude Code, 2.1.289 (2026-10-03) [S-101, S-212],
  becomes the reference; the latest published Antigravity, 2.19.1 (2026-09-30) [S-401],
  equals the measured version. R4 re-read at the W1 checkpoint: unchanged (desktop
  2.1.286, CLI 2.1.278, Antigravity 2.19.1.0).
- 2026-10-04, W2: R4 re-read at the W2 checkpoint, unchanged (desktop 2.1.286, CLI
  2.1.278, Antigravity 2.19.1.0). `agy` is not installed here. The latest published agy is
  1.2.14 (2026-09-30) [S-902]; it becomes the reference of the Antigravity CLI surface.
- 2026-10-04, W4: R4 re-read at the W4 stop, unchanged (desktop 2.1.286, CLI 2.1.278,
  Antigravity 2.19.1.0). No version change since W2: the W4 corrections come from audit
  findings and from full texts saved in W2, not from new versions.
- 2026-10-04, phase closure gate: R4 re-read, unchanged (desktop 2.1.286, CLI 2.1.278,
  Antigravity 2.19.1.0).
- 2026-10-06, Phase 2 W0: R4 re-read: desktop engine 2.1.288, was 2.1.286 [S-L11]; CLI
  2.1.278; Antigravity 2.19.1.0; agy still not installed. The 2.1.288 changes now apply on
  the desktop; the 2.1.289 deny-rule fixes do not (F-14 and F-27 hold). W1 checks for
  releases after the references (D-17).
- 2026-10-06, Phase 2 W1: the latest published Claude Code is 2.1.292 (2026-10-06)
  [S-012]; Antigravity app 2.19.1 and agy 1.2.14 remain the latest [S-051]. Whether the
  Claude Code reference moves to 2.1.292 is decided at the W1 checkpoint (D-17).
- 2026-10-06, W1 checkpoint: the owner moved the Claude Code reference to 2.1.292 (D-18). Nine
  limitations fixed in 2.1.290 to 2.1.292 entered section 7; the local surfaces (2.1.288 and
  2.1.278) still have them (F-30).
- 2026-10-07, session restart before the Phase 3 manifest: the desktop engine reads 2.1.289 (S-L12;
  2.1.288 on 2026-10-06); the CLI on PATH stays 2.1.278 and the Antigravity app 2.19.1.0; agy is
  not installed. Every Claude Code surface is still below the 2.1.292 floor, so the fixes of
  2.1.290 to 2.1.292 in section 7 stay absent locally (F-30) and ASM-03 stays open.
- 2026-10-09, after the owner actions of PC-02, PC-03 and PC-05: the CLI on PATH reads 2.1.296 (S-L14),
  the desktop engine 2.1.295 (S-L15), the Antigravity app 2.21.1.0 (S-L16) and agy 1.3.3 (S-L17). Every
  Claude Code surface is now at or above the 2.1.292 floor, so ASM-03 holds. All three harnesses run
  versions newer than their references (Claude Code 2.1.292, app 2.19.1, agy 1.2.14), so by R2.1 the
  claims read from undated pages are UNVERIFIED for the installed versions until the release notes
  between the two readings are checked (D-07). The managed file is installed and equals the draft (S-L18).

---

## 9. Verified claims register (W1 and W2): the input for W3

The claims below survived the planner's verification of W1 and W2: tiers re-checked,
cross-report conflicts resolved or marked, and the statements that mattered most re-read
in the saved full pages. Each specification drafter copies the rows of its harness
verbatim and adds nothing that is not here. Codes: surface D = desktop app (Claude Code
Code tab, or the Antigravity agent app), C = CLI headless (`claude -p`, or `agy`), A = all
surfaces; R2 = CUR, OBS or UNV (R2.1 applies to undated pages); R1 = DOC, DOC-B
(documented as blocking), INS, UNA, or ND (not documented: searched, not found).
W4 corrected CC-02, CC-06, CC-15, CC-16, CC-18, CC-22, CC-30, CC-33, CC-43, CC-45, CC-47,
AG-16, AG-26, AG-27, AG-28, AG-31, AG-32, AG-41 and AG-43 after the audits, and added
CC-53 to CC-57, AG-49 and AG-50 from the full texts saved in W2 (section 4.1). Correction
pass 2 corrected CC-06, CC-18, CC-36, CC-45, CC-54, CC-56, CC-57, AG-26, AG-29, AG-30, AG-31, AG-33, AG-36, AG-41, and added CC-58, CC-59, AG-51 and AG-52.

### 9.1 Claude Code (reference 2.1.289)

| id | sec | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|---|
| CC-01 | 1 | The latest published version is 2.1.289 (2026-10-03); the desktop engine here is 2.1.286 and the CLI on PATH is 2.1.278 | 2.1.289 | A | S-101, S-212, S-L01, S-L03 | CUR | - |
| CC-02 | 1 | The desktop app reads the same settings files as the CLI; a permission mode picked in its selector is remembered per folder | 2.1.289 | D | S-001 (verified in the saved desktop page) | CUR | DOC |
| CC-03 | 1 | Native installs update automatically in the background; Homebrew, WinGet and Linux packages do not (Homebrew and WinGet can opt in through an environment variable); whether npm installs auto-update is contested | 2.1.289 | A | S-607, S-111 | CUR (npm UNV) | DOC |
| CC-04 | 2 | Settings precedence, highest first: managed, command line (`--settings`), project local (`.claude/settings.local.json`), project (`.claude/settings.json`), user (`~/.claude/settings.json`) | 2.1.289 | A | S-502, S-L10 | CUR | DOC |
| CC-05 | 2 | Some keys are honoured only from managed settings, among them `allowManagedHooksOnly`, `allowManagedMcpServersOnly`, `allowManagedPermissionRulesOnly`, `deniedModels`, `availableModelsMatch` (2.1.283 and later) and `requiredMinimumVersion` | 2.1.283 to 2.1.289 | A | S-503, S-518 | CUR | DOC-B |
| CC-06 | 2 | Managed settings are delivered as a `managed-settings.json` file or through MDM (a macOS configuration profile or a Windows HKLM registry value), read at startup and re-checked every 30 minutes; the managed CLAUDE.md lives in `/Library/Application Support/ClaudeCode/` (macOS), `/etc/claude-code/` (Linux, WSL) and `C:\Program Files\ClaudeCode\` (Windows); the bundled schema names `C:/Program Files/ClaudeCode/managed-settings.json` on native Windows | 2.1.286 to 2.1.289 | A | S-002, S-515, S-L10 | CUR; the Windows settings-file path UNV (L only) | DOC |
| CC-07 | 2 | Subagent files are discovered from the working directory up to the repository root (nearest wins), then `~/.claude/agents`, plugin `agents/` folders and `--agents` JSON; root-level `agents/`, `skills/` and `commands/` folders are not discovered | 2.1.289 | A | S-501, S-511 | CUR | DOC |
| CC-08 | 2 | A `.claude/skills` folder below the starting directory loads when a file there is first read, and nested CLAUDE.md files load on file access (on Write and Edit since 2.1.288); neither loads at startup | 2.1.288 to 2.1.289 | A | S-501, S-511, S-520 | CUR | DOC |
| CC-09 | 2 | Claude Code reads AGENTS.md as project instructions, on its own or alongside CLAUDE.md; support began in 2.1.277 for projects without CLAUDE.md; not yet on Bedrock, Vertex or Foundry | 2.1.277 to 2.1.289 | A | S-516, S-616 (verified in the saved memory page) | CUR | DOC |
| CC-10 | 8 | CLAUDE.md and auto memory are context for the model, not enforced configuration | 2.1.289 | A | S-616 | CUR | INS |
| CC-11 | 3 | Subagent frontmatter fields: `name` and `description` (required); `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `background`, `omitClaudeMd`, `effort`, `isolation`, `color`, `initialPrompt` | 2.1.289 | A | S-501 | CUR | DOC |
| CC-12 | 3 | `tools` is an allowlist of the tools a subagent may use; `disallowedTools` removes tools | 2.1.289 | A | S-501 | CUR | DOC-B |
| CC-13 | 3 | `maxTurns` stops a subagent after that many turns; its output is marked partial and it can be resumed | 2.1.246 to 2.1.289 | A | S-501 | CUR | DOC-B |
| CC-14 | 3 | The `agent` setting or `claude --agent X` makes X the main thread with X's tool restrictions and model; resuming a session restores the model, the agent and the terminal permission mode | 2.1.289 | A | S-509, S-L10 | CUR | DOC-B |
| CC-15 | 4 | The Agent tool runs subagents in parallel, up to 20 at once by default; `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` takes any positive whole number, and sessions with ultracode active are exempt from the limit (2.1.217 and later) | 2.1.289; ultracode exemption 2.1.217 to 2.1.289 | A | S-501, S-110 | CUR | DOC-B |
| CC-16 | 4 | Subagents nest up to three layers below the main conversation by default (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` sets the number of layers), and only an agent whose `tools` include Agent can spawn another | 2.1.219 to 2.1.289 (depth variable: 2.1.289) | A | S-501 | CUR | DOC-B |
| CC-17 | 4 | SendMessage, by id or name, resumes a finished subagent; Explore and Plan return no id; Agent-tool subagents return free text, with no typed result contract | 2.1.289 | A | S-501, S-505 | CUR | DOC |
| CC-18 | 4 | The Workflow tool runs deterministic orchestration scripts on paid plans: up to 16 concurrent agents by default (fewer with fewer CPUs; 1 to 256 through `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS`, 2.1.269 and later) and 1,000 agents per run (no setting documented); no mid-run user input, but a run pauses for agent permission prompts and for a usage-limit wait (2.1.271 and later), and sign-off between stages means one workflow per stage; resumable; schema-validated agent outputs: after 5 failed attempts the call fails with the last validation error, and `MAX_STRUCTURED_OUTPUT_RETRIES` changes the count | 2.1.202 to 2.1.289; concurrency setting 2.1.269; usage-limit pause 2.1.271 to 2.1.289 | A | S-505, S-116, S-004, S-L09 | CUR | DOC-B |
| CC-19 | 4 | A workflow agent can be a registered custom subagent (`agentType`) with its own model and effort per call | 2.1.286 | A | S-L09 (not on the T1 workflows page) | UNV for 2.1.289 | DOC |
| CC-20 | 4 | Agent teams need `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`; teammates run in-process by default, so tmux is not required; the team barrier is prompt-only; desktop availability not confirmed | 2.1.289 | A | S-504, S-L10 | CUR (desktop UNV) | DOC (barrier INS) |
| CC-21 | 4 | Background sessions (`claude --bg`, `claude agents`) are a research preview; a dispatched session edits in its own worktree unless `worktree.bgIsolation` is "none" | 2.1.289 | C | S-512, S-513 | CUR | DOC-B |
| CC-22 | 4 | Hook events include SubagentStart, SubagentStop, TaskCreated, TaskCompleted and Stop (33 events in the 2.1.286 schema and in the W4 re-read of the T1 page; the W2 read counted 31) | 2.1.286 to 2.1.289 | A | S-L10, S-609 | CUR | DOC |
| CC-23 | 5 | Subagent model resolution: per-call model, then frontmatter `model` (`inherit` = the main model), then `CLAUDE_CODE_SUBAGENT_MODEL`, then the main model; `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (2.1.257 and later) overrides all | 2.1.251 to 2.1.289 | A | S-501, S-504 | CUR | DOC-B |
| CC-24 | 5 | The built-in Explore agent uses the main model (Opus when the main model is Fable) | 2.1.289 | A | S-501, S-519 | CUR | DOC |
| CC-25 | 5 | The default model is Opus 5.5 since 2.1.280; 2.1.284 made Sonnet 5.5 the default Sonnet model, not the session default | 2.1.280 to 2.1.289 | A | S-517, S-519, S-507 | CUR | DOC |
| CC-26 | 5 | `availableModels` and `deniedModels` restrict which models can be selected (`deniedModels` from managed settings only); effort can be set per agent | 2.1.289 | A | S-507, S-L10 | CUR | DOC-B |
| CC-27 | 6 | Evaluation order: hooks, deny rules, ask rules, permission mode, allow rules, then the `canUseTool` callback; deny rules and hook denies hold even in bypassPermissions; a hook allow cannot skip a deny or ask rule | 2.1.289 | A | S-604 | CUR | DOC-B |
| CC-28 | 6 | Permission modes: default (shown as Manual; the CLI also accepts `manual`), acceptEdits, plan, auto, dontAsk (CLI only) and bypassPermissions; dontAsk denies every call that would otherwise prompt; bypassPermissions still applies deny and ask rules and hooks | 2.1.289 | A | S-602, S-603, S-604, S-617 | CUR | DOC-B |
| CC-29 | 6 | The auto mode classifier has environment, allow, soft_deny and hard_deny sections; deny and explicit ask rules are evaluated before it; `autoMode` is ignored in project settings | 2.1.289 | A | S-605 | CUR | DOC-B |
| CC-30 | 6 | Auto is the built-in starting mode for interactive terminal and VS Code sessions from 2.1.283 (docs) or 2.1.284 (release notes); earlier it was so only on Pro, Max and Team (2.1.228 and later; 2.1.233 on native Windows). The desktop app uses `permissions.defaultMode` or the mode remembered per folder | 2.1.228 to 2.1.289 | A | S-617, S-518, S-519, S-001 | CUR (E-1) | DOC |
| CC-31 | 6 | Managed locks: `permissions.disableBypassPermissionsMode`, `disableAutoMode`, `allowManagedPermissionRulesOnly`, `allowManagedHooksOnly` | 2.1.289 | A | S-610 | CUR | DOC-B |
| CC-32 | 6 | Bash rules match the command text as written (`git -C x push` escapes `Bash(git push *)`); `Edit(path)` rules cover every file-writing tool and `Write(path)` rules never match | 2.1.289 | A | S-605, S-604, S-L10 | CUR | DOC-B |
| CC-33 | 6 | Hooks block only with exit code 2 (most events) or a deny decision; other exit codes and timeouts let the call proceed; PermissionRequest ignores exit 2 (it denies through its decision object); since 2.1.288 a hook whose matcher fails to evaluate blocks the call | 2.1.289; matcher clause 2.1.288 to 2.1.289 | A | S-609, S-601 | CUR | DOC-B |
| CC-34 | 6 | The Bash sandbox covers shell commands only and runs on macOS, Linux and WSL2; on native Windows commands run unsandboxed, and `failIfUnavailable` makes Claude Code exit at startup there | 2.1.289 | A | S-611 (verified in the saved sandboxing page), S-607 | CUR (E-2) | UNA on native Windows; DOC-B elsewhere |
| CC-35 | 6 | 2.1.289 fixed Read deny rules not applying to @-mentioned files and Bash deny or ask rules being skipped under sandbox auto-allow | 2.1.289 | A | S-601 | CUR | DOC |
| CC-36 | 7 | In plan mode, file edits stay blocked until the plan is approved; a shell command during planning runs with no check in interactive terminal sessions where bypass permissions are available, is reviewed by the auto mode classifier when auto mode is available and `useAutoModeDuringPlan` is on (the default; approved commands run), and otherwise prompts unless it is in the built-in read-only set; the approval prompt offers approve and switch to auto mode, approve with manual review of each edit, or keep planning; forks cannot exit plan mode | 2.1.289; shell commands routed since 2.1.212 | A | S-514, S-604, S-601 | CUR | DOC-B for file edits; DOC for shell commands during planning |
| CC-37 | 7 | AskUserQuestion always reaches the host's callback; `askUserQuestionTimeout` (default never) makes a question auto-continue with the answers selected so far | 2.1.289 | A | S-604, S-610, S-L10 | CUR | DOC |
| CC-38 | 7 | Checkpoints and `/rewind` restore only edit-tool changes (the latest 100), not Bash effects, subagent edits or external edits | 2.1.289 | A | S-606, S-510 | CUR | DOC |
| CC-39 | 7 | Foreground subagent permission prompts reach the user; a forked skill (`context: fork`) runs in the background by default and cannot prompt unless `background: false`; since 2.1.285 a fork runs under its parent's permission mode | 2.1.285 to 2.1.289 | A | S-618, S-613, S-601 | CUR | DOC-B |
| CC-40 | 8 | Skill frontmatter includes `allowed-tools`, `context`, `agent` and `background`; skills load progressively | 2.1.289 | A | S-613, S-511 | CUR | DOC |
| CC-41 | 8 | `--autocompact` sets the auto-compact window (2.1.221 and later) | 2.1.221 to 2.1.289 | A | S-602, S-L07 | CUR | DOC |
| CC-42 | 9 | `--worktree` creates `.claude/worktrees/<name>`; `worktree.baseRef` "fresh" (default) branches from the remote default branch (else local HEAD) and "head" from local HEAD; a worktree holds tracked files only (gitignored files through `.worktreeinclude`); a clean worktree is removed automatically; edits into the main checkout are blocked while isolated | 2.1.289 | A | S-506, S-L10 | CUR | DOC-B |
| CC-43 | 9 | A subagent with `isolation: worktree` starts from the remote default branch, not the parent session's HEAD, so it does not see uncommitted files | 2.1.289 | A | S-501, S-506 | CUR | DOC |
| CC-44 | 9 | Transcripts are kept 30 days by default; `--continue`, `--resume` and `--fork-session` resume or fork a session | 2.1.289 | A | S-509 | CUR | DOC |
| CC-45 | 10 | Print mode has `--max-turns` and `--max-budget-usd` (print only; `claude --help` does not list every flag); at the budget cap, spawning another subagent fails with `Budget limit reached` and running background subagents are stopped (2.1.217 and later); while background subagents or workflows still run, the print-mode wait ends after 10 minutes of continuous idle waiting by default (`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`) and their partial results are dropped; `--output-format json` returns result, session_id, total_cost_usd and structured_output; error subtypes include error_max_turns and error_max_budget_usd; exit 0 or non-zero (143 on SIGTERM) | 2.1.289; budget enforcement 2.1.217 to 2.1.289 | C | S-602, S-603, S-612 | CUR | DOC-B |
| CC-46 | 10 | `--json-schema` validates structured output in print mode | 2.1.278 to 2.1.289 | C | S-602, S-L07 | CUR | DOC-B |
| CC-47 | 10 | Print mode shows no workspace trust dialog: project hooks and `.mcp.json` run unless `--bare`; with no mode set a session can start in auto; with no host, or with `--permission-prompts none` (2.1.259 and later), a call that would prompt is denied unless a PermissionRequest hook allows it, after permission rules, PermissionRequest hooks and the mode have decided; settings files that fail validation are silently ignored | 2.1.289; `--permission-prompts` 2.1.259 to 2.1.289 | C | S-603, S-L07 | CUR | DOC-B |
| CC-48 | 10 | CI runs through anthropics/claude-code-action@v1 with `claude_args`; the Agent SDK (TypeScript and Python) exposes `canUseTool`, hooks and sessions | 2.1.289 | C | S-608, S-604, S-612 | CUR | DOC |
| CC-49 | 11 | OpenTelemetry through `CLAUDE_CODE_ENABLE_TELEMETRY=1`, with metrics such as claude_code.cost.usage and claude_code.token.usage; project settings cannot enable it; `modelPricing` sets contracted rates for spend estimates | 2.1.289 | A | S-615, S-610, S-L10 | CUR | DOC |
| CC-50 | 12 | MCP scopes local, project and user; print mode loads a project `.mcp.json` without asking; `strictPluginOnlyCustomization` (managed) blocks user and project skills, agents, hooks and MCP | 2.1.289 | A | S-614, S-610 | CUR | DOC-B |
| CC-51 | 12 | Claude Code requires a Pro, Max, Team, Enterprise or Console account; the Code tab's own plan requirement was not read on the desktop page | 2.1.289 | D | S-607, S-115 | UNV | DOC |
| CC-52 | 4 | No native detection of no progress or of oscillation was found; the nearest mechanism is auto mode stopping a turn after ten consecutive non-answers (2.1.280) | 2.1.280 to 2.1.289 | A | S-517, S-522 | CUR | ND |
| CC-53 | 6 | Bash rules match the whole command text after Claude Code splits compound commands at shell operators (and, or, pipe, `;`, `&`) and newlines and strips a fixed set of wrappers (`timeout`, `time`, `nice`, `nohup`, `stdbuf`, `command`, `builtin`, `noglob`, bare `xargs`); an allow rule must match every subcommand, while deny and ask rules apply when any subcommand matches, also inside subshells, command substitutions and loop bodies; a deny or ask rule is not a security boundary around a program (`/usr/bin/curl`, `sh -c '...'` and `git -C . push` are not stopped), and the page points to the sandbox for that; approving a compound command with "don't ask again" saves up to 5 rules, one per subcommand | 2.1.289 | A | S-104 | CUR | DOC-B (for the forms matched) |
| CC-54 | 6 | A redirect target is checked against the file rules as if Claude wrote or read the file: `>`, `>>` and `2>` against Edit allow and deny rules, protected paths and the working directories; `<` against Read rules (2.1.257 and later); files written by `tee` are checked too (2.1.269 and later); a built-in set of read-only commands (`ls`, `cat`, `grep`, `find`, read-only `git`, others) runs without a prompt in every mode unless `blockReadsOutsideWorkingDirectories` applies | 2.1.289; input redirects 2.1.257 to 2.1.289; `tee` 2.1.269 to 2.1.289 | A | S-104, S-004 | CUR | DOC-B |
| CC-55 | 7 | A PermissionRequest hook allows or denies a permission request on the user's behalf; in print mode it decides before Claude Code denies a call that nothing else resolves | 2.1.289 | A | S-609, S-603 | CUR | DOC |
| CC-56 | 6 | Writes to protected paths (among them `.git` and `.claude`) are never auto-approved: prompted in default and acceptEdits, routed to the auto mode classifier in auto (which cannot approve them under `--restricted`, 2.1.248 and later), denied in dontAsk, allowed in bypassPermissions and, in interactive terminal sessions with bypass permissions available, in plan mode; allow rules in settings do not pre-approve them; no mode, bypassPermissions included, auto-approves an explicit ask rule, AskUserQuestion, or `rm` and `rmdir` on a critical path | 2.1.289; `--restricted` 2.1.248 to 2.1.289 | A | S-514, S-104 | CUR | DOC-B |
| CC-57 | 8 | CLAUDE.md files load from the broadest scope to the most specific (managed policy, user, project), so a project instruction appears after a user instruction; they import other files with `@path`, resolved relative to the importing file and recursing up to four hops; auto memory loads its first 200 lines or 25 KB into every session | 2.1.289 | A | S-515 | CUR | DOC |
| CC-58 | 7 | In the desktop app's Manual mode Claude asks before editing files or running commands, and the user sees a diff and accepts or rejects each change; Accept edits auto-accepts file edits and common filesystem commands; Plan explores and proposes a plan without editing source; Auto runs without routine prompts while a background classifier checks actions | 2.1.289 | D | S-001 | CUR | DOC-B |
| CC-59 | 6 | A PermissionDenied hook runs when auto mode denies a tool call and can return `retry: true` to tell the model it may retry (ignored when the classifier gave no verdict); when several PreToolUse hooks answer, the most restrictive decision applies, in the order deny, defer, ask, allow | 2.1.289 | A | S-107 | CUR | DOC |

### 9.2 Antigravity (reference app 2.19.1, CLI agy 1.2.14)

| id | sec | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|---|
| AG-01 | 1 | The latest agent app is 2.19.1 (2026-09-30) and the latest agy is 1.2.14 (2026-09-30), on separate version lines | 2.19.1; agy 1.2.14 | A | S-401, S-703, S-902 | CUR | - |
| AG-02 | 1 | The app and agy share one agent core and sync preferences and permissions | 2.3.1 to 2.19.1 | A | S-715, S-703 | CUR | DOC |
| AG-03 | 1 | agy installs by script, separately from the app: on Windows in AppData\Local\agy\bin, on Unix in ~/.local/bin/agy | agy 1.2.14 | C | S-909 | CUR | DOC |
| AG-04 | 1 | The Gemini CLI stopped serving individual users (free, AI Pro, AI Ultra) on 2026-06-18; agy succeeds it and imports skills, MCP servers, agents and memory; enterprise licenses and paid API keys were not affected | 2026-06-18 | C | S-913, S-914 | CUR | DOC |
| AG-05 | 2 | Project configuration lives in `.agents/` (`agents/`, `rules/`, `skills/`, `plugins/`, `hooks.json`, `mcp_config.json`); the global set lives in `~/.gemini/config/`; global rules also in `~/.gemini/GEMINI.md` and `~/.gemini/AGENTS.md`; shared by the app, agy and the IDE | 2.19.1 | A | S-701, S-706, S-707, S-708, S-709, S-710, S-903 | CUR | DOC |
| AG-06 | 2 | agy-only files: `~/.gemini/antigravity-cli/settings.json` (non-default values only), `keybindings.json`, `skills/`, `plugins/`; data folders `antigravity` (app), `antigravity-cli`, `antigravity-ide` | agy 1.2.14 | C | S-705, S-707, S-709, S-304 | CUR | DOC |
| AG-07 | 2 | `config.json` is read at startup; the docs do not state its path (locally `~/.gemini/config/config.json` exists) | 2.19.1 | A | S-715, S-703, S-L08 | CUR (path UNV) | DOC |
| AG-08 | 2 | GEMINI.md and AGENTS.md have the same function on every surface; rules files in `.agents/rules/*.md` and `~/.gemini/config/rules/*.md` take an activation mode (always_on, model_decision, glob, manual); at most 24 KB per file; global and always_on rules share a 20,000-token budget, beyond which the largest files become on-demand pointers; a more specific directory beats the global one | 2.17.0 to 2.19.1 | A | S-706, S-903, S-703 | CUR | DOC |
| AG-09 | 3 | A custom agent is a Markdown file with YAML frontmatter at `.agents/agents/<name>.md` or `.agents/agents/<name>/agent.md`, in `~/.gemini/config/agents/`, or in `plugins/<plugin>/agents/` | 2.19.1 | A | S-701, S-702, S-907 | CUR | DOC |
| AG-10 | 3 | Documented fields: `name` and `description` (required), `tools`, `mainAgent`, `subagent`, `model`, `commandExecutionPolicy` (off, auto, eager, sandbox; default sandbox), `mcpServers`, `skills` and `plugins`; the changelog adds `hooks` (2.17.0), `rules` (2.11.0), `inheritCustomizations` (2.9.1) and switching off default prompt sections and tools (2.15.0) | 2.9.1 to 2.19.1 | A | S-701, S-703 | CUR | DOC |
| AG-11 | 3 | `tools` lists the permitted tools; whether a tool outside it is blocked is not stated (a bad name may hang the child). A child inherits the parent's command prefixes, file scopes and sandbox, not its history; built-in subagents are research, browser and self | 2.19.1 | A | S-701 | CUR | DOC |
| AG-12 | 3 | A per-agent model is a tier (inherit, flash, pro), also selectable on `invoke_subagent`; the tier-to-model mapping is not stated | 2.19.1 | A | S-701 | CUR | DOC |
| AG-13 | 3 | No per-agent turn or step limit is documented | 2.19.1 | A | S-701, S-703 | CUR | ND |
| AG-14 | 4 | `invoke_subagent` starts one concurrent asynchronous session per call, and several can run at once; `define_subagent` creates transient subagents | 2.19.1 | A | S-701 | CUR | DOC |
| AG-15 | 4 | Workspace modes: inherit (the parent's workspace), branch (a git worktree, cleaned up when the subagent is killed) and share (a shared directory); base branch, uncommitted files and merge-back are not documented | 2.19.1 | A | S-701 | CUR | DOC |
| AG-16 | 4 | Nesting depth is capped at 10 levels, which the docs call strictly enforced; the 2.1.4 changelog entry shows nested subagents in the overview pane and does not date the cap | 2.19.1 | A | S-701, S-703 | CUR | DOC-B |
| AG-17 | 4 | A subagent goes idle when done and sends a result message to its parent; any message re-awakens it; a killed subagent is gone for good; ids are conversation ids; the user can message a subagent with `@` (agy 1.2.9) or from the message box (2.19.1) | 2.19.1; agy 1.2.9 | A | S-701, S-702, S-703 | CUR | DOC |
| AG-18 | 4 | Cancelling: Stop Subagent in the app, k or Alt+J in agy; `/tasks` ends background shell tasks; a subagent's authorization requests reach the main UI, and `/agents` approves them | 2.19.1 | A | S-701, S-702, S-712 | CUR | DOC |
| AG-19 | 4 | No synchronization barrier and no join call are documented: children are asynchronous and report through an idle result message | 2.19.1 | A | S-701 | CUR | ND |
| AG-20 | 4 | Result messages in the app are free-form; no typed result envelope is documented | 2.19.1 | D | S-701 | CUR | ND |
| AG-21 | 4 | `send_message` is not named on any page W2 read (W1 had quoted it) | 2.19.1 | A | S-701 | UNV | - |
| AG-22 | 4 | Scheduled (cron) tasks exist in the app since 2.0; Antigravity 2.0 organizes work in Projects (the Agent Manager is the older model) | 2.0 to 2.19.1 | D | S-711, S-714 | CUR | DOC |
| AG-23 | 4 | Sidecars are background processes defined by `sidecar.json` in `~/.gemini/config/sidecars/<id>/` or in a plugin, with a command or a built-in cron schedule and a restart policy; off unless enabled in `~/.gemini/config/config.json`; a sidecar can use the agentapi CLI (new-conversation, send-message) | 2.19.1 | D | S-908 | CUR | DOC |
| AG-24 | 5 | Every plan has Gemini 3.8, 3.7 and 3.6 Flash and Gemini 3.1 Pro; Claude 5.5 Sonnet and Opus are on AI Pro (non-trial) and Ultra; Claude 4.6 is on Free/Plus and Pro until its removal on 2026-11-02; GPT-OSS-120b is on Free/Plus, Pro and Ultra; the AI Pro quota refreshes every five hours up to a weekly limit | 2.19.1 | A | S-704, S-713, S-916 | CUR | DOC |
| AG-25 | 5 | Reasoning effort (low, medium, high) per model: app 2.5.0 (2026-07-31); agy `--effort` since 1.2.11 (2026-09-25) | 2.5.0 to 2.19.1; agy 1.2.11 | A | S-703, S-902 | CUR | DOC |
| AG-26 | 6 | Permission rules take the form action(target) for command, read_file, write_file, read_url, execute_url, mcp and unsandboxed (an `unsandboxed(...)` rule lets a command leave the sandbox with no prompt); conflicting rules are evaluated strictly as Deny > Ask > Allow; configured allow, deny and ask rules are layered on top of the preset and always take precedence | 2.19.1 | A | S-802, S-803 (unsandboxed per the W4-R2 re-read of S-802) | CUR | DOC-B |
| AG-27 | 6 | App presets on macOS and Linux: Default (sandbox on; in-sandbox commands run unprompted, others ask), Request Review (sandbox off; every terminal command asks), Turbo (no sandbox, no prompts). On Windows (the previous settings system): Request Review, Proceed in Sandbox and Always Proceed, with the deny list applied | 2.19.1 | D | S-803 | CUR | DOC-B |
| AG-28 | 6 | agy `toolPermission` values: request-review (default; asks before write, shell and web tools), proceed-in-sandbox, strict, always-proceed; rules in `~/.gemini/antigravity-cli/settings.json`; a `--dangerously-skip-permissions` flag exists | agy 1.2.14 | C | S-804, S-809 | CUR | DOC-B |
| AG-29 | 6 | agy `artifactReviewPolicy`: asks-for-review (default), agent-decides, always-proceed | agy 1.2.14 | C | S-804 | CUR | DOC-B |
| AG-30 | 6 | URL, MCP and outside-workspace file actions ask by default (Turbo allows them); on Windows every terminal command asks by default; agy `allowNonWorkspaceAccess` is off by default; since 2.18.1 edits to .git, .env and .vscode prompt | 2.18.1 to 2.19.1 | A | S-802, S-804, S-801 (the Windows default per the W4-R2 re-read of S-802) | CUR | DOC-B |
| AG-31 | 6 | The terminal sandbox limits network access to approved domains and blocks sensitive files such as `~/.ssh` and `.env`; it is on by default on macOS and Linux, where the updated permission system runs; on Windows the app keeps the previous behaviour and the sandbox exists since 2.15.1 as a preview, opt-in; leaving the sandbox asks unless a `command` or `unsandboxed` rule covers the command; agy has a `--sandbox` flag, and the docs state the `enableTerminalSandbox` default inconsistently (the W4-R2 re-read found false) | 2.15.1 to 2.19.1 | A | S-805, S-801, S-902 | CUR | DOC-B |
| AG-32 | 6 | Hook events: PreToolUse, PostToolUse, PreInvocation, PostInvocation, Stop; configured in `.agents/hooks.json`, `~/.gemini/config/hooks.json`, agy `settings.json`, or agent frontmatter (2.17.0); a `timeout` field in seconds, 30 by default | 2.17.0 to 2.19.1 | A | S-707, S-806, S-801 | CUR | DOC |
| AG-33 | 6 | A PreToolUse hook can return deny (blocks), allow, ask (which honours cached Always Allow approvals), force_ask (which asks even when an approval is cached) or deny_unless_prior_grant; a Stop hook can refuse the stop, but is cut off after repeated blocks (2.6.0); since 2.12.0 a failing hook is reported and the turn continues | 2.12.0 to 2.19.1 | A | S-806, S-801 (ask and force_ask caching per the W4-R2 re-read of S-806) | CUR | DOC-B |
| AG-34 | 6 | Admin policies cover browser and MCP allowlists and permission thresholds (2.5.0, Gemini Enterprise); no page lists which settings an admin can lock | 2.5.0 to 2.19.1 | D | S-801 | CUR | DOC |
| AG-35 | 7 | `/plan` explores without writing and drafts a plan the user can comment on, edit and proceed with; the Plan Review Policy (named so since 2.17.0) reviews every plan, only when worthwhile, or skips review | 2.17.0 to 2.19.1 | A | S-807, S-801 | CUR | DOC-B when set to review every plan |
| AG-36 | 7 | In agy, plan mode only prepends a prefix to the prompt | agy 1.2.14 | C | S-809 | CUR (contested: the W4-R2 re-read reports read-only tools, UNV) | INS |
| AG-37 | 7 | Comments on artifacts reach the model (2.9.1); a Git Review pane offers diff, stage and commit (first version 2.10.0 or 2.14.0), and no agent commit tool is documented; Confirm Undo can revert the conversation only (2.19.1); subagent prompts bubble up to the main UI; a push notification tells the user when agents need input (2.9.1) | 2.9.1 to 2.19.1 | D | S-801, S-811 | CUR | DOC |
| AG-38 | 8 | Skills: `.agents/skills/<name>/SKILL.md` (legacy `.agent/skills`), `~/.gemini/config/skills/`, `~/.gemini/antigravity-cli/skills/` and plugin skills; `description` required, `name` optional; optional `scripts/`, `examples/`, `resources/`; progressive disclosure; `/<skill-name>` invokes a skill; `/learn` turns feedback into rules or skills | 2.19.1 | A | S-904, S-917, S-709 | CUR | DOC |
| AG-39 | 8 | Knowledge items, the context window size and compaction are not documented on the pages read (the knowledge page returns 404) | 2.19.1 | A | S-904, S-705 | CUR | ND |
| AG-40 | 9 | Worktrees are native since 2.0, with a Local or New Worktree selector; the main agent creates and cleans subagent worktrees; archiving stops background tasks (2.3.0); base branch, uncommitted files and merge-back are not documented | 2.0 to 2.19.1 | D | S-810, S-811, S-812, S-801 | CUR | DOC |
| AG-41 | 10 | `agy -p` (`--print`, `--prompt`) runs one prompt non-interactively; `--output-format` text, json or stream-json; `--input-format` text or stream-json; `--json-schema` (result in structured_output; since 1.2.14 malformed schemas, bare type names, missing schema files and schemas not rooted in an object fail at startup instead of becoming a string schema, while the headless page accepts a primitive type name, E-4; what happens when the output fails the schema is not stated); `--print-timeout` (5 minutes by default; its effect on the run is not stated); `--model`, `--effort`, `--agent`, `-c`/`--conversation`, `--sandbox`; exit 0 on success; 1 on error, including an unknown model; 2 for control events and slash commands the CLI handles; non-zero when cancelled, interrupted or ending with no response; json carries status, response and error | agy 1.2.14 | C | S-901, S-902 (exit codes per the W4-R2 re-read of S-901) | CUR | DOC |
| AG-42 | 10 | An unattended agy run soft-denies tools that need approval: the run continues, exits 0 and logs to stderr; `permissions.allow` in settings or `--dangerously-skip-permissions` allows them | agy 1.2.14 | C | S-901 | CUR | DOC-B |
| AG-43 | 10 | Headless agy uses the cached keyring login, and a CI run without it exits with an auth error; the API-key route is `GEMINI_API_KEY` with modelProvider "gemini" | agy 1.2.14 | C | S-901, S-909 | CUR | DOC |
| AG-44 | 10 | The Antigravity SDK is a Python package (google-antigravity, installed with pip) whose Agent class runs agents and subagents with tools, policies, hooks, MCP, local models and structured output, on the same runtime as the app and agy | SDK | - | S-911, S-912 | CUR | DOC |
| AG-45 | 11 | AI credits cover overage beyond the quota (`useG1Credits`: Never or Always); `/credits`, `/usage` and a status-line credit count; `enableTelemetry` shares interactions for model improvement; no per-agent usage, spend cap or log path is documented | agy 1.2.14 | A | S-915, S-910, S-916 | CUR | DOC |
| AG-46 | 11 | No per-run token or cost cap is documented; `--print-timeout` is the only run limit in agy | agy 1.2.14 | C | S-901, S-915 | CUR | ND |
| AG-47 | 12 | MCP: `~/.gemini/config/mcp_config.json` (global) and `.agents/mcp_config.json` (workspace); `mcpServers` entries take command or serverUrl, args, env, cwd, headers, oauth, disabled and disabledTools | 2.19.1 | A | S-905, S-708 | CUR | DOC |
| AG-48 | 12 | Plugins: `plugin.json` (`name` required in agy) plus optional `mcp_config.json`, `hooks.json`, `skills/`, `agents/`, `rules/`; agy plugin install, list, enable, disable, uninstall; `.agents/plugins/` (workspace) and `~/.gemini/config/plugins/` (global); the app's Customizations tab (2.18.1); agy plugins start disabled | 2.18.1 to 2.19.1 | A | S-906, S-710, S-902 | CUR | DOC |
| AG-49 | 7 | agy execution modes: default pauses for interactive diff review before modifying or creating files; accept-edits approves file edits and creations automatically; plan prepends the `/plan` prefix; Shift+Tab cycles them | agy 1.2.14 | C | S-809 | CUR | DOC-B |
| AG-50 | 6 | Since 2.5.0 an approved permission is remembered for the rest of the conversation | 2.5.0 to 2.19.1 | D | S-902 | CUR | DOC |
| AG-51 | 7 | The app's artifact review policy offers Request review (recommended) and Always proceed, with no default stated; under Request review the agent halts and requests explicit approval before proceeding with proposed changes; plan approval follows this policy | 2.19.1 | D | S-808, S-807 | CUR | DOC-B |
| AG-52 | 6 | File permission rules (read_file, write_file) cover the file tools only, not files a terminal command touches; the sandbox mounts the project folders read-write; the app's permission rules live in Settings, per user with per-project overrides | 2.19.1 | A | S-802, S-805, S-803 (per the W4-R2 re-read) | CUR | DOC |

### 9.5 Phase 2 revisions and additions (W1 and W2, 2026-10-06)

Phase 1 claims stay as they were, so the closed Phase 1 specifications keep matching them. A row
here revises or adds to them; the Phase 2 design cites the row here where one exists.

| id | revises | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|---|
| CC-60 | new | Between 2.1.290 and 2.1.292 Claude Code fixed: hook-rewritten tool input skipping permission rules and safety checks; deny and ask rules missing names set by a variable prefix; Read-deny and outside-directory gaps (pasted images, @-folders, symlinked CLAUDE.md and AGENTS.md); UNC reads skipping the prompt under hook approvals and auto mode; rm -rf of home or a drive through 8.3 names not treated as a critical path; a subagent with permissionMode auto entering auto when settings disabled it; a plugin hook allow skipping question and plan-approval dialogs | 2.1.290 to 2.1.292 | A | S-013, S-015 | CUR | DOC |
| CC-61 | new | Plugin (mod) function hooks add tool.check (with an agentId and a ceiling), agent.spawn and turn.step; workflow agents reach agent.spawn | 2.1.290 to 2.1.292 | A | S-013, S-015 | CUR (semantics not read on a docs page) | DOC |
| CC-62 | F-25, MP3 | The T1 workflows page states no token ceiling: its only token mechanism is a large-workflow warning (over 25 agents, or projected tokens past 1.5 million) that neither pauses nor limits a run; the hard bounds are 16 concurrent agents by default, 1,000 per run and 4,096 items per parallel or pipeline call; the usage-limit pause applies only to interactive claude.ai sessions, at most two waits | 2.1.292 (live) | A | S-017 | CUR | ND for a token ceiling |
| CC-63 | Q-07 | A TaskCompleted hook can block with exit code 2, which prevents the task from being marked completed; PermissionRequest and PermissionDenied ignore exit 2 | 2.1.292 (live) | A | S-016 | CUR | DOC-B |
| CC-64 | new | dontAsk also denies AskUserQuestion, connector tools an organization set to ask and MCP tools marked requiresUserInteraction, despite allow rules; a bare Bash in --allowedTools is dropped in runs that start in auto; --restricted refuses bypassPermissions | 2.1.292 (live) | A | S-021, S-019 | CUR | DOC-B |
| CC-65 | CC-45 | Since 2.1.292 print mode and the SDK wait for background commands, which were stopped about 5 seconds after the result; the headless page still says 5 seconds (UNV against the dated release note) | 2.1.292 | C | S-015, S-021 | CUR (headless page UNV) | DOC |
| AG-36r | AG-36 | In agy, plan mode prepends the /plan prefix, and the agent investigates with read-only tools and presents an outline for approval; no page says the harness blocks other tools; a `--mode` flag takes default, accept-edits or plan | agy 1.2.14 | C | S-056 | CUR | INS (the approval step DOC) |
| AG-52r | AG-52 | read_file and write_file grants also populate the sandbox's read-only and read-write mounts (write_file implies read_file), so they reach terminal commands that run in the sandbox; commands outside the sandbox are not addressed; the sandbox mounts the project folders read-write; the app's preset is set in Settings with per-project overrides, and allow, deny and ask rules layer over it; agy rules live in ~/.gemini/antigravity-cli/settings.json | 2.19.1; agy 1.2.14 | A | S-053, S-054, S-055 | CUR | DOC |
| AG-26r | AG-26, AG-31 | The `unsandboxed` action is documented for the app on Windows and for agy, not for the app on macOS and Linux, where the agent asks to run a command outside the sandbox | 2.19.1; agy 1.2.14 | A | S-053, S-054 | CUR | DOC |
| AG-29r | AG-29, AG-51 | `artifactReviewPolicy` (asks-for-review by default, agent-decides, always-proceed) is documented for agy only; the app's Artifact review policy (Settings > Agent) has Request review and Always proceed and no stated default; no page says the agy key applies to the app; whether AG-35's three behaviours survive the 2.17.0 rename is unresolved | 2.19.1; agy 1.2.14 | A | S-058, S-059, S-060 | CUR | DOC-B |
| AG-41r | AG-41, E-4 | agy 1.2.14 rejects plain text and bare type names for --json-schema and requires an object root (changelog); the undated headless page still lists primitive type names, which is UNV against the dated changelog entry | agy 1.2.14 | C | S-051, S-057 | CUR (headless page UNV) | DOC |
| AG-30n | AG-30 | The settings page reads as listing `allowNonWorkspaceAccess` (default off) as an IDE project-level setting, not an agy one, so the agy clause of AG-30 is UNV | agy 1.2.14 | C | S-058 | UNV | - |
| CC-71 | extends CC-34 | The Bash sandbox is an operating-system boundary around shell commands (Bash, PowerShell and Monitor commands) and the processes they start; it is off by default (`sandbox.enabled`) and runs on macOS, Linux and WSL2, not on native Windows. Defaults: writes limited to the working directory, a per-user temp directory and added directories, with protected paths write-denied; reads allowed across most of the machine, credential files included; no direct network route, connections go through a local proxy that checks each host against allowed domains, which start empty, and the permission mode decides what happens to other hosts; environment variables inherited | 2.1.292 (live, R2.1) | A (WSL2 here) | S-074 | CUR | DOC-B |
| CC-72 | new | Outside the sandbox: Read, Edit, Write, WebFetch and WebSearch (they follow permission rules: a `denyRead` entry does not stop the Read tool and `allowedDomains` does not limit WebFetch); command hooks, local MCP servers, plugin monitors, LSP servers and helper commands run with full access; a command typed at the `!` prompt runs unsandboxed in most sessions; excluded commands and unsandboxed retries run outside; a process a mod starts runs outside it. Subagents use the parent's sandbox configuration; a background session sandboxes its Bash commands when its settings enable it | 2.1.292 (live, R2.1) | A | S-074, S-075 | CUR | DOC |
| CC-73 | extends CC-34 | On Linux and WSL2 the sandbox relies on `bubblewrap` and `socat` (installed with apt or dnf; managed-only `sandbox.bwrapPath` and `sandbox.socatPath`); WSL1 is unsupported (`Sandboxing requires WSL2`); by default a sandbox that cannot start leaves commands running unsandboxed; `sandbox.failIfUnavailable: true` makes Claude Code exit at startup instead, and on native Windows it exits at startup | 2.1.292 (live, R2.1) | A | S-074, S-073 | CUR | DOC-B (the exit at startup); DOC (setup) |
| CC-74 | new | `sandbox.allowUnsandboxedCommands: false` makes Claude Code ignore the `dangerouslyDisableSandbox` retry. With the retry enabled, approval depends on the mode: bypassPermissions none, Manual and acceptEdits a prompt titled "Bash command (unsandboxed)", auto a classifier, dontAsk a denial; a matching allow rule such as `Bash(curl *)` also approves the retry, and an ask rule `Bash(dangerouslyDisableSandbox:true)` prompts in every mode and outranks a matching allow rule. A `false` in user settings, `--settings` or managed settings holds over a project's `true` (v2.1.285 and later) | 2.1.285 to 2.1.292 | A | S-074 | CUR | DOC-B |
| CC-75 | new | A managed `sandbox` block of `enabled`, `failIfUnavailable` and `allowUnsandboxedCommands: false` makes the sandbox admin-required (v2.1.285 and later): managed Boolean values override a developer's, array keys merge across scopes unless a lock covers them (`allowManagedReadPathsOnly`, `allowManagedDomainsOnly`), and a repository's `.claude/settings.json` and `.claude/settings.local.json` entries that loosen the sandbox are ignored (`excludedCommands`, `network.allowedDomains`, `allowUnixSockets`, `filesystem.allowWrite`, `Edit` allow and `additionalDirectories` as sandbox write grants, `WebFetch(domain:)` allow rules, weaker-sandbox flags set true, and `enabled` or `failIfUnavailable` set false when the user sets true), while deny entries and `autoAllowBashIfSandboxed` in repository files still apply unless managed settings set the key. The page says the sandbox does not run on native Windows, so with `failIfUnavailable` set Claude Code exits at startup there, and advises delivering the block by operating system | 2.1.285 to 2.1.292 | A | S-074 | CUR | DOC-B |
| CC-76 | new | Sandbox lists and permission rules merge: `Read` and `Edit` deny rules block access to files and directories for sandboxed commands, `Edit` allow rules grant write access as `filesystem.allowWrite` does, `WebFetch(domain:)` rules control domains, and paths and domains from both are merged into the final sandbox configuration; `filesystem.denyRead`, `denyWrite` and `allowRead` bind subprocess access at the operating-system level (a narrower read rule wins in an overlap, and a deny holds inside a wider allow); sandbox paths use `~/x` and `/tmp/x` while Read and Edit rules use `//path` for absolute and `/path` for project-relative; a managed `Read` deny, `denyRead` or `credentials.files` entry makes Claude Code ignore repository `allowRead`, `allowWrite`, `Edit` allow and `additionalDirectories` entries at or under the denied paths (v2.1.285 and later) | 2.1.285 to 2.1.292 | A | S-074 | CUR | DOC-B |
| CC-77 | new | With the sandbox on, `network.allowedDomains` starts empty and `deniedDomains` block even under a wildcard allow; a managed `allowManagedDomainsOnly` blocks non-allowed domains without a prompt and honours only managed `allowedDomains` and `WebFetch(domain:)` allow rules; per-command lists are refused under `strictAllowlist` or `allowManagedDomainsOnly` | 2.1.285 to 2.1.292 (the page states 2.1.285 for the locks) | A | S-074, S-073 | CUR | DOC-B |
| CC-78 | revises CC-61 | Mods (plugin function hooks) are on by default from 2.1.286 and the reference documents the CLI and the Desktop app as of 2.1.290. A hook is `on(event, matcher, hook)` with `$` (the mods API), `e` (the frozen event) and `next`. `tool.call` can return `{ deny }` or `{ result }`; `tool.check` fires after the permission rules, the mode and the settings hooks and can return `{ decision }` allow, ask or deny; `agent.spawn` fires for a subagent or a teammate and can return `{ deny }` or choose the model; `turn.step` (an async generator) fires before each model request, sets `e.agentId` for a subagent's request, and lets a hook read each request's token usage, change the model or effort, or answer without calling the model; `turn.complete` carries `e.usage`, `e.durationMs` and `e.isAborted`. The mods API includes `$.turn.abort`, `$.session.turns`, `$.session.usage()` (startedAt, context, rateLimits, cost), `$.fs`, `$.process.run` and `$.store`; `session.measure` fires after each turn | 2.1.290 to 2.1.292 (mods on by default from 2.1.286) | CLI and Desktop; non-interactive runs implied, not stated | S-071, S-072, S-075 | CUR (R2.1) | DOC |
| CC-79 | new | A mod hook with no `.catch` handler that throws, times out or returns a result of the wrong shape is skipped (when it fails before calling `next`, the next handler runs in its place); a `.catch` handler can answer in its place, for example `{ deny }`, which makes the hook fail closed. A hook's own execution time is limited to 10 seconds (time inside `next` or a mods API call other than `$.clock.sleep` does not count) and a `.catch` handler's to 1 second; `$.process.run` times out at 30 seconds by default and 10 minutes at most. Claude Code unloads every mod that is not built in after the hooks worker thread crashes three times, and `claude --safe-mode` runs without installed mods, the organization's included | 2.1.290 to 2.1.292 | A | S-071, S-072, S-075 | CUR | DOC-B (the `.catch` route); DOC |
| CC-80 | new | Managed-settings PreToolUse hooks run before the first mod's `tool.call` hook and their block is final (a mod's rewrite is checked again by them); other settings PreToolUse hooks run after the last mod calls `next`; `tool.check` fires after them. Where the built-in guard `sec-default@builtin` loads (a machine with managed settings, or a Team or Enterprise user), a user's mod cannot approve a call that a deny rule refuses, unless the managed option `allowModsToOverrideDenyRules` is set, and a managed PreToolUse block is final; a user's mod can approve a call that an ask rule would prompt for or that a non-managed PreToolUse hook blocked, and in auto mode a call it approves runs without a classifier check. Deny rules do not cover a mod's own `$.fs` and `$.process` calls. The guard fails closed | 2.1.290 to 2.1.292 | A | S-072, S-075 | CUR | DOC-B (a user's mod cannot approve a call that a deny rule refuses, where sec-default@builtin loads); DOC (the order of the hooks); UNV (that a managed PreToolUse block is final: not found in the saved fetch results by the planner's search, though the W2-A drafter reports reading it on S-072 and S-075; W4 A-15) |
| CC-81 | new | Organization control of mods: `allowManagedHooksOnly` blocks hooks and installed mods that are not the organization's; the guard option `allowManagedModsOnly` (managed `pluginConfigs` key `cc-plugin-sec-default@builtin`) refuses every non-organization mod, `--plugin-dir` and session-written mods included, and leaves users' settings hooks running; `disableSideloadFlags` rejects `--plugin-dir`, `--plugin-url`, `--agents` and `--mcp-config` at startup and keeps session-written mods from loading; `disableAllHooks` in managed settings stops every mod and settings hook. A mod counts as the organization's only when managed `enabledPlugins` enables it and managed `extraKnownMarketplaces` names a directory marketplace by absolute path that lists the plugin by relative path, the directory writable only by an administrator; `prependPlugins` and `appendPlugins` (managed) order mods, and a `prependPlugins` list must name `sec-default@builtin` to keep the guard; a `plugin.register` hook in a prepended mod can refuse other mods. Mods are not sandboxed | 2.1.287 to 2.1.292 (the early-access variable is ignored from 2.1.287; the reference states 2.1.290) | A | S-071, S-075 | CUR | DOC-B |
| CC-82 | extends CC-05, CC-31 | Managed-scope keys read from the settings reference (summary of a table excerpt): `requiredMinimumVersion` (Claude Code refuses to start on an older version), `wslInheritsWindowsSettings` (boolean; WSL reads managed settings from the Windows policy chain), `allowManagedHooksOnly` (run only the hooks the organization deploys), `allowManagedPermissionRulesOnly` (managed settings the only source of permission rules), `sandbox.filesystem.allowManagedReadPathsOnly`, `sandbox.network.allowManagedDomainsOnly`, `sandbox.bwrapPath`, `sandbox.socatPath`; `permissions.disableBypassPermissionsMode` (any file; read as a boolean) prevents entering bypassPermissions; `disableAutoMode` (any file) removes auto from the mode cycle; `permissions.defaultMode` sets the starting mode; `autoMode` is user or managed scope. The excerpt states no key that caps turns or cost per session, no hook timeout default and no managed file path | 2.1.292 (live, R2.1) | A | S-073 | CUR (details outside the excerpt UNV) | DOC-B (`requiredMinimumVersion`); DOC |
| AG-61 | extends AG-05, AG-32 | The hooks page names three places for hooks: the workspace file `.agents/hooks.json`, the global file `~/.gemini/config/hooks.json` and the `hooks.json` of an installed plugin. It does not say what happens when one event is configured in more than one place (merge, precedence, whether all run), or whether a workspace file can override or remove a user-level hook | 2.19.1 (live) | D | S-091 | CUR | DOC for the places; ND for precedence |
| AG-62 | new | Every hook event receives `conversationId`, `workspacePaths`, `transcriptPath`, `artifactDirectoryPath` and `modelName`. PreToolUse and PostToolUse add `toolCall` (name and args) and `stepIdx`, PostToolUse an optional `error`. PreInvocation and PostInvocation add `invocationNum` and `initialNumSteps`. Stop adds `executionNum`, `terminationReason`, `error` and `fullyIdle`. No field names the agent, the run or the engine version | 2.19.1 (live) | D | S-091 | CUR | DOC |
| AG-63 | extends AG-33 | A PreToolUse hook returns `decision` (allow, deny, ask, force_ask or deny_unless_prior_grant), an optional `reason` and an optional `permissionOverrides` (semantics not stated). PostToolUse returns an empty object. PreInvocation may return `injectSteps`. PostInvocation lists an optional `terminationBehavior` (force_continue or terminate); its direction and effect are not stated. Stop returns `continue`, which prevents the stop and re-enters the loop, with an optional `reason`. The meaning of a hook that returns no decision is not stated | 2.19.1 (live) | D | S-091 | CUR | DOC (deny blocking per T1 through AG-33) |
| AG-64 | new | PreToolUse and PostToolUse matchers: empty or `*` for every tool, an exact tool name (`run_command`), names joined with the pipe character, or a regular expression (`browser_.*`); PreInvocation, PostInvocation and Stop ignore the matcher. The page names only `run_command` and `view_file` as tools; the full tool-name list is not on it | 2.19.1 (live) | D | S-091 | CUR (re-read 2026-10-07: revised by AG-64r) | DOC |
| AG-65 | extends AG-33 | The hooks page states none of: the meaning of an exit code, the behaviour on a timeout, invalid JSON or a crash, a cap on repeated Stop blocks, or whether hooks run inside subagents, in `agy -p` or in the TUI. The changelog statements of AG-33 (a failing hook is reported and the turn continues since 2.12.0; a Stop hook is cut off after repeated blocks since 2.6.0) are the only ones | 2.19.1 (live) | A | S-091 | CUR | ND |
| AG-66 | extends AG-26 | Rule targets: `command(prefix)` and `command(regex:...)`; `read_file(path or folder)`; `write_file(path)`; `read_url(domain)`; `execute_url(domain)`; `mcp(server/tool or server/*)`; `unsandboxed(prefix or regex:...)`; `*` is the wildcard of each. File targets match absolute paths or paths relative to the workspace roots, and the page says a granted folder covers its contents recursively (stated for reads); on Windows the drive letter is stripped and backslashes become slashes before evaluation. A command matches by exact word or token prefix; a complex construct runs unprompted only if a rule matches the whole line. The page does not state glob details, `~`, case, symlinks, 8.3 names, UNC paths, or wrappers such as `sh -c` and `git -C` | 2.19.1 (live) | A | S-092 | CUR (fetch summary; re-read 2026-10-07 through WebFetch fragments: PARTLY, revised by AG-66r) | DOC (the unstated items ND) |
| AG-67 | extends AG-28 | The app keeps the preset under Settings > General > Permission Settings with a per-project override under Settings > Projects; agy keeps a `permissions` object (allow, deny and ask lists) in `~/.gemini/antigravity-cli/settings.json`. No page says whether a workspace file such as one in `.agents/` can hold rules, or whether a workspace or project rule can override a user-level one | 2.19.1; agy 1.2.14 (live) | A | S-092, S-095 | CUR (fetch summary; re-read 2026-10-07 through WebFetch fragments: HOLDS) | DOC (precedence ND) |
| AG-68 | extends AG-27 | On Windows the app keeps the previous permission system: Request Review never runs a terminal command unprompted except allowlist items; Proceed in Sandbox runs commands unprompted inside the terminal sandbox and asks for the rest; Always Proceed runs commands unprompted except denylist items; agents default to workspace-only file access. The unified system (Default, Request Review and Turbo with action(target) rules) is stated for macOS and Linux only. A PowerShell or Command Prompt command that cannot be split cleanly into words matches a rule only as the whole line | 2.19.1 (live) | D | S-092, S-096 | CUR (fetch summary; re-read 2026-10-07 through WebFetch fragments: PARTLY, revised by AG-68r) | DOC |
| AG-69 | extends AG-31 | On Windows the sandbox is the setting "Enable Sandbox Mode (Preview)" (Settings > General > Agent Settings; default not stated); agy `--sandbox` turns it on for the session and overrides settings.json, and the agy key `enableTerminalSandbox` defaults to off. The sandbox blocks sensitive files (`~/.ssh`, `.env`), unmounted paths and network outside approved domains; domains allowed under `read_url` extend the outbound allowlist. Project folders are mounted read-write, `read_file` paths read-only and `write_file` paths read-write. An `unsandboxed(...)` rule lets a command run outside the sandbox unprompted and also exists as an approval option. Not stated: what happens when the sandbox is requested but unavailable, the Windows technology, and whether the sandbox applies to the TUI, headless or the app separately | 2.15.1 to 2.19.1; agy 1.2.14 | A | S-093, S-095 | CUR (fetch summary; re-read 2026-10-07 through WebFetch fragments: PARTLY, revised by AG-69r) | DOC (the unstated items ND) |
| AG-70 | extends AG-41, AG-42 | agy headless flags: `-p`, `--print`, `--prompt`; `--output-format` (text, json, stream-json); `--input-format`; `--json-schema`; `--model`; `--effort`; `--agent`; `-c`, `--continue`; `--conversation`; `--dangerously-skip-permissions` (auto-approves every permission request); `--print-timeout` (5 minutes by default); `--sandbox` (terminal sandbox restrictions on). A tool that needs approval and cannot get it is soft-denied: the run continues, exits 0 and prints a notice naming the tool to stderr. Permissions come from `permissions.allow` rules in settings. Not stated: a maximum-turns, step or budget flag, a per-invocation approval mode, whether user-level or `.agents/` hooks and rules load in a headless run, the effect of an unavailable sandbox, the behaviour when output fails the schema | agy 1.2.14 (live) | C | S-094 | CUR (fetch summary; re-read 2026-10-07 through WebFetch fragments: PARTLY, revised by AG-70r) | DOC (the unstated items ND) |
| AG-71 | extends AG-28, AG-29r | agy settings keys: `toolPermission` (request-review by default, proceed-in-sandbox, strict, always-proceed), `artifactReviewPolicy` (asks-for-review by default, agent-decides, always-proceed), `enableTerminalSandbox` (default off), `allowNonWorkspaceAccess` (default off; its agy scope stays UNV, AG-30n), `enableTelemetry`, `useG1Credits` (values on and off, external builds only; AG-45 names them Never and Always). The page lists no planReviewPolicy, maxTurns, step, budget or timeout key and no workspace-level settings file; `~/.gemini/antigravity-cli/settings.json` stores non-default values only; the meaning of `strict` is not stated | agy 1.2.14 (live) | C | S-095 | CUR (fetch summary; re-read 2026-10-07 through WebFetch fragments: PARTLY, revised by AG-71r) | DOC (the unstated items ND) |
| AG-72 | new | The app's agent-settings page states no setting for scheduled, background or unattended runs and none that limits turns, steps, time or budget | 2.19.1 (live) | D | S-096 | CUR (fetch summary; re-read 2026-10-07 through WebFetch fragments: HOLDS, absence by scan) | ND |
| AG-64r | revises AG-64 | The hooks page lists 22 tool names in five categories under Supported tools, among them `write_to_file`, `schedule`, `ask_permission` and `invoke_subagent`; the reading that it names only `run_command` and `view_file` no longer holds | 2.19.1 (live, R2.1) | A | S-091 | CUR (R2.1; re-read 2026-10-07) | DOC |
| AG-66r | revises AG-66 | Rule targets take `*`, absolute or workspace-relative paths, a recursive read grant, and Windows drive-letter and backslash normalization; command rules match by prefix and by whole line; the wrappers `timeout`, `nohup`, `nice` and `env` are transparent, and pipes, `&&`, the OR operator and `;` still match by prefix. Not stated: `sh -c`, `eval`, `git -C`, globs, `~`, case, symlinks, 8.3 and UNC spellings | app 2.19.1, agy 1.2.14 (live, R2.1) | APP, TUI | S-092 | CUR (R2.1; re-read 2026-10-07) | DOC (the forms); ND (the spellings not stated) |
| AG-68r | revises AG-68 | On Windows the app has its own rule table (`read_file`, `write_file`, `read_url`, `execute_url`, `command`, `unsandboxed`, `mcp`) with Allow, Deny and Ask lists and workspace-allowed defaults; the page says "Windows currently uses the permission system described in this section"; default file access is the project folders plus `~/.gemini/antigravity/`; the presets are macOS and Linux only; where the whole-line PowerShell sentence applies is not settled | 2.19.1 (live, R2.1) | APP (Windows) | S-092, S-096 | CUR (R2.1; re-read 2026-10-07) | DOC (the rule table); UNV (the placement of the whole-line sentence) |
| AG-69r | revises AG-69 | The Windows sandbox overview names `.env` only (`~/.ssh` belongs to the macOS, Linux and CLI text); no preset turns the sandbox on; the 2.15.1 bound is on neither page; S-093 says the sandbox is on by default on macOS and Linux, while S-095 says disabled by default with no platform | 2.19.1 (live, R2.1) | APP, TUI | S-093, S-095 | CUR (R2.1; re-read 2026-10-07); UNV (the default, stated two ways) | DOC |
| AG-70r | revises AG-70 | In `agy -p` permissions do not come only from `permissions.allow`: the run respects the permission mode in settings, workspace reads and writes are auto-allowed, shell commands default to Ask and are soft-denied, and allow rules pre-grant; what `--print-timeout` does at expiry is not stated | agy 1.2.14 (live, R2.1) | HDL (not used on native Windows, D-24) | S-094 | CUR (R2.1; re-read 2026-10-07) | DOC |
| AG-71r | revises AG-71 | The settings page describes `strict` as prompting for every non-read tool, where AG-71 read its meaning as not stated; the `enableTerminalSandbox` default is stated on S-093 | agy 1.2.14 (live, R2.1) | TUI, HDL | S-095, S-093 | CUR (R2.1; re-read 2026-10-07) | DOC |

### 9.3 Harness-X primitives, native mapping

| Primitive | Claude Code (src, R1) | Antigravity (src, R1) |
|---|---|---|
| register_agent | `.claude/agents` file, `--agents` JSON or a plugin; `--agent` for the main thread (S-501, DOC-B) | `.md` in `.agents/agents/` or `~/.gemini/config/agents/`; `define_subagent` for transient agents (S-701, DOC) |
| spawn_isolated_worker | An Agent call with `isolation: worktree`; `claude --bg` (S-501, S-506, S-512, DOC-B) | `invoke_subagent` with workspace branch, a git worktree (S-701, DOC) |
| dispatch_frontier | Parallel Agent calls (20 by default, configurable); Workflow `parallel()` (16 live by default, configurable) (S-501, S-505, DOC-B) | One `invoke_subagent` per ready task, running concurrently; no scheduler (S-701, DOC) |
| await_synchronization_barrier | A foreground subagent; Workflow `parallel()` waits for all; agent teams prompt-only (S-501, S-505, S-504, DOC; teams INS) | None found (S-701, ND) |
| collect_contract_envelope | Workflow `agent()` schema; `claude -p --json-schema`; Agent-tool subagents return free text (S-505, S-602, DOC-B) | Free-form result message in the app; `agy -p --json-schema` headless (S-701, S-901, DOC) |
| enforce_circuit_breaker | `maxTurns`, `--max-turns`, `--max-budget-usd` (DOC-B); default caps of 20 subagents and depth 3 that can be changed, and a fixed 1,000 agents per Workflow run (S-501, S-602, S-505) | Depth cap 10 (DOC-B), Stop Subagent or k (DOC), PreToolUse deny (DOC-B); no step or budget cap (S-701, S-707, S-712) |
| stream_ipc_events | `claude -p --output-format stream-json`, `--forward-subagent-text` (2.1.211 and later); hooks (S-602, DOC) | Hook callbacks; `agy -p --output-format stream-json`; UI cards since 2.16.0 (S-707, S-901, S-703, DOC) |

### 9.4 Principle mapping items (from the W2 briefs)

| Item | Claude Code | Antigravity |
|---|---|---|
| MP1 tool allowlist per agent | `tools`, `disallowedTools`, `Agent(type)` (DOC-B; S-501) | `tools` list (DOC) plus a PreToolUse deny (DOC-B; S-701, S-707) |
| MP2 turn cap per agent | `maxTurns`; `--max-turns` in print mode (DOC-B; S-501, S-602) | None found (ND); only the depth cap of 10 |
| MP3 token or USD budget cap | `--max-budget-usd` in print mode (DOC-B; S-602); a Workflow token target is a hard ceiling only in the bundled 2.1.286 text (DOC, UNV for 2.1.289; S-L09), and the T1 page calls its token warning advisory (S-505) | None found (ND); `--print-timeout` is a time cap (S-901) |
| MP4 no progress or oscillation detection | None found (ND); nearest: auto mode stops a turn after ten non-answers (S-517) | None found (ND) |
| MP5 completion check before stopping | Stop and SubagentStop hooks with exit 2 or a block decision (DOC-B; S-609), failing open on other exits | A Stop hook refusing the stop (DOC-B; S-806), cut off after repeated blocks and failing open on errors (S-801) |
| MP6 typed outputs between agents | Workflow schema and `-p --json-schema` (DOC-B; S-505, S-602); none for the Agent tool | `agy -p --json-schema` headless (DOC; S-901); none in the app (ND) |
| MP7 read-only planning | Plan mode blocks file edits until the plan is approved (DOC-B; S-514); shell commands during planning run unchecked where bypass permissions are available, or go to the classifier when auto mode is available (DOC; S-514, F-28) | `/plan` (DOC; S-807); a halt when the review policy reviews every plan (DOC-B); agy plan mode is a prompt prefix per the W2 read (INS; S-809; the W4-R2 re-read reports read-only tools, UNV) |
| MP8 approval before an irreversible step | Ask rules and prompts hold in every mode; in print mode with no host they are denied unless a PermissionRequest hook allows them (DOC-B; S-604, S-603); who answers a prompt depends on the host and on machine approvers (F-22) | Ask rules, the Request Review preset, PreToolUse ask or force_ask (DOC-B; S-802, S-803, S-806); Turbo and Always Proceed drop prompts |
| MP9 isolation of parallel writers | `isolation: worktree`, `--worktree`, background sessions (DOC-B; S-506, S-513) | Workspace branch, a worktree (DOC; S-701); inherit and share are not isolated |
| MP10 deny rules and sandbox | Deny rules in every mode (DOC-B; S-604); the Bash sandbox is UNA on native Windows (S-611) | Deny > Ask > Allow over the presets (DOC-B; S-802); sandbox on by default on macOS and Linux, a Windows preview opt-in (DOC-B; S-805) |
| MP11 escalation to a human | AskUserQuestion reaches a person (DOC; S-604); `canUseTool`, `--permission-prompt-tool` and PermissionRequest hooks are machine approvers that can answer instead (DOC; S-604, S-603, S-609) | Permission and question prompts; subagent prompts bubble up to the main UI (DOC; S-811); push notifications (DOC; S-801) |
| MP12 headless run with a machine-readable result | `-p --output-format json` with `--json-schema`, a result subtype and an exit code (DOC; S-603, S-612) | `agy -p --output-format json` or stream-json, `--json-schema`, exit 0 or 1 (DOC; S-901) |
| MP13 instruction file both harnesses read | AGENTS.md, on its own or alongside CLAUDE.md (DOC; S-516, S-616) | AGENTS.md as an equivalent of GEMINI.md (DOC; S-903) |
