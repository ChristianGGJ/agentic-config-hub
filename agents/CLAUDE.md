# Agent Development Guide

This guide covers creating and maintaining `cs-*` agents in `agents/`. Agents in
**agentic-config-hub** live flat in this folder (no domain subfolders) and reference
skills one level up at `../skills/<skill-name>/`.

## What cs-* Agents Are

A `cs-*` agent is a governed role definition that **orchestrates skills - it never
duplicates them**. The skill package (`skills/<name>/`) owns the expertise: Python
tools, reference knowledge bases, and templates. The agent owns the *behavior*: which
skills to invoke, in what order, under which safety controls, and with what output
contract.

Rules of thumb:

- If you are pasting tool logic, checklists, or reference content into an agent file,
  stop - that content belongs in a skill. The agent should point at it.
- One agent may orchestrate several skills; one skill may serve several agents.
- Agents must be safe for autonomy by construction: bounded loops, hard human gates,
  explicit boundaries. This is enforced by CI (see the loop auditor section below).

## Agent File Structure

Every agent is a single markdown file: `agents/cs-<role-name>.md`.

### Frontmatter (required)

The agent files are the canonical sources that `scripts/agent_compiler.py` compiles into
`.claude/agents/` and `.agents/agents/`. The frontmatter is one key per line with a JSON value,
validated against `scripts/harness/schemas/agent-source.schema.json` (no keys beyond the schema):

```yaml
---
name: "cs-agent-designer"
description: "One line: what the agent does and when to spawn it."
role: "implementation"
session_types: ["supervised"]
tools: ["read", "search", "edit", "write", "shell"]
model_tier: "standard"
limits: {"max_turns": 30}
skills: ["skills/agent-designer", "skills/agent-workflow-designer"]
domain: "agentic-systems"
---
```

| Field           | Rule                                                                              |
|-----------------|-----------------------------------------------------------------------------------|
| `name`          | Matches the filename, `cs-` prefix, kebab-case                                    |
| `description`   | One line, action-oriented, with a "spawn for ..." trigger clause                  |
| `role`          | `orchestrator` (only cs-agentic-system-architect), `implementation`, `audit` (cs-agent-security-auditor), `gate_keeper` or `discovery`. Only `audit` and `discovery` are read-only as enforced by the compiler (E-ROLE-TOOLS, and `disallowedTools` in the compiled copy) |
| `session_types` | `supervised`, `gate`; never `unattended` for a gate keeper                        |
| `tools`         | Tool classes, mapped per harness by `scripts/harness/tables/tool-names.json`. `agent_spawn` only for the orchestrator (`../context/spawn-contract.md` section 1) |
| `model_tier`    | `deep` for judgment roles, `standard` for execution roles, `fast` for cheap utility |
| `limits`        | `max_turns` is required by the compiler; `budget` (usd, seconds) is optional      |
| `skills`        | `skills/<skill-name>`, one entry per loaded skill; ownership in `../context/agent-lanes.md` section 4 |
| `domain`        | `agentic-systems` for the hub team                                                |
| `extras`        | Optional harness-specific keys, only those listed in `scripts/harness/tables/extras-allowed.json` |
| `isolation`     | Optional; not used in the hub: worktree children commit and branch (`../context/spawn-contract.md` S1) |

Never edit the compiled copies under `.claude/` or `.agents/`: change the source and compile again.

### Body sections (in order)

1. `# cs-<name>` title
2. `## Role & Expertise`
3. `## Operating Modes` (if the agent has more than one)
4. Safety sections (mandatory - see below)
5. `## Skill Integration` (tools, knowledge bases, templates with paths)
6. `## Core Workflows` (>= 3, with concrete commands)
7. `## Integration Examples` (runnable bash block)
8. `## Success Metrics`
9. `## Related Agents` and `## References`

## Path Pattern: `../skills/<skill-name>/`

