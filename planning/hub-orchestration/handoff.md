# Hub orchestration - Handoff report (H5)

| Field | Value |
|---|---|
| Engagement | hub-orchestration: the Al-Tiket delegation standard adopted in the hub's development plane |
| Closed | 2026-10-16 (local, UTC-6), closing option A approved by the owner |
| Record | `planning/hub-orchestration/manifest.md` (decisions D-1 to D-19, deviations DV-1 to DV-8, ledger, dispositions sections 8-14) |
| Commits | None. Every commit is the owner's, each on its own order (section 8) |

## 1. Summary

The hub now delegates the way Al-Tiket does. One orchestrator (`cs-agentic-system-architect`, the
only agent with the spawn tool) turns approved work into work items with specs, assigns each to the
role that owns it (`context/agent-lanes.md`), briefs the child with a generated and audited prompt
(`skills/subagent-briefing/`), fixes the child's tool set at dispatch, snapshots git, validates the
child's return envelope, re-runs the acceptance command itself and sends every artifact to a
read-only auditor before the ledger changes. Four real items were delegated this way in W4; each
touched exactly its scope and each acceptance was re-run by the parent.

## 2. Gates held

| Gate | Owner's words | Decisions |
|---|---|---|
| Manifest | "ok procede" | D-1 to D-7 |
| Amendment after HUB-SEC-001 | "ok procede" | E1-E3, D-8 to D-10 |
| W1 | "si procede" | D-1a, D-9a, D-11, D-12 |
| W2 | "si procede" | D-13 to D-15 |
| W3 escalation (cycle 2) | "ok procede" | D-16 to D-18 |
| W3 escalation (cycle 3) | "ok A" | D-19 |
| W4 plan (incl. removal HUB-ARC-002) | "ok procede" | - |
| W4 regression (DV-8) | "ok procede" | HUB-TLG-002, HUB-SEC-010 |
| Closing | "A" | HUB-AGT-002; the rest to backlog |

## 3. Delivered

| Area | Files |
|---|---|
| Ground truth | `context/spawn-contract.md` 1.1.0, `context/agent-lanes.md` 1.1.0, `context/boundaries.md` 1.3.0 (F12), `context/README.md` 1.1.0, `AGENTS.md`, `CLAUDE.md` (import, git-procedure line, counts), `.gitignore` (`.rollback/`) |
| Agents | `agents/cs-agentic-system-architect.md` (orchestrator), `cs-agent-designer.md`, `cs-prompt-engineer.md`, `cs-project-planner.md`, `cs-agent-security-auditor.md` (role `audit`, read-only), `cs-tooling-engineer.md` (new), `agents/CLAUDE.md` |
| Skill | `skills/subagent-briefing/` (builder, prompt auditor SB1-SB15, envelope validator ENV001-ENV010, config, schema, fixtures, reference), `tests/test_subagent_briefing.py` (29 tests) |
| Registration | `.claude/agents/` and `.agents/agents/` (6 compiled agents each), `.claude/skills/` and `.agents/skills/` (40 skills each), `.claude/settings.json` (8 ask, 2 deny), 5 hand-written registrations removed |
| Delegated (W4) | `workflows/team-development.md` (HUB-AGT-001, HUB-AGT-002), `skills/CLAUDE.md` catalog row (HUB-AGT-001), `scripts/validate_repo.py` and `tests/test_validate_repo_registration.py` (HUB-TLG-001), `tests/test_agent_compiler.py` (HUB-TLG-002) |
| Other | `templates/work-item-spec.md`, `README.md` counts, `planning/hub-orchestration/**` (manifest, 14 specs, audit briefs and verdicts, acceptance checks, compile report, this report) |

## 4. Verification

| Check | Result |
|---|---|
| `loop_auditor.py` on the 6 agents | 100 HARDENED each (a vocabulary score; the audits found what it cannot see) |
| `hitl_gate_validator.py` on `workflows/team-development.md` | PASS |
| `scripts/validate_repo.py` (now with registration drift and spawn-tool checks) | PASS |
| `python -m unittest discover -s tests` | OK |
| `agent_compiler.py --check` | 0 errors, 0 drift |
| Independent audits | 10 verdicts (HUB-SEC-001 to 010): W1 PASS_WITH_RISKS at 3/3, W2 PASS_WITH_RISKS at 3/3, W3 FAIL at 3/3 then closed by D-19, W4 PASS_WITH_RISKS |

Delegations (headless, `--tools` fixed, git denied, snapshot verified, envelope validated, acceptance
re-run by the parent):

| Item | Role | Turns | USD | Result |
|---|---|---|---|---|
| HUB-AGT-001 | cs-agent-designer | 19 | 0.25 | PASS |
| HUB-TLG-001 | cs-tooling-engineer | 32 | 0.38 | PASS after HUB-TLG-002 (the child reported its A4 FAIL honestly) |
| HUB-TLG-002 | cs-tooling-engineer | 13 | 0.16 | PASS |
| HUB-AGT-002 | cs-agent-designer | 7 | 0.13 | PASS (acceptance re-run; no re-audit, option A) |

## 5. Budget

