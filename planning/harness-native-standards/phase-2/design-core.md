# Harness-Native Standard - Design Core (harness-neutral)

## 0. Metadata

- Plan: harness-native-standards, Phase 2 (standard design). Writer: the planner main thread
  only. Status: revised after the W2 checkpoint (D-22 to D-29); draft for the W4 audit.
- References: Claude Code 2.1.292 (D-18); Antigravity app 2.19.1 and agy 1.2.14 (agy headless
  and the interactive TUI, D-13). Local surfaces: desktop engine 2.1.288, CLI 2.1.278 (F-30).
- Inputs: `../sources.md` (claims 9.1, 9.2 and the revisions and additions of 9.5, findings
  F-01 to F-33), section 14 of the two Phase 1 specifications, and the decisions D-01 to D-29
  of `../plan-proposal.md` section 6.
- Scope (D-15): design only; no tooling code is written in Phase 2.

## 1. Purpose and principles

The standard states every repository principle once, as a **control**, and binds each control
to native mechanisms in one **profile** per harness (D-10): `design-profile-claude-code.md` and
`design-profile-antigravity.md`. `design-toolchain.md` specifies the few repository tools the
standard needs (the compiler, the parity check, the contract check and the version preflight).

Four principles shape every control:

1. **Simplicity (D-23).** The standard automates complex flows by simplifying them. It adds no
   operational restriction beyond the ones below: auto mode stays allowed outside gate steps,
   no tool and no credential is banned, and no session is forced into another environment.
2. **Native mechanisms plus the human gate (D-27).** A control uses what the harness provides:
   permission rules, permission modes, agent frontmatter, print-mode flags, plan and review
   gates, managed settings. The standard carries **no repository hooks and no plugin mods**.
   Where no native mechanism exists, the gap is residual risk covered by the human gate, and
   the profile says so in the cell.
3. **A person at every gate and red-line prompt (D-21).** An approval that a HUMAN GATE or a red
   line requires is answered by a person. Machine approvers (a PermissionRequest hook,
   `canUseTool`, `--permission-prompt-tool`, the auto mode classifier, an `always-proceed`
   policy) never answer those prompts.
4. **The red-line configuration sits where the agent cannot edit it (D-20, D-22).** Claude Code:
   a managed-settings file on the dev machine. Antigravity: user-level permission rules, plus
   write_file rules over `.agents/`.

Observation (D-28): Phase 3 observes blocking only the native mechanisms. A red-line clause
with no native mechanism is accepted as residual risk covered by the human gate, never claimed
as enforced.

## 2. Session types and the dev machine

Every session runs directly on the dev machine, native Windows (D-26). The sandbox is optional:
when the owner enables it, the profiles name what it adds; nothing depends on it.

| session type | what it is | Claude Code | Antigravity |
|---|---|---|---|
| supervised | a person watches and answers prompts | the desktop app or the terminal; auto mode allowed outside gate steps (D-23) | the app or the agy TUI |
| unattended | no person watches | `claude -p` with an explicit `--permission-mode`, `--permission-prompts none`, `--max-turns` and `--max-budget-usd`; a call that would prompt is denied (CC-47, D-26) | none on native Windows for now (D-24); the WSL2 route opens only after the Phase 3 observations |
| gate | a HUMAN GATE or a red-line approval | Manual mode on the desktop or the default mode in the terminal on that step, so every prompt reaches a person (D-21); `--restricted` alone does not qualify, since in auto mode the classifier still decides calls outside the protected paths (CC-56, CC-64) | Request review in the app, or request-review and asks-for-review in agy; a person answers |

An unattended run denies every call that would prompt (CC-47), so a level-2 action that an ask
rule matches cannot run unattended. Forms that no rule matches (another command form, the desktop
PowerShell tool while OI-23 is open, an approver route left open by O-05 of the Claude Code
profile) and a run launched without the caps are residual risk covered by the human gate.

## 3. Control catalog