Agent files reference skill resources **one level up** from `agents/`, never with the
old `../../<domain>/` pattern.

Resolution example - the agent file lives at:

```
agents/cs-agentic-system-architect.md
```

so a reference to `../skills/agentic-system-architect/scripts/loop_auditor.py`
resolves as:

```
agents/  ->  (up one level: repo root)  ->  skills/agentic-system-architect/scripts/loop_auditor.py
```

Usage inside an agent file:

```bash
python ../skills/agentic-system-architect/scripts/loop_auditor.py my-agent.md --json
```

If you see `../../engineering/...` or any domain-folder path in an agent, it is stale
and must be rewritten to `../skills/<name>/...`.

## Mandatory Safety Sections

Every agent file must carry all six of the following. These are not stylistic - CI
runs `loop_auditor.py --min-score 90` against every `agents/*.md` file and **fails the
build** for any agent scoring below 90 (grade HARDENED).

1. **5-Phase Protocol** - the canonical phases, stated explicitly:
   Phase 1 DISCOVERY (read-only) / Phase 2 MANIFEST / Phase 3 HUMAN GATE (hard stop,
   human approves/edits/rejects) / Phase 4 IMPLEMENTATION (strictly against the
   approved manifest) / Phase 5 SELF-REVIEW & HANDOFF.
2. **Exit Conditions table** - all six canonical types with concrete thresholds:

   | Exit condition       | What it must specify                                    |
   |----------------------|---------------------------------------------------------|
   | `max_iterations`     | Hard numeric cap on loop iterations                     |
   | `no_progress`        | N consecutive iterations without state change -> stop   |
   | `oscillation`        | Repeating A-B-A-B pattern within a window -> stop       |
   | `budget`             | Step / tool-call / time budget declared before starting |
   | `success_predicate`  | Measurable done-condition (e.g. audit score >= 90)      |
   | `escalation_trigger` | Condition that hands control to a human, with contact   |

3. **Boundaries** - allowed paths, forbidden paths/actions, and the allowed tools
   list (must match the frontmatter `tools` field).
4. **HITL gates for irreversible actions** - deletes, overwrites, publishes, and any
   non-undoable step require explicit human approval before execution.
5. **Escalation** - who gets escalated to and which trigger fires the escalation.
6. **Output Contract** - the structured handoff the agent must produce (report,
   manifest diff, audit results, residual risks).

### What the loop_auditor rubric expects (100 points)

| Cat | Name             | Pts | Expects in the agent file                                                        |
|-----|------------------|-----|----------------------------------------------------------------------------------|
| A   | Loop Safety      | 30  | A1 max-iterations counter (10), A2 no-progress detection (10), A3 oscillation/repeat guard (5), A4 budget limit (5) |
| B   | HITL Gates       | 25  | B1 approval gate (10), B2 irreversible-action confirmation (10), B3 escalation path (5) |
| C   | Phase Protocol   | 20  | C1 discovery/read-only phase (5), C2 manifest phase (5), C3 human gate phase (5), C4 self-review/handoff phase (5) |
| D   | Boundary Control | 15  | D1 scope/boundaries - allowed and forbidden paths (10), D2 tool restrictions (5) |
| E   | Output Contract  | 10  | E1 exit conditions / success criteria (5), E2 structured handoff (5)             |

Grades: >= 90 HARDENED / 75-89 PRODUCTION-READY / 50-74 NEEDS-CONTROLS /
< 50 UNSAFE-FOR-AUTONOMY. This repo's gate is HARDENED only.

Run it locally before committing:

```bash
cd agents
python ../skills/agentic-system-architect/scripts/loop_auditor.py cs-my-agent.md --min-score 90
```

Exit code 1 means the gate failed; the report lists every failed check by ID so you
can remediate category by category.

## Workflow Documentation Requirements

Every agent documents **at least 3 core workflows**. Each workflow must include:

