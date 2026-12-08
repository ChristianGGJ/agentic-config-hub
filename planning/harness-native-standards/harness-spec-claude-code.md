# Harness specification - Claude Code

## 0. Metadata

- Harness: Claude Code. Reference version: 2.1.289 (published 2026-10-03). Cut-off date: 2026-10-04.
- Plan and wave: harness-native-standards, Phase 1 (DISCOVERY), W3, dispatch W3-A; corrected by the planner in W4 (correction pass 1, audit W4-A1). Status: draft for the W4 re-audit. Inputs: `planning/harness-native-standards/sources.md` and the decisions of `plan-proposal.md` section 6; nothing else.
- Number of sources: 63 distinct S-ids cited, 7 of them tier L (S-L01, S-L02, S-L03, S-L06, S-L07, S-L09, S-L10).
- Confidence: medium. Reasons: the claims come from single reads by the W1 and W2 researchers; some pages were read as summaries or 2 KB excerpts (F-20); nothing was observed yet, so no mechanism has been seen to block (R1.1).
- Scope: the surfaces of 1.3. Decisions that bound the scope: D-02 (both harnesses are used, Claude Code for audit and sometimes architecture and design, and each harness must run the whole ecosystem on its own); D-07 (version policy: a minimum version per mechanism, and re-verification whenever an R4 reading shows a change).
- Reading rule applied (sources.md section 1):
  - R1 levels: DOC = documented, not observed; DOC-B = documented as blocking (the tag `blocking per T1`; it never upgrades the level, R1.1); INS = only text in a prompt or an agent file; UNA = the harness has no such mechanism; ND = not documented (searched, not found). The top level needs a first-hand observation (R4) or a recorded run; none was made in Phase 1, so no claim and no row of this file carries it.
  - R2 states: CUR, OBS (obsolete; see 1.4), UNV. R2.1: an undated official page read on 2026-10-04 describes the version current that day.
  - Surface codes: D = desktop app (Code tab), C = CLI headless (`claude -p`), A = all surfaces.
  - Tiers: T1 vendor documentation, changelog or release notes; T2 vendor repositories or issues; T3 and T4 hints only; L = first-hand local reading, read-only and offline.
- The claim tables keep the claim text, versions, surface, sources, R2 and R1 of sources.md section 9.1 word for word (ids CC-01 to CC-57), placed in the section named by their "sec" column; CC-53 to CC-57 were added in W4 from full texts saved in W2. Not-documented items cite the search records of sources.md 4.1 (Q-nn). Statements that sources.md holds outside those claims (the bundled 2.1.286 text, local readings, findings) are labelled with their S-id; sources.md 3.5 records every bundled-text mechanism as DOCUMENTED until observed (R1.1).

## 1. Versions

### 1.1 Reference version

Rule (sources.md 3.1): the reference of each harness is the newer of the version measured here and the latest published version W1 found; where the published one is newer, it governs.

| surface | measured (L) | latest published | reference | note |
|---|---|---|---|---|
| All surfaces | - | 2.1.289, 2026-10-03 [S-101, S-212] | 2.1.289 | Newer than both local surfaces, so it governs. One fetch of S-212 displayed the year 2024; local evidence rules that out (2.1.286 is seen here from 2026-10-01) |
| Desktop app, Code tab engine | 2.1.286 [S-L01] | - | 2.1.289 | 3 version numbers behind; this surface self-updates. The desktop app number (2.19675.0, measured by the owner) is not the harness number |
| CLI headless (`claude -p`, BSP engine) | 2.1.278 [S-L03] | - | 2.1.289 | 11 version numbers behind; installed through npm, a channel that does not auto-update [S-111] (contested: F-08, CC-03). A stale native binary 2.1.78 is also installed (F-02) |

R4 readings were re-taken at the W1 and W2 checkpoints and had not changed: desktop engine 2.1.286, CLI 2.1.278 (sources.md 3.1, 8).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-01 | The latest published version is 2.1.289 (2026-10-03); the desktop engine here is 2.1.286 and the CLI on PATH is 2.1.278 | 2.1.289 | A | S-101, S-212, S-L01, S-L03 | CUR | - |

### 1.2 Timeline since the 2026-09-18 research

The 2026-09-18 research ran on desktop engine 2.1.274 and 2.1.275 (sources.md 3.2). Local engine versions seen on this machine since then [S-L02]:

| version | first seen (UTC) | last seen (UTC) | sessions | note |
|---|---|---|---|---|
| 2.1.274 | 2026-09-18 17:30 | 2026-09-18 19:28 | 4 | Engine on the day the earlier research was corrected |
| 2.1.275 | 2026-09-18 20:05 | 2026-09-22 16:17 | 10 | |
| 2.1.78 | 2026-09-20 04:56 | 2026-09-20 09:13 | 25 | BSP workers in `.claude/worktrees/*` running the stale native CLI (F-02, F-03) |
| 2.1.278 | 2026-09-20 22:49 | 2026-09-26 00:03 | 66 | BSP workers in `.claude/worktrees/*` running the npm CLI |
| 2.1.280 | 2026-09-22 17:20 | 2026-09-24 19:44 | 9 | |
| 2.1.281 | 2026-09-24 19:21 | 2026-09-28 21:48 | 7 | |
| 2.1.284 | 2026-09-28 22:06 | 2026-10-01 19:50 | 8 | |
| 2.1.286 | 2026-10-01 20:29 | 2026-10-04 (this session) | 10 | Desktop reference |

Not seen locally between 2.1.274 and 2.1.286: 2.1.276, 2.1.277, 2.1.279, 2.1.282, 2.1.283, 2.1.285; auto-update can skip versions (sources.md 3.2).

Published timeline, 2.1.274 to 2.1.289 (sources.md 3.6). T1 rows come from the per-tag release pages, which W2 read one by one; three W1 rows (2.1.282, 2.1.283, 2.1.286) came from T3 trackers and were wrong.

| version | date | change relevant to limits | source |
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
| 2.1.289 | 2026-10-03 | Latest published. Read deny rules now apply to @-mentioned files; Bash deny or ask rules are no longer skipped under sandbox auto-allow | S-101, S-212, S-601 (T1) |

### 1.3 Execution surfaces

| surface | version | how it was read | notes |
|---|---|---|---|
| Desktop app, Code tab (engine) | 2.1.286 measured [S-L01]; reference 2.1.289 | `version` field of the session JSONL (R4) | Self-updates; reads the same settings files as the CLI (CC-02) |
| CLI headless (`claude -p`; the BSP engine) | 2.1.278 measured [S-L03]; reference 2.1.289 | `claude --version` on the npm shim and on the native binary | npm 2.1.278 is on the user PATH and is what both tool shells and `scripts/claude_code_adapter.py` resolve; a stale native 2.1.78 (file dated 2026-03-18) is not on the user PATH (F-02) |
| IDE extensions | not researched in Phase 1 | - | CC-30 states one fact about VS Code sessions (the starting mode); nothing else |

The JSONL `entrypoint` field is inherited by child processes: headless workers spawned from a desktop session report `claude-desktop`; only the `version` field identifies the engine (F-03, S-L02). Also recorded: entrypoint `cli` 2.1.278 (2026-09-20 04:49, 1 session) and `sdk-cli` 2.1.278 (2026-09-20 04:54, 1 session in `.claude/worktrees/discovery`) [S-L02].

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-02 | The desktop app reads the same settings files as the CLI; a permission mode picked in its selector is remembered per folder | 2.1.289 | D | S-001 (verified in the saved desktop page) | CUR | DOC |
| CC-03 | Native installs update automatically in the background; Homebrew, WinGet and Linux packages do not (Homebrew and WinGet can opt in through an environment variable); whether npm installs auto-update is contested | 2.1.289 | A | S-607, S-111 | CUR (npm UNV) | DOC |

F-08: W1 read the setup page as saying npm installs do not auto-update [S-111] and W2 read the same page as saying npm has an auto-updater [S-607]; either way the CLI on PATH stayed at 2.1.278 from 2026-09-19 to 2026-10-04 while 11 version numbers shipped [S-L02, S-L03].

### 1.4 Superseded limitations

Limitations that were true before the reference and changed at or before it; never current limits. Claude Code rows of sources.md section 7:

| limitation | true until | changed in | source |
|---|---|---|---|
| Claude Code: the built-in default mode is Manual on every plan | 2.1.227 (2.1.232 on native Windows) | 2.1.228 (2.1.233) for Pro, Max and Team | S-617 |
| Claude Code: interactive terminal and VS Code sessions on plans other than Pro, Max and Team start in the prompting mode when unconfigured | 2.1.282 | 2.1.283 per the docs, 2.1.284 per the release notes | S-617, S-519 |
| Claude Code: `CLAUDE_CODE_SUBAGENT_MODEL` outranks the per-call and frontmatter model | 2.1.250 | 2.1.251 | S-501 |
| Claude Code: the default model on Pro and Team Standard is Sonnet | 2.1.279 | 2.1.280 | S-517 |
| Claude Code: AGENTS.md is not read | 2.1.276 | 2.1.277 | S-516 |
| Claude Code: a fork does not run under its parent's permission mode | 2.1.284 | 2.1.285 | S-601 |
| Claude Code: an agent spawned by name in a team does not run with its own prompt and tools | 2.1.287 | 2.1.288 | S-601 |
| Claude Code: a hook whose matcher fails to evaluate does not block the call | 2.1.287 | 2.1.288 | S-601 |
| Claude Code: Read deny rules do not apply to @-mentioned files | 2.1.288 | 2.1.289 | S-601 |
| Claude Code: Bash deny or ask rules can be skipped under sandbox auto-allow | 2.1.288 | 2.1.289 | S-601 |
| Claude Code: Workflow concurrency is fixed at 16 agents (fewer with fewer CPUs) | 2.1.268 | 2.1.269 | S-505, S-004 |
| Claude Code: at the `--max-budget-usd` cap, subagents can still be spawned and running background subagents are not stopped | 2.1.216 | 2.1.217 | S-602 |
| Claude Code: files written by `tee` are not checked against the Edit rules | 2.1.268 | 2.1.269 | S-004 |

State of every row in sources.md: OBSOLETE (T1). Row 2 has a boundary conflict between the docs and the release notes (E-1, see 13.2). Rows 9 and 10 are still present on the local surfaces, the desktop engine 2.1.286 and the CLI 2.1.278 (F-14), so 2.1.289 is the D-07 minimum for deny-rule coverage. Row 11's boundary was conflict E-3, resolved at 2.1.269 by the per-tag release notes (S-004).

## 2. Configuration surfaces

