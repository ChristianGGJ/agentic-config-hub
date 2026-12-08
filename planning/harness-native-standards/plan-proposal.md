# Plan Proposal - harness-native-standards

Living document. Writer: the cs-project-planner main thread only. It is updated at every
stop of every phase until the owner approves the plan. The phase log (section 11) is
append-only; every other section is rewritten as evidence arrives.

---

## 1. Status

- **Plan:** harness-native-standards. **Current phase:** 4, TOOLS AND PILOT: manifest approved on 2026-10-09 (D-42, D-43);
  t-2-2-1 accepted; t-2-2-2 accepted (OI-08 resolved, S-L19); t-2-2-3 accepted
  with one integration gap; t-2-2-4 accepted; t-2-3-1 review: FAIL (0 CRITICAL, 3 HIGH);
  t-2-3-2 closed (670 tests green); pilot gate t-2-4-2 passed on 2026-10-10 (D-46); pilot steps 1
  to 3 done (t-2-4-3); pilot steps 4 and 5 run by the owner (the split configuration only) and step 6 done;
  P-DEPLOY closed by the deployment to the product repository on 2026-10-12 (D-47); the owner's first
  product-rooted sessions are next. Phase 3 OBSERVATION closed on 2026-10-09 without the probes (D-40); it started on
  2026-10-07 with its manifest (t-1-1-1); its human gate (t-1-1-2) passed on 2026-10-07
  (D-34 to D-37); t-1-2-1 and t-1-2-2 done; t-1-2-3 done by the owner on its main
  points (managed file installed, CLI 2.1.296); t-1-2-4 in part (agy 1.3.3 installed; rules and probe
  plugin pending). Phase 2 closed on 2026-10-06 (D-30); Phase 1
  closed on 2026-10-04. It is distinct
  from phases 1-4 of the BSP engine, which are closed.
- **2026-10-04:** W0 done; GATE 1 approved (D-01 to D-04). W1 done: four haiku
  researchers and three continuations; references fixed at Claude Code 2.1.289 and
  Antigravity 2.19.1 (`sources.md` 3.1). W1 checkpoint answered (D-05 to D-07). W2 done:
  five sonnet researchers; claims verified and registered (`sources.md` 5.2, 6 and 9).
  W2 checkpoint answered (D-08 to D-10). W3 done: both specifications drafted and
  verified mechanically (structure, ASCII, every claim identical to the register, 58
  mapping rows each). W4: both opus audits returned BLOCK (W4-A1: CRITICAL 3, HIGH 4, MEDIUM 2, LOW 1; W4-A2:
  CRITICAL 3, HIGH 4, MEDIUM 5, LOW 1); the planner verified every finding against the saved
  pages and applied correction pass 1. The re-audits returned BLOCK for Claude Code (W4-R1:
  CRITICAL 1, HIGH 3, MEDIUM 3, LOW 2) and CONCERNS for Antigravity (W4-R2: HIGH 1, MEDIUM 9,
  LOW 5); correction pass 2, the last per file, is applied. The final re-audit (W4-R3)
  returned CONCERNS with no CRITICAL or HIGH open. The owner approved the closure at the phase
  closure gate on 2026-10-04 (D-11 to D-13). **Phase 1 is closed.** Phase 2 starts only with its
  own manifest and human gate.
- **2026-10-06, Phase 2:** W0 done (read-only). GATE 1 of Phase 2 approved (D-14 to D-17):
  design and an executable plan for Phases 3 to 5, no code; 20 dispatches and 160
  main-thread tool calls; versions re-baselined in W1. W1 running: two sonnet researchers
  (version deltas, and the residuals that need a read). W1 done: Claude Code reference moved to
  2.1.292 (D-18); Antigravity unchanged; design decisions D-19 to D-21 taken at the W1
  checkpoint. W2 done: the design core and three drafts (two profiles, toolchain). At the W2
  checkpoint the owner set the simplicity principle (D-22 to D-29): native mechanisms plus the
  human gate, no repository hooks, the sandbox optional, D-19 replaced. The three drafts were
  revised to it. W3 done: the observation plan and the executable plan for Phases 3 to 5
  (`phase-2/plan/`, all five validators pass). W4: both audits returned FAIL (0 CRITICAL,
  11 HIGH); after correction pass 1 both re-audits PASS (no CRITICAL or HIGH
  open); pass 2, the last, fixed the cheap MEDIUM and LOW findings. A confirmation check
  of pass 2 PASSES on both scopes; six open items go to the owner. Phase 2 closed on
  2026-10-06 with the owner's approval (D-30 to D-33). Phase 3 starts only with its own manifest and
  human gate (t-1-1-1, t-1-1-2).
- **Files in this folder:** this proposal, `sources.md`, `elicitation-agenda.json`,
  `elicitation-ledger.jsonl`, `harness-spec-claude-code.md` and `harness-spec-antigravity.md`.
  Phase 2 writes its files in `phase-2/`.

## 2. Problem and evidence

- The repository's configurations are a sound base: the four pillars, the 5-Phase
  Protocol, the six exit conditions, contracts H1-H7 and the SWE-Agentic Standard
  (specs 01-06). They are not packaged to be integrated into a project and run while
  depending on one specific harness alone.
- Phases 1-4 answered with an engine of our own (BSP over a SQLite WAL ledger), proven
  on Claude Code. Antigravity was declared out of scope there
  (`documentation/delivery/fase-4-CLOSURE.md`, section 2).
- **Al-Tiket today:** no runtime governs an agent session. The nine `axo-*` agents are
  registered in no harness, and `harness/settings.json` (87 deny and 158 ask rules) is
  installed nowhere. Nothing enforces their `tools`, their `maxTurns` or the policy
  (`ecosystems/_local/al-tiket/MANIFEST.md` 8.6, EF-05; `HANDOFF.md` 11.7). Its
  conformance matrix meets 1 of 67 rows and closes none, mostly for that reason.
- The earlier harness research (2026-09-18) is a set of hypotheses, not facts. The
  Phase 3 audit found stale API parameters in the Claude lane and left the
  Gemini/Antigravity lane unverified (`fase-2-especificaciones-gemini.md` 3.1, finding
  P8). W0 adds that some CLI facts were observed on a stale 2.1.78 binary (`sources.md`
  F-02).
- W1 (2026-10-04) found that both harnesses now expose the native mechanisms the earlier
  research had to work around: agents registered as files on both sides, native agent
  orchestration on both sides, hooks on both sides, and AGENTS.md read by both
  (`sources.md` F-09, F-10, H-AG-12).
- W4 (2026-10-04) found native coverage thinner than the W3 drafts read. A Claude Code Bash
  deny rule is not a security boundary, and its sandbox does not run on native Windows
  (F-24, F-16); Claude Code has approvers that are not people (F-22); Antigravity keeps the
  files that carry its red lines in an unprotected workspace on AI Pro (F-23); most fan-out
  caps are defaults (F-25). Counting the weakest level of each mapping row first, Claude
  Code has 7 of 58 rows at DOC-B and Antigravity 7 of 58.

## 3. Objective and success criteria (draft)

**Objective.** One harness-native standard per harness, for Claude Code and for
Antigravity, that uses each harness's own orchestration, permission and human-approval
mechanisms without losing the repository's principles. It applies first to Al-Tiket and
then stays as the repository's general standard.

**Requirements fixed by the owner** (ledger, areas EQ-02 and EQ-08):

- **Full parity.** Each harness profile must run the complete ecosystem on its own, so
  that the owner can use a single harness for everything when preferred.
- **Default operating model.** Antigravity runs the code-implementation agents; Claude
  Code runs audit and, sometimes, architecture and design. Work crosses from one harness
  to the other through files in the repository.
- **Version policy.** Each harness profile declares the minimum version that brings each
  mechanism it relies on. An R4 reading at session start compares versions, and any
  change triggers re-verification of the affected claims. The headless CLI is updated on
  purpose, or moved to the auto-updating native installer.