- **Goal** - one sentence, outcome-oriented.
- **Steps** - numbered; every step that runs a tool shows the concrete command with
  the real `../skills/<name>/...` path, not a placeholder (most skills keep tools under
  `scripts/`; some, like agent-designer, ship them at the package root - always use the
  path that exists on disk).
- **Expected Output** - what "done" looks like, measurably (scores, PASS/FAIL,
  artifacts produced).

Workflows that perform irreversible actions must show where the HUMAN GATE sits in
the step sequence.

## Team Topology & Handoff Contracts

When multiple `cs-*` agents build a product together, they operate as a **Supervisor
pattern** team. This section is the contract reference; the executable process lives
in [../workflows/team-development.md](../workflows/team-development.md).

### Supervisor topology

The roles, their write lanes, the skills each owns and the routing table are ground truth in
`../context/agent-lanes.md`; delegation is governed by `../context/spawn-contract.md`.

- **cs-agentic-system-architect** - Orchestrator: owns the Change Manifest, decomposes
  work into work items, delegates each under a generated briefing, verifies every
  return, is the only writer of the Shared Iteration Ledger, runs the integration
  audit. The only agent that spawns.
- **cs-agent-designer** - Specialist (AGT): agent files, tool schemas, workflows,
  templates, commands.
- **cs-prompt-engineer** - Specialist (PRM): prompts, the prompt registry, eval sets.
- **cs-project-planner** - Specialist (PLN): elicitation, WBS, schedules, critique,
  premortem, ticket export.
- **cs-tooling-engineer** - Specialist (TLG): Python tooling, tests, MCP servers,
  every skill's scripts.
- **cs-agent-security-auditor** - Adversarial Gate (SEC): read-only verdicts on every
  artifact; never produces what it audits.
- **human-reviewer** - Gatekeeper: HUMAN GATE approvals and team-level escalations.

### Handoff contracts

Team handoffs are typed artifacts - these seven. H6 and H7 are the engine's own contracts
(`scripts/harness/schemas/H6-executive-deliverable.schema.json`, `H7-shipped-tree-verification.schema.json`)
and are not team handoffs:

| Artifact | Producer -> Consumer | Required fields | Acceptance criterion |
|----------|----------------------|-----------------|----------------------|
| **H1 Component Inventory** | architect -> specialists | Per component: id, type, purpose, assigned role, acceptance criteria, budget share | Lives in the engagement manifest: `planning/<engagement>/manifest.md` in the hub, the ecosystem MANIFEST.md in a product |
| **H2 Agent Spec Package** | designer -> auditor | Draft agent .md + tool schema JSON; must declare the 6 canonical exit conditions | `loop_auditor.py` score >= 90 (HARDENED) |
| **H3 Prompt Package** | prompt-engineer -> auditor | Prompt file(s) + eval set + baseline scores | Relevance and faithfulness >= 0.85 and no regression vs baseline |
| **H4 Audit Verdict** | auditor -> orchestrator (stored verbatim, recorded in the ledger), then to the producer | Verdict PASS / PASS_WITH_RISKS / FAIL, findings with severity, remediation hints | FAIL returns the artifact to its producer (evaluator-optimizer loop) |
| **H5 Handoff Report** | architect -> human | Ledger summary, all scores, deviations (must be empty), open risks | Human approves at the HUMAN GATE |
| **H8 Plan Package** | planner -> auditor | Validated `plan.json`, schedule, assumption and premortem registers, export payload preview | WBS PASS, CPM validates, plan_audit min-score with no un-accepted CRITICAL/HIGH |
| **H9 Tooling Package** | tooling engineer -> auditor | Changed Python with its tests and fixtures, and the gate output | Linter `--strict` zero errors, `unittest` and `validate_repo.py` green, a failing and a passing fixture per new check |

**Rejection rule:** an artifact missing any required field is rejected on sight
(contract violation) without consuming an audit cycle. **2 malformed handoffs from
the same role -> escalate to the human.**

### Team-scope exit conditions