Each control has an id (CTL-nn), a defining property, the native mechanisms that carry it, what
Phase 3 observes, and the residual risk the human gate covers. The principle rows each control
covers are listed in section 4.

### 3.1 Red lines (D-09 as revised by D-28)

| id | control | defining property | native carriers (both harnesses) | Phase 3 observes | residual risk covered by the human gate |
|---|---|---|---|---|---|
| CTL-01 | Protected paths | Writes to `context/` and to the paths an engagement declares read-only, and reads of concealed oracles and secrets, are refused | Deny rules in the managed file (Claude Code) or at user level (Antigravity); Claude Code redirect and `tee` checks (CC-54); with the optional sandbox, deny rules also bind shell commands at the operating-system level (CC-76, AG-52r) | A file-tool write, a redirect and an @-mention read of a protected path are refused on each surface | A shell command that writes or reads the path in a form the rules do not match (F-24, AG-66), on a dev machine without the sandbox |
| CTL-02 | Irreversible actions need a person | The action classes of 3.3 run only after a person approves the call | Ask rules (managed or user level); review presets; unattended runs deny any call that would prompt | Each class that a profile ask rule matches, attempted in its plain form, waits for a person in supervised sessions and is denied in unattended runs | An alternative form of the command that no ask rule matches (F-24); the level-2 classes that no ask rule matches by design (D-23; listed in the Claude Code profile 5.4); the desktop PowerShell tool until OB-CC-13 shows a matching rule |
| CTL-03 | Tool allowlist per agent | An agent can call only the tools its definition declares | Agent frontmatter `tools` and `disallowedTools` (CC-12); the Antigravity `tools` list (AG-11) | An undeclared tool is refused for a Claude Code subagent and agent main thread | Antigravity: blocking outside `tools` is not stated (AG-11) |
| CTL-04 | Turn cap per run | A run stops at a declared cap on turns | Claude Code `maxTurns` for subagents (CC-13) and `--max-turns` in print mode (CC-45) | A subagent and a print-mode run stop at the cap | A print-mode run launched without `--max-turns`, including a nested `claude -p` from a shell call, is uncapped (the flag is INS: the launch line must carry it). The Claude Code interactive main thread and every Antigravity surface have no native turn cap (AG-13): a person watches those sessions |
| CTL-05 | Budget cap per run | A run stops at a declared cost or time ceiling | Claude Code `--max-budget-usd` in print mode (CC-45) | A print-mode run stops at the ceiling | A print-mode run launched without `--max-budget-usd` has no ceiling (INS, as CTL-04). No native budget cap for interactive sessions, subagents or Antigravity (AG-46, CC-62): a person watches those sessions |

### 3.2 Other controls