Settings, managed keys, discovery of agents, skills and CLAUDE.md files, and AGENTS.md (CC-04 to CC-09). Agent registration as a Harness-X primitive is in the table that ends section 4.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-04 | Settings precedence, highest first: managed, command line (`--settings`), project local (`.claude/settings.local.json`), project (`.claude/settings.json`), user (`~/.claude/settings.json`) | 2.1.289 | A | S-502, S-L10 | CUR | DOC |
| CC-05 | Some keys are honoured only from managed settings, among them `allowManagedHooksOnly`, `allowManagedMcpServersOnly`, `allowManagedPermissionRulesOnly`, `deniedModels`, `availableModelsMatch` (2.1.283 and later) and `requiredMinimumVersion` | 2.1.283 to 2.1.289 | A | S-503, S-518 | CUR | DOC-B |
| CC-06 | Managed settings are delivered as a `managed-settings.json` file or through MDM (a macOS configuration profile or a Windows HKLM registry value), read at startup and re-checked every 30 minutes; the managed CLAUDE.md lives in `/Library/Application Support/ClaudeCode/` (macOS), `/etc/claude-code/` (Linux, WSL) and `C:\Program Files\ClaudeCode\` (Windows); the bundled schema names `C:/Program Files/ClaudeCode/managed-settings.json` on native Windows | 2.1.286 to 2.1.289 | A | S-002, S-515, S-L10 | CUR; the Windows settings-file path UNV (L only) | DOC |
| CC-07 | Subagent files are discovered from the working directory up to the repository root (nearest wins), then `~/.claude/agents`, plugin `agents/` folders and `--agents` JSON; root-level `agents/`, `skills/` and `commands/` folders are not discovered | 2.1.289 | A | S-501, S-511 | CUR | DOC |
| CC-08 | A `.claude/skills` folder below the starting directory loads when a file there is first read, and nested CLAUDE.md files load on file access (on Write and Edit since 2.1.288); neither loads at startup | 2.1.288 to 2.1.289 | A | S-501, S-511, S-520 | CUR | DOC |
| CC-09 | Claude Code reads AGENTS.md as project instructions, on its own or alongside CLAUDE.md; support began in 2.1.277 for projects without CLAUDE.md; not yet on Bedrock, Vertex or Foundry | 2.1.277 to 2.1.289 | A | S-516, S-616 (verified in the saved memory page) | CUR | DOC |

Statements held outside the claims (bundled 2.1.286 text and CLI help; S-L10, S-L07):

- The settings schema also lists `autoUpdatesChannel` (latest, stable, rc), `minimumVersion`, and `requiredMinimumVersion` and `requiredMaximumVersion` (managed only) [S-L10].
- A broken settings file silently disables every setting in that file, which extends F-06 beyond print mode [S-L10].
- CLI 2.1.278 help lists `--settings` and `--setting-sources` (user, project, local) [S-L07].
- F-13: agents kept below the session's starting directory are not registered, so agents in `ecosystems/_local/al-tiket/` do not load when a session starts at the hub root; this is a consequence of CC-07 and the mechanism behind Al-Tiket EF-05 [S-501].

Not documented:

- The managed-settings.json path on native Windows at T1: not found. S-002 states the file and the HKLM delivery, S-515 puts the managed CLAUDE.md in `C:\Program Files\ClaudeCode\`, and only S-L10 names the settings-file path (Q-02).

## 3. Agent definition

Format and fields of a subagent file (CC-11 to CC-14). In CC-11 the fields that carry what an agent declares are: tools -> `tools` and `disallowedTools`; model -> `model`; permissions -> `permissionMode`; turn limits -> `maxTurns`.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-11 | Subagent frontmatter fields: `name` and `description` (required); `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `background`, `omitClaudeMd`, `effort`, `isolation`, `color`, `initialPrompt` | 2.1.289 | A | S-501 | CUR | DOC |
| CC-12 | `tools` is an allowlist of the tools a subagent may use; `disallowedTools` removes tools | 2.1.289 | A | S-501 | CUR | DOC-B |
| CC-13 | `maxTurns` stops a subagent after that many turns; its output is marked partial and it can be resumed | 2.1.246 to 2.1.289 | A | S-501 | CUR | DOC-B |
| CC-14 | The `agent` setting or `claude --agent X` makes X the main thread with X's tool restrictions and model; resuming a session restores the model, the agent and the terminal permission mode | 2.1.289 | A | S-509, S-L10 | CUR | DOC-B |

CLI 2.1.278 help lists `--agent` and `--agents <json>` [S-L07]. `maxTurns` is CUR from 2.1.246 and documented as blocking (sources.md 5.2, H-CC-12).

Not documented: none for this section.

## 4. Orchestration