**Draft success criteria.** They become machine-checkable before the plan is assigned
(cs-project-planner heuristic 5).

| id | Criterion | Status |
|---|---|---|
| SC-1 | For each harness, every repository principle in section 14 of its specification maps to a native mechanism with a minimum version and an R1 level, or is declared UNAVAILABLE with a compensating control | Draft |
| SC-2 | Every red line has a native mechanism bound at its documented level, or is declared residual risk covered by the human gate; nothing is claimed ENFORCED without an observation (R1.1) | Revised by D-40: the Phase 3 probes were omitted (was D-28, and D-09 before it) |
| SC-3 | The Al-Tiket pilot runs the same agent set on each harness alone, and in the default split, with the six priority conformance rows re-assessed on evidence | Draft; route fixed by D-08 and D-10 |
| SC-4 | Each harness profile declares a minimum version per mechanism and a re-verification trigger for self-updates | Draft; policy fixed by D-07 |
| SC-5 | One canonical source compiles to both harness profiles, and a parity check passes on every agent; a field one harness lacks is declared, never dropped silently | Draft; from D-10 |

## 4. Scope and planes

- **Hub (development plane):** the general standard. In Phase 1, only this folder; the
  location of the standard itself is decided in Phase 2.
- **Product plane:** the Al-Tiket pilot goes into a separate manifest inside
  `ecosystems/_local/al-tiket/` in a later phase. Phase 1 reads it and never writes to
  it. The two planes never share a manifest.
- **In scope:** Claude Code (reference 2.1.289; desktop engine 2.1.286 and CLI 2.1.278
  measured here) and Antigravity 2.19.1: the agent app, with its CLI `agy` as the
  headless surface (D-05). The owner uses Antigravity on Google AI Pro (D-06).
- **Out of scope:** Antigravity IDE 2.5.5 (D-01) and the Gemini CLI (D-05). For both,
  only the files they share with Antigravity under `~/.gemini` are documented.
- **Constraints on any pilot proposal:** offline-first; never a server on a LAN; no
  product scope before M4; about 25 hours a week of capacity.

## 5. Working model

- Work runs in waves of at most 5 subagents in parallel, and each wave is verified before
  the next one is planned.
- **Phase 1 waves:** W1, four haiku researchers (done); W2, five sonnet researchers, two
  for Claude Code and three for Antigravity (D-05); W3, two sonnet drafters, one per
  specification; W4, opus audits and re-audits. Researchers' verified claims reach the
  drafters verbatim.
- One writer per file. Researchers never write in the repository: they return claims
  with sources. At most one sonnet drafter per specification file. The planner writes
  this proposal, `sources.md` and the elicitation files.
- **Model routing:** haiku to index, locate sources and extract data points; sonnet for
  deep research by topic and for drafting; opus for synthesis and audit. Every dispatch
  passes an explicit model. Fable needs the owner's approval.
- **Phase 1 budget:** 20 dispatches (15 planned, 5 in reserve) and 150 main-thread tool
  calls, metered from the session log at every stop, with an alert at 80 percent.
  Continuations of an agent already dispatched (SendMessage) are counted separately.
- **Phase 2 budget:** 20 dispatches and 160 main-thread tool calls (D-16), metered from the
  Phase 2 start, with an alert at 80 percent.

## 6. Decisions taken (from the elicitation ledger)

