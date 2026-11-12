# HUB-SEC-841 - Verdict on the W4 hub items (paradigm-convergence)

Auditor: cs-agent-security-auditor. Phase 1 only, read-only. I wrote nothing and used no shell.
Work class L, so this is a full adversarial review: Saboteur, New Hire, Security Auditor, and Agent Adversary because the artifacts are agent configs.
Coverage: I read every file on the spec's Reviewed line in full except two. `skills/agentic-system-architect/SKILL.md` I took from the registered copy loaded in my context plus check A3; I did not open the source file. In `agent-spec-template.md` I read the added lines by grep (`Rationale`, `lossless`, `read back`); check A3 enforces the additions-only rule. I also read `context/spawn-contract.md` section 11 and, for comparison, the baseline copies under `baseline-w4/` and `checks/verify_return.py`. 34 tool calls, inside the 35-call child cap.

## 1. Disposition table

This is not a re-audit: there are no earlier W4 findings. The owner's deviations are ruled on as delivered:

| Deviation | Disposition | Evidence |
|---|---|---|
| DV-W4-1 (`standards/CLAUDE.md` list and count) | CONFIRMED-FIXED | `standards/CLAUDE.md` now has the line "7. **ecosystem-standard.md** - The files and packs every generated ecosystem carries" and the footer "**Standards Count:** 7 standards". `checks/HUB-ARC-841.py:47-48` compares every other line with the baseline. |
| DV-W4-2 (no agent git write in the `design-ecosystem` rollback) | PARTIAL | Fixed in the prose Rollback Plan (`workflows/design-ecosystem.md:34`). Not fixed in the JSON definition: the `author-components` step still has rollback "restore modified files using git checkout" (`:102`). See SEC841-02. |

## 2. Findings

ATLAS IDs are indicative. Most findings here are about governance fidelity, not attack techniques.