About 525 of 560 tool calls (main thread plus child turns, metered from the session transcript and
each dispatch's `num_turns`) and 14 of 20 dispatches. Raised twice by the owner (220 -> 480 -> 560).
The ten audits cost about USD 19; the four writing children about USD 0.92.

## 6. Deviations (all disclosed at gates)

DV-1 rollback taken before W1; DV-2 first audit hand-briefed without a spec; DV-3 extra prose line in
`CLAUDE.md`; DV-4 `agents/CLAUDE.md` frontmatter docs rewritten; DV-5 `agenthub` loaded by no agent;
DV-6 five early audits dispatched with 21 tools (accepted); DV-7 a W2 regression of
`test_ledger_and_budget` found in W3 (fixed); DV-8 the approved removal broke `test_ta12` (fixed by
HUB-TLG-002).

## 7. Open risks and backlog

Not blocking; each has an owner. None is offered as the default next step.

| id | Item | Owner |
|---|---|---|
| C10-01 | `settings.json` covers fewer git writes than S1 (stash, branch, checkout, clean, worktree, `gh pr`), not PowerShell, not `settings.local.json`. Decide the scope; the owner prefers minimal rules | owner decision, then orchestrator |
| C10-03 | `validate_repo.py`: a dead copy branch and an untested "only the report is missing" excuse in the registration check | cs-tooling-engineer |
| C10-04 | SB13 misses `gh api --method=POST`, `gh api -f`, `gh pr checkout`, quoted `-C`, `git subtree`, `git lfs push` | cs-tooling-engineer |
| C10-05 | SB15 compares the spec with the first work-item id in the prompt, not the Work item row | cs-tooling-engineer |
| C10-06 | `validate_repo.py` does not flag compiled agents with no source, nor cross-check the spawn holder against the spawn table | cs-tooling-engineer |
| C9-07 (b) | The envelope lane check is skipped when the lanes source is unreadable | cs-tooling-engineer |
| D-16 residual | Prose instructions (paraphrased git writes, prose edits outside the grant) are not detected by the auditor; the dispatch tool set, the lane, the git snapshot and the human gate cover them | accepted |
| DV-6 | Five early audits could have used workflow, worktree, cron or remote-trigger tools; nothing in git shows they did | accepted |
| 8.3 names | Whether short names are enabled on C: was not read (`fsutil` needs administrator rights); the tools refuse 8.3 segments anyway | owner, optional |
| Lane wording | `context/agent-lanes.md` grants "every `*.py` file under `skills/`" in prose, which the builder cannot read; a glob `skills/**/*.py` would make it grantable | next gated context edit |

## 8. Awaiting a human order (NOT executed)

Proposed atomic commits, on a feature branch from `main` (this repository has no `dev`). Each needs
its own order. Prior uncommitted work outside this engagement (`scripts/agent_compiler.py`,
`scripts/contract_check.py`, `scripts/engine_preflight.py`, `scripts/harness/`, `prompts/`,
`planning/harness-native-standards/`, and the tests that came with them) is not part of these.

1. `feat(context): add the spawn contract and agent lanes for delegated work` - `context/spawn-contract.md`, `context/agent-lanes.md`, `context/boundaries.md`, `context/README.md`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`, `templates/work-item-spec.md`
2. `feat(agents): make the architect the sole orchestrator and add cs-tooling-engineer` - `agents/*.md`
3. `feat(skills): add subagent-briefing (generated briefs, prompt audit, envelope validation)` - `skills/subagent-briefing/**`, `tests/test_subagent_briefing.py`, `skills/CLAUDE.md`
4. `feat(scripts): validate_repo checks registration drift and the spawn tool` - `scripts/validate_repo.py`, `tests/test_validate_repo_registration.py` (and `tests/test_agent_compiler.py` if committed with its prior work)
5. `chore(registration): compile the cs-* agents and skills for both harnesses` - `.claude/agents/**`, `.claude/skills/**`, `.agents/**`, `.claude/settings.json`, and the deletion of the hand-written registrations
6. `docs(workflows): the delegation loop in the team workflow` - `workflows/team-development.md`, `README.md`
7. `docs(planning): hub-orchestration engagement record` - `planning/hub-orchestration/**`

Also the owner's: whether the deleted `.gemini/compiled_subagents.json` (a retired output, deleted
before this engagement) is committed as deleted or restored.

## 9. Rollback

`.rollback/hub-orchestration-pre-2026-10-16.tar.gz` restores `agents/`, `.claude/agents/`, `CLAUDE.md`,
`context/`, `workflows/team-development.md`, `scripts/validate_repo.py` and `templates/` as they were
before the engagement (restore-tested). Item backups: `.rollback/HUB-TLG-002-test_agent_compiler.py.bak`,
`.rollback/HUB-AGT-002-team-development.md.bak`. New files are removed by deleting them. Nothing was
committed, so no history needs reverting.

## 10. How to run the next engagement

Start a session as the orchestrator (`claude --agent cs-agentic-system-architect`, which now has the
`Agent` tool, or paste the persona), keep `.claude/settings.json`, and follow
`workflows/team-development.md`. While `agent_compiler.py --check` exits 0, the interactive `Agent`
route uses the compiled tool sets; otherwise dispatch headless with `--tools`.