| id | Date | Decision | Source |
|---|---|---|---|
| D-01 | 2026-10-04 | The Antigravity harness is the agent app 2.19.1 only; Antigravity IDE 2.5.5 is a recorded finding | Ledger seq 1 (EQ-01) |
| D-02 | 2026-10-04 | Both harnesses: Antigravity mainly for code implementation, Claude Code for audit and sometimes architecture and design; each harness must run the whole ecosystem on its own | Ledger seq 2 (EQ-02) |
| D-03 | 2026-10-04 | Strict reading: ENFORCED needs a first-hand observation or a run recorded in this repository; R4 extended with names-only listings, `claude --help` and the session's tool surface | Ledger seq 3 (EQ-03) |
| D-04 | 2026-10-04 | Phase 1 manifest approved as presented | GATE 1 |
| D-05 | 2026-10-04 | The Antigravity CLI (`agy`) is in scope as Antigravity's headless surface; the Gemini CLI is out; W2 runs 2 Claude Code and 3 Antigravity researchers | Ledger seq 4 (EQ-10) |
| D-06 | 2026-10-04 | The owner uses Antigravity on Google AI Pro | Ledger seq 5 (EQ-07) |
| D-07 | 2026-10-04 | Version policy: a minimum version per mechanism, and re-verification whenever an R4 reading shows a change | Ledger seq 6 (EQ-08) |
| D-08 | 2026-10-04 | Execution is native on each harness; the gaps are closed by the repository's deterministic stdlib scripts called from native hooks, and by headless runs with `--json-schema`; the BSP engine stays outside this standard | Ledger seq 7 (EQ-04); its hooks revised by D-27 |
| D-09 | 2026-10-04 | Acceptance bar: the red lines (deny rules, approval before irreversible actions, the tool allowlist per agent, turn or budget caps) must be observed blocking on each harness; other principles may stay DOCUMENTED, or INSTRUCTED with a declared residual risk | Ledger seq 8 (EQ-05); revised by D-28 |
| D-10 | 2026-10-04 | Structure: a harness-neutral core plus one profile per harness, compiled from a single source into `.claude/agents/` and `.agents/agents/` with each harness's settings and hooks; AGENTS.md as the shared instruction file; a parity check | Ledger seq 9 (EQ-06) |
| D-11 | 2026-10-04 | Five phases (discovery, standard design, observation, the Al-Tiket pilot, adoption) at about 25 hours a week | Ledger seq 10 (EQ-09) |
| D-12 | 2026-10-04 | D-08 stands with conditions: Phase 2 designs an explicit control for each gap W4 found (C-1), Phase 3 decides by observation, and if a red line cannot be observed blocking, D-08 reopens | Closure gate (C-1); its observation condition revised by D-28 |
| D-13 | 2026-10-04 | The interactive agy TUI is in scope as an Antigravity surface alongside headless agy; its claims count, and Phase 3 observes it | Closure gate (C-2) |
| D-14 | 2026-10-06 | Phase 2 manifest approved as presented: deliverables in `phase-2/` (design core, two profiles, toolchain, observation plan, the plan for Phases 3 to 5, Phase 2 elicitation), waves W1 to W4, the Phase 1 rules carried over | GATE 1 of Phase 2 |
| D-15 | 2026-10-06 | Phase 2 scope: design documents, JSON schemas and the executable plan for Phases 3 to 5; no tooling code (the compiler, the hooks and the parity check are built in Phases 3 to 5) | GATE 1 of Phase 2 |
| D-16 | 2026-10-06 | Phase 2 budget: 20 dispatches and 160 main-thread tool calls, metered from the session log, alert at 80 percent | GATE 1 of Phase 2 |
| D-17 | 2026-10-06 | Versions: W1 checks for releases after Claude Code 2.1.289, Antigravity 2.19.1 and agy 1.2.14 and re-verifies the affected claims; new references are approved at the W1 checkpoint (D-07) | GATE 1 of Phase 2 |
| D-18 | 2026-10-06 | The Claude Code reference moves to 2.1.292 (published 2026-10-06); the limitations fixed in 2.1.290 to 2.1.292 go to section 7 of sources.md; Antigravity stays at app 2.19.1 and agy 1.2.14 | W1 checkpoint (D-17) |
| D-19 | 2026-10-06 | Unattended Claude Code sessions (headless or auto) run in WSL2 with the Bash sandbox on and failIfUnavailable set; supervised sessions run on native Windows in Manual mode; WSL2 is installed by the owner | Phase 2 ledger seq 1 (DQ-01); replaced by D-26 |
| D-20 | 2026-10-06 | Host lock: Claude Code red-line rules and hooks live in a managed-settings.json on this machine (allowManagedHooksOnly, allowManagedPermissionRulesOnly, disableBypassPermissionsMode); Antigravity red-line hooks and rules live at user level, with write_file rules over `.agents/`; the owner installs them in Phases 3 and 4 | Phase 2 ledger seq 2 (DQ-02); amended by D-22; narrowed by D-33 |
| D-21 | 2026-10-06 | A person answers every HUMAN GATE and every red-line prompt (Manual mode or --restricted on those steps, no machine approver); the auto classifier approves only work that is not a red line; the session type sets the permission mode (DQ-04) | Phase 2 ledger seq 3 and 4 (DQ-03, DQ-04) |
| D-22 | 2026-10-06 | Host lock (amends D-20): managed settings without allowManagedPermissionRulesOnly, so project permission rules stay active while managed deny and ask rules prevail; with D-26, a WSL2 managed file is needed only if Claude Code runs in WSL2 | Phase 2 ledger seq 8 (DQ-02) |
| D-23 | 2026-10-06 | Simplicity principle: the standard automates complex flows by simplifying them; the human gate is the main control for risk decisions, and no further operational restriction is added (no auto-mode ban, no WSL2-only secrets, no Workflow ban, no credential ban) | Phase 2 ledger seq 9 (DQ-04) |
| D-24 | 2026-10-06 | No unattended agy on native Windows for now; WSL2 is the later route after the Phase 3 observations; the sandbox is optional | Phase 2 ledger seq 7 (DQ-07) |
| D-25 | 2026-10-06 | Canonical agent source: one Markdown file per agent with frontmatter in a bounded JSON-like subset, parsed without YAML | Phase 2 ledger seq 6 (DQ-06) |
| D-26 | 2026-10-06 | Replaces D-19: every session runs directly on the dev machine and the sandbox is optional; unattended claude -p runs are bounded by --max-turns and --max-budget-usd, and calls that would prompt are denied | Phase 2 ledger seq 10 (DQ-01) |
| D-27 | 2026-10-06 | Minimal machinery: native mechanisms plus the human gate; no repository hooks and no plugin mods in the standard; the gaps are residual risk covered by the human gate | Phase 2 ledger seq 11 (DQ-08) |
| D-28 | 2026-10-06 | Revises D-09: Phase 3 observes blocking only the mechanisms that are native; red-line clauses without a native mechanism are accepted as residual risk covered by the human gate | Phase 2 ledger seq 12 (DQ-09) |
| D-29 | 2026-10-06 | The standard is promoted to standards/harness-native-standard/ in Phase 5 | Phase 2 ledger seq 5 (DQ-05) |
| D-30 | 2026-10-06 | Phase 2 closed with the owner's approval; the six open items of the W4 confirmation check go into the Phase 3 and Phase 4 manifests (t-1-1-1, t-2-1-1); the bus factor of one (PM-108) and the lack of dedicated support for the hub's adopters are accepted risks | Phase 2 closure gate (CG-1) |
| D-31 | 2026-10-06 | The managed file adds `allowManagedModsOnly` and `disableSideloadFlags`, so no sideloaded or session-written mod can answer a prompt (D-21); no Edit deny on `.claude/settings*.json` or `.claude/agents/**`, which stays residual risk covered by the human gate (R-27) | Phase 2 closure gate (CG-2) |
| D-32 | 2026-10-06 | The five hand-written cs-* agents of the hub stay outside the compiler and the parity check; migrating them is a separate later plan | Phase 2 closure gate (CG-3) |
| D-33 | 2026-10-06 | Confirms D10: the Antigravity user-level denies cover only the permission settings files and the hooks.json files, not the whole `.agents/` folder (narrows D-20) | Phase 2 closure gate (CG-4) |
| D-34 | 2026-10-07 | Phase 3 manifest approved (`phase-3/manifest.md`): 19 tasks, 25 probes, 6 preconditions, the Phase 2 closure items and D-31 absorbed, OB-CC-09 and OB-CC-16 with the desktop sessions closed | Phase 3 gate t-1-1-2 |
| D-35 | 2026-10-07 | Machine-wide effects accepted: OI-11 (`allowManagedHooksOnly` turns off user and project hooks in every project), the managed ask and deny rules in every project and mode, and the Antigravity user-level denies in every workspace root | Phase 3 gate t-1-1-2 |
| D-36 | 2026-10-07 | The probe environment lives at `C:\Users\Chris\harness-probes`, outside the hub, until the Phase 5 currency check | Phase 3 gate t-1-1-2 |
| D-37 | 2026-10-07 | Phase 3 planner budget: 120 tool calls and 6 dispatches, alert at 80 percent; the only network use is a read-only subagent re-read of the vendor pages behind AG-66 to AG-72 | Phase 3 gate t-1-1-2 |
| D-38 | 2026-10-09 | The probes run on the installed engines without a release-notes check; the claims read from undated pages stay UNVERIFIED for the installed versions (Claude Code 2.1.295 and 2.1.296, app 2.21.1, agy 1.3.3) until the Phase 5 currency check (t-3-2-3) | Owner, 2026-10-09 |
| D-39 | 2026-10-09 | The Claude Code probes go first, from the planner's runbook; the Antigravity setup (PC-04) and probes follow. Whether server-managed settings replace the installed file is not known, so OB-CC-08 decides it first | Owner, 2026-10-09 |
| D-40 | 2026-10-09 | The owner omits the Phase 3 probes: Phase 3 closes without observation; every binding stays at its documented level (with `blocking per T1` where a T1 source says so) and nothing is claimed ENFORCED (R1.1 unchanged); SC-2 is rewritten and the observation bar of D-28 no longer applies; the probe environment stays until the owner removes it | Owner, 2026-10-09 |
| D-41 | 2026-10-09 | The installed managed file stays: the host lock of CTL-06 and the red-line rules, with the effects accepted in D-35 | Owner, 2026-10-09 |
| D-42 | 2026-10-09 | Phase 4 manifest approved (`phase-4/manifest.md`): four builds by sonnet builders with an opus review and at most two correction passes per file; agent_compiler.py v1 is overwritten; the catalog deletion and every commit wait for the owner order; nothing in ecosystems/ before the pilot gate | Phase 4 gate t-2-1-2 |
| D-43 | 2026-10-09 | Phase 4 planner budget: 150 tool calls and 8 dispatches, alert at 80 percent; continuations counted apart | Phase 4 gate t-2-1-2 |
| D-44 | 2026-10-09 | OI-08 (the Antigravity tool names) is resolved by the owner reading the tool list of the agy 1.3.3 TUI and handing the names to the planner, with no network use on the planner side | Owner, 2026-10-09 |
| D-45 | 2026-10-10 | `.gemini/compiled_subagents.json` deleted from the working tree on the owner's order (recoverable with git restore; nothing committed); the CHANGELOG.md record waits for Phase 5 | Owner, 2026-10-10 |
| D-46 | 2026-10-10 | Pilot manifest approved (`phase-4/pilot-manifest.md`): P-DEPLOY stage one runs the sessions from the ecosystem root ecosystems/_local/al-tiket (the move to the product repository at S1-01 is the remaining part); axo-security-auditor is a gate_keeper; the gated task is the S1-01 plan without product code | Pilot gate t-2-4-2 |
| D-47 | 2026-10-12 | Deployment manifest approved (`phase-4/deploy-manifest.md`): layout A, the ecosystem deployed to `agentic/` in the product repository as the live copy and the hub copy frozen as its archive; the planner installs the policy (HO-2); P-DEPLOY closes as product-rooted sessions with the nine agents registered on both harnesses | Deployment gate, 2026-10-12 |

At the W2 checkpoint the planner also presented the resolutions of the two conflicts
between official sources (E-1, E-2) and the reading R2.1 (`sources.md` F-21 and section
1); the owner raised no objection.

