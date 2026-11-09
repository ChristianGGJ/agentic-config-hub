# Manifest: paradigm-convergence W3 - proportional governance (hub plane)

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `paradigm-convergence`, wave W3 (hub plane; B1-B2: nothing under `ecosystems/`) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | `blueprint.md` sections 7.1, 7.5, 7.7, 10 (IMP-15, IMP-16, IMP-17; decisions D-1, D-2, D-4); the W2 LOW backlog in `handoff-w2.md` section 7 |
| Owner's order | 2026-11-08: "Ok haz los comits y comienza W3" (words of record: `manifest.md` section 0a) |
| Gate 3 | APPROVED 2026-11-08, owner: "Ok procede con las recomendaciones" (D-1 (a) inline manifest + explicit reply; D-2 (b) the orchestrator delegates S to one child and re-runs the acceptance; D-4 yes, passive audit for S only; Q-4 yes, SEC823-02 folded into HUB-TLG-831; Q-5 yes, the S-overhead comparison moves to the W4 handoff; Q-6 8 dispatches, 650 tool calls, warn at 520) |
| State | CLOSED 2026-11-08 at the W3 final gate (second presentation), owner: "A y realiza los comits" - verdict HUB-SEC-832 PASS accepted; LOW findings to the backlog |

## 1. Objective and exit condition

Make the protocol's cost follow the work's risk, not its size. A small, reversible, one-lane change
should not pay for a manifest file, a spec, a briefing and an adversarial audit; an irreversible one
must keep every gate it has today. The class decides the gate, the artifacts, the audit depth and
what "done" needs. The invariants of `blueprint.md` section 6 are unchanged. I1 (a hard gate before
M, L and IRREVERSIBLE work), I2 (nobody audits their own work) and I8 (every irreversible action is
gated) hold for every class.

`success_predicate`:

- every item PASS, or PASS_WITH_RISKS accepted by the owner;
- `validate_repo.py` exit 0;
- the full `unittest` suite green;
- `loop_auditor.py --min-score 90` on every changed agent;
- `hitl_gate_validator.py` PASS on every changed workflow;
- conformance tests prove that an irreversible step is always gated whatever its class, and the builder refuses a class S spec without a real acceptance command; that the parent re-runs that command before an S item closes is the contract's rule (section 11), not a tool's (A-W3-1, SEC831-05);
- the diff against this manifest is empty.

## 2. Discovery facts (Phase 1, read-only, 2026-11-08)

**Friction bench on the current corpus** (`py scripts/friction_bench.py --planning planning`, 22 engagements):

| Journey | Engagements | Dispatches | Child turns | Cost | Time | Verdicts |
|---|---|---|---|---|---|---|
| Smallest (dotfiles ports) | 3 | 2 | 36-46 | about 1.5 USD | 6-9 min | 0 PASS, 3 PASS_WITH_RISKS |
| Largest | consede-erp-improve, godot-amendment-001 | 72 and 54 | 3707 and 2993 | 83 and 72 USD | 4.8 and 4.4 h | 2 / 7 / 7 and 0 / 5 / 5 (PASS / PWR / FAIL) |

- **Verdicts across the corpus:** 8 PASS, 49 PASS_WITH_RISKS, 30 FAIL. On M and L work the auditor finds a FAIL about once in three verdicts, which argues for keeping it there.
- **This engagement's W2:**
  - 15 dispatches and about 535 tool calls, for 2 scripts, 1 standard, 1 contract revision and 3 agent edits;
  - 7 of the dispatches were remediation or re-audit;
  - planned at 6 dispatches and 450 calls.
- **No class field exists.** No spec, manifest, workflow or tool records a work class. The bench cannot group journeys by class today, so it cannot yet show "lower overhead on S journeys" (blueprint W3 acceptance). The first S journeys have to happen first (see Q-5).
- **Gate tool.** `hitl_gate_validator.py` gates on `irreversible` and `requires_approval` per step (rules R1 and R2). It reads no class.
- **Lanes.** The orchestrator writes no skill, agent, workflow, template or script content (`context/agent-lanes.md` section 2). Option D-2(c) would need a lane change on a gated row.

## 3. Work items (proposed)