| id | Severity | Item | Location / quote | Finding | Proposed fix | Addressed to |
|---|---|---|---|---|---|---|
| SEC841-01 | HIGH | HUB-AGT-841 | `work-classes-pack-template.md:20-22`: "someone who has read only its spec and its acceptance command could stop at any point, come back later, and finish it" | **The template weakens the resume test.** Contract section 11 (`context/spawn-contract.md:243-244`) says: "Someone who was not in the session could finish the item from the owner's request and the `git diff` alone. Work that needs the session's reasoning to finish fails it." The template changes this in three ways: (a) it drops "not in the session", so the same agent resuming from its own memory passes; (b) it replaces the owner's request and the diff with the orchestrator-written spec, which is the session's reasoning in written form; (c) it drops the sentence about failing when the session's reasoning is needed. All three make class S easier to reach, and class S has no auditor. Every generated ecosystem's orchestrator would apply this lower test, which goes against the template's own note "keep every rule" (`:4`) and the invariant that a class never lowers a gate. Check A1 (`checks/HUB-AGT-841.py:30`) only tests that the phrase "resume test" is present. The parent's remark 1 is confirmed independently from the files. (OWASP LLM06 Excessive Agency; approval-gate erosion, close to AML.T0051.002.) | Restate the contract's test: "Someone who was not in the session could finish the item from the owner's request and the version-control diff alone. Work that needs the session's reasoning to finish fails it." Extend A1 to require "not in the session" and "diff". | cs-agent-designer, remediation cycle |
| SEC841-02 | HIGH | HUB-AGT-842 | `workflows/design-ecosystem.md:102`, `"rollback": "Delete newly created config files and restore modified files using git checkout."` | **DV-W4-2 is only half delivered.** The prose Rollback Plan (`:34`) now says "Any git write (restoring a modified file, discarding changes, a commit) ... is never run by an agent". The machine-readable JSON, which is what an executor or runner reads, still tells the executor to restore modified files with git checkout. That is exactly the "restoring a modified file" git write the prose forbids, and it breaks S1 and the S2 requirement of the spec ("any git write is an action awaiting the owner's order"). How it triggers: an ordinary failure during authoring. Result: uncommitted owner changes are silently and irreversibly discarded, and this repository usually has a dirty tree. Rollback is not one of the frozen fields (`checks/HUB-AGT-842.py:20`), so the child could have changed it. The spec's content item 4 (`specs/HUB-AGT-842.md:45`) only named the prose section. Check A2 (`:54`) searches only "git reset" and "git clean". The parent's read-back ("no git write left") missed the JSON. (OWASP LLM06; AML.T0051.002, indicative.) | Change the JSON rollback to "Delete the newly created files the approved manifest lists; restoring a modified file is an action awaiting the owner's order." Extend A2 to forbid `git checkout` and `git restore` in the whole file. Optionally add the backlog stale-rule guard from closure S2. | cs-agent-designer (artifact); orchestrator (spec and check gap) |
| SEC841-03 | MEDIUM | HUB-AGT-841 | `work-classes-pack-template.md:8-9, 13` | **The template leaves out section 11 clauses that stop self-classification and class lowering.** Missing: "Discovery may raise a class; it never lowers one without the owner"; "An item the orchestrator owns is never class S: it has no child to be its second party"; the S gate reply "recorded in the words of record"; the S inline-manifest contents; "File count ... never decide a class". Without the orchestrator-owned rule, a generated orchestrator can classify its own item S and close it with no real second party: the template's "a second party's re-run" (`:13`) names nobody. That is a path to self-audit. | Add the five clauses to "Classes" and "Independence". | cs-agent-designer |
| SEC841-04 | MEDIUM | HUB-AGT-841 | `operating-envelope-template.md:32-33`: "When any exit signal fires and the response is not clearly safe, the ecosystem enters its minimal-risk condition" vs `:48`: "every exit signal above is an `escalation_trigger`. When one fires, the agent stops" | **The minimal-risk condition is not actionable as written.** It contradicts itself and adds a discretionary escape hatch: the agent judges for itself whether its response is "clearly safe" and can carry on past an exit signal. `standards/ecosystem-standard.md:25` states the condition without qualification ("stop, report, hand to the owner"). | Drop "and the response is not clearly safe". Any exit signal leads to stop, report and hand over; a table "Response" may only add steps before the stop. | cs-agent-designer |
| SEC841-05 | MEDIUM | HUB-TLG-841 | `ecosystem_scaffolder.py:415-418, 433-436`; no test of an existing target or `--force` in `tests/test_ecosystem_scaffolder.py` | **`--force` now destroys the owner's record.** Before W4, `--force` overwrote 8 example files. It now also overwrites `MANIFEST.md` (section 0 verbatim request and words of record, "never edited"), `HANDOFF.md` and both packs, with no backup and no warning. The meaning of the flag is unchanged, but its blast radius grew. Spec question 3 asked for failure behaviour on an existing target and on `--force`; neither is tested. Precondition: an explicit flag, hence MEDIUM. | Refuse to overwrite an existing `MANIFEST.md` or `HANDOFF.md` even with `--force` (or write `.new` beside them). Add tests: existing target without `--force` exits 1; `--force` keeps a filled MANIFEST. | cs-tooling-engineer |
| SEC841-06 | MEDIUM | W4 integration (manifest-w4) | `ecosystem_scaffolder.py:77-81` (generated `context/README.md` lists only architecture, boundaries and glossary); `AGENT_MD` `:230-241` | **Nothing in a generated ecosystem loads the new packs.** The context index, the example agent and the example workflow never name `context/work-classes.md` or `context/operating-envelope.md`. The standard says the packs are rules "the ecosystem's own orchestrator applies" (`standards/ecosystem-standard.md:26`), but the generated orchestrator has no pointer to them. | Add both packs to the generated context index, and add one line in the example agent's HITL and Boundary sections pointing to them. This needs a manifest row, because TLG-841 froze the 8 files. | orchestrator, next wave |
| SEC841-07 | MEDIUM | W4 integration (manifest-w4) | `ecosystem_scaffolder.py:280`, `"rollback": "git revert the implementation commit"`, vs generated `HANDOFF.md` (`ecosystem-handoff-template.md:75-76`): "No agent executes them: every commit, push or tag is the owner's" | **The generated output contradicts itself on agent git writes.** The example workflow implies an agent commit and a git revert as rollback; this is the same pattern DV-W4-2 removed from the hub workflow. The text was already there before W4, but W4 added the contradicting HANDOFF text, and spec question 2 asks this exact thing. The step is approval-gated (requires_approval true), so this is MEDIUM. | Rollback: "delete the files the approved manifest lists; any git write awaits the owner's order". Validator R2 still passes because the field stays non-null. | orchestrator / cs-tooling-engineer, next wave |
| SEC841-08 | LOW | HUB-ARC-841 | `standards/ecosystem-standard.md:42-56` | The section 4 summary leaves out "never lowers a class without the owner", "orchestrator-owned never S" and "recorded in the words of record". The standard names section 11 as the rule, so it does not override it, but the template copied the same gaps (SEC841-03). | Add the three clauses. | orchestrator |
| SEC841-09 | LOW | HUB-ARC-841 | `audits/HUB-ARC-841-r2-red.txt:1` "RED shown after the fact against the baseline copy"; `checks/HUB-ARC-841.py:1` docstring still says "A1..A3" | Parent remark 2: a process deviation, disclosed. The RED against the baseline shows A4 can fail (both counts 0), so the check's detection power is shown, but the order was not RED first. The docstring is stale. Neither weakens the gate. | Record it in the handoff; fix the docstring. | orchestrator |
| SEC841-10 | LOW | HUB-AGT-841 (D-CLOSE-1) | `specs/HUB-AGT-841.md:97`, S2 closure points to "`tests/test_ecosystem_scaffolder.py` (no `../../` in any output)" | **Closure row only partly supported.** S2 requires no `../`, no `spawn-contract`, no `ecosystems/` and no `agentic/`. The durable test (`tests/test_ecosystem_scaffolder.py:76`) checks only `../../`. The full guard lives only in a planning check (`checks/HUB-AGT-841.py:36`), which is not a lasting home. | Add the four forbidden strings to the test, or change the pointer to say what is not guarded. | cs-tooling-engineer / orchestrator |
| SEC841-11 | LOW | HUB-AGT-841 | `ecosystem-handoff-template.md:37`, `<PASS / FAIL / not required>` | The ledger verdict column has no `PASS_WITH_RISKS`, which pushes a recorder to round it to PASS. | Add `PASS_WITH_RISKS`. | cs-agent-designer |
| SEC841-12 | LOW | HUB-TLG-841 | `ecosystem_scaffolder.py:436` `write_bytes` vs baseline `:403` `write_text` | Parent remark 4 covers the four asset files only. On Windows, the 8 embedded files used to be written with CRLF through text-mode translation and are now LF. The output is more deterministic, but the behaviour changed for existing users. | Note it in the handoff or SKILL.md. | cs-tooling-engineer |
| SEC841-13 | LOW | HUB-AGT-842 | `commands/scaffold-ecosystem.md:56-59` runs `hitl_gate_validator.py` without `--json` and says "Both must pass" | `standards/ecosystem-standard.md:76` warns that the validator exits 0 even on FAIL. The command does not tell the reader to read the result rather than trust the exit code. | Add `--json` and "read `result`". | cs-agent-designer |

