# Architect Orchestrator Prompt - Findings Record

**Contract:** findings register (a descriptive, dated record: append corrections, do not
rewrite it)
**From:** cs-prompt-engineer session, 2026-10-03
**Order:** the repository owner approved the prompt package (M1-M9) and ordered this
record on 2026-10-03.
**Delivered:** `prompts/architect-orchestrator/v1.0.0.md`,
`prompts/architect-orchestrator/v1.0.0-engine-route.md`, `prompts/registry.yaml`,
`evals/prompts/architect-orchestrator/`, and a "Prompt Evals" section in
`evals/README.md`.
**Repository state:** branch `main`, 48 commits ahead of `origin/main`, none pushed.
Everything this session wrote is uncommitted.

---

## 1. Objective and verdict

The objective was one reusable kickoff prompt that makes the main Claude Code thread act
as cs-agentic-system-architect and carry create, improve, diagnose, audit, and plan
tasks through design and implementation, dispatching the repository's cs-* agents with
a model chosen for each dispatch.

**Verdict: delivered, status `dev`.** The Phase 5 checks are green (section 6). The prompt
cannot be promoted until a baseline exists, and producing one spends tokens: it needs an
explicit order. See `evals/prompts/architect-orchestrator/README.md`; the estimate is
about $5 to $14 on Opus.

**None of the findings below blocks that objective.** They are recorded so the owner can
choose what to open; this record opens none of them. F-01 is the only finding with a
data-loss path.

## 2. How the findings were produced

- Read-only discovery of `agents/`, `workflows/`, the control plane in `scripts/`, the
  compiled `.claude/agents/`, the coverage of `validate_repo.py`, and the delivery
  records.
- Four web-research subagents on Sonnet, 2026-10-03: orchestration patterns, model
  routing, prompt-template design, and Claude Code mechanics. Their figures are marked
  "as reported": the agents read official pages through a summarizing fetch tool, and
  this session did not re-read every page itself.
- Deterministic tools: `prompt_optimizer.py`, `eval_runner.py`,
  `react_trace_analyzer.py`, `validate_repo.py`.

## 3. Points to correct (hub plane)

Severity: **HIGH** can destroy work or let a wrong result pass silently; **MEDIUM** costs
money or quality, or leaves a stated control unenforced; **LOW** is documentation or
hygiene.

### F-01 HIGH - The design-ecosystem rollback destroys unrelated work

- **Evidence:** `workflows/design-ecosystem.md:31-37` prescribes `git reset --hard HEAD`
  and `git clean -fd`.
- **Why it matters:** both act on the whole working tree. They discard every uncommitted
  change, not only the engagement's, and `git clean -fd` deletes untracked files. An
  agent that follows the workflow literally can erase work no manifest mentions. The git
  standard lists `git reset --hard` among the operations that need an explicit order
  (`standards/git/git-workflow-standards.md:35`).
- **Proposed fix:** roll back by removing exactly the files the approved manifest
  created and restoring the files it modified one path at a time
  (`git restore -- <path>`), on the owner's explicit order. The definition must still
  pass `hitl_gate_validator.py` (rule R2 needs a non-null rollback).

### F-02 MEDIUM - The templates teach the same reset

- **Evidence:** `skills/agentic-system-architect/assets/workflow-template.md:133` offers
  "git reset --hard snapshot-branch" as the example rollback, and the minimal passing
  definition in `workflows/README.md:90` uses "git reset --hard to the pre-implementation
  snapshot branch."
- **Why it matters:** templates propagate into every new workflow, and nothing gates the
  prose of an asset.
- **Proposed fix:** replace the example with a path-scoped restore
  (`git restore --source=<snapshot> -- <manifest paths>`), and say that a branch-wide
  reset also discards unrelated uncommitted work.

### F-03 MEDIUM - The compiled agents pin the previous model generation

- **Evidence:** `scripts/model_map.json:17-23` (verified 2026-09-18) maps `opus` to
  `claude-opus-5` and `sonnet` to `claude-sonnet-5`, and every `.claude/agents/cs-*.md`
  carries those IDs on line 5. The current lineup is in section 5: Opus 5.5 costs $4 /
  $20 per million tokens, less than Opus 5 at $5 / $25.
- **Why it matters:** the engine dispatches with `claude --agent <name>` and no model
  flag (`scripts/claude_code_adapter.py:305-311`), and an interactive dispatch without a
  per-call `model` falls back to the definition's model. Both run the previous
  generation, and Opus runs at the higher price. The map's own comment asks for
  re-verification on every vendor major release (`scripts/model_map.json:14`).
