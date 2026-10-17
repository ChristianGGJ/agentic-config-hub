# Hub orchestration backlog - Change Manifest

| Field | Value |
|---|---|
| Engagement | hub-orchestration-backlog (hub development plane): close the maintenance backlog of `planning/hub-orchestration/handoff.md` section 7 |
| Approved | 2026-10-16 (local, UTC-6), owner "ok procede": D-A (this manifest), D-B (HUB-CTX-001 included) |
| State | CLOSED 2026-10-17; see `handoff.md` |
| Commits | None. Every commit is the owner's, each on its own per-action order |
| Out of scope | C10-01 (settings.json scope, owner decision), commits, `.gemini/`, decision D-16 (literal commands only) stays |

## Rows

| Item | Owner | Files | Closes |
|---|---|---|---|
| HUB-CTX-001 | cs-agentic-system-architect (gated context row) | `context/agent-lanes.md` 1.2.0 | the prose grant "every `*.py` file under `skills/`" becomes the glob `skills/**/*.py` |
| HUB-TLG-003 | cs-tooling-engineer (delegated) | `scripts/validate_repo.py` (gated), `tests/test_validate_repo_registration.py` | C10-03, C10-06 |
| HUB-TLG-004 | cs-tooling-engineer (delegated) | `skills/subagent-briefing/scripts/spawn_prompt_auditor.py` (gated), `skills/subagent-briefing/scripts/handoff_envelope_validator.py` (gated), `skills/subagent-briefing/SKILL.md`, `skills/subagent-briefing/assets/fixtures/**`, `tests/test_subagent_briefing.py` | C10-04, C10-05, C9-07(b) |
| HUB-ARC-005 | cs-agentic-system-architect | the compile run: `.claude/skills/subagent-briefing/**`, `.agents/skills/subagent-briefing/**`, `.claude/agents/**`, `.agents/agents/**` (generated only) | the registered copies after HUB-TLG-004 (approved 2026-10-16, "ok procede"; DV-1) |
| HUB-SEC-011 | cs-agent-security-auditor | none | one audit of the rows above, at most 3 cycles |

## Exit conditions and budget

| Condition | Value |
|---|---|
| `budget` | 150 tool calls (main thread plus child turns) and 6 dispatches; warn at 80% |
| `max_iterations` | 3 audit cycles, then the owner decides |
| `no_progress`, `oscillation` | as in `context/spawn-contract.md` section 6 |
| `success_predicate` | every row delivered, acceptance re-run PASS, audit not FAIL, `validate_repo.py` PASS, full unit suite OK |
| `escalation_trigger` | any red line; a file outside these rows; a gate weakened |
| Fan-out | sequential dispatches only |

## Deviations

| id | Deviation | Ruling |
|---|---|---|
| DV-1 | The manifest omitted the recompile that any change to a registered skill requires; HUB-TLG-004 left the registered copies of `subagent-briefing` stale and the new drift check (HUB-TLG-003) turned the suite red. The child reported A2 FAIL honestly | HUB-ARC-005 approved by the owner |

## Rollback

`.rollback/hub-orchestration-backlog-pre-2026-10-16.tar.gz` (the row files before the engagement; restore-tested).

## Ledger

| component | owner | state | cycles | score | last verdict |
|---|---|---|---|---|---|
| HUB-CTX-001 | cs-agentic-system-architect | done | - | lanes 1.2.0; tooling gets `skills/agent-designer/agent_evaluator.py`, the designer does not | - |
| HUB-TLG-003 | cs-tooling-engineer (delegated) | PASS_WITH_RISKS (HUB-SEC-011) | 1/3 | 23 turns, USD 0.26; touched = scope; envelope PASS; parent acceptance PASS | - |
| HUB-TLG-004 | cs-tooling-engineer (delegated) | PASS_WITH_RISKS (HUB-SEC-011) | 1/3 | 38 turns, USD 0.55; touched = scope; envelope PASS (honest escalation: A2 FAIL from DV-1); parent acceptance PASS after HUB-ARC-005 | - |
| HUB-ARC-005 | cs-agentic-system-architect | done | - | recompiled; `--check` exit 0 | - |
| HUB-SEC-011 | cs-agent-security-auditor | PASS_WITH_RISKS; envelope ENV004 (DV-2), verdict accepted by decision 1A | 1/3 | 6 of 6 findings CONFIRMED-FIXED; N1 MEDIUM, N2-N7 LOW | PASS_WITH_RISKS |
| HUB-TLG-005 | cs-tooling-engineer (delegated) | done; envelope ENV007 (DV-3, malformed handoff 1 of 2), work accepted on parent evidence | - | 9 turns, USD 0.15; touched = scope; acceptance PASS | - |
| HUB-ARC-006 | cs-agentic-system-architect | done | - | recompiled; `--check` 0 drift; validate_repo PASS; full suite OK | - |