| Item | Owner | Files | Implements | Acceptance (machine-checkable) |
|---|---|---|---|---|
| HUB-ARC-831 | orchestrator (gated rows: `context/spawn-contract.md`, and `context/agent-lanes.md` only if D-2(c)) | the contract gains a "Work classes" section: the S/M/L/IRREVERSIBLE table, the resume test, the six high-risk items, "when unclear, the higher class", reclassify after discovery; what each class requires (gate per D-1, executor per D-2, audit depth per D-4, done layers); delegation only for a named reason (IMP-17) | IMP-15, 16, 17 | `checks/HUB-ARC-831.py` exit 0 (RED first); clause literals guarded by `tests/test_stale_rules.py` (after HUB-TLG-831) |
| HUB-AGT-831 | cs-agent-designer | `agents/cs-agentic-system-architect.md` (propose a class at the gate; inline S manifest per D-1; the named delegation reason in every spec); `agents/cs-agent-security-auditor.md` (focused and full lenses by class; passive tier per D-4); `templates/work-item-spec.md` (Work class field and the named delegation reason); `workflows/design-ecosystem.md` (class at the manifest step; IRREVERSIBLE steps keep `requires_approval`) | IMP-15, 16, 17 | `checks/HUB-AGT-831.py` exit 0; loop_auditor >= 90 on both agents; `hitl_gate_validator.py` PASS on the workflow |
| HUB-TLG-831 | cs-tooling-engineer | `skills/subagent-briefing/scripts/**` (the builder refuses a spec without a work class or with class S plus a high-risk marker; it refuses an IRREVERSIBLE spec without a rollback and a gated-files row); `tests/` conformance: an IRREVERSIBLE step is always gated (hitl fixtures with and without a class) and an S item never closes without a second-party acceptance run (fixture specs and ledger rows); `tests/test_stale_rules.py` guards the new clause text, not only labels (SEC823-02); `scripts/friction_bench.py` reports the class per item when a spec carries one | IMP-15, 17 + SEC823-02 | `checks/HUB-TLG-831.py` exit 0 (RED first); linter `--strict` clean; full suite green |
| HUB-ARC-832 | orchestrator | recompile after AGT-831 and TLG-831 (spec issued before the run, SEC824-05) | - | `extra` empty, git unchanged, `--check` 0 |
| HUB-SEC-831 | cs-agent-security-auditor | verdict on ARC-831, AGT-831, TLG-831, every W3 section 7 and the integration | - | PASS or PASS_WITH_RISKS accepted by the owner |

**Order:**

1. ARC-831 (the contract first, so the briefings quote it).
2. AGT-831.
3. ARC-832a.
4. TLG-831.
5. ARC-832b.
6. Section 7 of every W3 spec.
7. Integration.
8. SEC-831.
9. Handoff.

Writers run sequentially. Each spec names its observation runner (contract 1.4.1).

## 4. Out of W3

- The remaining W2 LOW backlog stays listed in `handoff-w2.md` section 7 unless Q-4 takes part of it: SEC822-05..10, SEC823-03..09, SEC824-01..05, ENV004 and the unfenced-envelope pattern.
- The ecosystem standard and the pilot (W4).
- IMP-21 and IMP-22 (backlog).

## 5. Questions for the gate (each with the W2 data and a default)

- **D-1. Gate for class S.**
  - (a) Your explicit reply to an inline manifest in chat: a few lines with your request verbatim, the files and the acceptance check. Your words are recorded in `manifest.md` 0a, as today.
  - (b) A manifest file, as today.
  - **Default (a).** Your reply is the gate either way. The file adds a write and a read-back for work that a `git diff` already explains.
- **D-2. Who executes class S work.**
  - (a) You run the owning specialist as the main thread, with no spawn.
  - (b) The orchestrator still delegates, to one child with a short brief, and re-runs the acceptance as the second party.
  - (c) The orchestrator works inline (needs a lane change in `context/agent-lanes.md`).
  - **Default (b).** It keeps the lanes and I2 without new machinery. The smallest journeys in the corpus cost 2 dispatches, about 40 child turns and about 1.5 USD.
- **D-4. Passive audit tier for class S.**
  - Yes: S closes on deterministic checks plus the parent's re-run, with no auditor dispatch.
  - No: the auditor always.
  - **Default yes, for S only.** M, L and IRREVERSIBLE keep the auditor; the corpus shows it finding a FAIL in about 1 of 3 verdicts on that work. An S item is by definition reversible, in one lane, and free of every high-risk item.
- **Q-4. W2 backlog.** Fold SEC823-02 (the guard checks clause text, not labels) into HUB-TLG-831, since that item writes new clause guards anyway? **Default yes.** Everything else stays in the backlog.
- **Q-5. The blueprint's "benchmark shows lower overhead on S journeys".**
  - It cannot be proven inside W3, because no S journey exists yet.
  - Proposal: W3 makes the class measurable (the bench reads it), and the comparison is recorded after the first S journeys, at the W4 handoff.
  - **Default: accept that move.**