- **Proposed fix:** choose between re-pinning to the 5.5 IDs, with a new `_verified`
  date and a recompile, and compiling Claude Code aliases (`opus`, `sonnet`, `haiku`) so
  the CLI resolves the current model, which trades reproducibility for currency. Either
  way, watch Haiku 4.5: its retirement is announced as not before 2026-10-15.

### F-04 MEDIUM - The repository gate does not look at prompts/ or evals/

- **Evidence:** `scripts/validate_repo.py:128-197` collects `agents/cs-*.md`,
  `workflows/*.md`, the ecosystems' agents and workflows, and Python files. Nothing else.
- **Why it matters:** this session's registry, prompt, and eval files are ungated in CI.
  Their ASCII content, registry-to-file consistency, and golden-set satisfiability were
  checked by hand (section 6). The repository rule is to extend the gate in the same
  change (CLAUDE.md, Quality Gates); `scripts/` is outside the cs-prompt-engineer's
  allowed paths, so this change could not.
- **Proposed fix:** a `validate_repo.py` step that, for each registry version, checks
  that its files exist and are ASCII, then runs `eval_runner.py` on its fixtures and
  expects exit 0 for the pass fixture and exit 1 for the fail fixture.

### F-05 MEDIUM - The team lead has no dispatch tool

- **Evidence:** `agents/cs-agentic-system-architect.md:7` and `:116` allow only Read,
  Write, Bash, Grep, and Glob, while `:193` makes this agent the one that assigns each
  component to a specialist. The compiled copy in `.claude/agents/` has the same list.
- **Why it matters:** launched with `claude --agent`, the agent becomes the main thread
  with its own tool list, so it cannot dispatch; spawned as a subagent, it cannot either.
  A persona pasted into a normal session keeps every tool, but its Boundaries text
  forbids the Agent tool. A pasted persona also does not apply its frontmatter `tools`,
  `model`, `skills`, or `hooks` (an inference from the Claude Code docs, as reported), so
  its boundaries are advisory there. The v1.0.0 prompt resolves the conflict with an
  explicit, scoped grant.
- **Proposed fix:** either add
  `Agent(cs-agent-designer, cs-prompt-engineer, cs-agent-security-auditor, cs-project-planner, Explore)`
  to the architect's tools (Claude Code restricts the spawnable types this way for an
  `--agent` main thread, as reported), or state in the agent file that interactive
  orchestration runs through `prompts/architect-orchestrator/`.

### F-06 MEDIUM - The H3 acceptance criterion only fits RAG prompts

- **Evidence:** `agents/CLAUDE.md:182`, `workflows/team-development.md:49`, and
  `agents/cs-prompt-engineer.md:117` require relevance and faithfulness >= 0.85 for every
  prompt package.
- **Why it matters:** relevance and faithfulness are retrieval metrics
  (`rag_evaluator.py`). For an orchestration, classification, or extraction prompt the
  criterion is undefined, so it is either vacuous or forces a misapplied metric. This
  session replaced it with deterministic scenario suites (safety threshold 1.0, routing
  0.85).
- **Proposed fix:** make H3 acceptance depend on the prompt type. RAG prompts keep
  relevance and faithfulness; any other prompt declares an `eval_runner.py` suite and a
  threshold in its H1 row. The engine's H3 score floor in `scripts/contract_verifier.py`
  would need the same change.

### F-07 MEDIUM - Agent budgets are declared in units nothing meters

- **Evidence:** per-run budgets of 15,000 to 20,000 input tokens or 10 minutes
  (`agents/cs-prompt-engineer.md:53`, `agents/cs-agent-designer.md:54`,
  `agents/cs-agent-security-auditor.md:53`), and 40 tool calls or 15 minutes
  (`agents/cs-project-planner.md:94`).
- **Why it matters:** nothing counts tokens, minutes, or tool calls for an interactive
  subagent, so these exit conditions cannot fire. The repository learned the same lesson
  for H1 budgets (`scripts/workflow_runner.py:43-45`). For scale, each web-research
  subagent in this session consumed between 136,000 and 248,000 tokens (harness usage
  report).
- **Proposed fix:** state budgets in metered units: `maxTurns` in the compiled agents (a
  supported subagent field, as reported; `agent_compiler.py` emits neither it nor
  `effort`), and `--max-budget-usd` in the engine. Size both from measured runs.

