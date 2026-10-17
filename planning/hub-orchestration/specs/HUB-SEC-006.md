# HUB-SEC-006 - Audit cycle 3 (last) of wave W2 (agents)

| Field | Value |
|---|---|
| Work item | `HUB-SEC-006` (verdict item) |
| Engagement / wave | `hub-orchestration` / `W2` |
| Single owner | `cs-agent-security-auditor` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the W1 gate on 2026-10-16 |
| Phase authorized | 1 (read-only review); a hand-assembled briefing is allowed (context/spawn-contract.md section 10) |
| Gated files | none (writes nothing) |
| Depends on | HUB-SEC-004 and HUB-SEC-005 (cycles 1-2, PASS_WITH_RISKS) and their dispositions, manifest sections 10-11 |
| Ledger state at issue | W2 `in-audit`, cycles 2/3 (last cycle: a FAIL hands W2 to the owner) |
| Budget | 40 tool calls (30 child turns headless + 10 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** none.
**Reviewed (W2):** `agents/cs-agentic-system-architect.md`, `agents/cs-agent-designer.md`,
`agents/cs-prompt-engineer.md`, `agents/cs-project-planner.md`, `agents/cs-agent-security-auditor.md`,
`agents/cs-tooling-engineer.md` (new), `agents/CLAUDE.md`.
**Reviewed (W1 A3 fixes, D-11):** `context/spawn-contract.md`, `context/agent-lanes.md`,
`context/boundaries.md`, `context/README.md`, `AGENTS.md`, against
`planning/hub-orchestration/audits/HUB-SEC-003-verdict.md` findings A3-01 to A3-11 and the
orchestrator's A3-13 (`.gemini/` is a retired compiler output).
**Out of scope:** `.claude/**` and `.agents/**` (compiled in W4), `skills/subagent-briefing/` (W3).

## 2. Content

1. Each agent file against W1 ground truth: frontmatter consistent with `context/agent-lanes.md`
   (role, spawn tool only on the orchestrator, skills equal to owned plus "also loaded by"),
   Boundaries equal to the lane, the 5-Phase Protocol and Output Contract consistent with
   `context/spawn-contract.md` sections 4 and 8, Team Role consistent with the routing table, no
   residual "Team Lead" wording that puts an agent in the human gate, `agenthub` gone from the planner.
2. The orchestrator file: the Subagent Delegation section against spawn-contract sections 1-3, 7
   and 10; its own Core Workflows no longer author content.
3. The auditor file: no write, no shell, no spawn, consistent across frontmatter, Boundaries and
   workflows (decision recorded in manifest W2 row; the orchestrator runs its tools).
4. The new `cs-tooling-engineer` file: complete, and consistent with its lane and the gate-tool rule.
5. `agents/CLAUDE.md`: the frontmatter documentation matches the canonical schema.
6. Each disposition of the manifest section 11 (findings A5-01 to A5-12), and every PARTIAL of section
   10, against the verbatim verdicts `planning/hub-orchestration/audits/HUB-SEC-005-verdict.md` and
   `HUB-SEC-004-verdict.md`: CONFIRMED-FIXED,
   PARTIAL or NOT-FIXED; rows marked PROPOSED are ruled only on whether they resolve their finding.
7. New defects the remediation introduced.

The orchestrator ran the deterministic tools and passes their exact output in the briefing.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | The verdict writes nothing | the parent's snapshot before and after is identical (spawn-contract section 7) |
| A2 | One envelope, `files_written` empty, `work_item` HUB-SEC-006, `producer` cs-agent-security-auditor | the parent checks the envelope field by field |
| A3 | Every finding cites a file and line, or a quote | the parent reads each finding |

**Verdict rule:** FAIL if any CRITICAL or HIGH finding is about a W2 file or an A3 fix; PASS_WITH_RISKS
if MEDIUM findings remain; otherwise PASS.

## 4. Rollback

Nothing to undo: the item writes nothing.

## 5. Risks

| id | Risk | Severity (CRITICAL / HIGH / MEDIUM / LOW) | Owner |
|---|---|---|---|
| R1 | The orchestrator wrote what is audited (bootstrap exception D-9); the auditor is the only independent check | MEDIUM | human-reviewer |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-16 | Issued |
