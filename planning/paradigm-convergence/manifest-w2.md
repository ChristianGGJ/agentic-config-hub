# Manifest: paradigm-convergence W2 - measurement and W1 backlog (hub plane)

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `paradigm-convergence`, wave W2 (hub plane; B1-B2: nothing under `ecosystems/`) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | `blueprint.md` sections 8 and 10 (IMP-12, IMP-13, IMP-14; new IMP-23, IMP-24); the W1 backlog in `handoff.md` section 7 |
| Owner's order | 2026-11-08: "ok procede con W2" (words of record: `manifest.md` section 0a) |
| Gate 2 | APPROVED 2026-11-08, owner: "ok aprobado, procede con W2" (Q-1 to Q-5 as proposed: ten rows; D-3 observation for scripts/tools and agents/workflows, templates/standards/context exempt; D-5 hub specs stay in planning/ with a closure section, product ecosystems may purge; 10 dispatches, about 600 calls, warn at 480; bench output in planning/paradigm-convergence/bench/) |
| State | CLOSED 2026-11-08 at the W2 final gate (third presentation), owner: "A" - verdict HUB-SEC-824 PASS accepted; LOW findings to the W3 backlog; the SEC823-03 closure rows accepted, so every W2 item is `closed` (standard 1.1.0) |

## 1. Objective and exit condition

