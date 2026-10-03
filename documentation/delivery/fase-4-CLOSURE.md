# Phase 4 - Closure Record

**Contract:** H5 Handoff Report (closure of the plan)
**From:** Universal Agentic System Architect session, 2026-09-25 to 2026-09-26
**Decision:** the owner closed the plan on 2026-09-26 by choosing "close + one bounded wave".
Antigravity and low-effort models were declared out of scope.
**Follows:** [`fase-4-HANDOFF.md`](fase-4-HANDOFF.md) and
[`fase-4-continuation-HANDOFF.md`](fase-4-continuation-HANDOFF.md)
**Repository state:** branch `feature/fase-3-control-plane`. At closure, 44 commits
were ahead of `main` and none had been pushed.

---

## 1. Why the plan closes here

Every live run of the control plane found defects, so continuing felt endless. The
data says otherwise. The last complete run (W4 stages 2 and 3, five dispatches) had
**zero failures, zero remediations and zero escalations**. Everything reported after it
is an improvement backlog, and none of it blocks the objective.

The plan also never declared an exit condition of its own. This repository requires
every loop to declare `success_predicate` and `budget`, and a multi-week improvement
loop had neither until W4. W4 declared one, and the predicate is met. This record
fires it.

## 2. Objective and verdict

The Phase 1 premise, paraphrased: our workflows define multi-agent orchestrations, but
no harness executes them as defined. Claude Code's Ultracode parallelises but ignores
our catalog, and Antigravity serialises. Find a way for even intermediate models at low
effort to follow our orchestration to the letter.

| Part of the objective | Verdict | Evidence |
|---|---|---|
| Execute a workflow as defined, with the repo's own agent catalog | **Met** (Claude Code) | W4: 8/8 steps of `team-development` with live agents compiled from `agents/` |
| Contracts, gates and exit conditions enforced by code, not by the model | **Met** | 30/30 typed criteria on the shipped tree; approvals bound to content; budget metered across runs |
| Parallel orchestration | **Capability met** | The engine fans out each frontier behind a barrier. Design and prompts ran in parallel in Phase 4 and contradicted each other, so `team-development` now sequences them on purpose |
| Intermediate models | **Partly met** | The designer, prompt engineer and auditor ran on `claude-sonnet-5` and met their contracts at the first attempt |
| Low-effort models (Haiku tier, low thinking) | **Out of scope** | Not measured. A separate plan if ever needed |
| Antigravity | **Out of scope** | Only a dispatch plan is emitted; no executing adapter exists. A separate plan if ever needed |

## 3. Evidence

### W4, the live re-run of `pr-review-duo` (ledger `.workflow_w4.db`, git-ignored)

| Stage | Result | Dispatches | Cost |
|---|---|---|---|
| 1, 1b, 1c | H1 approved at the fourth human decision (three rejections, one of them a duplicate) | 5 | about $3.5 |
| 2 | exit 2 on `integrate`; H2 passed all 28 component criteria at the first attempt | 3 | $2.71 |
| 3 | exit 0, `success_predicate`, 8/8 steps | 2 | $2.88 |
| **Total** | | **10 of 15** | **about $9.1** |

