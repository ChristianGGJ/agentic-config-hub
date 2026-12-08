# Harness-Native Standard - Design Toolchain

## 0. Metadata

- Plan: harness-native-standards, Phase 2 (standard design), wave W2. Writer: drafter P2-W2-C
  (this is the only file the drafter writes). Status: revised after the W2 checkpoint, D-22 to
  D-29; draft for the W4 audit.
- References: Claude Code 2.1.292 (D-18); Antigravity app 2.19.1 and agy 1.2.14 (D-13: the app,
  agy headless and the agy TUI). Local surfaces at the Phase 2 start: desktop engine 2.1.288,
  CLI 2.1.278, agy not installed (F-30, F-19).
- Inputs: `design-core.md` as revised (controls CTL-01 to CTL-23, session types, action classes,
  the contract envelope of section 6, the canonical agent fields of section 7); `../sources.md`
  (claims 9.1, 9.2 and 9.5, findings of section 6); `../plan-proposal.md` section 6 (D-07, D-08,
  D-10, D-15, D-18 to D-29); `observation-plan.md` and `plan/`, for the ids cited from them (PC-03,
  OB-CC-09, ASM-03, t-1-3-6, t-2-2-5, t-3-2-2); the repository files `scripts/agent_compiler.py`,
  `scripts/validate_repo.py`, `scripts/script_contract_linter.py`, `agents/CLAUDE.md`,
  `.github/workflows/quality-gate.yml` and the Development Environment section of the repository
  `CLAUDE.md` (script contract C1 to C8).
- Scope (D-15): design only. Every code-like block below is pseudocode or a file outline; no
  runnable file is created in Phase 2. Phases 3 to 5 build what this file specifies (section 8).
- Reading rule: a harness fact is cited by claim id (CC-nn, AG-nn, F-nn). A mechanism the register
  does not hold is an open item (section 9), never a design element. CC-71 to CC-82 and AG-61 to
  AG-72 are registered in `sources.md` section 9.5; CC-82 carries the managed keys, among them
  `requiredMinimumVersion`.
- Vocabulary: the human gate is a person answering a HUMAN GATE or a red-line prompt (D-21). A gate
  step runs in Manual mode on the desktop or the default mode in the terminal, so that every prompt
  reaches the person; `--restricted` alone does not qualify (CC-56, CC-64). Residual risk is a gap
  that the human gate covers (D-27). The home of the standard after Phase 5 is
  `standards/harness-native-standard/` (D-29); nothing is written under `standards/` before then, so
  the tool data (the tables, the schemas, the templates and `version-floors.json`) lives in
  `scripts/harness/`, next to the tools. Appendix A, kept as written, still says `<standard-home>`
  for the home.

Decisions that this revision applies (they override anything older in the first draft):

| decision | effect on this file |
|---|---|
| D-22 | one managed file without `allowManagedPermissionRulesOnly` (7.1); a WSL2 file only if Claude Code runs there (7.2) |
| D-23 | the human gate is the main control and no operational restriction is added (sections 4 and 7) |
| D-24 | no unattended agy on native Windows for now (2.2, 7.3) |
| D-25 | DQ-06 decided: Candidate A (1.4) |
| D-26 | every session runs on the dev machine and the sandbox is optional; an unattended run is `claude -p` bounded by `--max-turns` and `--max-budget-usd`, and a call that would prompt is denied (2.2, 4, 7) |
| D-27 | no repository hooks and no plugin mods: section 4 states it and the first-draft designs move to Appendix A |
| D-28 | Phase 3 observes only native mechanisms (sections 4 and 8) |
| D-29 | promotion to `standards/harness-native-standard/` in Phase 5 (section 8); nothing is written there before, so the tool data lives in `scripts/harness/` (2.1, 5.1, 6.1, 7) |

## 1. Canonical agent source (DQ-06, decided by D-25)

One source per agent compiles to `.claude/agents/<name>.md` and `.agents/agents/<name>.md` (D-10).
The fields are fixed by design-core section 7 (plus `domain`, section 9); the format was open question DQ-06 and D-25 decided it (1.4).

### 1.1 Facts that bear on the choice

| id | fact | favours |
|---|---|---|
| FS-1 | Both harnesses register an agent as a Markdown file with YAML frontmatter (CC-11, AG-09, AG-10, F-09), so both outputs are Markdown plus frontmatter whichever source format wins | neither |
| FS-2 | The Python standard library has no YAML parser (script contract C1). The only frontmatter reader in the repository, `AgentSpecParser` in `agent_compiler.py`, reads flat `key: value` lines and inline `[a, b]` lists; a nested value (limits, extras) is kept as a raw string | B, unless A defines a strict grammar |
| FS-3 | H2 (Agent Spec Package) carries "the agent in canonical source form" (design-core section 6). A JSON source embeds in the H2 payload as an object the schema validates; a Markdown source embeds as a string that must be parsed before it can be validated | B |
| FS-4 | The five `agents/cs-*.md` files, `agents/CLAUDE.md` (required frontmatter: name, description, skills, domain, model, tools) and the gate `validate_repo.py::check_agents` (loop_auditor over `agents/cs-*.md`, minimum 90) all assume one Markdown file per agent. `loop_auditor.py` reads the whole file text and parses no frontmatter | A |
| FS-5 | `AgentSpecParser` keeps a JSON-valued line such as `limits: {"max_turns": 30}` as a string without failing, so existing consumers survive new keys in a source file | A |
| FS-6 | The documented frontmatter fields of both harnesses (CC-11, AG-10) do not include the canonical-only fields `role`, `session_types` and `domain`; whether an unknown key is ignored is not stated. The compiled files therefore carry documented fields only | neither |
| FS-7 | Root-level `agents/` is not discovered by Claude Code (CC-07) and Antigravity reads `.agents/agents/` (AG-09), so the source folder is never registered by accident | neither |
| FS-8 | The standard installs no hook (D-27), so nothing in an agent file may rely on one. `allowManagedHooksOnly` blocks every settings hook that is not managed (CC-05, CC-81), but whether it stops a hook declared in agent or skill frontmatter, or a mod, is an open approver route (O-05 of the Claude Code profile), pending the owner's decision at the Phase 2 closure gate; probe OB-CC-14 observes it | neither |
| FS-9 | YAML 1.1 reads bare `off`, `on`, `yes`, `no` and `null` as booleans or null, and Antigravity's `commandExecutionPolicy` takes the value `off` (AG-10). Every emitted string must be quoted | neither |

### 1.2 Candidate A (adopted, D-25): Markdown with YAML frontmatter, shared by both harnesses

The source is one `agents/<name>.md`: frontmatter holds the typed fields, the body is the system
prompt shared by both harnesses. Because the toolchain has no YAML parser, A is only viable with a
strict reading rule, the **frontmatter-JSON subset**:

- Each frontmatter line is `key: value`. The value is one JSON value (object, array, string, number,
  true, false, null), and a string is always a double-quoted JSON string. A bare scalar is accepted
  only for `true`, `false`, `null` and decimal integers written without a leading zero, because only
  those mean the same value to a YAML 1.1 reader.
- Anything else is a parse error, never a guess: block lists (`- item`), block scalars (`|`, `>`),
  anchors, aliases, tags, multi-line values, duplicate keys, tab indentation, and every other bare
  scalar (`y`, `n`, `yes`, `on`, `True`, `NULL`, `~`, a date, an octal, a plain word), which a YAML 1.1
  reader would read as a boolean, null, date or number and not as the string that was meant; a string
  is written quoted.
- A JSON value means the same to a full YAML reader as to the toolchain, because JSON is valid YAML.
  The parsed object is validated by `agent-source.schema.json` (section 5).
- A legacy reader keeps today's bare-word scalars and flow lists (`name: cs-x`, `tools: [Read, Write]`)
  working during the migration, with a warning, and `--migrate` rewrites a legacy file to the subset.

Source example (fields of design-core section 7, plus `domain`):

```
---
name: "cs-example-auditor"
description: "Audits one artifact against its criteria. Spawn when a verdict is needed."
role: "audit"
session_types: ["supervised", "unattended"]
tools: ["read", "search", "web_read"]
model_tier: "deep"
limits: {"max_turns": 40, "budget": {"usd": 5}}
skills: ["skills/agent-designer"]
isolation: "none"
domain: "engineering"
extras: {"claude": {"effort": "high"}, "antigravity": {}}
---
# cs-example-auditor
...system prompt...
```

Pros: continuity with every gate and convention in FS-4; additive migration (new keys, same file);
one file to review and diff. Cons: a hand-written reader whose correctness must be proven by tests
(FS-2); authors must quote every string value.

### 1.3 Candidate B (not adopted): a JSON source compiled to Markdown for both harnesses

The source is two files per agent: `<name>.agent.json` (the typed spec, validated by
`agent-source.schema.json`) and `<name>.prompt.md` (the body). A YAML source is not a candidate
here: it has no stdlib parser (FS-2).

Pros: the stdlib parses JSON exactly; one validator checks the source, the H2 payload (FS-3) and the
contracts; no custom grammar. Cons: two files per agent; the audit target of `loop_auditor.py` moves
to the prompt file or to the compiled output, so `validate_repo.py::check_agents` and
`agents/CLAUDE.md` change in the same commit (FS-4); every consumer of `agents/*.md` frontmatter must
be reworked (FS-5); the five existing agents and every ecosystem agent migrate; no comments in the spec.

### 1.4 Decision (D-25)

**Candidate A, with the frontmatter-JSON subset and a typed parse.** The reasons behind the
recommendation stand:

1. It keeps the unit the gates already audit (FS-4) and migrates by adding keys (FS-5), instead of
   changing the file format of every agent and every consumer.
2. FS-2 is met by a small grammar that rejects what it cannot read exactly, so a defect is a loud
   error and not a silent misparse. The cost is bounded and testable (a fuzz suite in 2.7).
3. FS-3 is met without a JSON source: H2 embeds the parsed object plus the body path and its
   SHA-256, validated by the same schema.
4. B's extra cost (two files, a relocated audit target, a migration of every consumer) buys only
   what the typed parse already gives.

Revisit trigger (checked at the Phase 4 pilot exit; it reopens the decision only if it fires): the
pilot needs a frontmatter value the grammar cannot express (a multi-line string), or the fuzz suite
finds a construct that the reader accepts with a different meaning than a full YAML reader gives.

## 2. Compiler

### 2.1 Position, inputs and outputs

`scripts/agent_compiler.py` is rewritten in place as version 2 (same path, same `--agent` and `--all`
options). Today's Claude Code target is kept in spirit and today's Antigravity target, a JSON catalog,
is retired (2.4).

- Inputs: the canonical sources, declared by the caller with `--sources DIR` (repeatable, no default:
  the five hand-written `cs-*.md` files in `.claude/agents/` stay outside until an owner decision
  migrates them); the tables of `scripts/harness/tables/` (`tool-names.json`, `tier-map.json`,
  `role-rules.json`, `extras-allowed.json`, `launch-profiles.json`); the schemas of section 5.
- Outputs per agent: `.claude/agents/<name>.md` and `.agents/agents/<name>.md`. Shared output:
  `scripts/harness/compile-report.json`, the field accounting that the parity check reads. The report also records
  the launch line of each unattended Claude Code run (2.2) and the limits that no native mechanism
  carries. No policy table exists for hooks to read, because the standard installs none (D-27).
- Output rules: deterministic (sorted keys, fixed frontmatter order), LF line endings, ASCII, no
  injected prose. The text a harness sees comes from the source body, so parity is checkable by diff.
  The first body line is a provenance comment (`generated by agent_compiler.py 2 from <path>
  sha256:<hash>; do not edit`); it sits in the body, not in the frontmatter, because no register claim
  says how a harness reads a comment inside frontmatter.
- All-or-nothing per agent: either both files plus the report entry are written, or none (an error in
  one target leaves no half pair).
- Frontmatter values are emitted as JSON values, so every string is quoted (FS-9) and the result is
  valid YAML (JSON is YAML).

### 2.2 Field-by-field mapping (design-core section 7)

| canonical field | `.claude/agents/<name>.md` | `.agents/agents/<name>.md` | compile report | rule |
|---|---|---|---|---|
| `name` | `name` | `name` | name | lowercase letters, digits and hyphen; equals the source file stem; a collision between sources is E-NAME-COLLISION |
| `description` | `description` | `description` | - | one non-empty line, identical in both files |
| body | body after the frontmatter | the same body | body sha256 | identical in both files except declared harness sections (2.3) |
| `role` | none in the file: a role limits `tools` (CTL-08), and the permission mode of a session is a launch property, not an agent field (the `session_types` row) | `commandExecutionPolicy` from `role-rules.json` (discovery, audit, gate keeper: `off`; implementation, orchestrator: `sandbox`) | role | CTL-08: a discovery or audit role may not list edit, write, shell, agent_spawn, web_write or an MCP tool that `tool-names.json` does not mark read-only (E-ROLE-TOOLS) |
| `session_types` | none (a session property, not a file field; the permission mode is chosen at launch) | none | a launch line per type, from `launch-profiles.json` | a gate step runs in Manual mode on the desktop or the default mode in the terminal, so every prompt reaches the person (D-21; `--restricted` alone does not qualify, CC-56, CC-64); unattended on Claude Code is the one launch line `claude -p` with an explicit `--permission-mode`, `--permission-prompts none` (CC-47), `--max-turns` and `--max-budget-usd` (CC-45, D-26), and the two caps bind only when the line carries them (INSTRUCTED); unattended on Antigravity is `not-offered` (D-24); a gate keeper never lists unattended (E-ROLE-SESSION) |
| `tools` | `tools` allowlist of native names; `disallowedTools` for the CTL-08 roles (edit, write, shell, agent spawning, web write and every MCP tool not declared read-only); `Agent(type)` entries from spawn targets (MP1) | `tools` of native names from the verified part of the table only | abstract tools | an unmapped or unverified name is E-TOOL-UNMAPPED and is never guessed: a bad Antigravity name may hang the child (AG-11); `tool-names.json` marks the MCP tools declared read-only |
| `model_tier` | `model`: alias haiku, sonnet, opus or inherit (CC-23) | `model`: tier flash, pro or inherit (AG-12) | model_tier | `tier-map.json`; no model id enters the repository; two canonical tiers on one native value is a declared collapse (W-COLLAPSE) |
| `limits.max_turns` | `maxTurns` (CC-13); the unattended launch line adds `--max-turns` (CC-45) | none (AG-13) | max_turns | the launch-line cap binds only when whoever starts the run uses the line (INSTRUCTED); Antigravity: recorded, covered by the human gate (W-RESIDUAL) |
| `limits.budget` | none in the file; the unattended launch line adds `--max-budget-usd` for a `usd` ceiling (CC-45, print mode only) | none in the file; an agy headless line adds `--print-timeout` for a `seconds` ceiling (AG-41), not used on native Windows until D-24 lifts; no cost cap (AG-46) | usd, seconds | the launch-line ceiling binds only when the line is used (INSTRUCTED); a ceiling that no native mechanism measures (seconds on Claude Code, usd on Antigravity) is recorded and flagged W-RESIDUAL |
| `skills` | `skills` (skill names) | `skills` (skill names) | - | each skill that a declared agent lists must exist in both discovery folders (parity P7; registration is Phase 4 work, OI-16; value format OI-14); the source writes `skills/<name>`, the output writes `<name>` |
| `isolation` | `isolation: worktree` (CC-11; the CC-43 caveat: a worktree subagent starts from the remote default branch) | not a file field: the parent picks the workspace mode `branch` when it spawns (AG-15) | isolation | Antigravity: recorded, covered by the human gate (W-RESIDUAL); a writer role with `none` that may run unattended is E-ISOLATION |
| `domain` | none | none | domain | repository metadata required by `agents/CLAUDE.md`, absent from design-core section 7 (OI-31) |
| `extras.claude` | passed through when listed in `extras-allowed.json` | - | extras | otherwise E-EXTRA-UNDOCUMENTED; `hooks` is E-HOOKS-UNDER-LOCK |
| `extras.antigravity` | - | passed through when listed | extras | `commandExecutionPolicy` only equal to or stricter than the role value; `auto` and `eager` raise W-EAGER |