- **Q-6. Budget.**
  - Blueprint figure: 10 dispatches and 650 tool calls, metered from the transcript and the evidence files.
  - Warning at 80%.
  - **Proposal:** 8 dispatches (5 items plus 3 remediation reserve) and 650 calls. W2's overrun (15 against 6) came from remediation rounds; the cap makes the next one a decision for you, not a default.

## 6. Rollback

Before the first write, every tracked scope file is copied with its sha256 to
`planning/paradigm-convergence/baseline-w3/`; each check is copied there too before it is ever edited
(SEC824-04). New files are deleted. The registration is recompiled from the restored sources. No
commit by any agent; the handoff proposes commit cuts.

## 7. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Class S weakens I1 or I2 if adopted naively | HIGH | your decisions D-1, D-2 and D-4; the conformance tests (S never closes without a second-party run; IRREVERSIBLE always gated); "when unclear, the higher class" | owner; orchestrator |
| R2 | Misclassification: a high-risk change filed as S | HIGH | the builder refuses S plus a high-risk marker; you confirm the class at every gate; reclassify after discovery | orchestrator |
| R3 | Rule churn without measurement (blueprint R8) | MEDIUM | the bench reads the class; the thresholds are revisited only with a measured delta (Q-5) | orchestrator |
| R4 | Another round of re-audit amendments | MEDIUM | the budget cap (Q-6); LOW findings go to the backlog by default | orchestrator |

## 7b. Amendment A-W3-1 (APPROVED 2026-11-08 at the W3 final gate, owner: "A")

Remediation of the five MEDIUM findings of HUB-SEC-831 (verbatim verdict: `audits/HUB-SEC-831-verdict.md`).

| Step | Owner | Findings | Change | Acceptance |
|---|---|---|---|---|
| HUB-ARC-833 | orchestrator (gated rows: `context/spawn-contract.md`, `AGENTS.md`) | SEC831-01, 02, 03, 04, 05 | contract 1.5.1: section 7 step 5 and `AGENTS.md` except class S (it closes on the second party's re-run, section 11, D-4); section 11: an item the orchestrator owns is never class S; a class S spec carries sections 0 to 3, and its short briefing is the builder's output; HUB-ARC-832 gets its Work class row; this manifest's success_predicate says what the tests prove (the builder requires a real acceptance command for S; closure itself is the parent's re-run, not a tool) | `checks/HUB-ARC-833.py` exit 0 (RED first) |
| HUB-AGT-832 | cs-agent-designer | SEC831-01, 02 | architect On-return paragraph: except class S; template Work class row: class S needs sections 0 to 3 | `checks/HUB-AGT-832.py` exit 0; loop_auditor >= 90 |
| HUB-TLG-832 | cs-tooling-engineer | SEC831-05 | builder: class S needs a fenced block after the Acceptance command label holding a non-empty command that is not a placeholder; RED tests | `checks/HUB-TLG-832.py` exit 0 |
| HUB-ARC-834 | orchestrator | - | recompile after AGT-832 and TLG-832 (spec issued before the run) | `extra` empty, `--check` 0 |
| HUB-SEC-832 | cs-agent-security-auditor | re-audit | disposition of SEC831-01..05 | no MEDIUM left on the five |

Budget: 3 more dispatches (6 of 8); the call cap stays 650. LOW findings SEC831-06..13 go to the backlog.

## 7a. Deviations

| id | Deviation | Disposition |
|---|---|---|
| DV-W3-1 | Row HUB-TLG-831, approved at gate 3, says "the builder refuses a spec without a work class"; the orchestrator's spec HUB-TLG-831 r1 kept specs without the row buildable (backward compatibility) and did not disclose the change; HUB-ARC-832 itself has no Work class row (found by HUB-SEC-831 SEC831-04) | owner: "A" (amendment A-W3-1) - specs issued before contract 1.5.0 keep building without a class; HUB-ARC-832 gets its class row |
| DV-W3-2 | The parent changed its own checks HUB-ARC-824 (A3) and HUB-ARC-826 (A2) after they failed on the 1.5.0 version during integration; before-copies in `baseline-w3/checks/`; disclosed in the `W3-integration.txt` addendum (SEC831-12) | recorded here as well |

## 8. Ledger

