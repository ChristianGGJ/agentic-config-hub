# Handoff (H5) - paradigm-convergence W2: measurement and the W1 backlog

**Writer:** cs-agentic-system-architect. **Date:** 2026-11-08. **State:** W2 CLOSED at its final gate (third
presentation, after amendments A-W2-2 and A-W2-3), owner: "A". Nothing is committed: every commit below
is a proposal for a per-action order.

## 1. Summary

- **Friction bench** (`scripts/friction_bench.py`, HUB-TLG-821, 3 cycles): per engagement,
  dispatches, remediation cycles, child turns, cost, duration, auditor verdicts by kind,
  unclassified verdicts, items without a verdict, decisions and escalations; absent data is `n/a`;
  no composite score. Baseline of record: `bench/baseline-2026-11-08b.json`.
- **Spec lifecycle** (HUB-AGT-821, HUB-ARC-822, HUB-ARC-824): template `Observation` row and
  `## 7. Closure`; `standards/spec-lifecycle.md` 1.1.0 with a `done` state - section 7 is filled
  before the wave's final verdict, which reads it (D-CLOSE-1). All 13 W2 specs carry section 7; the
  first closure read is in `audits/HUB-SEC-823-verdict.md` section 4.
- **Spawn contract 1.4.1** (HUB-ARC-822, HUB-ARC-824, HUB-ARC-826): observation of what runs (D-3); the
  spec's Observation row names its runner - a child runs its own and lists it in `checks_run`
  (D-OBS-1), a dispatch (agent or workflow) is the parent's; `NOT PROVIDED` hashes go to the
  parent's evidence file, never into the verdict (D-HASH-1); which exit condition to declare with a
  FAIL row or a deviation; frontmatter version aligned.
- **Agents** (HUB-AGT-822, HUB-AGT-823): relay cites the stored verbatim file; read-back of
  records; audited-files table binds staleness, not coverage; auditor names the `NOT PROVIDED` place
  and reads closures; tooling engineer runs its observation.
- **Briefing gate** (HUB-TLG-823, HUB-TLG-824): the builder refuses a heading inside section 0, a
  section 0 without an owner quote (placeholders do not count), and every S# claim that is not a
  straight-quoted fragment of an owner quote; `owner_words_check.py` checks quotes against the record.
- **Stale-rule guard** (HUB-TLG-822, HUB-TLG-824): clause text, comments ignored, Change Log rows
  exempt for REQUIRED and FORBIDDEN, wider FORBIDDEN globs, zero-match globs reported, A-W2-2
  decision ids guarded, the old template sentence forbidden.

## 2. Gate status (owner's words; record: `manifest.md` section 0a)

| Gate | Owner's words | Decision |
|---|---|---|
| W2 order | "ok procede con W2" | prepare the W2 manifest |
| Gate 2 (manifest) | "ok aprobado, procede con W2" | Q-1 to Q-5 as proposed |
| A-W2-1 | "ok aprobado, procede con la enmienda" | remediate HUB-SEC-821; dispatch cap 10 -> 12 |
| W2 final, first presentation | "B" | remediate the five MEDIUM findings of HUB-SEC-822 in W2 |
| A-W2-2 | "Ok aprovao con las recomendaciones" | D-OBS-1, D-HASH-1, D-CLOSE-1; LOW findings to W3; cap 12 -> 16 |
| DV-W2-3 | "A" | the template joins HUB-AGT-823's scope |
| W2 final, second presentation | "B" | amendment A-W2-3: the contract and the template say who runs the observation (SEC823-01) |
| D-ESC-3 | "A" | HUB-AGT-824 accepted as parent-verified despite its unfenced envelope (malformed handoff 1/2 of cs-agent-designer) |
| W2 final, third presentation | "A" | W2 closed; LOW findings to W3; the SEC823-03 closure rows accepted |

## 3. Manifest diff (approved vs delivered)

Delivered: every row of `manifest-w2.md` section 3 plus amendments A-W2-1 (7b), A-W2-2 (7c) and A-W2-3 (7d).
Deviations, all disclosed in `manifest-w2.md` 7a:

- DV-W2-1: the standards index count; fixed under A-W2-1.
- DV-W2-2: spec r1 of HUB-TLG-821 (a parent error); fixed by r2 and r3.
- DV-W2-3: a template sentence contradicted the standard; the owner approved the scope change ("A").
- DV-W2-4: row HUB-TLG-824 said "builder" without naming the gate-tool files. The builder refused spec r1, and spec r2 names them and takes the control-plane budget.