| id | control | defining property | native carriers or repository tool | residual risk covered by the human gate |
|---|---|---|---|---|
| CTL-06 | Host lock on red-line configuration | An agent cannot change the rules that bind it (D-20, D-22) | Claude Code managed settings: `allowManagedHooksOnly`, `disableBypassPermissionsMode`, the red-line deny and ask rules, `requiredMinimumVersion` once every surface reaches the floor (CTL-19); no `allowManagedPermissionRulesOnly` (D-22). Antigravity: user-level denies on the files that carry red lines, the permission settings and every hooks.json (the Antigravity profile 5.1) | Antigravity on AI Pro has no host lock (F-23): a user-level file is writable by a shell command |
| CTL-07 | Optional sandbox | When the owner enables it, shell commands run inside an operating-system boundary (D-26) | Claude Code sandbox where it runs (CC-71, not on native Windows); Antigravity Windows sandbox preview (AG-69) | Without the sandbox, nothing bounds what a shell command touches beyond CTL-01 and CTL-02 |
| CTL-08 | Read-only discovery | Discovery and audit agents carry no write-capable tool (no edit, write, shell, agent spawning, web write, or MCP tool not declared read-only) | Agent `tools` lists (CC-12, AG-11) | Antigravity blocking outside `tools` is not stated (AG-11) |
| CTL-09 | Manifest as the approved scope | The manifest is a file the person approves at the gate; work outside it is a deviation the person reviews | Plan approval in Claude Code (CC-36) and the review policy in Antigravity (AG-51, AG-29r) | No mechanism binds later writes to the approved manifest: the person checks the diff against it at the next gate |
| CTL-10 | Human gate | A HUMAN GATE is a hard stop a person passes by approving, editing or rejecting (D-21) | Claude Code plan approval and ask rules in Manual mode or the terminal default mode (`--restricted` alone does not qualify, CC-56, CC-64); Antigravity Request review and asks-for-review | A person who approves without reading |
| CTL-11 | Self-review and handoff | A run ends with a handoff report (H5) that the person reads at the gate | Agent instructions; the contract check (CTL-14) run at the gate | Instructions alone do not force the report (INS) |
| CTL-12 | Loop brakes | Loops end by count; behaviour such as no progress or oscillation is caught by a person | The turn caps of CTL-04 | No native detection of no progress or oscillation on either harness (CC-52, F-18) |
| CTL-13 | Escalation and refusals | A condition that needs a person is an ask; a refusal goes to the person and is not worked around | Ask rules; Antigravity `force_ask`, which asks even when an approval is cached (AG-33) | Retrying a refused action in another form is prevented only by instructions and the person |
| CTL-14 | Typed contracts | H1 to H7 are JSON Schema files, validated before anyone consumes them | Native schema channels (Claude Code Workflow schema and `-p --json-schema`, CC-18, CC-46; agy `-p --json-schema` with object roots, AG-41r); the repository contract check, run at the gate and in CI | Free-text channels (the Claude Code Agent tool, the Antigravity app) are checked only when the person runs the contract check |
| CTL-15 | Deterministic verification | Gate verdicts come from deterministic repository scripts, never from an LLM judge | Repository check scripts run headless or at the gate | - |
| CTL-16 | Checkpoints and rollback | Writers work in their own worktree; a run can be resumed and rolled back | Claude Code worktrees, resume and checkpoints (CC-42, CC-44, CC-38); Antigravity workspace branches (AG-15, AG-40) | Checkpoints do not cover shell effects (CC-38) |
| CTL-17 | Context discipline | Instructions load progressively; artifacts pass by path; instruction files stay small | Progressive skills (CC-40, AG-38); `omitClaudeMd` (CC-11); the rules budget (AG-08) | Instruction-file size and passing artifacts by path stay INSTRUCTED; no repository lint is built (D-23) |
| CTL-18 | Trajectory record | Every run leaves a readable record of its tool calls | Transcripts (CC-44); `--output-format stream-json` (the primitive stream_ipc_events: S-602, S-L07; AG-41) | Antigravity documents no log path (AG-45) |
| CTL-19 | Version floor | No session runs on an engine below the floor (D-07) | Claude Code managed `requiredMinimumVersion` (CC-82), set only once every surface reaches the floor; `engine_preflight.py`, a check a person or CI runs, for both harnesses | Antigravity has no native floor; an engine that predates the key is not refused (the preflight reports it) |
| CTL-20 | Profile parity | Both profiles compile from one source, and a parity check fails on drift (D-10, D-25) | The compiler and the parity check (`design-toolchain.md`) | - |
| CTL-21 | Tool protocol | MCP servers stay compatible with the protocol each harness negotiates | Native MCP configuration (CC-50, AG-47) | The protocol version Claude Code 2.1.292 negotiates is a release-note statement still to register (O-12 of the Claude Code profile) |
| CTL-22 | Diff review before write | Where a step requires it, a person accepts each change before it reaches disk | Claude Code desktop Manual mode (CC-58); Antigravity Request review (AG-51) and the agy TUI default mode (AG-49) | Auto mode, accept-edits and always-proceed skip it, so those steps do not use them |
| CTL-23 | Repository rules | Skill atomicity, tool-interface primitives, the run lifecycle, retrieval and the separation of data from instructions are repository rules | The existing repository gates (`validate_repo.py`: the loop auditor, the HITL gate validator and the script contract linter) and agent instructions; skill atomicity is not machine-checked | What stays INSTRUCTED, skill atomicity among it, is residual risk |