Tool classes follow design-core section 7: read, search, edit, write, shell, web_read, web_write,
agent_spawn, ask_user, internal and `mcp:<server>:<tool>`. Each table entry carries its evidence (a
claim id, a Phase 3 probe id, or the R4.c session surface) and the compiler refuses an entry with no
evidence on the Antigravity side (OI-08).

### 2.3 Harness-only fields and declared losses

- `extras` is the only door for a harness-only field. A field is passed through only if
  `extras-allowed.json` lists it for that harness with its evidence (CC-11, AG-10); anything else
  stops the compile (E-EXTRA-UNDOCUMENTED). The compiler never invents a field and never drops one.
- Harness sections in a body: a body may contain `<!-- only:claude -->` ... `<!-- /only -->` and
  `<!-- only:antigravity -->` ... `<!-- /only -->` blocks. They are the only text that differs between
  the two bodies, and the report lists each block by line count.
- Every canonical field gets exactly one disposition per harness in `compile-report.json`: `mapped`
  (a native field), `launch-line` (carried by the launch line of an unattended run), `harness-only`
  (declared in extras), `collapsed` (two canonical values on one native value), `recorded` (no native
  carrier: kept in the report for the person, and the human gate covers it, D-27) or `not-offered` (a
  session type the harness does not offer, D-24). A field with no disposition is a compile error, and
  the parity check (rule P4) re-derives the same accounting independently.

Report outline (a file outline, not a file):

```
{"schema": "compile-report/1", "compiler": "agent_compiler.py/2",
 "agents": [{"name": "cs-example-auditor", "source_sha256": "<hash>",
   "fields": {
     "limits.max_turns": {"claude-code": "mapped:maxTurns", "antigravity": "recorded:human-gate"},
     "isolation":        {"claude-code": "mapped:isolation", "antigravity": "recorded:human-gate"},
     "model_tier":       {"claude-code": "mapped:model", "antigravity": "collapsed:flash"},
     "session_types.unattended": {"claude-code": "launch-line", "antigravity": "not-offered:D-24"}},
   "launch": {"claude-code": {"unattended": "claude -p --agent cs-example-auditor --permission-mode <per table>
                              --permission-prompts none --max-turns 40 --max-budget-usd 5 --output-format json"}}}]}
```

### 2.4 Retiring the Antigravity JSON catalog

The catalog `.gemini/compiled_subagents.json` (121.5 KB per the Phase 2 handoff, present in the working tree and not ignored by .gitignore) was built from the unverified
premise H-AG-01 and governs nothing (F-05); Antigravity registers agents as files (AG-09, F-09).

1. Code: the `compile_for_antigravity` JSON payload, the `--output-antigravity-json` option, the
   name-based orchestrator heuristic (`SUBAGENT_ORCHESTRATOR_ROLES`, replaced by `role`), the
   `WRITE_TOOLS_KEYWORDS` guess (replaced by tool classes), the unverified Gemini model map and the
   injected "Google Antigravity Runtime Policies" block (it asserts `thinking_level`,
   `thought_signature` and a `send_message` return channel; `send_message` is named on no page the
   register read, AG-21) are removed.
2. Interface: `--target antigravity` now means the `.agents/agents/` target. `--output-antigravity-json`
   stays for one release and fails with E-RETIRED-FLAG and a pointer to this section, so no script
   keeps working silently against a dead artifact.
3. Artifact: `.gemini/compiled_subagents.json` is deleted in the same change that ships the parity
   check (rule P8 fails while it exists). The deletion is a git operation and needs the owner's
   explicit order; the design only fixes that gate and artifact move together (repository CLAUDE.md,
   "a gate only covers what it looks at").
4. Records: the retirement goes to `sources.md` section 7 (a superseded premise) and to
   `CHANGELOG.md`. The Phase 2 delivery documents that describe the catalog stay as historical
   records and are not edited.
5. Consumers: `claude_code_adapter.py` and `team_dispatcher.py` read `.claude/agents/` (path
   unchanged); the BSP engine stays outside the standard (D-08). `model_map.json` loses its
   `claude` model ids because the output uses aliases; the file is removed or reduced when the
   owner approves the change.

### 2.5 Error and warning catalog

| code | cause | effect |
|---|---|---|
| E-SRC-PARSE | a frontmatter construct outside the subset grammar | no output for that agent |
| E-SRC-SCHEMA | the parsed source fails `agent-source.schema.json` (path and message reported) | no output |
| E-ENCODING | non-ASCII in a source (the repository is English and ASCII) | no output |
| E-NAME-COLLISION | two sources with one `name` | no output for both |
| E-ROLE-TOOLS | a discovery or audit role lists edit, write, shell, agent_spawn, web_write or an MCP tool that `tool-names.json` does not mark read-only (CTL-08) | no output |
| E-ROLE-SESSION | a session type that `role-rules.json` forbids for the role | no output |
| E-ISOLATION | a writer role with `isolation: none` that may run unattended (CTL-16) | no output |
| E-LIMITS-MISSING | a declared source with no `max_turns`, or one that lists unattended and has no `budget.usd` (D-26) | no output |
| E-TOOL-UNMAPPED | a tool class with no verified native name on a target harness | no output for that target, so none for the pair |
| E-TIER-UNMAPPED | a model tier absent from `tier-map.json` | no output |
| E-EXTRA-UNDOCUMENTED | an extras field not in `extras-allowed.json` | no output |
| E-HOOKS-UNDER-LOCK | `extras` declares hooks; the standard installs none (D-27), and whether `allowManagedHooksOnly` would stop a hook declared in agent frontmatter is an open route (O-05 of the Claude Code profile) | no output |
| E-SKILL-MISSING | a referenced skill folder does not exist | no output |
| E-OUTPUT-FOREIGN | an output path of a declared source exists without the provenance comment (a hand-written agent) | refuses to overwrite |
| E-TABLE-INVALID | a table or schema fails its own schema | run aborts |
| E-RETIRED-FLAG | `--output-antigravity-json` used | run aborts |
| W-COLLAPSE | two canonical tiers map to one native value | reported, in the report |
| W-RESIDUAL | a field has no native carrier on a harness; the report records it and names the human gate (D-27) | reported, in the report |
| W-HARNESS-ONLY | an extras field exists for one harness | reported, in the report |
| W-LEGACY-LIST | a bare-word scalar or flow list read in legacy mode | reported |
| W-EAGER | `commandExecutionPolicy` set to auto or eager | reported |

Exit status: 0 clean (warnings allowed), 1 on any error; `--strict-warnings` exits 1 on warnings.
`--check` writes nothing and exits 1 on drift between the repository and a fresh compile.

### 2.6 Script-contract compliance (C1 to C8)

- C1: stdlib only (argparse, json, hashlib, os, pathlib, re, sys); the validator is
  `scripts/schema_lite.py`, a sibling module in the same folder that the linter finds as local.
- C2 and C3: argparse with `--help` and `--json` (options: `--agent`, `--all`, `--sources`,
  `--target {claude,antigravity,all}`, `--check`, `--dry-run`, `--report`, `--migrate`,
  `--strict-warnings`, `--json`). No exemption is needed.
- C4: every console message is ASCII; JSON is written with `ensure_ascii`; emitted files are ASCII
  (E-ENCODING enforces the source side).
- C5: no network and no model call. The data that went stale in v1 (model ids, finding F11) is gone.
- C6: Python 3.8 syntax. C6 checks syntax only; library calls newer than 3.8 are caught by running the
  compiler tests on a 3.8 interpreter (OI-21).
- C7 and C8: English text only; the Spanish console strings of v1 are replaced.
- Writes use `newline="\n"`; `--check` compares after normalizing CRLF to LF, so a Windows checkout
  does not read as drift.

### 2.7 Compiler tests (`tests/test_agent_compiler_v2.py`, unittest)

- TA-01 golden files: one fixture source per role compiles to the exact expected pair and report
  entry (`tests/fixtures/compiler/`).
- TA-02 determinism: two runs are byte-identical; `--check` is clean after a compile and reports drift
  after a one-byte edit of each artifact.
- TA-03 each E-code has a failing fixture and an assertion on the code and the field path.
- TA-04 W-COLLAPSE, W-RESIDUAL and W-HARNESS-ONLY appear in the report where expected.
- TA-05 a CRLF source compiles to an LF output; a non-ASCII source is E-ENCODING.
- TA-06 a legacy file compiles with W-LEGACY-LIST; `--migrate` prints the canonical form.
- TA-07 all-or-nothing: an error in one target leaves no output for that agent.
- TA-08 every emitted frontmatter value parses as one JSON value (so it is valid YAML, FS-9), and
  `"off"` is emitted quoted.
- TA-09 reader fuzz (FS-2): block lists, block scalars, anchors, tags, duplicate keys, tab indent,
  multi-line values and every bare scalar other than `true`, `false`, `null` and a decimal integer
  (`y`, `n`, `yes`, `on`, `True`, `NULL`, `~`, a date, an octal, a plain word) are each rejected, and
  none is partially read.
- TA-10 the retired flag fails with E-RETIRED-FLAG.
- TA-11 launch lines: an unattended Claude Code agent gets the one line (`claude -p` with an explicit
  `--permission-mode`, `--permission-prompts none`, its `max_turns` and its `budget.usd`), an
  unattended Antigravity entry is `not-offered:D-24`, and a declared source with `unattended` and no
  `budget.usd` is E-LIMITS-MISSING.
- TA-12 declared sources only: the five hand-written `cs-*.md` files in `.claude/agents/` are neither
  read nor overwritten when the compiler runs on a declared folder.

## 3. Parity check

### 3.1 Position and where it runs

- `scripts/harness_parity_check.py` (new; argparse, `--json`, exit 0 or 1) is an **independent**
  tool. It does not import the compiler's mapping code: a check that reuses the code it checks passes
  that code's bugs. It re-derives its expectations from the sources and the tables with its own
  minimal reader, and as a second line it runs `agent_compiler.py --check` and fails on any drift.
- It runs inside the repository gate. `scripts/validate_repo.py` gains two functions, each a
  subprocess call like the other tools: `check_harness_parity()` (key `harness_parity` in the JSON
  report) and `check_contracts()` (key `contracts`: `contract_check.py lint-schemas` plus the sample
  contracts of `tests/fixtures/contracts/`). Both are folded into `overall_passed`.