Also disclosed:

- HUB-ARC-825's spec was issued after its step a ran.
- HUB-SEC-822 used 31 child calls against a 30 share.
- A git-ignored bytecode cache was rewritten during HUB-TLG-824, by `-I` runs in my own check.
- Two of my own acceptance checks were changed after later approved items superseded what they pinned:
  `checks/HUB-AGT-823.py` (it pinned the template's Observation row and rejected the runner tokens;
  reviewed in HUB-SEC-824, SEC824-04) and `checks/HUB-ARC-824.py` A3 (it pinned contract version
  1.4.0; addendum of `audits/W2-integration-c.txt`). No before-copy of the first was kept.
- HUB-ARC-827's spec was issued after its run (SEC824-05).

## 4. Verification results

| Check | Result | Evidence |
|---|---|---|
| `validate_repo.py` | exit 0 | `audits/W2-integration-b.txt` |
| `python -m unittest discover -s tests` | 881 tests OK | same |
| `loop_auditor.py --min-score 90`, 6 agents | exit 0 each | same |
| `hitl_gate_validator.py`, 7 workflows | exit 0 each | same |
| `agent_compiler.py --check`, 6 agents | exit 0 each | same |
| script contract `--strict`, 27 files | 0 errors, 0 warnings | same |
| acceptance re-runs, 14 items + `owner_quotes` | exit 0 each | same |
| HUB-SEC-821 | FAIL -> remediated under A-W2-1 | `audits/HUB-SEC-821-verdict.md` |
| HUB-SEC-822 | PASS_WITH_RISKS (5 MEDIUM) -> remediated under A-W2-2 | `audits/HUB-SEC-822-verdict.md` |
| HUB-SEC-823 | PASS_WITH_RISKS: SEC822-01..04 CONFIRMED-FIXED, 08 PARTIAL (LOW residual); one new MEDIUM (SEC823-01); 32 hashes match, 6 `NOT PROVIDED` filled in the evidence file | `audits/HUB-SEC-823-verdict.md`, `audits/HUB-SEC-823-evidence.md` |
| HUB-SEC-824 (final) | **PASS**: SEC823-01 CONFIRMED-FIXED; no CRITICAL, HIGH or MEDIUM; 5 LOW; 13 hashes match, 8 `NOT PROVIDED` filled | `audits/HUB-SEC-824-verdict.md`, `audits/HUB-SEC-824-evidence.md` |
| Integration after A-W2-3 | validate_repo 0; 881 tests OK; loop_auditor and `--check` 0 on 6 agents; acceptance re-runs 0; linter PASS | `audits/W2-integration-c.txt` |

## 5. Shared Iteration Ledger

`manifest-w2.md` section 8 (the only copy; not restated here).

## 6. Budget

| Meter | Used | Cap |
|---|---|---|
| Dispatches | 15 | 16 (A-W2-2) |
| Tool calls, main thread since gate 2 (session transcript) | 258 at the HUB-SEC-824 integration | - |
| Tool calls, children (transcript `tool_use`, per evidence file) | 267 | - |
| Total | 525, about 535 with this handoff | about 600; the 480 warning was passed with the owner informed (option B) |

## 7. Open risks (verbatim in `audits/HUB-SEC-823-verdict.md` and `audits/HUB-SEC-822-verdict.md`)