| Item | State | Cycles | Evidence | Observation (D-3) |
|---|---|---|---|---|
| HUB-ARC-831 | done: contract 1.5.0 section 11 written on the gated row and read back (30 lines); RED proven (`audits/HUB-ARC-831-red.txt`); acceptance PASS 5/5; section 7 filled | 0/3 | `checks/HUB-ARC-831.py` | exempt: context/ |
| HUB-AGT-831 | returned clean (prompt identical, envelope PASS, git unchanged, nothing outside scope, written-file hashes match, 16 child calls); before dispatch the parent copied its three earlier template checks to `baseline-w3/checks/` and made them ignore only the two new header rows (SEC824-04 lesson, disclosed); ARC-832a recompile; full acceptance PASS 7/7; section 7 filled | 1/3 | `audits/HUB-AGT-831-evidence.md`, `audits/ARC-832a-diff.json` | runner parent (dispatch): the auditor's depth in HUB-SEC-831; the architect's inline S gate in the next class-S journey (not yet observed); the workflow by `hitl_gate_validator.py` PASS on the real file |
| HUB-TLG-831 | returned clean (prompt identical, envelope PASS, git unchanged, nothing outside scope, 34 child calls of 50); no test removed, 16 added; one existing test's exact key list gained `work_classes` (not weakened); ARC-832b recompile; full acceptance PASS 7/7; section 7 filled | 1/3 | `audits/HUB-TLG-831-evidence.md`, `audits/ARC-832b-diff.json` | D-OBS-1 held: the child's `checks_run` lists both observations; parent re-run at `audits/HUB-TLG-831-observation.txt` (builder on HUB-AGT-831.md exit 0, `Work class: L`; bench exit 0, paradigm-convergence L=3 undeclared=26) |
| HUB-ARC-832 | done: spec issued before step a (its section 0 corrected right after, disclosed in r1); a: 5 pending, b: 3 pending; extra none, missing none, git unchanged | - | `audits/ARC-832a-diff.json`, `audits/ARC-832b-diff.json` | exempt: generated registration |
| HUB-SEC-831 | returned, parent-verified (prompt identical, envelope PASS bound to phase 1, git unchanged, no touched file, 27 child calls; 27 audited-file hashes match: not stale; 2 `NOT PROVIDED` rows filled in the evidence file): VERDICT PASS_WITH_RISKS - ARC-831, AGT-831, TLG-831 PASS_WITH_RISKS; ARC-832, the parent's check changes and the integration PASS; MEDIUM SEC831-01..05, LOW 06..13. Observation of the auditor's depth rule: a class L item got a full adversarial review. Disposition: owner, at the W3 final gate | 1 | `audits/HUB-SEC-831-verdict.md`, `audits/HUB-SEC-831-evidence.md` | exempt: verdict |
| HUB-ARC-833 | done: contract 1.5.1 (step 5 and section 11 class S exception; orchestrator never S; S spec sections 0 to 3), `AGENTS.md`, HUB-ARC-832 class row (r2), success_predicate wording; the parent also fixed the exact 1.5.0 pin of its `checks/HUB-ARC-831.py` (copy in `baseline-w3b/`, SEC831-10); RED proven; acceptance PASS 5/5 | 0/3 | `checks/HUB-ARC-833.py` | exempt: context/ |
| HUB-AGT-832 | returned clean (prompt identical, envelope PASS, git unchanged, nothing outside scope, written-file hashes match, 7 child calls); ARC-834a recompile; acceptance PASS | 1/3 | `audits/HUB-AGT-832-evidence.md`, `audits/ARC-834a-diff.json` | runner parent (dispatch): the next class-S journey (not yet observed) |
| HUB-TLG-832 | returned clean (prompt identical, envelope PASS, git unchanged, nothing outside scope, 13 child calls); 3 RED tests; the `classed()` fixture now carries a real command (disclosed, not a weakening); ARC-834b recompile; acceptance PASS | 1/3 | `audits/HUB-TLG-832-evidence.md`, `audits/ARC-834b-diff.json` | D-OBS-1 held: the child listed the observation; parent re-run at `audits/HUB-TLG-832-observation.txt` (builder on HUB-AGT-832.md exit 0, `Work class: M`) |
| HUB-ARC-834 | done: spec issued before step a; a: 3 pending, b: 3 pending; extra none, missing none, git unchanged | - | `audits/ARC-834a-diff.json`, `audits/ARC-834b-diff.json` | exempt: generated registration |
| HUB-SEC-832 | returned, parent-verified (prompt identical, envelope PASS bound to phase 1, git unchanged, no touched file, 30 child calls; 21 audited-file hashes match: not stale; 8 `NOT PROVIDED` rows filled in the evidence file): **VERDICT PASS** - SEC831-02..05 CONFIRMED-FIXED, SEC831-01 PARTIAL (LOW residual: other statements still send every artifact to the auditor, erring toward more audit); no CRITICAL, HIGH or MEDIUM; LOW SEC832-01..07 to the backlog. Disposition: owner, at the W3 final gate | 1 | `audits/HUB-SEC-832-verdict.md`, `audits/HUB-SEC-832-evidence.md` | exempt: verdict |