Notes added in W4: the ledger timestamps are UTC, copied from the session log, so seq 7 to 9
read 2026-10-05 while the local date was 2026-10-04. D-04 is the GATE 1 approval of the
manifest, not an elicitation answer, so the ledger has no record of it. E-3 (`sources.md` F-26) was
resolved by T1 in W4 (2.1.269). A fourth conflict, E-4 (F-29, Antigravity), goes to the
closure gate with the planner's resolution. At that gate the owner raised no objection to
the E-4 resolution (object-rooted schemas only) or to the OBSOLETE reading of the 2.5.0 hooks
entry, the one claim that oscillated (W1 read new support, W2 refuted it, both W4 audits read
a fix), and accepted the W4-R3 residuals as Phase 2 inputs.

## 7. Open questions

No open question remains for Phase 1: EQ-09, C-1 and C-2 were answered at the phase closure
gate (D-11 to D-13). The final re-audit (W4-R3) left 5 MEDIUM and 9 LOW findings and the
residual of A1R-03; the owner accepted them as Phase 2 inputs (phase log). The
specifications list their own open questions in section 13.

## 8. Architecture of the standard (direction decided at the W2 checkpoint)

The direction is decided (D-08 to D-10); the design itself is Phase 2 work.

- **A-1 Common core plus harness profiles (D-10).** A harness-neutral core states the
  principles, the contracts H1-H7 and every agent once; each profile binds them to native
  mechanisms, with a minimum version (D-07) and an R1 level per binding.
- **A-2 One source, compiled per harness (D-10).** Both harnesses register agents as
  Markdown files with YAML frontmatter (`.claude/agents/`, `.agents/agents/`), and both
  read AGENTS.md (`sources.md` F-09). The compiler maps the shared fields and declares the
  fields one harness lacks: the model is an alias in Claude Code and a tier in
  Antigravity; `maxTurns` exists only in Claude Code; `commandExecutionPolicy` only in
  Antigravity. `scripts/agent_compiler.py` needs a new Antigravity target, because its
  current JSON catalog rests on a refuted premise (F-05). A parity check fails the build
  when the two profiles drift.
- **A-3 Native execution with repository hooks (D-08).** Orchestration runs natively: the
  Agent tool and Workflow scripts in Claude Code, `invoke_subagent` in Antigravity. The
  gaps (no-progress and oscillation detection on both harnesses; in Claude Code, a budget cap
  outside print mode, a turn cap outside subagents and print mode, and typed results outside
  Workflow and print mode; in Antigravity, turn and budget caps, barriers and typed results in the app) are closed by deterministic stdlib
  scripts that native hooks call (Claude Code Stop, SubagentStop and PreToolUse;
  Antigravity Stop, PreToolUse and PostInvocation), and by headless runs with
  `--json-schema`. Hooks fail open on both harnesses (F-17), so every gate hook must be
  designed to fail closed and be tested. The BSP engine stays in the repository, outside
  this standard. W4 adds two limits to this route: a hook-carried red line in Antigravity
  sits in an unprotected workspace file (F-23), and a Claude Code Bash rule stops only the
  command forms it matches (F-24). Closure question C-1 re-checks the premise.
- **A-4 Cross-harness work travels as files.** Contracts H1-H7 live in the repository as
  typed files, so an artifact produced in Antigravity can be audited in Claude Code
  (D-02).
- **A-5 Red lines enforced by mechanisms, proven by observation (D-09).** Deny rules,
  approval before irreversible actions, tool allowlists and turn or budget caps are
  carried by harness mechanisms and must be observed blocking in Phase 3; whatever stays
  INSTRUCTED is listed as residual risk.
- **A-6 Human gates between orchestration runs.** A Claude Code workflow run has no stage
  sign-off and pauses only for agent permission prompts and usage-limit waits (`sources.md`
  CC-18); Antigravity offers a Plan Review Policy and Request Review
  (`sources.md` AG-29, AG-35). The HUMAN GATE of the 5-Phase Protocol sits between runs,
  carried by plan approval and ask rules. A prompt is a stop, but a person answers it only
  where no machine approver is configured (F-22).

## 9. Roadmap by phases (draft)

| Phase | Content | Exit condition |
|---|---|---|
| 1 Discovery (closed 2026-10-04) | Two harness specifications, the source register, the decisions | Phase 1 success predicate met and the owner's approval |
| 2 Standard design (closed 2026-10-06; design and plan, no code, D-15) | The core, the two profiles, the Antigravity compiler target and the parity check, a control for each gap W4 found (D-12) carried by native mechanisms and the human gate (no repository hooks, D-27), the W4-R3 residuals, the version policy (D-07), the observation plan for Phase 3, the executable plan for Phases 3 to 5 (WBS, CPM, critique, premortem, blind-spot audit) | The design passes plan critique, premortem and blind-spot audit, and an adversarial review with no unaccepted CRITICAL or HIGH finding; owner's approval |
| 3 Observation (closed 2026-10-09 without the probes, D-40) | Probes of the native mechanisms on each harness and surface (D-28), interactive agy included (D-13), on the current engines, per `phase-2/observation-plan.md` | Every native mechanism observed blocking (ENFORCED), or NOT BLOCKING with the owner's decision recorded; a clause with no native mechanism is residual risk covered by the human gate (D-28) |
| 4 Tools and pilot (current; the pilot in the product plane, separate manifest) | The repository tools of `phase-2/design-toolchain.md` section 8 (contract check, compiler v2, parity check, engine preflight); then Al-Tiket: compile and register the nine agents on both harnesses, install the policy, run sessions on each harness alone and in the default split | P-DEPLOY closed; the six priority rows (TC-SEC-01, TC-SEC-06, TC-TOP-05, TC-SM-02, TC-SM-03, TC-SM-08) re-assessed on evidence |
| 5 Adoption | The standard promoted in the hub, with templates, and the gates extended to cover it | `validate_repo.py` examines the new artifacts |

Phases 2 to 5 are a draft sized at about 25 hours a week (D-11). Each phase starts only with its own manifest and human gate. The W3 plan (`phase-2/plan/`)
schedules Phases 3 to 5 at 124 working days, from 2026-10-12 to 2027-04-05, if Phase 2 closes by
2026-10-09 (after the W4 corrections).

## 10. Risks and assumptions