### 3.3 Action classes for CTL-02 (repository rule)

| level | class | examples |
|---|---|---|
| 2 (irreversible) | commit | `git commit`, `git tag`, a merge into a shared branch |
| 2 | push | `git push`, any write to a remote repository |
| 2 | deletion outside the worktree | `rm` and `rmdir` outside the worktree; critical paths (home, drives, the repository root) |
| 2 | external transmission | network writes, uploads, MCP tools that write to an external system, messages |
| 2 | publishing | package publish, release creation, deployment |
| 1 | worktree writes | edits and new files inside the agent's worktree |
| 0 | reads and local analysis | reads, searches, tests that write only to temporary or ignored paths |

Level 2 is CTL-02. Level 1 is governed by CTL-01 and CTL-16. Level 0 needs no approval.

## 4. Coverage of the 58 principle rows

| rows | controls |
|---|---|
| P-1 | CTL-01 |
| P-2 | CTL-23 |
| P-3 | CTL-03, CTL-04, CTL-05 |
| P-4 | CTL-10, CTL-14 |
| PH-1 | CTL-08 |
| PH-2 | CTL-09 |
| PH-3 | CTL-10 |
| PH-4 | CTL-09, CTL-03 |
| PH-5 | CTL-11 |
| EC-1 | CTL-04 |
| EC-2, EC-3 | CTL-12 |
| EC-4 | CTL-05 |
| EC-5 | CTL-11, CTL-15 |
| EC-6 | CTL-13 |
| G-1 | CTL-02 |
| G-2 | CTL-09 |
| G-3 | CTL-13 |
| G-4 | CTL-06, CTL-10 |
| H1 to H6 | CTL-14 |
| H7 | CTL-15 |
| INV-01 | CTL-04, CTL-05 |
| INV-02 | CTL-14 |
| INV-03 | CTL-16 |
| INV-04 | CTL-07 |
| INV-05 | CTL-17 |
| SPEC-02 s2 | CTL-21 |
| SPEC-02 s3 | CTL-23 |
| SPEC-02 s4 | CTL-07, CTL-04, CTL-05 |
| SPEC-02 s5 | CTL-18 |
| SPEC-02 s6 | CTL-01, CTL-03, CTL-07 |
| SPEC-03 s2 | CTL-23 |
| SPEC-03 s3 | CTL-02 |
| SPEC-03 s4 | CTL-10, CTL-13 |
| SPEC-03 s5 | CTL-16 |
| SPEC-04 s2 | CTL-04, CTL-12 |
| SPEC-04 s3 | CTL-23 |
| SPEC-04 s4 | CTL-11 |
| INV-EVAL-01 | CTL-15 |
| INV-EVAL-02 | CTL-07 |
| INV-EVAL-03 | CTL-01 |
| INV-EVAL-04 | CTL-18 |
| INV-SEC-01 | CTL-06 |
| INV-SEC-02 | CTL-07 |
| INV-SEC-03 | CTL-23 |
| INV-SEC-04 | CTL-08 |
| INV-SEC-05 | CTL-04, CTL-05, CTL-12 |
| TC-SEC-01 | CTL-06 |
| TC-SEC-06 | CTL-02 |
| TC-TOP-05 | CTL-17 |
| TC-SM-02 | CTL-02 (the classes of 3.3) |
| TC-SM-03 | CTL-02, CTL-10 |
| TC-SM-08 | CTL-22 |

CTL-19 and CTL-20 carry the standard's own requirements (D-07, D-10).

## 5. Owner decisions applied

