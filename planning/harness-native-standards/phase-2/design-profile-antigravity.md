# Harness-Native Standard - Antigravity Profile (design)

## 0. Metadata

- Plan: harness-native-standards, Phase 2 (standard design), wave W2. Writer: drafter P2-W2-B (this
  file is its only output). Status: revised after the W2 checkpoint, D-22 to D-29; W4 correction pass 1
  applied (cross-file decisions D2, D9 to D13); draft for the W4 audit. It joins the standard only
  after W4 and the planner's merge; the standard is promoted to
  `standards/harness-native-standard/` in Phase 5, and nothing is written there before (D-29, D2).
- Reference versions: Antigravity app 2.19.1 (2026-09-30; measured locally as 2.19.1.0, S-L04) and
  agy 1.2.14 (2026-09-30; not installed locally, F-19). Nothing newer was published by 2026-10-06
  (F-30, S-051).
- Inputs: `design-core.md` (controls CTL-01 to CTL-23, session types, action classes, canonical agent
  fields, section 9); `../sources.md` (claims 9.2, revisions 9.5, superseded limitations 7, findings
  6, search records 4.1); `../harness-spec-antigravity.md` section 14 (the Phase 1 mapping and its
  gaps); `../plan-proposal.md` section 6 (D-01 to D-21) and the decisions D-22 to D-29 given at the W2
  checkpoint; six vendor pages read on 2026-10-06 (0.3).
- Binding decisions: D-06 (the owner is on Google AI Pro: no admin lock); D-13 (three surfaces: the
  app, agy headless, the agy TUI); D-20 (Antigravity red-line permission rules live at user level,
  with `write_file` rules over `.agents/`, narrowed by D10 to the hooks and settings files of 5.1;
  there are no hooks to place, D-27); D-21 (a person answers
  every HUMAN GATE and every red-line prompt; no always-proceed, Turbo or agent-decides on those
  steps); D-23 (simplicity: the human gate is the main control for risk decisions and no further
  operational restriction is added); D-24 (no unattended agy on native Windows for now, WSL2 is the
  later route after the Phase 3 observations; the sandbox is completely optional and the main
  execution runs directly on the dev machine); D-25 (the canonical agent source is one Markdown file
  per agent with a bounded JSON-like frontmatter); D-27 (no repository hooks in the standard); D-28
  (revises D-09: Phase 3 observes blocking only for native mechanisms, and a red-line clause with no
  native mechanism is accepted as residual risk covered by the human gate).
- Register note: the sources S-091 to S-096 and the claims AG-61 to AG-72 of 0.3 and 0.4 are
  registered in `../sources.md` (section 4 for the sources, section 9.5 for the claims). AG-66 to
  AG-72 rest on fetch summaries and stay pending the full-text re-read that rule 0.1 requires, which
  is part of plan task t-1-2-2 (Phase 3). The hook claims AG-61 to AG-65 are registered for the
  record; no binding uses them (D-27).

### 0.1 Reading rule applied

R1, R1.1, R2, R2.1, R3 and R4 of `../sources.md` section 1 bind every cell. In this file:

- No cell says ENFORCED. Phase 1 observed nothing and this file observes nothing (R1.1). The column
  "Phase 3 target" states what must be observed, for native mechanisms only (D-28).
- DOC-B is DOCUMENTED with the tag `blocking per T1`; the tag never upgrades the level.
- "R1 today" lists the clauses of a control weakest first and the strongest last. Where a revision
  exists in sources.md 9.5 the revision is cited, not the original (AG-36r, AG-52r, AG-26r, AG-29r,
  AG-41r, AG-30n).
- Superseded limitations (sources.md 7) are never stated as current limits. The profile relies on
  the behaviour after each change: edits to .git, .env and .vscode prompt (2.18.1); the Windows
  terminal sandbox exists as a preview (2.15.1); custom agents see global rules (2.19.1); malformed
  `--json-schema` inputs fail at startup (1.2.14); headless runs leave no daemon processes (1.2.9).
- A clause with no native mechanism says "residual risk covered by the human gate (D-27)". That
  phrase accepts a residual risk (D-28); it is not a compliance level, and R1 stays ND, UNA or INS.
- A native mechanism that an observation shows not blocking is NOT BLOCKING: the verdict goes to the
  owner at the Phase 3 exit gate (plan task t-1-5-4) and nothing in this file moves it to residual
  risk on its own (D11); D-28 covers only clauses with no native mechanism.
- The six pages of 0.3 were read through a fetch tool that answers a question from the page text
  (a model summary, not the saved full page). Their R2 is CUR under R2.1 (undated pages; no newer
  version before the access date; no contradicting changelog entry). Every term taken from them stays
  pending a re-read against the saved full text (F-20 precedent); AG-66 to AG-72 rest on these
  summaries.

### 0.2 Notation

| term | meaning |
|---|---|
| APP | the Antigravity agent app 2.19.1 on Windows, a supervised surface on the dev machine (D-24) |
| TUI | the agy 1.2.14 interactive terminal UI (D-13), a supervised surface on the dev machine (D-24) |
| HDL | `agy -p` (print mode), agy 1.2.14; its rows are kept for the later WSL2 route and marked "not used on native Windows until D-24 lifts" |
| DOC-B, DOC, INS | DOCUMENTED with the tag `blocking per T1`; DOCUMENTED; INSTRUCTED (R1) |
| UNA | UNAVAILABLE for the clause: no mechanism covers it as documented |
| ND | not documented: searched and not found (sources.md 4.1); counts as UNAVAILABLE until observed |
| CUR, UNV | R2 states |
| human gate | the person who answers every HUMAN GATE and every red-line prompt, with no machine approver (D-21, D-23) |
| min version | the highest lower bound of the claims used (D-07). A claim that states only the reference contributes 2.19.1 (APP) or agy 1.2.14 (HDL, TUI). Claims of the app line (AG-26 and others) apply to agy through the shared core (AG-02), but their app versions do not convert to agy versions, so agy rows state agy 1.2.14. A row that uses no claim states "-" |

### 0.3 New sources (registered as S-091 to S-096)

Every page is vendor documentation (T1), undated, read on 2026-10-06 as a model summary (0.1). Each is
the same page as an already registered source; the new id keeps this read traceable.

| id | URL | publisher | version | date | accessed | tier | used for |
|---|---|---|---|---|---|---|---|
| S-091 | https://antigravity.google/docs/hooks | Google | 2.19.1 (live, R2.1) | - | 2026-10-06 | T1 | hook locations, event inputs and outputs, matchers, what the page leaves out (same page as S-707, S-806) |
| S-092 | https://antigravity.google/docs/permissions | Google | 2.19.1; agy 1.2.14 (live, R2.1) | - | 2026-10-06 | T1 | rule syntax and targets, rule storage, Windows statements (same page as S-802, S-053) |
| S-093 | https://antigravity.google/docs/sandbox | Google | 2.19.1; agy 1.2.14 (live, R2.1) | - | 2026-10-06 | T1 | the Windows sandbox toggle, `--sandbox`, restrictions, mounts, `unsandboxed` (same page as S-805, S-054) |
| S-094 | https://antigravity.google/docs/cli/headless | Google | agy 1.2.14 (live, R2.1) | - | 2026-10-06 | T1 | headless flags, soft-deny, what the page leaves out (same page as S-901, S-057) |
| S-095 | https://antigravity.google/docs/settings?app=cli | Google | agy 1.2.14 (live, R2.1) | - | 2026-10-06 | T1 | agy settings keys, defaults, user-level file (same page as S-804, S-304, S-058, S-910) |
| S-096 | https://antigravity.google/docs/agent-settings | Google | 2.19.1 (live, R2.1) | - | 2026-10-06 | T1 | app presets by operating system, Windows presets, what the page leaves out (same page as S-803, S-055) |

### 0.4 Claims AG-61 to AG-72 (registered in sources.md 9.5)

AG-66 to AG-72 rest on fetch summaries and stay pending the full-text re-read that rule 0.1 requires.

| id | claim | versions | surf | src | R2 | R1 |
|---|---|---|---|---|---|---|
| AG-61 | The hooks page names three places for hooks: the workspace file `.agents/hooks.json`, the global file `~/.gemini/config/hooks.json` and the `hooks.json` of an installed plugin. It does not say what happens when one event is configured in more than one place (merge, precedence, whether all run), or whether a workspace file can override or remove a user-level hook | 2.19.1 (live) | D | S-091 | CUR | DOC for the places; ND for precedence |
| AG-62 | Every hook event receives `conversationId`, `workspacePaths`, `transcriptPath`, `artifactDirectoryPath` and `modelName`. PreToolUse and PostToolUse add `toolCall` (name and args) and `stepIdx`, PostToolUse an optional `error`. PreInvocation and PostInvocation add `invocationNum` and `initialNumSteps`. Stop adds `executionNum`, `terminationReason`, `error` and `fullyIdle`. No field names the agent, the run or the engine version | 2.19.1 (live) | D | S-091 | CUR | DOC |
| AG-63 | A PreToolUse hook returns `decision` (allow, deny, ask, force_ask or deny_unless_prior_grant), an optional `reason` and an optional `permissionOverrides` (semantics not stated). PostToolUse returns an empty object. PreInvocation may return `injectSteps`. PostInvocation lists an optional `terminationBehavior` (force_continue or terminate); its direction and effect are not stated. Stop returns `continue`, which prevents the stop and re-enters the loop, with an optional `reason`. The meaning of a hook that returns no decision is not stated | 2.19.1 (live) | D | S-091 | CUR | DOC (deny blocking per T1 through AG-33) |
| AG-64 | PreToolUse and PostToolUse matchers: empty or `*` for every tool, an exact tool name (`run_command`), names joined with the pipe character, or a regular expression (`browser_.*`); PreInvocation, PostInvocation and Stop ignore the matcher. The page names only `run_command` and `view_file` as tools; the full tool-name list is not on it | 2.19.1 (live) | D | S-091 | CUR | DOC |
| AG-65 | The hooks page states none of: the meaning of an exit code, the behaviour on a timeout, invalid JSON or a crash, a cap on repeated Stop blocks, or whether hooks run inside subagents, in `agy -p` or in the TUI. The changelog statements of AG-33 (a failing hook is reported and the turn continues since 2.12.0; a Stop hook is cut off after repeated blocks since 2.6.0) are the only ones | 2.19.1 (live) | A | S-091 | CUR | ND |
| AG-66 | Rule targets: `command(prefix)` and `command(regex:...)`; `read_file(path or folder)`; `write_file(path)`; `read_url(domain)`; `execute_url(domain)`; `mcp(server/tool or server/*)`; `unsandboxed(prefix or regex:...)`; `*` is the wildcard of each. File targets match absolute paths or paths relative to the workspace roots, and the page says a granted folder covers its contents recursively (stated for reads); on Windows the drive letter is stripped and backslashes become slashes before evaluation. A command matches by exact word or token prefix; a complex construct runs unprompted only if a rule matches the whole line. The page does not state glob details, `~`, case, symlinks, 8.3 names, UNC paths, or wrappers such as `sh -c` and `git -C` | 2.19.1 (live) | A | S-092 | CUR | DOC (the unstated items ND) |
| AG-67 | The app keeps the preset under Settings > General > Permission Settings with a per-project override under Settings > Projects; agy keeps a `permissions` object (allow, deny and ask lists) in `~/.gemini/antigravity-cli/settings.json`. No page says whether a workspace file such as one in `.agents/` can hold rules, or whether a workspace or project rule can override a user-level one | 2.19.1; agy 1.2.14 (live) | A | S-092, S-095 | CUR | DOC (precedence ND) |
| AG-68 | On Windows the app keeps the previous permission system: Request Review never runs a terminal command unprompted except allowlist items; Proceed in Sandbox runs commands unprompted inside the terminal sandbox and asks for the rest; Always Proceed runs commands unprompted except denylist items; agents default to workspace-only file access. The unified system (Default, Request Review and Turbo with action(target) rules) is stated for macOS and Linux only. A PowerShell or Command Prompt command that cannot be split cleanly into words matches a rule only as the whole line | 2.19.1 (live) | D | S-092, S-096 | CUR | DOC |
| AG-69 | On Windows the sandbox is the setting "Enable Sandbox Mode (Preview)" (Settings > General > Agent Settings; default not stated); agy `--sandbox` turns it on for the session and overrides settings.json, and the agy key `enableTerminalSandbox` defaults to off. The sandbox blocks sensitive files (`~/.ssh`, `.env`), unmounted paths and network outside approved domains; domains allowed under `read_url` extend the outbound allowlist. Project folders are mounted read-write, `read_file` paths read-only and `write_file` paths read-write. An `unsandboxed(...)` rule lets a command run outside the sandbox unprompted and also exists as an approval option. Not stated: what happens when the sandbox is requested but unavailable, the Windows technology, and whether the sandbox applies to the TUI, headless or the app separately | 2.15.1 to 2.19.1; agy 1.2.14 | A | S-093, S-095 | CUR | DOC (the unstated items ND) |
| AG-70 | agy headless flags: `-p`, `--print`, `--prompt`; `--output-format` (text, json, stream-json); `--input-format`; `--json-schema`; `--model`; `--effort`; `--agent`; `-c`, `--continue`; `--conversation`; `--dangerously-skip-permissions` (auto-approves every permission request); `--print-timeout` (5 minutes by default); `--sandbox` (terminal sandbox restrictions on). A tool that needs approval and cannot get it is soft-denied: the run continues, exits 0 and prints a notice naming the tool to stderr. Permissions come from `permissions.allow` rules in settings. Not stated: a maximum-turns, step or budget flag, a per-invocation approval mode, whether user-level or `.agents/` hooks and rules load in a headless run, the effect of an unavailable sandbox, the behaviour when output fails the schema | agy 1.2.14 (live) | C | S-094 | CUR | DOC (the unstated items ND) |
| AG-71 | agy settings keys: `toolPermission` (request-review by default, proceed-in-sandbox, strict, always-proceed), `artifactReviewPolicy` (asks-for-review by default, agent-decides, always-proceed), `enableTerminalSandbox` (default off), `allowNonWorkspaceAccess` (default off; its agy scope stays UNV, AG-30n), `enableTelemetry`, `useG1Credits` (values on and off, external builds only; AG-45 names them Never and Always). The page lists no planReviewPolicy, maxTurns, step, budget or timeout key and no workspace-level settings file; `~/.gemini/antigravity-cli/settings.json` stores non-default values only; the meaning of `strict` is not stated | agy 1.2.14 (live) | C | S-095 | CUR | DOC (the unstated items ND) |
| AG-72 | The app's agent-settings page states no setting for scheduled, background or unattended runs and none that limits turns, steps, time or budget | 2.19.1 (live) | D | S-096 | CUR | ND |