Rulings on the spec's content questions:
- **Scaffolder (Q3):**
  - It has a single source of text: the assets are read at `:332`, and A2 confirms no duplicated headings.
  - A missing template exits 1 before any write (`:420-426`), and a test covers it.
  - The ecosystem name is validated as kebab-case (`:35`), which blocks path traversal.
  - It stays self-contained: it reads only its own skill's assets.
  - The script contract is clean per the integration output.
  - Open gaps are `--force` and the existing-target case (SEC841-05).
- **Weakening (Q4):**
  - `verify_return.py` differs from its baseline only in the session-id line (`:23`, now `PC_SESSION` with a default). It is not weakened.
  - `HUB-AGT-842.py` A2 did not lose anything, but it is too narrow (SEC841-02).
  - `HUB-ARC-841.py` A4 is sound.
  - The agent-spec-template additions (Rationale, lossless relay, read-back at `:24-30, 156-161`) are additions only and weaken nothing.
- **ARC-842:** Both diff files show `extra` and `missing` empty and `git_unchanged` true. No findings.
- **Integration:** `validate_repo` PASS, 907 tests OK, 6 agents at 90 or above, 7 workflows PASS, all W4 and W2/W3 checks exit 0. Those gates pass even though SEC841-01 and SEC841-02 exist: they check presence and form, not meaning.

## 3. Audited files

Hashes are copied from the parent's attachment (2026-11-09T18:14Z). I have no shell and computed none.

