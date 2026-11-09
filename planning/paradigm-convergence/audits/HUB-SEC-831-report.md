# HUB-SEC-831 - Final W3 audit verdict (paradigm-convergence)

Auditor: cs-agent-security-auditor. Phase 1, read-only. I used only Read, Grep and Glob, and wrote nothing. Work class L, so this is a full adversarial review. That also makes this dispatch HUB-AGT-831's observation of the auditor's depth rule.

**Coverage.** I read all of these:
- section 11 of the contract, plus sections 7 and 10 where they interact with it;
- the architect's Phase 2, Subagent Delegation and On-return text, and the auditor's Audit depth section;
- the template;
- the workflow diff;
- the builder's class and reason functions (lines 64-189) and the briefing config's `spec_sections`;
- `WorkClassTests` and `TestWorkClassNeverLowersAGate`, and the REQUIRED clause rows of `test_stale_rules.py`;
- the bench's `work_classes` code and its docstring;
- `HUB-AGT-824.py` (in full), `HUB-AGT-831.py` A4 and `HUB-ARC-831.py`;
- the diffs of the parent's changes to AGT-821, AGT-823, ARC-824 and ARC-826 (from the attachment);
- ARC-832a/b diffs, the TLG-831 observation, `manifest-w3.md`, specs TLG-831, AGT-831 and ARC-832 in full, section 7 of ARC-831, and the integration output.

**Not read:** `HUB-TLG-831-report.md` and `HUB-TLG-831.py`, and the full bodies of `test_friction_bench.py`, `test_stale_rules.py` and `HUB-ARC-824.py`/`HUB-ARC-826.py` (I ruled on those two from the attached diffs).

## 1. Disposition table

Not a re-audit: no earlier findings to dispose of.

## 2. What holds (invariants)

- **I8 (irreversible actions gated per action) holds whatever the class.** Three things hold it, none of which read the class:
  - `hitl_gate_validator.py` R1. `TestWorkClassNeverLowersAGate` (`tests/test_gate_conformance.py:456-470`) shows a `work_class` key of S, M, L or IRREVERSIBLE never turns an ungated irreversible step into a PASS.
  - Rule S7, which forbids any child irreversible action.
  - Contract line 248: "Every irreversible action is gated per action, whatever the class (I8)".
- **A class S child cannot write a gated file.** The builder refuses S when the Gated files row is not `none` (`spawn_brief_builder.py:85-87`), and the older gated-path refusal still applies to every grant.
- **No self-audit for delegated S.** The child produces, the parent re-runs and the auditor is not involved. This holds only when a child exists (see SEC831-03).
- **The parent's changes to its three template checks weaken nothing beyond the two new rows.**
  - AGT-821, AGT-823 and AGT-824 drop only lines starting `| Work class | ` or `| Delegation reason | `, on both sides.
  - `HUB-AGT-831.py:76-80` (A4) pins those rows: exactly two added, everything else equal to the baseline, contiguous after Single owner.
  - In AGT-824 the filter also applies to `agents/cs-tooling-engineer.md` (`HUB-AGT-824.py:22-26`). That file has no such rows, so nothing is masked.
- **The ARC-824 and ARC-826 version-pin fixes are not weaker.**
  - ARC-826 now requires the frontmatter to equal the newest Change Log row, at 1.4.1 or later, with the 1.4.1 row present.
  - ARC-824 accepts 1.4.x to 1.9.x, with the frontmatter equal to the top log row (per the attached diff).
- **Registration is clean.** ARC-832a/b: `extra` and `missing` are empty and `git_unchanged` is true in both.
- **The `work_classes` metric distinguishes `n/a` from 0.** It is `n/a` only when `specs/` is absent (`friction_bench.py:189-191`), and the observation shows `consede-erp-adoption n/a` next to real counts.

## 3. Findings

