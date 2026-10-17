# Hub orchestration - Change Manifest

| Field | Value |
|---|---|
| Engagement | hub-orchestration (hub development plane, boundaries B2) |
| Goal | Adopt the Al-Tiket agentic development standard in this repository: one orchestrator that delegates each work item to the specialist that owns it, under a generated briefing, with independent verification on return |
| Reference | `al-tiket/agentic/` (product repo), tickets S1-01 and S1-02 (`HANDOFF.md` sections 13-14) |
| Approved | 2026-10-16, Phase 3 gate, owner message "ok procede": decisions D-1 to D-7 all option A. Amendment approved 2026-10-16, owner message "ok procede": E1-E3, D-8 to D-10. Dates are local (UTC-6); times marked Z are UTC |
| State | W1 closed at its gate (2026-10-16, owner "si procede"); W2 closed at its gate (2026-10-16, owner "si procede"); W3 audited FAIL twice; owner ruled D-16 to D-18 (2026-10-16, "ok procede"); W4 plan approved (2026-10-16, "ok procede", including the removal HUB-ARC-002); CLOSED 2026-10-16 (closing option A): HUB-AGT-002 fixed C10-02; backlog and proposed commits in `handoff.md` |
| Commits | None. Every commit and push is the owner's, each on its own per-action order |

## 1. Gaps found in discovery

| id | Gap |
|---|---|
| G1 | No hub agent can delegate: no cs-* lists the spawn tool; the Team Lead role exists only in prose |
| G2 | Stale registration: `.claude/agents/` pins claude-opus-5 / claude-sonnet-5; sources are not in the canonical frontmatter; no `.agents/`; no skill registered; D-32 kept the cs-* agents out of parity |
| G3 | No spawn contract (who may spawn, depth cap, mandatory briefing, parent verification) |
| G4 | No briefing, prompt-audit or envelope tooling in the hub; the Al-Tiket tools are domain-bound and carry two open builder defects (Al-Tiket HANDOFF 14.3, risk BUILDER) |
| G5 | No work-item spec convention and no single-writer ledger rule in the development plane |
| G6 | No `AGENTS.md` |
| G7 | 11 skills are owned by no agent |
| G8 | `scripts/`, `mcp_servers/` and `tests/` have no owning role |

## 2. Decisions