| id | Sev | Risk | Owner |
|---|---|---|---|
| SEC824-01 | LOW | a parent-run (dispatch) observation has no bound; HUB-AGT-824's is deferred to the tooling engineer's next dispatch | orchestrator (contract, standard); cs-agent-designer (template) |
| SEC824-02, 03 | LOW | the tooling row omits the contract default; the default is silent on mixed items; no tool reads the runner token | cs-agent-designer; orchestrator; cs-tooling-engineer |
| SEC824-04, 05 | LOW | my AGT-823 check edited without a before-copy, and its spec has no revision row; ARC-827 spec issued after the run | orchestrator |
| D-ESC-3 pattern | LOW | unfenced envelopes (cs-agent-designer 1/2 in W2) | orchestrator (W3) |
| SEC823-02 | LOW | the six A-W2-2 REQUIRED rows guard decision labels, not clauses | cs-tooling-engineer |
| SEC823-03 | LOW | closure rows AGT-822 S2 (a `none` whose reason says a home is needed) and AGT-823 S1-S2 (label-only tests) are unsupported; "guarded by REQUIRED" overstates in ARC-824 and TLG-824 | orchestrator |
| SEC823-04 | LOW | the closure pointer list has no `standard` or `agent` class | cs-agent-designer; orchestrator |
| SEC823-05 | LOW | "the wave's final verdict" undefined after an amendment; the final verdict's own closure is read by no verdict | orchestrator |
| SEC823-06 | LOW | builder residuals (angle-bracket and blockquote paraphrase, one-word claims, bold S# ids, SKILL.md refusal table stale) | cs-tooling-engineer |
| SEC823-07, 08, 09 | LOW | search rows cannot be hashed; the architect observation has no output path; evidence says "none outside scope" while listing a bytecode cache | orchestrator |
| SEC822-05, 06, 07, 09, 10 | LOW | W3 backlog by decision Q-W2-2-1 | as in the SEC-822 verdict |
| W1/ENV004 | - | shell-less verdict items with empty `checks_run` | orchestrator (W3) |
| S9 note | LOW | `cs-agentic-system-architect.md` carries none of the parent duties of D-OBS-1, D-HASH-1, D-CLOSE-1; they reach it only through `context/` | cs-agent-designer (W3) |

Closure state: AGT-822, AGT-823, ARC-824 and TLG-824 reach `closed` only on a fix or the owner's
acceptance of SEC823-03 at this gate (standard 1.1.0). Hub specs are kept, never purged.

## 8. Items awaiting a human order

- Every commit of section 9, each on its own order. Rollback: `git revert` of that commit.
- The push of `main` (W1 commits 0517a35..375fb72 and any W2 commit). After a push, rollback is a
  revert commit pushed on top.

## 9. Proposed atomic commits (NOT executed - await a per-action human order)

Cut per work unit. `validate_repo.py` and the full suite are verified green on the whole set only,
not on each intermediate cut. Excluded as not from this engagement: `.gemini/compiled_subagents.json`,
`evals/README.md`, `evals/prompts/`, `documentation/delivery/architect-orchestrator-findings.md`,
`scripts/engine_preflight.py`, `scripts/harness_parity_check.py`, `tests/fixtures/**`,
`tests/test_contract_check.py`, `tests/test_engine_preflight.py`, `tests/test_harness_parity_check.py`,
and every other `planning/<engagement>/` folder.

1. `feat(scripts): measure protocol friction per engagement` - `scripts/friction_bench.py`, `tests/test_friction_bench.py` (HUB-TLG-821)
2. `feat(templates): observation row and closure section in work-item specs` - `templates/work-item-spec.md`, `skills/spec-driven-workflow/SKILL.md` and its copies under `.claude/skills/` and `.agents/skills/` (HUB-AGT-821, HUB-AGT-823)
3. `docs(context): spawn contract 1.4.0 and the spec-lifecycle standard` - `context/spawn-contract.md`, `standards/spec-lifecycle.md`, `standards/CLAUDE.md` (HUB-ARC-822, HUB-ARC-824, DV-W2-1)
4. `feat(agents): cite stored verdicts, read back writes, name the NOT PROVIDED place, read closures` - `agents/cs-agentic-system-architect.md`, `agents/cs-agent-security-auditor.md`, `agents/cs-tooling-engineer.md` and their copies under `.claude/agents/` and `.agents/agents/` (HUB-AGT-822, HUB-AGT-823)
5. `feat(skills): refuse missing or paraphrased owner words and check them against the record` - `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `briefing_lib.py`, `owner_words_check.py`, `skills/subagent-briefing/SKILL.md`, `tests/test_subagent_briefing.py`, and the same skill files under `.claude/skills/subagent-briefing/` and `.agents/skills/subagent-briefing/` (HUB-TLG-823, HUB-TLG-824)
6. `test: guard clause text outside comments and Change Log rows` - `tests/test_stale_rules.py` (HUB-TLG-822, HUB-TLG-824)
7. `chore(registration): refresh the hub compile report` - `planning/hub-orchestration/compile-report.json` (ARC-823, ARC-825)
8. `docs(planning): record paradigm-convergence W2` - `planning/paradigm-convergence/**`

## 10. Next (not the default)

W3 (proportional protocol from the bench numbers, plus the LOW backlog of section 7)
needs its own manifest and gate. It is offered, not started.