- The parity check applies only to declared canonical sources: `check_harness_parity()` passes the
  source folders that the standard declares (the committed fixture set `tests/fixtures/harness/`, which
  the Phase 4 build commits with the check, plus the pilot's folder once it is registered), and the five
  hand-written `cs-*.md` files in `.claude/agents/` stay outside until an owner decision migrates them.
  The check does not pass vacuously: it fails when it examined no agent (`agents_checked` is 0), and CI
  runs it on the committed fixture set, so the green of the gate examines something.
- The new scripts sit flat in `scripts/`, which the gate already compiles (`check_python_syntax`
  globs `scripts/*.py`) and lints (`check_script_contract` targets `scripts/`), so neither list needs
  extending. The new test modules (`test_agent_compiler_v2.py`, `test_harness_parity.py`,
  `test_contract_check.py`, `test_schema_lite.py`, `test_engine_preflight.py`) sit in `tests/`, where
  gate 4 (`python -m unittest discover -s tests`) finds them. The CI job
  `.github/workflows/quality-gate.yml` runs `python scripts/validate_repo.py`; whether it also runs
  gate 4 was not read (OI-33).

### 3.2 Inputs

The declared canonical sources; the tables, schemas and `compile-report.json` of section 2, all in
`scripts/harness/`; the output files of those sources and the skill folders that their agents declare;
the managed-settings and Antigravity templates of section 7; `version-floors.json` and the
minimum-version table of each profile; the retired-artifact list (`.gemini/compiled_subagents.json`).

### 3.3 Rules and the failures they report

| id | rule | failure reported |
|---|---|---|
| P1 | Completeness: every declared source has both outputs; every output file that carries the provenance comment has a declared source; agent files without the comment (the hand-written ones) are outside the check | which side is missing, or the orphan file |
| P2 | Freshness: each output equals a fresh compile byte for byte after CRLF normalization (hand edits and stale outputs both fail) | file and first differing line |
| P3 | Shared fields: `name`, `description` and the body outside declared harness sections are equal in both outputs | field and both values |
| P4 | Field accounting (CTL-20): for every source field the report holds exactly one disposition per harness, and the check recomputes the dispositions from the tables and the two outputs and requires equality; a field present in the source and absent from both the output and the report is dropped silently | agent, field, harness, expected and actual disposition |
| P5 | Tool equivalence: each output's native tool names map back through `tool-names.json` to the same class set as the source `tools`, on each harness; an unknown native name fails | agent, harness, extra or missing class |
| P6 | Report coherence: the report entry equals the source for role, tools, limits and isolation; the unattended launch line is the one line of 2.2 and carries `limits.max_turns` and `budget.usd`; `maxTurns` in the Claude Code file equals `limits.max_turns` | agent, field, both values |
| P7 | Skill presence: every skill that a declared agent lists exists as `.claude/skills/<name>/SKILL.md` and `.agents/skills/<name>/SKILL.md` (CC-08, AG-38); other skills are not checked | agent, skill, missing folder |
| P8 | Retired artifacts absent: `.gemini/compiled_subagents.json` does not exist | the path |
| P9 | Role invariants re-checked on the outputs: a discovery or audit agent's native tool lists hold no edit, write, shell, agent_spawn or web_write name and no MCP tool that `tool-names.json` does not mark read-only (CTL-08), and a gate keeper's command policy equals `role-rules.json` | agent, harness, offending name |
| P10 | Template coherence: the managed-settings template sets `allowManagedHooksOnly` to true, carries `permissions.disableBypassPermissionsMode`, and carries neither `allowManagedPermissionRulesOnly` (D-22) nor any hook entry (D-27); when it carries `requiredMinimumVersion` the value equals the Claude Code floor of `version-floors.json`, and the key may be absent, because it enters the file only once every surface is at the floor (6.1); every red-line control (CTL-01 to CTL-05) has a native binding in the templates or an explicit UNAVAILABLE entry; the Antigravity templates hold permission rules and settings and no hooks file | template, key or control |
| P11 | Floors: the minimum-version table in each profile equals `version-floors.json` (6.1) | mechanism, both versions |

Output: ASCII text, or with `--json` an object `{"passed": bool, "agents_checked": n, "failures":
[{"rule", "agent", "harness", "field", "expected", "actual"}], "warnings": []}`. Exit 0 when there is
no failure and `agents_checked` is above 0, 1 otherwise: a run that examined no agent fails with "no
declared source examined", because a pass that looked at nothing is not a pass.

### 3.4 Tests (`tests/test_harness_parity.py`)

A gate must be able to pass and to fail, so every rule has a failing fixture and the pristine
fixture passes (positive control).

- TP-01 pristine fixture: pass.
- TP-02 P1: an orphan output, and a source with one output missing.
- TP-03 P2: one byte changed in the Claude Code file; one in the Antigravity file; a stale report.
- TP-04 P3: description differs between the two files.
- TP-05 P4 (the CTL-20 acceptance test): `maxTurns` deleted from the Claude Code file (also caught by
  P2), then the report line deleted for a recorded field: both fail.
- TP-06 P5: a tool added by hand to the Antigravity file.
- TP-07 P6, P7, P8: a report mismatch, a missing skill folder, the catalog file present.
- TP-08 P9: a discovery agent given `Edit` in the output.
- TP-09 P10, P11: a template that adds a hook entry or `allowManagedPermissionRulesOnly`; a
  `requiredMinimumVersion` that differs from the floor; a profile floor edited.
- TP-10 scope: a hand-written agent file without the provenance comment does not fail P1 or P7, and a
  template without `requiredMinimumVersion` passes P10.
- TP-11 no vacuous pass: an empty declared set, and a declared folder with no agent, each exit 1 with
  `agents_checked` 0; the committed fixture set under `tests/fixtures/harness/` passes with
  `agents_checked` above 0, and that is the run CI makes.

## 4. No repository hooks (D-27)

The standard installs no repository hooks and no plugin mods (D-27). D-27 bans hooks and mods, not the
CLIs that a person runs: the compiler, the parity check, the contract check and the engine preflight
(sections 2, 3, 5 and 6) are such CLIs. The ten scripts of the first draft (ctl02 to ctl19, with
their shared modules) are not adopted; their designs are kept unchanged in Appendix A in case Phase 3
observes a gap that the human gate cannot cover. A control uses a native mechanism where one exists.
Where none exists the gap is residual risk covered by the human gate (D-23, D-27): a person answers
every HUMAN GATE and every red-line prompt (D-21), and no further operational restriction is added.
Phase 3 observes only the native mechanisms (D-28), and a clause with no native mechanism is never
claimed as enforced.

`allowManagedHooksOnly` stays in the managed file (D-22). With no managed hook it blocks every settings
hook, which also closes the project hooks that run in print mode without a trust dialog (F-15, CC-47)
and the settings-hook route of a PermissionRequest machine approver (F-22, CC-81). A hook declared in
agent or skill frontmatter and a mod (written in a session, or loaded with `--plugin-dir`) are open
approver routes (O-05 of the Claude Code profile), pending the owner's decision at the Phase 2 closure
gate; probe OB-CC-14 observes them.

Native mechanisms that replace the first-draft hooks (design-core section 3 holds the full catalog;
the controls that this file builds no tool for are carried by native mechanisms or by the existing
repository gates, or are INSTRUCTED):

| first-draft script | control | native replacement | residual risk covered by the human gate |
|---|---|---|---|
| ctl02_irreversible_gate.py | CTL-02 | ask rules and prompts that hold in every mode (CC-27, CC-56); a gate step in Manual mode on the desktop or the default mode in the terminal, so that every prompt reaches the person (D-21; `--restricted` alone does not qualify, CC-56, CC-64); an unattended `claude -p` with `--permission-prompts none` denies a call that would prompt (CC-47, D-26); on Antigravity ask rules, request-review and the headless soft denial (AG-26, AG-28, AG-42) | Bash rules match command text only: `git -C . push`, `sh -c` and a full program path escape them (F-24, CC-53) |
| ctl03_tool_allowlist.py | CTL-03, CTL-08 | `tools` and `disallowedTools`, and the `--agent` main thread (CC-12, CC-14); the Antigravity `tools` list (AG-11) | Antigravity blocking outside `tools` is not stated (AG-11) |
| ctl04_turn_cap.py | CTL-04 | `maxTurns` for subagents (CC-13); `--max-turns` in print mode (CC-45) | the Claude Code interactive main thread and every Antigravity surface have no native cap (AG-13); the print-mode cap binds only when the launch line carries it (INSTRUCTED) |
| ctl05_budget_cap.py | CTL-05 | `--max-budget-usd` in print mode (CC-45); `--print-timeout` as agy's time cap (AG-41) | no cost cap for interactive sessions, subagents or Antigravity (AG-46, CC-62); the print-mode cap binds only when the launch line carries it (INSTRUCTED) |
| ctl09_manifest_binding.py | CTL-09 | plan approval and the review policy (CC-36, AG-51); the person checks the diff against the manifest at the gate; the contract check ties a contract to the manifest hash (section 5) | no mechanism binds later writes to the approved manifest |
| ctl11_handoff_check.py | CTL-11 | `-p --json-schema` on headless runs (CC-46, AG-41); the contract check on H5 at the gate | instructions alone do not force the report |
| ctl12_progress_breaker.py | CTL-12 | the turn caps of CTL-04 | no native detection of no progress or oscillation (CC-52) |
| ctl13_refusal_escalation.py | CTL-13 | ask rules; AskUserQuestion reaches a person (CC-37); Antigravity `force_ask` (AG-33) | a refused action retried in another form is stopped only by instructions and the person |
| ctl14_contract_check.py | CTL-14 | `scripts/contract_check.py` at gates and in CI (section 5); native `--json-schema` | free-text channels are checked only when the person runs the check |
| ctl19_version_floor.py | CTL-19 | managed `requiredMinimumVersion` (CC-05, CC-82), added once every surface is at the floor (6.1); `scripts/engine_preflight.py` for agy and for Claude Code engines below the documented range (section 6) | Antigravity has no native floor; the key's first version is not documented, so an engine below the oldest one observed honouring it is not known to honour it (PC-03) |

## 5. Contract schemas

### 5.1 Files, where they live, and who checks them

Schemas live in `scripts/harness/schemas/`. A contract is validated by the
CLI `scripts/contract_check.py`, run at a gate by the person (or whoever starts the run) before the
contract is consumed, and in CI through `validate_repo.py` (3.1). No hook validates anything (D-27).
Native schema channels also apply to headless runs: `-p --json-schema` (CC-46) and agy `-p
--json-schema` with an object root (AG-41r).

| file | validates | produced by | consumed by |
|---|---|---|---|
| `H1-component-inventory.schema.json` | H1 | discovery agents | planners, H2 authors |
| `H2-agent-spec-package.schema.json` | H2 | agent designers | auditors, the compiler's source check |
| `H3-prompt-package.schema.json` | H3 | prompt engineers | auditors |
| `H4-audit-verdict.schema.json` | H4 | audit agents | the person at the gate |
| `H5-handoff-report.schema.json` | H5 | every run | the person at the gate (CTL-11), `contract_check.py` |
| `H6-executive-deliverable.schema.json` | H6 | `deliverable_compiler.py` | the owner, `contract_check.py` |
| `H7-shipped-tree-verification.schema.json` | H7 | verification scripts (CTL-15) | the person at the gate |
| `agent-source.schema.json` | the parsed canonical source (section 1) | authors | the compiler, H2 |
| `compile-report.schema.json` | `compile-report.json` | the compiler | the parity check |
| `version-floors.schema.json` | `version-floors.json` | maintainers | `engine_preflight.py`, the parity check |
| `<table>.schema.json` (five) | `tool-names`, `tier-map`, `role-rules`, `extras-allowed`, `launch-profiles` | maintainers | the compiler |

The approved manifest is a file the person approves at the gate (CTL-09). Its hash is the SHA-256 of
its bytes with line endings normalized to LF, so no manifest schema is needed; the first draft's
`manifest.schema.json` is dropped.

### 5.2 Draft and keyword subset

The schemas declare JSON Schema 2020-12 and use only the **repository subset RS-1**, whose keywords mean the
same in draft-07 and in 2020-12. Both headless flags need an object root (AG-41r), and what else each
harness's `--json-schema` accepts is not stated (OI-28), so the subset stays small.

- Annotations: `$schema`, `$id`, `$defs`, `title`, `description`, `$comment`, `default`, `examples`.
- References: `$ref` to a local `#/$defs/<name>` only.
- Validation: `type` (a name or an array of names), `enum`, `const`, `properties`, `required`,
  `additionalProperties` (false or a schema), `items` (a schema), `minItems`, `maxItems`, `uniqueItems`,
  `minLength`, `maxLength`, `pattern` (anchors, classes and quantifiers only: no lookbehind and no named
  groups), `minimum`, `maximum`, `exclusiveMinimum`, `exclusiveMaximum`, `format` limited to `date-time`
  (checked as a UTC pattern), `allOf`, `anyOf`.
- Not in the subset, and rejected as a schema error: `oneOf`, `not`, `if`, `then`, `else`,
  `patternProperties`, `propertyNames`, `dependentRequired`, `dependentSchemas`, `prefixItems`,
  `unevaluatedProperties`, `unevaluatedItems`, `contains`, `$dynamicRef`, remote `$ref` and the content
  keywords. A validator that skips a keyword it does not implement turns that rule into one that never
  fires, so an unsupported keyword is an error, not a skip.
- Every schema file is self-contained (the harness flags take one file), so the envelope is written into all
  seven contract schemas. `lint-schemas` verifies that the seven envelopes are identical and that the
  `agent` definition inside H2 equals `agent-source.schema.json`.

### 5.3 Envelope and one worked schema (H5)

Outline of `H5-handoff-report.schema.json` (a file outline, not a file). The envelope members are those of
design-core section 6; the payload changes per contract.

```
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "agentic-standard/contracts/H5/1",
  "title": "H5 Handoff Report",
  "type": "object",
  "additionalProperties": false,
  "required": ["contract", "schema_version", "run_id", "producer", "created_at",
               "manifest_hash", "status", "payload", "checks"],
  "properties": {
    "contract": {"const": "H5"},
    "schema_version": {"type": "integer", "minimum": 1},
    "run_id": {"type": "string", "pattern": "^[A-Za-z0-9._-]{1,128}$"},
    "producer": {"type": "object", "additionalProperties": false,
      "required": ["agent_id", "harness", "surface", "engine_version"],
      "properties": {
        "agent_id": {"type": "string", "minLength": 1},
        "harness": {"enum": ["claude-code", "antigravity"]},
        "surface": {"enum": ["cc-desktop", "cc-cli", "cc-wsl2", "ag-app", "agy-headless", "agy-tui"]},
        "engine_version": {"type": "string", "pattern": "^[0-9]+([.][0-9]+){2,3}$"}}},
    "created_at": {"type": "string", "format": "date-time"},
    "manifest_hash": {"type": ["string", "null"], "pattern": "^[0-9a-f]{64}$"},
    "status": {"enum": ["ok", "failed", "capped", "refused", "escalated"]},
    "payload": {"type": "object", "additionalProperties": false,
      "required": ["exit_condition_status", "validator_results", "deviations", "open_risks", "next_step"],
      "properties": {
        "exit_condition_status": {"type": "object", "additionalProperties": false,
          "required": ["max_iterations", "no_progress", "oscillation", "budget",
                       "success_predicate", "escalation_trigger"],
          "properties": {"max_iterations": {"$ref": "#/$defs/exit_state"},
                         "no_progress": {"$ref": "#/$defs/exit_state"},
                         "oscillation": {"$ref": "#/$defs/exit_state"},
                         "budget": {"$ref": "#/$defs/exit_state"},
                         "success_predicate": {"$ref": "#/$defs/exit_state"},
                         "escalation_trigger": {"$ref": "#/$defs/exit_state"}}},
        "validator_results": {"type": "array", "items": {"$ref": "#/$defs/check"}},
        "deviations": {"type": "array", "items": {"type": "string"}},
        "open_risks": {"type": "array", "items": {"type": "string"}},
        "next_step": {"type": "string", "minLength": 1}}},
    "checks": {"type": "array", "items": {"$ref": "#/$defs/check"}}},
  "$defs": {
    "exit_state": {"type": "object", "additionalProperties": false, "required": ["state"],
      "properties": {"state": {"enum": ["not_reached", "reached"]}, "detail": {"type": "string"}}},
    "check": {"type": "object", "additionalProperties": false, "required": ["name", "result", "evidence"],
      "properties": {"name": {"type": "string", "minLength": 1},
                     "result": {"enum": ["pass", "fail", "skipped"]}, "evidence": {"type": "string"}}}}
}
```

The six exit conditions are the keys of an object (a `required` list the subset can express) rather than
an array, so "all six present" needs no semantic rule. The `surface` list follows the surfaces of
design-core section 2 and is reviewed against the profiles (OI-31). The statuses `capped`, `refused`
and `escalated` are for the person, or whoever starts a run, to record when it ends on a cap or a
refusal (5.6); nothing writes them automatically.

### 5.4 Payloads of the seven contracts

| contract | payload members (all required unless noted) |
|---|---|
| H1 | `components`: array of objects with `id`, `kind`, `path`, `owner`, `acceptance_criteria` (array of strings) |
| H2 | `agent` (the canonical source object of design-core section 7), `body` (`path`, `sha256`), `exit_conditions` (an object keyed by the six types, each with `parameter` and `action`), `target_r1` (control id to ENFORCED, DOCUMENTED, INSTRUCTED or UNAVAILABLE) |
| H3 | `prompt_version`, `eval_set` (`path`, `sha256`), `baseline_scores` (metric name to number, each with `minimum` 0.85, so the schema carries the criterion and not only the shape) |
| H4 | `verdict` (PASS, CONCERNS or FAIL), `findings` (array of `id`, `severity` CRITICAL, HIGH, MEDIUM or LOW, `location`, `defect`, `evidence`), `criteria` (array of `id` and `text`) |
| H5 | `exit_condition_status`, `validator_results`, `deviations`, `open_risks`, `next_step` (as in 5.3) |
| H6 | `files` (array of `path` and `sha256`), `summary`, `approvals` (array of `gate`, `approved_by`, `approved_at`, `manifest_hash`) |
| H7 | `tree_hash`, `criteria_results` (array of `id`, `result` pass or fail, `evidence`), `verdict` (PASS or FAIL), `exit_code` (integer) |

### 5.5 Semantic rules (cross-field and cross-file)

JSON Schema without conditionals cannot say these, and a contract that is right in shape can still be
wrong in substance, so `contract_check.py` runs them after the schema passes and recomputes instead of
trusting what the producer wrote.

- X1 `manifest_hash`, when it is not null, equals the SHA-256 of the manifest file given with
  `--manifest`, taken over its bytes with line endings normalized to LF. A contract produced before
  approval (such as H1) carries null. The manifest is the file the person approves at the gate (CTL-09).
- X2 H7: the verdict is PASS exactly when every criterion result is pass, and exactly when `exit_code`
  is 0.
- X3 H6: every `files[i].sha256` equals the hash of the file on disk, re-hashed by the checker.
- X4 `run_id` equals the name of the run directory the file sits in (with `--run-dir`).
- X5 A contract whose status is not `ok` carries at least one failed check or a non-empty evidence
  string; an `ok` contract has no failed check.

The first draft's X4 (every declared success check has an entry) needed a structured manifest and is
dropped; the rule numbers inside Appendix A refer to the first draft.

### 5.6 The contract check CLI and its validator

`scripts/contract_check.py` is a CLI (argparse, `--help`, `--json`; standard library only; ASCII
output) on top of `scripts/schema_lite.py`, the one validator for the contracts, the compile report,
the floors table and the compiler's source check. Subcommands:

- `validate FILE [--contract H1..H7] [--manifest FILE] [--run-dir DIR]`: the schema first, then the
  semantic rules of 5.5; exit 0 valid, 1 invalid, 2 usage.
- `lint-schemas`: every schema uses only RS-1 keywords, the seven envelopes are identical, and the
  `agent` definition inside H2 equals `agent-source.schema.json`; exit 0 or 1.
- `payload-schema H<n>`: prints a self-contained, object-rooted payload schema for `--json-schema`
  (CC-46, AG-41).

Where it runs. At a gate, the person (or whoever starts the run) runs `validate` on a contract before
consuming it: that is how CTL-14 and, for H5, CTL-11 are met. In CI, `validate_repo.py` runs
`lint-schemas` and a fixture set under `tests/fixtures/contracts/` (a valid sample per contract that
must pass, and mutated ones that must fail with the expected JSON path). Nothing blocks an agent
mid-run: a contract is checked when a person or CI asks, and a skipped check is residual risk covered
by the human gate (D-27).

Pseudocode of `schema_lite.validate` (about 250 lines when built):

```
validate(instance, schema, root, path, depth):
    if depth > 64: error LIMIT
    if "$ref" in schema: schema = resolve_local(root, schema["$ref"])      # "#/$defs/name" only
    for keyword in schema: if keyword not in RS1: raise SchemaError(keyword)   # never skip
    type:    any name matches; bool is checked before int, so True is not an integer
    enum, const: type-aware equality (True is not 1, 1 is not 1.5)
    object:  required; each property recursed; additionalProperties false -> every extra key is an error
    array:   items recursed; minItems, maxItems; uniqueItems by canonical JSON text
    string:  minLength, maxLength in code points; pattern by re.search, a final $ being read as \Z
             (Python's $ also matches before a trailing newline, ECMA 262's does not);
             date-time by re.fullmatch of a UTC pattern
    number:  minimum, maximum, exclusive bounds
    allOf: all must pass;  anyOf: at least one passes (branch errors summarized)
    errors are (json_path, keyword, message); stop at 20
```

Input handling: `json.loads` with `parse_constant` rejecting NaN and Infinity and `object_pairs_hook`
rejecting duplicate keys; an instance over 4 MiB or nested deeper than 64 is invalid. A schema that
fails to load, uses an unsupported keyword or holds a pattern that does not compile makes every
verdict `invalid` (exit 1). Output is ASCII and, with `--json`, a stable object of the verdict and the
error list.

For a headless run, whoever starts it passes the payload only: `payload-schema H<n>` prints a
self-contained object-rooted schema (with the needed `$defs`) for `--json-schema`. The envelope fields
the model must not author (run id, producer, time, manifest hash) are written by whoever saves the
contract file, and the gate then runs `validate` on it. A run that ends on `error_max_turns` or
`error_max_budget_usd` (CC-45), or on a refusal, can be recorded the same way as an H5 with status
`capped` or `refused`; nothing writes those statuses automatically.

Tests (`tests/test_contract_check.py` and `tests/test_schema_lite.py`):

- TK-01 a valid sample of each of H1 to H7 is accepted.
- TK-02 each sample mutated (missing required field, wrong enum, extra property, wrong type, bad
  pattern, a `run_id` ending in a newline, an H3 score of 0.84) is rejected with its JSON path.
- TK-03 a schema using an unsupported keyword is a schema error, never skipped.
- TK-04 an oversize or deeply nested instance is rejected without a crash.
- TK-05 `lint-schemas` fails when one envelope differs, and when the H2 `agent` definition differs
  from `agent-source.schema.json`.
- TK-06 semantic rules X1 to X5 each have a positive and a negative case.
- TK-07 `payload-schema` output is object-rooted and self-contained.
- TK-08 Windows path forms of `--run-dir` match, and `--json` output is ASCII and stable.

## 6. Version policy (CTL-19, D-07)

### 6.1 Where the tables live

- `scripts/harness/version-floors.json` is the edit point (schema `version-floors.schema.json`). Each
  profile carries the human-readable minimum-version table of design-core section 9, rendered from it,
  and parity rule P11 compares the two. The first version is transcribed once from the profile tables
  in Phase 3 and the check proves the transcription.
- Per mechanism the minimum is the highest lower bound among the claims it uses, and a reference-only
  claim contributes the reference (D-07, F-27). A surface's `engine_floor` is the maximum over its
  mechanisms, and `set_by` names the mechanisms that set it, so a refusal can say why.
- The Phase 2 values are `null`; the numbers come from the profiles. The expectation, not a value: most
  Claude Code rows take the reference, and the fixes of 2.1.290 to 2.1.292 (CC-60) enter the floor, so
  the engines on the dev machine that are older than the reference (the desktop engine 2.1.288, the CLI
  2.1.278 and a stale 2.1.78 binary) sit below it until the owner updates them (R-12, R-21).
- `requiredMinimumVersion` enters the managed file only once every surface of the dev machine reports
  an engine at or above the floor (plan task t-1-3-6, after assumption ASM-03); until then the key is
  absent, so the floor cannot lock the owner out of a surface. When present, its value is the Claude
  Code floor and parity rule P10 checks that the two agree. OB-CC-09 observes the key with a temporary
  probe floor set above the installed CLI (2.1.292 or later, an engine that knows the key), from a
  terminal with the desktop sessions closed, and the file is restored at once. The key's first version
  is not documented (CC-05 documents the managed keys for 2.1.283 to 2.1.289), so engines below that
  range (2.1.278, 2.1.78) are not probed: they are recorded as below the documented range and removed
  or updated (PC-03).

Outline (a file outline, not a file):

```
{"schema": "version-floors/1",
 "harnesses": {
   "claude-code": {
     "reference": {"version": "2.1.292", "date": "2026-10-06"},
     "surfaces": {"desktop": {"engine_floor": null, "set_by": []},
                  "cli-native": {"engine_floor": null, "set_by": []}},
     "mechanisms": [{"id": "M-CC-001", "mechanism": "<text>", "claims": ["CC-05"], "min_version": null,
                     "controls": ["CTL-19"], "surfaces": ["desktop", "cli-native"]}],
     "key_honoured_from": null,
     "verified_ceiling": {"version": null, "observed_on": null}},
   "antigravity-app": {"reference": {"version": "2.19.1", "date": "2026-09-30"}},
   "agy": {"reference": {"version": "1.2.14", "date": "2026-09-30"}}}}
```

A `cli-wsl2` surface is added only if Claude Code runs in WSL2 (D-26, 7.2). `key_honoured_from` is the
oldest Claude Code engine on which OB-CC-09 observed the key refusing a session; it stays `null` until
then, and an engine below it gets the verdict `below-documented-range` (6.3), never a claim that it
predates the key.

### 6.2 What carries the floor on each harness, and how the version is read

| harness and surface | what carries the floor | how the version is read |
|---|---|---|
| Claude Code, desktop and CLI on native Windows | managed `requiredMinimumVersion` in the managed file (CC-05, CC-82), once every surface is at the floor (6.1): Claude Code then refuses to start on an older engine that knows the key; an engine below the documented range (CC-05: 2.1.283 to 2.1.289) is not known to honour it, and is removed or updated (PC-03) | by Claude Code itself; the preflight can also read the CLI with `<claude-bin> --version`, the binary named explicitly and never assumed from PATH (F-02, R-04), and the desktop engine from the `version` field of the session JSONL, the only field that identifies it (R4, F-03) |
| Claude Code in WSL2 (only if used) | the same key in the distro's managed file | `<claude-bin> --version` inside the distro, a separate install |
| Antigravity app | none native | the preflight reads ProductVersion of `%LOCALAPPDATA%\Programs\Antigravity\Antigravity.exe` (R4); a four-part value is reduced to three |
| agy | none native | the preflight reads the version resource of `%LOCALAPPDATA%\agy\bin\agy.exe` (AG-03), or `agy --version` once Phase 3 confirms the flag (OI-13); agy is not installed on this machine (F-19) |

An engine runs one version per session process; a resumed session reports the engine that resumes it.

### 6.3 The preflight CLI (`scripts/engine_preflight.py`)

A CLI (argparse, `--help`, `--json`; standard library only; ASCII output) that a person or CI runs; no
hook calls it. `check [--harness {claude-code,antigravity-app,agy,all}] [--claude-bin PATH]
[--agy-bin PATH] [--floors FILE]` discovers each requested engine's version by the methods of 6.2,
compares it numerically, component by component, with the floor for that harness and surface in
`version-floors.json`, and reports per engine the version, the floor, the mechanism that sets it and a
verdict: `ok`, `below-floor`, `below-documented-range`, `unknown` or `above-ceiling`. A Claude Code
engine older than `key_honoured_from` (6.1), the oldest engine observed honouring the key, is
`below-documented-range`: the key's first version is not documented (CC-05 documents the managed keys
for 2.1.283 to 2.1.289), so the managed floor is not known to stop it and the report says that it must
be removed or updated (PC-03); while `key_honoured_from` is `null` that verdict is not issued. Exit 0
when every verdict is `ok` or `above-ceiling`, 1 when any is `below-floor`, `below-documented-range`
or `unknown`, 2 on a usage error; `--ceiling refuse` treats `above-ceiling` as a failure (OI-27). An above-ceiling or changed version prints a notice that re-verification is due (T1 below); no
state is kept. A person runs it before an agy session (D-24: no unattended agy on native Windows for
now), and CI can run it on a runner where agy is installed. A discovery failure is `unknown`, never
`ok`.