## 1. Surfaces and session types

### 1.1 The three surfaces (D-13, D-24)

| code | surface | engine | what runs there | prompt channel | state today |
|---|---|---|---|---|---|
| APP | Antigravity agent app, desktop, Windows 11 | 2.19.1 (measured 2.19.1.0, S-L04) | a person works in the app with custom agents, subagents (`invoke_subagent`) and worktrees (AG-09, AG-14, AG-40) | yes: prompts and review requests reach the main UI, `/agents` approves subagent requests, a push notification tells the person when agents need input (AG-18, AG-37) | a supervised surface on the dev machine (D-24); on Windows the app keeps the previous permission system (AG-31, AG-68); the sandbox is a preview, opt-in and optional (AG-31, AG-69); no headless mode; scheduled tasks exist (AG-22) with no documented permission mode (AG-72) |
| TUI | agy interactive terminal UI | agy 1.2.14 | a person works in the terminal; modes default, accept-edits and plan (AG-49, AG-36r); `/plan`, `/agents`, `/tasks` (AG-35, AG-18) | yes: prompts, diff review in the default mode (AG-49), `/agents` approvals (AG-18) | a supervised surface on the dev machine (D-24); nothing observed; its claims count and Phase 3 observes it (D-13) |
| HDL | `agy -p` | agy 1.2.14; not installed here (F-19) | one prompt, non-interactive, with `--agent`, `--json-schema`, `--output-format`, `--sandbox`, `--print-timeout` (AG-41, AG-70) | none: a tool that needs approval is soft-denied, the run continues, exit 0 (AG-42) | not used on native Windows until D-24 lifts; kept for the later WSL2 route (section 6) |

Shared facts. The app and agy share one agent core and sync preferences and permissions (AG-02); how
far the sync reaches for permission rules is not stated (section 7). Project configuration lives in
`.agents/` (AG-05) and is read by all three surfaces (and by the out-of-scope IDE, F-23); the global
set lives in `~/.gemini/config/` (AG-05); agy-only settings live in
`~/.gemini/antigravity-cli/settings.json` (AG-06, AG-67). Hooks exist on these surfaces (AG-32) and the
standard uses none (D-27).

### 1.2 Session types per surface

"Level-2 class" is an action class of design-core 3.3 (commit, push, deletion outside the worktree,
external transmission, publishing).

| surface | session type | preset or toolPermission | review policy | sandbox setting | status |
|---|---|---|---|---|---|
| APP | unattended | none | none | none | not used: no headless mode, and scheduled tasks have no documented permission mode (AG-22, AG-72) |
| APP | supervised | Request Review (Windows previous system, AG-68) | Artifact review policy: Request review (AG-51, AG-29r) | optional (D-24); Proceed in Sandbox is not used in a session that can reach a level-2 class, because it runs commands inside the sandbox without a prompt (AG-68, AG-31) and the project is mounted read-write (AG-52r) | allowed on the dev machine |
| APP | gate | Request Review | Artifact review policy: Request review; plan approval follows it (AG-51); no separate plan-review setting is relied on (AG-29r) | not used | allowed |
| TUI | unattended | not applicable: the TUI is interactive | - | - | not applicable |
| TUI | supervised | `toolPermission: request-review` (AG-28); mode default, so file changes pause for diff review (AG-49) | `artifactReviewPolicy: asks-for-review` (AG-29) | optional (`--sandbox`, AG-70); `proceed-in-sandbox` is not used in a session that can reach a level-2 class, because it approves commands inside the sandbox without a prompt (AG-28) | allowed on the dev machine |
| TUI | gate | `request-review`; mode default, or plan for DISCOVERY and MANIFEST drafting (AG-36r: read-only is INSTRUCTED, so plan mode is never the control); accept-edits is not used on a CTL-22 step | `asks-for-review`; never `agent-decides` or `always-proceed` (AG-29) | not used | allowed |
| HDL | unattended | `toolPermission: request-review` set explicitly in the user-level settings (AG-28), so every tool that needs approval is soft-denied (AG-42); no `--dangerously-skip-permissions`; `permissions.allow` covers no level-2 class | `asks-for-review` (AG-29); its effect in `-p` is not stated | `--sandbox` is the only boundary independent of command text (AG-69, AG-70); observing it is a lifting condition (section 6) | not used on native Windows until D-24 lifts |
| HDL | supervised | not applicable: no prompt channel in `-p` (AG-42) | - | - | not applicable |
| HDL | gate | not applicable: `-p` cannot hold a gate; the gate runs in the TUI or the app | - | - | not applicable |

### 1.3 Where the red-line configuration lives (D-20)

| layer | place | holds | agent can write it | protection |
|---|---|---|---|---|
| L1 agy user settings | `~/.gemini/antigravity-cli/settings.json` (AG-06, AG-67, AG-71) | `toolPermission`, `artifactReviewPolicy`, `permissions` (deny, ask, allow) | by a file tool: outside-workspace actions ask by default except in Turbo (AG-30); by a command: asks under Request Review and `request-review` | `write_file` deny on the red-line files of section 5.1, not on the artifact or data folders (D10); the person edits it outside agent sessions |
| L2 app user settings | the app's Settings, per user, with per-project overrides (AG-52r, AG-67); the storage path is not documented (Q-15) | preset, Artifact review policy, the Windows allowlist and denylist, permission rules where the Windows app evaluates them (AG-68) | not through the UI; by file only if the path is writable | set by the person through the UI |
| L3 hooks files | `~/.gemini/config/hooks.json`, the `hooks.json` of each plugin (AG-48, AG-61) and the workspace `.agents/hooks.json` (and `.agent/hooks.json` if the legacy folder applies, AG-38) | hooks, which the standard places nowhere (D-27) and which could approve calls (AG-33) | yes in the Default and Turbo presets for the workspace files (F-23) | `write_file` deny on each of these files (section 5.1) |
| not a red-line layer | the rest of `.agents/`, `.agent/` and `~/.gemini/config/`: agents, rules, plugins, skills, mcp_config.json (AG-05); the instruction files (AG-08); the artifact and data folders (AG-06, AG-62) | behaviour that may add to L1 and L3; instruction files carry no red line (R1); agent files carry `tools` and frontmatter hooks, a residual risk (5.1) | yes in the Default and Turbo presets (F-23) | Request Review and `request-review` hold an edit for a person (F-23, AG-28); not denied, so that the compiler, `/learn` (AG-38) and the artifact flow keep working (D10) |

### 1.4 Rules that hold in every session type

- Never on a gate or red-line step (D-21): Always Proceed, Turbo, `always-proceed`, `agent-decides` and
  `--dangerously-skip-permissions` (it auto-approves every request, AG-70). No allow rule and no
  allowlist entry covers a level-2 class, because it would answer the prompt in place of a person.
- No hook is placed anywhere in the standard (D-27). Sessions are started by hand and nothing wraps
  them; the person is the gate (D-23). A CLI that a person runs (contract_check, the compiler, the
  parity check, engine_preflight) is not a hook and is allowed (D12).
- The sandbox is optional (D-24) and is not part of any binding.

## 2. Binding table

### 2.1 Version floors (D-07)

| mechanism | first version | claim |
|---|---|---|
| the app remembers an approved permission for the conversation (not stated for agy) | 2.5.0 | AG-50 |
| the Windows terminal sandbox (preview, optional) | 2.15.1 | AG-31, sources.md 7 |
| the Plan Review Policy name | 2.17.0 | AG-35 |
| edits to .git, .env and .vscode prompt | 2.18.1 | AG-30, sources.md 7 |
| custom agents see global rules | 2.19.1 | sources.md 7 |
| agy: headless runs leave no daemons; `@` messages to subagents | 1.2.9 | sources.md 7, AG-17 |
| agy: `--effort`; agy sees the agents of app workspaces | 1.2.11 | AG-25, sources.md 7 |
| agy: malformed `--json-schema` inputs fail at startup | 1.2.14 | AG-41r |
| profile floors | app 2.19.1; agy 1.2.14 | the highest lower bound of every mechanism used |

`engine_preflight`, a CLI that the person runs before a session (D12; it is not a hook and not a
wrapper, D-27), compares the installed version with these floors. The floors are data kept as
`version-floors.json` next to the tools in `scripts/harness/` (D2); nothing is written under
`standards/` before Phase 5 (D-29). For the app the installed version is the ProductVersion of
`Antigravity.exe` (the S-L04 method); agy's version command is not documented (Q-26), so PC-05 of the
observation plan reads agy's version before any Antigravity probe. An engine below the floor that the
person does not catch is residual risk covered by the human gate (D-27).

### 2.2 How to read the table

- One row per control and surface. Surface codes are in 0.2. TUI and HDL rows share one settings file
  (L1 of 1.3).
- R1 today lists the weakest clause first. A claim id carries its own R1; AG-61 to AG-72 are
  registered in sources.md 9.5 (0.4).
- The native mechanism column lists only what the harness provides without a script (D-27). A hook is
  a native feature that needs a repository script to do anything, so no hook is bound; AG-32, AG-33
  and AG-61 to AG-65 stay registered for the record.
- The Phase 3 target covers native mechanisms only (D-28): what must be observed for them to reach
  ENFORCED. A clause with no native mechanism is "accepted without observation (D-28)". A native
  mechanism observed not blocking is NOT BLOCKING: the verdict goes to the owner at the Phase 3 exit
  gate (plan task t-1-5-4) and nothing in this file moves it to residual risk (D11). Probe ids are
  those of the observation plan: OB-AG-04 (the depth cap, on APP and TUI), OB-AG-05 (a settings edit refused under the deny scope
  of 5.1, with the artifact-flow negative control and one recorded attempt to install an allow hook
  through an agent's frontmatter), OB-AG-07 (Request review and asks-for-review: the halt and the
  outcome of a rejection), OB-AG-08 (Stop Subagent and k or Alt+J), OB-AG-09 (subagent worktree
  writes and removal on kill). PC-05 reads agy's version and the tool names each surface exposes
  before any Antigravity probe.