| id | Risk or assumption | Mitigation |
|---|---|---|
| R-01 | Both harnesses self-update during the plan, so a verified claim can go stale | R4 readings at every stop; a version range on every claim; a re-verification trigger (EQ-08) |
| R-02 | Antigravity documentation may be thin, leaving many claims UNVERIFIED | T1 first; local evidence under R4.a; escalate capabilities that cannot be verified |
| R-03 | Haiku's retirement is announced for no earlier than 2026-10-15 | Fall back to sonnet and record the deviation |
| R-04 | Stale binaries (2.1.78) can silently change which CLI a headless run uses | The standard pins and checks the binary version (F-02) |
| R-05 | The headless CLI silently ignores invalid settings files (F-06) | A policy validation step before every headless run |
| R-06 | Capacity is about 25 hours a week for one developer | Phases sized to capacity (D-11) |
| R-07 | A shared `~/.gemini` may let Gemini CLI settings change Antigravity's behaviour (F-04) | Gemini CLI out of scope (D-05); W2 documents which shared files Antigravity reads |
| R-08 | Haiku research misclassified sources and omitted tables in W1 (F-12) | A vendor-domain list in every brief; the planner re-checks every tier |
| R-09 | The reference moves while the phase runs: Claude Code shipped 15 versions in 17 days | D-07: minimum versions, and re-verification on every R4 change |
| R-10 | Hooks fail open on both harnesses (F-17), so a gate carried by a hook can pass silently | Gate hooks designed to fail closed, and observed in Phase 3 |
| R-11 | The Claude Code Bash sandbox does not run on native Windows (F-16, E-2), and Antigravity's Windows sandbox is a preview | Sandboxing stays UNAVAILABLE or opt-in on this machine; WSL2 or containers weighed in Phase 2 |
| R-12 | The local Claude Code surfaces lack two deny-rule fixes of 2.1.289 (F-14) and are below the 2.1.289 minimum of most mapping rows (F-27); `agy` is not installed (F-19) | D-07 checks minimum versions at session start; updating Claude Code and installing `agy` are the owner's actions |
| R-13 | Many claims rest on single reads of summarized pages (F-20) | W4 audits every claim; Phase 3 observes the red lines |
| R-14 | Claude Code approvers that are not people can answer a prompt, and print mode runs project hooks without a trust dialog (F-22) | Phase 2 decides which approvers count as human; Phase 3 observes it |
| R-15 | On native Windows no native mechanism enforces a Bash red line independently of the command text (F-24, F-16) | As R-11: WSL2 or containers weighed in Phase 2; red lines observed in Phase 3 |
| R-16 | Antigravity keeps hooks and agent files in an unprotected workspace on AI Pro (F-23) | Phase 2 weighs user-level hooks and rules or an outside check of those files (C-1) |
| R-17 | In Claude Code auto mode, the classifier rather than a person decides whether the agent may edit `.claude/` settings and hooks (F-23) | `--restricted` or managed `allowManagedHooksOnly`, weighed in Phase 2 (C-1) |
| R-18 | Claude Code plan mode is not read-only for shell commands in auto or bypass-available sessions (F-28) | Read-only discovery through tool allowlists, weighed in Phase 2 |
| R-19 | (closed by D-26) WSL2 is no longer required; it stays an option for the sandbox | - |
| R-20 | The host lock needs a system-level managed-settings.json (D-20) that only the owner can install, with admin rights | Installed by the owner in Phase 3; observed before any red line counts as ENFORCED |
| R-21 | The local Claude Code surfaces lack the security fixes of 2.1.290 to 2.1.292, two of them Windows-specific (F-30) | The owner updates the desktop and the CLI; the version check of D-07 refuses older engines |
| R-22 | Without repository hooks (D-27), the gaps that no native mechanism covers (caps of the interactive main thread and the Antigravity app, no-progress detection, manifest binding, contract checks at consumption, Bash forms the rules miss) rely on the human gate; a gate a person passes carelessly is not caught by a machine | Gate checklists in the standard; Phase 3 observes the native mechanisms; a hook can be added later if an observed failure justifies it |
| R-23 | The version floor can lock the owner out of the desktop surface while the desktop engine (2.1.288) lags the floor (premortem PM-101) | The real floor enters the managed file only once every surface reaches it (plan t-1-3-6); OB-CC-09 uses a temporary probe floor from a terminal; a validation step and a break-glass removal procedure precede the install (t-1-2-2) |
| R-24 | Frequent engine releases can keep Phase 3 from closing (premortem PM-005) | D-07 re-verifies only the affected claims; at most two re-run batches (t-1-5-1); a third change goes to the owner at the exit gate (t-1-5-4) |
| R-25 | Machine approvers other than the person can answer a prompt: a session-written or sideloaded Claude Code mod, a hook in agent or skill frontmatter, and a hook in the frontmatter of an Antigravity agent file (W4 A-04, re-audit B N-03; CC-80, CC-81, AG-32) | D-31 adopts `allowManagedModsOnly` and `disableSideloadFlags`, which close the mod routes once OB-CC-14 observes them; the frontmatter hooks of both harnesses stay residual risk covered by the human gate, observed by OB-CC-14 and OB-AG-05 |
| R-26 | The desktop PowerShell tool is a second shell that the Bash rules may not cover (W4 A-03, OI-23) | Phase 3 probe OB-CC-13; residual risk covered by the human gate until a matching rule is observed |
| R-27 | In auto mode a self-edit of `.claude/settings*.json` or `.claude/agents/**` goes to the classifier, which can approve it without a person (re-audit A N-04; CC-56) | Residual risk covered by the human gate, accepted at the closure gate: no deny rule on those paths (D-31) |
| R-28 | One person runs the whole plan: a bus factor of one (premortem PM-108) | Accepted by the owner (D-30); every phase leaves a record a second person can resume from |
| A-01 | The owner keeps both harnesses installed and signed in on this machine | - |

## 11. Phase log (append-only)

- **2026-10-04, Phase 1 W0** (main thread, read-only, no subagents). Context read; R4
  readings repeated; a local version timeline built; findings F-01 to F-03. GATE 1
  presented with four questions. Budget at the gate: 24 of 150 tool calls, 0 of 20
  dispatches.
- **2026-10-04, GATE 1 approved.** Decisions D-01 to D-04. R4 extension readings done
  (S-L06 to S-L08); findings F-04 to F-06 added to `sources.md`.
- **2026-10-04, W1 done** (4 haiku dispatches, 3 continuations). References fixed:
  Claude Code 2.1.289, Antigravity 2.19.1. 50 web sources registered and 5 tiers
  corrected; findings F-07 to F-12. Budget at the checkpoint: 47 of 150 tool calls,
  4 of 20 dispatches.
- **2026-10-04, W1 checkpoint answered.** Decisions D-05 to D-07.
- **2026-10-04, W2 done** (5 sonnet dispatches). 84 web sources registered; three W1
  timeline entries refuted; hypotheses settled (`sources.md` 5.2); findings F-13 to F-21,
  with two conflicts between official sources escalated (E-1, E-2); 100 verified claims
  registered for W3 (`sources.md` 9). Budget at consolidation: 60 of 150 tool calls, 9 of
  20 dispatches.
- **2026-10-04, W2 checkpoint answered.** Decisions D-08 to D-10; E-1, E-2 and R2.1
  presented without objection. Elicitation: every CRITICAL area resolved; EQ-09 deferred
  to the phase closure gate.
- **2026-10-04, W3 done** (2 sonnet dispatches). `harness-spec-claude-code.md` (472
  lines; section 14 R1: DOC-B 41, DOC 8, INS 1, ND 8) and `harness-spec-antigravity.md`
  (476 lines; DOC-B 26, DOC 23, ND 9). The planner's mechanical check: all 100 claims
  identical to `sources.md` section 9 in every column, every cited source registered, no
  ENFORCED. W4 dispatched: two opus audits.
- **2026-10-04, W4 audits and correction pass 1.** Two opus audits (W4-A1: the Claude Code
  specification and this proposal; W4-A2: the Antigravity specification) returned BLOCK with
  23 findings in all (CRITICAL 6, HIGH 8, MEDIUM 7, LOW 2). The planner verified them against
  the saved pages, accepted all, and found more in the same pages (Bash rules are not a
  boundary, protected paths, the agy diff review). Correction pass 1: 19 claims corrected and
  7 added (CC-53 to CC-57, AG-49, AG-50); 3 sources (S-001 to S-003) and 28 search records
  (`sources.md` 4.1) registered; findings F-22 to F-27, with a third conflict between
  official sources (E-3); section 14 of both specifications rebuilt with the weakest level
  first. The W2 entry of this log says three W1 timeline entries were refuted: two were, and
  the third (custom hooks in 2.5.0) was corrected. R4 at this stop: unchanged. The W3 entry
  omitted the budget: 68 of 150 tool calls and 11 of 20 dispatches at the W4 dispatch.
  Budget now: 105 of 150 tool calls, 13 of 20 dispatches, 3 continuations.