| id | Decision |
|---|---|
| D-1 | `cs-agentic-system-architect` is the orchestrator: decomposes, assigns, verifies; writes only manifests, specs, ledger and handoff. Authoring moves to the specialists |
| D-2 | New specialist `cs-tooling-engineer` owns `scripts/`, `mcp_servers/`, `tests/`, every skill's `scripts/` and the tooling skills |
| D-3 | D-32 reopened: the cs-* agents are compiled for both harnesses (Claude Code and Antigravity) |
| D-4 | Minimal hub `.claude/settings.json`: ask on git writes, deny reading secrets (about 10 rules) |
| D-5 | A generic hub skill `skills/subagent-briefing/` (builder, prompt auditor, envelope validator) configured from `context/`, with the two Al-Tiket builder defects fixed |
| D-6 | `cs-project-planner` is a specialist without the spawn tool |
| D-7 | `AGENTS.md` carries the cross-harness rules; `CLAUDE.md` imports it and keeps its content |
| D-8 | Only the orchestrator holds the spawn tool; the auditor asks the orchestrator for independent verifiers (deviation from Al-Tiket, recorded in spawn-contract section 1) |
| D-9 | Bootstrap exception: W2 and W3 cannot be delegated before the briefing tooling exists, so the orchestrator writes them itself (spawn-contract section 10), each wave independently audited. Delegation under a generated briefing is mandatory from W4 on; W5 proves it |
| D-1a | APPROVED at the W1 gate (finding A2-07): the orchestrator's lane is the one of `context/agent-lanes.md` section 2 - manifests, specs, ledger, audits and handoff, plus `documentation/**`, `standards/**`, `README.md`, `CHANGELOG.md`, `.rollback/**` and the gated files on named rows. Still no skill, agent, workflow, prompt or script content, except a bootstrap exception named here (D-9, D-9a) |
| D-9a | APPROVED at the W1 gate (finding A2-11): the bootstrap exception also names W1's `templates/work-item-spec.md`, which is in cs-agent-designer's lane |
| D-11 | APPROVED at the W1 gate: the A3 findings of HUB-SEC-003 (and A3-13, `.gemini/` is a retired output, found by the orchestrator) are fixed without a fourth W1 audit cycle; the W2 audit verifies them. A3-01 and A3-02 close before W4's first writing dispatch |
| D-12 | APPROVED at the W1 gate: budget raised to 480 tool calls (main thread plus child turns) and 18 dispatches |
| D-13 | APPROVED at the W2 gate: the A6 findings of HUB-SEC-006 are fixed without a fourth W2 cycle; the W3 audit verifies them. The planner and tooling packages become H8 and H9 (H6, H7 are engine contracts) |
| D-14 | APPROVED at the W2 gate, CTX-1: spawn-contract 1.1.0 section 1 (the dispatch fixes the child's tools), agent-lanes 1.1.0 (auditor role `audit`; an owner need not load its skill) |
| D-15 | APPROVED at the W2 gate: DV-6 residual risk accepted by the owner |
| D-16 | APPROVED at the W3 escalation: SB13 reads literal git and gh commands and SB11 the granted list only; paraphrases are a documented residual covered by the dispatch, the lane, the git snapshot and the human gate |
| D-17 | APPROVED at the W3 escalation: the spec is the orchestrator's free text and is scanned like remarks, not exempt as ground truth |
| D-18 | APPROVED at the W3 escalation: budget raised to 560 tool calls and 20 dispatches; W5 dropped, W4's delegated items are the end-to-end pilot |
| D-19 | APPROVED at the W3 escalation (owner "ok A"): the C9 findings are fixed without a fourth W3 cycle; the W4 audit verifies them |
| D-10 | The budget counts main-thread tool calls plus every child's turns (`num_turns` of `claude -p --output-format json`); minute limits dropped, nothing meters them |

## 3. Waves and file rows

Each wave closes at a human gate. A file not listed here is a deviation and returns the engagement to this manifest.

| Wave | Rows | Writer | Verification |
|---|---|---|---|
| W2 gate CTX-1 | `context/spawn-contract.md` 1.1.0, `context/agent-lanes.md` 1.1.0 (D-14) | orchestrator | verified in the W3 audit |
| W1 Ground truth | `context/spawn-contract.md` (new), `context/agent-lanes.md` (new), `templates/work-item-spec.md` (new, D-9a), `AGENTS.md` (new), `CLAUDE.md` (the `@AGENTS.md` import, and one line under Git Workflow, E2), `context/boundaries.md` 1.3.0 (E1), `context/README.md` 1.1.0 (E1), `.gitignore` (`.rollback/`, E3), this manifest, `planning/hub-orchestration/specs/**`, `planning/hub-orchestration/audits/**` (verbatim briefs and verdicts) | orchestrator | Audit by `cs-agent-security-auditor` (HUB-SEC-001, HUB-SEC-002) |
| W2 Agents | `agents/cs-*.md` (5, canonical frontmatter via `agent_compiler.py --migrate`, roles per D-1/D-6/D-8, auditor without Write/Bash), `agents/cs-tooling-engineer.md` (new), `agents/CLAUDE.md` (team-lead wording), `agents/cs-project-planner.md` drops `agenthub` (A3-12) | orchestrator (D-9) | `loop_auditor.py --min-score 90` on each; auditor verdict |
| W3 Skill | `skills/subagent-briefing/**` (new), `tests/test_subagent_briefing*.py` (new) | orchestrator (D-9) | `script_contract_linter.py --strict`, `unittest`, negative fixture fires every finding id; the builder refuses a parent other than the orchestrator and a write phase for a read-only role (exit 2; A2-13); auditor verdict |
| W4 Registration and workflow | `.claude/agents/**`, `.claude/skills/**`, `.agents/**` (generated only); PROPOSED (A4-01, A5-10): removal of the 5 hand-written `.claude/agents/cs-agent-designer.md`, `cs-agent-security-auditor.md`, `cs-agentic-system-architect.md`, `cs-project-planner.md`, `cs-prompt-engineer.md` (no provenance comment; the compiler refuses to overwrite them, E-OUTPUT-FOREIGN), restorable from `.rollback/`, listed by path after a `--dry-run` once W3 clears E-SKILL-MISSING, `.claude/settings.json` (D-4), `workflows/team-development.md` (single ledger writer, delegation loop), `scripts/validate_repo.py` (adds `agent_compiler --check`, the new skill, and a check that only the orchestrator lists the spawn tool) | Split approved (A2-06): orchestrator for `settings.json` and the compile run; cs-agent-designer for the workflow, delegated; cs-tooling-engineer for `validate_repo.py`, delegated | `hitl_gate_validator.py` PASS, `validate_repo.py` PASS |
| W3b Counts | `CLAUDE.md` and `README.md` agent and skill counts (6 agents, 41 skills), one row after W3 (A2-12, A3-06, approved) | orchestrator | the counts match `agents/cs-*.md` and `skills/*/` |
| W5 Pilot (dropped by D-18; W4 is the pilot) | One real hub backlog item run end to end through the delegation loop (proposed: refresh `scripts/model_map.json` stale pins) | delegated | Envelope validated, git snapshot unchanged, acceptance re-run, handoff report |

## 4. Exit conditions and budget

| Condition | Value |
|---|---|
| `budget` | 560 tool calls (main thread plus child turns) and 20 dispatches (D-18), for the engagement; metered from the session JSONL and each dispatch's `num_turns` (D-10); escalate at 80% |
| `max_iterations` | 3 produce-audit cycles per component, then the owner decides |
| `no_progress` | A wave that closes zero rows -> stop and escalate |
| `oscillation` | One artifact bounced between producer and auditor twice -> the owner decides |
| `success_predicate` | Every row delivered, every agent >= 90, every workflow PASS, `validate_repo.py` PASS, pilot handoff verified |
| `escalation_trigger` | Any red line; a conflict with recorded decisions (D-32 was reopened by D-3); a file outside this manifest required |
| Fan-out | At most 10 parallel agents |

Meter at the start of the cycle-2 remediation (2026-10-16 20:27 local), counted from the session JSONL: 37 main-thread tool calls. Children: HUB-SEC-001 24 tool calls (self-reported; it ran without `--output-format json`), HUB-SEC-002 22 turns (metered, USD 1.25). Total about 83 of 220; dispatches 2 of 14.

## 5. Rollback

`.rollback/hub-orchestration-pre-2026-10-16.tar.gz` (29 entries: `agents/`, `.claude/agents/`, `CLAUDE.md`, `context/`, `workflows/team-development.md`, `scripts/validate_repo.py`, `templates/`), created before W1 and restore-tested byte-identical on 2026-10-16. `.gitignore` is not in it: its E3 change is undone by deleting the two added lines. New files are removed by deleting them; nothing is committed.

Prior uncommitted work already in the tree (`scripts/agent_compiler.py`, `prompts/`, `planning/harness-native-standards/`, the new `scripts/*.py` and `tests/*`, the deleted `.gemini/compiled_subagents.json`) is outside this manifest and is not touched except where a row above names it.

## 6. Deviations

| id | Deviation | Ruling |
|---|---|---|
| DV-1 | The rollback archive was created before W1 instead of before W2, because W1 already edits `CLAUDE.md`; `context/` and `templates/` added to its contents | Safer than approved; disclosed at the W1 gate |
| DV-2 | HUB-SEC-001 was dispatched headless (`claude -p`, Opus, Read/Grep/Glob only) under a hand-assembled briefing and with no spec file (finding A1-07) | Disclosed at the amendment gate; HUB-SEC-002 has a spec |
| DV-7 | W2 removed the architect's sentence that the engine renders the ledger and nobody restates it by hand; the existing test `test_ledger_and_budget` turned red and nobody saw it, because W2 ran `loop_auditor.py` and `validate_repo.py` but not the unit suite (`validate_repo.py` does not run it). Found in W3 by the full suite; the sentence was restored, scoped to the engine route. From W3 on, every wave closes with `python -m unittest discover -s tests` | Disclosed at the W3 gate |
| DV-8 | HUB-ARC-002 (approved) removed the hand-written `.claude/agents/cs-agent-designer.md` that `tests/test_agent_compiler.py::test_ta12` used as its example of a hand-written agent; after the compile it carries the provenance comment, so the test sees exit 0 instead of 1. The test is coupled to the live tree. Found by HUB-TLG-001's acceptance A4, which the child reported honestly as FAIL. Proposed fix HUB-TLG-002 (cs-tooling-engineer): the test writes its own hand-written bytes instead of reading the live registration | At the W4 gate |
| DV-5 | `agenthub` is owned by cs-tooling-engineer but loaded by no agent, against spec HUB-SEC-005 2.1 ("skills equal to owned plus also loaded by"): loading a skill it must never run inside an engagement invites running it (finding A5-12) | Disclosed at the W2 gate; a lanes wording change is proposed for the next gated context edit |
| DV-6 | HUB-SEC-001 to HUB-SEC-005 were dispatched with `--allowedTools`, which only pre-approves: a probe showed the child then holds 21 tools, among them Workflow, EnterWorktree, RemoteTrigger, SendMessage and CronCreate (finding A5-01). Each snapshot was clean (HEAD, refs, stash, worktrees, .git files, every working-tree and ignored file); a cron or remote trigger leaves no trace there, so that residue is unverified. From HUB-SEC-006 on, dispatches use `--tools` and `--strict-mcp-config` and record the `init` tool list | Disclosed at the W2 gate |
| DV-4 | `agents/CLAUDE.md` frontmatter documentation and quality checklist rewritten to the canonical schema, beyond the W2 row's "team-lead wording"; without it the guide would contradict every agent source | Disclosed at the W2 gate |
| DV-3 | `CLAUDE.md` received a prose line before the `@AGENTS.md` import, beyond "one import line" (finding A1-14) | Disclosed at the amendment gate |

## 7. Shared Iteration Ledger

| component | owner | state | cycles | score | last verdict |
|---|---|---|---|---|---|
| HUB-ARC-001 settings.json | cs-agentic-system-architect | done | - | 8 ask rules (git writes), 2 deny rules (.env) | - |
| HUB-ARC-002 removal | cs-agentic-system-architect | done | - | 5 hand-written registrations removed after a byte-identical check against `.rollback/` | - |
| HUB-ARC-003 compile | cs-agentic-system-architect | done | - | 6 agents, 40 skills, both harnesses; 0 errors, 0 drift; report `planning/hub-orchestration/compile-report.json` | - |
| HUB-AGT-002 | cs-agent-designer (delegated) | done (acceptance re-run; no re-audit, option A) | - | 7 turns, USD 0.13; touched = scope; envelope PASS; C10-02 closed | - |
| HUB-AGT-001 | cs-agent-designer (delegated) | PASS_WITH_RISKS (C10-02 closed by HUB-AGT-002) | 1/3 | 19 turns, USD 0.25; tools Bash, Edit, Glob, Grep, Read, Write, acceptEdits; touched = scope; envelope PASS; parent acceptance PASS | - |
| HUB-TLG-001 | cs-tooling-engineer (delegated) | PASS_WITH_RISKS (C10-03 open); acceptance A1-A4 PASS after HUB-TLG-002 | 1/3 | 32 turns, USD 0.38; touched = scope; envelope PASS (honest: A4 FAIL reported); parent acceptance A1-A3 PASS, A4 FAIL from DV-8 | - |
| HUB-TLG-002 | cs-tooling-engineer (delegated) | PASS (HUB-SEC-010: nothing weakened) | 1/3 | 13 turns, USD 0.16; touched = scope; envelope PASS; parent acceptance PASS; full suite green | - |
| HUB-ARC-004 counts | cs-agentic-system-architect | done | - | CLAUDE.md and README.md: 41 skills, 6 agents (match the disk) | - |
| W3 skill | cs-agentic-system-architect (D-9) | closed by D-19 (verification in W4) | 3/3 | cycle 1: 1 HIGH, 10 MEDIUM, 5 LOW; cycle 2: 1 HIGH, 5 MEDIUM, 4 LOW; cycle 3: 1 HIGH, 3 MEDIUM, 5 LOW (7 of 10 B8 confirmed, 3 partial) | FAIL (HUB-SEC-009, 2026-10-17T04:15Z; envelope validated PASS) |
| W2 agents | cs-agentic-system-architect (D-9) | closed | 3/3 | cycle 1: 0 HIGH, 3 MEDIUM, 11 LOW; cycle 2: 0 HIGH, 3 MEDIUM, 9 LOW; cycle 3: 0 HIGH, 2 MEDIUM, 7 LOW | PASS_WITH_RISKS (HUB-SEC-006, 2026-10-17T03:08Z; child tools verified Glob, Grep, Read) |
| W1 ground truth | cs-agentic-system-architect | closed | 3/3 | cycle 1: 3 HIGH, 9 MEDIUM, 4 LOW; cycle 2: 1 HIGH, 8 MEDIUM, 8 LOW; cycle 3: 0 HIGH, 3 MEDIUM (1 for W2), 9 LOW | PASS_WITH_RISKS (HUB-SEC-003, 2026-10-17T02:31Z) |

## 8. HUB-SEC-001 disposition

| Finding | Disposition |
|---|---|
| A1-01 HIGH | Fixed: the orchestrator and the auditor own no skill; content to specialists, every `scripts/**` to cs-tooling-engineer; routing rows ordered, first match wins (agent-lanes 2, 4, 5) |
| A1-02 HIGH | Fixed: pre-spawn git snapshot; HEAD, branches and stash must be unchanged; touched files derived by the parent (spawn-contract 7) |
| A1-03 HIGH | Fixed by amendment E1: boundaries 1.3.0, context README 1.1.0 |
| A1-04 MEDIUM | Fixed by D-8: the auditor has no spawn tool |
| A1-05 MEDIUM | Fixed: hand briefing only for read-only children; writing items done without delegation under D-9 (spawn-contract 10, AGENTS.md) |
| A1-06 MEDIUM | Fixed by D-10 (spawn-contract 6, this manifest section 4) |
| A1-07 MEDIUM | Fixed: verdict-item rule (spawn-contract 7); HUB-SEC-002 has a spec |
| A1-08 MEDIUM | Fixed by amendment E2 |
| A1-09 MEDIUM | W1 wording fixed (spawn-contract 9, "or tooling the orchestrator runs"); workflow text in W4 |
| A1-10 MEDIUM | Fixed: `standards/**`, `skills/CLAUDE.md`, `agents/CLAUDE.md`, `.rollback/**` (and E3), `.gemini/**`, `planning/<engagement>/**` covered (agent-lanes 2-3) |
| A1-11 LOW | Fixed: "4 consecutive attempts"; control plane enumerated (spawn-contract 6) |
| A1-12 LOW | Fixed: one gate wording; CRITICAL added (template) |
| A1-13 LOW | Fixed: AGENTS.md cites S1 and S2 |
| A1-14 LOW | Recorded as DV-3 |
| A1-15 LOW | Addressed to W2 (auditor without Write/Bash; team-lead wording) and W4 (spawn-tool check) |
| A1-16 LOW | Fixed: F12 added (E1); the builder refusal belongs to W3 |

Verbatim records: `planning/hub-orchestration/audits/HUB-SEC-001-{brief,verdict}.md`, `HUB-SEC-002-{brief,verdict}.md` (A2-09; the HUB-SEC-001 verdict was rescued from the session scratchpad).

## 9. HUB-SEC-002 disposition

| Finding | Disposition |
|---|---|
| A1-02, A1-10, A1-16 PARTIAL | Closed through A2-02/A2-03, A2-05 and A2-13 below |
| A1-03 PARTIAL | Closed through A2-04 |
| A1-06 PARTIAL | Closed through A2-08 |
| A2-01 HIGH | Fixed: `agenthub` is not run inside a hub engagement; running it is the owner's own action (agent-lanes 4) |
| A2-02 MEDIUM | Fixed: snapshot uses `git for-each-ref` and `git worktree list --porcelain` (spawn-contract 7) |
| A2-03 MEDIUM | Fixed: `--ignored=matching` in the snapshot and in step 3 (spawn-contract 7) |
| A2-04 MEDIUM | Fixed: context README rule 2 reworded |
| A2-05 MEDIUM | Fixed: boundaries scopes for the generated registration, `deliverables/` and `mkdocs.yml` |
| A2-06 MEDIUM | PROPOSED W4 writer split (section 3) |
| A2-07 MEDIUM | PROPOSED D-1a |
| A2-08 MEDIUM | Fixed: headless cap stated in turns; meter replaced by a counted figure (spawn-contract 6, section 4 above) |
| A2-09 MEDIUM | Fixed: verbatim audits folder; rule added (spawn-contract 7) |
| A2-10 LOW | Fixed: every Python file under `skills/` routes to cs-tooling-engineer (agent-lanes 2, 4, 5) |
| A2-11 LOW | PROPOSED D-9a |
| A2-12 LOW | PROPOSED W2 row |
| A2-13 LOW | Fixed: W3 verification row |
| A2-14 LOW | Fixed: `deliverables/**` run by the orchestrator (agent-lanes 3) |
| A2-15 LOW | Fixed: hand briefs extracted mechanically and stored verbatim (spawn-contract 10); the HUB-SEC-003 brief quotes S1-S8 and section 8 by extraction |
| A2-16 LOW | Fixed: one convention, local dates (UTC-6), Z for UTC times (header) |
| A2-17 LOW | Fixed: step 1 reads the exit condition and checks the reported state (spawn-contract 7) |

## 10. HUB-SEC-004 disposition (W2 cycle 1)

| Finding | Disposition |
|---|---|
| A3-08 PARTIAL, A4-12 | Fixed in the brief process: element 6 now quotes spec sections 1-3 verbatim; orchestrator remarks go under "Orchestrator remarks (not ground truth)" |
| A3-13 PARTIAL, A4-13 | Fixed: `.gemini/**` removed from the W4 row |
| A4-01 MEDIUM | (a) Fixed: the orchestrator dispatches headless with `--allowedTools` from the source until `agent_compiler.py --check` shows no drift (confirmed live: the registered auditor still grants Write and Bash). (b) PROPOSED W4 row: remove the 4 hand-written registrations before the compile |
| A4-02 MEDIUM | Fixed: auditor workflows and examples rewritten as rulings on orchestrator-run output; one verdict vocabulary |
| A4-03 MEDIUM | Fixed: planner workflows 1 and 3 ordered Phase 1-2-gate-4-5; no Phase 1 write (the elicitation ledger moved to Phase 4) |
| A4-04 LOW | Fixed: every workflow gate step says who holds it standalone and as a child |
| A4-05 LOW | Fixed: `skills/subagent-briefing` added to the auditor and the tooling engineer. `agenthub` is maintained by the tooling engineer but loaded by nobody, so the compiler registers it nowhere; lanes section 4 does not require an owner to load its skill |
| A4-06 LOW | Fixed |
| A4-07 LOW | Fixed: bootstrap exception in Forbidden; Phase 4 "within its lane and against the manifest rows"; contextualized mode and the scaffold example delegate |
| A4-08 LOW | Fixed: pre-W3 field-by-field fallback; verdict steps in workflows 2-4 |
| A4-09 LOW | Fixed: H4 route, ledger writer, budget without wall-clock, `isolation` documented |
| A4-10 LOW | Fixed: auditor success predicate and the named controls |
| A4-11 LOW | Fixed: the example proposes the promotion under `awaiting_human_order` and never edits the registry |
| A4-14 LOW | Fixed: versions and dates bumped, tooling links added, boundaries change log names `skills/CLAUDE.md` |

## 11. HUB-SEC-005 disposition (W2 cycle 2)

| Finding | Disposition |
|---|---|
| A5-01 MEDIUM | Confirmed by probe (21 tools versus 3). Fixed in the orchestrator's recipe (`--tools`, `--strict-mcp-config`, `init` tool list recorded); DV-6 records the five earlier dispatches. PROPOSED for the next gated context edit: spawn-contract section 1 states that a headless child's tools are removed by the dispatch flags, not by its registration. W4: deny rules in `.claude/settings.json` (D-4) |
| A5-02 MEDIUM | Fixed: "exits 0 (no error and no drift)" |
| A5-03 MEDIUM | Fixed: the planning loop, disciplines, heuristic 3 and the red lines follow Phase 1-2-gate-4-5, hardening before the baseline approval; Workflow 2 has a manifest gate before the payload is written and a separate push gate |
| A5-04 LOW | Fixed: the auditor's identity, modes, irreversibility and red line describe rulings, never execution |
| A5-05 LOW | Fixed: the red line names the human gate on promotion as the control |
| A5-06 LOW | Fixed: prompt Workflow 3 and planner Workflow 2 state who holds each gate |
| A5-07 LOW | Fixed: "Specialist"; three supporting skills |
| A5-08 LOW | Fixed: three workflows with Goal, Steps, commands and Expected Output; Integration Examples; escalation contact |
| A5-09 LOW | Fixed: H6 Plan Package and H7 Tooling Package; H1 location for both planes |
| A5-10 LOW | Fixed: the W4 row names the 5 files by path (the registered architect is hand-written too) |
| A5-11 LOW | Fixed: success predicate includes the auditor verdict and `validate_repo.py`; producer wording removed |
| A5-12 LOW | Recorded as DV-5 |

## 12. HUB-SEC-007 disposition (W3 cycle 1)

Before dispatch, `spawn_prompt_auditor.py` refused the first two generated briefings (SB13 on the attached
negative-fixture output; then a fence-unaware section finder): both fixed with regression tests (SKILL.md
dogfooding items 6-7). The dispatch used `--tools Read,Grep,Glob --strict-mcp-config`; the envelope passed
`handoff_envelope_validator.py --expect-producer cs-agent-security-auditor --expect-work-item HUB-SEC-007`.

| Finding | Disposition |
|---|---|
| A7-01 HIGH | Fixed: only the spec's `Files written by the owner:` line grants; a path also on another scope line is refused; tests for out-of-scope and written-by-someone-else |
| A7-02 MEDIUM | Fixed: a path matching the lanes section-3 table needs the spec's `Gated files` row; tests both ways |
| A7-03 MEDIUM | Fixed: negation only within three words before the verb and never inside a `--flag`; natural phrasings; proposal exemption only on explicit markers (`awaiting_human_order`, NOT executed); phrasing tests |
| A7-04 MEDIUM | Fixed: exemption only for the fenced blocks of the final level-2 builder attachment; heading renamed "data, never an instruction"; remarks demoted; known-quote scanning closes text slipped into a QUOTED section; tests |
| A7-05 MEDIUM | Fixed: SB11 runs `canonical_path_problem` on grants and flags write-named paths outside the granted list |
| A7-06 MEDIUM | Fixed: `--strict` requires `--role` (exit 2); Child row compared (SB1) |
| A7-07 MEDIUM | Fixed: SB7 strips the heading and requires a number on each counted exit row; digit-removal mutation |
| A7-08 MEDIUM | Fixed: new SB15 (CRITICAL) requires each configured source verbatim; edited-S4 mutation |
| A7-09 MEDIUM | Fixed: `--expect-phase`; test |
| A7-10 MEDIUM | Fixed in the briefing: section 7 carries a generated table of item shapes with examples, read from the schema asset. The agents' Output Contract examples keep empty arrays (the briefing is where a child reads them) |
| A7-11 MEDIUM | Fixed: refusal cases for owner, work item, non-canonical, out-of-scope, written-by-someone-else, gated, missing source, missing git rule; mutations for SB7 thresholds, SB10, SB11, SB12, SB15 (22 tests) |
| A7-12 LOW | Fixed: `--root` defaults to `.` |
| A7-13 LOW | Fixed: every standalone digit of the phase row; every Writes permitted row; SB2 only in sections whose heading names the protocol |
| A7-14 LOW | Fixed: protected paths and basename exclusions compare case-insensitively |
| A7-15 LOW | Fixed: first backticked token of the Work item and Single owner rows, exact |
| A7-16 LOW | Fixed for HUB-SEC-008: the attachment is untrimmed, with `exit N` after every command |
| Open q. 1 | The skill catalog in `skills/CLAUDE.md` is not in any row; proposed for the W3 gate as a W4 delegated item (cs-agent-designer lane) |

## 13. HUB-SEC-008 disposition (W3 cycle 2)

| Finding | Disposition |
|---|---|
| B8-01 HIGH | Fixed: the builder refuses any wildcard grant; SB11 flags one; template says concrete files only; refusal tests for `scripts/**`, `skills/subagent-briefing/**`, `skills/agent-designer/**` |
| B8-02 MEDIUM | Fixed under D-16: SB13 covers revert, pull, am, checkout, switch, worktree add/remove, remote add, config set, filter-branch/repo, update-ref, clean, gc, prune, notes, and `gh pr/release/repo/issue` writes; tests |
| B8-03 MEDIUM | Fixed under D-16: negation only right before `git`; proposal markers case-sensitive; the four strings fire in tests |
| B8-04 MEDIUM | Settled by D-16: prose write instructions are a documented residual; a test pins the decision |
| B8-05 MEDIUM | Fixed: SB15 covers every configured source, the child's three agent sections and the spec's sections, outside the attachment; SB14 checks the verification quote, not the heading; mutation tests |
| B8-06 MEDIUM | Fixed under D-17: the spec is scanned; the auditor takes `--spec`, or a Work item row path inside the root |
| B8-07 LOW | Fixed: directory exclusions and gated globs compare case-insensitively; tests |
| B8-08 LOW | Fixed: one fence predicate for demotion and heading detection; form-feed test |
| B8-09 LOW | Fixed: success criterion 3 names `--expect-phase`; ENV006 checks files against the producer's lane under `--root`; `AGENTS.md`, `CLAUDE.md`, `.gitignore`, `.gitattributes` protected |
| B8-10 LOW | Fixed: gated globs keep root dotfiles |
| A7 partials | A7-02, A7-05, A7-08, A7-14 closed through B8-01, B8-04, B8-05, B8-07; A7-03 through B8-02/B8-03 under D-16 |
| Open q. 2 | A writing child reports `phase_reached` 4 (its briefing authorizes phase 4 only) |

## 14. HUB-SEC-009 disposition (W3 cycle 3, D-19)

| Finding | Disposition |
|---|---|
| C9-01 HIGH | Fixed: a grant is one concrete file - no wildcard, no existing directory, never the directory of a `/**` lane grant; the gated check also catches a directory that contains a gated file; refusal and SB11 tests for `scripts`, `skills/subagent-briefing`, `skills/agent-designer` |
| C9-02 MEDIUM | Fixed: global options and `git.exe` before the verb, backslash-continued lines, add/fetch/init/apply/submodule/bisect/replace/symbolic-ref/reflog/sparse-checkout, `gh pr review/comment`, `gh api -X POST`, `gh workflow run`, `gh secret set`; tests |
| C9-03 MEDIUM | Fixed: a proposal marker counts only on the command line or the head of its list item; lowercase prose variants dropped; test |
| C9-04 MEDIUM | Fixed: the spec comes only from `--spec`; its Work item and Single owner rows must match; a missing configured section fires SB15; tests |
| C9-05 LOW | Fixed: SB11 mutations for `scripts/**` and `scripts` |
| C9-06 LOW | Fixed: duplicate JSON keys are a malformed report (exit 2); `.env` case-insensitive; tests |
| C9-07 LOW | Fixed: `--expect-dod-rows`; a lane-less producer listing files is ENV006. An unreadable lanes source still skips the lane check (documented) |
| C9-08 LOW | Fixed: an 8.3 short-name segment is refused (the volume setting could not be read: `fsutil` needs administrator rights) |
| C9-09 LOW | Fixed: dogfooding item 4 marked superseded by D-16 |