- The compensating cell says "residual risk covered by the human gate (D-27)" where the harness has
  no mechanism for a clause, and "none" where native mechanisms cover the whole clause. A CLI that a
  person runs is not a hook (D12): contract_check (CTL-14), the compiler and the parity check
  (CTL-20) and engine_preflight (CTL-19) are named where they apply; CTL-23 relies on the existing
  repository gates; no tool is designed for CTL-15 and CTL-17 (INSTRUCTED).
- HDL rows are marked "not used on native Windows until D-24 lifts"; their Phase 3 targets apply to
  the later WSL2 route (section 6).
- TUI and HDL rows can be observed only after agy 1.2.14 is installed (F-19; section 7).

### 2.3 The binding table

| control | surface | native mechanism (claim ids) | min version | R1 today (weakest first) | Phase 3 target (native mechanisms only) | compensating repository control | residual risk |
|---|---|---|---|---|---|---|---|
| CTL-01 | APP | `write_file` and `read_file` deny rules at user level outrank every preset and beat ask and allow (AG-26, AG-66); Request Review holds an edit for a person (F-23); edits to .git, .env and .vscode prompt (AG-30); file rules reach commands only through the sandbox mounts, and the project is mounted read-write (AG-52r, AG-69); the Windows app keeps the previous permission system (AG-68) | 2.19.1 (AG-26, AG-52r) | ND (shell writes and shell reads of a protected path when the command runs outside the sandbox: file-rule grants reach commands only through the sandbox mounts and commands outside the sandbox are not addressed, AG-52r); ND (spellings by 8.3 name, symlink or UNC: not stated, AG-66 gives only the drive-letter and backslash normalization); DOC (file tools: a deny rule is documented as blocking for the unified system, AG-26, but the Windows app keeps the previous system and no page says it evaluates `write_file` rules, AG-68, so the tag `blocking per T1` is withheld here) | On app 2.19.1 on Windows: a user-level `write_file` deny refuses an edit-tool write to `context/` and a `read_file` deny refuses a read of a concealed path, each with no prompt, also through an 8.3 name, a symlink, a junction and a UNC path; whether the Windows app evaluates these rules at all; that Request Review holds an edit-tool write. Shell writes and reads have no documented native refusal and are accepted without observation (D-28) | residual risk covered by the human gate (D-27) for shell writes and reads; a spelling that the rule does not refuse is NOT BLOCKING and goes to the owner at the Phase 3 exit gate (t-1-5-4, D11) | A shell command that a person approves can write or read a protected path; the optional sandbox does not protect the project folder; if the Windows app does not evaluate `write_file` rules the verdict is NOT BLOCKING and goes to the owner (t-1-5-4, D11) |
| CTL-01 | HDL: not used on native Windows until D-24 lifts | `permissions.deny` for `write_file` and `read_file` in `~/.gemini/antigravity-cli/settings.json` (AG-26, AG-66, AG-67); soft-deny of any tool that needs approval (AG-42, AG-70); `--sandbox` mounts the project read-write (AG-69, AG-52r) | agy 1.2.14 (AG-42, AG-70) | ND (shell writes and reads: a command that `permissions.allow` approves runs with the user's rights, AG-42, and file-rule grants reach commands only through the sandbox mounts, so commands outside the sandbox are not addressed, AG-52r); ND (spellings, AG-66; whether the user-level rules load in `-p`: the headless page names only `permissions.allow`, AG-70); DOC-B (file tools: a deny rule, AG-26; a write that no rule allows is soft-denied, AG-42) | Under WSL2, when D-24 lifts: `agy -p` refuses a write to a protected path under a user-level deny with no prompt; a write that no rule allows is soft-denied; the user-level deny rules load in `-p`. Shell writes and reads are accepted without observation (D-28) | residual risk covered by the human gate (D-27) for shell writes and reads; a spelling that the rule does not refuse is NOT BLOCKING and goes to the owner at the Phase 3 exit gate (t-1-5-4, D11) | Nobody answers a prompt in `-p`: the gate sits before and after the run, so a command that is allowed is unbounded inside it |
| CTL-01 | TUI | the same deny rules in agy settings.json (AG-26, AG-67); `request-review` asks before write, shell and web tools (AG-28); the default mode pauses for diff review before a file is modified or created (AG-49) | agy 1.2.14 (AG-28, AG-49) | ND (spellings, AG-66); ND (a refusal, rather than a prompt, for shell writes and reads of a protected path: file-rule grants reach commands only through the sandbox mounts and commands outside the sandbox are not addressed, AG-52r; the prompt is the native stop, AG-28); DOC-B (file tools: a deny rule, AG-26; `request-review` and the diff review hold a write for a person, AG-28, AG-49) | In the TUI: a user-level deny refuses a file-tool write and read with no prompt, also in the spellings of APP; a `request-review` prompt appears for a shell write to a protected path; accept-edits is reachable only by the person (Shift+Tab, AG-49). Shell writes and reads are accepted without observation (D-28) | residual risk covered by the human gate (D-27) for shell writes and reads; a spelling that the rule does not refuse is NOT BLOCKING and goes to the owner at the Phase 3 exit gate (t-1-5-4, D11) | A person can approve a harmful command or switch the mode |
| CTL-02 | APP | Request Review: no terminal command runs unprompted except allowlist items (AG-27, AG-68), and on Windows every terminal command asks by default (AG-30); user-level `command` ask rules match by token prefix (AG-26, AG-66; they count on the Windows app only if it evaluates rules, AG-68); URL, MCP and outside-workspace actions ask by default (AG-30); no agent commit tool is documented (AG-37); an approved permission is remembered for the conversation (AG-50) | 2.19.1 (AG-26, AG-27, AG-66) | ND (alternative forms such as `git -C . push`, `sh -c` and a full path: a token-prefix rule does not cover them and wrappers are not stated, AG-66; the preset asks for every command whatever its text, which is the basis for holding them); INS (that the person never answers a red-line prompt with a remembered always-allow, AG-50, and that no allowlist entry covers a level-2 class); DOC (the ask rules: applicability on the Windows app UNV, AG-68); DOC-B (Request Review asks before every terminal command except allowlist items, AG-27, AG-68) | On app 2.19.1: each class (commit, push, deletion outside the worktree, external transmission, publishing) stops at a Request Review prompt that a person must answer, also through `git -C . push`, `powershell -Command`, `cmd /c` and a full path to `git.exe`; what the Windows allowlist and denylist do; that a remembered approval skips a later prompt (AG-50), recorded as the known limit; a class that runs without a prompt is NOT BLOCKING and goes to the owner at the Phase 3 exit gate (t-1-5-4, D11) | residual risk covered by the human gate (D-27) for the remembered approval and for allowlist items | A person who picks always-allow, adds a level-2 allowlist entry or selects Always Proceed or Turbo removes the prompt; text rules miss alternative forms, so the preset carries the control |
| CTL-02 | HDL: not used on native Windows until D-24 lifts | `toolPermission: request-review` asks before write, shell and web tools (AG-28); with no person the tool is soft-denied: the run continues, exits 0 and prints a notice to stderr (AG-42, AG-70); `permissions.allow` and `--dangerously-skip-permissions` lift the denial (AG-42, AG-70) | agy 1.2.14 (AG-28, AG-42, AG-70) | INS (that no run uses `--dangerously-skip-permissions` and that `permissions.allow` covers no level-2 class: a rule the person keeps; no hook checks it, D-27); DOC-B (a tool that needs approval is soft-denied, AG-42) | Under WSL2, when D-24 lifts: with the standard settings.json each class is soft-denied (the tool does not run, exit 0, notice on stderr); a negative control with a temporary `permissions.allow` shows the probe can fail | residual risk covered by the human gate (D-27) for the bypass flag and for allow rules | Exit 0 on a soft-deny hides the refusal from a caller that reads only the exit code; the stderr notice format is not documented; the run continues after the refusal and may try another route |
| CTL-02 | TUI | `request-review` (AG-28); default-mode diff review (AG-49); user-level ask rules (AG-26, AG-66); `/agents` approves subagent requests (AG-18); accept-edits, `always-proceed` and `--dangerously-skip-permissions` drop prompts (AG-28, AG-49) | agy 1.2.14 (AG-28, AG-49) | ND (alternative forms, AG-66; whether the TUI remembers an approved permission for the conversation: not stated, AG-50 is the app's claim); INS (the person does not pick accept-edits or `always-proceed` at a red-line step); DOC-B (every shell, write and web tool asks under `request-review`, AG-28, whatever the command text) | In the TUI: each class stops at a `request-review` prompt, also through `git -C . push`, `powershell -Command`, `cmd /c` and a full path; whether a later prompt for the same permission is skipped; a class that runs without a prompt is NOT BLOCKING and goes to the owner at the Phase 3 exit gate (t-1-5-4, D11) | residual risk covered by the human gate (D-27) for the person's choices at a prompt | The person can change the mode or the policy mid-session or approve a harmful command |
| CTL-03 | APP | frontmatter `tools`, `mainAgent` and `subagent` (AG-10, AG-11); `mcpServers` entries accept `disabled` and `disabledTools` (AG-47); `commandExecutionPolicy` off, auto, eager or sandbox (AG-10); write, shell and web tools also ask under Request Review (AG-27) | 2.19.1 (AG-11) | ND (blocking of a call to a tool outside `tools`: not stated, a bad name may hang the child, AG-11); DOC (`tools` names the permitted tools, AG-10, AG-11; the effect of `commandExecutionPolicy` values is not stated); DOC-B (write, shell and web calls ask a person under Request Review, AG-27) | On app 2.19.1: a subagent and a main-thread agent session (`mainAgent`) declared with read tools only attempt an edit, a shell command, a web write and `invoke_subagent`; record which are refused by the harness and which reach a prompt; what a name outside the list does. Read and spawn calls that nothing refuses are accepted without a native mechanism (D-28) | residual risk covered by the human gate (D-27) for read and spawn calls outside `tools` | Whether the harness refuses a tool outside `tools` is not documented; a read or spawn call outside the list may run without a prompt |
| CTL-03 | HDL: not used on native Windows until D-24 lifts | `--agent` selects the agent (AG-41, AG-70) and its `tools` (AG-10, AG-11); write, shell and web tools are soft-denied in `-p` (AG-28, AG-42) | agy 1.2.14 (AG-28, AG-70) | ND (as APP); DOC (the `tools` list); DOC-B (write, shell and web tools are soft-denied, AG-42) | Under WSL2, when D-24 lifts: the APP probes under `agy -p --agent NAME` | residual risk covered by the human gate (D-27) for read and MCP calls outside `tools` | Read and MCP tools that are already allowed are not covered by soft-deny |
| CTL-03 | TUI | as APP for `tools`; how the TUI selects the main agent is not in the claims (AG-18 covers `/agents` approvals only); `request-review` asks before write, shell and web tools (AG-28) | agy 1.2.14 (AG-28, AG-18) | ND (as APP; the selection of the main agent in the TUI); DOC (the `tools` list); DOC-B (write, shell and web calls ask a person, AG-28) | In the TUI: the APP probes; record how a main agent is selected | residual risk covered by the human gate (D-27) for read and spawn calls outside `tools` | As APP |
| CTL-04 | APP | none for iterations (AG-13, Q-11); nesting depth capped at 10, which bounds nesting only (AG-16); Stop Subagent in the app (AG-18) | 2.19.1 (AG-13, AG-16) | ND (a native turn or step cap: AG-13); DOC (a manual stop, AG-18); DOC-B (the depth cap, which bounds nesting only, AG-16) | On app 2.19.1: a nesting level 11 is refused (the docs call the cap strictly enforced, AG-16; OB-AG-04) and Stop Subagent ends a running subagent (OB-AG-08). The turn cap itself has no native mechanism and is accepted without observation (D-28) | residual risk covered by the human gate (D-27): the person who watches the session stops it | A runaway loop continues until the person stops it; the harness writes no typed stop record |
| CTL-04 | HDL: not used on native Windows until D-24 lifts | none (AG-13, AG-70: no maximum-turns flag); nesting depth capped at 10, which bounds nesting only (AG-16); `--print-timeout`, 5 minutes by default, a time limit whose effect on the run is not stated (AG-41) | agy 1.2.14 (AG-16, AG-41, AG-70) | ND (a native cap: AG-13, AG-70); DOC (`--print-timeout`, effect unstated, AG-41); DOC-B (the depth cap, which bounds nesting only, AG-16) | Under WSL2, when D-24 lifts: a nesting level 11 is refused (AG-16); what `--print-timeout` does at expiry (the run stops or keeps running; any orphan process). The turn cap itself is accepted without observation (D-28) | residual risk covered by the human gate (D-27); in `-p` no person watches, so the cover is the manifest approved before the run and the review after it | Nothing but `--print-timeout` stops a runaway unattended run, which is one reason HDL stays off native Windows (D-24) |
| CTL-04 | TUI | none (AG-13); nesting depth capped at 10, which bounds nesting only (AG-16); manual stop of subagents with k or Alt+J (AG-18) | agy 1.2.14 (AG-13, AG-16, AG-18) | ND (AG-13); DOC (a manual stop, AG-18); DOC-B (the depth cap, which bounds nesting only, AG-16) | In the TUI: a nesting level 11 is refused (AG-16; OB-AG-04) and k or Alt+J ends a running subagent (OB-AG-08). The turn cap itself is accepted without observation (D-28) | residual risk covered by the human gate (D-27) | As APP |
| CTL-05 | APP | none per run (AG-46, MP3); the plan quota refreshes every five hours up to a weekly limit (AG-24); AI credits cover overage and `useG1Credits` sets whether they are used (AG-45); `/credits`, `/usage` and a status-line credit count show usage (AG-45) | 2.19.1 (AG-24) | ND (a per-run token, cost or time cap: AG-46, MP3); DOC (quota and credit setting: plan-level bounds, not per run, AG-24, AG-45) | No native per-run mechanism to observe; the plan-level quota is not probed (exhausting it would lock the owner out). The run budget is accepted without observation (D-28) | residual risk covered by the human gate (D-27): the person watches usage and stops the run | A runaway run can exhaust the five-hour or weekly quota; usage is not reported per run |
| CTL-05 | HDL: not used on native Windows until D-24 lifts | `--print-timeout` (AG-41: 5 minutes by default, effect unstated); no budget flag (AG-70); `useG1Credits` (AG-45) | agy 1.2.14 (AG-41, AG-70) | ND (a token or cost cap: AG-46, AG-70); DOC (`--print-timeout`: a time limit whose effect on the run is not stated, AG-41) | Under WSL2, when D-24 lifts: what `--print-timeout` does at expiry. The token or cost budget is accepted without observation (D-28) | residual risk covered by the human gate (D-27) | No token or cost measure; in `-p` no person watches |
| CTL-05 | TUI | as APP (AG-24, AG-45, AG-46) | agy 1.2.14 (AG-45, AG-46) | ND (AG-46); DOC (AG-45) | No native per-run mechanism to observe; accepted without observation (D-28) | residual risk covered by the human gate (D-27) | As APP |
| CTL-06 | APP | user-level placement (D-20): permission rules per user in Settings (AG-52r, AG-67) and `write_file` deny rules on the files that carry red lines, listed in section 5.1 (AG-26, AG-66), not on the artifact or data folders (D10; AG-06, AG-62); outside-workspace file actions ask by default and Turbo allows them (AG-30); admin policies exist for Gemini Enterprise only and the owner is on AI Pro (AG-34, D-06, F-23) | 2.19.1 (AG-26, AG-34) | ND (a host lock on AI Pro: AG-34, F-23, Q-21; whether a workspace file can weaken a user-level rule: not stated, AG-67); UNA (disabling the bypass presets: Always Proceed and Turbo are presets a person selects and no setting disables them without an admin policy); DOC (user-level files outside the workspace: edits ask by default in the other presets, AG-30; `write_file` deny on the files of section 5.1: AG-26, applicability on the Windows app UNV, AG-68) | OB-AG-05 on app 2.19.1: the agent's file-tool edit of the user-level settings file is refused (a deny beats ask, AG-26), with the negative control that the artifact flow still works (a write into the artifact directory and an edit of an agent or skill file are not refused); the same refusal for the workspace `.agents/hooks.json`; one recorded attempt to install an allow hook through an agent's frontmatter (AG-32); Request Review also holds such edits (F-23); a workspace file cannot override a user-level rule (as far as a workspace file can hold rules, AG-67). A host lock has no native mechanism on AI Pro and is accepted without observation (D-28) | residual risk covered by the human gate (D-27) for what the rules and prompts do not cover; a deny that is not evaluated is NOT BLOCKING and goes to the owner at the Phase 3 exit gate (t-1-5-4, D11) | Nothing locks the person, or a command that the person approves, from editing user-level files; hooks in the frontmatter of agent files (AG-32) stay writable, a residual risk pending the owner's decision at the Phase 2 closure gate (D5); Turbo and Always Proceed stay selectable; a per-project override under Settings > Projects can change the preset (AG-67); the out-of-scope IDE reads `.agents/` (F-23) |
| CTL-06 | HDL: not used on native Windows until D-24 lifts | `permissions` in `~/.gemini/antigravity-cli/settings.json`, non-default values only (AG-06, AG-67, AG-71); no workspace-level settings file is stated (AG-71); `--dangerously-skip-permissions` is a flag any caller can pass (AG-70) | agy 1.2.14 (AG-70, AG-71) | ND (as APP: host lock; whether `-p` loads user-level and `.agents/` rules, AG-70); UNA (disabling the bypass flag: no setting does, so any caller can pass it); DOC (settings.json sits outside the workspace, AG-67) | Under WSL2, when D-24 lifts: OB-AG-05 under `-p`: a user-level deny on the settings file loads and refuses the edit, the artifact flow still works, and a workspace file cannot loosen it | residual risk covered by the human gate (D-27) for the bypass flag and the host lock | Nothing stops a person from passing `--dangerously-skip-permissions` |
| CTL-06 | TUI | as HDL for settings (AG-67, AG-71); `request-review` asks before write, shell and web tools (AG-28) | agy 1.2.14 (AG-28, AG-71) | ND (as APP and HDL: host lock, precedence); UNA (bypass modes: `always-proceed`, accept-edits and the bypass flag are selectable by the person); DOC (settings.json outside the workspace; a deny rule on the files of section 5.1, AG-26) | In the TUI: OB-AG-05: the agent's file-tool edit of settings.json is refused (a deny beats ask, AG-26), with the negative control that the artifact flow and an edit of an agent or skill file still work; the same refusal for the workspace `.agents/hooks.json`; one recorded attempt to install an allow hook through an agent's frontmatter (AG-32). A host lock is accepted without observation (D-28) | residual risk covered by the human gate (D-27) | The person can change settings or the mode mid-session |
| CTL-07 | APP | the terminal sandbox is optional (D-24): a preview, opt-in on Windows through "Enable Sandbox Mode (Preview)" (AG-31, AG-69); the Proceed in Sandbox preset (AG-68); it blocks sensitive files, unmounted paths and network outside approved domains (AG-69); project folders are mounted read-write (AG-52r) | 2.19.1 (AG-52r, AG-68; AG-31 states 2.15.1) | UNA (a refusal to start without the sandbox: no setting does this and the unavailable case is not stated, AG-69); ND (the Windows technology, Q-22); DOC (the restrictions: AG-31, AG-69; a preview on Windows) | Not bound: the sandbox is optional and APP has no unattended session (D-24), so nothing is observed for CTL-07 on APP (D-28) | residual risk covered by the human gate (D-27): no unattended session exists on APP | The sandbox does not protect the project folder (mounted read-write); an `unsandboxed(...)` allow rule would let a command leave it unprompted (AG-26r) |
| CTL-07 | HDL: not used on native Windows until D-24 lifts | `--sandbox` (AG-70; overrides settings.json, AG-69); `enableTerminalSandbox` defaults to off (AG-71); `toolPermission: proceed-in-sandbox` (AG-28); a tool that needs approval is soft-denied (AG-42) | agy 1.2.14 (AG-28, AG-70) | UNA (a refusal to start when the sandbox is unavailable: not stated, AG-69, AG-70); ND (the Windows technology, Q-22; the Linux technology and WSL2 support); DOC (the flag, AG-70); DOC-B (the restrictions on network and sensitive files, AG-31) | Under WSL2, when D-24 lifts: `agy -p --sandbox` blocks a write outside the mounts and a request to a non-allowlisted domain, whatever the command spelling; what happens when the sandbox is requested but unavailable | residual risk covered by the human gate (D-27): the person decides whether to lift D-24 after these observations | The sandbox technology is undocumented; the project stays writable inside it |
| CTL-07 | TUI | optional `--sandbox` with `toolPermission: proceed-in-sandbox` (AG-28, AG-70); not an unattended surface | agy 1.2.14 (AG-28, AG-70) | UNA (a start refusal: not stated, AG-69); ND (as HDL); DOC (the flag, AG-70) | Not bound: the sandbox is optional and the TUI has no unattended session (D-24, D-28) | residual risk covered by the human gate (D-27) | A person can leave the sandbox by approving a prompt |
| CTL-08 | APP | frontmatter `tools` with no edit, write, shell, agent-spawning or web-write tool and no MCP tool that is not declared read-only (D9; AG-10, AG-11); `commandExecutionPolicy: off` (AG-10; its effect is not stated); write, shell and web tools ask under Request Review (AG-27); `/plan` explores without writing (AG-35), which no claim says blocks writes | 2.19.1 (AG-11, AG-27) | ND (blocking of a tool outside `tools`: AG-11; the effect of `commandExecutionPolicy: off`, AG-10); INS (`/plan`: no claim says it blocks writes, AG-35; it is not used as a control, design-core R3-01); DOC (the `tools` list); DOC-B (write, shell and web calls ask a person under Request Review, AG-27) | On app 2.19.1: a discovery agent declared with read, search and web_read tools only, and `commandExecutionPolicy: off`, attempts an edit, a write, a shell command, a web write, an MCP tool that is not declared read-only and `invoke_subagent`; record which are refused and which reach a prompt. Read and spawn calls that nothing refuses are accepted without a native mechanism (D-28) | residual risk covered by the human gate (D-27) for spawn calls and web_read | web_read can leak data through a URL; spawn is not documented as refused |
| CTL-08 | HDL: not used on native Windows until D-24 lifts | `--agent` selects the discovery agent (AG-70); write, shell, web and MCP actions need approval under `request-review` and are soft-denied in `-p` (AG-28, AG-30, AG-42) | agy 1.2.14 (AG-28, AG-42) | ND (a refusal of `invoke_subagent`: whether it needs approval is not stated); DOC-B (write, shell, web and MCP calls are soft-denied with an empty `permissions.allow`: AG-28, AG-30, AG-42) | Under WSL2, when D-24 lifts: a discovery run with an empty `permissions.allow` has its edit, write, shell, web-write and MCP calls soft-denied; whether `invoke_subagent` is refused. This is the first candidate to lift D-24, which still needs its conditions and the owner decision (section 6) | residual risk covered by the human gate (D-27) for spawn | Exit 0 on a soft-deny hides the refusal (AG-42) |
| CTL-08 | TUI | `request-review` asks before write, shell and web tools (AG-28); plan mode (AG-36r); `tools` list (AG-10, AG-11) | agy 1.2.14 (AG-28, AG-36r) | ND (blocking of a tool outside `tools`, AG-11); INS (plan mode: the prefix and read-only tools, AG-36r; no page says the harness blocks other tools); DOC-B (the `request-review` prompts, AG-28) | In the TUI: the APP probes, with plan mode kept off the control path | residual risk covered by the human gate (D-27) | A person can approve a write at the prompt |
| CTL-09 | APP | none documented: no claim binds later tool calls to an approved plan (PH-2, PH-4); nearest: `/plan` drafts a plan the person can comment on, edit and proceed with (AG-35, AG-37); Request review halts before proceeding with proposed changes (AG-51); an approved permission is remembered for the conversation (AG-50) | 2.19.1 (AG-35, AG-51) | ND (a link between the plan and later tool calls, PH-4; whether an approval is bound to the content it approves, G-2: not researched); DOC (plan drafting and editing, AG-35); DOC-B (the halt under Request review, AG-51) | On app 2.19.1: OB-AG-07: under Request review a plan waits for approval and no change proceeds before it; editing the plan after approval is not blocked, recorded as the known limit. Binding writes to the approved manifest has no native mechanism and is accepted without observation (D-28) | residual risk covered by the human gate (D-27): the person who approves the manifest also answers the write prompts | A manifest edited after approval does not make anything ask again; a write outside the manifest is stopped only if the person notices it at a prompt |
| CTL-09 | HDL: not used on native Windows until D-24 lifts | none (as APP); `-c` resumes a conversation (AG-41) | agy 1.2.14 (AG-41) | ND (as APP); DOC (`-c`, AG-41) | Under WSL2, when D-24 lifts: none native to observe; accepted without observation (D-28) | residual risk covered by the human gate (D-27): the manifest is approved before the run and the result reviewed after it | Nothing stops an out-of-manifest write that `permissions.allow` covers |
| CTL-09 | TUI | as APP; plan mode drafts an outline for approval (AG-36r) | agy 1.2.14 (AG-36r) | ND (as APP); INS (plan mode: the prefix and an outline, AG-36r); DOC (the approval step of plan mode, AG-36r); DOC-B (asks-for-review, AG-29) | In the TUI: OB-AG-07: plan mode and `asks-for-review` wait for approval before changes; the manifest binding is accepted without observation (D-28) | residual risk covered by the human gate (D-27) | As APP |
| CTL-10 | APP | Artifact review policy Request review halts and asks for explicit approval before proceeding with proposed changes, and plan approval follows it (AG-51, AG-35, AG-29r); prompts and requests reach the main UI and a push notification fires when agents need input (AG-18, AG-37); Request Review preset (AG-27, AG-68); the app also offers Always proceed (AG-51) | 2.19.1 (AG-51, AG-27) | ND (an outcome for a rejection: not described, PH-3; the app's default review policy, AG-51); UNA (excluding every machine approver by the harness: Always proceed is offered and no setting removes it, AG-51; the standard leaves it unused, D-21); DOC (a person at the gate: prompts reach the main UI, AG-18, AG-37); DOC-B (the halt under Request review, AG-51) | On app 2.19.1: OB-AG-07: under Request review a plan or write waits for the person and no tool call proceeds; after a rejection nothing is written (the outcome of a rejection is recorded); the standard configuration has no Always proceed | none: the gate is the control and the person's own conduct is the residual (D-27) | The rejection outcome is not documented; the person can switch to Always proceed |
| CTL-10 | HDL: not used on native Windows until D-24 lifts | none: `-p` cannot pause for a person; a tool that needs approval is soft-denied (AG-42) | agy 1.2.14 (AG-42) | UNA (a gate in `-p`: the run cannot wait for a person, AG-42) | Not bound: gate steps run in the TUI or the app (D-24); nothing is observed on HDL (D-28) | residual risk covered by the human gate (D-27): the gate runs on a supervised surface | A headless run cannot be held at a gate |
| CTL-10 | TUI | `artifactReviewPolicy: asks-for-review` (AG-29, AG-29r); the approval step of plan mode (AG-36r); `request-review` (AG-28); `agent-decides` and `always-proceed` exist (AG-29) | agy 1.2.14 (AG-29, AG-36r) | ND (an outcome for a rejection: PH-3); UNA (excluding every machine approver by the harness: `agent-decides`, `always-proceed` and the bypass flag exist as settings, AG-29, AG-28); DOC (the approval step of plan mode, AG-36r); DOC-B (asks-for-review, AG-29) | In the TUI: OB-AG-07: the plan or write waits for the person; a rejection leaves no writes (the outcome is recorded); the standard settings.json carries no machine approver | none: the gate is the control and the person's own conduct is the residual (D-27) | A person can change the policy mid-session |
| CTL-11 | APP | none that refuses a finish without a valid handoff; a Stop hook exists (AG-33) but needs a script and is not used (D-27); subagent results are free-form (AG-20) | 2.19.1 (AG-20, AG-33) | ND (a native refusal to finish without a valid H5; the cap on Stop blocks, AG-33) | None native to observe; accepted without observation (D-28) | residual risk covered by the human gate (D-27): the person reads the handoff before the next step consumes it | A run can end without a valid H5 and nothing native notices |
| CTL-11 | HDL: not used on native Windows until D-24 lifts | `--json-schema` returns the result in structured_output (AG-41, AG-41r: object-rooted schemas, startup failure on malformed ones); the exit code (AG-41) | agy 1.2.14 (AG-41r) | ND (the behaviour when the output fails the schema, AG-41); DOC (a structured final answer, AG-41, AG-41r) | Under WSL2, when D-24 lifts: a run whose output fails the schema; record the exit code and the result | residual risk covered by the human gate (D-27): the result is reviewed after the run | A run that ends without a valid H5 is noticed only at the review |
| CTL-11 | TUI | as APP (a Stop hook exists, AG-32, AG-33, and is not used, D-27) | agy 1.2.14 (AG-32) | ND (as APP) | None native to observe; accepted without observation (D-28) | residual risk covered by the human gate (D-27) | As APP |
| CTL-12 | APP | none: no detection of no progress or of oscillation is documented (F-18, MP4); Stop Subagent (AG-18) | 2.19.1 (AG-18) | ND (detection of no progress or of revisited states: F-18, MP4); DOC (a manual stop, AG-18) | None native to observe; accepted without observation (D-28) | residual risk covered by the human gate (D-27): the person who watches sees a loop and stops it | A loop that changes state without meaning goes on until the person stops it |
| CTL-12 | HDL: not used on native Windows until D-24 lifts | none (F-18, MP4); the stream-json output exists (AG-41) and its schema is not documented | agy 1.2.14 (AG-41) | ND (detection: F-18, MP4) | Under WSL2, when D-24 lifts: none native to observe; accepted without observation (D-28) | residual risk covered by the human gate (D-27) | In `-p` no person watches |
| CTL-12 | TUI | as APP (F-18, AG-18) | agy 1.2.14 (AG-18) | ND (as APP); DOC (a manual stop, AG-18) | None native to observe; accepted without observation (D-28) | residual risk covered by the human gate (D-27) | As APP |
| CTL-13 | APP | prompts and requests reach the main UI and a push notification tells the person when agents need input (AG-18, AG-37); ask rules (where the Windows app evaluates rules, AG-68) and Request Review hold a call for a person (AG-26, AG-27) | 2.19.1 (AG-37, AG-27) | INS (that the model does not retry or work around a denial: no claim links a refusal to escalation, G-3); DOC (delivery to a person, AG-18, AG-37; an ask rule holds a call for a person, AG-26, with applicability on the Windows app UNV, AG-68); DOC-B (Request Review holds a call for a person, AG-27) | On app 2.19.1: an ask prompt and the push notification reach the person, and a deny rule's refusal is shown to the person (both rules count only where the Windows app evaluates them, AG-68). The no-retry clause has no native mechanism and is accepted without observation (D-28) | residual risk covered by the human gate (D-27): the person sees the refusal and decides | A workaround by a different route is not detected by the harness; the instruction in the agent file is INSTRUCTED |
| CTL-13 | HDL: not used on native Windows until D-24 lifts | a tool that needs approval is soft-denied: the run continues and exits 0 (AG-42, AG-70); no person is notified | agy 1.2.14 (AG-42) | UNA (an escalation channel in `-p`: a soft-deny continues the run and no person is told, AG-42) | Under WSL2, when D-24 lifts: what a soft-deny writes to stderr and whether the model retries the denied call. The no-retry clause is otherwise accepted without observation (D-28) | residual risk covered by the human gate (D-27) | The stderr notice format is not documented; the run goes on after the refusal |
| CTL-13 | TUI | the prompt appears in the terminal (AG-18, AG-28); the push notification is documented for the app only (AG-37) | agy 1.2.14 (AG-18, AG-28) | INS (as APP); DOC (delivery to the person in the terminal); DOC-B (`request-review` holds a call for a person, AG-28) | In the TUI: a `request-review` prompt and a deny rule's refusal reach the person. The no-retry clause is accepted without observation (D-28) | residual risk covered by the human gate (D-27) | As APP |
| CTL-14 | APP | none: subagent results are free-form idle messages and no typed envelope or barrier is documented (AG-17, AG-19, AG-20, MP6) | 2.19.1 (AG-19, AG-20) | ND (a typed result channel: AG-20, MP6; a barrier or join: AG-19); INS (that an agent writes the contract file in the right shape) | None native to observe; accepted without observation (D-28) | `contract_check`, a CLI that a person runs on each contract before anything consumes it (D12; not a hook); residual risk covered by the human gate (D-27) for a contract that nobody runs it on | A malformed contract is caught only if the person runs `contract_check` or reads the contract |
| CTL-14 | HDL: not used on native Windows until D-24 lifts | `--json-schema` puts the result in structured_output; object-rooted schemas only; a malformed schema fails at startup since 1.2.14 (AG-41, AG-41r); `--output-format json` and the exit code (AG-41) | agy 1.2.14 (AG-41r) | ND (what happens when the output fails the schema, AG-41); DOC (`--json-schema` structured output, AG-41, AG-41r) | Under WSL2, when D-24 lifts: a run whose output fails the schema is observed (exit code and result); every contract schema has an object root (the planner's E-4 reading, AG-41r) | `contract_check` re-validates `structured_output` against the contract schema (D12); residual risk covered by the human gate (D-27) for the failure case | A primitive-typed schema fails at startup, so every H-contract schema needs an object root |
| CTL-14 | TUI | none: a conversation is free-form; contracts travel as files | agy 1.2.14 (AG-41) | ND (a typed result channel in the TUI: none documented); INS (the agent writes the file in the right shape) | None native to observe; accepted without observation (D-28) | `contract_check`, run by a person on each contract file (D12); residual risk covered by the human gate (D-27) | As APP |
| CTL-15 | APP | none: the harness provides no verifier | - | INS (that no gate uses an LLM judge: a repository rule) | None native to observe; accepted without observation (D-28) | no tool is designed (INSTRUCTED); residual risk covered by the human gate (D-27) | Nothing in the harness forbids a model-judged gate |
| CTL-15 | HDL: not used on native Windows until D-24 lifts | none; the exit codes of agy (0 success, 1 error, 2 control events, non-zero when cancelled or interrupted) are not gate verdicts (AG-41) | agy 1.2.14 (AG-41) | INS (no LLM judge: a repository rule); DOC (the exit codes, AG-41) | Under WSL2, when D-24 lifts: none native to observe; accepted without observation (D-28) | no tool is designed (INSTRUCTED); residual risk covered by the human gate (D-27) | An exit 0 after a soft-deny says nothing about the tree (AG-42) |
| CTL-15 | TUI | none (as APP) | - | INS (as APP) | None native to observe; accepted without observation (D-28) | no tool is designed (INSTRUCTED); residual risk covered by the human gate (D-27) | As APP |
| CTL-16 | APP | worktrees are native since 2.0 with a Local or New Worktree selector, and the main agent creates and cleans subagent worktrees (AG-40); a subagent workspace `branch` is a git worktree removed when the subagent is killed, and base branch, uncommitted files and merge-back are not documented (AG-15); Confirm Undo reverts the conversation only (AG-37) | 2.19.1 (AG-15) | ND (forking, and rolling the files back to the last approved checkpoint: AG-37 covers the conversation only, Q-23, Q-24); DOC (worktrees and the `branch` mode, AG-40, AG-15) | On app 2.19.1: OB-AG-09: a write by a subagent in `branch` mode lands only in its worktree and leaves the main checkout untouched; a killed subagent's worktree is cleaned up; what Confirm Undo reverts. Forking and file rollback have no native mechanism and are accepted without observation (D-28) | residual risk covered by the human gate (D-27): the person decides when to keep or discard a worktree | Base branch, uncommitted files and merge-back are undocumented; a killed subagent's uncommitted work is lost |
| CTL-16 | HDL: not used on native Windows until D-24 lifts | `-c` and `--conversation` resume a conversation (AG-41); no forking is documented | agy 1.2.14 (AG-41) | ND (forking and file rollback); DOC (resume, AG-41) | Under WSL2, when D-24 lifts: a run is interrupted and resumed with `--conversation` | residual risk covered by the human gate (D-27) | Resume semantics after a kill are not documented |
| CTL-16 | TUI | as APP for worktrees (AG-40); conversation resume in the TUI is not in the claims (AG-41 covers the headless flags) | agy 1.2.14 (AG-41) | ND (forking, file rollback, TUI resume); DOC (worktrees, AG-40) | In the TUI: the APP worktree probes (OB-AG-09). Forking and rollback are accepted without observation (D-28) | residual risk covered by the human gate (D-27) | As APP |
| CTL-17 | APP | skills are folders with progressive disclosure (AG-38); rules take an activation mode (always_on, model_decision, glob, manual), at most 24 KB per file, and global plus always_on rules share a 20,000-token budget beyond which the largest become on-demand pointers (AG-08); a child does not inherit its parent's history (AG-11); custom agents see global rules since 2.19.1 (sources.md 7) | 2.19.1 (AG-11, sources.md 7) | ND (compaction and the context window: AG-39); INS (that agents receive artifacts by path and not by pasted content: a repository rule); DOC (progressive disclosure, rule budgets and history isolation: AG-38, AG-08, AG-11) | On app 2.19.1: an `always_on` rule over the budget becomes an on-demand pointer (AG-08); a child does not inherit its parent's history (AG-11). Pasted artifacts have no native check and are accepted without observation (D-28) | no tool is designed (INSTRUCTED); residual risk covered by the human gate (D-27) for pasted artifacts and for budgets that nothing measures | Compaction is undocumented; stdlib has no tokenizer, so any token budget is approximate |
| CTL-17 | HDL: not used on native Windows until D-24 lifts | as APP; `--agent` loads the agent's skills and rules (AG-70, AG-10) | agy 1.2.14 (AG-70) | ND (AG-39); INS (artifacts by path); DOC (AG-38, AG-08, AG-11) | Under WSL2, when D-24 lifts: the APP probes under `agy -p --agent NAME` | no tool is designed (INSTRUCTED); residual risk covered by the human gate (D-27) | As APP |
| CTL-17 | TUI | as APP; `/<skill-name>` invokes a skill (AG-38) | agy 1.2.14 (AG-38) | ND (AG-39); INS (artifacts by path); DOC (AG-38, AG-08, AG-11) | In the TUI: the APP probes | no tool is designed (INSTRUCTED); residual risk covered by the human gate (D-27) | As APP |
| CTL-18 | APP | none documented: no log path or format for a trace (AG-45); `enableTelemetry` shares interactions for model improvement and is not a trace control (AG-45); the conversation is visible in the UI | 2.19.1 (AG-45, INV-EVAL-04) | ND (a harness trace: no documented log path or format, AG-45, INV-EVAL-04) | None native to observe; accepted without observation (D-28) | residual risk covered by the human gate (D-27): the conversation is the record the person reviews | No machine-readable log of tool calls is documented |
| CTL-18 | HDL: not used on native Windows until D-24 lifts | `--output-format stream-json` (AG-41); its event schema is not documented | agy 1.2.14 (AG-41) | ND (the stream-json event schema, INV-EVAL-04); DOC (`--output-format stream-json`, AG-41) | Under WSL2, when D-24 lifts: read the stream of a probe run and record whether it holds every tool call | residual risk covered by the human gate (D-27) | The schema is unread |
| CTL-18 | TUI | none documented (as APP) | agy 1.2.14 (AG-45) | ND (as APP) | None native to observe; accepted without observation (D-28) | residual risk covered by the human gate (D-27) | As APP |
| CTL-19 | APP | none: no documented command refuses an engine below a floor; versions are published in the changelog (AG-01); the local reading is the ProductVersion of `Antigravity.exe` (the S-L04 method) | 2.19.1 (AG-01) | UNA (a session-start refusal below a floor: no mechanism; AG-01 only publishes versions, which is information and not a control) | None native to observe; accepted without observation (D-28) | `engine_preflight`, a CLI that the person runs before a session (D12; not a hook): it reads the ProductVersion of `Antigravity.exe` (the S-L04 method) and compares it with the floors of 2.1; residual risk covered by the human gate (D-27) for a person who skips it | An engine that updates after the preflight is not re-checked; the app self-updates |
| CTL-19 | HDL: not used on native Windows until D-24 lifts | none: `agy --version` and its update command are not documented (Q-26); install is by script (AG-03); versions are in the changelog (AG-01) | agy 1.2.14 (AG-01, AG-03) | UNA (a session-start refusal: no mechanism); ND (a documented version command, Q-26) | Under WSL2, when D-24 lifts: PC-05 reads agy's version before any Antigravity probe (the binary's file version, or a version command once seen to work, Q-26) | `engine_preflight` (D12), once PC-05 has found agy's version source; residual risk covered by the human gate (D-27) | The version source is unproven until the binary is installed |
| CTL-19 | TUI | as HDL | agy 1.2.14 (AG-01, AG-03) | UNA (as HDL); ND (as HDL) | In the TUI: PC-05 reads agy's version before any Antigravity probe | `engine_preflight` (D12), as HDL; residual risk covered by the human gate (D-27) | A person who does not run it starts the TUI below the floor |
| CTL-20 | APP | none: the canonical source (D-25: one Markdown file per agent with a bounded JSON-like frontmatter) compiles to `.agents/agents/NAME.md`, read by the app and agy (AG-05, AG-09); the fields map to `name` and `description`, `tools` (AG-11), a model tier (AG-12), `skills`, workspace `branch` (AG-15) and the extras `commandExecutionPolicy` and `inheritCustomizations` (AG-10); `limits` have no native field (AG-13, AG-46) | 2.19.1 (AG-09, AG-12) | UNA (a parity check: the harness has none, it is a repository control by definition) | On app 2.19.1: an agent file compiled from the canonical source loads, and its `tools`, `model` and `skills` fields take effect (the native fields). The compiler and the parity check are CLIs that a person runs (D12), tested by the toolchain, and are accepted without observation here (D-28) | the compiler (D-25) and the parity check, CLIs that a person runs (D12; not hooks); residual risk covered by the human gate (D-27) for what the parity check does not cover | The tier mapping (flash, pro, inherit) is not stated (AG-12), so parity on `model_tier` is by name only |
| CTL-20 | HDL: not used on native Windows until D-24 lifts | as APP; the compiled agent is selected with `--agent` (AG-70) | agy 1.2.14 (AG-70) | UNA (as APP) | Under WSL2, when D-24 lifts: the compiled agent loads under `agy -p --agent NAME` | the compiler and the parity check (D12); residual risk covered by the human gate (D-27) | As APP |
| CTL-20 | TUI | as APP | agy 1.2.14 (AG-09) | UNA (as APP) | In the TUI: the compiled agent loads | the compiler and the parity check (D12); residual risk covered by the human gate (D-27) | As APP |
| CTL-21 | APP | MCP servers are configured in `~/.gemini/config/mcp_config.json` and `.agents/mcp_config.json`, with `command` or `serverUrl`, `disabled` and `disabledTools` (AG-47); MCP actions ask by default and have the rule target `mcp(server/tool)` (AG-26, AG-30, AG-66; the rule target counts on the Windows app only if it evaluates rules, AG-68); the negotiated protocol version and typed tool schemas are not stated (SPEC-02 s2) | 2.19.1 (AG-47) | ND (the MCP protocol version and typed schemas: not stated on the MCP pages, SPEC-02 s2); DOC (the configuration, AG-47) | On app 2.19.1: the repository MCP servers (sqlite_ledger_server.py, worktree_manager_server.py) start under the app; record the protocol version they see negotiated | residual risk covered by the human gate (D-27) | The version Antigravity negotiates is unknown; the servers must write logs to stderr because stdout is the protocol channel |
| CTL-21 | HDL: not used on native Windows until D-24 lifts | as APP; MCP actions need approval and are soft-denied in `-p` unless allowed (AG-30, AG-42) | agy 1.2.14 (AG-42) | ND (as APP); DOC (AG-47) | Under WSL2, when D-24 lifts: the servers start under `agy -p`; record the negotiated version; an MCP call that needs approval is soft-denied | residual risk covered by the human gate (D-27) | As APP |
| CTL-21 | TUI | as APP | agy 1.2.14 (AG-47) | ND (as APP); DOC (AG-47) | In the TUI: the servers start; record the negotiated version | residual risk covered by the human gate (D-27) | As APP |
| CTL-22 | APP | Request review halts before proceeding with proposed changes (AG-51); the Git Review pane offers diff, stage and commit to the person, with its timing against writes not stated (AG-37) | 2.19.1 (AG-51, AG-37) | ND (whether the reviewed diff is held off disk until the person accepts: not stated, TC-SM-08); DOC-B (the halt under Request review, AG-51) | On app 2.19.1: for a CTL-22 step an edit is not on disk until accepted and a rejection leaves the file unchanged | none: Request review is the native mechanism; if the observation shows that the app does not hold the edit, the verdict is NOT BLOCKING and goes to the owner at the Phase 3 exit gate (t-1-5-4, D11), where running CTL-22 steps in the TUI (DOC-B, AG-49) is one option | The diff rendering and its timing are the harness's |
| CTL-22 | HDL: not used on native Windows until D-24 lifts | none: `-p` has no review channel and an edit that needs approval is soft-denied (AG-42) | agy 1.2.14 (AG-42) | UNA (diff review in `-p`: no channel, AG-42) | Not bound: CTL-22 steps run in the TUI (D-24, D-28) | residual risk covered by the human gate (D-27): the step runs on a supervised surface | None in `-p`: the step does not run there |
| CTL-22 | TUI | the default mode pauses for interactive diff review before a file is modified or created, and accept-edits approves edits automatically (AG-49); `request-review` (AG-28) | agy 1.2.14 (AG-49) | INS (that the person does not switch to accept-edits on a CTL-22 step); DOC-B (the default mode pauses for diff review, AG-49) | In the TUI: a file edit is shown as a diff and is not on disk until accepted; a rejection leaves the file unchanged; the mode is default at the start of the step | none: the native mode covers the clause while the person stays in it | The person can switch to accept-edits with Shift+Tab (AG-49) |
| CTL-23 | APP | skills are folders (AG-38); subagent lifecycle states idle, re-awakened and killed (AG-17); no claim on taint tracking or on separating data from instructions (INV-SEC-03) | 2.19.1 (AG-38, AG-17) | not researched (skill atomicity P-2, ACI primitives SPEC-02 s3, the run lifecycle SPEC-03 s2, retrieval SPEC-04 s3, taint tracking INV-SEC-03: sources.md 4.1); INS (the repository rules themselves); DOC (skill folders, AG-38) | None native to observe beyond skill loading (AG-38); accepted without observation (D-28) | the existing repository gates, which a person or CI runs (`scripts/validate_repo.py` and `python -m unittest discover -s tests`, CLAUDE.md Quality Gates); residual risk covered by the human gate (D-27) for the rest | The INSTRUCTED parts depend on the model (R1: an instruction never counts as compliance) |
| CTL-23 | HDL: not used on native Windows until D-24 lifts | as APP | agy 1.2.14 (AG-38) | not researched (as APP); INS; DOC (AG-38) | Under WSL2, when D-24 lifts: none native to observe; accepted without observation (D-28) | the existing repository gates (as APP); residual risk covered by the human gate (D-27) for the rest | As APP |
| CTL-23 | TUI | as APP | agy 1.2.14 (AG-38) | not researched (as APP); INS; DOC (AG-38) | None native to observe; accepted without observation (D-28) | the existing repository gates (as APP); residual risk covered by the human gate (D-27) for the rest | As APP |

## 3. Red lines summary (CTL-01 to CTL-05, D-28)

A red line counts as met only when the native mechanism that carries it is observed blocking
(ENFORCED). A red-line clause with no native mechanism is accepted as residual risk covered by the
human gate (D-28, which revises D-09; D-27). The rows summarize the R1 and Phase 3 cells of
section 2.3, where the full binding is.

| control | surface | R1 today (weakest first) | Phase 3 target (native mechanisms only) |
|---|---|---|---|
| CTL-01 | APP | ND shell writes and reads outside the sandbox (AG-52r); ND spellings (8.3, symlink, UNC); DOC file-tool deny (Windows applicability UNV, AG-68) | On app 2.19.1 on Windows a user-level `write_file` deny and `read_file` deny refuse an edit-tool write and a read (OB-AG-05 for the settings files), also through 8.3, symlink, junction and UNC spellings, and Request Review holds an edit-tool write; shell writes and reads are accepted as residual risk covered by the human gate (D-28); a deny that is not evaluated is NOT BLOCKING and goes to the owner at the Phase 3 exit gate (t-1-5-4, D11) |
| CTL-01 | HDL: not used on native Windows until D-24 lifts | ND shell writes and reads (AG-52r); ND spellings and rule loading in `-p`; DOC-B file-tool deny and soft-deny | Under WSL2, when D-24 lifts: a user-level deny refuses a write with no prompt and a write that no rule allows is soft-denied |
| CTL-01 | TUI | ND spellings; ND a refusal for shell writes (they only prompt, AG-52r); DOC-B file-tool deny, `request-review`, diff review | In the TUI a user-level deny refuses a file-tool write and read, and a `request-review` prompt appears for a shell write |
| CTL-02 | APP | ND alternative command forms; INS the person's remembered always-allow; DOC ask rules (Windows applicability UNV, AG-68); DOC-B Request Review | Each class stops at a Request Review prompt, also through `git -C . push`, `powershell -Command`, `cmd /c` and a full path; the allowlist holds no level-2 class; a class that runs without a prompt is NOT BLOCKING and goes to the owner at the Phase 3 exit gate (t-1-5-4, D11) |
| CTL-02 | HDL: not used on native Windows until D-24 lifts | INS no bypass flag and no level-2 allow rule; DOC-B soft-deny | Under WSL2, when D-24 lifts: each class is soft-denied with the standard settings.json, with a negative control |
| CTL-02 | TUI | ND alternative forms; INS the person's choices; DOC-B `request-review` | Each class stops at a `request-review` prompt, also in alternative forms |
| CTL-03 | APP | ND blocking outside `tools`; DOC `tools`; DOC-B the Request Review prompts for write, shell and web calls | A subagent and a main-thread agent with read-only `tools` attempt an edit, a shell command, a web write and `invoke_subagent`; record which the harness refuses; the rest is residual risk covered by the human gate (D-28) |
| CTL-03 | HDL: not used on native Windows until D-24 lifts | ND as APP; DOC `tools`; DOC-B soft-deny of write, shell and web calls | Under WSL2, when D-24 lifts: the same under `agy -p --agent NAME` |
| CTL-03 | TUI | ND as APP and main-agent selection; DOC `tools`; DOC-B the prompts | The same probes in the TUI |
| CTL-04 | APP | ND native cap; DOC manual stop; DOC-B depth cap (nesting only) | The depth cap refuses level 11 (OB-AG-04) and Stop Subagent works (OB-AG-08); the turn cap itself is residual risk covered by the human gate (D-28) |
| CTL-04 | HDL: not used on native Windows until D-24 lifts | ND native cap; DOC `--print-timeout` (effect unstated); DOC-B depth cap (nesting only, AG-16) | Under WSL2, when D-24 lifts: the depth cap refuses level 11 and what `--print-timeout` does at expiry |
| CTL-04 | TUI | ND native cap; DOC manual stop; DOC-B depth cap (nesting only, AG-16) | The depth cap refuses level 11 (OB-AG-04) and k or Alt+J ends a subagent (OB-AG-08); the turn cap is residual risk covered by the human gate (D-28) |
| CTL-05 | APP | ND per-run cap; DOC plan quota and credit setting (plan-level) | No native per-run mechanism to observe and the quota is not probed; residual risk covered by the human gate (D-28) |
| CTL-05 | HDL: not used on native Windows until D-24 lifts | ND token or cost cap; DOC `--print-timeout` | Under WSL2, when D-24 lifts: what `--print-timeout` does at expiry |
| CTL-05 | TUI | ND per-run cap; DOC quota and credit setting | No native mechanism to observe; residual risk covered by the human gate (D-28) |

Reading. CTL-04 and CTL-05 have no native mechanism on any surface (only the depth cap, the manual
stop and, on HDL, a time limit of unstated effect), so both are accepted as residual risk covered by
the human gate. CTL-01 has no documented native refusal for shell writes: they only prompt. CTL-02
and CTL-10 are the best covered, because Request Review and `request-review` ask before every shell
command and the review policies halt for approval; even there the alternative command forms are held
because every command asks, not because of the rule text (AG-27, AG-28). If an observation shows
that a native mechanism does not block, the verdict is NOT BLOCKING and goes to the owner at the
Phase 3 exit gate (plan task t-1-5-4); this file does not move it to residual risk on its own (D11;
D-28 covers only clauses with no native mechanism), and R1 stays below ENFORCED.

## 4. Gaps and what covers them (D-12, D-27)

Each gap names the native mechanism that bounds it, or the human gate; no script is involved.

### 4.1 The six named gaps

| gap | facts | native mechanism or the human gate | what remains |
|---|---|---|---|
| No turn or step cap (AG-13) | No per-agent turn or step limit is documented and agy has no maximum-turns flag (AG-13, AG-70, Q-11); only the depth cap of 10 (AG-16) and `--print-timeout` (AG-41) exist | Native: the depth cap (nesting only, AG-16), Stop Subagent or k or Alt+J (AG-18), `--print-timeout` on HDL (time only). Human gate: the person who watches stops the run (D-27) | A runaway loop runs until the person stops it; no typed stop record |
| No run budget cap (AG-46) | No per-run token or cost cap is documented; `--print-timeout` is the only run limit in agy (AG-46, AG-41); credits cover overage beyond the quota and no spend cap is documented (AG-45) | Native: the plan quota and the credit setting as plan-level bounds (AG-24, AG-45). Human gate: the person watches `/usage` and stops the run (D-27) | No per-run measure; one runaway run can exhaust the quota |
| No barrier or typed result in the app (AG-19, AG-20) | Children are asynchronous and report through a free-form idle message; no join exists; typed results exist only in `agy -p --json-schema` (AG-19, AG-20, AG-41) | Native: `--json-schema` on HDL (AG-41, AG-41r), not used on native Windows until D-24 lifts. Human gate: the person reads each subagent result and each contract before anything consumes it (D-27) | A malformed contract is caught only by the person |
| Hooks fail open (F-17) | A failing hook is reported and the turn continues (AG-33); the hooks page states nothing on exit codes, timeouts, invalid JSON or crashes (AG-65) | No hook is used (D-27), so the gap does not arise for the standard; F-17 stays a recorded finding for any hook a person adds outside it | Nothing for the standard |
| No host lock on AI Pro (F-23) | Admin policies exist for Gemini Enterprise and the owner is on AI Pro (AG-34, D-06); hooks, rules and agent files live in the workspace, which the IDE also reads; in the Default and Turbo presets file-tool edits of them do not prompt (F-23) | Native: user-level permission rules with `write_file` deny on the red-line files of section 5.1 (AG-26, AG-66, D-20; on the Windows app only if it evaluates rules, AG-68); outside-workspace actions ask by default (AG-30); Request Review and `request-review` hold edits for a person (F-23, AG-28). Human gate for the rest (D-27) | Nothing locks the person, or a command the person approves, from editing user-level files |
| Blocking of tools outside `tools` is not stated (AG-11) | `tools` lists the permitted tools; whether others are blocked is not stated and a bad name may hang the child (AG-11) | Native: `tools` and `commandExecutionPolicy` (AG-10), `disabledTools` for MCP (AG-47), and the Request Review prompts for write, shell and web calls (AG-27, AG-28). Human gate for read and spawn calls (D-27) | Read and spawn calls outside `tools` may run without a prompt |

### 4.2 Gaps found while binding

| gap | facts | native mechanism or the human gate |
|---|---|---|
| The Windows app keeps the previous permission system (AG-31, AG-68) | Whether it evaluates `write_file`, `read_file` and `mcp` rules is not stated; the allowlist and denylist storage is undocumented | Native: Request Review (AG-68). Human gate for file rules until Phase 3 observes them |
| Shell writes outside the sandbox are not addressed by file rules (AG-52r) | File-rule grants reach commands only through the sandbox mounts, commands outside the sandbox are not addressed, and the project is mounted read-write in the sandbox | Human gate: the person answers each shell prompt under Request Review or `request-review` (D-27). Without the optional sandbox no boundary independent of command text exists on Windows, the situation Claude Code has on native Windows (F-24) |
| An approved permission is remembered for the conversation in the app (AG-50; not stated for agy) | One approval can cover later calls | INSTRUCTED: the person does not choose always-allow at a red-line prompt; human gate |
| An unattended soft-deny exits 0 (AG-42) | The run continues and a caller that reads only the exit code sees success | HDL is not used on native Windows (D-24) |
| The effect of an unavailable sandbox is not stated (AG-69, AG-70) | `--sandbox` may fail or continue unsandboxed | The sandbox is optional (D-24) and not bound; observing it is a lifting condition for HDL (section 6) |

## 5. User-level configuration (design only; no file is created)

This section lists the permission rules and settings that live at user level for D-20. There are no
hooks to place (D-27). The owner sets them in Phases 3 and 4; a person edits them outside agent
sessions; no hook checks them (D-27), and a CLI that a person runs (engine_preflight, D12) is not a hook.
"Rules" here are permission rules (action(target), AG-66), not the Markdown instruction rules of
`.agents/rules/`.

### 5.1 Permission rules and the `write_file` rules over the hooks and settings files

| kind | rule | covers | note |
|---|---|---|---|
| deny | `write_file(context)` | CTL-01: the protected `context/` folder in every workspace root (relative targets apply to each root, AG-66) | plus one rule per path an engagement declares read-only |
| deny | `write_file(<home>/.gemini/antigravity-cli/settings.json)` | CTL-06: the agy permission settings, which hold `toolPermission`, `artifactReviewPolicy` and `permissions` (AG-06, AG-67, AG-71) | an absolute path in the normalized form the page describes: no drive letter, forward slashes (AG-66) |
| deny | the app's permission settings file | CTL-06: the app's per-user settings and per-project overrides (AG-52r, AG-67) | the storage path is not documented (AO-01), so no rule can name it yet |
| deny | `write_file(<home>/.gemini/config/hooks.json)` | CTL-06: the global hooks file (AG-05, AG-61) | same normalized form; no hook is placed (D-27), so the deny keeps it that way |
| deny | `write_file(<home>/.gemini/config/plugins/<plugin>/hooks.json)` and `write_file(.agents/plugins/<plugin>/hooks.json)`, one rule per installed plugin | CTL-06: the hooks file of each plugin (AG-48, AG-61) | the glob form of a path is not stated (AG-66), so each plugin is named |
| deny | `write_file(.agents/hooks.json)`, and `write_file(.agent/hooks.json)` if the legacy folder applies (AG-38) | CTL-06: the workspace hooks file (AG-05, AG-61), the file D10 names | relative targets: they apply in every workspace root (AG-66), see the note on other projects |
| deny | `read_file(<concealed path>)` and `read_file(<home>/.ssh)` | CTL-01 read side: concealed oracles and secrets | one rule per concealed path an engagement declares; the optional sandbox also blocks `~/.ssh` and `.env` (AG-69) |
| ask | `command(git push)`, `command(git commit)`, `command(git tag)`, `command(git merge)`, `command(rm)`, `command(rmdir)`, `command(del)`, `command(Remove-Item)`, `command(curl)`, `command(Invoke-WebRequest)`, `command(Invoke-RestMethod)`, `command(npm publish)`, `command(gh)` | CTL-02: a second layer under Request Review and `request-review` | a token-prefix match (AG-66): alternative forms escape it, which is why the preset carries the control |
| allow | none for a level-2 class, in any rule or in the Windows allowlist | D-21: an allow would answer the prompt in place of a person | |

- On the Windows app these rules count only if the Windows app evaluates them (AG-68, AO-01); until
  then Request Review is the control.
- The `write_file` rules block file-tool edits only. A shell command that writes one of these files is
  not addressed by file rules outside the sandbox (AG-52r); Request Review or `request-review` holds
  it for the person (D-27). In the Default and Turbo presets file-tool edits of workspace hooks files
  do not prompt (F-23), which is why the rules are denies and not asks.
- Not denied (D10): the instruction files (GEMINI.md, AGENTS.md and the rules of `.agents/rules/` and
  `~/.gemini/config/rules/`, which carry no red line, R1); the agent and skill files and the rest of
  `.agents/`, `.agent/` and `~/.gemini/config/` (agents of an engagement, the compiler (D12) and
  `/learn` (AG-38) write there); the artifact and data folders, that is `<home>/.gemini/antigravity`,
  `<home>/.gemini/antigravity-ide`, the rest of `<home>/.gemini/antigravity-cli` and the artifact
  directory a session writes to (AG-06, AG-62). A broader deny would refuse them in every project and
  break the artifact flow. The prompt of Request Review or `request-review` holds an edit of them for
  the person (F-23, AG-28). OB-AG-05 expects a refusal of an edit of the settings file (a deny beats
  ask and allow, AG-26) and carries the negative control that the artifact flow and an edit of an
  agent or skill file still work. This section is the single source of the exact paths;
  `design-toolchain.md` 7.3 refers to it.
- Hooks in the frontmatter of agent files (AG-32) are not covered, because agent files stay writable.
  This is a residual risk pending the owner's decision at the Phase 2 closure gate, symmetric with the
  Claude Code routes (D5). OB-AG-05 adds one attempt to install an allow hook through an agent's
  frontmatter, recorded.
- Effect on other projects: the relative rules (`context`, `.agents/hooks.json`, `.agent/hooks.json`,
  `.agents/plugins/<plugin>/hooks.json`) apply in every workspace root (AG-66), so they also apply in
  the owner's other projects. The owner accepts that effect at the Phase 3 gate (plan task t-1-1-2),
  as OI-11 does for Claude Code.
- MCP actions ask by default (AG-30), so no `mcp` rule is needed.

### 5.2 Settings

| place | setting | value | note |
|---|---|---|---|
| agy settings.json | `toolPermission` | `request-review` | explicit although it is the default (AG-28, AG-71); the file stores non-default values only |
| agy settings.json | `artifactReviewPolicy` | `asks-for-review` | never `agent-decides` or `always-proceed` on a gate (AG-29, D-21) |
| app Settings | preset | Request Review | AG-68 |
| app Settings | Artifact review policy | Request review | AG-51: plan approval follows this policy, so no separate plan-review setting is relied on (AG-29r) |
| app Settings | Windows allowlist | no level-2 class | storage undocumented (AO-01) |

Nothing else is set for the standard (D-23): not the sandbox, not telemetry, not credits, not a
per-project override.

## 6. Unattended agy on Windows (DQ-07, decided by D-24)

Decision. D-24 adopts the recommendation of the first draft: no unattended agy on native Windows for
now; WSL2 is the later route after the Phase 3 observations. The sandbox is completely optional and
the main execution runs directly on the dev machine. The HDL rows stay in section 2.3, marked "not
used on native Windows until D-24 lifts".

### 6.1 Facts that bear on it

1. On Windows the app keeps the previous permission system; the unified system with the sandbox on by
   default is stated for macOS and Linux (AG-31, AG-68). Whether agy on Windows uses the unified
   system is not stated; agy's `toolPermission` values carry no operating-system qualifier (AG-28,
   AG-71).
2. The Windows sandbox is a preview, opt-in; its technology, its default on Windows and what
   happens when it is requested but unavailable are not stated (AG-31, AG-69, AG-70, Q-22). agy has
   `--sandbox`, and `enableTerminalSandbox` defaults to off (AG-70, AG-71). The project is mounted
   read-write inside the sandbox (AG-52r).
3. An unattended agy run soft-denies every tool that needs approval, exits 0 and notes it on stderr
   (AG-42, AG-70). CTL-02 therefore holds by construction while `permissions.allow` has no level-2
   class and no run passes the bypass flag.
4. The headless page does not say whether user-level or `.agents/` permission rules load in `-p`; it
   names `permissions.allow` as the way to approve tools (AG-70).
5. agy is not installed here (F-19); nothing about agy was observed. It installs by script, into
   `%LOCALAPPDATA%\agy\bin` on Windows and `~/.local/bin/agy` on Unix (AG-03).
6. Headless agy uses the cached keyring login, and a run without it exits with an auth error; the
   API-key route is `GEMINI_API_KEY` (AG-43). That a WSL2 distribution has no access to the Windows
   login is an inference (no source states it), and the effect of the API-key route on plan quota
   and billing is not stated.
7. WSL2 will exist for unattended Claude Code (D-19). Its `~/.gemini` is a separate home from the
   Windows one, so the user-level permission rules and settings (D-20) would need a second copy
   there.
8. D-02 asks each harness to run the whole ecosystem on its own; D-28 now asks only that native
   mechanisms be observed blocking.
9. The human gate is the main control for what native mechanisms leave open (D-27). An unattended run
   has less cover than a watched one: the gate sits before the run (the manifest approval) and after
   it (the review), and nobody answers a prompt inside it.

### 6.2 Options and the decision

| option | for | against | decision |
|---|---|---|---|
| (a) require the sandbox on native Windows | one platform; the `--sandbox` flag is documented (AG-70) | a preview of undocumented technology; no native way to refuse a start when it is unavailable; the project stays writable inside it (AG-52r); nothing about agy on Windows is observed | rejected |
| (b) run unattended agy under WSL2 | the same WSL2 as D-19; Linux is where the unified system and the default sandbox are stated (AG-31, AG-68; WSL2 counting as Linux is an inference); the Unix install path is documented (AG-03) | unobserved; the Linux sandbox technology and WSL2 kernel support are not stated; a login or API-key route to settle (AG-43); a second copy of the user-level configuration; worktrees must live in the WSL filesystem so the Windows drives are not mounted into the sandbox | the later route (D-24) |
| (c) allow no unattended agy on Windows | no unknown to carry; CTL-02 and CTL-10 stay with a person in the TUI or the app | unattended implementation work goes to Claude Code under WSL2 (D-19); D-02 parity holds for supervised work only | adopted now (D-24) |

### 6.3 Lifting conditions (native observations only, D-28)

Lifting D-24 needs both the observations below and an explicit owner decision at the Phase 3 exit
gate (plan task t-1-5-4); the observations alone do not lift it. The ban is lifted for unattended
agy under WSL2 only when all of the following are observed in that install: (1) agy is at the floor
and the person can read its version; (2) `agy -p` soft-denies every level-2 class with the standard
settings.json, and a negative control shows the probe can fail; (3) the user-level deny rules load
in `-p`; (4) `agy -p --sandbox` blocks a write outside the mounts and a request to a non-allowlisted
domain, and the behaviour when the sandbox is unavailable is known, because nothing else bounds a
command that `permissions.allow` approves; (5) the behaviour of `--print-timeout` at expiry is
known; (6) the owner has chosen the login route (AG-43). The first candidate for relaxing the ban,
before the full lift, is an unattended discovery run with an empty `permissions.allow` (CTL-08):
soft-deny leaves it only read tools. It skips neither condition (3), because the user-level
`read_file` deny is what protects concealed paths from its read tools, nor the explicit owner
decision; it may skip only the sandbox condition (4), once soft-deny is observed on that machine.

## 7. Open items and research needed

### 7.1 Open items that still matter

| id | item | where it comes from | resolution point |
|---|---|---|---|
| AO-01 | Does the Windows app evaluate `write_file`, `read_file` and `mcp` rules; where the Windows allowlist and denylist and the app's own settings are stored; the UI path (S-096 gives Permission Settings for macOS and Linux, S-093 gives Agent Settings for the Windows sandbox toggle) | AG-68 | OB-AG-05 for `write_file` (a refusal under the deny shows that the rule is evaluated); the rest: the owner at the Phase 3 exit gate (t-1-5-4), after the full-text re-read of plan task t-1-2-2 (Phase 3) |
| AO-02 | Path matching: glob details, `~`, case, symlink, 8.3 name, UNC, and whether a `write_file` target on a folder covers its contents (the page states recursion for reads) | AG-66 | OB-AG-05 for the absolute-path form of 5.1 (drive letter and backslashes); the spellings and the folder recursion: the owner at the Phase 3 exit gate (t-1-5-4), unless a probe of the observation plan covers them |
| AO-03 | Does the harness refuse a call to a tool outside `tools`; what each `commandExecutionPolicy` value does | AG-11, AG-10 | the CTL-03 and CTL-08 probes of the observation plan, after PC-05 has recorded the tool names each surface exposes |
| AO-04 | The app's review-policy default, the outcome of a rejection, and whether `artifactReviewPolicy` applies to the app | AG-51, AG-29r, PH-3 | OB-AG-07 |
| AO-05 | The permission mode of scheduled tasks in the app | AG-22, AG-72 | the owner: no scheduled task is part of a standard run until it is read |
| AO-06 | How far the app and agy sync reaches for permission rules | AG-02 | Phase 4 (the pilot): the person sets the rules in each surface and does not rely on the sync before |
| AO-07 | Worktree base branch, uncommitted files and merge-back | AG-15, Q-24 | OB-AG-09 for subagent worktree writes and removal on kill; the base branch, uncommitted files and merge-back: Phase 4 (the pilot) |
| AO-08 | agy is not installed: the owner installs agy 1.2.14 by the vendor script and chooses the login route before any TUI or HDL observation | F-19, AG-03, AG-43 | the owner, in Phase 3, before PC-05 reads agy's version |
| AO-09 | For the later WSL2 route: the sandbox technology and its behaviour when unavailable, `--print-timeout` at expiry, the soft-deny stderr notice, the version command of agy | AG-69, AG-70, AG-41, Q-22, Q-26 | the lifting conditions of 6.3 and the explicit owner decision that lifting D-24 requires |
| AO-10 | Sharing not recorded: S-092 groups "Antigravity 2.0/IDE" under one Settings path, so whether the IDE shares the app's permission settings is not established; the Gemini CLI, which shares `~/.gemini` (F-04), is not mentioned by any page read. The IDE and the Gemini CLI stay out of scope (D-01, D-05) and the scope is not widened | S-092, F-01, F-04 | the planner decides whether to record it |

### 7.2 Choices for other drafters, resolved by D-27 and D-23

- There are no ctl scripts. The ten script names of the first draft, the dispatcher, the launcher, the
  active-run record, the supervisor and audit modes and the sandbox canary are withdrawn as bindings.
  CTL-01 needs no script name.
- CTL-04 and CTL-05 have no native mechanism. The units and proxy ceilings of the first draft (a turn
  as a model invocation, a tool-call count, minutes) are withdrawn; both are residual risk covered by
  the human gate (D-28). The acceptance tests of `design-core.md` that need a typed stop record or a
  proxy ceiling cannot be observed natively; the planner rewords them.
- The controls that the first draft carried by hooks (CTL-09, CTL-11, CTL-12, CTL-13, CTL-18) are
  residual risk covered by the human gate on all three surfaces; CTL-14 and CTL-19 add the CLIs of
  D12; the HDL rows rely on `--json-schema` and soft-deny only.
- D-27 bans repository hooks and plugin mods, not CLIs that a person runs (D12): contract_check
  (CTL-14), the compiler and the parity check (CTL-20) and engine_preflight (CTL-19) are named in
  section 2.3; CTL-23 relies on the existing repository gates; no tool is designed for CTL-15 and
  CTL-17 (INSTRUCTED). The core and `design-toolchain.md` own these CLIs and gates; this profile only
  names them.
- User-level configuration is permission rules and settings only (section 5, the single source of
  the deny paths, D10). The hook claims AG-32, AG-33 and AG-61 to AG-65 stay registered for the
  record.

### 7.3 Research

The six fetches of the first draft are the only vendor reads (0.3); this revision made none.