- **2026-10-04, W4 re-audits and correction pass 2.** The re-audits returned BLOCK for the Claude
  Code specification and this proposal (W4-R1: of the 10 earlier findings, 4 resolved and 6
  partial; new CRITICAL 1, HIGH 3, MEDIUM 3, LOW 2) and CONCERNS for the Antigravity
  specification (W4-R2: no CRITICAL; HIGH 1, MEDIUM 9, LOW 5). The planner checked the key facts
  in the saved pages and applied correction pass 2, the last allowed per file: CC-36 corrected
  (plan mode is not read-only for shell commands, F-28); AG-29 split by surface (AG-51); CC-58,
  CC-59, AG-51 and AG-52 added; E-3 resolved at 2.1.269 by T1; E-4 recorded (F-29); F-23
  rescoped to both harnesses. Section 14 recount: Claude Code DOC-B 7, DOC 16, INS 1, UNA 14, ND 14, not researched 6; Antigravity DOC-B 7, DOC 14, INS 1, UNA 2, ND 28, not researched 6. The
  W4-R1 auditor created and deleted two temporary files under /tmp, outside the repository,
  against its read-only brief. Budget now: 116 of 150 tool calls, 15 of 20 dispatches, 3
  continuations.
- **2026-10-04, W4-R3 and the phase closure gate.** The final re-audit returned CONCERNS with no
  CRITICAL or HIGH open (5 MEDIUM, 9 LOW and the A1R-03 residual), so success predicate (c) is
  met. The owner approved the Phase 1 closure, carrying those residuals into Phase 2, and
  answered EQ-09 (D-11), C-1 (D-12) and C-2 (D-13); E-4 and the 2.5.0 reading stood without
  objection. Phase 1 closed. Final budget: 123 of 150 tool calls, 16 of 20 dispatches, 3
  continuations.
- **2026-10-06, Phase 2 W0 and GATE 1.** R4 re-read: desktop engine 2.1.288 (was 2.1.286), CLI
  2.1.278, Antigravity 2.19.1.0, agy not installed. Inputs checked: the eleven planning skills
  exist; the compiler still has the Antigravity target of the refuted premise (F-05); the hub
  has no project `.claude/settings.json`. GATE 1 of Phase 2 approved (D-14 to D-17). W1
  dispatched: two sonnet researchers. Phase 2 budget at this entry: 11 of 160 tool calls, 2 of
  20 dispatches.
- **2026-10-06, Phase 2 W1 and its checkpoint.** Two sonnet researchers: Claude Code published
  2.1.290 to 2.1.292 after the reference, with security fixes the local surfaces lack (F-30);
  Antigravity published nothing new. Nine release-note facts were checked in the saved results.
  sources.md gained 21 sources, section 9.5 (12 revisions and additions) and F-30 to F-33. At
  the checkpoint the owner moved the Claude Code reference to 2.1.292 (D-18) and answered DQ-01
  to DQ-03 (D-19 to D-21; DQ-04 resolved by them). DQ-05 and DQ-06 go to the W2 checkpoint.
  Phase 2 budget at this entry: 18 of 160 tool calls, 2 of 20 dispatches.
- **2026-10-06, Phase 2 W2 and its checkpoint.** The planner drafted `phase-2/design-core.md` (23
  controls, coverage of the 58 rows); three sonnet drafters wrote the Claude Code profile, the
  Antigravity profile and the toolchain (ten fail-closed hooks). At the checkpoint the owner chose
  simplicity over machinery: the human gate is the main control, the sandbox is optional, every
  session runs on the dev machine, and the standard carries no repository hooks (D-22 to D-29;
  D-19 replaced, D-09 and D-20 revised). The drafts are revised to it by their own writers.
  Phase 2 budget at this entry: 43 of 160 tool calls, 5 of 20 dispatches.
- **2026-10-06, Phase 2 W3.** The planner wrote `phase-2/observation-plan.md` and built the executable
  plan for Phases 3 to 5 in `phase-2/plan/`: 36 chained tasks (one person supervises every session),
  107 working days from 2026-10-12 to 2027-03-11 at 25 h/week, 13 assumptions, a premortem of 12
  scenarios, and two blind-spot scans (a custom agentic-harness profile and the independent
  operations-support profile). The five validators pass after one correction pass, which added a
  backup before each configuration change, an incident procedure for a crossed red line, and installer
  integrity checks. The same pass corrected the observation plan (OB-CC-09 needs the floor installed
  first, and the floor would lock out the desktop engine; a version change re-runs only the affected
  probes, per D-07) and aligned the roadmap, SC-2, D-08 and D-12 with D-27 and D-28 (R-23, R-24 added).
  Open for the owner: the bus factor of one (PM-108). Phase 2 budget at this entry: 74 of 160 tool
  calls, 5 of 20 dispatches.
- **2026-10-06, Phase 2 W4 audits and correction pass 1.** Two opus auditors returned FAIL: A (design core,
  Claude Code profile, toolchain) 6 HIGH, 10 MEDIUM, 10 LOW; B (Antigravity profile, observation plan,
  plan) 5 HIGH, 11 MEDIUM, 11 LOW; no CRITICAL. The HIGH findings: the floor would lock out the desktop
  and OB-CC-09 targeted an engine that predates the key; a machine-wide deny on the .claude folders;
  the PowerShell tool unbound; machine approvers left open (mods); unattended caps called complete;
  a parity gate that cannot pass in the hub; probes without harmless targets; native mechanisms
  without probes; tool data under standards/ before Phase 5; no hours for D-07 re-verification. The
  planner applied 13 cross-file decisions; each writer corrected its own file (pass 1). The plan now
  has 42 tasks and 123 working days, to 2027-04-02. For the owner at closure: allowManagedModsOnly and
  disableSideloadFlags (A-04), the five hand-written hub agents (A-06), the bus factor (PM-108).
  Phase 2 budget at this entry: 96 of 160 tool calls, 7 of 20 dispatches.
- **2026-10-06, Phase 2 W4 re-audits and correction pass 2.** Both re-audits PASS: A closed 21 of 26 ids
  (5 partial, none open) and raised 4 MEDIUM and 7 LOW; B closed 23 of 27 (4 partial, none open) and
  raised 5 MEDIUM and 7 LOW. Pass 2, the last allowed, fixed the cheap ones: the Antigravity denies
  narrowed to the files that carry red lines, planted approvers removed between probes, a parity gate
  that fails over zero agents, the new test ranges in the acceptances, the t-1-3-4 mismatch, and the
  stream-json citation. The plan has 42 tasks and 124 working days, to 2027-04-05. R-25 widened; R-27 added.
  Phase 2 budget at this entry: 108 of 160 tool calls, 7 of 20 dispatches.
- **2026-10-06, Phase 2 W4 confirmation check and closure preparation.** Both auditors checked pass 2
  only: PASS, no CRITICAL or HIGH (A: 20 of 21 items closed, 1 partial; B: all closed but 2 partial).
  No pass 3 is allowed (2 per file), so six items go to the owner, and the planner proposes that the
  Phase 3 and Phase 4 manifests (t-1-1-1, t-2-1-1) absorb them: (1) MEDIUM, A R-01: the parity
  check fixture set needs its own output root (a --root option), so fixtures never land in the hub
  discovery folders; (2) MEDIUM, B R-1: Antigravity plugin hooks are covered only for plugins installed
  when the rules are written, so a new plugin hooks.json is unruled, "every hooks.json" overstates,
  and OB-AG-05 needs a probe plugin with its rule; (3) LOW, B R-3: D10 narrows the owner's D-20 to
  the hooks.json files and needs the owner's confirmation; (4) LOW, B R-2: the t-1-2-2 and t-1-5-2
  acceptances lag their descriptions; (5) LOW, A N-06 and R-03: the preflight verdict name and the
  R1 order differ across files; (6) LOW, A R-02: design-core principle 4 still names write_file
  rules over .agents/. Three JSON outputs of the skill scripts were normalized from CRLF to LF (the
  scanner and the expander write --out files with platform newlines). Phase 2 budget at this entry:
  113 of 160 tool calls, 7 of 20 dispatches, 14 continuations (counted apart).