Subagents, parallelism, nesting, limits and asynchronous execution (CC-15 to CC-22, CC-52).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-15 | The Agent tool runs subagents in parallel, up to 20 at once by default; `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` takes any positive whole number, and sessions with ultracode active are exempt from the limit (2.1.217 and later) | 2.1.289; ultracode exemption 2.1.217 to 2.1.289 | A | S-501, S-110 | CUR | DOC-B |
| CC-16 | Subagents nest up to three layers below the main conversation by default (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` sets the number of layers), and only an agent whose `tools` include Agent can spawn another | 2.1.219 to 2.1.289 (depth variable: 2.1.289) | A | S-501 | CUR | DOC-B |
| CC-17 | SendMessage, by id or name, resumes a finished subagent; Explore and Plan return no id; Agent-tool subagents return free text, with no typed result contract | 2.1.289 | A | S-501, S-505 | CUR | DOC |
| CC-18 | The Workflow tool runs deterministic orchestration scripts on paid plans: up to 16 concurrent agents by default (fewer with fewer CPUs; 1 to 256 through `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS`, 2.1.269 and later) and 1,000 agents per run (no setting documented); no mid-run user input, but a run pauses for agent permission prompts and for a usage-limit wait (2.1.271 and later), and sign-off between stages means one workflow per stage; resumable; schema-validated agent outputs: after 5 failed attempts the call fails with the last validation error, and `MAX_STRUCTURED_OUTPUT_RETRIES` changes the count | 2.1.202 to 2.1.289; concurrency setting 2.1.269; usage-limit pause 2.1.271 to 2.1.289 | A | S-505, S-116, S-004, S-L09 | CUR | DOC-B |
| CC-19 | A workflow agent can be a registered custom subagent (`agentType`) with its own model and effort per call | 2.1.286 | A | S-L09 (not on the T1 workflows page) | UNV for 2.1.289 | DOC |
| CC-20 | Agent teams need `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`; teammates run in-process by default, so tmux is not required; the team barrier is prompt-only; desktop availability not confirmed | 2.1.289 | A | S-504, S-L10 | CUR (desktop UNV) | DOC (barrier INS) |
| CC-21 | Background sessions (`claude --bg`, `claude agents`) are a research preview; a dispatched session edits in its own worktree unless `worktree.bgIsolation` is "none" | 2.1.289 | C | S-512, S-513 | CUR | DOC-B |
| CC-22 | Hook events include SubagentStart, SubagentStop, TaskCreated, TaskCompleted and Stop (33 events in the 2.1.286 schema and in the W4 re-read of the T1 page; the W2 read counted 31) | 2.1.286 to 2.1.289 | A | S-L10, S-609 | CUR | DOC |
| CC-52 | No native detection of no progress or of oscillation was found; the nearest mechanism is auto mode stopping a turn after ten consecutive non-answers (2.1.280) | 2.1.280 to 2.1.289 | A | S-517, S-522 | CUR | ND |

Workflow and tool-surface statements held outside the claims (bundled 2.1.286 text, S-L09 and S-L10, and the tool surface of this desktop session, S-L06; availability only, DOC under R1.1):

- A workflow is a deterministic JavaScript script built from `agent()`, `parallel()` (a barrier), `pipeline()` (no barrier), `phase()`, `log()` and a nested `workflow()` (one level only); a run resumes through `resumeFromRunId`, replaying a cached journal [S-L09].
- `agent()` accepts `model`, `effort`, `isolation: 'worktree'`, `schema` and `agentType`; `schema` forces a StructuredOutput call that is validated at the tool-call layer and retried on mismatch [S-L09].
- Caps: at most min(16, CPUs - 2) concurrent agents per workflow, at most 1000 agents per workflow, at most 4096 items per `parallel()` or `pipeline()` call; a "+Nk" token target is a hard ceiling, and once it is spent further `agent()` calls throw [S-L09]. The T1 workflows page gives the concurrency default and its setting (CC-18) and calls its token warning advisory, with no token ceiling (S-505): the ceiling is UNV for 2.1.289 (F-25).
- No primitive pauses a workflow for a stage sign-off; sign-off between stages happens between workflow runs, in the main thread [S-L09]; a run does pause for agent permission prompts (CC-18).
- Workflow subagents receive the same CLAUDE.md files as the main thread, except built-in types such as Explore and Plan [S-L09].
- Workflow settings: `enableWorkflows`, `disableWorkflows`, `workflowKeywordTriggerEnabled` (the "ultracode" keyword), `ultracode` (session-scoped) and `workflowSizeGuideline` (advisory only; default "medium", under 10 agents) [S-L09].
- `teammateMode` includes "in-process", so agent teams can run without tmux [S-L10].
- Tool surface of the desktop 2.1.286 session [S-L06]: Agent (model alias sonnet, opus, haiku or fable; runs in background by default; `isolation` worktree or remote); Workflow; SendMessage; TaskStop; Monitor; ScheduleWakeup; CronCreate, CronList, CronDelete; EnterWorktree, ExitWorktree; EnterPlanMode, ExitPlanMode; AskUserQuestion; Skill. Built-in agent types: general-purpose, Explore, Plan and claude-code-guide; Explore and Plan are described without Edit and Write.
- CLI 2.1.278 help lists `--agent`, `--agents <json>` and `--bg/--background` with the commands agents, attach, logs, stop, rm and respawn [S-L07].

Harness-X primitives, Claude Code column (sources.md 9.3):

| primitive | Claude Code (src, R1) |
|---|---|
| register_agent | `.claude/agents` file, `--agents` JSON or a plugin; `--agent` for the main thread (S-501, DOC-B) |
| spawn_isolated_worker | An Agent call with `isolation: worktree`; `claude --bg` (S-501, S-506, S-512, DOC-B) |
| dispatch_frontier | Parallel Agent calls (20 by default, configurable); Workflow `parallel()` (16 live by default, configurable) (S-501, S-505, DOC-B) |
| await_synchronization_barrier | A foreground subagent; Workflow `parallel()` waits for all; agent teams prompt-only (S-501, S-505, S-504, DOC; teams INS) |
| collect_contract_envelope | Workflow `agent()` schema; `claude -p --json-schema`; Agent-tool subagents return free text (S-505, S-602, DOC-B) |
| enforce_circuit_breaker | `maxTurns`, `--max-turns`, `--max-budget-usd` (DOC-B); default caps of 20 subagents and depth 3 that can be changed, and a fixed 1,000 agents per Workflow run (S-501, S-602, S-505) |
| stream_ipc_events | `claude -p --output-format stream-json`, `--forward-subagent-text` (2.1.211 and later); hooks (S-602, DOC) |

Not documented:

- Agent teams in the desktop app; the desktop app's built-in default mode. Where searched: the desktop page (S-001; the planner's grep found `permissions.defaultMode` and the per-folder selector, not a built-in default); the agents and platforms pages were silent (Q-03).
- Workflow agentType at T1. Where searched: the workflows page (S-505) and agent-sdk/typescript (S-612, truncated) (Q-04).
- An explicit statement that no-progress detection is absent. Where searched: the pages read for W2-1 and W2-2, and two GitHub issues that request detection (S-522; Q-05).

## 5. Model selection

Per agent and per subagent (CC-23 to CC-26).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-23 | Subagent model resolution: per-call model, then frontmatter `model` (`inherit` = the main model), then `CLAUDE_CODE_SUBAGENT_MODEL`, then the main model; `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (2.1.257 and later) overrides all | 2.1.251 to 2.1.289 | A | S-501, S-504 | CUR | DOC-B |
| CC-24 | The built-in Explore agent uses the main model (Opus when the main model is Fable) | 2.1.289 | A | S-501, S-519 | CUR | DOC |
| CC-25 | The default model is Opus 5.5 since 2.1.280; 2.1.284 made Sonnet 5.5 the default Sonnet model, not the session default | 2.1.280 to 2.1.289 | A | S-517, S-519, S-507 | CUR | DOC |
| CC-26 | `availableModels` and `deniedModels` restrict which models can be selected (`deniedModels` from managed settings only); effort can be set per agent | 2.1.289 | A | S-507, S-L10 | CUR | DOC-B |

CLI 2.1.278 help lists `--model`, `--fallback-model` and `--effort` (low, medium, high, xhigh, max) [S-L07]. The earlier rule that `CLAUDE_CODE_SUBAGENT_MODEL` outranks the per-call and frontmatter model is obsolete (1.4).

Not documented: none for this section.

## 6. Tools, permissions and sandbox

Allow, ask and deny rules, permission modes, managed locks, hooks and the Bash sandbox (CC-27 to CC-35).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-27 | Evaluation order: hooks, deny rules, ask rules, permission mode, allow rules, then the `canUseTool` callback; deny rules and hook denies hold even in bypassPermissions; a hook allow cannot skip a deny or ask rule | 2.1.289 | A | S-604 | CUR | DOC-B |
| CC-28 | Permission modes: default (shown as Manual; the CLI also accepts `manual`), acceptEdits, plan, auto, dontAsk (CLI only) and bypassPermissions; dontAsk denies every call that would otherwise prompt; bypassPermissions still applies deny and ask rules and hooks | 2.1.289 | A | S-602, S-603, S-604, S-617 | CUR | DOC-B |
| CC-29 | The auto mode classifier has environment, allow, soft_deny and hard_deny sections; deny and explicit ask rules are evaluated before it; `autoMode` is ignored in project settings | 2.1.289 | A | S-605 | CUR | DOC-B |
| CC-30 | Auto is the built-in starting mode for interactive terminal and VS Code sessions from 2.1.283 (docs) or 2.1.284 (release notes); earlier it was so only on Pro, Max and Team (2.1.228 and later; 2.1.233 on native Windows). The desktop app uses `permissions.defaultMode` or the mode remembered per folder | 2.1.228 to 2.1.289 | A | S-617, S-518, S-519, S-001 | CUR (E-1) | DOC |
| CC-31 | Managed locks: `permissions.disableBypassPermissionsMode`, `disableAutoMode`, `allowManagedPermissionRulesOnly`, `allowManagedHooksOnly` | 2.1.289 | A | S-610 | CUR | DOC-B |
| CC-32 | Bash rules match the command text as written (`git -C x push` escapes `Bash(git push *)`); `Edit(path)` rules cover every file-writing tool and `Write(path)` rules never match | 2.1.289 | A | S-605, S-604, S-L10 | CUR | DOC-B |
| CC-33 | Hooks block only with exit code 2 (most events) or a deny decision; other exit codes and timeouts let the call proceed; PermissionRequest ignores exit 2 (it denies through its decision object); since 2.1.288 a hook whose matcher fails to evaluate blocks the call | 2.1.289; matcher clause 2.1.288 to 2.1.289 | A | S-609, S-601 | CUR | DOC-B |
| CC-34 | The Bash sandbox covers shell commands only and runs on macOS, Linux and WSL2; on native Windows commands run unsandboxed, and `failIfUnavailable` makes Claude Code exit at startup there | 2.1.289 | A | S-611 (verified in the saved sandboxing page), S-607 | CUR (E-2) | UNA on native Windows; DOC-B elsewhere |
| CC-35 | 2.1.289 fixed Read deny rules not applying to @-mentioned files and Bash deny or ask rules being skipped under sandbox auto-allow | 2.1.289 | A | S-601 | CUR | DOC |
| CC-53 | Bash rules match the whole command text after Claude Code splits compound commands at shell operators (and, or, pipe, `;`, `&`) and newlines and strips a fixed set of wrappers (`timeout`, `time`, `nice`, `nohup`, `stdbuf`, `command`, `builtin`, `noglob`, bare `xargs`); an allow rule must match every subcommand, while deny and ask rules apply when any subcommand matches, also inside subshells, command substitutions and loop bodies; a deny or ask rule is not a security boundary around a program (`/usr/bin/curl`, `sh -c '...'` and `git -C . push` are not stopped), and the page points to the sandbox for that; approving a compound command with "don't ask again" saves up to 5 rules, one per subcommand | 2.1.289 | A | S-104 | CUR | DOC-B (for the forms matched) |
| CC-54 | A redirect target is checked against the file rules as if Claude wrote or read the file: `>`, `>>` and `2>` against Edit allow and deny rules, protected paths and the working directories; `<` against Read rules (2.1.257 and later); files written by `tee` are checked too (2.1.269 and later); a built-in set of read-only commands (`ls`, `cat`, `grep`, `find`, read-only `git`, others) runs without a prompt in every mode unless `blockReadsOutsideWorkingDirectories` applies | 2.1.289; input redirects 2.1.257 to 2.1.289; `tee` 2.1.269 to 2.1.289 | A | S-104, S-004 | CUR | DOC-B |
| CC-56 | Writes to protected paths (among them `.git` and `.claude`) are never auto-approved: prompted in default and acceptEdits, routed to the auto mode classifier in auto (which cannot approve them under `--restricted`, 2.1.248 and later), denied in dontAsk, allowed in bypassPermissions and, in interactive terminal sessions with bypass permissions available, in plan mode; allow rules in settings do not pre-approve them; no mode, bypassPermissions included, auto-approves an explicit ask rule, AskUserQuestion, or `rm` and `rmdir` on a critical path | 2.1.289; `--restricted` 2.1.248 to 2.1.289 | A | S-514, S-104 | CUR | DOC-B |
| CC-59 | A PermissionDenied hook runs when auto mode denies a tool call and can return `retry: true` to tell the model it may retry (ignored when the classifier gave no verdict); when several PreToolUse hooks answer, the most restrictive decision applies, in the order deny, defer, ask, allow | 2.1.289 | A | S-107 | CUR | DOC |

Statements held outside the claims (bundled 2.1.286 text and CLI help; S-L10, S-L07; DOC under R1.1):

- `permissions` holds `allow`, `ask` and `deny`; `defaultMode` is one of acceptEdits, auto, bypassPermissions, default, dontAsk or plan, with "manual" accepted as an alias of "default"; also `disableBypassPermissionsMode`, `disableAutoMode`, `blockReadsOutsideWorkingDirectories` and `additionalDirectories` [S-L10].
- `Edit(path)` rules match every file-writing tool and `Read(path)` rules match reads; `Write(path)`, `NotebookEdit(path)` and `Glob(path)` rules are not matched by file permission checks [S-L10].
- Hooks: 33 events, among them PreToolUse, PermissionRequest, PermissionDenied, SubagentStart, SubagentStop, TaskCreated, TaskCompleted, WorktreeCreate, ConfigChange, InstructionsLoaded and Stop. Hook types: command (with an exec form), prompt, agent, http and mcp_tool. A PreToolUse hook can return `permissionDecision` allow, deny or ask, and can rewrite the tool input [S-L10].
- `sandbox` (for Bash) is off by default; failIfUnavailable makes a missing sandbox fatal; network and filesystem allow and deny lists apply. The same text says that on native Windows the sandboxed process runs as a separate user, which conflicts with CC-34 (E-2) [S-L10].
- `autoMode` classifier rules: allow, soft_deny, hard_deny ("security boundaries that user intent does NOT clear"), environment and classifyAllShell; `useAutoModeDuringPlan` defaults to true [S-L10].
- CLI 2.1.278 help lists `--permission-mode` (acceptEdits, auto, bypassPermissions, manual, dontAsk, plan), `--permission-prompts` (host, none), `--allowedTools`, `--disallowedTools`, `--tools`, `--restricted`, `--safe-mode` and `--bare` [S-L07].
- Local readings of the starting mode [S-L02]: `auto` appears as a recorded starting mode from 2.1.177 (2026-06-18); on 2.1.284 (7 of 8 sessions) and 2.1.286 (6 of 10) every session that records a starting mode records `auto`, and the rest record none. This is consistent with CC-30 but does not prove it: the owner may choose auto mode.
- F-14: the two deny-rule defects fixed in 2.1.289 (CC-35) are still present on the desktop engine 2.1.286 and the CLI 2.1.278, so a deny policy is weaker on both local surfaces than at the reference [S-601].
- F-16: the Bash sandbox does not run on native Windows, where this owner works [S-611]; the bundled text conflicts with it (E-2).
- F-17: in Claude Code only exit code 2 or a deny decision blocks a hook [S-609]; a red line carried by a hook depends on the hook itself being robust.
- F-24: Bash deny and ask rules are not a security boundary around a program (CC-53); the sandbox, which the page names for that purpose, does not run on native Windows (CC-34) [S-104, S-611].
- F-22: a PermissionRequest hook, the host's `canUseTool` callback and `--permission-prompt-tool` can answer a prompt instead of a person (CC-55, CC-48) [S-609, S-603, S-604].

Not documented:

- Whether TaskCompleted honours exit 2: the W4-R1 audit read on S-609 that it does; not re-read by the planner (Q-07).
- Bash matching is no longer open: the planner read the saved permissions page in W4 (CC-53, CC-54; Q-06).

## 7. Human in the loop

Approvals, plan mode and checkpoints (CC-36 to CC-39).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-36 | In plan mode, file edits stay blocked until the plan is approved; a shell command during planning runs with no check in interactive terminal sessions where bypass permissions are available, is reviewed by the auto mode classifier when auto mode is available and `useAutoModeDuringPlan` is on (the default; approved commands run), and otherwise prompts unless it is in the built-in read-only set; the approval prompt offers approve and switch to auto mode, approve with manual review of each edit, or keep planning; forks cannot exit plan mode | 2.1.289; shell commands routed since 2.1.212 | A | S-514, S-604, S-601 | CUR | DOC-B for file edits; DOC for shell commands during planning |
| CC-37 | AskUserQuestion always reaches the host's callback; `askUserQuestionTimeout` (default never) makes a question auto-continue with the answers selected so far | 2.1.289 | A | S-604, S-610, S-L10 | CUR | DOC |
| CC-38 | Checkpoints and `/rewind` restore only edit-tool changes (the latest 100), not Bash effects, subagent edits or external edits | 2.1.289 | A | S-606, S-510 | CUR | DOC |
| CC-39 | Foreground subagent permission prompts reach the user; a forked skill (`context: fork`) runs in the background by default and cannot prompt unless `background: false`; since 2.1.285 a fork runs under its parent's permission mode | 2.1.285 to 2.1.289 | A | S-618, S-613, S-601 | CUR | DOC-B |
| CC-55 | A PermissionRequest hook allows or denies a permission request on the user's behalf; in print mode it decides before Claude Code denies a call that nothing else resolves | 2.1.289 | A | S-609, S-603 | CUR | DOC |
| CC-58 | In the desktop app's Manual mode Claude asks before editing files or running commands, and the user sees a diff and accepts or rejects each change; Accept edits auto-accepts file edits and common filesystem commands; Plan explores and proposes a plan without editing source; Auto runs without routine prompts while a background classifier checks actions | 2.1.289 | D | S-001 | CUR | DOC-B |

Statements held outside the claims: the desktop 2.1.286 session exposes EnterPlanMode, ExitPlanMode and AskUserQuestion [S-L06]; `askUserQuestionTimeout` takes 60s, 5m or 10m when set [S-L10]. In print mode with no host, a call that would prompt is denied unless a PermissionRequest hook allows it (CC-47, CC-55; sources.md 9.4, MP8). Approvers that are not people: a PermissionRequest hook (CC-55), the host's `canUseTool` callback (CC-27, CC-48), `--permission-prompt-tool` (sources.md 9.4, MP11) and, in auto mode, the classifier, which also decides protected-path writes unless `--restricted` is set (CC-29, CC-56) (F-22).

Not documented:

- AskUserQuestion inside subagents. Where searched: skills (S-613) and sub-agents (S-618) pages silent; the plan approval options are on S-514 (CC-36; Q-08).

## 8. Context and knowledge

Skills, memory, instruction files and compaction (CC-10, CC-40, CC-41).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-10 | CLAUDE.md and auto memory are context for the model, not enforced configuration | 2.1.289 | A | S-616 | CUR | INS |
| CC-40 | Skill frontmatter includes `allowed-tools`, `context`, `agent` and `background`; skills load progressively | 2.1.289 | A | S-613, S-511 | CUR | DOC |
| CC-41 | `--autocompact` sets the auto-compact window (2.1.221 and later) | 2.1.221 to 2.1.289 | A | S-602, S-L07 | CUR | DOC |
| CC-57 | CLAUDE.md files load from the broadest scope to the most specific (managed policy, user, project), so a project instruction appears after a user instruction; they import other files with `@path`, resolved relative to the importing file and recursing up to four hops; auto memory loads its first 200 lines or 25 KB into every session | 2.1.289 | A | S-515 | CUR | DOC |

Related claims placed elsewhere: AGENTS.md and nested CLAUDE.md loading (CC-08, CC-09, section 2); the `omitClaudeMd` and `skills` subagent fields (CC-11, section 3). CLI 2.1.278 help lists `--system-prompt`, `--append-system-prompt` and `--system-prompt-snapshot` [S-L07]. Workflow subagents receive the same CLAUDE.md files as the main thread, except built-in types such as Explore and Plan [S-L09].

Not documented: none for this section.

## 9. Isolation and state

Worktrees, persistence and resume (CC-42 to CC-44).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-42 | `--worktree` creates `.claude/worktrees/<name>`; `worktree.baseRef` "fresh" (default) branches from the remote default branch (else local HEAD) and "head" from local HEAD; a worktree holds tracked files only (gitignored files through `.worktreeinclude`); a clean worktree is removed automatically; edits into the main checkout are blocked while isolated | 2.1.289 | A | S-506, S-L10 | CUR | DOC-B |
| CC-43 | A subagent with `isolation: worktree` starts from the remote default branch, not the parent session's HEAD, so it does not see uncommitted files | 2.1.289 | A | S-501, S-506 | CUR | DOC |
| CC-44 | Transcripts are kept 30 days by default; `--continue`, `--resume` and `--fork-session` resume or fork a session | 2.1.289 | A | S-509 | CUR | DOC |

Statements held outside the claims (bundled 2.1.286 text and CLI help; DOC under R1.1): `worktree.baseRef` applies to `--worktree`, EnterWorktree and agent isolation; `worktree.bgIsolation: "worktree"` (default) blocks Edit and Write in the main checkout for background sessions until EnterWorktree is called [S-L10]. CLI 2.1.278 help lists `-w/--worktree`, `--resume`, `--continue`, `--fork-session`, `--session-id` and `--no-session-persistence` [S-L07]. A workflow run resumes through `resumeFromRunId`, replaying a cached journal [S-L09].

Not documented: none for this section.

## 10. Headless and programmatic execution

CLI print mode, structured output, the Agent SDK and CI (CC-45 to CC-48).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-45 | Print mode has `--max-turns` and `--max-budget-usd` (print only; `claude --help` does not list every flag); at the budget cap, spawning another subagent fails with `Budget limit reached` and running background subagents are stopped (2.1.217 and later); while background subagents or workflows still run, the print-mode wait ends after 10 minutes of continuous idle waiting by default (`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`) and their partial results are dropped; `--output-format json` returns result, session_id, total_cost_usd and structured_output; error subtypes include error_max_turns and error_max_budget_usd; exit 0 or non-zero (143 on SIGTERM) | 2.1.289; budget enforcement 2.1.217 to 2.1.289 | C | S-602, S-603, S-612 | CUR | DOC-B |
| CC-46 | `--json-schema` validates structured output in print mode | 2.1.278 to 2.1.289 | C | S-602, S-L07 | CUR | DOC-B |
| CC-47 | Print mode shows no workspace trust dialog: project hooks and `.mcp.json` run unless `--bare`; with no mode set a session can start in auto; with no host, or with `--permission-prompts none` (2.1.259 and later), a call that would prompt is denied unless a PermissionRequest hook allows it, after permission rules, PermissionRequest hooks and the mode have decided; settings files that fail validation are silently ignored | 2.1.289; `--permission-prompts` 2.1.259 to 2.1.289 | C | S-603, S-L07 | CUR | DOC-B |
| CC-48 | CI runs through anthropics/claude-code-action@v1 with `claude_args`; the Agent SDK (TypeScript and Python) exposes `canUseTool`, hooks and sessions | 2.1.289 | C | S-608, S-604, S-612 | CUR | DOC |

CLI 2.1.278 help, highlights [S-L07]:

- Present: `-p/--print`; `--output-format` (text, json, stream-json); `--input-format`; `--json-schema`; `--max-budget-usd` (print only); `--agent`; `--agents <json>`; `--permission-mode` (acceptEdits, auto, bypassPermissions, manual, dontAsk, plan); `--permission-prompts` (host, none; with print, `none` denies anything that would prompt); `--allowedTools`, `--disallowedTools`, `--tools`; `--settings`, `--setting-sources` (user, project, local); `--restricted`; `--safe-mode`; `--bare`; `--effort` (low, medium, high, xhigh, max); `--model`, `--fallback-model`; `-w/--worktree`; `--bg/--background` with the commands agents, attach, logs, stop, rm, respawn; `--resume`, `--continue`, `--fork-session`, `--session-id`, `--no-session-persistence`; `--include-hook-events`; `--forward-subagent-text`; `--mcp-config`, `--strict-mcp-config`; `--plugin-dir`, `--plugin-url`; `--add-dir`; `--system-prompt`, `--append-system-prompt`, `--system-prompt-snapshot`; `--cloud`; `--remote-control`. Commands: `mcp`, `plugin`, `auto-mode`, `doctor`, `install`, `update`, `ultrareview`, `project`, `import`, `gateway`, `setup-token`.
- Absent from the help: `--max-turns`. It exists in print mode on the T1 page (CC-45; H-CC-04 is refuted in sources.md 5.2).
- Stated by the help: in print mode the workspace trust dialog is skipped, and settings files that fail validation are silently ignored (F-06).

F-15: print mode (`claude -p`) shows no trust dialog, runs project hooks and `.mcp.json`, and with no permission mode set can start in auto [S-603, S-601]. F-22: in such a run, a repository's own PermissionRequest hook can approve ask-gated calls (CC-55).

Not documented:

- The exit code for each result subtype. Where searched: headless (S-603) and agent-sdk/typescript (S-612) pages (Q-09).

## 11. Observability and cost control

Telemetry, cost fields and limits that bound spend (CC-49; budget flags in CC-45).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-49 | OpenTelemetry through `CLAUDE_CODE_ENABLE_TELEMETRY=1`, with metrics such as claude_code.cost.usage and claude_code.token.usage; project settings cannot enable it; `modelPricing` sets contracted rates for spend estimates | 2.1.289 | A | S-615, S-610, S-L10 | CUR | DOC |

Related statements placed elsewhere: `--max-budget-usd` and `total_cost_usd` in the json result (CC-45); a Workflow "+Nk" token target is a hard ceiling in the bundled 2.1.286 text only, UNV for 2.1.289 (F-25) [S-L09]; transcripts kept 30 days (CC-44); hook events (CC-22). CLI 2.1.278 help lists `--include-hook-events` and `--forward-subagent-text` [S-L07]. Since 2.1.286 a failing call sends at most 14 requests [S-601].

Not documented:

- /cost, /usage and status-line fields: not researched; the statusline page was saved in W2 and not read (Q-10).

## 12. Extensions

MCP, plugins and commands (CC-50, CC-51).

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| CC-50 | MCP scopes local, project and user; print mode loads a project `.mcp.json` without asking; `strictPluginOnlyCustomization` (managed) blocks user and project skills, agents, hooks and MCP | 2.1.289 | A | S-614, S-610 | CUR | DOC-B |
| CC-51 | Claude Code requires a Pro, Max, Team, Enterprise or Console account; the Code tab's own plan requirement was not read on the desktop page | 2.1.289 | D | S-607, S-115 | UNV | DOC |

Statements held outside the claims: CLI 2.1.278 help lists `--mcp-config`, `--strict-mcp-config`, `--plugin-dir`, `--plugin-url` and the commands `mcp` and `plugin` [S-L07]; the hook type `mcp_tool` is in the bundled schema [S-L10]; `allowManagedMcpServersOnly` is a managed-only key (CC-05).

Not documented: none for this section.

## 13. Current limits and open questions

### 13.1 Current limits

Each limit with its version range and surface, taken from the CUR claims that state a limit, from the ND claim and from findings F-13 to F-17 and F-22 to F-25. Obsolete limitations are in 1.4 and are not repeated here.

| id | limit | versions | surface | from |
|---|---|---|---|---|
| L-01 | Agent-tool subagents return free text, with no typed result contract | 2.1.289 | A | CC-17 |
| L-02 | Subagent concurrency defaults to 20 (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`, any positive number; not enforced with ultracode) and nesting to three layers (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`); only an agent whose `tools` include Agent can spawn another | 2.1.219 to 2.1.289 (settings: 2.1.289; ultracode exemption: 2.1.217) | A | CC-15, CC-16 |
| L-03 | Workflow: paid plans; 16 concurrent agents by default (1 to 256 through a setting, 2.1.269 and later); 1,000 agents per run (no setting documented); no mid-run user input beyond agent permission prompts and usage-limit waits, so stage sign-off needs one workflow per stage | 2.1.202 to 2.1.289 | A | CC-18 |
| L-04 | Agent teams need `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`; the team barrier is prompt-only (INS); desktop availability is not confirmed | 2.1.289 | A | CC-20 |
| L-05 | Background sessions are a research preview | 2.1.289 | C | CC-21 |
| L-06 | Hooks block only with exit code 2 (most events) or a deny decision; other exit codes and timeouts let the call proceed; PermissionRequest ignores exit 2; a red line carried by a hook depends on the hook being robust | 2.1.289 | A | CC-33, F-17 |
| L-07 | The Bash sandbox is not available on native Windows (UNA): commands run unsandboxed and `failIfUnavailable` makes Claude Code exit at startup; the bundled 2.1.286 text conflicts (E-2) | 2.1.289 | A | CC-34, F-16 |
| L-08 | Plan mode blocks file edits until the plan is approved, but shell commands during planning run unchecked where bypass permissions are available, or go to the classifier when auto mode is available | 2.1.289 | A | CC-36, F-28 |
| L-09 | Checkpoints and `/rewind` restore only edit-tool changes (the latest 100), not Bash effects, subagent edits or external edits | 2.1.289 | A | CC-38 |
| L-10 | A forked skill runs in the background by default and cannot prompt unless `background: false` | 2.1.285 to 2.1.289 | A | CC-39 |
| L-11 | CLAUDE.md and auto memory are context for the model, not enforced configuration (INS) | 2.1.289 | A | CC-10 |
| L-12 | Bash rules match the command text after compound commands are split and wrappers stripped, and are not a security boundary around a program; `Write(path)` rules never match | 2.1.289 | A | CC-32, CC-53, F-24 |
| L-14 | `--max-turns` and `--max-budget-usd` exist in print mode only; `claude --help` does not list every flag | 2.1.289 | C | CC-45 |
| L-15 | Print mode shows no workspace trust dialog; project hooks and `.mcp.json` run unless `--bare`; with no mode set a session can start in auto; settings files that fail validation are silently ignored (the bundled 2.1.286 text extends this to any broken settings file) | 2.1.289 | C | CC-47, F-15, F-06 |
| L-16 | Agents below the session's starting directory are not registered; root-level `agents/`, `skills/` and `commands/` folders are not discovered | 2.1.289 | A | CC-07, F-13 |
| L-17 | A worktree holds tracked files only; a subagent with `isolation: worktree` starts from the remote default branch and does not see uncommitted files | 2.1.289 | A | CC-42, CC-43 |
| L-18 | AGENTS.md is not yet read on Bedrock, Vertex or Foundry | 2.1.277 to 2.1.289 | A | CC-09 |
| L-19 | Transcripts are kept 30 days by default | 2.1.289 | A | CC-44 |
| L-20 | A `.claude/skills` folder below the starting directory and nested CLAUDE.md files do not load at startup, only on file access | 2.1.288 to 2.1.289 | A | CC-08 |
| L-21 | `autoMode` is ignored in project settings; project settings cannot enable telemetry | 2.1.289 | A | CC-29, CC-49 |
| L-22 | No native detection of no progress or of oscillation (ND); the nearest mechanism is auto mode stopping a turn after ten consecutive non-answers | 2.1.280 to 2.1.289 | A | CC-52 |
| L-23 | Approvers that are not people (a PermissionRequest hook, `canUseTool`, `--permission-prompt-tool`, the auto mode classifier) can answer a prompt; print mode runs project hooks without a trust dialog | 2.1.289 | A; C | CC-55, CC-47, F-22 |
| L-24 | The Workflow "+Nk" token ceiling is stated only in the bundled 2.1.286 text; the T1 workflows page calls its token warning advisory | 2.1.286 | A | CC-18, F-25 |
| L-25 | In print mode, the wait for background subagents or workflows ends after 10 minutes of idle waiting by default, and their partial results are dropped | 2.1.289 | C | CC-45 |

L-13 was removed in W4: it repeated two obsolete rows of 1.4 (F-14).

### 13.2 Open questions

Unverified (R2 UNV, whole or in part):

- CC-19: a workflow agent as a registered custom subagent (`agentType`) is read only in the bundled 2.1.286 text (S-L09), not on the T1 workflows page; UNV for 2.1.289.
- CC-51 (H-CC-14): the Code tab's own plan requirement was not read on the desktop page; UNV.
- CC-03: whether npm installs auto-update is contested between two reads of the same setup page (F-08, S-111 against S-607); UNV for npm.
- CC-20 (H-CC-10): availability of agent teams in the desktop app is not confirmed; UNV for the desktop.
- H-CC-11 (a hypothesis of sources.md 5.2, not one of the claims): the desktop Code tab has a worktree toggle, a Tasks pane and an Agent map; seen only in a search paraphrase (S-521); UNV.
- The Workflow "+Nk" token ceiling: bundled 2.1.286 text only (S-L09); UNV for 2.1.289 (F-25).
- CC-06: the managed-settings.json path on native Windows rests on S-L10 only.

Not documented (the items of the section lists; the section number is in brackets, the search record after it):

- (2) The managed-settings.json path on native Windows at T1 (Q-02).
- (4) Agent teams in the desktop app; the desktop app's built-in default mode (Q-03).
- (4) Workflow agentType at T1 (Q-04; see CC-19).
- (4) An explicit statement that no-progress detection is absent (Q-05).
- (6) Whether TaskCompleted honours exit 2: read by the W4-R1 audit, not re-read (Q-07).
- (7) AskUserQuestion inside subagents (Q-08).
- (10) The exit code for each result subtype (Q-09).
- (11) /cost, /usage and status-line fields: not researched (Q-10).

Not found (ND) and not researched:

- CC-52: no native detection of no progress or of oscillation was found (Q-05).
- Rows of section 14 whose first level is ND cite their search in the gap cell.
- Rows of section 14 that no W2 question covered, coded "not researched" (sources.md 4.1): P-2, G-2, SPEC-02 s3, SPEC-03 s2, SPEC-04 s3 and INV-SEC-03.

Conflicts between official sources (F-21), escalated at the W2 checkpoint:

- E-1: the version that made auto the built-in start for all plans is 2.1.283 in the docs [S-617] and 2.1.284 in the release notes [S-519]. Planner's resolution, pending the owner: 2.1.284 as the minimum version for "all plans".
- E-2: the native-Windows Bash sandbox is absent in the docs [S-611] and described in the bundled settings text [S-L10]. Planner's resolution, pending the owner: treated as UNAVAILABLE (UNA).
- E-3 (resolved in W4): the per-tag release notes of 2.1.269 [S-004] agree with the docs [S-505]; the release list [S-003] had misattributed the setting to 2.1.271 (F-26). Minimum 2.1.269.
- Plan-proposal section 6 records that both resolutions, and the reading R2.1 for undated pages, were presented at the W2 checkpoint and the owner raised no objection; no decision id was assigned, and the owner may still correct them.

## 14. Mapping to the repository's principles

Reading of the columns. These rules are shared with the Antigravity specification and were revised in W4 after the audits.

- Native mechanism: claim ids of this file (CC-nn), mapping items of sources.md 9.4 (MPn, Claude Code column) and primitive names of 9.3. A claim named only as context does not carry the row's R1.
- Min version: the highest of the lower bounds in the versions fields of the claims that carry the row's R1 (D-07). A claim that states only the reference contributes 2.1.289, because its first version is not stated; where clauses or surfaces differ, a bound per clause or surface follows. Most rows show 2.1.289, and both local surfaces are below it (F-27).
- Surface codes as in section 0.
- R1 is stated for the principle's defining property: per surface or clause, the strongest mechanism that covers it. Where coverage differs by surface or clause, the cell splits, the weakest level first, and the tally at the end counts that first level. Order: DOC-B, DOC, INS, then UNA and ND (no mechanism), then "not researched" (no W2 question covered the row's defining property; sources.md 4.1). An uncovered clause of the defining property is ND where a W2 search covered it and "not researched" otherwise; logic the repository supplies (a check script, a report format, an oracle) is not a harness clause and stays in the gap. No row is observed (R1.1).
- Approvals: a prompt is a stop, DOC-B where it is documented as blocking. Whether a person answers it depends on the host, because approvers that are not people can answer (CC-55, F-22); a cell that needs a person says so.
- Evidence: the S-ids of the cited mechanisms. Gap: facts only.