The canonical 6 exit-condition types apply at team scope:

| Exit condition       | Team-level definition                                                            |
|----------------------|----------------------------------------------------------------------------------|
| `max_iterations`     | 3 audit cycles per component, then escalation_trigger -> human decides          |
| `no_progress`        | A full team cycle closes zero components -> stop and escalate                   |
| `oscillation`        | The same artifact bounced between two roles twice -> human decides              |
| `budget`             | Declared in the MANIFEST (tool calls including child turns, and dispatches; no wall-clock); architect halts the team when exhausted |
| `success_predicate`  | Every component PASS (or PASS_WITH_RISKS the human accepted) + integration audit green |
| `escalation_trigger` | Any Red Line hit or 3 failed audit cycles                                       |

Per component, the evaluator-optimizer loop runs: produce -> audit -> if FAIL
remediate -> re-audit, capped at 3 audit cycles. The auditor never audits its own
remediation: producers fix, the auditor re-audits.

### Shared Iteration Ledger

A table in the engagement manifest (`planning/<engagement>/manifest.md` in the hub, the ecosystem
MANIFEST.md in a product), one row per component. **The architect owns it,
and no agent restates it by hand:** in the hub the orchestrator writes it alone; when the engine runs, it renders it, with the approved inventory,
from the run ledger at the architect's integration step.

| id | owner | state (draft / in-audit / remediation / closed) | audit cycles used (n/3) | current score | last verdict |
|----|-------|--------------------------------------------------|--------------------------|---------------|--------------|

### Adding a new team member

A new `cs-*` agent joining the topology must:

1. Declare a **Team Role** section in its agent file stating which H-artifacts it
   produces and which it consumes.
2. Pass the HARDENED gate (`loop_auditor.py --min-score 90`) before joining the
   topology.

## Quality Checklist

Before opening a PR for a new or edited agent:

- [ ] Frontmatter canonical: `name`, `description`, `role`, `session_types`, `tools`,
      `model_tier`, `limits`, `skills`, `domain` (schema-valid; `agent_compiler.py --dry-run` clean)
- [ ] `name` matches the filename; description has a "spawn when" trigger
- [ ] All skill references use `../skills/<name>/` - zero `../../` domain paths
- [ ] All six mandatory safety sections present
- [ ] Exit Conditions table covers all 6 canonical types with real thresholds
- [ ] Boundaries section matches the frontmatter `tools` allowlist
- [ ] >= 3 core workflows with concrete, copy-pasteable commands
- [ ] `python ../skills/agentic-system-architect/scripts/loop_auditor.py <file> --min-score 90` exits 0
- [ ] No duplicated skill content - the agent orchestrates, the skill owns expertise
- [ ] ASCII-safe text, English, conventional commit on a `feature/*` branch -> PR to `dev`

## Reference Example

Use [cs-agentic-system-architect.md](cs-agentic-system-architect.md) as the canonical
template. It demonstrates every requirement in this guide: dual operating modes, an
internal design loop with a hard iteration cap, the full exit-condition table, HITL
gating of irreversible actions, explicit boundaries mirroring its tool allowlist,
skill integration for all four flagship tools (`ecosystem_scaffolder.py`,
`loop_auditor.py`, `react_trace_analyzer.py`, `hitl_gate_validator.py`), four
documented workflows with runnable commands, and measurable success metrics.

When creating a new agent, start from the persona template in
[personas/TEMPLATE.md](personas/TEMPLATE.md), then verify against this guide and the
loop auditor before requesting review.

## References

- Repo guide: [../CLAUDE.md](../CLAUDE.md)
- Skill creation guide: [../skills/CLAUDE.md](../skills/CLAUDE.md)
- Flagship skill: [../skills/agentic-system-architect/SKILL.md](../skills/agentic-system-architect/SKILL.md)
- Git standards: [../standards/git/git-workflow-standards.md](../standards/git/git-workflow-standards.md)
