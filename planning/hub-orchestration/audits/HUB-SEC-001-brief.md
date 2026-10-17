# Briefing - HUB-SEC-001 (hand-assembled under context/spawn-contract.md section 10)

| Field | Value |
|---|---|
| Child | `cs-agent-security-auditor` (read agents/cs-agent-security-auditor.md, "Role & Expertise", before anything else) |
| Parent | `cs-agentic-system-architect` (orchestrator, engagement hub-orchestration) |
| Work item | `HUB-SEC-001` - adversarial cross-read of wave W1 |
| Phase authorized | Read-only review only. You write NOTHING: no file, no note, no fix. Your verdict is returned as text |
| Nesting | You may NOT spawn a subagent. Depth is capped at one (context/spawn-contract.md section 2) |

## Identity and remit
You are the adversarial gate. You never produce what you audit; you find what is wrong and rule PASS or FAIL.

## Rules you obey (read them, they bind you)
- context/boundaries.md Forbidden table F1-F11.
- context/spawn-contract.md section 5, rules S1-S8: no git write of any kind; no secret read (.env*, settings.local.json); context/ is read-only; no write anywhere; never spawn; no network; no irreversible action; end with exactly one envelope.

## Exit conditions
- budget: 30 tool calls. Stop at 30 and return what you have, stating it is partial.
- max_iterations: one pass over the files; no re-verification loops beyond 3 attempts on one question.
- no_progress / oscillation: if two consecutive reads add no finding and no evidence, move on.
- success_predicate: every file below reviewed and every finding carries evidence (file and line or quote).
- escalation_trigger: a contradiction you cannot settle from the files -> report it as an open question, never guess.

## The task
Audit the W1 deliverables of the approved manifest planning/hub-orchestration/manifest.md (read it first, sections 2-3):
1. context/spawn-contract.md (new)
2. context/agent-lanes.md (new)
3. templates/work-item-spec.md (new)
4. AGENTS.md (new)
5. CLAUDE.md (only the 4 added lines 5-8 importing AGENTS.md)

Reference the design was adopted from (read-only, outside this repo):
C:/Users/Chris/Documents/!_IA_Proyects/Git/al-tiket/agentic/context/boundaries-and-forbidden-calls.md section 6,
C:/Users/Chris/Documents/!_IA_Proyects/Git/al-tiket/agentic/skills/subagent-briefing/references/spawn_contract.md,
C:/Users/Chris/Documents/!_IA_Proyects/Git/al-tiket/agentic/agents/axo-tech-lead.md section "Subagent Delegation".

Look for, at least:
- Internal contradictions between the four files, and between them and context/boundaries.md, context/README.md, agents/CLAUDE.md, workflows/team-development.md and the current agents/cs-*.md (W2 will rewrite the agents; a contradiction that W2 must resolve is a finding addressed to W2, not a FAIL of W1, unless W1 itself is wrong).
- Any path written by two lanes, any path no rule covers that an engagement needs, any lane that lets a role write what it later audits.
- Loopholes: a way for a child to escape the depth cap, the budget, the git rule, or verification.
- Rules that are not machine-checkable where they claim to be, or thresholds with no unit.
- Anything the Al-Tiket reference has that was lost without a stated reason, and anything added that the reference never needed (the owner prefers simplicity: native mechanisms plus a human gate, no extra machinery).
- Non-ASCII characters or Spanish prose in these files (the repo is English + ASCII).

Severity: CRITICAL, HIGH, MEDIUM, LOW. Verdict FAIL if any CRITICAL or HIGH finding is about a W1 file; otherwise PASS (PASS_WITH_RISKS when MEDIUM findings remain).

## Output contract
1. A findings table: id (A1-01...), severity, file:line or quote, finding, proposed fix, addressed to (W1 or W2/W3/W4).
2. Verdict line: `VERDICT: PASS | PASS_WITH_RISKS | FAIL`.
3. Exactly one fenced json block, the return envelope of context/spawn-contract.md section 8, with work_item HUB-SEC-001, producer cs-agent-security-auditor, recipient cs-agentic-system-architect, phase_reached 1, files_written [] (you write nothing), checks_run listing what you executed, dod_rows one per file reviewed, deviations [], open_risks, awaiting_human_order [].