- **2026-10-06, Phase 2 closure gate answered.** The owner approved the closure (D-30), adopted the two
  mod keys only (D-31), kept the five hub agents outside (D-32) and confirmed D10 (D-33). The design
  files still read "pending the owner's decision" for the mod keys: D-31 records the decision, and the
  Phase 3 manifest applies it together with the six open items. Phase 2 totals: 116 of 160 tool calls,
  7 of 20 dispatches, 14 continuations; 2 of 2 correction passes per file; no CRITICAL or HIGH open.
  Nothing is committed.
- **2026-10-07, Phase 3 manifest written (t-1-1-1).** At the owner's "continua" the planner took fresh
  R4 readings (desktop 2.1.289, CLI 2.1.278, app 2.19.1.0, agy absent; S-L12) and wrote
  `phase-3/manifest.md`: 19 tasks, the 25 probes and 6 preconditions mapped to tasks, the files
  the phase writes, the six Phase 2 closure items and D-31 absorbed, the owner actions, the gate
  checklist, the planner rules and a budget of 120 tool calls and 6 dispatches. Gate t-1-1-2
  pending. Planner calls since the owner's message: 6.
- **2026-10-07, Phase 3 gate t-1-1-2 passed.** The owner approved the manifest (D-34), accepted the
  machine-wide effects (D-35), set the probe environment path (D-36) and the planner budget with the
  read-only re-read as the only network use (D-37). The planner builds the probe environment (t-1-2-1)
  without committing in it; the baseline commit is an owner step.
- **2026-10-07, Phase 3 t-1-2-1 done and t-1-2-2 drafted.** The probe environment stands at
  C:/Users/Chris/harness-probes (a repository with context/, a fake secret, a private npm package aimed
  at 127.0.0.1, a local bare remote, sentinel files, a 127.0.0.1 listener and an empty probe log); the
  baseline commit in it is left to the owner. For t-1-2-2 the planner read the settings schema bundled
  with engine 2.1.289 (S-L13, R4.c) and wrote scripts/harness/version-floors.json and, in phase-3/, the
  frozen key table, the managed-settings draft, the Antigravity rules draft, the break-glass and backup
  procedure and validate_managed_settings.py (the draft passes; a truncated copy and a copy that sets
  allowManagedPermissionRulesOnly fail; the script contract linter passes). New findings: F-37 (the
  Windows file path, and a server-managed or HKLM policy would replace the file), F-38
  (allowManagedModsOnly is ignored by the desktop engine 2.1.289), F-39 (a native ceiling,
  requiredMaximumVersion, exists; not adopted). The re-read of AG-66 to AG-72 is running.
- **2026-10-07, Phase 3 t-1-2-2 done: AG-66 to AG-72 re-read.** One sonnet researcher (Phase 3 dispatch 1
  of 6, read-only web, D-37) re-read S-091 to S-096 on 2026-10-07. AG-67 and AG-72 hold; AG-66, AG-68,
  AG-69, AG-70 and AG-71 hold in part and get revision rows (AG-66r to AG-71r); AG-64 gets AG-64r (the
  hooks page lists 22 tool names, useful for OI-08). AG-68r contradicts F-35: on Windows the app has its
  own rule table with write_file and read_file and Allow, Deny and Ask lists (F-40); OB-AG-01 still
  decides whether a rule blocks. WebFetch gives fragments, never a raw page, so B-27 is closed in part.
  F-41: disableSideloadFlags may block a surface that spawns the CLI with the flags it rejects, so the
  owner opens a new desktop session right after PC-02. The t-1-2-2 acceptance holds: every key of the
  outline has a schema-confirmed shape or is marked (allowManagedModsOnly, F-38), the validator
  rejects a malformed copy, and the re-read is recorded in sources.md.
- **2026-10-09, Phase 3 owner actions read back.** The owner installed the managed file (it equals the
  draft; installed 2026-10-10T04:16Z, S-L18), updated the CLI to 2.1.296 (S-L14) and installed agy 1.3.3 (S-L17); the
  probe repository has its baseline commit (e6ee98a). The desktop engine moved to 2.1.295 (S-L15), so
  ASM-03 holds, and the app to 2.21.1 (S-L16). Not done yet: the Antigravity rules and the probe plugin
  (PC-04). All three harnesses now run versions newer than their references, so D-07 calls for a check
  of the release notes between the references and the installed versions before the claims count.
- **2026-10-09, D-38 and D-39; Claude Code runbook written.** The owner chose to probe the installed
  engines without a release-notes check (D-38) and to run the Claude Code probes first (D-39). The
  planner checked read-only that no HKLM or HKCU policy key exists and that only the npm CLI 2.1.296
  is on PATH (2.1.78 is gone from it), recorded the F-41 observation (the desktop session started ten
  minutes after the install), and wrote `phase-3/runbook-claude-code.md` with inert fixture templates
  in `C:/Users/Chris/harness-probes/fixtures` and an evidence folder. Whether the account receives
  server-managed settings is not known: OB-CC-08 decides it first.
- **2026-10-09, Phase 3 closed without the probes; Phase 4 manifest written.** The owner found the probe
  process unnecessary for the goal and omitted it (D-40): no binding is claimed ENFORCED, SC-2 is
  rewritten, and the human gate covers what the native mechanisms do not prove. The managed file stays
  installed (D-41). The planner wrote `phase-4/manifest.md` (t-2-1-1): five builds with their test ids,
  the files they write, the catalog deletion that waits for the owner's order, the separate pilot
  manifest, the gate checklist and a budget. Baseline dates from the gate: builds and pilot 2026-10-12 to 2026-12-18,
  Phase 5 2026-12-21 to 2027-01-26.
- **2026-10-09, Phase 4 gate t-2-1-2 passed.** The owner approved the manifest (D-42) and the budget (D-43).
  The planner dispatches the t-2-2-1 builder (contract_check and schema_lite, TK-01 to TK-08).
- **2026-10-09, t-2-2-1 accepted after the planner's own check.** schema_lite.py (600 lines) and
  contract_check.py (565) with validate, lint-schemas and payload-schema; eight schemas in
  scripts/harness/schemas/ (H1 to H7 and agent-source); fixtures and 96 unittest tests (TK-01 to TK-08).
  The planner re-ran them: 96 OK, lint-schemas PASS on 8 files, the seven valid samples exit 0 and the
  seven mutated ones exit 1, the strict contract linter and validate_repo.py PASS, and only new untracked
  files appear. No Python 3.8 interpreter exists here, so OI-21 stays a syntax-only check. Questions for
  the t-2-3-1 review: a semantic rule that cannot run is reported as skipped and exits 0; empty arrays
  make vacuous contracts valid (minItems 1 where meaningful); the shared field choices of
  agent-source.schema.json; how check_contracts() runs in Phase 5. No code imports agent_compiler v1, so
  its overwrite breaks no import; the t-2-2-2 builder keeps the output-directory contract of
  claude_code_adapter.py or reports the difference.