| id | Sev | Item | Where | Finding | Proposed fix | To |
|---|---|---|---|---|---|---|
| SEC831-01 | MEDIUM | ARC-831, AGT-831 | `context/spawn-contract.md:147`: "5. Sends the artifact to `cs-agent-security-auditor` for a verdict." / `:236`: "Passive: ... no auditor dispatch (D-4)". `agents/cs-agentic-system-architect.md:266`: "send the artifact to `cs-agent-security-auditor`" / `:239`: "without an auditor dispatch (D-4)". `AGENTS.md:21-23` says the same as step 5. | The contract and the architect each contradict themselves on D-4. Section 7 step 5 and the On-return paragraph still send every return to the auditor, while section 11 and the delegation paragraph exempt class S. The specific rule probably wins, but nothing says so, and a reader cannot tell which binds. | Amend step 5, the architect's On-return paragraph and AGENTS.md: "except a class S item, which closes on the re-run (section 11, D-4)". AGENTS.md is outside the W3 scope and needs a manifest row. | orchestrator (contract); cs-agent-designer (architect) |
| SEC831-02 | MEDIUM | ARC-831, AGT-831, TLG-831 | Contract `:236`: S needs "a spec with sections 0, 1 and 3" and "a short briefing". Template `:17`: "class S needs only sections 0, 1 and 3". `briefing-config.hub.json:79-84`: `spec_sections` includes `"2. Content"`. Builder `:185-188`: raises "the spec has no section" when one is missing. Contract `:220`: "A **writing** child (phase 4) is never briefed by hand." | The class S path cannot be used as written. An S spec that follows the contract and template is refused by the builder (exit 2). There is no "short briefing" mode. Section 10 forbids hand-briefing a writing child, and D-2(c) (the orchestrator works inline) was rejected. So the first S journey ends in escalation, or tempts a hand-written brief, which would breach F12. No test builds an S spec without section 2: `WorkClassTests.classed` (`tests/test_subagent_briefing.py:810-828`) starts from a full spec. | Pick one: (a) the builder skips section 2 for class S (the config and builder change were out of TLG-831's scope, so it needs a manifest row); or (b) the contract and template require section 2 for S too. Either way, define "short briefing" as the builder's output, and add a test that a minimal S spec builds or is refused as intended. | orchestrator; cs-tooling-engineer |
| SEC831-03 | MEDIUM | ARC-831 | Contract `:236`, S executor: "One delegated child of the owning role ...; the parent re-runs the acceptance as the second party". `specs/HUB-ARC-832.md:7-9`: owner `cs-agentic-system-architect`, "no child is briefed from this spec". | For an item the orchestrator owns, there is no child, so "the parent re-runs" is a re-run of its own work. D-4 also removes the auditor. An orchestrator-owned item filed as S would therefore close with no second party, which breaks I2 ("nobody audits their own work"). The builder never sees the orchestrator's own items, and section 11 does not forbid S for them. | Add to section 11: "An item owned by the orchestrator is never class S" (or name its second party: the auditor or the owner). | orchestrator |
| SEC831-04 | MEDIUM | TLG-831 (spec by orchestrator) | `manifest-w3.md:57` (approved at gate 3): "the builder refuses a spec without a work class". `specs/HUB-TLG-831.md:27`, S1: "the builder refuses a spec whose class is missing". Same spec `:40`: "A spec without a `Work class` row still builds". Builder `:77-78`: returns `""`. | **This deviates from what the owner approved, and it is not disclosed.** Section 0 (S1) and section 2 of the same spec contradict each other. Template `:33-34` says section 0 wins and the conflict goes to the owner, but nobody escalated it, and neither the spec's Risks nor the ledger mention it. Effect: leaving out the row skips every class check, including the IRREVERSIBLE rollback and gated-file refusals and the S refusals. W3 does this itself: HUB-ARC-832 (`:3-13`) has no Work class row, although contract `:230` says "Every work item carries one class". The fallback is the full old regime, which is why this is MEDIUM and not HIGH. | The owner should accept the backward-compatibility exception explicitly at the final gate, or refuse a missing class on specs issued under contract 1.5.0 or later. Give HUB-ARC-832 a class row. | owner decision; orchestrator |
| SEC831-05 | MEDIUM | TLG-831 | Builder `:90-91`: `if "Acceptance command" not in accept`. Template `:77-81`: the label sits above a placeholder `<one command, ...>`. Test `tests/test_subagent_briefing.py:820`: inserts only `**Acceptance command**` with no command block, and `:866-869` asserts it builds. `manifest-w3.md:30`: the conformance tests "prove ... an S item never closes without a second-party acceptance run". | The I2 check for S tests for a label, not a command. A template S spec with the placeholder left in builds, and the test fixture is itself label-only. With no auditor for S (D-4), an empty or placeholder command makes the second party's re-run meaningless. The manifest's success_predicate claims a closure guarantee that no test covers: nothing touches the ledger or the closure. This is disclosed as TLG-831 R1 (`:81`). | Require a fenced block after the label with a non-empty, non-placeholder command (no `<...>`), with a RED test. Record that closure is not machine-enforced as a residual risk for the owner to accept, and reword the manifest's success_predicate to match. | cs-tooling-engineer; orchestrator |
| SEC831-06 | LOW | TLG-831, ARC-831 | Builder `:88`: high-risk detection reads only the Work class cell. Builder `:94-96`: IRREVERSIBLE needs a Gated files row that is not none. Contract `:231-232`: "When unclear, the higher class applies." | A bare `S` passes no matter what the work is. "When unclear, the higher class" is stated but never enforced; only the owner's confirmation backs it (disclosed as TLG-831 R2). Irreversible effects such as a push, a deploy or a database change are rarely gated files under agent-lanes section 3, so the IRREVERSIBLE rule pushes authors to fill the row with something and proves nothing about the per-action gate. | Note in the contract that the class is policed by the owner, not by tools. For IRREVERSIBLE, require a per-action rollback table instead of a Gated files value. | orchestrator |
| SEC831-07 | LOW | ARC-831 | Contract `:237-238`: M = "names one high-risk item"; L = "Several items, or several high-risk items". `:245-246`: "File count ... never decide a class". | The class tests are ambiguous. "Several items" describes a manifest, not one item, yet every item carries a class. An item whose single high-risk item is (1) "irreversible effects" satisfies the M test and the IRREVERSIBLE test at once, and the order of precedence is implicit (the I8 sentence at `:248` keeps the gate). | State the precedence (IRREVERSIBLE > L > M > S) and give L a per-item test ("two or more high-risk items"). | orchestrator |
| SEC831-08 | LOW | ARC-831 | Contract `:248-249`: "(I8)", "(I2)". `manifest-w3.md:19-21`: "I2 (nobody audits their own work)". | The ground truth cites invariant ids defined outside `context/` (in the planning blueprint). The contract uses I2 for the second-party re-run, while the manifest uses it for "nobody audits their own work". A reader of `context/` cannot resolve either id. | Spell out each invariant inline, or drop the ids. | orchestrator |
| SEC831-09 | LOW | TLG-831 | `scripts/friction_bench.py:22-25`: "work_classes counts ... n/a when specs/ does not exist / Evidence, attachment, brief, remarks and prompt-audit files never count. / n/a when no item has a verdict line". `:198`: a malformed cell counts as `undeclared`. | The new docstring entry was inserted in the middle of the `verdicts` entry, so two lines about verdicts now read as if they described `work_classes`. A malformed class (for example `XL` or the unfilled template placeholder) is counted as `undeclared`, which merges "malformed" into "missing". | Move the two orphaned lines back under `verdicts`, and count malformed cells as `malformed`. | cs-tooling-engineer |
| SEC831-10 | LOW | orchestrator check | `checks/HUB-ARC-831.py:64`: `fm.group(1) == "1.5.0" and ... top.group(1) == "1.5.0"`. | This new check repeats the exact-version pin that failed HUB-ARC-824 A3 and HUB-ARC-826 A2 in this wave's integration run (`W3-integration.txt`: exit=1, fixed in the 04:29Z addendum). The next contract bump will fail it the same way. | Use the fixed form: frontmatter equals the newest log row, at 1.5.0 or later, with the 1.5.0 row present. | orchestrator |
| SEC831-11 | LOW | AGT-831 closure (D-CLOSE-1) | `specs/HUB-AGT-831.md:95-96`: pointer kinds `agent` and `template`; S1 says "not guarded by a test beyond the contract clauses". Template `:102-103` allows only test, validator, context/, ADR, or none with a reason. | Both rows use pointer kinds the standard does not allow. | S1: `none` with a reason, or `test` pointing at `checks/HUB-AGT-831.py` A1-A3 or the stale-rules guard. S2: `test` (`tests/test_subagent_briefing.py` WorkClassTests) plus `validator` (`hitl_gate_validator.py` R1). | orchestrator |
| SEC831-12 | LOW | parent's check changes | `manifest-w3.md:127` records the changes to AGT-821/823/824 only. The ARC-824 and ARC-826 edits appear only in the `W3-integration.txt` addendum, and the spec's Reviewed line names only the three AGT checks. | Two of the parent's edits to its own checks, made after they failed during integration, are disclosed in one place only. The edits themselves are sound (section 2). | Add them to the ledger row (the ARC-831 or integration row). | orchestrator |
| SEC831-13 | LOW | TLG-831 | `tests/test_gate_conformance.py:463-466`: `test_class_in_the_description_does_not_lower_the_gate`. | The test's name overstates what it does. It never puts a class in the irreversible step's description. It only removes the gates, and the only class text present is in the `manifest` step's description, which is not the irreversible step. The case asked for in spec TLG-831 `:42` ("or the class in its description") is not actually exercised. | Inject "work class S" into the `scaffold` step's description and assert FAIL. | cs-tooling-engineer |

## 4. Closures (D-CLOSE-1)

- **HUB-ARC-831** (S1, S2: context/ plus the stale-rules guard): supported.
- **HUB-AGT-831**: unsupported pointer kinds (SEC831-11).
- **HUB-TLG-831** (S1, S2: test): supported. The pointed tests exist (`test_subagent_briefing.py:807-885`, `test_gate_conformance.py:433-470`, `test_stale_rules.py:48-53`).
- **HUB-ARC-832** (S1: validator, `agent_compiler.py --check`): supported.

**Integration:** green, except that HUB-ARC-824 and HUB-ARC-826 failed (exit=1) and passed after the disclosed version-pin fix. Both changes are sound.

## 5. Audited files (sha256 copied from the parent's attachment, not computed by me)

| Path | sha256 |
|---|---|
| context/spawn-contract.md | fc2ba53fbd2a35f7b295e49dbf1506279cfb87cecd8a1c3e33420be010ffa90e |
| agents/cs-agentic-system-architect.md | 5213d44895cc3a71c1c79f4845b38cdf6faf5a6b24aca76178f43703e7fa0b97 |
| agents/cs-agent-security-auditor.md | dd749c6f183459ce225267a09276e894b8a90b3eacfd0399a268d069e21f63f3 |
| templates/work-item-spec.md | c5d0a4b054376da0af9bc17a9d6acab61346868c470f3601c10d9f5943a01f5c |
| workflows/design-ecosystem.md | 4cf1fccffc87d07ef30c873c54ba3e613db73eb43febb307d897db6c9eb66a99 |
| skills/subagent-briefing/scripts/spawn_brief_builder.py | 8348ce3cd26de10a8c72124eb97823b35feb384522c0a7830f605ca41b116d7e |
| tests/test_subagent_briefing.py | c6ad22f16fb0e7627a511271b2eb5f0c04fba296512d32689772924813ee6118 |
| tests/test_gate_conformance.py | fd0c374efef7fc9cf4c01d9e6e346186174429d85d96bdfa971109953873b64d |
| tests/test_stale_rules.py | 2f87a7e17e8a890a5b0fdcedc28009b4d0d1000297f42b8c081b422dae734ff6 |
| scripts/friction_bench.py | 9ab4dda24f041e1c6d3e1a30dee71178b038c151c6dbb9373bf2ad31cc7762aa |
| tests/test_friction_bench.py | 0dd05bbf90f1d35a5d61ae7625074daa4763a665efc174a163ba51957378723d |
| planning/paradigm-convergence/checks/HUB-AGT-821.py | ae8ea44c6b46fc2e3cac24fe6b8f8841d2a003b96ef9e97bfe9cb70b1d459895 |
| planning/paradigm-convergence/checks/HUB-AGT-823.py | 73f017d26320819eee2c0a4e0c1b8ca05cffc057e79ddf246ac88ae88e33c73b |
| planning/paradigm-convergence/checks/HUB-AGT-824.py | 734333a7aded5488acb5f143d9252a2949ee0b825f70d148280ebd3930bb72d2 |
| planning/paradigm-convergence/checks/HUB-ARC-824.py | 2673f584935523bdde3c32e27e9ef89d6af25cefcda6a3241708b096c6d0258a |
| planning/paradigm-convergence/checks/HUB-ARC-826.py | 1f27f5ba58d46c7e70138f85d486f3d2bc33522c887817f492a9eb5e65c23d57 |
| planning/paradigm-convergence/checks/HUB-ARC-831.py | 5599ccc844f61fb60f71a2d3578ab23a75414f0131f0c92a6e434b641d37611c |
| planning/paradigm-convergence/checks/HUB-AGT-831.py | 67fd6b7387d267f85ee7b18b7fff7a37cd9a3f983493369fdbed102121af29a0 |
| planning/paradigm-convergence/audits/ARC-832a-diff.json | 1c0ea7b73a974c944344c91a4ddea324777a67fa40834eeba7d74f8f881b23e9 |
| planning/paradigm-convergence/audits/ARC-832b-diff.json | b2557041f0fb064d3fb719cde013fc34109cacfd8c2fe90a8bfdde4e1ec37119 |
| planning/paradigm-convergence/audits/HUB-TLG-831-observation.txt | 96c7a89dccf3d38c2b58696a3b54c97620cddf63e5fd08508066b95b6044d6a3 |
| planning/paradigm-convergence/specs/HUB-ARC-831.md | f929320ec261e6017c121d80d34de2b02a7c05c18130e1a610412eed0130d989 |
| planning/paradigm-convergence/specs/HUB-AGT-831.md | e9e5417833b21ebc4f3b4445a606b82a624dfa06b553ccd1edf0c0646b8cccc9 |
| planning/paradigm-convergence/specs/HUB-TLG-831.md | 0dc84718dfaf2c4840eb163d08092f59fd3ec851f9e62a46bcf945af549e3e65 |
| planning/paradigm-convergence/specs/HUB-ARC-832.md | bd23ea1afb5b5bb1c22f6e7d15ce195232f76b8016b887a14db4cd64ae6365d8 |
| planning/paradigm-convergence/manifest-w3.md | 24a1db0cf032e6d514f5f85b393c35284a8c5097731d8091d577c6e94cb51d1c |
| planning/paradigm-convergence/audits/W3-integration.txt | a21d8511bcf1c9a520d5d1e8a35cdeebf1dfae5e0cb60be8db55bbee632b07f0 |
| skills/subagent-briefing/assets/briefing-config.hub.json | NOT PROVIDED |
| AGENTS.md | NOT PROVIDED |

(`HUB-TLG-831.py` and `HUB-TLG-831-report.md` were attached but not ruled on.)

## 6. Verdict per item (spec rule: FAIL on any CRITICAL/HIGH; PASS_WITH_RISKS on any MEDIUM)

| Item | Verdict | Why |
|---|---|---|
| HUB-ARC-831 | PASS_WITH_RISKS | SEC831-01, -02, -03 |
| HUB-AGT-831 | PASS_WITH_RISKS | SEC831-01, -02 |
| HUB-TLG-831 | PASS_WITH_RISKS | SEC831-02, -04, -05 |
| HUB-ARC-832 | PASS | LOW only |
| Parent check changes | PASS | LOW only |
| Integration | PASS | LOW only |

VERDICT: PASS_WITH_RISKS

## 7. Open questions

1. **SEC831-04.** Does the owner accept that a missing Work class row still builds, against the gate-3 manifest row that says it is refused?
2. **SEC831-02.** Should the S path be made usable now (a builder or config change, which needs a new manifest row), or before the first S journey in W4?
3. Whether ARC-824 A3 still compares the frontmatter with the top log row: I ruled on that from the attached diff and its comment, not from the full file.

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-831", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [{"command": "Read context/spawn-contract.md (lines 210-257) and Grep sections 7 and 10", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read agents/cs-agentic-system-architect.md (lines 205-274)", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read templates/work-item-spec.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read skills/subagent-briefing/scripts/spawn_brief_builder.py (lines 55-189)", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read skills/subagent-briefing/assets/briefing-config.hub.json (lines 76-89)", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read tests/test_subagent_briefing.py (lines 800-889)", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read tests/test_gate_conformance.py (lines 425-475)", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep tests/test_stale_rules.py REQUIRED clause rows", "exit_code": 0, "expected_exit_code": 0}, {"command": "Grep scripts/friction_bench.py work_classes", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read planning/paradigm-convergence/checks/HUB-AGT-824.py, HUB-ARC-831.py; Grep HUB-AGT-831.py A4", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read planning/paradigm-convergence/specs/HUB-TLG-831.md, HUB-AGT-831.md, HUB-ARC-832.md; Grep HUB-ARC-831.md section 7", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read planning/paradigm-convergence/manifest-w3.md, audits/ARC-832a-diff.json, audits/ARC-832b-diff.json, audits/HUB-TLG-831-observation.txt", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS", "reason": "only Read, Grep and Glob were used; nothing was written; the parent confirms with its snapshots"}, {"row": "A2", "result": "PASS", "reason": "one envelope, producer, work item and phase 1 as briefed, criteria A1-A3, reads listed under checks_run"}, {"row": "A3", "result": "PASS", "reason": "every finding cites file and line or a quote and names its item; hashes copied from the attachment; briefing-config.hub.json and AGENTS.md listed NOT PROVIDED"}], "deviations": [], "open_risks": [{"risk": "SEC831-01: contract section 7 step 5, the architect's On-return paragraph and AGENTS.md send every return to the auditor, contradicting the class S passive tier of section 11 (D-4)", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "SEC831-02: a class S spec with only sections 0, 1 and 3, as the contract and template allow, is refused by the builder (spec_sections includes 2. Content); no short-briefing mode exists, and section 10 forbids hand-briefing a writing child", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "SEC831-03: an orchestrator-owned item classed S has no second party and no auditor; section 11 does not forbid it", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "SEC831-04: the builder accepts a spec without a Work class row, against the gate-3 manifest row and TLG-831 S1; not disclosed; HUB-ARC-832 has no class row", "severity": "MEDIUM", "owner": "human-reviewer"}, {"risk": "SEC831-05: the class S acceptance check is a substring label test; a placeholder or empty acceptance builds, so the second party's re-run can be meaningless; closure is not machine-enforced although manifest-w3 line 30 claims tests prove it", "severity": "MEDIUM", "owner": "cs-tooling-engineer"}, {"risk": "SEC831-06..13: LOW findings (unenforced higher-class rule, ambiguous class tests, invariant ids outside context/, bench docstring, exact version pin in HUB-ARC-831.py, AGT-831 closure pointer kinds, ledger disclosure of the ARC-824/826 edits, an overstated test name)", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```