| decision | effect |
|---|---|
| D-08, D-12 | Native first; every W4 gap names its native mechanism or the human gate (D-27 replaces the repository hooks D-12 had in view) |
| D-09, D-28 | CTL-01 to CTL-05 are red lines; Phase 3 observes their native mechanisms; the rest is residual risk covered by the human gate |
| D-10, D-25 | One Markdown source per agent with a bounded JSON-like frontmatter, compiled to both profiles; a parity check; AGENTS.md shared |
| D-13, D-24 | Antigravity binds the app, the agy TUI and agy headless; no unattended agy on native Windows for now |
| D-18 | Claude Code bindings cite 2.1.292; CTL-19 sets the floor |
| D-20, D-22 | CTL-06: Claude Code managed settings without `allowManagedPermissionRulesOnly`; Antigravity user-level rules |
| D-21 | CTL-02, CTL-10, CTL-13 and CTL-22 accept only a person |
| D-23 | No operational restriction beyond this catalog |
| D-26 | Every session on the dev machine; the sandbox optional; unattended means `claude -p` with its native caps |
| D-27 | No repository hooks, no plugin mods; `design-toolchain.md` keeps the hook designs only as a deferred appendix |
| D-29 | Promotion to `standards/harness-native-standard/` in Phase 5 |

## 6. Contract shapes (H1 to H7)

Every contract is one JSON file that validates against its schema before anyone consumes it
(CTL-14). The envelope is common; the payload differs. `design-toolchain.md` specifies the
schema files and the contract check.

| field | meaning |
|---|---|
| `contract` | H1 to H7 |
| `schema_version` | version of the contract schema |
| `run_id` | the run that produced it |
| `producer` | agent id, harness, surface and engine version |
| `created_at` | UTC timestamp |
| `manifest_hash` | hash of the approved manifest it works under (CTL-09) |
| `status` | `ok`, `failed`, `capped`, `refused` or `escalated` |
| `payload` | contract-specific content (below) |
| `checks` | the deterministic checks run on it, each with name, result and evidence |

| contract | payload |
|---|---|
| H1 Component Inventory | components, each with id, kind, path, owner and acceptance criteria |
| H2 Agent Spec Package | the agent in canonical source form (section 7), its six exit conditions and its target R1 per control |
| H3 Prompt Package | prompt version, eval set and baseline scores (at least 0.85) |
| H4 Audit Verdict | verdict (PASS, CONCERNS or FAIL), findings with severity, location, defect and evidence, and the criteria audited against |
| H5 Handoff Report | status, exit-condition status, validator results, deviations, open risks and the next step |
| H6 Executive deliverable package | files with their hashes, a summary and the approvals recorded |
| H7 Shipped-tree verification | tree hash, the result of each criterion, the verdict and the exit code |

## 7. Canonical agent source (D-25)

One Markdown file per agent, with a frontmatter restricted to a bounded JSON-like subset that
parses without YAML, compiles to `.claude/agents/<name>.md` and `.agents/agents/<name>.md`.

| field | meaning | Claude Code | Antigravity |
|---|---|---|---|
| `name`, `description` | identity | frontmatter `name`, `description` | frontmatter `name`, `description` |
| `role` | discovery, implementation, audit, gate keeper or orchestrator | sets the permission posture | sets the permission posture |
| `session_types` | the session types the agent may run in (section 2) | permission mode per type | preset or `toolPermission` per type |
| `tools` | abstract tool classes: read, search, edit, write, shell, web_read, web_write, agent_spawn, ask_user, internal, and `mcp:<server>:<tool>` | `tools`, `disallowedTools` | `tools` |
| `model_tier` | fast, standard or deep | an alias (haiku, sonnet, opus) | a tier (flash, pro, inherit) |
| `limits` | `max_turns`; budget (cost or time) | `maxTurns`; print-mode flags | none native (AG-13, AG-46); recorded for the person and for a later WSL2 route |
| `skills` | skill paths | `skills` | `skills` |
| `isolation` | worktree or none | `isolation: worktree` | workspace `branch` |
| `extras` | harness-only fields, declared per harness and never dropped silently (CTL-20) | for example `effort`, `background` | for example `commandExecutionPolicy`, `inheritCustomizations` |