Give the hub numbers about its own protocol cost (so W3 decides proportionality from data, not
from Gentle-AI's thresholds), close the spec lifecycle, make "done" include an observation where an
artifact runs, and pay down the W1 backlog that weakens the new gates.

`success_predicate`: every item below PASS, or PASS_WITH_RISKS accepted by the owner;
`validate_repo.py` exit 0; full `unittest` suite green; `loop_auditor.py --min-score 90` on every
changed agent; the friction baseline recorded for at least 3 past engagements; every recompile with
stored evidence; the diff against this manifest empty.

## 2. Discovery facts (Phase 1, read-only, 2026-11-08)

- **Corpus for the friction benchmark.** 22 engagements under `planning/`; 18 have a manifest, 15 a
  handoff. Brief files: `*-brief*.md` (cycles as `-cN`); headless runs `*-run.jsonl` whose final
  `result` line carries `num_turns`, `duration_ms`, `total_cost_usd`, `is_error` (example:
  `hub-tooling-fixes/audits/HUB-SEC-101-run.jsonl`, 45 turns, 3.11 USD, 450 s). 143 audit files carry
  a `VERDICT:` line (110 PASS, 38 FAIL, 40 PASS_WITH_RISKS with variants). Formats differ between
  engagements; interactive ones (this engagement) have no `-run.jsonl` but evidence files with child
  tool calls.
- **No spec lifecycle.** `templates/work-item-spec.md` ends at `## 6. Revisions`; no section says where
  a closed spec's durable knowledge goes.
- **"Done" is conformance only.** `context/spawn-contract.md` section 6 `success_predicate` names the
  acceptance command and scope rows; nothing about observing an artifact run.
- **W1 backlog** (verbatim verdicts in `audits/`): SEC-811 F5; SEC-812 N2 (wording), N3, N4, F8
  residual; SEC-813 T1, T2, T3, C1, O1; the D-ESC pattern (a child declaring `success_predicate`
  with a failing row or a deviation, three times).
- **`evals/`** holds only `prompts/architect-orchestrator/`; there is no protocol-level eval.

## 3. Work items (proposed)

Ids use the free 82x range. Writing children run one at a time. Every spec carries section 0 and is
checked by `checks/owner_quotes.py`; every briefing is generated and audited `--strict`.

| id | Owner | Scope (files) | Blueprint / finding | Acceptance (machine-checkable; full table in the spec) |
|---|---|---|---|---|
| HUB-TLG-821 | cs-tooling-engineer | `scripts/friction_bench.py`, `tests/test_friction_bench.py`, fixtures under `tests/fixtures/friction/` | IMP-12 | offline, stdlib, `--help`/`--json`; per engagement: dispatches, remediation cycles, child turns, cost, duration, verdict counts by kind, decisions and escalations recorded; a metric absent from an engagement is reported `n/a`, never 0; no composite score; fixtures prove each metric moves up and down; script contract `--strict` clean; covered by `validate_repo.py` (scripts/ is already linted) |
| HUB-ARC-821 | cs-agentic-system-architect | `planning/paradigm-convergence/bench/baseline.json`, `bench/README.md` | IMP-12 | the bench run over at least 3 past engagements, stored with the command and the tool's sha256; append-only rule stated |
| HUB-AGT-821 | cs-agent-designer | `templates/work-item-spec.md`, `skills/spec-driven-workflow/SKILL.md` | IMP-13 | new `## 7. Closure` in the template: where each requirement's durable knowledge went (test, validator rule, `context/` row, ADR) or "none", and the purge rule of D-5; the skill gains the same closure step; earlier sections unchanged |
| HUB-ARC-822 | cs-agentic-system-architect | `context/spawn-contract.md` (gated row), `standards/spec-lifecycle.md` (new) | IMP-14, IMP-24, C1 | section 6 `success_predicate` gains the observation row for the artifact classes of D-3; section 8 states that `deviations` non-empty or any FAIL row means `escalation_trigger` or `max_iterations`, never `success_predicate` (IMP-24, quoted into every briefing); C1 wording ("for which `success_predicate` fired", "the threshold that fires first"); the lifecycle standard documents open -> approved -> closed -> exited |
| HUB-AGT-822 | cs-agent-designer | `agents/cs-agentic-system-architect.md`, `agents/cs-agent-security-auditor.md` | N2, N3, N4 | auditor item 3 says the table binds staleness, not coverage, and lists ruled-on files without an attached hash as `NOT PROVIDED`; the orchestrator's gate presentation cites the stored verbatim file of every child's words or verdict it relays, verdicts included; read-back covers `audits/*-verdict.md`, overrides the harness default, and "matches" means the read text equals the intended text; both `loop_auditor >= 90` |
| HUB-TLG-822 | cs-tooling-engineer | `tests/test_stale_rules.py` | T1, T2, T3 (+ W2 clauses) | REQUIRED gains clause text (S9 sentence, "belongs to the list too", the stricter / first-fires wording after ARC-822, "A verdict without this table is malformed", the IMP-24 and observation sentences); HTML comments stripped for REQUIRED; the Change Log exemption limited to table rows inside the log, with a test placing a stale line after the table; FORBIDDEN adds `skills/**/*.md`, `skills/**/*.json`, `workflows/*.md` and reports a glob with zero matches |
| HUB-TLG-823 | cs-tooling-engineer | `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `skills/subagent-briefing/scripts/briefing_lib.py`, `skills/subagent-briefing/scripts/owner_words_check.py` (new), `skills/subagent-briefing/SKILL.md`, `tests/test_subagent_briefing.py` | F8 residual, F5, IMP-23, O1 | a same-level heading inside section 0 is refused; the builder refuses a spec whose S# owner-quote cell is not a substring of a section 0 quote (F5, O1); `owner_words_check.py` generalizes `checks/owner_quotes.py` (a record table + specs dir; zero quotes fail; both quote forms) as a reusable skill tool (IMP-23); one RED test per rule |
| HUB-ARC-823 | cs-agentic-system-architect | the registration of the changed skills and agents, the compile report | - | `checks/recompile.py` after HUB-AGT-821, HUB-TLG-823 and HUB-AGT-822, each with stored evidence |
| HUB-SEC-821 | cs-agent-security-auditor | verdict on TLG-821, ARC-821, AGT-821, ARC-822 | - | PASS or PASS_WITH_RISKS; audited-files table against the attached hashes |
| HUB-SEC-822 | cs-agent-security-auditor | verdict on AGT-822, TLG-822, TLG-823, ARC-823 and the W2 integration | - | same |

**Order:** TLG-821 -> ARC-821 -> AGT-821 -> ARC-822 -> SEC-821 -> AGT-822 -> TLG-823 -> TLG-822 ->
ARC-823 (steps after each compiled change) -> SEC-822 -> integration -> handoff. TLG-822 runs last
among producers because it guards clauses the others write.

**Observation pilot (IMP-14, for D-3).** W2 records an observation row for each runnable artifact it
touches: the briefing builder is observed in use (every W2 briefing it generates, verified byte for
byte against the prompt sent); the friction bench is observed running on the real corpus (ARC-821);
`test_stale_rules.py` is observed in the suite. The ledger carries these rows next to conformance.

## 4. Out of W2

| Item | Reason |
|---|---|
| IMP-15 to IMP-17 (work classes, audit tiers, named-reason delegation) | W3: decided with the W2 baseline at its own gate |
| IMP-18 to IMP-20 (ecosystem envelope, rationale, propagation) | W4, with product-plane manifests |
| IMP-21, IMP-22 | backlog |

## 5. Questions for the gate

- **Q-1. Scope:** the ten rows of section 3. Proposal: yes.
- **Q-2 (D-3). Which artifacts require an observation row in "done":** proposal - scripts and tools
  (observed running on real input), agents and workflows (observed in a real dispatch or run);
  templates, standards and context are exempt (they have no run of their own).
- **Q-3 (D-5). Closed specs:** proposal - specs stay in `planning/<engagement>/specs/` (the hub keeps
  its records), and the closure section records where the durable knowledge went; product ecosystems
  may git-ignore and purge them (as consede-erp does) under their own manifest.
- **Q-4. Budget:** 7 dispatches + 3 in reserve (10); about 600 tool calls including child turns
  (producers 40 each, HUB-TLG-821 and HUB-TLG-823 at 60; verdicts 40; main thread 220). Warning at
  80% (480).
- **Q-5. Bench output location:** `planning/paradigm-convergence/bench/` (an engagement record),
  not `evals/` (the prompt eval sets). Proposal: yes.

## 6. Rollback

Tracked scope files are copied with sha256 to `planning/paradigm-convergence/baseline-w2/` before the
first write; new files are deleted; the registration is recompiled from restored sources. No commit
by any agent; the handoff proposes commit cuts per work unit.

## 7. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Heterogeneous engagement formats make bench metrics incomparable | MEDIUM | `n/a` instead of 0; per-metric source documented; no composite score | cs-tooling-engineer |
| R2 | The observation row becomes another text check (Goodhart) | MEDIUM | the row records what was run and its output path; the auditor checks it against the stored evidence | orchestrator |
| R3 | IMP-24 sentence makes children escalate more often | LOW | the bench counts escalations before and after | orchestrator |
| R4 | Builder changes (TLG-823) break briefing for every role | HIGH | RED tests first; full suite; HUB-SEC-822; baselines | cs-tooling-engineer |
| R5 | `manifest.md` 0a now holds one non-ASCII line (the owner's accented "si" of the W1 commit order, kept as typed) | LOW | language exception for the owner's verbatim words, as in `audits/README.md` | orchestrator |

## 7a. Deviations

| id | Deviation | Disposition |
|---|---|---|
| DV-W2-1 | `standards/CLAUDE.md` indexes 5 standards; the new `standards/spec-lifecycle.md` is not listed (a counted invariant). The file is not on any W2 row | proposed to the owner at the next gate as a one-line amendment; not written |
| DV-W2-2 | Spec r1 of HUB-TLG-821 defined `verdicts` wrongly (counted every VERDICT line); found by running the tool on the real corpus | spec r2 and a second cycle; first baseline discarded |
| DV-W2-3 | `templates/work-item-spec.md` section 7 says "Filled when the item closes, not at issue"; standard 1.1.0 (D-CLOSE-1) fills it at `done`, before the verdict. The template is not on any A-W2-2 row | APPROVED 2026-11-08, owner: "A" - the template joins the scope of HUB-AGT-823 (same dispatch) |
| DV-W2-4 | Row HUB-TLG-824 of A-W2-2 says "builder" without naming the gate-tool files; the builder refused spec r1 (Gated files `none`). Spec r2 names `spawn_brief_builder.py` and `briefing_lib.py` - the files the row's change lives in - and takes the control-plane budget (60) | disclosed to the owner at the W2 final gate; no file beyond the row's change |

## 7b. Amendment A-W2-1 (APPROVED 2026-11-08, owner: "ok aprobado, procede con la enmienda"; dispatch cap 10 -> 12)

Remediation of HUB-SEC-821 (verbatim verdict: `audits/HUB-SEC-821-verdict.md`):

| Step | Owner | Findings | Change |
|---|---|---|---|
| TLG-821 cycle 3 (its last) | cs-tooling-engineer | SEC821-01, 03 (tool part), 11 | verdict lines read after stripping leading `*`, backticks, `>` and spaces; per engagement `unclassified` and `items_without_verdict`; a verdict file without a line falls back to the report; run files without a result line, decode replacements and a missing `--engagement` go to `skipped` / exit 2; fixtures copied from the corpus forms |
| ARC-821 redo | orchestrator | SEC821-02, 03, 04 | new run stored append-only as `baseline-2026-11-08b.json`; the first run's `verdicts` column marked invalid; README limits corrected; one engagement cross-checked by hand per verdict form (plain, bold, backticks) |
| AGT-821 cycle 2 | cs-agent-designer | SEC821-05, 07, 08 | template section 3 gains an `Observation` row (command, input, output path, or `exempt: <class>`); the purge sentence aligned with the standard (purge only at `exited`; a `none` row needs a reason that says why no lasting home is needed) in template and skill |
| ARC-822 r2 | orchestrator | SEC821-05, 06, 07, 09, 10 | contract section 7 gains the parent's observation step; section 8 rule reworded (declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation; added to the closed list); standard aligned; specs issued after the fact for HUB-ARC-821 and HUB-ARC-822 with the RED run on `baseline-w2`; ledger gains an observation column; AGT-821 check compares sections 0-6 byte for byte |
| AGT-822 scope + | cs-agent-designer | SEC821-12 | `agents/cs-tooling-engineer.md` restates `success_predicate` without the observation: aligned in the same dispatch |
| one-line amendment | orchestrator | DV-W2-1 | `standards/CLAUDE.md` lists `spec-lifecycle.md` and counts 6 standards |
| backlog W3 | - | auditor ENV004 | a shell-less verdict item cannot satisfy ENV004 with an empty `checks_run`; decide in W3 whether reads count as checks or ENV004 exempts phase-1 verdict items |

Budget: dispatches used 4 of 10; with this amendment the plan needs 10 (TLG-821 c3, AGT-821 c2, AGT-822, TLG-823, TLG-822, SEC-822) and leaves no reserve. Proposed cap 12.

## 7c. Amendment A-W2-2 (APPROVED 2026-11-08, owner: "Ok aprovao con las recomendaciones" - D-OBS-1, D-HASH-1, D-CLOSE-1 as proposed; Q-W2-2-1 no; Q-W2-2-2 dispatch cap 12 -> 16; option B chosen at the W2 final gate: "B")

Remediation of the five MEDIUM findings of HUB-SEC-822 (verbatim verdict:
`audits/HUB-SEC-822-verdict.md`). The LOW findings (SEC822-05, 06, 07, 09, 10) stay in the W3
backlog unless Q-W2-2-1 folds two of them in.

| Step | Owner | Findings | Change | Acceptance (machine-checkable) |
|---|---|---|---|---|
| HUB-TLG-824 | cs-tooling-engineer | SEC822-01, 03 | builder: refuse a section 0 with zero owner quotes; every S# row whose second cell is not a `<...>` placeholder is a quote claim that must be in straight double quotes and inside an owner quote. `tests/test_stale_rules.py`: REQUIRED matched over the same Change-Log-exempt lines as FORBIDDEN, so a clause kept only in a log row is reported. One RED test per rule; the child runs the spec's observation and lists it in `checks_run` (D-OBS-1) | `checks/HUB-TLG-824.py` exit 0 (RED on the current tree first); full suite and `validate_repo.py` green |
| HUB-AGT-823 | cs-agent-designer | SEC822-02, 04, 08 | auditor item 3: `NOT PROVIDED` hashes are filled by the parent in `audits/<item>-evidence.md`, never in the verdict file (D-HASH-1); the auditor reads every spec's section 7 in a wave's final verdict (D-CLOSE-1); tooling engineer `success_predicate`: the child runs the spec's observation and lists it in `checks_run` (D-OBS-1); template section 7: filled at `done`, before the wave's final verdict (DV-W2-3, owner: "A") | `checks/HUB-AGT-823.py` exit 0; `loop_auditor.py --min-score 90` on the 2 agents |
| HUB-ARC-824 | orchestrator (gated rows: `context/spawn-contract.md`, `standards/spec-lifecycle.md`) | SEC822-02, 04, 08 | contract 1.4.0: section 7 step 4 - a writing child runs the observation and lists it in `checks_run`, the parent re-runs it; step 5 - the parent fills `NOT PROVIDED` hashes in its evidence file. Standard 1.1.0: section 7 is filled at `done` (acceptance passed on the parent's re-run), the wave's final verdict reads it, `closed` follows the verdict. Section 7 filled on every W2 spec before HUB-SEC-823 | `checks/HUB-ARC-824.py` exit 0 (RED on the current tree first) |
| HUB-ARC-825 | orchestrator | - | recompile after AGT-823 and after TLG-824 (`checks/recompile.py`, evidence stored) | `extra` empty, git unchanged, `agent_compiler.py --check` exit 0 |
| HUB-SEC-823 | cs-agent-security-auditor | re-audit | disposition of SEC822-01..04, 08; verdict on TLG-824, AGT-823, ARC-824 and the closure sections; audited-files table | PASS or PASS_WITH_RISKS with no MEDIUM left on these five |

**Decisions proposed (defaults):**

- **D-OBS-1.** A writing child whose spec names an observation runs it on the real input and lists
  it in `checks_run`; the parent re-runs it (step 4). This makes SEC822-08's "the rule did not bind
  the child" checkable on return.
- **D-HASH-1.** `NOT PROVIDED` hashes go in the parent's `audits/<item>-evidence.md` (section
  "Hashes for NOT PROVIDED rows"), from the before-snapshot; the stored verdict stays verbatim.
- **D-CLOSE-1.** Section 7 is filled at `done`, before the wave's final verdict, so the auditor can
  read it; `closed` follows the verdict. The human at the `exited` gate sees the closures in the
  handoff.

**Questions for this gate:**

- **Q-W2-2-1.** Fold SEC822-09 (owner_words_check traceback on an undecodable spec) and SEC822-10
  (indented or setext headings in the Change Log exemption) into HUB-TLG-824? Same files, same
  owner, no extra dispatch. Default: no (the owner chose the MEDIUM findings).
- **Q-W2-2-2.** Budget: dispatches 10 used; this plan needs 3 (TLG-824, AGT-823, SEC-823) plus 3
  remediation reserve: cap 12 -> 16 (within the "about 18" of option B). Tool calls: about 300
  used; the cap stays about 600, warn at 480.

**Order:** ARC-824 (contract and standard first, so the children's briefings quote the new
contract) -> AGT-823 -> ARC-825a -> TLG-824 -> ARC-825b -> W2 specs section 7 -> integration ->
HUB-SEC-823 -> handoff. Writers run sequentially.

**Rollback:** every touched tracked file is copied with sha256 to
`planning/paradigm-convergence/baseline-w2b/` before the first write; new files are deleted; the
registration is recompiled from restored sources. No commit by any agent.

## 7d. Amendment A-W2-3 (APPROVED 2026-11-08 at the W2 final gate, second presentation, owner: "B")

Remediation of HUB-SEC-823 SEC823-01 (verbatim verdict: `audits/HUB-SEC-823-verdict.md`), as option B described it:
contract and template say who runs the observation; one re-audit; 2 dispatches (cap 16 holds); the tool-call budget
passes the 480 warning (the owner was told) and stays under about 600. LOW findings SEC823-02..09 go to W3.

| Step | Owner | Change | Acceptance |
|---|---|---|---|
| HUB-ARC-826 | orchestrator (gated row: `context/spawn-contract.md`) | step 4: the spec's Observation row names its runner; D-OBS-1 binds a child only when the row names the child; an observation that is a dispatch (an agent or a workflow) names the parent, which runs it after the return and records it, and the child's `success_predicate` does not wait for it. Contract 1.4.1 | `checks/HUB-ARC-826.py` exit 0 (RED first) |
| HUB-AGT-824 | cs-agent-designer | template Observation row names the runner (`child` or `parent (dispatch)`); `cs-tooling-engineer.md` `success_predicate`: when the spec assigns the observation to the child | `checks/HUB-AGT-824.py` exit 0 (RED first); loop_auditor >= 90 |
| HUB-ARC-827 | orchestrator | recompile after HUB-AGT-824 | `extra` empty, git unchanged, `--check` 0 |
| HUB-SEC-824 | cs-agent-security-auditor | re-audit of SEC823-01 on ARC-826 and AGT-824 | no MEDIUM left on SEC823-01 |

**Rollback:** copies with sha256 under `planning/paradigm-convergence/baseline-w2c/` before the first write. No commit by any agent.

## 8. Ledger

| Item | State | Cycles | Evidence | Observation (D-3) |
|---|---|---|---|---|
| HUB-TLG-821 | cycle 1 returned clean (prompt identical, envelope PASS, sha256 match, git unchanged, 6 child calls; acceptance 8/8). The baseline run exposed a parent spec error: `verdicts` counted every VERDICT line (evidence, attachments, duplicate report/verdict). Spec r2 defines auditor verdicts only; the check now fails on r1 (A2, A5). Cycle 2 returned clean (prompt identical, envelope PASS, sha256 match, git unchanged, 9 child calls; acceptance 8/8); verdict counts cross-checked by hand on 3 engagements, all match. Observation: ran on the real corpus. HUB-SEC-821 FAIL (SEC821-01: bold and backtick verdict lines dropped). Spec r3; the check gains an independent corpus oracle and fails on r2. Cycle 3 returned clean (prompt identical, envelope PASS, sha256 match, git unchanged, 11 child calls); acceptance 10/10, the independent oracle matches every engagement | 3/3 | `audits/HUB-TLG-821-evidence.md` | `py scripts/friction_bench.py --planning planning --json` on the real corpus -> `bench/baseline*.json` (re-run after cycle 3) |
| HUB-ARC-821 | done: baseline of 22 engagements (15 measured: 293 dispatches, 14240 child turns, ~337 USD, ~20 h), tool sha256 recorded, append-only rule, limits and observation row in `bench/README.md` Redone under A-W2-1: second run `bench/baseline-2026-11-08b.json` (tool r3), first run's verdicts column marked invalid, README limits corrected, hand check per verdict form (bold, backticks, plain) matches; corpus verdicts PASS 8 / PASS_WITH_RISKS 49 / FAIL 30 | - | `bench/baseline-2026-11-08b.json` | exempt: planning record (the bench run is TLG-821's observation) |
| HUB-AGT-821 | returned clean (prompt identical, envelope PASS, sha256 match, git unchanged, 8 child calls); ARC-823a recompile with evidence (3 pending, extra none); full acceptance PASS 6/6. HUB-SEC-821 PASS_WITH_RISKS (SEC821-05, 07, 08). Cycle 2 returned clean (prompt identical, envelope PASS, sha256 match, git unchanged, 8 child calls); ARC-823b recompile with evidence; full acceptance PASS 9/9 | 2/3 | `audits/HUB-AGT-821-evidence.md`, `audits/ARC-823a-diff.json` | exempt: template |
| HUB-ARC-822 | done by the orchestrator on its gated row: spawn-contract 1.3.0 (observation row D-3; IMP-24 exit-condition rule in section 8; C1 wording) and `standards/spec-lifecycle.md`; read back; acceptance PASS 7/7. Disclosed: `standards/CLAUDE.md` still says 5 standards and does not list the new file - not in this row, left for the owner (DV-W2-1) | 0/3 | `checks/HUB-ARC-822.py` | exempt: context/standards |
| HUB-AGT-822 | returned clean (prompt identical, envelope PASS, sha256 match, git unchanged, 13 child calls; scope widened to cs-tooling-engineer.md by A-W2-1); ARC-823c recompile with evidence (7 pending, extra none); full acceptance PASS 8/8 | 1/3 | `audits/HUB-AGT-822-evidence.md`, `audits/ARC-823c-diff.json` | the changed auditor rules ran in a real dispatch: HUB-SEC-822 (its verdict is checked against them on return) Recorded after the run (SEC822-08: the first text of this cell was written before it): auditor - `audits/HUB-SEC-822-verdict.md` carries the audited-files table (34 hashes, all equal to the current files), 2 `NOT PROVIDED` rows (a search over `specs/*.md` and a corpus search, not single files) and the staleness-not-coverage statement. Tooling engineer - HUB-TLG-823 and HUB-TLG-822 were dispatched after ARC-823c compiled the new row (`ARC-823c-diff.json` 18:58, briefs 18:58 and 19:06), and neither report records an observation on real input: the parent ran both (owner_words_check on 18 specs, the guard in the full suite). The rule did not bind the child; open risk. Architect - relay citing the stored verdict file: at the W2 final gate |
| HUB-TLG-822 | returned clean (prompt identical to the brief built by the new HUB-TLG-823 builder, envelope PASS, sha256 match, git unchanged, 17 child calls); full acceptance PASS 7/7 | 1/3 | `audits/HUB-TLG-822-evidence.md` | the guard ran in the full suite on the real tree: 877 tests OK (`audits/W2-integration.txt`) |
| HUB-TLG-823 | returned with `escalation_trigger` and A4 FAIL - the correct declaration under the IMP-24 rule: the parent's check fixture lacked the A-W2-1 quote added to HUB-AGT-822.md after the check was written (parent error, fixture corrected, not weakened). Prompt identical, envelope PASS, git unchanged, nothing outside scope, 27 child calls; ARC-823d recompile with evidence (9 pending, extra none); full acceptance PASS 8/8 | 1/3 | `audits/HUB-TLG-823-evidence.md`, `audits/ARC-823d-diff.json` | `py skills/subagent-briefing/scripts/owner_words_check.py --record planning/paradigm-convergence/manifest.md --specs planning/paradigm-convergence/specs` on the 18 real specs: exit 0; the builder is observed on the HUB-TLG-822 briefing (prompt identity checked on return) |
| HUB-ARC-823 | steps a-d done with `checks/recompile.py` (a: spec-driven-workflow; b: spec-driven-workflow c2; c: three agents; d: subagent-briefing), each with dry-run, snapshot diff, extra none, git unchanged | - | `audits/ARC-823{a,b,c,d}-diff.json` | exempt: generated registration (checked by --check) |
| HUB-SEC-821 | returned, parent-verified (prompt identical, git unchanged, no touched file, 29 child calls; the 14 audited-file hashes match: not stale): VERDICT FAIL - TLG-821 FAIL (SEC821-01 HIGH), ARC-821 FAIL (SEC821-02 HIGH), AGT-821 and ARC-822 PASS_WITH_RISKS, ARC-823a PASS. SEC821-01 confirmed by the parent: of 123 first VERDICT lines in SEC files, 62 are bold and 2 in backticks. Envelope FAIL ENV004 (success_predicate with empty checks_run): malformed handoff 1/2 of the auditor role; the contract gives a shell-less auditor no checks to list (also seen in W1). Amendment A-W2-1 proposed to the owner | 1 | `audits/HUB-SEC-821-verdict.md` | exempt: verdict |
| HUB-SEC-822 | returned, parent-verified (prompt identical, envelope PASS bound to phase 1, git unchanged, no touched file, 31 child calls - 1 over the 30 child share, item total within 40; the 34 audited-file hashes match: not stale; 2 `NOT PROVIDED` rows are searches, not files): VERDICT PASS_WITH_RISKS - TLG-821, ARC-821, AGT-821, ARC-823 PASS; ARC-822, AGT-822, TLG-822, TLG-823 and integration PASS_WITH_RISKS; no CRITICAL or HIGH. HUB-SEC-821: 11 CONFIRMED-FIXED, SEC821-08 PARTIAL. Findings SEC822-01..04, 08 MEDIUM; 05, 06, 07, 09, 10 LOW. Disposition: owner, at the W2 final gate | 1 | `audits/HUB-SEC-822-verdict.md`, `audits/HUB-SEC-822-evidence.md` | exempt: verdict |
| HUB-ARC-824 | contract 1.4.0 (D-OBS-1 step 4, D-HASH-1 step 5, frontmatter version) and standard 1.1.0 (`done` state, D-CLOSE-1) written on the gated row and read back; RED proven before (`audits/HUB-ARC-824-red.txt`); check A1-A5, A7 PASS, A6 (section 7 on every W2 spec) open until the end of A-W2-2. Section 7 appended to the 13 W2 specs (line endings kept, ASCII); full acceptance PASS 7/7 | 0/3 | `checks/HUB-ARC-824.py` | exempt: context/standards |
| HUB-AGT-823 | returned clean (prompt identical, envelope PASS, sha256 match, git unchanged, nothing outside scope, 15 child calls); ARC-825a recompile with evidence (5 pending, extra none); registration --check 0 on all 6 agents; full acceptance PASS 8/8 | 1/3 | `audits/HUB-AGT-823-evidence.md`, `audits/ARC-825a-diff.json` | tooling engineer: observed in the HUB-TLG-824 dispatch - its `checks_run` lists the spec's observation (`audits/HUB-TLG-824-report.md`, `-observation.txt`); auditor: observed in HUB-SEC-823 - `audits/HUB-SEC-823-verdict.md` carries the closure read of 13 specs and 24 rows (D-CLOSE-1) and lists 6 `NOT PROVIDED` rows file by file; the parent filled them in `audits/HUB-SEC-823-evidence.md` (D-HASH-1, first use). Recorded clean under the reading that D-OBS-1 binds a child whose spec assigns it the observation; this spec assigned it to the parent (HUB-SEC-823 SEC823-01 finds the contract does not say so) |
| HUB-ARC-825 | a: recompile of cs-agent-security-auditor and cs-tooling-engineer (5 pending, extra none, missing none, git unchanged); b: recompile of subagent-briefing through cs-tooling-engineer (5 pending, extra none, missing none, git unchanged); --check 0 on all 6 agents. Spec issued after step a ran (the SEC821-09 lapse again; disclosed) | - | `audits/ARC-825a-diff.json`, `audits/ARC-825b-diff.json` | exempt: generated registration (checked by --check) |
| HUB-TLG-824 | returned clean (prompt identical, envelope PASS, sha256 match, git unchanged, nothing outside scope - one git-ignored bytecode cache under `skills/subagent-briefing/scripts/__pycache__/` rewritten by `-I` runs, which drop PYTHONDONTWRITEBYTECODE; 29 child calls of 50); no test line removed against `baseline-w2b`; 4 new tests; ARC-825b recompile; full acceptance PASS 9/9 | 1/3 | `audits/HUB-TLG-824-evidence.md`, `audits/ARC-825b-diff.json` | D-OBS-1 held: the child's `checks_run` lists both observation commands (exit 0); parent re-run stored at `audits/HUB-TLG-824-observation.txt` (builder briefs `specs/HUB-AGT-823.md`, 333 lines, exit 0; the guard on the real tree, 10 tests OK). This is also HUB-AGT-823's observation of the tooling engineer's row |
| HUB-SEC-823 | returned, parent-verified (prompt identical, envelope PASS bound to phase 1, git unchanged, no touched file, 28 child calls; the 32 audited-file hashes match: not stale; 6 `NOT PROVIDED` rows filled in the evidence file): VERDICT PASS_WITH_RISKS - TLG-824, AGT-823, ARC-825, closures, integration PASS; ARC-824 PASS_WITH_RISKS (SEC823-01 MEDIUM: D-OBS-1 cannot be met by a child whose observation is a dispatch). SEC822-01, 02, 03, 04 CONFIRMED-FIXED; 08 PARTIAL (LOW residual): the amendment's target, no MEDIUM left on the five, is met. LOW: SEC823-02..09. Closure read: AGT-822, AGT-823, ARC-824 and TLG-824 reach `closed` only on a fix or the owner's acceptance. Disposition: owner, at the W2 final gate | 1 | `audits/HUB-SEC-823-verdict.md`, `audits/HUB-SEC-823-evidence.md` | exempt: verdict |
| HUB-ARC-826 | contract 1.4.1 written on the gated row and read back (step 4: the spec's Observation row names its runner; D-OBS-1 binds the child only as runner; a dispatch is the parent's; default by artifact type); RED proven before (`audits/HUB-ARC-826-red.txt`); acceptance PASS 4/4 | 0/3 | `checks/HUB-ARC-826.py` | exempt: context/ |
| HUB-AGT-824 | returned with `escalation_trigger` and A4 FAIL - the correct declaration: the parent's HUB-AGT-823 check pinned template sections 0-6 to `baseline-w2b` and rejected the runner tokens this spec required (parent error; the 823 check now ignores only the Observation row superseded by A-W2-3 and accepts the two runner tokens; disclosed, every other byte still pinned). **Envelope MALFORMED** (not in a fenced json block): malformed handoff 1/2 of cs-agent-designer; the content is complete and parseable. Prompt identical, git unchanged, nothing outside scope, written-file hashes match, 8 child calls; ARC-827 recompile; full acceptance PASS 5/5 after the check fix. Decision D-ESC-3, owner: "A" - accepted as parent-verified (as D-ESC-2 in W1); the pattern of unfenced envelopes goes to W3 | 1/3 | `audits/HUB-AGT-824-evidence.md`, `audits/ARC-827-diff.json` | runner parent (dispatch): the tooling engineer's row is not yet observed (its next dispatch); template exempt |
| HUB-ARC-827 | recompile of cs-tooling-engineer (3 pending, extra none, missing none, git unchanged) | - | `audits/ARC-827-diff.json` | exempt: generated registration |
| HUB-SEC-824 | returned, parent-verified (prompt identical, envelope PASS bound to phase 1, git unchanged, no touched file, 28 child calls; the 13 audited-file hashes match: not stale; 8 `NOT PROVIDED` rows filled in the evidence file): **VERDICT PASS** - SEC823-01 CONFIRMED-FIXED; ARC-826, AGT-824, the parent's AGT-823 check change, ARC-827 and the 3 new closures PASS; no CRITICAL, HIGH or MEDIUM. LOW SEC824-01..05 to W3. Disposition: owner, at the W2 final gate | 1 | `audits/HUB-SEC-824-verdict.md`, `audits/HUB-SEC-824-evidence.md` | exempt: verdict |