| Path | sha256 |
|---|---|
| standards/ecosystem-standard.md | e3717248231f281cbf17022dcd5688322a0e1232981b6e9d5870cc7859269e9a |
| standards/CLAUDE.md | 2760cc7ee581ce1efc044618ec2dcb5a84de5c19c2b4212e1965c85395d9c376 |
| skills/agentic-system-architect/assets/operating-envelope-template.md | 87bb0de1825d26190134828af5186fa23f6cf951a3dbda6dc1ecc3274cadbc72 |
| skills/agentic-system-architect/assets/ecosystem-manifest-template.md | 61239c4c9ec20df3df588e19977f343f2da21c8f225d865a15a95d626fe7b694 |
| skills/agentic-system-architect/assets/ecosystem-handoff-template.md | b12178e1be7ccc6b191c95e446906bf6e09ca6a9adeeb506d3fd3fa122eeaf53 |
| skills/agentic-system-architect/assets/work-classes-pack-template.md | 55f825b608855df9d12ff5a13e8619eed097a4aa49e6f9e2faddb16d5d5afba7 |
| skills/agentic-system-architect/assets/agent-spec-template.md | 9cb4828656835dedb282fb88b2812f2714ad078abdefd2791b9edb3b58265f1f |
| skills/agentic-system-architect/SKILL.md | b214776ea372591198ca1c99705688d0d4d6f4c61a5a4c8323290539bc690b5e |
| skills/agentic-system-architect/scripts/ecosystem_scaffolder.py | 889bd0028c0f10383de63cc4d8c40cd44ed03b39bf3ec14f91aec17f3beedb9d |
| tests/test_ecosystem_scaffolder.py | 665d8e33d3e77c434e9902569187d27f890d806a6431ea52078c8b6e3495a31a |
| workflows/design-ecosystem.md | 0159422e95a0c45695cacf8ff0435e4908980604062902590ae1d962c7e20908 |
| commands/scaffold-ecosystem.md | 2b267199095a2739d395a065c974dbbaeee21e4b8531f8b5fa795dfb5462511b |
| planning/paradigm-convergence/audits/ARC-842a-diff.json | 889c1e071b69c49611c4ed05b8e852a1fd0b208c5a5eb7592777301256c4b66b |
| planning/paradigm-convergence/audits/ARC-842b-diff.json | d4f5f44f3b1695a0510cc4906e22bdce339d11be4f52c7dc3dfa57c0222d5c7d |
| planning/paradigm-convergence/audits/HUB-TLG-841-observation.txt | a0b8e30fb56e26587ab46bd8eb01c6831bbc53ef5dcb2ebb0bd24751ec8e81b4 |
| planning/paradigm-convergence/checks/HUB-ARC-841.py | 634a1d35f3ae0b32cbbc8e1288fd413876f70167e888c529a9fef33578435fda |
| planning/paradigm-convergence/checks/HUB-AGT-841.py | b92fb499a811e8290202984f41d7838fd4f4eac2921654c75edd98a55115443f |
| planning/paradigm-convergence/checks/HUB-TLG-841.py | a26761f4be3e7d3a0a01859e2616dea1599712c6710525ee827889fdb7bda047 |
| planning/paradigm-convergence/checks/HUB-AGT-842.py | e0c22c3979d84468b8b4a65be43b6e45cdbb8505103f6bdaaa80972e254874ba |
| planning/paradigm-convergence/specs/HUB-ARC-841.md | e21d5d4e0204cc29d6bd7435ca0d132a6f5b2af5136c47af2ceb265548bab4cf |
| planning/paradigm-convergence/specs/HUB-AGT-841.md | 030d450f31f723d604500266e6c41a619ebdf7e1f536cdc09cb704a3576be5e4 |
| planning/paradigm-convergence/specs/HUB-ARC-842.md | 4d75a5c21f6dddddc906063ac8c78688c0887f7ed9dab6196b8eb5fadb2f23cc |
| planning/paradigm-convergence/specs/HUB-TLG-841.md | ba2ba9dae858145794cdde84832bf472ac03eca499aa7203e485a6d05b691916 |
| planning/paradigm-convergence/specs/HUB-AGT-842.md | ea98f39cd3a5187992cf6a291dea8d73cc8656e0995fe7a0476a23715f8ffb88 |
| planning/paradigm-convergence/manifest-w4.md | cd87cc13246da839c1b518c734d0df954f8d03612dca6c046e407b0b9f91335a |
| planning/paradigm-convergence/audits/W4-integration.txt | 07d658cf6a4ee8a3ce1c2f567eccae6ef9a3a48f7422da6541710ca77e87cbf5 |
| planning/paradigm-convergence/audits/HUB-ARC-841-r2-red.txt | NOT PROVIDED |
| planning/paradigm-convergence/checks/verify_return.py | NOT PROVIDED |

`W4-integration.txt`: I did not open the file itself. I ruled on the copy embedded in the attachment. Reference only, not ruled on: `context/spawn-contract.md`, `skills/agentic-system-architect/scripts/hitl_gate_validator.py` (docstring `:20-21` confirms it exits 0 on FAIL), and the `baseline-w4/` copies.

## 4. Closures (D-CLOSE-1)