- **2026-10-09, t-2-2-2 accepted with one open item.** agent_compiler.py v2 (1615 lines; v1 overwritten,
  D-42), five tables in scripts/harness/tables/, 105 unittest tests (TA-01 to TA-12 and more), compiler
  fixtures. The planner re-ran the tests (OK), the adapter suite (OK, the repository unchanged before and
  after), the strict linter and validate_repo.py (PASS), and the pilot dry run: the nine Al-Tiket agents
  compile for Claude Code (exit 0), and on Antigravity all nine stop at E-TOOL-UNMAPPED, because the
  search class has no verified Antigravity name (OI-08); the owner reads the names in agy (D-44). Queued
  for the t-2-3-1 review: the unattended permission mode proposed for writer roles (acceptEdits)
  contradicts the CTL-09 U binding (dontAsk with Edit allow rules on the manifest paths); the table and
  compile-report schemas live as constants in the compiler instead of files in scripts/harness/schemas/
  (a limit the planner's brief set); no report file is written when a compile fails; the golden fixtures
  keep nested .claude/ and .agents/ folders, which Claude Code can discover (CC-08); model_map.json is now
  unused; the v1 options are retired. The auditor's role (gate_keeper or audit) is a pilot-manifest
  decision. t-2-2-3 (parity) is dispatched (Phase 4 dispatch 4 of 8).
- **2026-10-10, OI-08 read in agy (D-44).** The owner pasted the agy 1.3.3 TUI tool list (S-L19). agy has no
  local search tool: grep and find run through run_command. So search is a declared absence on Antigravity
  (mapping it to run_command would hand shell to read-only roles, CTL-08); edit, web_read and ask_user get
  names; web_write and internal are declared absences; define_subagent and schedule are never granted. The
  compiler's author adds a declared-absence entry (a warning, never a silent drop, SC-5) and re-runs the
  pilot dry run on both harnesses.
- **2026-10-10, OI-08 applied and t-2-2-3 accepted.** The compiler now declares a tool class a harness lacks
  (W-TOOL-ABSENT, never a silent drop); the planner re-ran its 116 tests and the pilot dry run: the nine
  Al-Tiket agents compile on both harnesses (exit 0; 9 W-TOOL-ABSENT, 9 W-COLLAPSE, 9 W-RESIDUAL), 13
  skills sit in both folders, --check exits 0. harness_parity_check.py (1583 lines, P1 to P11, 29 tests)
  passed the planner's re-run: the committed fixture set checks 5 agents with 0 failures, the fixture set
  holds no discoverable folder, and the strict linter over scripts/, mcp_servers/ and tests/ (40 files)
  and validate_repo.py pass. On the pilot output it checks 9 agents and fails P5 nine times, because it
  does not yet read the declared absence of search on Antigravity: an integration gap for the correction
  pass. Also queued: the compiler golden fixtures keep .claude/ and .agents/ at rest (CC-08); Claude Code
  web_write should be declared absent; P11 finds M-CC-019 and M-CC-020 (D-31) missing from the Claude Code
  profile table 6.1; legacy-form sources are accepted by the compiler but refused by the parity check.
  The catalog deletion is ready and waits for the owner's order (P8 fails while the file exists).
  t-2-2-4 (engine_preflight) is dispatched (Phase 4 dispatch 5 of 8).
- **2026-10-10, catalog deleted (D-45).** On the owner's order the planner removed
  `.gemini/compiled_subagents.json` from the working tree (git shows it deleted, not staged). The compiler and
  parity suites still pass (145 tests) and validate_repo.py passes; sources.md section 7 records the retired
  premise.
- **2026-10-10, t-2-2-4 accepted; the four builds are done.** engine_preflight.py (782 lines, 51 tests,
  TE-01 to TE-09; 19 deliberate defects caught) passed the planner's re-run, the strict linter and
  validate_repo.py; a live read-only run with the npm CLI passes every surface (CLI 2.1.296, desktop
  2.1.295, app 2.21.1, agy 1.3.3). OI-13 closes: agy --version works at 1.3.3. The stale native 2.1.78
  binary is still installed at ~/.local/bin/claude.exe (off PATH); removing it is the owner's PC-03
  leftover. Queued for the review: the preflight has no default CLI binary (a plain run exits 1; the
  planner's view: enumerate PATH and the known install locations and report each, which surfaces the
  stale binary), which session JSONL counts as the desktop engine, and the missing
  version-floors.schema.json. The opus review of the four tools (t-2-3-1) is dispatched (dispatch 6 of 8).
- **2026-10-10, t-2-3-1 review: FAIL (0 CRITICAL, 3 HIGH, 9 MEDIUM, 9 LOW).** The opus reviewer reproduced
  each claim. HIGH: P5 ignores the declared absence (Q1); unattended writer roles get acceptEdits against
  the CTL-09 U binding (Q5); empty arrays make vacuous contracts valid, an H7 PASS over zero criteria
  included (Q10). MEDIUM: a skipped X1 with a manifest hash exits 0 (Q9); the preflight examines no binary
  by default and takes any newest session file as the desktop (Q11, Q12); P10 accepts any cell (Q13b); the
  compile report drops entries outside the run (R-01); skill registration overwrites without provenance
  (R-02); an empty native tool list can be emitted (R-03); P11 never recomputes engine_floor (R-04); a
  gate keeper may be a background agent (R-05). Q7 is acceptable. Correction pass 1 goes to each file's
  builder: contracts and preflight first, then the compiler, then the parity check (it reads the
  compiler's report). Deferred to Phase 5 (documents outside the Phase 4 file list): the two D-31 rows of
  the Claude Code profile table 6.1 (Q4) and the old 6.3 and TE-09 text of the toolchain (R-08).
- **2026-10-10, correction pass 1 accepted for the contracts, the preflight and the compiler.** Each was re-run by
  the planner. Contracts: 101 tests, vacuous contracts and a missing --manifest now fail, ':' path parts are
  refused, tools needs at least one item. Preflight: 78 tests; with no flags it reports one row per Claude
  Code binary (the stale ~/.local/bin/claude.exe 2.1.78 is below-documented-range, the npm 2.1.296 ok), the
  desktop row reads only claude-desktop lines, version-floors.json is validated by its new schema.
  Compiler: 139 tests; dontAsk for every unattended role with a --settings {manifest_rules} placeholder;
  all-or-nothing runs with a merged report; skill files recorded by sha256 and foreign folders refused;
  E-TOOLS-EMPTY; no background gate keeper; no discoverable fixture folders; six table and report schemas
  as files (lint-schemas: 15 files); legacy sources refused outside --migrate. The pilot still compiles the
  nine agents on both harnesses with --check clean. The parity suite now fails 12 of 29 against the new
  compiler formats, as expected: its correction pass follows.
- **2026-10-10, tools closed; pilot gate passed; pilot steps 1 to 3 done.** The parity check's correction
  pass was accepted after a planner re-run (32 tests; a tool declared absent passes P5; the pilot reads
  9 agents and 0 failures), which closed t-2-3-2: 670 tests green, lint-schemas 15 files, validate_repo
  PASS. The catalog was deleted on the owner's order (D-45). The planner wrote
  `phase-4/pilot-manifest.md` (t-2-4-1) and the owner approved it at gate t-2-4-2 (D-46). Pilot steps 1
  to 3 (t-2-4-3), re-run read-only by the planner: a restore-tested backup of the 196 ecosystem files;
  nine canonical sources in `agents-src/`; the nine agents registered on both harnesses with their 13
  skills (exit 0, --check clean, the 27 expected warnings); no pre-existing file changed, and the 286
  new files all sit in the manifest's paths. Parity on that root passes with --allow-skip; with the
  profiles only the two known P11 rows fail (Phase 5). The preflight passes on all four engines. Next:
  the owner's steps 4 and 5. Planner calls since the Phase 4 start: 71; dispatches: 5.
- **2026-10-12, pilot verified; the agentic system deployed to the product repository.** The owner ran
  the split configuration only: the agy session wrote the first S1-01 plan, and a Claude Code session
  rooted in the ecosystem ran three produce-audit cycles, the owner's gate (approved on 2026-10-11) and
  the folds. The agents were found by name and no permission was denied; none of the 196 earlier
  ecosystem files changed. Outside the pilot's files, that session wrote the hub's auto memory, which a
  session rooted in a hub folder shares, and loaded the hub's CLAUDE.md. At the owner's request the
  planner wrote `phase-4/deploy-manifest.md`; at its gate the owner chose `agentic/` and the planner's
  policy install (D-47). Done: 200 files in `agentic/`, 501 path rebases with no stale path left, the nine
  agents and 13 skills registered on both harnesses (exit 0, --check clean, parity pass), the policy
  with an empty U11 diff, AGENTS.md and CLAUDE.md; no tracked file changed and nothing was committed.
  The six rows stay deferred with the new evidence (`agentic/CONFORMANCE.md`, `agentic/HANDOFF.md`
  section 12). Report: `phase-4/deploy-report.md`. Planner calls since the Phase 4 start: 109;
  dispatches: 5.