| id | principle | native mechanism (claim ids) | min version | surface | R1 | evidence (S-ids) | gap |
|---|---|---|---|---|---|---|---|
| P-1 | context/ is ground truth, read-only for agents during a run | Deny rules hold in every mode (CC-27, MP10); `Edit(path)` rules cover every file-writing tool (CC-32); redirect and `tee` targets are checked against Edit rules (CC-54); managed lock `allowManagedPermissionRulesOnly` (CC-31); Read deny on @-mentioned files (CC-35) | 2.1.289 | A | UNA (writes by other Bash commands on native Windows: no sandbox, CC-34, E-2); DOC-B (file tools, redirect and `tee` targets; Bash writes under the sandbox on macOS, Linux and WSL2) | S-604, S-605, S-104, S-610, S-601, S-611 | A Bash deny rule stops only the command forms it matches and is not a security boundary (CC-53, F-24); no claim says Edit rules check writes made by commands such as `cp` or `sed -i`, and the page names the sandbox for enforcement that does not depend on the command text; Read deny rules did not apply to @-mentioned files before 2.1.289, still so on desktop 2.1.286 and CLI 2.1.278 (F-14) |
| P-2 | skills are atomic, self-contained packages with no cross-skill dependency | Skill packages: frontmatter `allowed-tools`, `context`, `agent`, `background` and progressive loading (CC-40); root-level `skills/` folders are not discovered (CC-07) | 2.1.289 | A | not researched (a cross-skill dependency check; sources.md 4.1); DOC (skill packages: CC-40) | S-613, S-511, S-501 | Atomicity is a repository rule; no W2 question asked whether the harness checks dependencies between skills |
| P-3 | agents compose skills and declare their tools, model and limits | Frontmatter `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills` (CC-11); tool allowlist (CC-12, MP1); `maxTurns` (CC-13, MP2); model resolution (CC-23) | 2.1.289 | A | ND (a per-agent token or cost budget: MP3 found none); DOC-B (tools, `maxTurns`, model: CC-12, CC-13, CC-23) | S-501, S-504 | No frontmatter field caps tokens or cost (MP3 found budget caps only in print mode); how the `skills` field interacts with skill loading (CC-40) is not stated |
| P-4 | workflows are gated multi-agent orchestrations | Workflow scripts (CC-18); parallel Agent calls (CC-15); between runs, ask-rule prompts (CC-27, MP8) and AskUserQuestion (CC-37) | 2.1.289 | A | DOC (a person at the gate between runs: AskUserQuestion, CC-37; a person answers only where no machine approver is configured, F-22); DOC-B (orchestration and the stop at an ask rule: CC-18, CC-15, CC-27) | S-505, S-116, S-003, S-L09, S-501, S-110, S-604, S-610, S-L10 | No stage sign-off inside a Workflow run: a run pauses only for agent permission prompts and usage-limit waits, so sign-off needs one workflow per stage (CC-18); the gate sits in the main thread between runs |
| PH-1 | DISCOVERY is read-only | A `tools` allowlist without write tools (CC-12); plan mode blocks file edits until the plan is approved (CC-36, MP7); Explore and Plan are described without Edit and Write (S-L06) | 2.1.289 | A | DOC-B (a `tools` list without write tools: CC-12) | S-501, S-514, S-604, S-601, S-L06 | Plan mode is not read-only for shell commands: they run unchecked where bypass permissions are available, or go to the classifier when auto mode is available (CC-36, F-28); read-only Bash commands run without a prompt in every mode (CC-54) |
| PH-2 | MANIFEST: an explicit plan of intended changes | Plan mode and its approval prompt (CC-36, MP7); EnterPlanMode and ExitPlanMode in the 2.1.286 tool surface (S-L06) | 2.1.289 | A | DOC (plan mode and its approval prompt; nothing checks the plan: CC-36, S-L06) | S-514, S-604, S-601, S-L06 | Plan mode gates edits, not the manifest: no claim says the harness requires, stores or validates a plan; the approval prompt offers approve and switch to auto mode, approve with manual review of each edit, or keep planning (CC-36) |
| PH-3 | HUMAN GATE: a hard stop until a human approves, edits or rejects the manifest | Ask rules and prompts hold in every mode, and no mode auto-approves an explicit ask rule (CC-27, CC-28, CC-56, MP8); plan-mode approval (CC-36); AskUserQuestion (CC-37); foreground subagent prompts reach the user (CC-39) | 2.1.289 | A | DOC (a person answers only where no machine approver is configured, F-22: a PermissionRequest hook, `canUseTool` or `--permission-prompt-tool`, CC-55, CC-48, MP11; a project hook runs in an untrusted print-mode session, CC-47); DOC-B (the stop: CC-27, CC-28, CC-56) | S-604, S-602, S-603, S-617, S-514, S-104, S-601, S-610, S-L10, S-618, S-613, S-609 | dontAsk denies calls that would prompt, and print mode with no host denies them unless a PermissionRequest hook allows them (CC-28, CC-47): no person is asked; `askUserQuestionTimeout`, when set, auto-continues a pending question (CC-37); no stage sign-off inside a Workflow run (CC-18); a forked skill cannot prompt unless `background: false` (CC-39); the plan approval prompt offers approve and switch to auto mode, approve with manual review of each edit, or keep planning, with no separate reject (CC-36) |
| PH-4 | IMPLEMENTATION strictly against the approved manifest | `tools` allowlist and `disallowedTools` (CC-12, MP1); deny rules in every mode (CC-27, MP10); `permissionMode` field (CC-11) | 2.1.289 | A | ND (binding the run's actions to the approved plan: not stated in the pages read for MP1, MP7, MP8 and MP10); DOC-B (tools and paths: CC-12, CC-27) | S-501, S-604 | Rules limit tools and paths, not the content of a plan; Bash rules stop only the command forms they match (CC-53, F-24) |
| PH-5 | SELF-REVIEW and HANDOFF | Stop and SubagentStop hooks that block with exit code 2 or a block decision (CC-22, CC-33, MP5) | 2.1.289 | A | DOC-B (a Stop hook can refuse the stop: CC-33) | S-L10, S-609, S-601 | Hooks fail open on other exit codes and timeouts (CC-33, F-17); no claim describes a native handoff report; the W4-R1 audit read that TaskCompleted honours exit 2 (Q-07, not re-read) |
| EC-1 | max_iterations: a hard cap on loop count | `maxTurns` stops a subagent, output marked partial (CC-13, MP2); `--max-turns` in print mode (CC-45) | 2.1.289 (subagents: 2.1.246) | A; C | ND (the interactive main thread: MP2 found no turn cap); DOC-B (subagents: `maxTurns`, CC-13; print mode: `--max-turns`, CC-45) | S-501, S-602, S-603, S-612 | `--max-turns` is print mode only and absent from the 2.1.278 help (S-L07); the concurrency, depth and agent-count caps bound fan-out, not loop count, and those caps are defaults that can be changed, except 1,000 agents per Workflow run, which has no documented setting (CC-15, CC-16, CC-18, F-25) |
| EC-2 | no_progress: N iterations without measurable improvement | None found (CC-52, MP4); nearest: auto mode stops a turn after ten consecutive non-answers (2.1.280) | - | A | ND (Q-05) | S-517, S-522 | The nearest mechanism counts non-answers, not progress; no page states the absence, and two GitHub issues request detection (S-522) |
| EC-3 | oscillation: the loop revisits earlier states | None found (CC-52, MP4) | - | A | ND (Q-05) | S-517, S-522 | No detection of revisited states is documented; see EC-2 |
| EC-4 | budget: a token, time or cost ceiling | `--max-budget-usd` in print mode: at the cap spawning fails and background subagents stop (CC-45, MP3); a Workflow "+Nk" token target (S-L09) | 2.1.289 (print-mode budget enforcement: 2.1.217; Workflow token target: 2.1.286) | C; A | ND (the interactive session and each subagent: MP3 found no cap); DOC-B (print mode: `--max-budget-usd`, and a 10-minute idle ceiling on background work, CC-45); DOC (Workflow token target, bundled 2.1.286 text only, UNV for 2.1.289, F-25) | S-602, S-603, S-612, S-L09, S-505 | `--max-budget-usd` is print mode only, and the idle ceiling drops partial results (CC-45); the T1 workflows page calls its token warning advisory (S-505); the background command time limit applies only to unattended sessions since 2.1.288 (S-601) |
| EC-5 | success_predicate: stop when the goal is verifiably met | Stop and SubagentStop hooks that refuse the stop (CC-33, MP5); `--json-schema` validation (CC-46); Workflow `agent()` schema retried, up to 5 attempts (CC-18) | 2.1.289 (print: 2.1.278; Workflow: 2.1.202) | A; C | DOC-B (a hook's decision or a schema check stops or retries: CC-33, CC-46, CC-18) | S-609, S-601, S-602, S-L07, S-505, S-116, S-003, S-L09 | Hooks fail open on other exit codes and timeouts (CC-33); a schema checks shape, not that the goal is met; no claim states a harness-level success predicate |
| EC-6 | escalation_trigger: hand a condition to a human | A PreToolUse hook decision `ask` (S-L10; the hooks guide orders decisions deny, defer, ask, allow, CC-59); AskUserQuestion (CC-37); foreground subagent prompts reach the user (CC-39); machine approvers can take the call instead (CC-55, CC-48, MP11) | 2.1.289 | A; C | DOC (trigger: a hook's `ask` decision, S-L10, CC-59; delivery: AskUserQuestion and prompts, CC-37, CC-39; a person answers only where no machine approver is configured, F-22) | S-L10, S-604, S-610, S-618, S-613, S-601, S-609, S-603, S-608, S-612, S-107 | No claim defines a condition that triggers escalation by itself, so the trigger must be written as a hook or a rule; PermissionRequest ignores exit code 2 (CC-33); `askUserQuestionTimeout`, when set, auto-continues a pending question (CC-37) |
| G-1 | approval before any irreversible action (commit, push, deletion, external transmission) | Ask rules hold in every mode, and no mode auto-approves an explicit ask rule (CC-27, CC-28, CC-56, MP8); Bash ask rules apply to any matching subcommand (CC-53); `rm` and `rmdir` on a critical path are never auto-approved (CC-56); hooks can make shell writes prompt (2.1.287, S-601) | 2.1.289 | A | DOC (a person answers only where no machine approver is configured, F-22; a Bash ask rule stops only the command forms it matches, CC-53, F-24); DOC-B (the stop at a matching ask rule: CC-27, CC-28, CC-56) | S-604, S-602, S-603, S-617, S-514, S-104, S-601 | `git -C . push` escapes `Bash(git push *)` (CC-53), and on native Windows no sandbox bounds other command forms (CC-34, F-24); no claim classifies actions as irreversible; print mode with no host denies instead of asking unless a PermissionRequest hook allows the call (CC-47) |
| G-2 | an approval is bound to the content it approves | None researched; nearest: "don't ask again" saves rules that approve later calls by pattern (CC-53); a PreToolUse hook can rewrite the tool input (S-L10) | - | A | not researched (sources.md 4.1) | S-104, S-L10 (context only) | An approval with "don't ask again" becomes a saved rule per subcommand, bound to a pattern rather than to one call (CC-53); whether an approval survives a rewrite of the input is not stated |
| G-3 | a refusal escalates to the human and is never remediated automatically | None native: only text in the agent file or the prompt carries it | - | A | INS (channels exist, AskUserQuestion CC-37, `canUseTool` CC-48 and MP11, but no claim links a refusal to them) | S-604, S-603, S-610, S-L10, S-107 (context only) | dontAsk and `--permission-prompts none` deny without a prompt (CC-28, CC-47); with `--permission-prompts none`, Claude is told not to retry a denied request (CC-47, S-603), while a PermissionDenied hook can tell the model it may retry an auto-mode denial (CC-59); PermissionDenied is a hook event name in the bundled schema (S-L10) and its behaviour is not described |
| G-4 | no self-approval | Prompts go to the host's UI or callback (CC-27, CC-39); protected paths, among them `.claude`, are never auto-approved except in bypassPermissions and, in interactive terminal sessions with bypass permissions available, in plan mode (CC-56) | 2.1.289 | A | DOC (in auto mode the classifier, not a person, decides protected-path writes unless `--restricted` is set, CC-56; machine approvers set in settings answer prompts, CC-55, F-22); DOC-B (protected-path writes prompt in default and acceptEdits: CC-56) | S-604, S-618, S-613, S-601, S-514, S-104, S-609, S-603 | A PermissionRequest hook in project settings runs in an untrusted print-mode session (CC-47); who approves ExitPlanMode, and whether AskUserQuestion works inside subagents, are not documented (Q-08); `askUserQuestionTimeout`, when set, auto-continues a pending question (CC-37) |
| H1 | Component Inventory contract | Schema-validated agent outputs in a Workflow, up to 5 attempts (CC-18, MP6); `--json-schema` in print mode (CC-46) | 2.1.202 (Workflow); 2.1.278 (print) | A; C | UNA (Agent-tool subagents return free text, CC-17); DOC-B (Workflow and print mode: CC-18, CC-46) | S-505, S-116, S-003, S-L09, S-602, S-L07, S-501 | Schema output exists only inside a Workflow run and in print mode; no claim covers checking a contract's content beyond its schema |
| H2 | Agent Spec Package contract | Schema-validated agent outputs in a Workflow, up to 5 attempts (CC-18, MP6); `--json-schema` in print mode (CC-46) | 2.1.202 (Workflow); 2.1.278 (print) | A; C | UNA (Agent-tool subagents return free text, CC-17); DOC-B (Workflow and print mode: CC-18, CC-46) | S-505, S-116, S-003, S-L09, S-602, S-L07, S-501 | Schema output exists only inside a Workflow run and in print mode; no claim covers checking a contract's content beyond its schema |
| H3 | Prompt Package contract | Schema-validated agent outputs in a Workflow, up to 5 attempts (CC-18, MP6); `--json-schema` in print mode (CC-46) | 2.1.202 (Workflow); 2.1.278 (print) | A; C | UNA (Agent-tool subagents return free text, CC-17); DOC-B (Workflow and print mode: CC-18, CC-46) | S-505, S-116, S-003, S-L09, S-602, S-L07, S-501 | Schema output exists only inside a Workflow run and in print mode; no claim covers checking a contract's content beyond its schema |
| H4 | Audit Verdict contract | Schema-validated agent outputs in a Workflow, up to 5 attempts (CC-18, MP6); `--json-schema` in print mode (CC-46) | 2.1.202 (Workflow); 2.1.278 (print) | A; C | UNA (Agent-tool subagents return free text, CC-17); DOC-B (Workflow and print mode: CC-18, CC-46) | S-505, S-116, S-003, S-L09, S-602, S-L07, S-501 | Schema output exists only inside a Workflow run and in print mode; no claim covers checking a contract's content beyond its schema; after the fifth failed attempt the call fails with the last validation error, and `MAX_STRUCTURED_OUTPUT_RETRIES` changes the count (CC-18) |
| H5 | Handoff Report contract | Schema-validated agent outputs in a Workflow, up to 5 attempts (CC-18, MP6); `--json-schema` in print mode (CC-46) | 2.1.202 (Workflow); 2.1.278 (print) | A; C | UNA (Agent-tool subagents return free text, CC-17); DOC-B (Workflow and print mode: CC-18, CC-46) | S-505, S-116, S-003, S-L09, S-602, S-L07, S-501 | Schema output exists only inside a Workflow run and in print mode; no claim covers checking a contract's content beyond its schema |
| H6 | Executive deliverable package contract | Schema-validated agent outputs in a Workflow, up to 5 attempts (CC-18, MP6); `--json-schema` in print mode (CC-46) | 2.1.202 (Workflow); 2.1.278 (print) | A; C | UNA (Agent-tool subagents return free text, CC-17); DOC-B (Workflow and print mode: CC-18, CC-46) | S-505, S-116, S-003, S-L09, S-602, S-L07, S-501 | Schema output exists only inside a Workflow run and in print mode; no claim covers checking a contract's content beyond its schema; no claim covers validating a package of files |
| H7 | Shipped-tree verification against the engagement criteria | `-p --output-format json` result with result, session_id, total_cost_usd, structured_output, error subtypes and an exit code (CC-45, MP12); `--json-schema` (CC-46); Stop hooks (CC-33, MP5) | 2.1.289 | C; A | DOC-B (a headless run with a schema and an exit code, CC-45, CC-46; a Stop hook, CC-33) | S-602, S-603, S-612, S-L07, S-609, S-601 | No claim covers verifying a file tree; the exit code per result subtype is not documented (Q-09); hooks fail open on other exit codes and timeouts (CC-33) |
| INV-01 | Bounded execution: N_max, a typed exception, a safe terminal state or human escalation | `maxTurns` with partial, resumable output (CC-13, MP2); `--max-turns` and `--max-budget-usd` with error subtypes error_max_turns and error_max_budget_usd (CC-45, MP3) | 2.1.289 (subagents: 2.1.246) | A; C | ND (the interactive main thread: no turn or budget cap, MP2, MP3); DOC-B (subagents: CC-13; print mode: CC-45) | S-501, S-602, S-603, S-612 | A typed exception exists only as print-mode result subtypes (CC-45); a subagent's stop is marked as partial output (CC-13); the exit code per subtype is not documented (Q-09); the fan-out caps are defaults that can be changed (F-25) |
| INV-02 | Typed state channels between agents; no free-text operational state | Workflow `agent()` schema (CC-18, MP6); `--json-schema` in print mode (CC-46) | 2.1.202 (Workflow); 2.1.278 (print) | A; C | UNA (Agent-tool subagents return free text, CC-17); DOC-B (Workflow and print mode: CC-18, CC-46) | S-505, S-116, S-003, S-L09, S-602, S-L07, S-501 | Typed channels exist only inside a Workflow run and in print mode |
| INV-03 | Durable checkpoints, deterministic reconstruction and forking | Transcripts kept 30 days; `--continue`, `--resume`, `--fork-session` (CC-44); checkpoints and `/rewind` (CC-38); SendMessage resumes a finished subagent (CC-17); a workflow run resumes by replaying a cached journal (S-L09) | 2.1.289 | A | DOC (CC-44, CC-38, CC-17) | S-509, S-606, S-510, S-501, S-505, S-L09 | Checkpoints restore only edit-tool changes, the latest 100, not Bash effects, subagent edits or external edits (CC-38); transcripts are kept 30 days by default (CC-44); no claim states deterministic reconstruction of a session |
| INV-04 | Sandboxed tool execution; the model decoupled from the executor | Bash sandbox on macOS, Linux and WSL2 (CC-34, MP10); `sandbox` settings with network and filesystem lists, off by default (S-L10) | 2.1.289 | A | UNA (native Windows: no sandbox, CC-34, E-2); DOC-B (macOS, Linux and WSL2; shell commands only; off by default) | S-611, S-607, S-L10 | The sandbox covers shell commands only and is off by default (CC-34, S-L10); no claim states how the model is decoupled from the executor |
| INV-05 | Context anti-rot: pruned contexts, artifacts passed by reference | `omitClaudeMd` (CC-11); progressive skill loading (CC-40); `--autocompact` window (CC-41) | 2.1.289 | A | DOC (CC-11, CC-40, CC-41) | S-501, S-613, S-511, S-602, S-L07 | No claim states how a subagent's context is isolated from its parent's, how compaction behaves beyond the `--autocompact` window, or how artifacts are passed by reference; CLAUDE.md and auto memory are context, not enforced configuration (CC-10, INS) |
| SPEC-02 s2 | MCP tool contract (JSON-RPC 2.0, typed schemas) | MCP servers configurable, scopes local, project and user (CC-50) | 2.1.289 | A | ND (the protocol and typed tool schemas: not stated on the MCP page read in W2, S-614); DOC (MCP configuration: CC-50) | S-614, S-610 | Print mode loads a project `.mcp.json` without asking (CC-50); the hook type `mcp_tool` is in the bundled schema (S-L10) |
| SPEC-02 s3 | ACI primitives: paged viewer, atomic edit with a lint gate | None researched | - | - | not researched (sources.md 4.1) | - | No W2 question covered it; sources.md holds only the path-rule behaviour of edit tools (CC-32) and the checkpointing of edit-tool changes (CC-38) |
| SPEC-02 s4 | Sandbox taxonomy and execution limits | Bash sandbox (CC-34, MP10); `sandbox` network and filesystem lists (S-L10); limits: `maxTurns` (CC-13), `--max-turns` and `--max-budget-usd` (CC-45) | 2.1.289 | A; C | UNA (sandbox on native Windows: no sandbox, CC-34, E-2); ND (limits for the interactive main thread: MP2, MP3); DOC-B (sandbox on macOS, Linux and WSL2; limits for subagents and print mode: CC-13, CC-45) | S-611, S-607, S-L10, S-501, S-602, S-603, S-612 | sources.md names no sandbox levels beyond the platform split and `failIfUnavailable`; the sandbox covers shell commands only; the fan-out caps are defaults that can be changed (F-25); the only time limit named is the background command time limit, unattended sessions only since 2.1.288 (S-601) |
| SPEC-02 s5 | Trace streaming and OpenTelemetry conventions | `claude -p --output-format stream-json`, `--forward-subagent-text` and hooks (MP12, primitive stream_ipc_events); OpenTelemetry through `CLAUDE_CODE_ENABLE_TELEMETRY=1` (CC-49) | 2.1.289 (stream: 2.1.211) | C (stream); A (telemetry) | DOC (CC-49; primitive stream_ipc_events) | S-602, S-615, S-610, S-L10 | Project settings cannot enable telemetry (CC-49); sources.md does not say whether the metric and event names follow OpenTelemetry conventions for generative AI; `modelPricing` only sets rates for spend estimates (CC-49) |
| SPEC-02 s6 | Least privilege and exfiltration defences | `tools` allowlist (CC-12, MP1); deny rules in every mode (CC-27, MP10); managed locks (CC-31); `strictPluginOnlyCustomization` (CC-50); `blockReadsOutsideWorkingDirectories` (S-L10) | 2.1.289 | A | UNA (enforcement independent of the command text on native Windows: no sandbox, CC-34, E-2, F-24); DOC-B (tool allowlists, deny rules, managed locks: CC-12, CC-27, CC-31, CC-50) | S-501, S-604, S-610, S-614, S-L10, S-611, S-104 | Bash rules are not a security boundary around a program (CC-53): `curl` by another path or through `sh -c` escapes a `Bash(curl *)` deny; no claim names exfiltration defences as such; Read deny rules did not apply to @-mentioned files before 2.1.289 (CC-35, F-14) |
| SPEC-03 s2 | Lifecycle state machine | None researched; nearest: the hook events SubagentStart, SubagentStop, TaskCreated, TaskCompleted and Stop (CC-22) | - | - | not researched (sources.md 4.1) | S-L10, S-609 (context only) | No W2 question covered it; the event list is the nearest, 33 events (CC-22) |
| SPEC-03 s3 | Irreversibility levels 0, 1, 2 and HITL gates | Ask rules and prompts (CC-27, CC-28, MP8); deny rules (CC-27, MP10); the auto mode classifier sections allow, soft_deny and hard_deny (CC-29); `rm` and `rmdir` on a critical path never auto-approved (CC-56) | 2.1.289 | A | ND (classification into levels 0, 1 and 2: not stated in the pages read for MP8 and MP10); DOC-B (gates on matched rules: CC-27, CC-28, CC-56) | S-604, S-602, S-603, S-617, S-605, S-514, S-104 | Rules match a tool and a pattern (CC-32, CC-53) and the classifier has three sections (CC-29); critical-path removals are the only built-in irreversibility class found (CC-56) |
| SPEC-03 s4 | Interruption, approval and escalation protocol | Approval: ask rules and prompts (CC-27, CC-28, MP8); escalation: AskUserQuestion, `canUseTool`, `--permission-prompt-tool`, PermissionRequest hooks (CC-37, CC-48, CC-55, MP11); subagent prompts reach the user (CC-39); `--bg` commands agents, attach, logs, stop, rm, respawn (S-L07, names only) | 2.1.289 | A; C | DOC (escalation to a person through AskUserQuestion and prompts, a person answers only where no machine approver is configured, F-22; interruption: `--bg` command names only, S-L07); DOC-B (the stop at an ask rule: CC-27, CC-28) | S-604, S-602, S-603, S-617, S-610, S-L10, S-608, S-612, S-609, S-618, S-613, S-601, S-L07 | Approval, escalation and interruption are separate mechanisms, not one protocol; no claim describes interrupting a foreground subagent; print mode with no host denies prompts unless a PermissionRequest hook allows them (CC-47); `askUserQuestionTimeout`, when set, auto-continues a pending question (CC-37) |
| SPEC-03 s5 | Checkpointing and time-travel rollback | Checkpoints and `/rewind` restore edit-tool changes, the latest 100 (CC-38); `--resume`, `--continue` and `--fork-session` (CC-44) | 2.1.289 | A | DOC (CC-38, CC-44) | S-606, S-510, S-509 | `/rewind` does not restore Bash effects, subagent edits or external edits (CC-38); transcripts are kept 30 days by default (CC-44); no claim describes time travel of agent state beyond resume and fork |
| SPEC-04 s2 | Cognitive loops with N_max and state-hash cycle detection | N_max: `maxTurns` (CC-13, MP2) and `--max-turns` (CC-45); cycle detection: none found (CC-52, MP4) | 2.1.289 (subagents: 2.1.246) | A; C | ND (cycle detection, Q-05; N_max for the interactive main thread, MP2); DOC-B (N_max for subagents and print mode: CC-13, CC-45) | S-501, S-602, S-603, S-612, S-517, S-522 | No state-hash or revisit detection (CC-52); `--max-turns` is print mode only (CC-45) |
| SPEC-04 s3 | Retrieval and repository mapping | None researched | - | - | not researched (sources.md 4.1) | - | No W2 question covered it; sources.md holds only instruction-file and memory claims (CC-09, CC-10, CC-57) |
| SPEC-04 s4 | Self-correction and two-stage patch verification | Stop and SubagentStop hooks that block the stop (CC-33, MP5); Workflow schema retried on mismatch, up to 5 attempts (CC-18) | 2.1.289 (Workflow: 2.1.202) | A | DOC-B (a hook refuses the stop; a schema mismatch is retried: CC-33, CC-18) | S-609, S-601, S-505, S-116, S-003, S-L09 | Hooks fail open on other exit codes and timeouts (CC-33); the schema retry covers output shape only; no claim describes two-stage patch verification; after the fifth failed attempt the call fails with the last validation error (CC-18) |
| INV-EVAL-01 | Deterministic binary oracle; no LLM judge | Hooks that block with exit code 2 or a deny decision (CC-33, MP5); hook type `command` (S-L10); `--json-schema` (CC-46) | 2.1.289 | A; C | DOC (a `command` hook can run a deterministic check; the harness also offers prompt and agent hooks, so it does not exclude an LLM judge: CC-33, S-L10) | S-609, S-601, S-L10, S-602, S-L07 | Hooks fail open on other exit codes and timeouts (CC-33); the oracle itself is a repository script, not a harness mechanism |
| INV-EVAL-02 | Hermetic, zero-egress verification | Bash sandbox with network and filesystem lists (CC-34, MP10; S-L10) | 2.1.289 | A | UNA (native Windows: no sandbox, CC-34, E-2); DOC-B (macOS, Linux and WSL2; shell only, off by default) | S-611, S-607, S-L10 | The sandbox covers shell commands only and is off by default (S-L10); no claim states a zero-egress default; Bash rules are not a security boundary around a program (CC-53) |
| INV-EVAL-03 | Oracle concealment from the agent | Read deny rules in every mode (CC-27, MP10); `Read(path)` rules match reads (S-L10); input-redirect targets are checked against Read rules (CC-54); Read deny on @-mentioned files since 2.1.289 (CC-35) | 2.1.289 | A | UNA (reads by other Bash commands on native Windows: no sandbox, CC-34, E-2); DOC-B (file tools, input redirects and @-mentions: CC-27, CC-54, CC-35) | S-604, S-L10, S-104, S-601, S-611 | Read-only Bash commands such as `cat` and `grep` run without a prompt in every mode (CC-54), and no claim says a Read deny rule checks the files they read; before 2.1.289 Read deny rules did not apply to @-mentioned files, still so on the local surfaces (F-14) |
| INV-EVAL-04 | Full trajectory auditability | Transcripts kept 30 days (CC-44); `--output-format stream-json`, `--forward-subagent-text`, `--include-hook-events` (primitive stream_ipc_events; S-L07); OpenTelemetry (CC-49) | 2.1.289 | A; C | DOC (CC-44, CC-49; primitive stream_ipc_events) | S-509, S-602, S-L07, S-615, S-610, S-L10 | No claim states that every tool call and subagent step is recorded in the transcript or the stream; project settings cannot enable telemetry (CC-49); transcripts are kept 30 days by default (CC-44) |
| INV-SEC-01 | Host-controlled security boundary | Managed settings outrank all others (CC-04); managed-only keys (CC-05); managed locks (CC-31); deny rules in every mode (CC-27, MP10); `autoMode` ignored in project settings (CC-29); delivery by file or HKLM value (CC-06) | 2.1.289 | A | DOC-B (managed precedence, keys and locks: CC-04, CC-05, CC-31); the native-Windows settings-file path is UNV (S-L10 only, CC-06) | S-502, S-L10, S-503, S-518, S-610, S-604, S-605, S-002, S-515 | A broken settings file silently disables every setting in that file (S-L10, F-06); Read deny rules did not apply to @-mentioned files before 2.1.289 (CC-35, F-14); a project PermissionRequest hook can approve ask-gated calls in an untrusted print-mode session unless managed settings restrict hooks (CC-47, CC-55, CC-05) |
| INV-SEC-02 | Execution sandboxing and default-deny egress | Bash sandbox (CC-34, MP10); network and filesystem lists (S-L10) | 2.1.289 | A | UNA (native Windows: no sandbox, CC-34, E-2); DOC-B (macOS, Linux and WSL2; shell only, off by default) | S-611, S-607, S-L10 | The sandbox is off by default and covers shell commands only (S-L10, CC-34); no claim states a default-deny network policy |
| INV-SEC-03 | Taint tracking; data and instructions separated | None researched | - | - | not researched (sources.md 4.1) | - | No W2 question covered it; CLAUDE.md and auto memory are context for the model, not enforced configuration (CC-10, INS) |
| INV-SEC-04 | Asymmetric least privilege by mode: planning modes read-only | Plan mode blocks file edits until the plan is approved and routes shell commands by session (CC-36, MP7); `permissionMode` field (CC-11); a fork runs under its parent's permission mode since 2.1.285 and cannot exit plan mode (CC-39, CC-36) | 2.1.289 | A | DOC (shell commands during planning: unchecked where bypass permissions are available, classifier-reviewed when auto mode is available, CC-36, F-28); DOC-B (file edits blocked until the plan is approved: CC-36) | S-514, S-604, S-601, S-501, S-618, S-613 | Read-only Bash commands run without a prompt in every mode (CC-54); no claim ties a tool allowlist to a permission mode |
| INV-SEC-05 | Institutional circuit breaker | Primitive enforce_circuit_breaker: `maxTurns`, `--max-turns`, `--max-budget-usd` (CC-13, CC-45); default fan-out caps and the fixed 1,000 agents per Workflow run (CC-15, CC-16, CC-18) | 2.1.289 | A; C | ND (a breaker that trips on behaviour, no progress or oscillation, Q-05; any breaker for the interactive main thread, MP2, MP3); DOC-B (turn breakers for subagents, CC-13; turn and budget breakers in print mode, CC-45; the agent-count cap per Workflow run, CC-18) | S-501, S-602, S-603, S-612, S-110, S-505, S-116, S-003, S-L09, S-517, S-522 | The breakers trip on counts, budgets and caps, not on behaviour; the fan-out caps are defaults that can be changed, and 1,000 agents per Workflow run has no documented setting, and the subagent concurrency limit is not enforced with ultracode (F-25); the nearest behavioural stop is auto mode ending a turn after ten consecutive non-answers (2.1.280) |
| TC-SEC-01 | Host-controlled security boundary test | As INV-SEC-01: CC-04, CC-05, CC-31, CC-27 (MP10) | 2.1.289 | A | DOC-B (as INV-SEC-01); the native-Windows settings-file path is UNV (CC-06) | S-502, S-L10, S-503, S-518, S-610, S-604, S-002 | No block has been observed (R1.1); two deny-rule defects fixed in 2.1.289 remain on the local surfaces (CC-35, F-14) |
| TC-SEC-06 | Automatic HITL gate on high-risk actions | Ask rules (CC-27, MP8); the auto mode classifier sections (CC-29); PreToolUse hook `permissionDecision` ask (S-L10); hooks can make shell writes prompt (2.1.287, S-601); plan-mode approval (CC-36); critical-path removals never auto-approved (CC-56) | 2.1.289 | A | ND (classification by risk: not stated in the pages read for MP8 and MP10); DOC (a person answers only where no machine approver is configured, F-22; a Bash ask rule stops only the forms it matches, CC-53); DOC-B (the stop at a matching rule: CC-27, CC-56) | S-604, S-605, S-L10, S-601, S-514, S-104 | The gate fires on a tool and pattern rule (CC-32), not on a risk score; `askUserQuestionTimeout`, when set, auto-continues a pending question (CC-37) |
| TC-TOP-05 | Anti-context-rot and resource references | As INV-05: CC-11 (`omitClaudeMd`), CC-40, CC-41 | 2.1.289 | A | DOC (as INV-05) | S-501, S-613, S-511, S-602, S-L07 | As INV-05: no claim covers resource references or artifacts passed by reference |
| TC-SM-02 | Action irreversibility classification | As SPEC-03 s3: ask and deny rules (CC-27, CC-28, MP8, MP10), the classifier sections (CC-29), critical-path removals (CC-56) | 2.1.289 | A | ND (classification by irreversibility: not stated in the pages read for MP8 and MP10); DOC-B (rules on tools and patterns: CC-27, CC-28) | S-604, S-602, S-603, S-617, S-605, S-514 | Rules match a tool and a pattern (CC-32, CC-53); critical-path removals are the only built-in class found (CC-56) |
| TC-SM-03 | Mandatory HITL suspension on Level-2 actions | Ask rules and prompts hold in every mode, and no mode auto-approves an explicit ask rule (CC-27, CC-28, CC-56, MP8) | 2.1.289 | A | ND (classification into Level-2: not stated in the pages read for MP8 and MP10); DOC (a person answers only where no machine approver is configured, F-22; print mode with no host denies instead of suspending, CC-47); DOC-B (the suspension at a matching ask rule: CC-27, CC-28, CC-56) | S-604, S-602, S-603, S-617, S-514, S-104 | No stage sign-off inside a Workflow run (CC-18); a forked skill cannot prompt unless `background: false` (CC-39); `askUserQuestionTimeout` is never by default and auto-continues when set (CC-37) |
| TC-SM-08 | Side-by-side diff verification before changes reach disk | Desktop Manual mode shows each change as a diff to accept or reject (CC-58); plan mode blocks edits until approval (CC-36, MP7); ask rules and prompts (CC-27, MP8) | 2.1.289 | D; A | DOC (a person answers only where no machine approver is configured, F-22: in auto mode the classifier, not a person, checks actions, CC-58); DOC-B (desktop Manual mode asks before each edit and shows its diff: CC-58) | S-001, S-514, S-604, S-601 | Whether the diff is side by side is not stated; in print mode a call that would prompt is denied (CC-47); checkpoints restore only edit-tool changes (CC-38) |

Rows per first R1 level: DOC-B 7, DOC 16, INS 1, UNA 14, ND 14, not researched 6 (58 rows in all). The tally counts the first, weakest level of each cell. Before W4 the tally counted the strongest cited level: DOC-B 41, DOC 8, INS 1, UNA 0, ND 8.