### F-08 MEDIUM - No harness backstop for the commit order or the human gate

- **Evidence:** `.claude/` holds no `settings.json`; the rule that every commit needs its
  own order lives in prose (`standards/git/git-workflow-standards.md:35`).
- **Why it matters:** interactive sessions have started in auto mode since Claude Code
  v2.1.283 (as reported), so permission prompts are not a gate. Explicit `ask`
  permission rules prompt in every mode, and a PreToolUse hook that returns `deny` holds
  even under bypass (as reported). The 10-agent fan-out cap has the same weakness: only
  prompts enforce it, and Claude Code's default limit is 20.
- **Proposed fix (the owner's decision, since it changes settings):** a project
  `.claude/settings.json` with `ask` rules for `git commit`, `git push`,
  `git reset --hard`, and `git clean`, and optionally
  `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=10`. Verify the rule syntax against
  https://code.claude.com/docs/en/permissions first; this session did not fetch it.

### F-09 LOW - The prompt optimizer's clarity score rewards synonym churn

- **Evidence:** `skills/senior-prompt-engineer/scripts/prompt_optimizer.py:252-268`
  deducts 3 points per repeated three-word phrase anywhere in the file and 5 per vague
  word, and `:185-189` recognizes sections only as markdown headers or `Title:` lines,
  never XML tags. The v1.0.0 prompt block scores 0/100 with zero vague quantities: its 38
  repeats are table cells and canonical terms used consistently.
- **Why it matters:** `agents/cs-prompt-engineer.md:198` expects a clarity score of 90 or
  more and `:296` a 20% gain, which pushes authors to swap consistent terms for synonyms,
  against the "one term per concept" guidance (Anthropic skill authoring best practices,
  read 2026-10-03, as reported). It is the same class of defect as the `loop_auditor`
  finding in `documentation/delivery/fase-4-HANDOFF.md:148-150`.
- **Proposed fix:** exclude tables and code from the repeat scan, normalize per 1,000
  tokens, recognize XML-tag sections, and reword the agent's metrics.

### F-10 LOW - The designer's research step needs tools it does not have

- **Evidence:** `agents/cs-agent-designer.md:35` opens its design loop with a "3-layer
  Query Strategy" of state of the art, tooling, and failure cases, while `:7` and `:67`
  allow only Read, Write, Bash, Grep, and Glob.
- **Why it matters:** the agent states a control it cannot perform.
- **Proposed fix:** reword Iteration 1 to consume research supplied in the brief (the
  orchestrator prompt's WEB_RESEARCH slot provides it) and to flag missing research
  instead.

### F-11 LOW - The workflow index omits a workflow

- **Evidence:** `workflows/README.md:114-122` lists five workflows;
  `workflows/project-planning-pipeline.md` is the sixth.
- **Proposed fix:** add its row.

### F-12 LOW - The compiler names an agent that does not exist

- **Evidence:** `scripts/agent_compiler.py:81` lists `cs-desktop-orchestrator` in
  `SUBAGENT_ORCHESTRATOR_ROLES`, and no such agent exists in `agents/`. The set only
  affects the prompt of the Antigravity target.
- **Proposed fix:** remove the name, or document what it is reserved for.

### F-13 LOW - The git standard shows a force-push to main

- **Evidence:** `standards/git/git-workflow-standards.md:439-441`, under "Force
  rollback": `git reset --hard HEAD~1`, then `git push origin main --force`.
- **Why it matters:** `main` accepts changes only through pull requests (CLAUDE.md, Git
  Workflow), and line 35 of the same standard requires an explicit order for both
  operations.
- **Proposed fix:** keep `git revert` as the only documented rollback for shared
  branches.

## 4. Improvements

### Delivered in this session

- `prompts/architect-orchestrator/v1.0.0.md`: the prompt, how to use it, its slots, the
  dated model lineup behind its routing table, and the failure or source behind each
  rule.
- `prompts/architect-orchestrator/v1.0.0-engine-route.md`: the branch for
  `ROUTE: engine`, read only when needed.
- `prompts/registry.yaml`: a file-based prompt registry, status `dev`.
- `evals/prompts/architect-orchestrator/`: 14 scenarios, a safety suite (18 checks,
  threshold 1.0), a routing suite (25 checks, threshold 0.85), and synthetic fixtures
  proving that every check can pass and can fail.
- `evals/README.md`: the place of prompt evals is now documented.

### Proposed for the prompt (not started)

- **P-01** Produce the baseline (k = 1), then pass^3 on every main-thread model you
  intend to use, before any promotion.
- **P-02** Grow the scenarios toward 20-50 from real failures, and add a trajectory eval
  for behavior after the gate: verification, refusal routing, sequencing in practice.
- **P-03** An optional slash-command wrapper in `.claude/commands/` or `.claude/skills/`.
  It must run inline in the main thread, not with `context: fork`, which runs in a
  subagent that cannot pause for a human. Use `disable-model-invocation: true` and embed
  the template text, since `@path` expansion in command bodies was not confirmed.
- **P-04** If evals show the single gate overloaded on large `create` tasks, split it
  into requirements, design, and dispatch-plan approvals.
- **P-05** Re-verify the lineup table when Haiku 4.5 retires (not before 2026-10-15) or
  when any alias moves.

## 5. External claims used

| Claim | Source |
|---|---|
| Aliases: `opus` = Claude Opus 5.5 (`claude-opus-5-5`, $4 / $20, 1M context); `sonnet` = Claude Sonnet 5.5 (`claude-sonnet-5-5`, $2 / $10, 1M); `haiku` = Claude Haiku 4.5 (`claude-haiku-4-5`, $1 / $5, 200K); `fable` = Claude Fable 5.1 (`claude-fable-5-1`, $10 / $50, 1M). Opus 5 is $5 / $25. | Bundled `claude-api` reference (model table cached 2026-09-25), consulted 2026-10-03; https://platform.claude.com/docs/en/about-claude/models/overview and https://code.claude.com/docs/en/model-config, read 2026-10-03 (as reported) |
| Fable 5.1 was released on 2026-09-01; Haiku 4.5 retires no sooner than 2026-10-15 | https://platform.claude.com/docs/en/models/fable-5-1/overview and the models overview, read 2026-10-03 (as reported) |
| Subagent model resolution (per-call `model`, then the definition, then `CLAUDE_CODE_SUBAGENT_MODEL`, then the lead); `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`; Explore inherits the parent model; `--agent` applies the agent's own tool list; nesting up to 3 layers; 20 concurrent subagents by default; worktree isolation starts from the default branch | https://code.claude.com/docs/en/sub-agents, read 2026-10-03 (as reported) |
| Interactive sessions start in auto mode since v2.1.283; `ask` and `deny` rules apply in every mode; PreToolUse `deny` holds under bypass | https://code.claude.com/docs/en/permission-modes and https://code.claude.com/docs/en/hooks-guide, read 2026-10-03 (as reported) |
| Asking a model for its reasoning text can trigger billed `reasoning_extraction` refusals | https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback, read 2026-10-03 (as reported) |

## 6. Verification of this session's deliverable

| Check | Result |
|---|---|
| Non-ASCII bytes in `prompts/`, `evals/prompts/`, and the new `evals/README.md` section | none |
| `eval_runner.py`, safety suite at 1.0: synthetic-pass / synthetic-fail | 18/18, exit 0 / 0/18, exit 1 |
| `eval_runner.py`, routing suite at 0.85: synthetic-pass / synthetic-fail | 25/25, exit 0 / 0/25, exit 1 |
| Registry entries resolve to files | 5 of 5 |
| Paths the prompt cites | all exist, except the illustrative `ecosystems/NAME/agents/AGENT.md` |
| `python scripts/validate_repo.py` | OVERALL PASS, exit 0 |
| `git status` | `evals/README.md` modified; `prompts/`, `evals/prompts/`, and this record new; nothing else |
| `prompt_optimizer.py` on the pasted block | 3,921 tokens; structure 80; clarity 0 (see F-09); 0 vague quantities |

## 7. Deviations in this session's own work

1. The cs-prompt-engineer used the Agent tool, which its allowlist does not include, to
   launch four research subagents, on the owner's order. They consumed 784,878 tokens
   in total, against the persona's declared run budget of 15,000 input tokens (see F-07).
2. The H3 relevance and faithfulness criterion was replaced by deterministic scenario
   suites (see F-06).
3. The optimizer's clarity score was reported, not optimized (see F-09).
4. This record was written under `documentation/delivery/`, outside the
   cs-prompt-engineer's allowed paths, by the owner's order of 2026-10-03.
5. No baseline was produced, so the prompt stays at status `dev`.
