# Harness specification - Antigravity

## 0. Metadata

| item | value |
|---|---|
| Harness | Google Antigravity: the agent app and its CLI agy (the headless surface) |
| Reference versions | agent app 2.19.1 (published 2026-09-30, equal to the measured version) and CLI agy 1.2.14 (published 2026-09-30; not installed on this machine) |
| Cut-off date | 2026-10-04 |
| Status | Draft for the W4 re-audit; corrected by the planner in W4 (correction pass 1, audit W4-A2) |
| Number of sources | 51 distinct S-ids cited in this file, 3 of them local (S-L04, S-L05, S-L08) |
| Confidence | medium |
| Scope | D-01 (the Antigravity harness is the agent app 2.19.1 only; Antigravity IDE 2.5.5 is a recorded finding), D-05 (the CLI agy is in scope as Antigravity's headless surface; the Gemini CLI is out), D-06 (the owner uses Google AI Pro). The IDE and the Gemini CLI appear only through the files they share with Antigravity under `~/.gemini` |
| Claim source | sources.md section 9.2 (AG-01 to AG-50; AG-49 and AG-50 added in W4 from full texts saved in W2), copied verbatim; not-documented items cite the search records of sources.md 4.1 (Q-nn); the other inputs are sources.md sections 1, 2, 3.1, 3.4, 3.6, 5.2, 6, 7, 9.3 and 9.4, and plan-proposal.md section 6 |

Confidence is medium for these reasons:

- Claims come from single reads by W1 and W2 researchers.
- Some pages were read as summaries or 2 KB excerpts (F-20).
- W2 refuted two W1 entries (an improved sandbox in 2.10.0, conversation-only undo in 2.15.0) and corrected a third (custom hooks in 2.5.0).
- Nothing was observed yet (R1.1): no claim in this file is at the level that needs a first-hand observation.

Reading rule used throughout (sources.md section 1):

- R1 levels: DOC (documented, not observed), DOC-B (documented as blocking, tag `blocking per T1`, never an upgrade), INS (only text in a prompt or an agent file), UNA (no mechanism), ND (not documented: searched, not found).
- R2 states: CUR, OBS, UNV. R2.1: an undated official page read on 2026-10-04 describes the version current on that date.
- Surface codes: A = the app and agy, D = the agent app, C = agy (CLI headless). Claims about the interactive agy TUI (AG-18, AG-36, AG-49) are marked as such: D-05 admits agy as the headless surface, so their scope goes to the owner (closure question C-2).

## 1. Versions

### 1.1 Reference versions

The reference of each harness is the newer of the version measured here and the latest published version W1 found; where the published one is newer, it governs (sources.md 3.1). Antigravity rows:

| Harness | Surface | Measured (L) | Latest published | Reference | Note |
|---|---|---|---|---|---|
| Antigravity | Agent app | 2.19.1 [S-L04] | 2.19.1, 2026-09-30 [S-401] | 2.19.1 | Measured equals published. Its agent engine (`language_server.exe`, built 2026-09-30) declares no version |
| Antigravity | CLI `agy` (headless, D-05) | not installed here (`%LOCALAPPDATA%\agy\bin` absent) | agy 1.2.14, 2026-09-30 [S-902] | agy 1.2.14 | Its own version line, installed separately from the app [S-909] |
| Antigravity IDE | IDE | 2.5.5 [S-L05] | - | out of scope | Owner's decision at GATE 1 (F-01) |

R4 readings were re-taken at the W1 and W2 checkpoints and had not changed (Antigravity 2.19.1.0). The agy reading is of the same kind as R4, for the surface that D-05 added.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-01 | The latest agent app is 2.19.1 (2026-09-30) and the latest agy is 1.2.14 (2026-09-30), on separate version lines | 2.19.1; agy 1.2.14 | A | S-401, S-703, S-902 | CUR | - |

### 1.2 Timeline since the 2026-09-18 research

The research of 2026-09-18 cited Antigravity 2.0. Rows below are sources.md 3.6 (Antigravity part), `[S-902 unless noted; dates from W2]`. Rows marked "W1 reading" were not re-confirmed in W2. W2 refuted two W1 entries (an improved sandbox in 2.10.0, conversation-only undo in 2.15.0) and corrected a third: 2.5.0 fixed custom hooks that were skipped at the end of a turn; it did not introduce them. Rows dated on or after 2026-09-18 postdate that research: 2.15.0 to 2.19.1 and agy 1.2.9 to 1.2.14.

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
| 2.19.1 | 2026-09-30 | Message a subagent from the message box; Confirm Undo can revert the conversation only; custom agents respect global rules |
| agy 1.2.9 | 2026-09-23 | Headless (`-p`) runs no longer leave daemon processes; `@` messaging of subagents |
| agy 1.2.10 | 2026-09-24 | The agent asks to bypass the terminal sandbox less often |
| agy 1.2.11 | 2026-09-25 | `--effort`; agy sees the agents of workspaces created in the app |
| agy 1.2.14 | 2026-09-30 | Latest agy; malformed `--json-schema` inputs fail at startup instead of silently becoming a string schema |

### 1.3 Execution surfaces

| surface | version | status on this machine | scope |
|---|---|---|---|
| Agent app (desktop, code D) | 2.19.1 | measured 2.19.1.0, file dated 2026-09-30 [S-L04] | in scope (D-01) |
| agy (CLI headless, code C) | 1.2.14 | published 2026-09-30, not installed here [S-902] | in scope (D-05) |
| Antigravity IDE | 2.5.5 | installed (file dated 2026-08-13) and running, with its own `language_server_windows_x64.exe` [S-L05] | out of scope (D-01, F-01) |
| Gemini CLI | - | npm shim installed (`gemini`, `gemini.cmd`, `gemini.ps1` under `%APPDATA%\npm`) [S-L08] | out of scope (D-05); it shares `~/.gemini` (F-04) |

F-11 recorded the Gemini CLI succession as reported by T4 sources only; W2 confirmed it from vendor sources (H-AG-13, claim AG-04 below).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-02 | The app and agy share one agent core and sync preferences and permissions | 2.3.1 to 2.19.1 | A | S-715, S-703 | CUR | DOC |
| AG-03 | agy installs by script, separately from the app: on Windows in AppData\Local\agy\bin, on Unix in ~/.local/bin/agy | agy 1.2.14 | C | S-909 | CUR | DOC |
| AG-04 | The Gemini CLI stopped serving individual users (free, AI Pro, AI Ultra) on 2026-06-18; agy succeeds it and imports skills, MCP servers, agents and memory; enterprise licenses and paid API keys were not affected | 2026-06-18 | C | S-913, S-914 | CUR | DOC |

### 1.4 Superseded limitations

Limitations that were true before the reference and changed at or before it (sources.md section 7, Antigravity rows). Never presented as current limits. Every row is OBSOLETE (T1) in sources.md.

| limitation | true until | changed in | source |
|---|---|---|---|
| Antigravity: background tasks continue after an archive | before 2.3.0 | 2.3.0 | S-801 |
| Antigravity: custom agents do not inherit skills, rules and subagents | 2.8.1 | 2.9.1 | S-703 |
| Antigravity: a failing hook ends the session | 2.11.0 | 2.12.0 | S-801 |
| Antigravity: no Windows terminal sandbox | 2.15.0 | 2.15.1 | S-902 |
| Antigravity: rules share one context budget with skills, subagents and MCP tools | 2.16.0 | 2.17.0 | S-902 |
| Antigravity: agent frontmatter cannot declare hooks | 2.16.0 | 2.17.0 | S-703 |
| Antigravity: rewind leaves stale files | 2.16.0 | 2.17.0 | S-801 |
| Antigravity: edits to .git, .env and .vscode do not prompt | 2.17.0 | 2.18.1 | S-801 |
| Antigravity: custom agents ignore global rules | 2.18.1 | 2.19.1 | S-703 |
| Antigravity agy: headless runs leave daemon processes | before 1.2.9 | 1.2.9 | S-902 |
| Antigravity agy: agy does not see the agents of workspaces created in the app | 1.2.10 | 1.2.11 | S-703 |
| Antigravity agy: malformed `--json-schema` inputs silently become a string schema | before 1.2.14 | 1.2.14 | S-902 |
| Antigravity: custom hooks can be skipped at the end of a turn | before 2.5.0 | 2.5.0 | S-902 |

The 2.5.0 row was a Candidate until both W4 audits read the entry as a fix. Two W1 rows were removed by the planner: "no plan review policy before 2.17.0" (2.17.0 renamed it, it did not introduce it) and "no Git review pane before 2.14.0" (the first version is 2.10.0 or 2.14.0; sources differ).

## 2. Configuration surfaces

Files, locations, scope and discovery. Project configuration is in `.agents/`, the global set in `~/.gemini/config/`.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-05 | Project configuration lives in `.agents/` (`agents/`, `rules/`, `skills/`, `plugins/`, `hooks.json`, `mcp_config.json`); the global set lives in `~/.gemini/config/`; global rules also in `~/.gemini/GEMINI.md` and `~/.gemini/AGENTS.md`; shared by the app, agy and the IDE | 2.19.1 | A | S-701, S-706, S-707, S-708, S-709, S-710, S-903 | CUR | DOC |
| AG-06 | agy-only files: `~/.gemini/antigravity-cli/settings.json` (non-default values only), `keybindings.json`, `skills/`, `plugins/`; data folders `antigravity` (app), `antigravity-cli`, `antigravity-ide` | agy 1.2.14 | C | S-705, S-707, S-709, S-304 | CUR | DOC |
| AG-07 | `config.json` is read at startup; the docs do not state its path (locally `~/.gemini/config/config.json` exists) | 2.19.1 | A | S-715, S-703, S-L08 | CUR (path UNV) | DOC |
| AG-08 | GEMINI.md and AGENTS.md have the same function on every surface; rules files in `.agents/rules/*.md` and `~/.gemini/config/rules/*.md` take an activation mode (always_on, model_decision, glob, manual); at most 24 KB per file; global and always_on rules share a 20,000-token budget, beyond which the largest files become on-demand pointers; a more specific directory beats the global one | 2.17.0 to 2.19.1 | A | S-706, S-903, S-703 | CUR | DOC |

Hypothesis status after W2 (sources.md 5.2): H-AG-04 is CUR for `mcp_config.json` and UNV for the rest (`config.json` is read at startup, path unstated; `projects/<id>.json` not mentioned) [S-708, S-703]. H-AG-10 is CUR for agents and agy settings; the skills path was corrected to `~/.gemini/config/skills/` and `~/.gemini/antigravity-cli/skills/`, not `~/.gemini/skills` [S-701, S-705, S-904]. H-AG-09 is CUR for the same function of AGENTS.md and GEMINI.md [S-903].

F-04: `~/.gemini` is shared by Antigravity (`antigravity/`), Antigravity IDE (`antigravity-ide/`) and, by its file names, the Gemini CLI, whose npm shim is installed (root `settings.json`, `trustedFolders.json`, `GEMINI.md`, `oauth_creds.json`, `history/`, `tmp/`) [S-L08].

Names seen on this machine [S-L08]. Names only; no file was opened. Which product reads which file is not established locally (W1-C, question C4).

- `~/.gemini/`: `antigravity/`, `antigravity-backup/`, `antigravity-ide/`, `config/`, `history/`, `tmp/`, `GEMINI.md`, `google_accounts.json`, `oauth_creds.json`, `projects.json`, `settings.json`, `state.json`, `trustedFolders.json`.
- `~/.gemini/config/`: `config.json`, `mcp_config.json`, `projects/<uuid>.json` (6) and `projects/outside-of-project.json`, `plugins/` (android-cli-plugin, chrome-devtools-plugin, firebase, google-antigravity-sdk with a `SKILL.md`, modern-web-guidance-plugin with `gemini-extension.json` and `plugin.json`, science with `skills/` and `plugin.json`), `sidecars/`, `.migrated`.
- `~/.gemini/antigravity/`: `annotations/*.pbtxt`, `bin/` (`agentapi.bat`, `webm_encoder.exe`), `brain/<uuid>/`, `builtin/skills/`, `code_tracker/`, `context_state/`, `conversations/`, `crashes/`, `html_artifacts/`, `implicit/*.pb`, `knowledge/` (only `knowledge.lock`), `mcp/ado/`, `playground/`, `plugin_data/<plugin>/`, `agyhub_summaries_proto.pb`, `antigravity_state.pbtxt`, `browserAllowlist.txt`, `conversation_summaries.db`, `installation_id`, `user_settings.pb`.
- `~/.gemini/antigravity-ide/` (IDE state, out of scope): `bin/`, `builtin/`, `context_state/`, `implicit/`, `knowledge/`, `mcp/`, `browserAllowlist.txt`, `installation_id`, `mcp_config.json`, `user_settings.pb`.
- `%APPDATA%\Antigravity\`: VS Code-style user data (`User\settings.json`, `globalStorage\`, `workspaceStorage\`, `History\`, `snippets\`; logs such as `agent-window-console.log`, `artifacts.log`, `cloudcode.log`, `ls-main.log`, `terminal.log`) and `bin\agy-node.cmd`.
- `~/.antigravity/`: `extensions\` (VS Code extensions) and `argv.json`. `%LOCALAPPDATA%\Antigravity\bin\rg_embedded-*.exe`; `%LOCALAPPDATA%\Programs\Antigravity\resources\bin\` (`language_server.exe`, `webm_encoder.exe`).

Not documented:

- Saved workflows (the workflows page). Searched: antigravity.google/docs/workflows returned 404 (Q-17).
- `projects/<id>.json`, `user_settings.pb`, the app's `User/settings.json` and `sidecars/` as configuration; whether Gemini CLI or IDE settings change the app. Searched: settings (S-705) and agy overview (S-715) pages (Q-15).

## 3. Agent definition

A custom agent is one Markdown file with YAML frontmatter. The fields, the tool list, the model tier and the command policy are in the claims below; the turn cap is not documented.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-09 | A custom agent is a Markdown file with YAML frontmatter at `.agents/agents/<name>.md` or `.agents/agents/<name>/agent.md`, in `~/.gemini/config/agents/`, or in `plugins/<plugin>/agents/` | 2.19.1 | A | S-701, S-702, S-907 | CUR | DOC |
| AG-10 | Documented fields: `name` and `description` (required), `tools`, `mainAgent`, `subagent`, `model`, `commandExecutionPolicy` (off, auto, eager, sandbox; default sandbox), `mcpServers`, `skills` and `plugins`; the changelog adds `hooks` (2.17.0), `rules` (2.11.0), `inheritCustomizations` (2.9.1) and switching off default prompt sections and tools (2.15.0) | 2.9.1 to 2.19.1 | A | S-701, S-703 | CUR | DOC |
| AG-11 | `tools` lists the permitted tools; whether a tool outside it is blocked is not stated (a bad name may hang the child). A child inherits the parent's command prefixes, file scopes and sandbox, not its history; built-in subagents are research, browser and self | 2.19.1 | A | S-701 | CUR | DOC |
| AG-12 | A per-agent model is a tier (inherit, flash, pro), also selectable on `invoke_subagent`; the tier-to-model mapping is not stated | 2.19.1 | A | S-701 | CUR | DOC |
| AG-13 | No per-agent turn or step limit is documented | 2.19.1 | A | S-701, S-703 | CUR | ND |

Hypothesis status after W2 (sources.md 5.2): H-AG-08 (custom subagents are Markdown files with YAML frontmatter, `name` and `description` required) is CUR at 2.19.1, also in the folder form `<name>/agent.md` [S-701, S-702].

F-05: `scripts/agent_compiler.py --target antigravity` already emits `.gemini/compiled_subagents.json` (123 KB) from the unverified premise H-AG-01; if the premise fails, that artifact governs nothing. F-09 (revised after W2): Antigravity registers custom agents as Markdown files with YAML frontmatter in `.agents/agents/` or `~/.gemini/config/agents/` [S-701]; file-based registration replaces the premise behind `.gemini/compiled_subagents.json`.

Not documented:

- A per-agent turn or step cap; permissions beyond commandExecutionPolicy (not UNA: the nine-field table omits three fields the changelog added later). Searched: subagents page, all tabs (S-701), changelog (S-703) (Q-11).
- The syntax of the hooks, rules and inheritCustomizations fields; the agent-driven and agent-assisted modes (nearest: the Request Review and Turbo presets, the Plan Review Policy). Searched: S-701, S-703, S-705, S-711 (Q-12).
- The parameters of invoke_subagent and define_subagent; the names send_message and manage_subagents (seen only in a search excerpt). Searched: string check of S-701 (Q-13).
- ND claim of this section: AG-13.

## 4. Orchestration

Subagents run as asynchronous sessions started by `invoke_subagent`. No barrier and no join are documented (AG-19); in the app no typed result is documented (AG-20), while `agy -p` has `--json-schema` (AG-41).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-14 | `invoke_subagent` starts one concurrent asynchronous session per call, and several can run at once; `define_subagent` creates transient subagents | 2.19.1 | A | S-701 | CUR | DOC |
| AG-15 | Workspace modes: inherit (the parent's workspace), branch (a git worktree, cleaned up when the subagent is killed) and share (a shared directory); base branch, uncommitted files and merge-back are not documented | 2.19.1 | A | S-701 | CUR | DOC |
| AG-16 | Nesting depth is capped at 10 levels, which the docs call strictly enforced; the 2.1.4 changelog entry shows nested subagents in the overview pane and does not date the cap | 2.19.1 | A | S-701, S-703 | CUR | DOC-B |
| AG-17 | A subagent goes idle when done and sends a result message to its parent; any message re-awakens it; a killed subagent is gone for good; ids are conversation ids; the user can message a subagent with `@` (agy 1.2.9) or from the message box (2.19.1) | 2.19.1; agy 1.2.9 | A | S-701, S-702, S-703 | CUR | DOC |
| AG-18 | Cancelling: Stop Subagent in the app, k or Alt+J in agy; `/tasks` ends background shell tasks; a subagent's authorization requests reach the main UI, and `/agents` approves them | 2.19.1 | A | S-701, S-702, S-712 | CUR | DOC |
| AG-19 | No synchronization barrier and no join call are documented: children are asynchronous and report through an idle result message | 2.19.1 | A | S-701 | CUR | ND |
| AG-20 | Result messages in the app are free-form; no typed result envelope is documented | 2.19.1 | D | S-701 | CUR | ND |
| AG-21 | `send_message` is not named on any page W2 read (W1 had quoted it) | 2.19.1 | A | S-701 | UNV | - |
| AG-22 | Scheduled (cron) tasks exist in the app since 2.0; Antigravity 2.0 organizes work in Projects (the Agent Manager is the older model) | 2.0 to 2.19.1 | D | S-711, S-714 | CUR | DOC |
| AG-23 | Sidecars are background processes defined by `sidecar.json` in `~/.gemini/config/sidecars/<id>/` or in a plugin, with a command or a built-in cron schedule and a restart policy; off unless enabled in `~/.gemini/config/config.json`; a sidecar can use the agentapi CLI (new-conversation, send-message) | 2.19.1 | D | S-908 | CUR | DOC |

Hypothesis status after W2 (sources.md 5.2): H-AG-01 is CUR and its third clause (parallelism only when one call carries several entries) is REFUTED: each `invoke_subagent` call is one concurrent session, no single batched call is needed [S-701]. H-AG-02 is CUR for wake and cancel; `send_message` is UNV (claim AG-21) [S-701, S-702]. H-AG-06 is CUR: cron tasks, app only [S-711, S-714].

Harness-X primitives, native mapping (sources.md 9.3, Antigravity column, copied verbatim):

| Primitive | Antigravity (src, R1) |
|---|---|
| register_agent | `.md` in `.agents/agents/` or `~/.gemini/config/agents/`; `define_subagent` for transient agents (S-701, DOC) |
| spawn_isolated_worker | `invoke_subagent` with workspace branch, a git worktree (S-701, DOC) |
| dispatch_frontier | One `invoke_subagent` per ready task, running concurrently; no scheduler (S-701, DOC) |
| await_synchronization_barrier | None found (S-701, ND) |
| collect_contract_envelope | Free-form result message in the app; `agy -p --json-schema` headless (S-701, S-901, DOC) |
| enforce_circuit_breaker | Depth cap 10 (DOC-B), Stop Subagent or k (DOC), PreToolUse deny (DOC-B); no step or budget cap (S-701, S-707, S-712) |
| stream_ipc_events | Hook callbacks; `agy -p --output-format stream-json`; UI cards since 2.16.0 (S-707, S-901, S-703, DOC) |

Not documented:

- The parameters of invoke_subagent and define_subagent; the names send_message and manage_subagents (seen only in a search excerpt). Searched: string check of S-701 (Q-13).
- A cap on parallel agents; worktree base branch, uncommitted files and merge-back; how a parent waits. Searched: S-701, S-711, S-713 (Q-14).
- ND claims of this section: AG-19, AG-20. UNV claim: AG-21.

## 5. Model selection

The per-agent model tier (inherit, flash, pro) is claim AG-12 in section 3. The owner uses Google AI Pro (D-06), so the AI Pro entries of AG-24 apply.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-24 | Every plan has Gemini 3.8, 3.7 and 3.6 Flash and Gemini 3.1 Pro; Claude 5.5 Sonnet and Opus are on AI Pro (non-trial) and Ultra; Claude 4.6 is on Free/Plus and Pro until its removal on 2026-11-02; GPT-OSS-120b is on Free/Plus, Pro and Ultra; the AI Pro quota refreshes every five hours up to a weekly limit | 2.19.1 | A | S-704, S-713, S-916 | CUR | DOC |
| AG-25 | Reasoning effort (low, medium, high) per model: app 2.5.0 (2026-07-31); agy `--effort` since 1.2.11 (2026-09-25) | 2.5.0 to 2.19.1; agy 1.2.11 | A | S-703, S-902 | CUR | DOC |

Hypothesis status after W2 (sources.md 5.2): H-AG-11 is CUR, corrected: no 3.5 Flash; Claude 5.5 on Pro (non-trial) and Ultra; Claude 4.6 on Free/Plus and Pro until 2026-11-02 [S-704, S-713]. H-AG-07 is CUR: low, medium and high per model, from 2.5.0 and agy 1.2.11 [S-703, S-902].

Not documented:

- The flash and pro tier-to-model mapping; per-subagent effort; the GPT-OSS-120b removal note (three reads: two said no, one yes). Searched: models page (S-704) (Q-16).

## 6. Tools, permissions and sandbox

Permission rules and presets (AG-26 to AG-30), the terminal sandbox (AG-31), hooks (AG-32, AG-33) and admin policies (AG-34). The per-agent command policy field (`commandExecutionPolicy`) is in AG-10, section 3. The DOC-B tag means documented as blocking (`blocking per T1`), not observed.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-26 | Permission rules take the form action(target) for command, read_file, write_file, read_url, execute_url, mcp and unsandboxed (an `unsandboxed(...)` rule lets a command leave the sandbox with no prompt); conflicting rules are evaluated strictly as Deny > Ask > Allow; configured allow, deny and ask rules are layered on top of the preset and always take precedence | 2.19.1 | A | S-802, S-803 (unsandboxed per the W4-R2 re-read of S-802) | CUR | DOC-B |
| AG-27 | App presets on macOS and Linux: Default (sandbox on; in-sandbox commands run unprompted, others ask), Request Review (sandbox off; every terminal command asks), Turbo (no sandbox, no prompts). On Windows (the previous settings system): Request Review, Proceed in Sandbox and Always Proceed, with the deny list applied | 2.19.1 | D | S-803 | CUR | DOC-B |
| AG-28 | agy `toolPermission` values: request-review (default; asks before write, shell and web tools), proceed-in-sandbox, strict, always-proceed; rules in `~/.gemini/antigravity-cli/settings.json`; a `--dangerously-skip-permissions` flag exists | agy 1.2.14 | C | S-804, S-809 | CUR | DOC-B |
| AG-29 | agy `artifactReviewPolicy`: asks-for-review (default), agent-decides, always-proceed | agy 1.2.14 | C | S-804 | CUR | DOC-B |
| AG-30 | URL, MCP and outside-workspace file actions ask by default (Turbo allows them); on Windows every terminal command asks by default; agy `allowNonWorkspaceAccess` is off by default; since 2.18.1 edits to .git, .env and .vscode prompt | 2.18.1 to 2.19.1 | A | S-802, S-804, S-801 (the Windows default per the W4-R2 re-read of S-802) | CUR | DOC-B |
| AG-31 | The terminal sandbox limits network access to approved domains and blocks sensitive files such as `~/.ssh` and `.env`; it is on by default on macOS and Linux, where the updated permission system runs; on Windows the app keeps the previous behaviour and the sandbox exists since 2.15.1 as a preview, opt-in; leaving the sandbox asks unless a `command` or `unsandboxed` rule covers the command; agy has a `--sandbox` flag, and the docs state the `enableTerminalSandbox` default inconsistently (the W4-R2 re-read found false) | 2.15.1 to 2.19.1 | A | S-805, S-801, S-902 | CUR | DOC-B |
| AG-32 | Hook events: PreToolUse, PostToolUse, PreInvocation, PostInvocation, Stop; configured in `.agents/hooks.json`, `~/.gemini/config/hooks.json`, agy `settings.json`, or agent frontmatter (2.17.0); a `timeout` field in seconds, 30 by default | 2.17.0 to 2.19.1 | A | S-707, S-806, S-801 | CUR | DOC |
| AG-33 | A PreToolUse hook can return deny (blocks), allow, ask (which honours cached Always Allow approvals), force_ask (which asks even when an approval is cached) or deny_unless_prior_grant; a Stop hook can refuse the stop, but is cut off after repeated blocks (2.6.0); since 2.12.0 a failing hook is reported and the turn continues | 2.12.0 to 2.19.1 | A | S-806, S-801 (ask and force_ask caching per the W4-R2 re-read of S-806) | CUR | DOC-B |
| AG-34 | Admin policies cover browser and MCP allowlists and permission thresholds (2.5.0, Gemini Enterprise); no page lists which settings an admin can lock | 2.5.0 to 2.19.1 | D | S-801 | CUR | DOC |
| AG-50 | Since 2.5.0 an approved permission is remembered for the rest of the conversation | 2.5.0 to 2.19.1 | D | S-902 | CUR | DOC |
| AG-52 | File permission rules (read_file, write_file) cover the file tools only, not files a terminal command touches; the sandbox mounts the project folders read-write; the app's permission rules live in Settings, per user with per-project overrides | 2.19.1 | A | S-802, S-805, S-803 (per the W4-R2 re-read) | CUR | DOC |

Hypothesis status after W2 (sources.md 5.2): H-AG-03 is CUR for agy: the four names (request-review, proceed-in-sandbox, strict, always-proceed) are agy `toolPermission` values and the Windows app offers three of them as presets; W1 had not found them [S-804, S-809]. H-AG-12 is CUR for 2.0, 2.6.0, 2.12.0 and 2.17.0; custom hooks in 2.5.0 is corrected: hooks exist since 2.0, and 2.5.0 fixed custom hooks that were skipped at the end of a turn [S-806, S-801, S-902]. H-AG-14 is CUR, corrected: the Windows sandbox arrived in 2.15.1, a preview, opt-in [S-902, S-805].

F-16 (Antigravity part): Antigravity's Windows sandbox is a preview, opt-in, since 2.15.1 [S-902, S-805]. F-17 (Antigravity part): since 2.12.0 a failing hook is reported and the turn continues [S-801]; a red line carried by a hook depends on the hook itself being robust. F-23 (revised): hooks, instruction rules and agent files live in the workspace `.agents/`, which the out-of-scope IDE also reads (AG-05). In the app's Default and Turbo presets, file-tool edits of them do not prompt; only .git, .env and .vscode edits do (AG-30). Request Review, agy request-review or a write_file Ask or Deny rule can cover them (AG-27, AG-28, AG-26), but the user can change any of these, and admin policies belong to Gemini Enterprise (AG-34) while the owner is on AI Pro (D-06): no host lock protects the files that carry the red lines [S-701, S-707, S-801, S-802].

Not documented:

- The Off and Auto terminal policy values reported in W1. Searched: settings, agent-settings and permissions pages; a search for "Off Auto Turbo" (Q-18).
- The presets agent-driven, agent-assisted, review-driven and custom reported in W1. Searched: the same pages and artifact-review (S-808) (Q-19).
- A hook allow against a Deny rule or Turbo; non-zero exit codes and bad JSON from a hook; the cap on Stop blocks. Searched: hooks page (S-806), three reads (Q-20).
- Which settings an admin can lock, and whether a user can override them. Searched: enterprise, permissions and settings pages (Q-21).
- The Windows sandbox technology; the "2.10.0 improved sandbox" entry (no such entry exists). Searched: sandbox page (S-805), changelog (S-902) (Q-22).

## 7. Human in the loop

Plan mode, plan review, undo and the user's notifications. The artifact review policy and its default are claim AG-29 in section 6; the authorization requests of subagents are in AG-18, section 4.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-35 | `/plan` explores without writing and drafts a plan the user can comment on, edit and proceed with; the Plan Review Policy (named so since 2.17.0) reviews every plan, only when worthwhile, or skips review | 2.17.0 to 2.19.1 | A | S-807, S-801 | CUR | DOC-B when set to review every plan |
| AG-36 | In agy, plan mode only prepends a prefix to the prompt | agy 1.2.14 | C | S-809 | CUR (contested: the W4-R2 re-read reports read-only tools, UNV) | INS |
| AG-37 | Comments on artifacts reach the model (2.9.1); a Git Review pane offers diff, stage and commit (first version 2.10.0 or 2.14.0), and no agent commit tool is documented; Confirm Undo can revert the conversation only (2.19.1); subagent prompts bubble up to the main UI; a push notification tells the user when agents need input (2.9.1) | 2.9.1 to 2.19.1 | D | S-801, S-811 | CUR | DOC |
| AG-49 | agy execution modes: default pauses for interactive diff review before modifying or creating files; accept-edits approves file edits and creations automatically; plan prepends the `/plan` prefix; Shift+Tab cycles them | agy 1.2.14 | C | S-809 | CUR | DOC-B |
| AG-51 | The app's artifact review policy offers Request review (recommended) and Always proceed, with no default stated; under Request review the agent halts and requests explicit approval before proceeding with proposed changes; plan approval follows this policy | 2.19.1 | D | S-808, S-807 | CUR | DOC-B |

Not documented:

- The limits of undo; the default of the app's artifact review policy, which governs plan approval (AG-51; the agy default, asks-for-review, is AG-29). Searched: plan page (S-807), artifact-review page (S-808), changelog, cli/conversations (Q-23).

## 8. Context and knowledge

Skills and the knowledge gap. Rules, their activation modes and their 20,000-token budget are claim AG-08 in section 2; custom agents can inherit skills, rules and subagents (`inheritCustomizations`, 2.9.1, in AG-10, section 3); a child does not inherit its parent's history (AG-11, section 3).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-38 | Skills: `.agents/skills/<name>/SKILL.md` (legacy `.agent/skills`), `~/.gemini/config/skills/`, `~/.gemini/antigravity-cli/skills/` and plugin skills; `description` required, `name` optional; optional `scripts/`, `examples/`, `resources/`; progressive disclosure; `/<skill-name>` invokes a skill; `/learn` turns feedback into rules or skills | 2.19.1 | A | S-904, S-917, S-709 | CUR | DOC |
| AG-39 | Knowledge items, the context window size and compaction are not documented on the pages read (the knowledge page returns 404) | 2.19.1 | A | S-904, S-705 | CUR | ND |

Not documented:

- Knowledge items (creation, scope, use), the context window and compaction. Searched: /docs/knowledge returned 404; /docs/agent names Knowledge only; /docs/settings places items in ~/.gemini/antigravity-ide/, which conflicts with the local ~/.gemini/antigravity/knowledge/ (UNV); the models page gives no sizes; three searches (Q-25).
- ND claim of this section: AG-39.

## 9. Isolation and state

Worktrees and persistence. The subagent workspace modes (inherit, branch, share) are claim AG-15 in section 4; conversation ids and killed-subagent behaviour are in AG-17; resume of an agy conversation is `-c`/`--conversation` in AG-41, section 10; undo is in AG-37, section 7. Persistence folder names seen locally, names only and without established semantics [S-L08]: `~/.gemini/antigravity/conversations/`, `brain/<uuid>/`, `code_tracker/`, `context_state/` and `conversation_summaries.db`.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-40 | Worktrees are native since 2.0, with a Local or New Worktree selector; the main agent creates and cleans subagent worktrees; archiving stops background tasks (2.3.0); base branch, uncommitted files and merge-back are not documented | 2.0 to 2.19.1 | D | S-810, S-811, S-812, S-801 | CUR | DOC |

Not documented:

- Worktree base branch, uncommitted files, merge-back and conversation worktree cleanup. Searched: projects (S-810), subagents (S-811), launch blog (S-812) (Q-24).

## 10. Headless and programmatic execution

The headless surface is agy (code C). The app has no headless claim in this file. The SDK runs on the same runtime as the app and agy.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-41 | `agy -p` (`--print`, `--prompt`) runs one prompt non-interactively; `--output-format` text, json or stream-json; `--input-format` text or stream-json; `--json-schema` (result in structured_output; since 1.2.14 malformed schemas, bare type names, missing schema files and schemas not rooted in an object fail at startup instead of becoming a string schema, while the headless page accepts a primitive type name, E-4; what happens when the output fails the schema is not stated); `--print-timeout` (5 minutes by default; its effect on the run is not stated); `--model`, `--effort`, `--agent`, `-c`/`--conversation`, `--sandbox`; exit 0 on success; 1 on error, including an unknown model; 2 for control events and slash commands the CLI handles; non-zero when cancelled, interrupted or ending with no response; json carries status, response and error | agy 1.2.14 | C | S-901, S-902 (exit codes per the W4-R2 re-read of S-901) | CUR | DOC |
| AG-42 | An unattended agy run soft-denies tools that need approval: the run continues, exits 0 and logs to stderr; `permissions.allow` in settings or `--dangerously-skip-permissions` allows them | agy 1.2.14 | C | S-901 | CUR | DOC-B |
| AG-43 | Headless agy uses the cached keyring login, and a CI run without it exits with an auth error; the API-key route is `GEMINI_API_KEY` with modelProvider "gemini" | agy 1.2.14 | C | S-901, S-909 | CUR | DOC |
| AG-44 | The Antigravity SDK is a Python package (google-antigravity, installed with pip) whose Agent class runs agents and subagents with tools, policies, hooks, MCP, local models and structured output, on the same runtime as the app and agy | SDK | - | S-911, S-912 | CUR | DOC |

F-19: the Antigravity headless surface agy is not installed on this machine (`%LOCALAPPDATA%\agy\bin` is absent; read under R4 for the surface D-05 added), and its headless mode uses the cached keyring login, with `GEMINI_API_KEY` as the API-key route [S-901, S-909].

Not documented:

- What bin/agy-node.cmd is; agy --version and its update command. Searched: agy install (S-909), cli/reference, agy overview (S-715); the exit codes were settled by the W4-R2 re-read of S-901 (AG-41; Q-26).
- agentapi outside sidecars. Searched: sidecars page (S-908), the SDK post (S-912), one search (Q-27).

## 11. Observability and cost control

Credits and telemetry (AG-45) and the run limit (AG-46). Per-tool events come from hooks (AG-32, section 6) and the machine-readable stream from `--output-format stream-json` (AG-41, section 10). Log files with the names `agent-window-console.log`, `artifacts.log`, `cloudcode.log`, `ls-main.log` and `terminal.log` exist under `%APPDATA%\Antigravity\` [S-L08]; claim AG-45 states that no log path is documented.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-45 | AI credits cover overage beyond the quota (`useG1Credits`: Never or Always); `/credits`, `/usage` and a status-line credit count; `enableTelemetry` shares interactions for model improvement; no per-agent usage, spend cap or log path is documented | agy 1.2.14 | A | S-915, S-910, S-916 | CUR | DOC |
| AG-46 | No per-run token or cost cap is documented; `--print-timeout` is the only run limit in agy | agy 1.2.14 | C | S-901, S-915 | CUR | ND |

Not documented:

- A per-run token or cost cap, and per-agent usage, a spend cap or a log path (AG-45, AG-46). Searched: S-901 and S-915, the sources of AG-46; sources.md holds no separate W2 search row for this section.

## 12. Extensions

MCP (AG-47) and plugins (AG-48). Skills are claim AG-38 in section 8. The slash commands named in the claims are `/plan` (AG-35), `/tasks` and `/agents` (AG-18), `/learn` and `/<skill-name>` (AG-38), `/credits` and `/usage` (AG-45).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-47 | MCP: `~/.gemini/config/mcp_config.json` (global) and `.agents/mcp_config.json` (workspace); `mcpServers` entries take command or serverUrl, args, env, cwd, headers, oauth, disabled and disabledTools | 2.19.1 | A | S-905, S-708 | CUR | DOC |
| AG-48 | Plugins: `plugin.json` (`name` required in agy) plus optional `mcp_config.json`, `hooks.json`, `skills/`, `agents/`, `rules/`; agy plugin install, list, enable, disable, uninstall; `.agents/plugins/` (workspace) and `~/.gemini/config/plugins/` (global); the app's Customizations tab (2.18.1); agy plugins start disabled | 2.18.1 to 2.19.1 | A | S-906, S-710, S-902 | CUR | DOC |

Not documented:

- An MCP store; gemini-extension.json compatibility; user-defined slash commands; sidecars in agy. Searched: mcp (S-905), plugins?tab=cli (S-906), slash-commands (S-917) (Q-28).

## 13. Current limits and open questions

### 13.1 Current limits

Each row is a limit stated by a CUR claim, by an ND claim, or by findings F-16 to F-19 and F-23, with its version range and surface (A = app and agy, D = app, C = agy). R1 is the level of the cited mechanism where the limit is a mechanism that blocks (DOC-B means documented as blocking, not observed); '-' where the limit is the absence or the release of a block.

| limit | versions | surface | basis | R1 |
|---|---|---|---|---|
| No per-agent turn or step limit is documented | 2.19.1 | A | AG-13 | ND |
| No synchronization barrier and no join call are documented; children report through an idle result message | 2.19.1 | A | AG-19 | ND |
| Result messages in the app are free-form; no typed result envelope is documented | 2.19.1 | D | AG-20 | ND |
| Knowledge items, the context window size and compaction are not documented | 2.19.1 | A | AG-39 | ND |
| No per-run token or cost cap is documented; `--print-timeout` is the only run limit in agy | agy 1.2.14 | C | AG-46 | ND |
| No detection of no progress or of oscillation (sources.md 9.4 MP4: none found) | 2.19.1; agy 1.2.14 | A | F-18 | ND |
| Nesting depth is capped at 10 levels, which the docs call strictly enforced | 2.19.1 | A | AG-16 | DOC-B |
| Whether a tool outside `tools` is blocked is not stated (a bad name may hang the child) | 2.19.1 | A | AG-11 | - |
| The flash and pro tier-to-model mapping is not stated | 2.19.1 | A | AG-12 | - |
| Subagent workspace: base branch, uncommitted files and merge-back are not documented; inherit and share are not isolated (sources.md 9.4 MP9) | 2.19.1 | A | AG-15 | - |
| Turbo (macOS, Linux) runs with no sandbox and no prompts, though configured rules still take precedence (AG-26); on Windows Always Proceed applies the deny list; agy always-proceed is a `toolPermission` value (sources.md 9.4 MP8) | 2.19.1; agy 1.2.14 | A | AG-26, AG-27, AG-28 | - |
| On Windows the terminal sandbox is a preview, opt-in, since 2.15.1, and the app keeps the previous permission behaviour; the docs state the `enableTerminalSandbox` default inconsistently; the sandbox technology is not documented | 2.15.1 to 2.19.1 | A | AG-31, F-16 | - |
| A failing hook is reported and the turn continues (hooks fail open); a red line carried by a hook depends on the hook being robust | 2.12.0 to 2.19.1 | A | AG-33, F-17 | - |
| A Stop hook that keeps blocking is cut off after repeated blocks | 2.6.0 to 2.19.1 | A | AG-33 | - |
| Hooks time out after 30 seconds by default (a `timeout` field) | 2.17.0 to 2.19.1 | A | AG-32 | DOC |
| No page lists which settings an admin can lock; admin policies are stated for Gemini Enterprise | 2.5.0 to 2.19.1 | D | AG-34 | - |
| In agy, plan mode only prepends a prefix to the prompt (the W4-R2 re-read reports read-only tools, UNV) | agy 1.2.14 | C | AG-36 | INS |
| No agent commit tool is documented (the Git Review pane offers diff, stage and commit to the user) | 2.10.0 or 2.14.0 to 2.19.1 | D | AG-37 | - |
| An unattended agy run soft-denies tools that need approval: the run continues, exits 0 and logs to stderr | agy 1.2.14 | C | AG-42 | DOC-B |
| Headless agy uses the cached keyring login, and a CI run without it exits with an auth error; the documented alternative is `GEMINI_API_KEY` | agy 1.2.14 | C | AG-43, F-19 | DOC |
| agy 1.2.14 is not installed on this machine, so no agy behaviour was read locally | agy 1.2.14 | C | F-19 | - |
| Workspace hooks, instruction rules and agent files in `.agents/` have no documented protection against the agent's own edits; admin locks are Gemini Enterprise only, and the owner is on AI Pro | 2.19.1 | A | F-23, AG-30, AG-34 | - |
| What `agy -p` does when the output fails `--json-schema`, and what `--print-timeout` does to the run, are not stated | agy 1.2.14 | C | AG-41 | - |
| An approved permission is remembered for the rest of the conversation (2.5.0), and a hook `ask` honours cached approvals; only `force_ask` asks again | 2.5.0 to 2.19.1 | A | AG-50, AG-33 | - |
| agy accept-edits mode approves file edits and creations automatically (interactive agy, C-2) | agy 1.2.14 | C | AG-49 | - |
| Past the 20,000-token rules budget, the largest rule files become on-demand pointers | 2.17.0 to 2.19.1 | A | AG-08 | - |
| File permission rules cover the file tools only, and the sandbox mounts the project read-write | 2.19.1 | A | AG-52 | - |
| An `unsandboxed(...)` rule lets a command leave the sandbox with no prompt | 2.19.1 | A | AG-26, AG-31 | - |
| Model availability depends on the plan (Claude 5.5 only on AI Pro non-trial and Ultra; Claude 4.6 removed on 2026-11-02); the AI Pro quota refreshes every five hours up to a weekly limit | 2.19.1 | A | AG-24 | DOC |

### 13.2 Open questions

UNV claims and partial UNV:

- AG-21 (UNV): `send_message` is not named on any page W2 read (W1 had quoted it). Same as H-AG-02, send_message UNV.
- AG-07 (R2 "CUR (path UNV)"): the path of `config.json` is not stated in the docs. Same as H-AG-04, rest UNV (`projects/<id>.json` not mentioned).
- H-AG-09: the wording "cross-tool format" for AGENTS.md is UNV (no Google page calls it that); the same function as GEMINI.md is CUR (AG-08).
- Knowledge location: /docs/settings places knowledge items in `~/.gemini/antigravity-ide/`, which conflicts with the local `~/.gemini/antigravity/knowledge/` (UNV).
- Which product reads which local file under `~/.gemini` is not established (names only, S-L08; W1-C question C4).
- agy 1.2.14 has not been observed here (F-19), and nothing was observed in Phase 1 (R1.1).
- AG-35's Plan Review Policy and the app's artifact review policy are probably one setting: the plan page says plan approval uses the project's artifact review policy (S-807). Its values differ by surface: the app offers Request review (recommended) and Always proceed with no stated default (AG-51); agy has asks-for-review (default), agent-decides and always-proceed (AG-29). That the app inherits the agy default through the sync of AG-02 is an inference (UNV). PH-3 counts one gate.
- AG-36: the W2 read of S-809 says agy plan mode prepends the `/plan` prefix; the W4-R2 re-read reports read-only tools and an outline for approval (UNV until re-read).
- E-4 (F-29): the headless page accepts a primitive type name for `--json-schema`, while the 1.2.14 changelog rejects bare type names. Planner's resolution, pending the owner: object-rooted schemas only.
- C-2: whether the interactive agy TUI is in scope with headless agy (D-05).

ND claims: AG-13, AG-19, AG-20, AG-39, AG-46; and the native gap F-18 (no detection of no progress or oscillation).

Not-documented items, by section (the searches are in each section):

1. Section 2: the saved workflows page (404).
2. Section 2: `projects/<id>.json`, `user_settings.pb`, the app's `User/settings.json` and `sidecars/` as configuration; whether Gemini CLI or IDE settings change the app.
3. Section 3: a per-agent turn or step cap; permissions beyond commandExecutionPolicy.
4. Section 3: the syntax of the hooks, rules and inheritCustomizations fields; the agent-driven and agent-assisted modes.
5. Sections 3 and 4: the parameters of invoke_subagent and define_subagent; the names send_message and manage_subagents.
6. Section 4: a cap on parallel agents; worktree base branch, uncommitted files and merge-back; how a parent waits.
7. Section 5: the flash and pro tier-to-model mapping; per-subagent effort; the GPT-OSS-120b removal note (three reads: two said no, one yes).
8. Section 6: the Off and Auto terminal policy values reported in W1.
9. Section 6: the presets agent-driven, agent-assisted, review-driven and custom reported in W1.
10. Section 6: a hook allow against a Deny rule or Turbo; non-zero exit codes and bad JSON from a hook; the cap on Stop blocks.
11. Section 6: which settings an admin can lock, and whether a user can override them.
12. Section 6: the Windows sandbox technology; the "2.10.0 improved sandbox" entry (no such entry exists).
13. Section 7: the limits of undo; the Plan Review Policy default if it is not `artifactReviewPolicy`.
14. Section 8: knowledge items (creation, scope, use), the context window and compaction.
15. Section 9: worktree base branch, uncommitted files, merge-back and conversation worktree cleanup.
16. Section 10: what bin/agy-node.cmd is; agy --version and its update command; exit codes beyond 0 and 1.
17. Section 10: agentapi outside sidecars.
18. Section 11: a per-run token or cost cap; per-agent usage, a spend cap and a log path.
19. Section 12: an MCP store; gemini-extension.json compatibility; user-defined slash commands; sidecars in agy.

Rows of section 14 whose first level is ND cite their search in the R1 or gap cell. Rows that no W2 question covered are coded "not researched" (sources.md 4.1): P-2, G-2, SPEC-02 s3, SPEC-03 s2, SPEC-04 s3 and INV-SEC-03.

## 14. Mapping to the repository's principles

How to read the table. These rules are shared with the Claude Code specification and were revised in W4 after the audits.

- Mechanism: the claim ids of section 9.2 (AG-nn) and, where named, mapping items of sources.md 9.4 (MPn). A claim named only as context does not carry the row's R1.
- Min version: the highest of the lower bounds in the versions fields of the claims that carry the row's R1 (D-07). A claim that states only the reference contributes the reference itself (2.19.1, or agy 1.2.14), because its first version is not stated; where clauses or surfaces differ, a bound per clause or surface follows.
- Surface codes: A = the app and agy, D = the agent app, C = agy; a comma joins codes.
- R1 is stated for the principle's defining property: per surface or clause, the strongest mechanism that covers it. Where coverage differs by surface or clause, the cell splits, the weakest level first, and the tally at the end counts that first level. Order: DOC-B, DOC, INS, then UNA and ND (no mechanism), then "not researched" (no W2 question covered the row's defining property; sources.md 4.1). An uncovered clause of the defining property is ND where a W2 search covered it and "not researched" otherwise; logic the repository supplies (a check script, a report format, an oracle) is not a harness clause and stays in the gap. No row is observed (R1.1).
- Approvals: a prompt is a stop, DOC-B where it is documented as blocking. Turbo and Always Proceed drop the preset's prompts, configured rules still take precedence (AG-26), and whether a hook allow overrides an Ask rule is not documented (Q-20). A hook `ask` honours cached approvals; only `force_ask` asks again (AG-33).
- AG-35 carries two levels: the `/plan` clause is DOC and the review-halt clause (Plan Review Policy set to review every plan) is DOC-B. The app's artifact review policy (AG-51) and AG-35's Plan Review Policy are probably one setting (13.2), so a row counts one gate; agy's `artifactReviewPolicy` is AG-29.
- Gap: facts only, what the native mechanism does not cover. Design choices belong to Phase 2.

| id | principle | native mechanism (claim ids) | min version | surface | R1 | evidence (S-ids) | gap |
|---|---|---|---|---|---|---|---|
| P-1 | context/ is ground truth, read-only for agents during a run | AG-26 (a write_file deny rule; rules take precedence over every preset), AG-52 (file rules cover the file tools only) | 2.19.1 | A | UNA (writes by shell commands to workspace files: file rules cover the file tools only, and the sandbox mounts the project read-write, AG-52); DOC-B (file tools: a write_file deny, AG-26) | S-802, S-803, S-805 | The target syntax for a path is not in the claims; command rules match commands, not the files they touch; a red line carried by a workspace hook has no host lock (F-23); a failing PreToolUse hook lets the turn continue (AG-33) |
| P-2 | skills are atomic, self-contained packages with no cross-skill dependency | AG-38 (a skill is a folder `.agents/skills/<name>/SKILL.md`; progressive disclosure) | 2.19.1 | A | not researched (a cross-skill dependency check; sources.md 4.1); DOC (skill folders: AG-38) | S-904, S-917, S-709 | Atomicity is a repository rule; no W2 question asked whether the harness checks dependencies between skills |
| P-3 | agents compose skills and declare their tools, model and limits | AG-10 (`tools`, `model`, `skills`, `plugins`, `commandExecutionPolicy`), AG-11 (`tools` list), AG-12 (model tier) | 2.19.1 | A | ND (a per-agent turn or step limit, AG-13, Q-11; a per-agent budget, AG-46); DOC (tools, model and command policy: AG-10, AG-11, AG-12) | S-701, S-703, S-901, S-915 | Whether a tool outside `tools` is blocked is not stated (AG-11); the model is a tier (inherit, flash, pro) and the tier-to-model mapping is not stated (AG-12) |
| P-4 | workflows are gated multi-agent orchestrations | AG-14 (one `invoke_subagent` per task, concurrent); gates: AG-51 (the app halts under Request review), AG-29 (agy), AG-33 (PreToolUse ask, force_ask) | 2.19.1 | A | ND (a workflow construct: /docs/workflows returned 404, Q-17; a barrier or join, AG-19); DOC (orchestration: AG-14); DOC-B (gates: AG-51, AG-29, AG-33) | S-701, S-804, S-808, S-806, S-801 | No claim ties a gate to a step of an orchestration; AG-29 and AG-35 are probably one setting (13.2) |
| PH-1 | DISCOVERY is read-only | AG-35 (`/plan` explores without writing), AG-49 (the agy default mode pauses for diff review before writes), AG-36 (agy plan mode prefix) | 2.17.0; agy 1.2.14 | A | DOC (the app: `/plan` explores without writing, and no claim says it blocks writes, AG-35); DOC-B (interactive agy, C-2: the default mode pauses for diff review before modifying or creating files, AG-49) | S-807, S-801, S-809 | In agy, plan mode only prepends a prefix to the prompt (AG-36, INS); the Request Review preset asks before every terminal command (AG-27) |
| PH-2 | MANIFEST: an explicit plan of intended changes | AG-35 (`/plan` drafts a plan the user can comment on, edit and proceed with), AG-37 (comments on artifacts reach the model) | 2.17.0 | A | DOC (AG-35, AG-37) | S-807, S-801, S-811 | No claim states a format for the plan or a link between the plan and later tool calls; in agy plan mode is a prompt prefix (AG-36, INS) |
| PH-3 | HUMAN GATE: a hard stop until a human approves, edits or rejects the manifest | AG-51 and AG-35 (the app halts under Request review; plan approval follows the artifact review policy), AG-29 (agy `artifactReviewPolicy`), AG-27 (Request Review preset), AG-18 and AG-37 (requests and prompts reach the main UI) | 2.19.1; agy 1.2.14 | A | DOC (a person at the gate: requests and prompts reach the main UI, AG-18, AG-37); DOC-B (the halt: AG-51, AG-35; agy: AG-29) | S-807, S-801, S-808, S-804, S-803, S-701, S-702, S-712, S-811 | The app's artifact review policy states no default (AG-51); agy defaults to asks-for-review and accepts agent-decides and always-proceed (AG-29); one setting, one gate (13.2); Turbo and Always Proceed drop the preset's prompts (AG-27, AG-28); a reject outcome is not described; an unattended agy run soft-denies and continues (AG-42) |
| PH-4 | IMPLEMENTATION strictly against the approved manifest | AG-10 and AG-11 (`tools` list per agent), AG-26 (permission rules), AG-33 (PreToolUse deny) | 2.19.1 | A | ND (binding the run's actions to the approved plan: not stated in the pages read for MP1, MP7, MP8 and MP10; protection of the workspace hooks and agent files, F-23); DOC-B (rules and hook denies: AG-26, AG-33) | S-701, S-703, S-802, S-803, S-806, S-801, S-707 | Whether a tool outside `tools` is blocked is not stated (AG-11); a failing hook is reported and the turn continues (AG-33) |
| PH-5 | SELF-REVIEW and HANDOFF | AG-33 (a Stop hook can refuse the stop), AG-32 (Stop and PostInvocation events), AG-17 (an idle subagent sends a result message) | 2.12.0 | A | DOC-B (a Stop hook can refuse the stop: AG-33) | S-806, S-801, S-707, S-701, S-702, S-703 | A Stop hook is cut off after repeated blocks and a failing hook lets the turn continue (AG-33); the cap on Stop blocks is not documented (Q-20); result messages in the app are free-form (AG-20); no claim describes a handoff report format |
| EC-1 | max_iterations: a hard cap on loop count | none; AG-13 states that no per-agent turn or step limit is documented | - | A | ND (AG-13, Q-11) | S-701, S-703 | Only the nesting depth cap of 10 (AG-16) and the agy `--print-timeout`, a time limit whose effect on the run is not stated (AG-41), exist; neither counts loops |
| EC-2 | no_progress: N iterations without measurable improvement | none (sources.md 9.4 MP4; F-18) | - | A | ND (sources.md 9.4 MP4) | - | No detection of no progress is documented; the breakers present are the depth cap of 10 (AG-16), a manual stop (AG-18) and a PreToolUse deny (AG-33) |
| EC-3 | oscillation: the loop revisits earlier states | none (sources.md 9.4 MP4; F-18) | - | A | ND (sources.md 9.4 MP4) | - | No detection of revisited states is documented; the breakers present are the depth cap of 10 (AG-16), a manual stop (AG-18) and a PreToolUse deny (AG-33) |
| EC-4 | budget: a token, time or cost ceiling | AG-41 (`--print-timeout`, 5 minutes by default) | agy 1.2.14 | C; D | ND (a token or cost cap on any surface, AG-46, MP3; a time cap in the app, MP3); DOC (agy: `--print-timeout`, whose effect on the run is not stated, AG-41) | S-901, S-902, S-915 | `--print-timeout` is the only run limit in agy (AG-46); credits cover overage beyond the quota and no spend cap is documented (AG-45) |
| EC-5 | success_predicate: stop when the goal is verifiably met | AG-33 (a Stop hook can refuse the stop) | 2.12.0 | A | DOC-B (AG-33) | S-806, S-801 | A Stop hook is cut off after repeated blocks and a failing hook is reported and the turn continues (AG-33); the cap on Stop blocks and the inputs a Stop hook receives are not in sources.md; no native success predicate exists beyond the hook's decision |
| EC-6 | escalation_trigger: hand a condition to a human | AG-33 (PreToolUse ask, force_ask), AG-18 and AG-37 (requests and prompts reach the main UI; push notification when agents need input) | 2.19.1 | A | DOC (delivery to a person: AG-18, AG-37); DOC-B (trigger: a PreToolUse force_ask, which asks even when an approval is cached, AG-33) | S-806, S-801, S-701, S-702, S-712, S-811 | The trigger condition must be written as a hook or a rule; no detection of no progress or of oscillation exists to trigger an escalation (F-18); an unattended agy run soft-denies instead of escalating (AG-42); the push notification is documented for the app only (AG-37); a hook `ask` honours cached approvals (AG-33, AG-50) |
| G-1 | approval before any irreversible action (commit, push, deletion, external transmission) | AG-26 (Ask rules over every preset), AG-27 (Request Review: every terminal command asks), AG-28 (agy request-review asks before write, shell and web tools), AG-30 (URL, MCP and outside-workspace file actions ask by default; .git, .env and .vscode edits prompt), AG-33 (PreToolUse ask, force_ask) | 2.19.1; agy 1.2.14 | A | ND (a host lock on the workspace hooks and agent files: none on AI Pro, F-23, Q-21); DOC-B (Ask rules, Request Review and the default asks: AG-26, AG-27, AG-28, AG-30, AG-33) | S-802, S-803, S-804, S-809, S-801, S-806, S-701, S-707 | Whether a hook allow overrides an Ask rule was not researched (Q-20 asked about Deny rules and Turbo); a hook `ask` honours cached approvals, so the stop is `force_ask` (AG-33); Classification is by action type (command, read_file, write_file, read_url, execute_url, mcp), not by reversibility; Turbo and Always Proceed drop the preset's prompts (AG-27, AG-28); an unattended agy run soft-denies and continues with exit 0 unless `permissions.allow` or `--dangerously-skip-permissions` allows the tool (AG-42); no agent commit tool is documented (AG-37) |
| G-2 | an approval is bound to the content it approves | none researched; nearest: AG-50 (an approved permission is remembered for the rest of the conversation), AG-33 (deny_unless_prior_grant), AG-51 and AG-35 (review halt; a plan can be edited) | - | A | not researched (sources.md 4.1) | S-902, S-806, S-808, S-807 (context only) | Since 2.5.0 an approved permission is remembered for the rest of the conversation (AG-50), so one approval covers later calls; a hook can return deny_unless_prior_grant (AG-33); no claim says an approval is bound to the reviewed content |
| G-3 | a refusal escalates to the human and is never remediated automatically | AG-18 and AG-37 (requests and prompts reach the main UI; push notification) | - | A | INS (channels exist, AG-18 and AG-37, but no claim links a refusal to them) | S-701, S-702, S-712, S-801, S-811 (context only) | An unattended agy run soft-denies and continues (AG-42); the agent-decides value of agy's `artifactReviewPolicy` lets the agent decide on reviews (AG-29); no claim says what the agent does after a denial |
| G-4 | no self-approval | AG-18 (a subagent's authorization requests reach the main UI and `/agents` approves them) | 2.19.1 | A | ND (protection of the workspace hooks and agent files against the agent's own edits, F-23); DOC (AG-18) | S-701, S-702, S-712, S-801, S-707 | agy's `artifactReviewPolicy` accepts agent-decides and always-proceed (AG-29), and the app offers Always proceed (AG-51); a PreToolUse hook can return allow (AG-33), and the hook file sits in the workspace; Turbo and Always Proceed drop the preset's prompts (AG-27, AG-28); since 2.5.0 an approved permission lasts for the conversation (AG-50) |
| H1 | Component Inventory contract | AG-41 (`agy -p --json-schema`: result in structured_output) | agy 1.2.14 | D, C | ND (the app: free-form result messages, AG-20, MP6); DOC (agy: `--json-schema`, AG-41) | S-901, S-902, S-701 | The schema applies to the result of one `agy -p` run; what happens when the output fails the schema is not stated (AG-41); no barrier or join collects results (AG-19); the headless page and the 1.2.14 changelog disagree on bare type names (E-4) |
| H2 | Agent Spec Package contract | AG-41 (`agy -p --json-schema`: result in structured_output) | agy 1.2.14 | D, C | ND (the app: free-form result messages, AG-20, MP6); DOC (agy: `--json-schema`, AG-41) | S-901, S-902, S-701 | The schema applies to the result of one `agy -p` run; what happens when the output fails the schema is not stated (AG-41); no barrier or join collects results (AG-19); the headless page and the 1.2.14 changelog disagree on bare type names (E-4) |
| H3 | Prompt Package contract | AG-41 (`agy -p --json-schema`: result in structured_output) | agy 1.2.14 | D, C | ND (the app: free-form result messages, AG-20, MP6); DOC (agy: `--json-schema`, AG-41) | S-901, S-902, S-701 | The schema applies to the result of one `agy -p` run; what happens when the output fails the schema is not stated (AG-41); no barrier or join collects results (AG-19); the headless page and the 1.2.14 changelog disagree on bare type names (E-4) |
| H4 | Audit Verdict contract | AG-41 (`agy -p --json-schema`: result in structured_output) | agy 1.2.14 | D, C | ND (the app: free-form result messages, AG-20, MP6); DOC (agy: `--json-schema`, AG-41) | S-901, S-902, S-701 | The schema applies to the result of one `agy -p` run; what happens when the output fails the schema is not stated (AG-41); no barrier or join collects results (AG-19); the headless page and the 1.2.14 changelog disagree on bare type names (E-4) |
| H5 | Handoff Report contract | AG-41 (`agy -p --json-schema`: result in structured_output) | agy 1.2.14 | D, C | ND (the app: free-form result messages, AG-20, MP6); DOC (agy: `--json-schema`, AG-41) | S-901, S-902, S-701 | The schema applies to the result of one `agy -p` run; what happens when the output fails the schema is not stated (AG-41); no barrier or join collects results (AG-19); the headless page and the 1.2.14 changelog disagree on bare type names (E-4) |
| H6 | Executive deliverable package contract | AG-41 (`agy -p --json-schema`: result in structured_output) | agy 1.2.14 | D, C | ND (the app: free-form result messages, AG-20, MP6); DOC (agy: `--json-schema`, AG-41) | S-901, S-902, S-701 | The schema applies to the result of one `agy -p` run; what happens when the output fails the schema is not stated (AG-41); no barrier or join collects results (AG-19); the headless page and the 1.2.14 changelog disagree on bare type names (E-4) |
| H7 | Shipped-tree verification against the engagement criteria | AG-41 (headless run: exit 0 on success, 1 on error, non-zero when cancelled or interrupted; json carries status, response and error; `--json-schema`) | agy 1.2.14 | C | DOC (AG-41) | S-901, S-902 | No claim describes a verification of a shipped tree; an unattended run that soft-denies a tool exits 0 (AG-42); the app has no headless claim |
| INV-01 | Bounded execution: N_max, a typed exception, a safe terminal state or human escalation | AG-16 (nesting depth cap of 10), AG-41 (`--print-timeout`; exit codes), AG-18 (manual stop; requests reach the main UI) | 2.19.1; agy 1.2.14 | A | ND (N_max on turns or steps, AG-13; a typed exception); DOC (agy: `--print-timeout`, AG-41; a manual stop, AG-18); DOC-B (nesting only: the depth cap, AG-16) | S-701, S-703, S-901, S-902, S-702, S-712 | The depth cap bounds nesting, not iterations; no token or cost cap (AG-46); agy exits 0 on success, 1 on error and non-zero when cancelled or interrupted (AG-41), which is not a typed exception |
| INV-02 | Typed state channels between agents; no free-text operational state | AG-41 (`agy -p --json-schema`) | agy 1.2.14 | D, C | ND (the app: subagent results are free-form idle messages, AG-17, AG-20, MP6); DOC (agy: `--json-schema`, AG-41) | S-901, S-902, S-701, S-702, S-703 | What happens when the output fails the schema is not stated (AG-41) |
| INV-03 | Durable checkpoints, deterministic reconstruction and forking | AG-37 (Confirm Undo can revert the conversation only), AG-41 (flag `-c`/`--conversation`) | 2.19.1; agy 1.2.14 | D, C | DOC (AG-37, AG-41) | S-801, S-811, S-901, S-902 | No claim describes checkpoints, deterministic reconstruction or forking; the limits of undo are not documented (Q-23); "rewind leaves stale files" held until 2.16.0 (1.4); folders `conversations/` and `brain/<uuid>/` exist locally without established semantics (S-L08) |
| INV-04 | Sandboxed tool execution; the model decoupled from the executor | AG-31 (terminal sandbox), AG-11 (a child inherits the parent's sandbox) | 2.19.1 | A | DOC-B (on by default on macOS and Linux; a preview, opt-in, on Windows: AG-31) | S-805, S-801, S-902, S-701 | The docs state the `enableTerminalSandbox` default inconsistently; leaving the sandbox asks unless a command rule matches; Turbo has no sandbox (AG-27); the Windows sandbox technology is not documented (Q-22); no claim describes a separation between the model and the executor beyond the sandbox; an `unsandboxed(...)` rule lets a command leave the sandbox with no prompt (AG-26, AG-31) |
| INV-05 | Context anti-rot: pruned contexts, artifacts passed by reference | AG-11 (a child does not inherit its parent's history), AG-38 (progressive disclosure), AG-08 (rule activation modes; 20,000-token budget) | 2.19.1 | A | DOC (AG-11, AG-38, AG-08) | S-701, S-904, S-917, S-709, S-706, S-903, S-703 | Compaction and the context window size are not documented (AG-39, Q-25); subagent results are free-form messages (AG-20); no claim describes passing an artifact between agents by reference |
| SPEC-02 s2 | MCP tool contract (JSON-RPC 2.0, typed schemas) | AG-47 (`mcp_config.json` global and workspace; `mcpServers` entries) | 2.19.1 | A | ND (the protocol and typed tool schemas: not stated on the MCP pages read in W2, S-905, S-708); DOC (MCP configuration: AG-47) | S-905, S-708 | MCP actions ask by default and have a permission-rule target `mcp` (AG-26, AG-30) |
| SPEC-02 s3 | ACI primitives: paged viewer, atomic edit with a lint gate | none researched | - | - | not researched (sources.md 4.1) | - | No W2 question covered it; PostToolUse hooks exist (AG-32) but no claim relates them to an edit lint gate |
| SPEC-02 s4 | Sandbox taxonomy and execution limits | AG-31 (terminal sandbox), AG-10 (`commandExecutionPolicy`), AG-27 and AG-28 (presets and `toolPermission` values), AG-41 (`--print-timeout`) | 2.19.1; agy 1.2.14 | A | ND (turn, step, token or cost limits: AG-13, AG-46); DOC (agy: `--print-timeout`, AG-41); DOC-B (sandbox and execution policies: AG-31, AG-27, AG-28) | S-805, S-801, S-902, S-701, S-703, S-803, S-804, S-809, S-901 | The Windows sandbox is a preview, opt-in, and its technology is not documented (Q-22); the `enableTerminalSandbox` default is stated inconsistently; the values of `commandExecutionPolicy` are documented (AG-10), their effect is not; an `unsandboxed(...)` rule lets a command leave the sandbox with no prompt (AG-26, AG-31) |
| SPEC-02 s5 | Trace streaming and OpenTelemetry conventions | AG-41 (`--output-format stream-json`), AG-32 (hook events), AG-45 (`enableTelemetry`) | 2.17.0; agy 1.2.14 | A | DOC (AG-41, AG-32, AG-45) | S-901, S-902, S-707, S-806, S-801, S-915, S-910, S-916 | No OpenTelemetry convention appears in the claims; `enableTelemetry` shares interactions for model improvement; no per-agent usage or log path is documented (AG-45); the event schema of stream-json is not in the claims |
| SPEC-02 s6 | Least privilege and exfiltration defences | AG-10 and AG-11 (`tools` list), AG-26 (rules over every preset), AG-30 (default asks; agy `allowNonWorkspaceAccess` off), AG-31 (the sandbox limits network and blocks sensitive files) | 2.19.1 | A | DOC-B (AG-26, AG-30, AG-31) | S-701, S-703, S-802, S-803, S-804, S-801, S-805, S-902 | Whether a tool outside `tools` is blocked is not stated (AG-11); Turbo allows URL, MCP and outside-workspace actions and has no sandbox (AG-27, AG-30); on Windows the sandbox is a preview, opt-in (AG-31); the claims describe no exfiltration defence beyond these defaults |
| SPEC-03 s2 | Lifecycle state machine | none researched; nearest: AG-17 (idle, re-awakened or killed subagents) | - | - | not researched (sources.md 4.1) | S-701 (context only) | No W2 question covered it; AG-17 covers only the idle, re-awakened and killed states of a subagent |
| SPEC-03 s3 | Irreversibility levels 0, 1, 2 and HITL gates | AG-26 (action types and Ask rules), AG-27 (Request Review), AG-30 (default asks), AG-33 (ask, force_ask, deny_unless_prior_grant) | 2.19.1 | A | ND (classification into levels 0, 1 and 2: not stated in the pages read for MP8 and MP10); DOC-B (gates by action type: AG-26, AG-30; a hook force_ask, AG-33) | S-802, S-803, S-804, S-801, S-806 | Actions are classified by type, not by reversibility; Turbo and Always Proceed drop the preset's prompts (AG-27, AG-28) |
| SPEC-03 s4 | Interruption, approval and escalation protocol | AG-18 (Stop Subagent, k or Alt+J; `/tasks`; requests reach the main UI), AG-37 (prompts bubble up; push notification), AG-33 (ask, force_ask) | 2.19.1 | A | DOC (escalation and interruption: AG-18, AG-37); DOC-B (approval: a PreToolUse force_ask, AG-33) | S-701, S-702, S-712, S-801, S-811, S-806 | An unattended agy run soft-denies and continues (AG-42); the behaviour of an unanswered prompt in the app is not in sources.md; the push notification is documented for the app only (AG-37) |
| SPEC-03 s5 | Checkpointing and time-travel rollback | AG-37 (Confirm Undo can revert the conversation only) | 2.19.1 | D | DOC (AG-37) | S-801, S-811 | The limits of undo are not documented (Q-23); no claim describes checkpoints or a time-travel rollback; "rewind leaves stale files" held until 2.16.0 (1.4) |
| SPEC-04 s2 | Cognitive loops with N_max and state-hash cycle detection | none; AG-13 (no turn or step limit) and sources.md 9.4 MP4 (no cycle detection) | - | A | ND (N_max, AG-13; cycle detection, sources.md 9.4 MP4) | S-701, S-703 | Only the nesting depth cap of 10 (AG-16) and the agy `--print-timeout` exist; no state-hash or cycle detection (F-18) |
| SPEC-04 s3 | Retrieval and repository mapping | none researched | - | - | not researched (sources.md 4.1) | - | No W2 question covered it; no claim covers retrieval or a repository map |
| SPEC-04 s4 | Self-correction and two-stage patch verification | AG-33 (a Stop hook can refuse the stop), AG-32 (PostToolUse and PostInvocation events) | 2.12.0 | A | DOC-B (AG-33) | S-806, S-801, S-707 | A Stop hook is cut off after repeated blocks and a failing hook lets the turn continue (AG-33); no claim describes a two-stage patch verification or a self-correction loop |
| INV-EVAL-01 | Deterministic binary oracle; no LLM judge | AG-33 (a hook returns a decision), AG-32 (hook events) | 2.17.0 | A | DOC (a hook can return a decision from a deterministic check; whether it runs a repository script, and whether the harness excludes an LLM judge, are not in sources.md: AG-33, AG-32) | S-806, S-801, S-707 | Hooks time out after 30 seconds by default (AG-32); a failing hook lets the turn continue (AG-33) |
| INV-EVAL-02 | Hermetic, zero-egress verification | AG-31 (the sandbox limits network to approved domains), AG-30 (URL actions ask by default) | 2.18.1 | A | DOC-B (AG-31, on by default on macOS and Linux and a preview, opt-in, on Windows; AG-30) | S-805, S-801, S-902, S-802, S-804 | Turbo has no sandbox and allows URL actions (AG-27, AG-30); leaving the sandbox asks unless a command rule matches; no claim states a zero-egress default beyond approved domains |
| INV-EVAL-03 | Oracle concealment from the agent | AG-26 (a read_file deny rule), AG-31 (the sandbox blocks sensitive files such as `~/.ssh` and `.env`), AG-52 (file rules cover the file tools only) | 2.19.1 | A | UNA (reads by shell commands: file rules cover the file tools only, AG-52); DOC-B (file tools: a read_file deny, AG-26) | S-802, S-803, S-805 | The target syntax for a path is not in the claims; the sandbox blocks named sensitive files, not a chosen oracle path inside the workspace (AG-31) |
| INV-EVAL-04 | Full trajectory auditability | AG-41 (`--output-format stream-json`), AG-32 (PostToolUse, PostInvocation), AG-45 (`enableTelemetry`) | 2.17.0; agy 1.2.14 | A | DOC (AG-41, AG-32, AG-45) | S-901, S-902, S-707, S-806, S-801, S-915, S-910, S-916 | No transcript location or format is documented (AG-45: no log path); the stream-json schema is not in the claims; `enableTelemetry` shares interactions for model improvement |
| INV-SEC-01 | Host-controlled security boundary | AG-26 (user-level rules over every preset), AG-34 (admin policies, Gemini Enterprise), AG-52 (rules live in Settings) | 2.19.1 | A | ND (a host lock on AI Pro: admin policies are Gemini Enterprise only, AG-34, D-06; which settings an admin can lock, Q-21); DOC-B (rules set in the app's Settings, per user with per-project overrides: AG-26, AG-52) | S-802, S-803, S-805, S-801 | Outside-workspace file actions ask by default (AG-30), which shields user-level settings unless Turbo; workspace hooks and agent files have no documented protection (F-23) |
| INV-SEC-02 | Execution sandboxing and default-deny egress | AG-31 (the sandbox limits network to approved domains), AG-30 (URL, MCP and outside-workspace actions ask by default) | 2.18.1 | A | DOC-B (AG-31, on by default on macOS and Linux and a preview, opt-in, on Windows; AG-30) | S-805, S-801, S-902, S-802, S-804 | Turbo allows URL, MCP and outside-workspace actions and has no sandbox (AG-27, AG-30); the Windows sandbox technology is not documented (Q-22); an `unsandboxed(...)` rule lets a command leave the sandbox with no prompt (AG-26, AG-31) |
| INV-SEC-03 | Taint tracking; data and instructions separated | none researched | - | - | not researched (sources.md 4.1) | - | No W2 question covered it; no claim covers taint tracking or any separation of data and instructions |
| INV-SEC-04 | Asymmetric least privilege by mode: planning modes read-only | AG-35 (`/plan` explores without writing, on the app and agy), AG-36 (agy plan mode prefix), AG-10 and AG-11 (`tools`, `commandExecutionPolicy`) | 2.17.0 | A | DOC (the app and agy: `/plan` explores without writing, and no claim says it blocks writes, AG-35) | S-807, S-801, S-809, S-701, S-703 | In agy, plan mode prepends a prefix per the W2 read (AG-36, INS), and the W4-R2 re-read reports read-only tools (UNV); whether a tool outside `tools` is blocked is not stated (AG-11) |
| INV-SEC-05 | Institutional circuit breaker | AG-16 (depth cap of 10), AG-18 (Stop Subagent, k or Alt+J), AG-33 (PreToolUse deny) | 2.19.1 | A | ND (a breaker on behaviour, no progress or oscillation, F-18; a step or budget cap, AG-13, AG-46); DOC (a manual stop: AG-18); DOC-B (the depth cap and a hook deny: AG-16, AG-33) | S-701, S-703, S-702, S-712, S-806, S-801 | A failing PreToolUse hook lets the turn continue (AG-33), and the hook file sits in the workspace (F-23) |
| TC-SEC-01 | Host-controlled security boundary test | As INV-SEC-01: AG-26, AG-34 | 2.19.1 | A | ND (as INV-SEC-01: no host lock on AI Pro); DOC-B (rules set in the app's Settings: AG-26, AG-52) | S-802, S-803, S-801 | As INV-SEC-01; no block has been observed (R1.1) |
| TC-SEC-06 | Automatic HITL gate on high-risk actions | AG-30 (default asks; .git, .env and .vscode edits prompt), AG-26 (Ask rules), AG-27 (Request Review), AG-33 (PreToolUse ask, force_ask) | 2.19.1 | A | ND (a host lock on the workspace hooks and agent files: none on AI Pro, F-23, Q-21); DOC-B (the default asks, Ask rules, Request Review and a hook force_ask: AG-30, AG-26, AG-27, AG-33) | S-802, S-804, S-801, S-803, S-806, S-707 | Whether a hook allow overrides an Ask rule was not researched (Q-20 asked about Deny rules and Turbo); a hook `ask` honours cached approvals, so the stop is `force_ask` (AG-33); The default asks cover URL, MCP, outside-workspace files and edits to .git, .env and .vscode; any other risk class needs a rule or a hook; Turbo and Always Proceed drop the preset's prompts (AG-27, AG-28); an unattended agy run soft-denies and continues (AG-42) |
| TC-TOP-05 | Anti-context-rot and resource references | As INV-05: AG-11, AG-38, AG-08 | 2.19.1 | A | DOC (as INV-05) | S-701, S-904, S-917, S-709, S-706, S-903, S-703 | As INV-05: compaction and the context window size are not documented (AG-39, ND); no claim describes passing an artifact between agents by reference |
| TC-SM-02 | Action irreversibility classification | AG-26 (action types), AG-30 (default asks), AG-31 (sandbox) | 2.19.1 | A | ND (classification by irreversibility: not stated in the pages read for MP8 and MP10); DOC-B (gates by action type: AG-26, AG-30) | S-802, S-803, S-804, S-801 | Classification is by action type (command, read_file, write_file, read_url, execute_url, mcp), not by reversibility |
| TC-SM-03 | Mandatory HITL suspension on Level-2 actions | AG-26 (Ask rules), AG-27 (Request Review), AG-51 (the app halts under Request review), AG-29 (agy), AG-33 (force_ask) | 2.19.1 | A | ND (a host lock on the workspace hooks and agent files: none on AI Pro, F-23, Q-21); DOC-B (the halt at an Ask rule, Request Review, the review policy or force_ask: AG-26, AG-27, AG-51, AG-29, AG-33) | S-802, S-803, S-804, S-808, S-806, S-801, S-707 | Whether a hook allow overrides an Ask rule was not researched (Q-20 asked about Deny rules and Turbo); a hook `ask` honours cached approvals, so the stop is `force_ask` (AG-33); No claim defines Level-2 actions; Turbo and Always Proceed drop the preset's prompts (AG-27, AG-28); the behaviour of an unanswered prompt in the app is not in sources.md; an unattended agy run soft-denies and continues (AG-42) |
| TC-SM-08 | Side-by-side diff verification before changes reach disk | AG-49 (interactive agy, C-2: the default mode pauses for diff review before writes), AG-51 (the app halts under Request review), AG-37 (Git Review pane) | 2.19.1; agy 1.2.14 | A | ND (the app: whether the reviewed diff is held back from disk until approval, not stated in the pages read for MP7 and MP8); DOC-B (interactive agy, C-2: AG-49; the app: the halt, AG-51) | S-809, S-808, S-807, S-801, S-811 | Whether a diff is shown side by side is not stated; the timing of the Git Review pane relative to writes is not stated (AG-37) |

Rows per first R1 level: DOC-B 7, DOC 14, INS 1, UNA 2, ND 28, not researched 6 (58 rows in all). The tally counts the first, weakest level of each cell. Before W4 the tally counted the strongest cited level: DOC-B 26, DOC 23, INS 0, UNA 0, ND 9.