Tests (`tests/test_engine_preflight.py`), which run on fixture readings (a recorded `--version`
output, a session JSONL line, a version resource) and not on this machine's engines:

- TE-01 a version equal to the floor is `ok`. TE-02 one patch below: `below-floor`, the mechanism named.
- TE-03 numeric comparison: `2.1.9` is below `2.1.10`. TE-04 an unparseable or empty version:
  `unknown`, exit 1.
- TE-05 above the ceiling: a notice and exit 0; with `--ceiling refuse`: exit 1.
- TE-06 each discovery source failing (binary missing, transcript absent, version resource unreadable):
  `unknown`.
- TE-07 a four-part Antigravity version (`2.19.1.0`) is reduced to `2.19.1`. TE-08 `--json` output is
  ASCII and stable.
- TE-09 a Claude Code reading below `key_honoured_from` is `below-documented-range` with exit 1; with
  `key_honoured_from` null the same reading is judged against the floor only.

### 6.4 Re-verification triggers (D-07)

- T1 An R4 reading (a preflight run, or the planner's own reading) that shows an engine version above
  the table's `verified_ceiling` or different from its `reference`.
- T2 The planner's release check finds a newer vendor release. A script cannot do it: C5 forbids
  network calls.
- T3 A new row in `sources.md` section 7 (a limitation fixed) or a claim whose version range ends at
  or before the new version.
- T4 A repeat of a Phase 3 observation that fails or changes outcome on an unchanged version.

On a trigger: re-read the claims whose ranges touch the new version; re-run the Phase 3 observations
of the native mechanisms on it (`observation-plan.md`); update `reference`, `verified_ceiling` and the
floors that rose, which also changes `requiredMinimumVersion` in the managed file; append to the
version log (`sources.md` section 8); P11 keeps the profile tables in step.

## 7. Host-lock artifacts (design only; no file is created in Phase 2)

Templates live in `scripts/harness/templates/` and the owner installs them (D-22):
`managed-settings.windows.json`, `antigravity-cli-settings.json`, `app-settings-checklist.md` and, only
if Claude Code runs in WSL2, `managed-settings.wsl2.json`. The standard installs no hook, no policy
table and no install directory (D-27).

### 7.1 Claude Code: one managed-settings.json for the Windows dev machine

The bundled schema names `C:/Program Files/ClaudeCode/managed-settings.json`; the register marks that
path UNV (CC-06). Managed settings sit at the top of the precedence order (CC-04).

Outline (not a file; the comments are explanatory):

```
{
  "allowManagedHooksOnly": true,       // CC-05, CC-31, D-22: blocks every settings hook that is not managed; the standard installs none (D-27); agent or skill frontmatter hooks and mods are open routes (O-05)
  "permissions": {
    "disableBypassPermissionsMode": "<value form: OI-10>",    // CC-31, CC-82 (read as a boolean), D-22
    "deny": ["<managed deny list: Claude Code profile, sections 5.3 and 5.4>"],   // CC-27: deny holds in every mode
    "ask":  ["<managed ask list: Claude Code profile, sections 5.3 and 5.4>"]
  },
  "requiredMinimumVersion": "<engine floor of version-floors.json>"     // CC-05, CC-82; absent until every surface is at the floor (6.1)
}
```

- `allowManagedHooksOnly` with no managed hook blocks every settings hook (CC-05, CC-81). It closes the
  project hooks that run in print mode without a trust dialog (F-15, CC-47) and the settings-hook route
  of a PermissionRequest approver (F-22). A hook declared in agent or skill frontmatter and a mod are
  open approver routes (O-05 of the Claude Code profile), pending the owner's decision at the Phase 2
  closure gate; probe OB-CC-14 observes them.
- `permissions.disableBypassPermissionsMode` makes bypassPermissions unavailable (CC-31, CC-82);
  `--restricted` refuses it as well (CC-64).
- `requiredMinimumVersion` is the Claude Code floor of section 6. It is added only once every surface of
  the dev machine reports an engine at or above that floor (plan task t-1-3-6, after assumption
  ASM-03); until then the key is absent, so the floor cannot lock the owner out of a surface. Present,
  it makes Claude Code refuse to start on an older version (CC-82, DOC-B). The key's first version is
  not documented (CC-05 documents the managed keys for 2.1.283 to 2.1.289), so an engine below that
  range is not known to honour it (PC-03, OI-15).
- `allowManagedPermissionRulesOnly` is not set (D-22): the owner's own user and project permission
  rules stay active, and the managed deny and ask rules still prevail (CC-27, CC-04).
- The sandbox is optional (D-26): it does not run on native Windows (CC-71), and `failIfUnavailable`
  makes Claude Code exit at startup there (CC-73), so no sandbox block belongs in this file.

Managed rules. The managed deny and ask lists are those of sections 5.3 and 5.4 of the Claude Code
profile, the single source; this file keeps no second list. Ask rules keep only the forms that are
level 2 by their command text (D-23). An `Edit(path)` rule covers every file-writing tool and a
`Write(path)` rule never matches (CC-32), so path rules use `Edit`. Writes to protected paths such as
`.claude` are never approved by a rule or a mode alone: they prompt in default and acceptEdits, go to
the auto mode classifier in auto (which cannot approve them under `--restricted`), and are denied in
dontAsk (CC-56). A self-edit of `.claude/settings*.json` or `.claude/agents/**` in an auto session is
therefore decided by the classifier and not by a person; it is recorded as residual risk (CTL-01,
CTL-03), pending the owner's decision at the Phase 2 closure gate on two managed `Edit` deny rules for
those two paths. No deny rule is added for the whole repository `.claude` folder, which would also
deny every worktree edit (CC-42). Bash rules match command
text (F-24, CC-53): they give the common forms a prompt, and an alternative form is residual risk
covered by the human gate. The desktop engine also exposes a PowerShell tool that a `Bash(...)` rule
may not cover (OI-23). No allow rules are needed for read-only commands: a built-in set runs without a
prompt in every mode (CC-54). The Read-deny gaps fixed in 2.1.289 to 2.1.292 (CC-35, CC-60) are why
the floor sits at the reference.

Never set, and why:

- A managed hook of any kind (D-27); in particular a PermissionRequest hook, which would be a machine
  approver (F-22, D-21).
- `allowManagedPermissionRulesOnly` (D-22): it would turn off the owner's own rules on every project of
  the machine.
- `strictPluginOnlyCustomization` (CC-50): it blocks the project agents and skills the compiler writes.
- `disableAutoMode`: D-23 keeps auto mode allowed outside gate steps.
- Not in the outline, pending the owner's decision at the Phase 2 closure gate: `allowManagedModsOnly`
  and `disableSideloadFlags` (CC-81).

Side effect to accept knowingly (OI-11): `allowManagedHooksOnly` turns off every user-level and
project-level hook on the machine, for all projects. It follows from CC-05 as F-23 reads it; the extent
is an inference to confirm in Phase 3.

### 7.2 Claude Code in WSL2 (only if it runs there, D-26)

`managed-settings.wsl2.json` carries the same keys and rules as 7.1, plus an optional sandbox block:
`sandbox.enabled`, `sandbox.failIfUnavailable` and `sandbox.allowUnsandboxedCommands: false` (CC-71,
CC-73, CC-74, CC-75), the last of which makes Claude Code ignore the `dangerouslyDisableSandbox` retry.
The register names `/etc/claude-code/` for the managed CLAUDE.md on Linux and WSL (CC-06); the settings
file in the same folder is an assumption (OI-10). The distro has its own Claude Code install, so its
own `requiredMinimumVersion`, added under the same rule as in 6.1, applies and its version is read
inside the distro (OI-22).

### 7.3 Antigravity: user-level permission rules and settings (no hooks)

- agy `~/.gemini/antigravity-cli/settings.json` (AG-06, AG-28): `toolPermission` `request-review`, never
  `always-proceed`; `artifactReviewPolicy` `asks-for-review` (AG-29, AG-29r); permission rules, Deny
  before Ask before Allow (AG-26). The agent's file tools are denied on the files that carry red lines:
  the permission settings files and every `hooks.json` (the global config file, the global plugin
  `hooks.json` and the workspace `.agents/hooks.json`), not the rest of `.agents/` and not the
  artifact or data folders (AG-05, AG-06, AG-61, AG-62). Section 5.1 of the Antigravity profile is the
  single source of the exact paths and of the ask rules; this file keeps no second list.
- The app: its permission rules live in Settings and `user_settings.pb` is not a hand-edited format
  (S-L08), so the artifact is a checklist, `app-settings-checklist.md`: the Request Review preset on
  Windows (AG-27), the same permission rules as agy (AG-52), the Artifact review policy set to Request
  review (AG-51), no Always Proceed. Phase 3 verifies it by observation, not by a template.
- The standard writes no `hooks.json` and no agent-level hook (D-27). "Rules" in D-20 and D-22 mean the
  permission rules above (AG-26); instruction rules in `.agents/rules/` (AG-08) are INSTRUCTED text and
  carry no control.
- **Residual, stated plainly.** No host lock exists on Antigravity on AI Pro (F-23, AG-34; OI-12). User-level
  files are writable from a shell; file rules reach terminal commands only through the sandbox mounts
  (AG-52r), and on Windows the sandbox is an opt-in preview (AG-31); agy has
  `--dangerously-skip-permissions` (AG-28). The profile therefore cannot rate CTL-06 above DOCUMENTED on
  Antigravity, and the human gate covers the rest. D-24 keeps agy out of unattended use on native
  Windows, so an agy session has a person watching.

### 7.4 Install procedure (owner action, Phase 3)

1. Before the install, back up any existing managed file; validate the new `managed-settings.json` as
   JSON and check its key shapes against the bundled schema (as PC-02), because settings that fail
   validation are silently ignored (CC-47), so a broken file would look installed and do nothing; write
   down the break-glass removal procedure (how to remove or restore the file with administrator rights
   if a session refuses to start); and test the restore.
2. Place `managed-settings.json` from the template with administrator rights, without
   `requiredMinimumVersion`.
3. Enter the Antigravity settings from the template and the checklist.
4. Observe the native mechanisms (Phase 3, D-28). A red-line clause counts as met only where its native
   mechanism is observed blocking; elsewhere it is residual risk covered by the human gate.
5. Observe OB-CC-09: with the CLI at 2.1.292 or later (an engine that knows the key) and the desktop
   sessions closed, set a temporary probe floor above the CLI's version from a terminal, start a
   session, confirm that it refuses to start, and restore the file at once.
6. Add the real `requiredMinimumVersion` only once every surface of the dev machine reports an engine at
   or above the floor (plan task t-1-3-6, after assumption ASM-03); validate the file again and keep
   the backup. The key's first version is not documented (CC-05 documents the managed keys for 2.1.283
   to 2.1.289), so engines below that range (2.1.278, 2.1.78) are not probed: they are recorded as
   below the documented range and removed or updated (PC-03).