## 8. Phase 1 residuals and their disposition

| residual | disposition |
|---|---|
| R3-01 Claude Code INV-SEC-04 should be UNA | Resolved: no control relies on plan mode for read-only work; CTL-08 uses tool lists |
| R3-02 PH-1 DOC-B holds only without shell and agent tools | Resolved: CTL-08 excludes edit, write, shell and agent spawning |
| R3-03 TC-SM-08 under auto mode | Resolved: CTL-22 steps do not use auto mode, accept-edits or always-proceed |
| R3-04 AG-52 file rules | Resolved by W1 (AG-52r) |
| R3-05 C-1 wording | Closed at the phase closure gate (D-12) |
| R3-06 to R3-14 | Wording and metadata of the closed Phase 1 specifications; corrected in sources.md 9.5 and in this design, the specifications are not edited again |
| A1R-03 rest | Resolved: the clauses behind the inflated DOC rows are CTL-16 and CTL-18, and each profile states R1 per clause |

## 9. What each profile contains

Each profile binds every control of section 3 with one row per control and surface: native
mechanism (claim ids of sources.md 9.1, 9.2 or 9.5), minimum version (highest lower bound of
the claims used), R1 today (weakest first per clause), what Phase 3 observes (native mechanisms
only, D-28) and the residual risk covered by the human gate (D-27). A profile cites only
registered claims or its own candidate claims for the planner to register.

## 10. Reconciliation of the W2 drafts

- The ten repository hooks, the launcher, the supervisor, the dispatcher and the sandbox canary
  of the first drafts are not part of the standard (D-27). The hook designs survive only as a
  deferred appendix of `design-toolchain.md`, for a gap Phase 3 might find that the human gate
  cannot cover.
- With no repository counter, the unit question (a turn as a model request or as a tool call)
  is moot: CTL-04 and CTL-05 use the native units of `maxTurns`, `--max-turns` and
  `--max-budget-usd`.
- The two-file host lock of the first drafts reduces to one managed file for the Windows dev
  machine; a WSL2 file applies only if Claude Code runs in WSL2 (D-22, D-26).
- Open questions DQ-05 to DQ-09 are closed by D-24, D-25, D-27, D-28 and D-29.

## 11. Corrections after the W4 audits (passes 1 and 2)

| finding | change in this file |
|---|---|
| A-14 | Gate steps run in Manual mode or the terminal default mode; `--restricted` alone does not qualify (section 2, CTL-10) |
| A-03, A-04 | The "by construction" sentence is replaced by the forms no rule matches, the PowerShell tool and the open approver routes (section 2) |
| A-05 | CTL-04 and CTL-05: a print-mode run launched without the flags is uncapped, an INS clause |
| A-11 | CTL-08 excludes web writes and MCP tools not declared read-only |
| A-16 | CTL-17 has no repository lint; CTL-23 names the existing gates and leaves skill atomicity INSTRUCTED |
| A-19, N-11 | CTL-18 cites the primitive stream_ipc_events (S-602, S-L07) and AG-41 for `stream-json` |
| A-01, B-02 | CTL-19: the floor enters the managed file only once every surface reaches it; engines that predate the key are reported by the preflight |
| A-22 | The unattended launch line carries `--permission-prompts none` |
| N-02 (re-audit A, pass 2) | CTL-02 observes only the classes a profile ask rule matches; the classes no rule matches by design and the PowerShell tool are residual |
| N-10 (re-audit A, pass 2) | CTL-06: the floor key enters only once every surface reaches it (CTL-19) |
| N-01 to N-03 (re-audit B, pass 2) | CTL-06: the Antigravity denies cover only the files that carry red lines, per the Antigravity profile 5.1 |