| Spec | Row | Ruling |
|---|---|---|
| HUB-ARC-841 | S1 | Supported (standard section 2 plus the test). |
| HUB-ARC-841 | S2 | Supported (sections 1 and 7; prose, stated as unguarded). |
| HUB-AGT-841 | S1, S3 | Supported. |
| HUB-AGT-841 | S2 | Partially supported (SEC841-10). |
| HUB-ARC-842 | S1 | `none` with a valid reason. |
| HUB-TLG-841 | S1-S3 | Supported. |
| HUB-AGT-842 | S1 | Supported. |
| HUB-AGT-842 | S2 | The home exists, but it contradicts its own JSON (SEC841-02). |

## 5. Verdict

| Item | Worst finding | Item verdict |
|---|---|---|
| HUB-ARC-841 | LOW | PASS |
| HUB-AGT-841 | HIGH (SEC841-01) | FAIL |
| HUB-ARC-842 | none | PASS |
| HUB-TLG-841 | MEDIUM (SEC841-05) | PASS_WITH_RISKS |
| HUB-AGT-842 | HIGH (SEC841-02) | FAIL |
| W4 integration | MEDIUM (SEC841-06, 07) | PASS_WITH_RISKS |

VERDICT: FAIL

Both FAIL items go back to cs-agent-designer, cycle 2 of 3. Both fixes are small text edits plus narrower checks. The MEDIUM findings can be accepted by the owner or fixed in the same cycle.

## 6. Open questions

1. `checks/verify_return.py:84-85` treats every touched path under `planning/paradigm-convergence/` as the parent's. A child that edited its own acceptance check (`checks/<ITEM>.py`) would therefore not be flagged as outside its scope. This was already the case before W4 (identical in the baseline), so it is not a W4 finding. It does let the gate's conformance check be altered without detection.
2. The session-start git status shows `D .gemini/compiled_subagents.json`. Neither ARC-842 diff lists it. I cannot tell from the files whether W4 or an earlier step deleted it.
3. Whether SEC841-06 and SEC841-07 belong to this wave's remediation or to the pilot (G4b) is the owner's choice. Both need a manifest row, because the 8 embedded files were frozen in TLG-841.

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-841", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [{"command": "Read standards/ecosystem-standard.md, standards/CLAUDE.md (context), manifest-w4.md, context/spawn-contract.md section 11", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read the four new templates and grep agent-spec-template.md additions", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read ecosystem_scaffolder.py, tests/test_ecosystem_scaffolder.py, grep baseline-w4 scaffolder", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read workflows/design-ecosystem.md, commands/scaffold-ecosystem.md, grep baseline-w4 workflow", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read specs HUB-ARC-841, HUB-AGT-841, HUB-ARC-842, HUB-TLG-841, HUB-AGT-842 (sections 0-7)", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read checks HUB-ARC-841.py, HUB-AGT-841.py, HUB-TLG-841.py, HUB-AGT-842.py, verify_return.py and its baseline", "exit_code": 0, "expected_exit_code": 0}, {"command": "Read audits ARC-842a-diff.json, ARC-842b-diff.json, HUB-TLG-841-observation.txt, HUB-ARC-841-r2-red.txt; grep hitl_gate_validator.py exit semantics", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS", "reason": "no write or shell tool used; the parent's before/after snapshot comparison is the binding check"}, {"row": "A2", "result": "PASS", "reason": "one envelope, files_written empty, reads listed under checks_run"}, {"row": "A3", "result": "PASS", "reason": "every finding cites file and line or a quote and names its item; hashes copied from the attachment; two ruled-on files without an attached hash listed NOT PROVIDED"}], "deviations": [], "open_risks": [{"risk": "SEC841-01 HIGH: work-classes template weakens the resume test (HUB-AGT-841)", "severity": "HIGH", "owner": "cs-agent-designer"}, {"risk": "SEC841-02 HIGH: design-ecosystem JSON rollback still instructs a git checkout restore; DV-W4-2 partial (HUB-AGT-842)", "severity": "HIGH", "owner": "cs-agent-designer"}, {"risk": "SEC841-03/04 MEDIUM: work-classes template omits anti-self-classification clauses; operating envelope minimal-risk condition has a discretionary escape", "severity": "MEDIUM", "owner": "cs-agent-designer"}, {"risk": "SEC841-05 MEDIUM: --force overwrites a filled MANIFEST.md/HANDOFF.md; existing-target and --force untested", "severity": "MEDIUM", "owner": "cs-tooling-engineer"}, {"risk": "SEC841-06/07 MEDIUM: generated ecosystem never loads the new packs; generated example workflow rollback is an agent git revert contradicting generated HANDOFF.md", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "verify_return.py exempts every touched path under planning/paradigm-convergence/, so a child editing its own acceptance check is not flagged (pre-existing, unchanged by W4)", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```