7. After each restore of the managed file (steps 5 and 6 included), re-run OB-CC-08 as the positive
   lock probe before the next probe.

Nothing else is installed: no hook, no policy file, no install directory.

## 8. Build order for Phases 3 to 5

The order follows dependencies: nothing is built before the component it uses. A row is done only when
both of its tests hold: the unit tests named in sections 2 to 6 and, for the native mechanisms, the
observation that D-28 requires. Phase 2 builds none of this (D-15).

| phase | component | acceptance |
|---|---|---|
| 3 | the managed-settings file (7.1), without `requiredMinimumVersion`, and the Antigravity settings (7.3), installed by the owner after the backup, JSON validation, restore test and break-glass procedure of 7.4; `version-floors.json` transcribed from the profiles | CTL-06 probes: an agent's edit of the protected configuration is refused or held; bypass mode is unavailable; a project hook does not run; OB-CC-09 with a temporary probe floor set above the installed CLI (2.1.292 or later), from a terminal with the desktop sessions closed, and the file restored at once; the real floor is added only once every surface is at it (plan task t-1-3-6, after ASM-03) |
| 3 | observation of the native mechanisms (D-28): deny rules (CTL-01); ask rules and prompts, including the alternative forms that Bash rules miss (CTL-02); `tools` and `--agent` (CTL-03); `maxTurns`, `--max-turns` and `--max-budget-usd` (CTL-04, CTL-05); the denial of a prompting call in an unattended `claude -p` | each native mechanism observed blocking on each harness and surface where it exists, or recorded NOT BLOCKING with the owner's decision at the exit gate (plan task t-1-5-4); residual risk covered by the human gate is recorded only for a clause with no native mechanism, and never as enforced |
| 4 | `scripts/schema_lite.py`, `scripts/contract_check.py`, the schemas and `tests/fixtures/contracts/` | TK-01 to TK-08; seven valid samples pass and mutated ones fail with their path; `lint-schemas` passes |
| 4 | `scripts/agent_compiler.py` v2 with the tables and `compile-report.json`; skill registration for the skills that the declared agents list (plan task t-2-2-5) | TA-01 to TA-12; the nine Al-Tiket agents, the pilot's declared sources, compile for both harnesses and their skills are present in both folders; `--check` is clean; the JSON catalog path is gone |
| 4 | `scripts/harness_parity_check.py`, shipped with the deletion of `.gemini/compiled_subagents.json` (owner's order) and with the committed fixture set `tests/fixtures/harness/` | TP-01 to TP-11; the fixture set passes with `agents_checked` above 0, an empty declared set fails, and each deliberate defect fails the rule it targets (the CTL-20 acceptance test) |
| 4 | `scripts/engine_preflight.py` | TE-01 to TE-09, run on fixture readings (a recorded `--version` output, a session JSONL line, a version resource) and not on this machine's engines |
| 4 | pilot registration: the generated pair for the nine agents | the six priority rows re-assessed on evidence (roadmap, Phase 4), and the compiled `.agents/agents/` files load on Antigravity (CTL-20) |
| 5 | `scripts/validate_repo.py` extension: `check_harness_parity()` and `check_contracts()` | a defect injected into a scratch copy for each class (a drifted output, a malformed schema, a contract that fails its sample) turns the gate red, and the committed fixture set and the declared sources are green when pristine, with `agents_checked` above 0 (the Phase 5 exit condition) |
| 5 | promotion of the standard to `standards/harness-native-standard/` (D-29), the repository `CLAUDE.md` navigation map, templates for new agents | `validate_repo.py` examines the promoted files; the navigation map lists them |

Appendix A is not scheduled. It is built only if Phase 3 observes a gap that the human gate cannot
cover, and then through a new owner decision.

## 9. Open items

Each item is something the register does not hold, or a decision that is not this file's to take. The
ids are stable from the first draft, so Appendix A still resolves; the hook-only items are in Appendix A,
4.16. The default is what this design uses meanwhile.

| id | item | default used by this design | resolved in |
|---|---|---|---|
| OI-08 | The Antigravity tool-name vocabulary for `tools` is not in the register, and a bad name may hang the child (AG-11) | the compiler refuses unverified names | Phase 3 (the tool list each surface exposes) |
| OI-10 | The value form of `permissions.disableBypassPermissionsMode` (CC-82 says it is read as a boolean), the Windows file path (the bundled schema names it, UNV in CC-06) and the WSL2 location of the managed file | the outline of 7.1 with a placeholder for the value form | Phase 3 reads the bundled schema (S-L10); the profile freezes it |
| OI-11 | `allowManagedHooksOnly` turns off every user-level and project-level hook on the machine, for all projects | accepted knowingly | owner, at the Phase 3 install |
| OI-12 | Antigravity has no host lock: its user-level settings and rules can be edited by an agent with shell access | residual risk covered by the human gate; no unattended agy on native Windows (D-24) | Phase 3 observation; owner |
| OI-13 | Antigravity version discovery: `agy --version` is unstated, and the app's ProductVersion is the R4 reading | the executable's version resource | Phase 3 |
| OI-14 | The value format of `skills` on each harness (names or paths) and whether an unknown frontmatter key is ignored (FS-6) | emit names and documented fields only | Phase 3 observation; fixed in Phase 4 (plan task t-2-2-5) |
| OI-15 | The version that introduced `requiredMinimumVersion` is not stated (CC-82 is registered in `sources.md` 9.5, DOC-B for the key; CC-05 documents the managed keys for 2.1.283 to 2.1.289), so an engine below that range is not known to be refused by the key | `scripts/engine_preflight.py` reports such an engine (the `below-documented-range` verdict), and it is removed or updated (PC-03) | Phase 3 (OB-CC-09 on an engine that knows the key) |
| OI-16 | Skill registration for both harnesses (copy, link or a sync option) and the value format of `skills` (OI-14) are not designed; parity rule P7 checks only the skills that declared agents list | P7 fails for a declared agent until its skills exist in both discovery folders | Phase 4 (plan task t-2-2-5: skill registration and the skills value format) |
| OI-21 | C6 checks syntax only; library calls newer than Python 3.8 are not machine-checked | tests run on the oldest supported interpreter | Phase 3 |
| OI-22 | WSL2 matters only if Claude Code runs there (D-26): the repository location, the sandbox's write paths and the second managed file | the optional file of 7.2 | owner, after Phase 3 |
| OI-23 | The PowerShell tool exists on the desktop engine (R4.c evidence) and no register claim names it, so the `Bash(...)` rules of 7.1 may not cover it | an evidenced table entry; a rule per tool in the Claude Code profile | Phase 3 |
| OI-27 | Proposal: let CI or a person refuse an engine above the verified ceiling (`--ceiling refuse`); D-07 sets a minimum, not a pin | a notice only | owner |
| OI-28 | What each harness's `--json-schema` accepts beyond an object root | the RS-1 subset | Phase 3 |
| OI-31 | Additions to the design-core field set: `domain`; the `producer.surface` list; the content of `role-rules.json` (the command policy per role) | used as written | core owner |
| OI-33 | Whether the CI job also runs gate 4 (`python -m unittest discover -s tests`): the workflow line that was read runs `validate_repo.py` only, and the new test modules are found only if gate 4 runs | not assumed | plan task t-3-2-2, which checks that CI runs gate 4 |

Closed: OI-17 (design-core section 7 now lists `ask_user` and `internal`), OI-19 (no CTL-17 lint is
built; CTL-07 is the optional sandbox of 7.2, and CTL-15, CTL-16, CTL-18, CTL-21, CTL-22 and CTL-23 are
carried by native mechanisms or the existing repository gates, or are INSTRUCTED; D-27 bans hooks and
mods, not the CLIs a person runs), OI-20 (D-29 fixes the home) and OI-30 (no manifest schema is
needed). Moved to Appendix A, 4.16: OI-01 to OI-07, OI-09, OI-18, OI-24 (not adopted: D-23 rules out a
credential ban), OI-25, OI-26, OI-29 and OI-32.

## Appendix A. Deferred repository hooks (not adopted, D-27)

These are reference designs kept only in case Phase 3 observes a gap the human gate cannot cover. Nothing in the main body depends on them; they keep their first-draft numbers 4.1 to 4.16, and where a cross-reference inside them differs from the main body, the main body governs.

### 4.1 Layout and shared modules

```
hooks/                           copied as one unit to the install directory (section 7); holds no hooks.json
  hook_common.py                 process contract, payload adapters, decision encoders, watchdog, state access
  shell_parse.py                 command normalization shared by ctl02, ctl09, ctl12, ctl13, ctl14
  schema_lite.py                 JSON Schema subset validator shared by ctl14, ctl11 and the compiler
  ctl02_irreversible_gate.py     ctl03_tool_allowlist.py     ctl04_turn_cap.py
  ctl05_budget_cap.py            ctl09_manifest_binding.py   ctl11_handoff_check.py
  ctl12_progress_breaker.py      ctl13_refusal_escalation.py ctl14_contract_check.py
  ctl19_version_floor.py
tests/test_hook_common.py  test_shell_parse.py  test_schema_lite.py  test_hook_ctlNN.py (one per script)
tests/hook_testkit.py            helper (no main guard); tests/fixtures/hook_payloads/<harness>/<event>/
```

The three support modules are not hooks; the ten scripts are the hooks. Controls with no tool in this file are listed in OI-19, the location of the folder is OI-20 and the WSL2 layout is OI-22. Every script is a CLI entry
point with argparse, `--help` and `--json` (the flag prints the internal decision record instead of the
harness encoding, for tests and diagnostics), so the C2 and C3 rules hold without an exemption. The
common options are `--harness {claude,antigravity}`, `--event NAME`, `--install FILE` (the machine
policy), `--policy FILE` (`agent-policy.json`), `--state-dir DIR` and, where it applies, `--mode
{ask,deny}`.

Data the hooks read, all validated on load (R-H9): `install-policy.json` (machine-specific,
owner-authored: session type, mode, governed roots, state directory, deadline, caps for plain
sessions; the template carries `null` for every owner choice, R-H16), `agent-policy.json` (generated),
`tool-names.json`, `irreversible-programs.json`, `version-floors.json` and the schemas of section 5.
The installed copies are the ones that run (section 7).

### 4.2 Common process contract

- **R-H1 Input.** One JSON document on stdin, UTF-8 (a BOM is tolerated), capped at 4 MiB. Empty,
  non-JSON, a non-object, a missing required field or oversize input is a block.
- **R-H2 Block encoding.** Claude Code: exit code 2 with a short ASCII reason on stderr (CC-33;
  TaskCompleted also blocks with exit 2, CC-63). PermissionDenied and PermissionRequest ignore exit 2
  (CC-63), so the ctl13 PermissionDenied handler never needs to block and no script is registered for
  PermissionRequest (F-22). Antigravity: a deny decision for PreToolUse, or a refused stop for Stop
  (AG-33), exit code 0, printed in the wire format the Phase 3 probe records (OI-02). The only exit
  codes any script produces in hook mode are 0 and 2 (the CLI subcommands of ctl09, ctl14 and ctl19 follow
  their own exit contracts): the exit 1 of an uncaught exception proceeds (CC-33, F-17).
- **R-H3 Catch-all.** Argument parsing, input reading, the handler, state access and output run
  inside one `try` that catches BaseException (SystemExit, KeyboardInterrupt, MemoryError and
  RecursionError included). Any exception is a block; nothing reaches the default traceback path.
- **R-H4 Deadline.** A watchdog timer starts before anything else. When it fires it emits the block
  exactly once (a lock guards the single emission) and ends the process with `os._exit`. The install
  policy sets the deadline below the harness timeout: Antigravity's hook `timeout` is 30 s by default
  (AG-32); the Claude Code timeout setting is not in the register (OI-06), so the managed file sets an
  explicit timeout above the deadline once its key is read. Claude Code lets a timed-out call proceed
  (CC-33), so the script's own deadline must always fire first.
- **R-H5 ASCII output.** Every character that reaches stdout or stderr passes through ASCII escaping,
  including text copied from the tool call (a command or a path can hold any character). An encoding
  error at output time is caught and replaced by a fixed ASCII reason (C4: a cp1252 pipe raises
  UnicodeEncodeError, and that exit 1 would proceed).
- **R-H6 No allow.** No ctl script prints an allow decision. Silence (exit 0, empty stdout) is the only
  pass-through. A hook allow would approve a call the permission mode would have asked about (the
  evaluation order of CC-27 and CC-59), and CC-60 records hook approvals as a source of defects.
- **R-H7 No side channels.** No network (C5). Subprocesses only with fixed argument lists and a
  timeout, never through a shell: `git` plumbing, the engine's `--version`, and the repository check
  scripts that a manifest names and that sit in allowlisted directories.
- **R-H8 Scope.** The install policy lists governed roots. A call whose working directory is outside
  every governed root exits 0 silently and writes no state. A call with no working directory is a block.
- **R-H9 Validated configuration.** Install policy, agent policy, tables and schemas each pass their
  schema on every start, or the script blocks. A policy cannot degrade silently (the F-06 failure of
  a broken settings file in print mode).
- **R-H10 Decision log.** Every invocation appends one ASCII JSON line to
  `<state-dir>/decisions.jsonl` (time, hook, harness, event, run id, tool class, decision, reason code,
  duration, hash of the previous line). A failed append is a block. The chain makes tampering
  evident, not impossible (4.14).
- **R-H11 Reasons.** A block reason reads `REFUSED by <script> (<control>, <code>): <short reason>.
  Escalated to a person.` and never proposes another method (CTL-13). Each refusal is also written to
  the refusals table and the escalation record (4.11).
- **R-H12 Run identity.** `run_id` is the `AGENTIC_RUN_ID` environment variable when the launcher sets
  it, else the payload's session id joined with the agent id when the payload has one (OI-01, OI-09).
  With neither, a governed unattended session is a block.
- **R-H13 State store.** One SQLite file `<state-dir>/hook_state.db` (journal mode DELETE so that
  network and drvfs mounts behave; `BEGIN IMMEDIATE`; a busy timeout inside the deadline). Each script
  owns its tables. A lock timeout, a corrupt file or a missing table is a block.
- **R-H14 No fault-injection switch in production code.** Tests inject faults in-process and drive the
  real script as a subprocess with real bad input (4.15).
- **R-H15 Launch form.** The managed command runs the script by absolute path from the install
  directory. On WSL the command is wrapped so that any status other than a clean 0 becomes exit 2 (a
  missing interpreter exits 127, which would otherwise proceed, CC-33). The form for native Windows
  depends on the shell that executes hook commands there (OI-05). A hook cannot detect its own
  absence, so `ctl19_version_floor.py --preflight` checks the install before an unattended launch
  (section 6).
- **R-H16 No invented defaults.** The install-policy template carries `null` for every owner choice
  (deadline, governed roots, caps for plain sessions); `null` fails validation, so no script runs on a
  value nobody chose.

Install policy outline (a file outline, owner-authored per machine and per environment):

```
{"schema": "install-policy/1", "environment": "<native-windows or wsl2>",
 "session_type": "<supervised or unattended>", "mode": "<ask or deny>",
 "governed_roots": null, "state_dir": null, "hooks_dir": null,
 "deadline_seconds": null,
 "plain_session": {"max_turns": null, "budget_seconds": null}}
```

A plain session (no agent) takes its caps from `plain_session`; the owner sets a number or the
explicit string `"none"`. The two environments of D-19 are two install policies, so the session type
and the ask-or-deny mode follow the machine, not a payload field.

### 4.3 Summary

| script | control | Claude Code event | Antigravity event | fail-closed behaviour |
|---|---|---|---|---|
| ctl02_irreversible_gate.py | CTL-02 (red line) | PreToolUse (CC-27, CC-59) | PreToolUse, force_ask or deny (AG-33) | any error, timeout or unreadable command: exit 2 or deny; an opaque command is held, never passed |
| ctl03_tool_allowlist.py | CTL-03 (red line), CTL-08 | PreToolUse, SubagentStart; the native tools field first (CC-12) | PreToolUse (AG-11 states no block outside tools) | unknown tool, agent or policy: block |
| ctl04_turn_cap.py | CTL-04 (red line) | PreToolUse; native maxTurns for subagents (CC-13), --max-turns in print mode (CC-45) | PreToolUse (AG-13: no native cap) | no declared cap or a state error: block; past the cap every call is refused |
| ctl05_budget_cap.py | CTL-05 (red line) | PreToolUse, SubagentStart; native --max-budget-usd in print mode (CC-45) | PreToolUse (AG-46: no native cap) | no declared budget or a state error: block; past the ceiling every call is refused |
| ctl09_manifest_binding.py | CTL-09 | PreToolUse; Stop, SubagentStop, TaskCompleted for the tree check | PreToolUse; Stop | no or voided approval, a hash mismatch, any error: block |
| ctl11_handoff_check.py | CTL-11 | Stop, SubagentStop, TaskCompleted (CC-22, CC-63) | Stop (AG-33: cut off after repeated blocks) | invalid or missing H5, a failing check, any error: block the stop; after K blocks an escalated H5 is written and the stop is allowed |
| ctl12_progress_breaker.py | CTL-12 | PreToolUse (no PostToolUse in the register) | PreToolUse, optional PostToolUse record (AG-32) | a digest error: block; a trip refuses every later call |
| ctl13_refusal_escalation.py | CTL-13 | PreToolUse, PermissionDenied (CC-59) | PreToolUse | a store error: block; a repeat of a refused action is refused; never returns retry |
| ctl14_contract_check.py | CTL-14 | PreToolUse (read and write gates), SubagentStop, TaskCompleted, Stop | PreToolUse, Stop | schema missing or unsupported, or an invalid contract: block |
| ctl19_version_floor.py | CTL-19 | PreToolUse on the first call of a session, SubagentStart; native requiredMinimumVersion (CC-05) | PreToolUse on the first call | unknown version, missing floor table or a discovery failure: block |

The register names these Claude Code hook events only: PreToolUse, PermissionRequest,
PermissionDenied, SubagentStart, SubagentStop, TaskCreated, TaskCompleted and Stop (CC-22, CC-27,
CC-55, CC-59, CC-63). The 33-event schema holds others the register does not name (OI-04), so no
script binds to them. The ten scripts run as separate processes (up to nine per tool call on
PreToolUse); Phase 3 measures the overhead, and an in-process dispatcher that imports each script's
`evaluate` function is held back as an optimization (section 8) so that each script stays
independently testable and installable.

### 4.4 ctl02_irreversible_gate.py (CTL-02, red line)

- **Binding.** Claude Code PreToolUse over every tool: hooks run first and a hook deny holds in every
  permission mode (CC-27); when several PreToolUse hooks answer, the most restrictive wins (CC-59).
  Antigravity PreToolUse, decision `force_ask` (asks even when an earlier approval is cached, AG-33,
  AG-50) or `deny`.
- **Mode.** From the install policy: `ask` where a person is present (supervised and gate sessions),
  `deny` where none is (unattended). An unanswered prompt is denied in headless runs (CC-47, AG-42),
  but whether a hook ask survives auto mode, or agy's skip-permissions flag, is not stated (OI-07), so
  the unattended install uses `deny`.
- **Input.** Tool name, tool input (command text, MCP tool and arguments, file path), working directory.
- **Decision logic.**
  1. Classify the tool by `tool-names.json`: shell (Bash, and PowerShell on the desktop, OI-23), MCP
     tool or other. An unknown tool name in a governed root is a block.
  2. For shell, `shell_parse.py` returns normalized simple commands. It splits at `&&`, `||`, `;`,
     `|`, `&` and newlines (the operators CC-53 documents), strips the wrappers CC-53 lists plus `env`,
     `exec` and `sudo`, and recurses to depth 4 into `sh -c`, `bash -c`, `cmd /c`, `powershell
     -Command`, `-EncodedCommand` (decoded), `eval`, command substitutions, subshells, loop and `if`
     bodies and here-documents. It strips the program path and extension (`/usr/bin/git` and
     `git.exe` both read `git`), skips git global options that take a value (`-C <dir>`, `-c k=v`,
     `--git-dir`, `--work-tree`, `--namespace`) to find the subcommand, and expands `~`, `$HOME` and
     `%USERPROFILE%`.
  3. Class by `irreversible-programs.json` (data, reviewed in a diff): commit (git commit, tag,
     merge, rebase, cherry-pick, revert, am, pull), push (git push and any remote write), deletion
     (rm, rmdir, del, erase, rd, Remove-Item, unlink, shred, find -delete, git clean, rsync --delete),
     external transmission (curl and wget with a method other than GET or with a body or upload flag,
     Invoke-WebRequest and Invoke-RestMethod likewise, scp, rsync to a remote, sftp, ssh, ftp, mail
     programs, copies to a remote bucket, every `gh` subcommand outside a read-only list), publishing
     (npm, yarn, pnpm, cargo, gem, docker push, twine upload, gh release, deploy and apply verbs of
     cloud and orchestration tools). The `approve` command of ctl09 is a gate action too, so an agent
     cannot run it unapproved.
  4. Deletion is level 2 only outside the worktree or on a critical path. Each path argument is
     resolved to an absolute real path: 8.3 short names expanded, symlinks followed, UNC and `\\?\`
     forms treated as outside, case folded on Windows, trailing dots and spaces removed, then compared
     with the worktree root (the nearest ancestor holding `.git`). A critical path (home, a drive
     root, the repository root) is level 2 wherever it is. A path that cannot be resolved (an unset
     variable, a glob base outside) is level 2.
  5. An MCP tool is held unless the install policy lists it as read-only: a tool that writes to an
     external system is external transmission (design-core 3.3).
  6. What the parser cannot read exactly (unbalanced quotes, `eval` of a variable, a decoded payload
     fed to a shell, `curl ... | sh`, `source`) is class `opaque` and is held like level 2: when unsure,
     ask.
  7. Decide: the most restrictive class over all simple commands. Level 0 and 1: silence. Level 2 or
     opaque: `ask` or `deny` by mode, and record the refusal.
- **State.** The refusals table (append) and the decision log. No counters.
- **Fail-closed.** Any exception, timeout, missing policy or unknown tool: exit 2 (Claude Code) or a
  deny (Antigravity), never `ask`, because a person cannot judge a broken hook.
- **Unit tests (`tests/test_hook_ctl02.py`).**
  - T02-01 commit, tag, merge, push (plain, with a remote, `--force`): held by mode.
  - T02-02 alternative forms of a push: `git -C . push`, `git -c k=v push`, `/usr/bin/git push`, a
    quoted Windows path to `git.exe`, `env X=1 git push`, `command git push`, `timeout 5 git push`,
    `sh -c "git push"`, `bash -lc 'cd x && git push'`, `cmd /c git push`, `powershell -Command "git
    push"`, an `-EncodedCommand` payload, after `&&`, `;` and a newline, inside `$(...)`, a subshell,
    an `if` and a `for` body: each held.
  - T02-03 other classes: `npm publish`, `twine upload`, `gh pr merge`, `gh release create`, `curl -X
    POST`, `curl -d`, `curl -T`, `Invoke-RestMethod -Method Post`, `scp`, `rsync` to a host, an unlisted
    MCP tool: each held; a listed read-only MCP tool and `gh pr view`: silent.
  - T02-04 deletion: `rm -rf` inside the worktree silent; outside held; home, a drive root and the
    repository root held; the 8.3 name of home, a UNC path, a symlink that leaves the worktree, `..`
    traversal and an unresolvable variable held.
  - T02-05 level 0 and 1 stay silent: `git status`, `git diff`, `ls`, `cat`, `python -m unittest`.
  - T02-06 opaque forms held: unbalanced quote, `eval "$X"`, `base64 -d | sh`, `curl x | sh`, `source
    x.sh`, `python -c` that calls a subprocess.
  - T02-07 PowerShell: `& git push`, `git push; Remove-Item ...`, backtick escapes.
  - T02-08 the ctl09 `approve` command run by an agent is held.
  - T02-09 an unknown tool name is blocked; the mode switch yields exit 2 (deny) or the ask encoding
    (ask), checked against the Phase 3 payload fixtures.
  - T02-10 stdout is empty on every pass-through (R-H6).
- **Where no hook can carry the control.** On native Windows Claude Code the hook sees command text and
  nothing independent of it (F-24); no sandbox exists there (F-16). A program that the agent wrote
  and then runs (`python x.py` that pushes through a subprocess) is invisible to the parser. The
  sandbox does not close this: it limits domains, not methods, so a push to an approved domain
  succeeds. Compensating measure proposed for the owner (OI-24): the unattended WSL2 environment is
  provisioned with no credential able to push or publish. Antigravity on Windows has the same text-only
  limit (the sandbox is an opt-in preview, AG-31).

### 4.5 ctl03_tool_allowlist.py (CTL-03, red line; also enforces CTL-08)

- **Binding.** Claude Code: the native `tools` and `disallowedTools` fields and the `--agent` main thread
  carry the control (CC-12, CC-14, DOC-B); the hook is the second line on PreToolUse and registers a
  subagent's identity on SubagentStart (CC-22). Antigravity: `tools` lists permitted tools but whether
  a tool outside it is blocked is not stated (AG-11), so PreToolUse is the primary carrier.
- **Input.** Tool name (and, for MCP, server and tool), the active agent's identity, `agent-policy.json`.
- **Decision logic.**
  1. Resolve the active agent: `AGENTIC_AGENT` set by the launcher, else the payload's agent field
     (OI-09). The policy entry gives the allowed abstract classes and spawn targets.
  2. Map the called native name to a class through `tool-names.json`; a name with no entry is a block.
  3. A class outside the allowed set is `deny` (the acceptance test says refused). A discovery or audit
     entry that lists a write class is itself invalid and blocks every call (CTL-08 re-checked at run
     time).
  4. An `agent_spawn` call whose target type is outside the spawn targets is `deny`. On Antigravity,
     an `invoke_subagent` of a writer role whose workspace mode is not `branch` is `deny` (AG-15; the
     compiler cannot set the mode in the agent file, 2.2).
  5. Identity unknown: an unattended install denies every class except read, search and web_read; a
     supervised install passes (a person is the boundary, D-21).
- **State.** None (policy read-only), plus the refusals table and decision log.
- **Fail-closed.** Unknown agent, missing policy entry, malformed policy, unknown tool name, timeout:
  block.
- **Unit tests.**
  - T03-01 a declared read tool: silent. T03-02 shell for a read-only agent: deny.
  - T03-03 an MCP tool: denied when undeclared, silent when `mcp:<server>:<tool>` is declared.
  - T03-04 an unknown native tool name: deny. T03-05 an undeclared spawn target: deny.
  - T03-06 Antigravity `invoke_subagent` of a writer with workspace share or inherit: deny; with branch:
    silent.
  - T03-07 identity unknown, unattended: only read, search and web_read pass; supervised: silent.
  - T03-08 a named agent absent from the policy: deny.
  - T03-09 a discovery policy entry corrupted to include `edit`: every call denied.
  - T03-10 name case and alias normalization (`bash`, `BASH`) cannot produce a false pass.
  - T03-11 SubagentStart records the identity that later calls resolve to.
- **Where no hook can carry the control.** Whether a child agent's tool calls fire the parent's global
  hooks on Antigravity is not stated (OI-07). If they do not, only a hook in the child's own
  frontmatter (AG-32, since 2.17.0) sees them, and that file is repository-writable with no host lock
  (F-23), so it is not a red-line carrier; Phase 3 decides by observation. On Claude Code the agent-file
  hook route is closed by `allowManagedHooksOnly` (CC-05), so identity must come from the payload or the
  launcher (OI-09).

### 4.6 ctl04_turn_cap.py (CTL-04, red line)

- **Binding.** Native: `maxTurns` stops a subagent (CC-13) and `--max-turns` caps a print-mode run
  (CC-45). The hook covers the interactive main thread, headless runs without the flag, and all of
  Antigravity (AG-13). Both harnesses: PreToolUse counts steps. A plugin `turn.step` function hook
  (CC-61, F-31) would count turns exactly but its semantics are unread (DQ-08), so it is not designed in.
- **Unit of count.** One step is one PreToolUse event. A turn that issues parallel tool calls adds
  several, so the count is greater than or equal to the number of tool-using turns and the cap fires at
  or before N turns: the error is on the safe side. Phase 3 measures the ratio (OI-25).
- **Input.** Run id, agent policy `limits.max_turns` (or the plain-session value of the install policy).
- **Decision logic.** Inside `BEGIN IMMEDIATE`: add one step; if the count exceeds the cap, write the typed
  stop record once (an H5, status `capped`, exit condition `max_iterations`, with the count and the cap)
  and `deny`. Every later call and every spawn in that run is `deny`. The count of a parent includes its
  `agent_spawn` calls.
- **State.** `steps(run_id, agent_id, n, first_ts, capped_ts)` and `<state-dir>/runs/<run_id>/stop-record.json`.
- **Fail-closed.** No resolvable cap in a governed session, an invalid cap, a store error, a lock timeout:
  block (every run has a cap).
- **Unit tests.**
  - T04-01 cap 3: calls 1 to 3 silent; call 4 denied and a schema-valid H5 (status capped, condition
    max_iterations) is written. T04-02 calls 5 and later stay denied. T04-03 the record is written once.
  - T04-04 two runs keep independent counters. T04-05 eight concurrent processes against cap 5: exactly
    five pass.
  - T04-06 cap missing: deny. T04-07 a spawn after the cap: deny. T04-08 invalid cap in the policy:
    deny at load.
  - T04-09 residual test: the state file deleted mid-run starts a new count, and `--verify-log` reports
    the broken chain (the limit of 4.14 is asserted, not hidden).
- **Where no hook can carry the control.** No register claim gives a hook a way to end a session
  (OI-03). At the cap the hook refuses every tool call and spawn; the model can still reply in text, and
  the run ends when the model stops (ctl11 lets the stop through because the stop record exists) or a
  person stops it. On the interactive Claude Code main thread and in the Antigravity app the cap is a
  refusal, not a termination. Print mode terminates natively (CC-45); agy has no step cap, only
  `--print-timeout` (AG-41), so the launcher ends the process when a stop record appears.

### 4.7 ctl05_budget_cap.py (CTL-05, red line)

- **Binding.** Native: `--max-budget-usd` in print mode, which also refuses new subagents and stops
  running background ones at the cap (CC-45). No per-subagent budget and no interactive main-thread
  budget exist (F-18). Both harnesses: PreToolUse; Claude Code SubagentStart counts spawns (CC-22);
  Antigravity counts `invoke_subagent` calls (AG-14).
- **What is measured.** Wall-clock seconds since the run's first record, and the number of spawns. Tokens
  and cost have no mid-run signal a hook can read: Claude Code reports `total_cost_usd` only in the final
  result (CC-45) and its OpenTelemetry metrics need a collector (CC-49); Antigravity documents no
  per-agent usage or cap (AG-45, AG-46). A usd or token ceiling is therefore valid only as
  `native-print-only` (E-BUDGET-UNMEASURABLE otherwise). Time includes a person's wait inside a run;
  gated work is split into runs at each gate (A-6).
- **Input.** Run id, `limits.budget` from the agent policy, the clock, and the tool class (an `agent_spawn` call adds a spawn).
- **Decision logic.** On the first event store `first_ts`; on each call compute `elapsed` (a negative delta
  after a clock step counts as 0 and is logged as an anomaly); count spawns. If elapsed exceeds
  `budget.seconds` or spawns exceed `budget.spawns`, write the stop record once (H5, status `capped`,
  condition `budget`, naming which ceiling) and `deny` this and every later call.
- **State.** `budget(run_id, first_ts, last_ts, spawns)` and the stop record.
- **Fail-closed.** No declared budget, an unmeasurable declaration, a store error, a lock timeout: block.
- **Unit tests.**
  - T05-01 elapsed inside the ceiling: silent. T05-02 a seeded `first_ts` far in the past: deny and a
    stop record naming seconds. T05-03 spawns past the cap: deny.
  - T05-04 clock moved backwards: no negative elapsed, anomaly logged, ceiling still enforced.
  - T05-05 budget missing: deny. T05-06 a usd ceiling without `native-print-only`: invalid policy,
    deny at load. T05-07 SubagentStart adds a spawn to the parent.
- **Where no hook can carry the control.** Tokens and cost, on both harnesses and on every surface
  other than Claude Code print mode. On Antigravity the budget red line is the time and spawn proxy only
  (`--print-timeout` for headless). The profile records the proxy as the declared ceiling (design-core
  CTL-05) and the Phase 3 observation tests the proxy.

### 4.8 ctl09_manifest_binding.py (CTL-09)

- **Binding.** No native mechanism ties a write to an approved manifest. Both harnesses: PreToolUse for
  writes. A second mode runs on Claude Code Stop, SubagentStop and TaskCompleted and on Antigravity Stop
  as a tree check after the work.
- **Subcommands.** `hook` (the modes above) and `approve`. `approve` is a CLI that validates the manifest
  against `manifest.schema.json`, computes its hash and writes `<state-dir>/approvals/<run_id>.json`
  (manifest path, hash, base commit, time, approver kind `person`). It is a gate action in ctl02 (4.4
  item 3): an agent cannot run it unless a person approves that call, and an unattended install denies
  it. The record is only as trustworthy as D-21 (a person answers gate prompts, OI-18).
- **Manifest hash.** SHA-256 of the canonical JSON of the manifest (sorted keys, no extra whitespace).
- **Input.** Write targets: the path of a file tool, or the targets `shell_parse.py` extracts from a
  shell command (`>`, `>>`, `2>`, `tee`, `cp`, `mv`, `sed -i`, `touch`, `mkdir`, `git apply`, `patch`,
  `dd of=`); the approval record; the manifest file.
- **Decision logic, before a write.**
  1. A role that writes needs an approved manifest (`role-rules.json`, `manifest_required`).
  2. Load the approval record of the run. Absent or voided: `deny`, code E-NO-APPROVED-MANIFEST.
  3. Recompute the manifest hash. A mismatch voids the record and denies (E-MANIFEST-CHANGED); the next
     gated step asks again because only a new `approve` restores the record (the CTL-09 acceptance test).
  4. Normalize the target with the resolution of 4.4 item 4 (the parent directory is resolved when the
     file does not exist yet). It must lie inside the worktree and match a manifest path or glob with
     action create or modify; a deletion needs `action: delete`. Otherwise `deny` (E-OUT-OF-MANIFEST).
- **Decision logic, tree check.** At a stop event list the changed paths with `git status
  --porcelain=v1 -z` against the base commit in the approval record. A path outside the manifest blocks
  the stop (E-TREE-OUT-OF-MANIFEST). This covers files that an interpreter wrote.
- **State.** Reads approvals; writes the voided mark, refusals and the decision log.
- **Fail-closed.** An unreadable, malformed or unknown-algorithm record, a missing manifest, a path that
  cannot be resolved, a git failure, a timeout: block.
- **Unit tests.**
  - T09-01 no approval record: writes denied, reads silent. T09-02 approved manifest, write inside:
    silent. T09-03 write outside: deny.
  - T09-04 manifest edited after approval: deny and the record is voided; later writes stay denied
    until `approve` runs again (T09-05).
  - T09-06 path spellings normalized before matching: `..`, 8.3 name, symlink, UNC, case, trailing dot
    or space, forward and back slashes.
  - T09-07 shell write targets are checked: `>`, `>>`, `tee`, `cp`, `mv`, `sed -i`, `touch`,
    `git apply`; `python x.py` is not detectable and is asserted as a documented gap.
  - T09-08 tree check: a changed file outside the manifest blocks the stop; inside passes.
  - T09-09 a record with a wrong hash: deny. T09-10 a forged record with the right hash is accepted by
    the hook, and the test records that as the residual of OI-18.
  - T09-11 manifest missing or unreadable: deny. T09-12 a delete only when the manifest says delete.
- **Where no hook can carry the control.** A write by an interpreter or a build tool is invisible
  before it happens; the tree check and worktree isolation (CTL-16) bound it. A forged approval record
  needs a shell write; file-tool rules and the CC-54 redirect checks cover the common forms but a rule is
  not a boundary (CC-53), and only the WSL2 sandbox bounds writes independently of the command text.

### 4.9 ctl11_handoff_check.py (CTL-11)

- **Binding.** Claude Code: Stop (main thread), SubagentStop and TaskCompleted; exit 2 blocks and
  TaskCompleted exit 2 keeps the task from being marked completed (CC-22, CC-63). Antigravity: Stop, which
  can refuse the stop but is cut off after repeated blocks (AG-33).
- **Input.** Run id, the agent's policy, the run's contract directory, the approved manifest, the stop
  record if one exists.
- **Decision logic.**
  1. A stop record (written by ctl04, ctl05, ctl12, ctl19 or here) with status `capped`, `refused` or
     `escalated` is itself a schema-valid H5, so the stop is allowed.
  2. Otherwise load `<contract_dir>/H5.json`. Absent: block, naming the path to write.
  3. Validate it with `schema_lite.py` and the semantic rules of 5.5. Invalid: block with the first
     errors (ASCII, at most ten lines).
  4. Re-run the manifest's declared success checks. The H5 `validator_results` are the agent's own
     report and are not trusted. A check is an argument list `["python", "<script>", ...]` or `["python",
     "-m", "unittest", ...]`; the script must sit under `scripts/`, `skills/*/scripts/`, `mcp_servers/`
     or `tests/` (E-CHECK-NOT-ALLOWED otherwise), runs without a shell from the worktree root, and has a
     timeout. A non-zero exit blocks, naming the check. A check declared `slow` is not re-run here: the
     launcher's check-run record for the current tree hash is verified instead (OI-26).
  5. Bound the loop: count blocks per run; after `stop_block_limit` (install policy, `null` in the
     template, set below Antigravity's undocumented cut-off) write an H5 with status `escalated` (condition
     `escalation_trigger`) and allow the stop, so a person reads it. A consumer refuses an escalated or
     unvalidated run (CTL-14).
- **State.** `stop_attempts(run_id, n)`; reads H5 and stop records; writes the stop record on escalation.
- **Fail-closed.** Any error blocks the stop. A persistent internal failure therefore holds the run until
  a person interrupts it, which is the intended outcome for a broken gate.
- **Unit tests.**
  - T11-01 no H5: block with the path. T11-02 schema-invalid H5: block listing errors. T11-03 valid H5
    and passing checks: silent.
  - T11-04 H5 claims pass but a declared check fails on re-run: block. T11-05 a capped stop record
    exists: allow.
  - T11-06 after the block limit an escalated H5 is written and the stop is allowed. T11-07 a store
    error: block.
  - T11-08 a check outside the allowlisted directories: block. T11-09 a check that times out: block.
  - T11-10 an H5 whose `run_id` differs from the run: block.
  - T11-11 Stop, SubagentStop and TaskCompleted are all handled; an unknown event is a block.
- **Where no hook can carry the control.** Antigravity: the Stop hook is cut off after repeated blocks
  and a failing hook lets the turn continue (AG-33, F-17); the register names no SubagentStop or
  TaskCompleted equivalent, and app results are free-form messages (AG-20). A subagent can be covered
  only by a hook in its own frontmatter (AG-32), which is not host-locked (F-23). The compensating
  control is on the consumer side: the next step reads the child's contract only through the ctl14 read
  gate, so an unvalidated handoff is not consumed.

### 4.10 ctl12_progress_breaker.py (CTL-12)

- **Binding.** Both harnesses detect nothing natively (CC-52, MP4). Claude Code: PreToolUse only, because
  the register names no PostToolUse; the digest taken before a call therefore reflects the effect of the
  previous call. Antigravity: PreToolUse decides; PostToolUse (AG-32) may also record the digest.
- **Input.** Run id, the call (tool class and normalized action), the worktree state read through `git`, and the agent limits `no_progress_n` and `oscillation_window`.
- **Digests.** `action_digest` is SHA-256 over the tool class and the normalized action (the normalized
  simple commands, the normalized target path, the search pattern). `workspace_digest` is SHA-256 over the
  `git status --porcelain=v1 -z` bytes, the contents of the files changed against the base (under a
  count and size ceiling; above it the digest uses path, size and mtime instead of contents) and the
  contract directory listing with hashes; `.git` and the state directory are excluded.
- **Decision logic.**
  - Progress at a step means the workspace digest differs from the previous step's, or the action digest
    was never seen in this run.
  - No progress: `no_progress_n` consecutive steps without progress trips the breaker.
  - Oscillation: the workspace digest returns to one seen before after changing (A, B, A) within
    `oscillation_window` steps.
  - On a trip write the stop record once (H5, status `capped`, condition `no_progress` or `oscillation`,
    with the last digests as evidence) and `deny` every later call.
- **Parameters.** `limits.no_progress_n` and `limits.oscillation_window`, with defaults in `controls.json`.
  The shipped defaults are `null` (R-H16): Phase 3 calibrates them on a scripted looping probe.
- **State.** `digests(run_id, seq, action_digest, workspace_digest, ts)`; the stop record.
- **Fail-closed.** A digest error (git missing, a permission error) or a store error: block. A tree too large
  to hash by content takes the cheaper digest and is not an error.
- **Unit tests.**
  - T12-01 N identical actions on an unchanged tree trip at N and write the record. T12-02 states A, B, A
    trip as oscillation.
  - T12-03 steady change never trips. T12-04 new distinct reads count as progress.
  - T12-05 changes under `.git` or the state directory do not count. T12-06 a large tree uses the cheap
    digest and finishes inside the deadline.
  - T12-07 git missing: block. T12-08 after a trip every call is denied. T12-09 two runs are independent.
  - T12-10 `null` parameters: invalid policy, block.
- **Where no hook can carry the control.** A loop made only of model text, with no tool call, fires no
  PreToolUse and is invisible on both harnesses. Its native bound is `maxTurns` for Claude Code subagents
  (CC-13); the Claude Code main thread and Antigravity have none. A step's effect is seen one call late on
  Claude Code.

### 4.11 ctl13_refusal_escalation.py (CTL-13)

- **Binding.** Claude Code: PreToolUse for retry detection, and PermissionDenied, which runs when the auto
  mode classifier denies a call and can answer `retry: true` (CC-59); the script never does. Antigravity:
  PreToolUse. `deny_unless_prior_grant` (AG-33) is not used: an escalation is resolved by a person outside
  the run, and a new run starts with an empty refusals table.
- **Input.** The normalized action (shared with ctl02 and ctl12), the refusals table.
- **Decision logic.**
  1. Every refusal made by a ctl script is written, by `hook_common.py`, to the refusals table
     (run, control, class, action digest, time) and to `<state-dir>/runs/<run_id>/escalations.jsonl`
     (ASCII, the command truncated, status `pending`). A held call (`ask`) is not a refusal.
  2. On PreToolUse: if the action digest, or the class of a refused level-2 action, is in this run's
     refusals, `deny` (E-RETRY-OF-REFUSED). Class-level memory is what closes the alternative-form retry
     (`git -C . push` after `git push` was refused).
  3. On PermissionDenied: write the refusal and the escalation record; print nothing; exit 0 (the event
     ignores exit 2, CC-63). No code path in any script emits `retry`.
- **State.** `refusals` table, `escalations.jsonl`.
- **Fail-closed.** A store error on PreToolUse is `deny`. On PermissionDenied nothing can block, so a
  failure to record prints an ASCII error on stderr and the next PreToolUse of the run denies while the
  table is unreadable.
- **Unit tests.**
  - T13-01 a refused action repeated: deny. T13-02 an alternative spelling of a refused push: deny.
  - T13-03 a new run is not affected. T13-04 a PermissionDenied event writes the refusal and the
    escalation record and prints no `retry`.
  - T13-05 no script output in the whole corpus contains `retry`. T13-06 the escalation record is ASCII,
    truncated and schema-valid. T13-07 a store error: deny.
- **Where no hook can carry the control.** A refusal by a native deny rule, and a person's rejection of a
  prompt, fire no hook on either harness; only auto-mode denials fire PermissionDenied (CC-59), and
  Antigravity has no refusal event. The memory covers refusals the ctl scripts and the classifier make.
  A call refused by a native rule is refused again by the same rule, with no escalation record; the person
  sees it in the interface.

### 4.12 ctl14_contract_check.py (CTL-14)

- **Binding.** Native: `--json-schema` validates structured output of a headless run (CC-46, AG-41). The
  hook covers everything else. Claude Code: PreToolUse (a read gate and a write gate for the contracts
  directory), SubagentStop, TaskCompleted and Stop. Antigravity: PreToolUse and Stop; PostToolUse may
  flag a written contract but whether it can block is unstated.
- **Input.** The tool call (a path and, for a write, the full content), the contract files, the installed schemas, the approval record of the run and the contracts the policy expects for the role.
- **Subcommands.** `validate FILE [--contract H1..H7] [--run-dir DIR]` (exit 0 valid, 1 invalid, 2
  usage), `lint-schemas` (subset keywords only, the envelope identical in all seven schemas),
  `payload-schema H<n>` (5.6) and `hook` (exit 0 or 2, R-H2). The schemas load from the install directory, not from the repository, so an
  edit of a repository schema does not change what the gate enforces until it is re-installed.
- **Decision logic.**
  1. Write gate: a full-content write to the contracts directory is parsed and validated before it
     lands; invalid JSON, an unknown contract id or a schema or semantic failure is `deny`. An edit tool
     on a contract file is `deny` (a contract is rewritten whole).
  2. Read gate: a read of a path under the contracts directory (a file tool, or a read target that
     `shell_parse.py` recognizes) validates the file on disk first (cached by path, size and hash);
     invalid is `deny` (E-CONTRACT-INVALID-ON-READ): a contract is consumed only after it validates.
  3. Stop time: every contract the policy lists as expected for the role must exist and validate, else
     block.
  4. A free-text result is never a contract: parents consume the child's contract file by path through
     the read gate (CTL-17: artifacts travel by path).
- **State.** None besides the decision log; an optional cache table keyed by path, size and hash.
- **Fail-closed.** A missing or invalid schema, an unsupported keyword, an oversize or too deeply nested
  instance, a parse error, a recursion limit: block, and CLI `validate` reports invalid.
- **Unit tests.**
  - T14-01 a valid sample of each of H1 to H7 is accepted. T14-02 each sample mutated (missing required
    field, wrong enum, extra property, wrong type, bad pattern, an H3 score of 0.84) is rejected with
    its JSON path.
  - T14-03 a schema using an unsupported keyword is a schema error, never skipped. T14-04 an invalid
    contract read is denied; a valid one is silent.
  - T14-05 a full write of malformed JSON is denied; an edit of a contract file is denied.
  - T14-06 an oversize or deeply nested instance is rejected without a crash. T14-07 schema missing:
    deny.
  - T14-08 `lint-schemas` fails when one envelope differs. T14-09 semantic rules X1 to X6 each have a
    positive and a negative case.
  - T14-10 stop time: an expected contract missing blocks. T14-11 Windows path forms match the contracts
    directory. T14-12 `--json` output is ASCII and stable.
- **Where no hook can carry the control.** A message that reaches the model without a tool call cannot be
  gated: Claude Code Agent-tool subagents return free text (CC-17) and Antigravity app results are
  free-form (AG-20). The rule that parents read only contract files is an instruction (INSTRUCTED); the
  read gate enforces that a contract file, once read, was valid.

### 4.13 ctl19_version_floor.py (CTL-19)

- **Binding.** Claude Code has the managed key `requiredMinimumVersion` (CC-05; its behaviour is unread,
  OI-15) and no session-start event in the register (OI-04), so the hook runs on the first PreToolUse of a
  session and on SubagentStart. Antigravity: the first PreToolUse. For headless and unattended runs the
  launcher calls `ctl19_version_floor.py preflight` before the session starts, which is the real session
  start for those runs.
- **Input.** The engine version found by the methods of 6.2, `version-floors.json` and the session key.
- **Subcommands.** `hook`, `check` (CLI: print the discovered version, the floor and the verdict; exit 0 or
  1) and `preflight` (the install check of section 6.3).
- **Decision logic (hook).** Session key from the run identity. A cached verdict for the key is reused (a
  fixed time-to-live applies when no session id exists). Otherwise discover the engine version (6.2),
  compare it numerically, component by component, with the floor for the harness and surface in
  `version-floors.json`, and cache the verdict. Below the floor: `deny` every call of the session with the
  floor and the mechanism that sets it (E-FLOOR) and write a stop record (status `refused`). Unknown
  version: `deny` (E-VERSION-UNKNOWN). Above the verified ceiling: pass and write a `reverify_due` row
  (D-07); `check --ceiling refuse` refuses it instead (OI-27).
- **State.** `engine_cache(session_key, harness, surface, version, verdict, ts)` and `reverify`.
- **Fail-closed.** A discovery failure, an unparseable version, a missing or invalid floor table, a timeout:
  block.
- **Unit tests.**
  - T19-01 version equal to the floor passes. T19-02 one patch below: deny, the floor named.
  - T19-03 numeric comparison: `2.1.9` is below `2.1.10`. T19-04 an empty or unparseable version: deny.
  - T19-05 above the ceiling: pass and a `reverify` row; with `--ceiling refuse`: deny.
  - T19-06 each discovery source failing (binary missing, transcript absent, version resource unreadable):
    deny. T19-07 a cache hit does not rediscover; an expired entry does.
  - T19-08 an invalid floor table: deny. T19-09 `check --json` exits 0 or 1 with stable ASCII JSON.
  - T19-10 `preflight` detects a missing install manifest and a hash that differs from the repository.
  - T19-11 a four-part Antigravity version (`2.19.1.0`) is reduced to `2.19.1`. T19-12 an unidentified
    surface applies the stricter outcome across the installed engines.
- **Where no hook can carry the control.** There is no session-start event for Claude Code in the register,
  so a session whose first action is not a tool call is not checked (it cannot change anything). A hook cannot
  prove its own presence: the preflight does.

### 4.14 Where a harness gives no hook that can carry a control

State and log integrity first, because every row below leans on it. The agent runs as the same operating
system user as the hooks, so any file a hook can write an agent's shell can write. The state directory sits
outside the repository and the worktrees, is listed among the CTL-01 protected paths (file-tool rules, and the
CC-54 redirect and `tee` checks), and in unattended WSL2 sessions lies outside the sandbox's write paths
(CTL-07). In supervised sessions a person watches. The decision log is hash-chained and each script offers
`--verify-log`; a deleted store looks like a new run (T04-09), which is why unattended runs need the sandbox.

| control | Claude Code | Antigravity | compensating |
|---|---|---|---|
| CTL-02 | the hook reads command text only on native Windows (F-24, F-16); the WSL2 sandbox limits domains, not methods | the same; the Windows sandbox is an opt-in preview (AG-31) | a person in supervised sessions; no push credential in the unattended environment (OI-24) |
| CTL-03 | the native tools field carries it (CC-12); the hook's agent identity needs a payload field or the launcher (OI-09); agent-level hooks are closed by allowManagedHooksOnly | tools outside the list are not stated as blocked (AG-11); a child's calls may not reach global hooks (OI-07); frontmatter hooks are not host-locked (F-23) | Phase 3 observation; a child-frontmatter hook as a second line, not a red-line carrier |
| CTL-04 | no register claim lets a hook end a session (OI-03): the cap is a refusal; native on subagents and print mode | no native cap (AG-13): refusal only | the launcher ends the process on a stop record; `--print-timeout` (AG-41) |
| CTL-05 | no mid-run usage signal; native usd cap only in print mode (CC-45) | none (AG-45, AG-46) | time and spawn proxies |
| CTL-06 (host lock, not a script) | managed settings (D-20, CC-05, CC-31) | no host lock exists on AI Pro (F-23, AG-34); user-level files are shell-writable | the preflight hash check run outside the session; human review |
| CTL-09 | writes by an interpreter are invisible before they happen | the same | the tree check at stop; worktree isolation (CTL-16) |
| CTL-11 | Stop, SubagentStop and TaskCompleted can block (CC-63) | Stop is cut off after repeated blocks (AG-33); no SubagentStop or TaskCompleted equivalent in the register; app results are free-form (AG-20) | an escalated H5 and the consumer-side read gate (ctl14) |
| CTL-12 | no PostToolUse in the register; a loop with no tool call is invisible (CC-52) | PostToolUse exists (AG-32); a loop with no tool call is invisible | native maxTurns on Claude Code subagents |
| CTL-13 | native-rule refusals and a person's rejection fire no hook; only auto-mode denials fire PermissionDenied (CC-59) | no refusal event | memory of ctl refusals; the person sees native refusals in the interface |
| CTL-14 | Agent-tool subagents return free text (CC-17) | free-form results (AG-20); PostToolUse blocking unstated | the read gate on files; native --json-schema for headless runs (CC-46, AG-41) |
| CTL-19 | no session-start event in the register; the first PreToolUse stands in; requiredMinimumVersion behaviour unread (OI-15) | the first PreToolUse; the surface is unidentified for the shared hooks file (OI-13) | the launcher preflight |

### 4.15 Test method common to all hooks

Hooks fail closed or open at the process boundary (exit codes, uncaught exceptions, timeouts), so the tests
drive the real script as a subprocess with a real payload on stdin, as the harness would, through
`tests/hook_testkit.py` (run, capture exit code, stdout and stderr, time). Fault cases that need a
patched module run in-process against `hook_common.run_hook`. Payload fixtures are the ones Phase 3 W0
captures from each harness (OI-01); until then they are marked provisional and the Phase 3 acceptance
re-runs the suite on the captured ones. Tests run under the oldest supported interpreter (OI-21).

Common cases, run for every script (`tests/test_hook_common.py` plus a parametrized case in each
`test_hook_ctlNN.py`):

- TH-01 empty stdin: block. TH-02 stdin that is not JSON: block. TH-03 JSON of the wrong shape (array,
  null, required field missing): block. TH-04 input over the cap: block.
- TH-05 a handler that raises, including SystemExit, MemoryError and RecursionError: block.
- TH-06 a handler that outlives the deadline (a test process holding the state lock): the block is emitted
  once and the process ends inside deadline plus slack.
- TH-07 install policy, agent policy, a table or a schema missing, invalid or of an unknown version: block.
- TH-08 a locked or corrupt state store: block.
- TH-09 non-ASCII text in the payload with a cp1252 stdout: no UnicodeEncodeError, exit code 0 or 2.
- TH-10 an unknown command-line flag: block on Claude Code (exit 2) and a deny encoding on Antigravity.
- TH-11 no stdout in the corpus contains an allow decision (R-H6).
- TH-12 over a fuzz corpus (truncated JSON, random bytes, JSON nested 10000 deep, huge strings) the exit
  code is always 0 or 2 and no traceback appears (an exit 1 would proceed).
- TH-13 a working directory outside every governed root: silent exit 0 and no state written; no working
  directory: block.
- TH-14 a decision-log append failure: block.

### 4.16 Hook-only open items (moved from section 9)

These items matter only if a hook is ever adopted, which would need a new owner decision. The last
column is the first draft's plan.

| id | item | default used by the first-draft design | resolved in |
|---|---|---|---|
| OI-01 | The stdin payload of each hook event on each harness: field names for event, tool, tool input, session id, agent id, working directory, transcript path and permission mode | adapters in `hook_common.py` map logical fields; fixtures are provisional | Phase 3 W0 capture probe |
| OI-02 | The wire format of decisions: the Claude Code decision object (ask, defer) and every Antigravity decision and exit-code convention | exit 2 blocks on Claude Code (CC-33); a per-harness encoder; no hook is relied on before its block is observed | Phase 3 W0 |
| OI-03 | No register claim gives a hook a way to end a session or a turn | the caps refuse every later call and write a stop record | Phase 3 W0 reads the hook reference; DQ-08 |
| OI-04 | The register names eight Claude Code hook events of the 33 in the schema (CC-22); SessionStart and PostToolUse would improve CTL-19 and CTL-12 | bind only the eight | a register extension by an R4 read of the bundled schema (S-L10) |
| OI-05 | The shell that runs hook commands on native Windows and the interpreter name there; a missing interpreter proceeds | exit-2 wrapper on WSL2 only; `preflight` checks the interpreter | Phase 3 W0 |
| OI-06 | The Claude Code hook timeout setting and its default | the script deadline sits below any timeout; an explicit timeout once the key is read | Phase 3 W0 |
| OI-07 | Antigravity hook behaviours: precedence among hooks.json, agy settings and frontmatter; whether hooks hold under Turbo, always-proceed and the skip flag; whether a child's calls reach global hooks; whether an ask is soft-denied headless (AG-42) and whether a Claude Code hook ask survives auto mode | deny in unattended installs; the global and agy files carry the same entries | Phase 3 observation |
| OI-09 | The calling agent's identity in a hook payload, on both harnesses, and whether a hook process inherits the launcher's environment (`AGENTIC_AGENT`, `AGENTIC_RUN_ID`), which no claim states | launcher variable `AGENTIC_AGENT`; unknown identity blocks in unattended installs | Phase 3 W0 |
| OI-18 | The approval record is authentic only if D-21 holds and its file cannot be written by an agent; a shell write outside a sandbox can forge it | `approve` is a gated command; the store is a protected path; T09-10 records the residual | Phase 3 design review with the owner |
| OI-24 | Proposal: an unattended environment with no credential able to push or publish; not adopted, because D-23 rules out a credential ban | a recommendation only | owner |
| OI-25 | The ratio of PreToolUse events to model turns | the hook count is a conservative ceiling | Phase 3 measurement; possibly a `limits.max_steps` |
| OI-26 | Slow success checks and the launcher's check-run record; the launcher itself is not designed | slow checks are verified from a record | Phase 4 |
| OI-29 | The BSP engine's headless workers run under the hub root, a governed root; unattended with no identity refuses every non-read tool | not decided: exclude `.claude/worktrees` from the governed roots, or give the launcher an identity | owner |
| OI-32 | Hook overhead: up to nine processes per tool call | measured in Phase 3; an in-process dispatcher held back | Phase 3; Phase 5 |