- `integrate` was approved by the owner (approval #5). The approval binds the H2, H3
  and H4 checksums and accepts RISK-001 to RISK-006 by id.
- **H5 `deviations == []`.** The six accepted risks are carried as open risks, with
  OR-0 and OR-7 added as informational notes.
- **Independently verified on the promoted tree** `ecosystems/_local/pr-review-duo/`,
  not on the worker's copy:
  - 4/4 agent artifacts are identical to the audited H2;
  - 30/30 H1 criteria pass (28 component criteria, ENG-1 and ENG-2);
  - `loop_auditor` scores 100 on both agents;
  - all 8 files are ASCII.

  `MANIFEST.md` carries the engine-rendered inventory and ledger between its
  GENERATED markers.
- **The eight Phase 4 deviations:**
  - DEV-1 to DEV-6 are tied to H1 criteria that now pass on what shipped.
  - DEV-7 is closed by mechanism: the gate runs the approved criteria, and the ledger
    is rendered from data.
  - DEV-8 is closed by mechanism: assignments are checked for routability, and the
    budget is metered in dispatches.
- W1 was proven live: the integrator quoted the owner's decision, with approver, time
  and risk ids. It obeyed "not to be fixed in this integration" for RISK-002.

### W5, the bounded closing wave ($0, simulated)

Two gaps the W4 run exposed, each fixed with a test that failed first:

1. The rendered ledger reported `audit cycles used 0/3` beside a PASS_WITH_RISKS
   verdict. Only rejections and resolutions reach `audit_feedback_log`, so a
   first-attempt acceptance left no row. It now counts as one cycle.
2. `integrate` was judged by engagement criteria it was never shown, because it does
   not take the H1 as an input, so that rejecting it cannot reopen the inventory. The
   engine now attaches those criteria, and only to the step that owes the H7. The
   Claude Code adapter renders them in the prompt.

Four new tests; 5/5 mutations killed (each fix disabled alone turns its test red).

### Gates at closure

| Gate | Result |
|---|---|
| `python -m unittest discover -s tests` | **320/320** |
| `python scripts/validate_repo.py` | PASS |
| `script_contract_linter.py scripts/ mcp_servers/ tests/ --strict --strict-warnings` | 0 errors, 0 warnings |
| `hitl_gate_validator.py workflows/team-development.md` | PASS |
| `loop_auditor.py agents/cs-*.md --min-score 90` | 5/5 pass |

## 4. Backlog, parked on demand

**Rule:** nothing below is worked on unless a real engagement needs it. None of it
blocks the objective. Reopening the plan to chase this list is the loop this record
closes.

| Item | Plane | Note |
|---|---|---|
| RISK-002: fence breakout in `comment_draft` | product | The fence must be longer than any backtick run in the value. First fix for a next `pr-review-duo` iteration |
| RISK-001, RISK-003 to RISK-006 | product | Accepted at the gate; see the ecosystem's `HANDOFF.md` |
| OR-7: criteria verify that a control is described, not that it works | hub | Needs behavioural checks, not more regexes |
| The retro relays the gates' claims instead of measuring | hub | With typed criteria, deviations are computable |
| `budget_allocation` is not metered | hub | The retro still reported "reserve intact" |
| Audit cycles after an audit-driven reopen may under-count | hub | W5 covers first-attempt acceptance only |
| USD metering | hub | `total_cost_usd` is present in the CLI result |
| Downstream steps are not reopened by a new approved H1 | hub | |
| Spec rule 6.3.2 (no self-approval) | hub | Unimplemented |
| A `--resume` after a refusal re-asks under the same approval | hub | |
| `RunReport.as_dict()` omits events; `result.json` is overwritten per attempt | hub | Observability |
| Spanish fragments below C8's threshold | hub | ContractValidator messages, `agent_compiler.py` output |
| No way to scope a check to a JSON subtree (AC1.17) | hub | A `lacks_keys` operation |

## 5. Where things live

- Promoted ecosystem: `ecosystems/_local/pr-review-duo/` (git-ignored).
- Live ledger: `.workflow_w4.db` (git-ignored). Only ever read a copy.
- Run reports and scratch tools: `ecosystems/_local/pr-review-duo.w4-workbench/`.
- Evidence of earlier runs: `ecosystems/_local/pr-review-duo.bak-20260925/` and
  `.workflow_full.db`. Do not delete them.
- The engine's worktrees were purged on 2026-10-03. What they held that git cannot
  regenerate (each worker's `result.json` and `agent.stderr.log`, and both
  integrations' raw output) is archived in the workbench's `evidence/worktrees/`.
  The agents' transcripts remain under `~/.claude/projects/`.

## 6. Deviations in this session's own work

1. The stage 2 and stage 3 reports were written to the workbench's `runs/` and not to
   the repository root the continuation handoff named, because a root
   `w4_stage2.json` is not git-ignored. Reported before the run.

## 7. What remains, and who decides

Each of these steps waits for the owner's explicit order:

- commit the W5 fix and these three delivery documents;
- push the branch; until then the work exists on one machine only;
- open a pull request to `main` (the repository has no `dev` branch).

*End of the Phase 4 closure record.*
