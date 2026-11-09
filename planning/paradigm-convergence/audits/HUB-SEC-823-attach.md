# HUB-SEC-823 attachment - tool output the parent ran (2026-11-09T03:10Z)

Test modules, the builder, the library and the checks are not inlined: read them from disk; their hashes are below. Section 7 of each spec is at its end.

## sha256 of every path on the spec's Reviewed line

```
d04523e699caa771dbe9f4a17886f0084290117b44ebb1ed554969410ad22dd1  context/spawn-contract.md
5384bd313fadd0415e32fa6a7ffeb555962195106b65719a197526261609bc80  standards/spec-lifecycle.md
b5d0ac02e6cc1e49847f06dab5585ce90eee7996ae3fe13013e76a50adfe95a5  planning/paradigm-convergence/specs/HUB-ARC-824.md
169ff58ada11d470392c11cada2cfb3a4927e366a6fcf0d5bc636cdc9eb4bc74  planning/paradigm-convergence/checks/HUB-ARC-824.py
8ec472794991fea8c1d209506ea6c72017742d3fc4b650fb701ea308f0609968  agents/cs-agent-security-auditor.md
c951a6eccc249f2c0b9144396f4e6501ae511d7a2505e4ce2ee5859d8f0f9d41  agents/cs-tooling-engineer.md
95292e942f55f688269e763fba1b2ce47c1a1038a4fcf2f6bb89b6a0cad7df49  templates/work-item-spec.md
022f627c4b5ad808ecb605b911d5acf16522b82f6daff099ef4e6ec3ce09c2ec  planning/paradigm-convergence/checks/HUB-AGT-823.py
e4a1e62d9d0ac15875eb6140995d81dc0da527e8b957051bc50eb3e061cef7e4  skills/subagent-briefing/scripts/spawn_brief_builder.py
8d4bf7948cc52e36d988d251294659fe6ff084648999eecce283960229fabd24  skills/subagent-briefing/scripts/briefing_lib.py
bd38b6bc5a0c94125f9cf95d17b8e5809d0e48664e76de665c222e3ace83a3ef  tests/test_subagent_briefing.py
5ac6dae671e7687c3e74ce490bad5b815951079aba27cbdb0aeadd708e1553a7  tests/test_stale_rules.py
dc3ebc9ff7edc6afd6d8d0f67e6cbf31e711aa697706254101f9d230742122d3  planning/paradigm-convergence/checks/HUB-TLG-824.py
429997c1cbc2559f163a7c18e6ade521d605e37cb0bc6f66aa5c21c8f5810f8d  planning/paradigm-convergence/audits/HUB-TLG-824-report.md
519eb973de42ea0f841d27364555c1f73650b628ca881f39c834f6899ebcb897  planning/paradigm-convergence/audits/HUB-TLG-824-observation.txt
3d553531274329ba5ea8630c5529c1727216f30f9748bfa9264a2f668ffaf13f  planning/paradigm-convergence/audits/ARC-825a-diff.json
044aff1756385e5ff5b07ee331c5c3b589f0a1c9efc359770bc087efb4c8923d  planning/paradigm-convergence/audits/ARC-825b-diff.json
b8ed19bc07322ecd74a3e06168e83c871b08c7815d818575d337f214e60e4bf7  planning/paradigm-convergence/specs/HUB-AGT-821.md
ea52273bfe8505c393ef19b729e24cc61f2ac80ece75f584a248709efdba1a2f  planning/paradigm-convergence/specs/HUB-AGT-822.md
3a20c1447bf07927a079548c5bd842c8da6147c63c771b9fe4559fbdfabb4d88  planning/paradigm-convergence/specs/HUB-AGT-823.md
7db5578334b68d57d83d5d2b6370dc39d2eeb8483bc4cbbcfa561e7f44d2753a  planning/paradigm-convergence/specs/HUB-ARC-821.md
77d1e0bf68241e244d004ef7058338fecae5f80e3e7cec12fd16361d9eb3e36a  planning/paradigm-convergence/specs/HUB-ARC-822.md
b5d0ac02e6cc1e49847f06dab5585ce90eee7996ae3fe13013e76a50adfe95a5  planning/paradigm-convergence/specs/HUB-ARC-824.md
fe13efde4cfb1032ab6d1096fd5d186235f8e583f2a5266d4022b0d3b3a09867  planning/paradigm-convergence/specs/HUB-ARC-825.md
bf43646f1dd6e64cdceb9d84673d7d6bb331b11a5a9ce2233ce1faf45990d211  planning/paradigm-convergence/specs/HUB-SEC-821.md
9b5d1740c0432fd30f642f7decfa18784e668d59127f5391a567e7ff8646b144  planning/paradigm-convergence/specs/HUB-SEC-822.md
3909705215aa1d8b8c23fb61caf6cd842ef36a547d83ed8c899dc43d164bdefa  planning/paradigm-convergence/specs/HUB-TLG-821.md
8db08a23c0d2867b983efceede44055290cba31b47d60d104b922b8ec8659889  planning/paradigm-convergence/specs/HUB-TLG-822.md
ad2bf6d5a2de24499a3d2559e55126544e5220ec67d52c6ef7da7c9884acb6a7  planning/paradigm-convergence/specs/HUB-TLG-823.md
c1d4ba7c93013865d7a9efe0fc15d882f27ee28caa7133b7b60b33a43bf55159  planning/paradigm-convergence/specs/HUB-TLG-824.md
976c47791c3c59c8e454bddc73c09829cce66d229fdc7570fae037db23a560eb  planning/paradigm-convergence/manifest-w2.md
2fd989e4032f4bc6127b1a95e7fb2de0dc8beb19e4f2c469fed325038f7b5383  planning/paradigm-convergence/audits/HUB-SEC-822-verdict.md
285c2eaed7c55da978bdd6275ffde9dcab9aa2a361e692073d2cb186d639608e  planning/paradigm-convergence/audits/W2-integration-b.txt
```

## Diffs against baseline-w2b

### context/spawn-contract.md

```diff
@@ -1,5 +1,5 @@
 ---
 name: "agentic-config-hub-spawn-contract"
-version: "1.1.0"
+version: "1.4.0"
 description: "Who may spawn a subagent in agentic-config-hub, how deep, with which briefing, and what the parent verifies when the child returns"
 type: "context"
@@ -138,8 +138,14 @@ after steps 2 and 3, so its own files never read as the child's.
    runs it, or reads the stored output it names, and records the command, the input and the output
    path in the ledger's observation column; an `exempt: <class>` entry is checked against D-3.
+   A writing child whose spec names an observation runs it on the real input itself and lists it in
+   `checks_run`; the parent re-runs it, and a child whose `checks_run` lacks it cannot declare
+   `success_predicate` (decision D-OBS-1).
 5. Sends the artifact to `cs-agent-security-auditor` for a verdict. Nobody audits their own work.
    The verdict lists the sha256 of every file it audited. Before the ledger changes, the parent
    compares those hashes with the files' current sha256; a mismatch makes the verdict stale, and
-   the artifact is re-audited, never recorded on the old verdict.
+   the artifact is re-audited, never recorded on the old verdict. A file the verdict rules on
+   without an attached hash is listed `NOT PROVIDED`; the parent writes its sha256, taken from the
+   before-snapshot, into `planning/<engagement>/audits/<item>-evidence.md` under "Hashes for NOT
+   PROVIDED rows", never into the stored verdict, which stays verbatim (decision D-HASH-1).
 
 **Checking order.** Generators and formatters (the agent compiler, the docs generator, any
@@ -220,4 +226,5 @@ cannot damage what it reads.
 | Version | Date | Change | Author |
 |---|---|---|---|
+| 1.4.0 | 2026-11-08 | Section 7 step 4: a writing child runs the spec's observation and lists it in `checks_run`, the parent re-runs it (D-OBS-1). Step 5: `NOT PROVIDED` hashes are filled by the parent in its evidence file, never in the stored verdict (D-HASH-1). Frontmatter version aligned with this log (it still read 1.1.0) (HUB-SEC-822 SEC822-02, 08; amendment A-W2-2, HUB-ARC-824). | ChristianGGJ |
 | 1.3.1 | 2026-11-08 | Section 7 step 4: the parent runs or reads the spec's observation and records it in the ledger. Section 8: declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation; that case joins the closed list (HUB-SEC-821 SEC821-05, 06; amendment A-W2-1). | ChristianGGJ |
 | 1.3.0 | 2026-11-08 | Section 6: `success_predicate` includes one observation of a runnable artifact on real input, recorded in the ledger (D-3); trigger wording made exact (the threshold that fires first; a deliverable for which `success_predicate` fired). Section 8: which exit condition to declare with a deviation or a FAIL row (paradigm-convergence W2, HUB-ARC-822; IMP-14, IMP-24; HUB-SEC-813 C1). | ChristianGGJ |
```

### standards/spec-lifecycle.md

```diff
@@ -10,5 +10,6 @@ the only place where something the project depends on is written down.
 | **open** | the orchestrator drafts the spec from an approved manifest row | orchestrator | section 0 quotes the owner verbatim; every field filled; the acceptance command is proven to FAIL before the change |
 | **approved** | the manifest that lists the item passes its human gate | the owner approves; the orchestrator records it | the briefing generated from the spec passes `spawn_prompt_auditor.py --strict` |
-| **closed** | the item's acceptance command passes on the parent's re-run and its verdict is recorded | orchestrator | section 7 (Closure) is filled: one row per S#, each pointing to where its durable knowledge now lives - a test, a validator rule, a `context/` row, an ADR - or `none` with a reason |
+| **done** | the item's acceptance command passes on the parent's re-run | orchestrator | section 7 (Closure) is filled: one row per S#, each pointing to where its durable knowledge now lives - a test, a validator rule, a `context/` row, an ADR - or `none` with a reason. It is filled here, before the wave's final verdict, so that verdict can read it (decision D-CLOSE-1) |
+| **closed** | the wave's final verdict, which reads section 7, is recorded | orchestrator | the verdict found no finding open against section 7, or the owner accepted it at the gate |
 | **exited** | the engagement's handoff is accepted | orchestrator | the spec is kept or removed according to the retention rule below |
 
@@ -40,5 +41,5 @@ rule, a ground-truth row - so the spec can retire without taking knowledge with
 | The briefing quotes section 0 byte for byte | `spawn_prompt_auditor.py --strict` (SB15) |
 | Acceptance re-run by the parent | the spec's acceptance command (`context/spawn-contract.md` section 7) |
-| Closure filled before exit | the orchestrator at handoff; the auditor reads closures in the final verdict |
+| Closure filled before the final verdict | the orchestrator at `done`; the auditor reads every section 7 in the wave's final verdict (D-CLOSE-1); the owner sees them in the handoff at the `exited` gate |
 
 ## Change Log
@@ -46,4 +47,5 @@ rule, a ground-truth row - so the spec can retire without taking knowledge with
 | Version | Date | Change | Author |
 |---|---|---|---|
+| 1.1.0 | 2026-11-08 | A `done` state: section 7 is filled when acceptance passes, before the wave's final verdict, which reads it; `closed` follows that verdict (HUB-SEC-822 SEC822-04; decision D-CLOSE-1; amendment A-W2-2, HUB-ARC-824). | ChristianGGJ |
 | 1.0.1 | 2026-11-08 | Purge only at `exited`; a `none` row needs a reason that says why no lasting home is needed; observation check; TLG-823 marked pending (HUB-SEC-821 SEC821-05, 07, 08). | ChristianGGJ |
 | 1.0.0 | 2026-11-08 | Initial standard (paradigm-convergence W2, HUB-ARC-822; blueprint IMP-13; decision D-5). | ChristianGGJ |
```

### agents/cs-agent-security-auditor.md

```diff
@@ -171,8 +171,13 @@ section 8), with `files_written` empty:
    after the parent attached their hashes, not that the auditor read every line. Any file the verdict
    rules on without an attached hash is listed with `NOT PROVIDED` in place of a hash, and the parent
-   fills it from its before-snapshot.
+   fills it from its before-snapshot in `audits/<item>-evidence.md`, never in the stored verdict, which
+   stays verbatim (D-HASH-1).
 4. **Verdict line** - `VERDICT: PASS | PASS_WITH_RISKS | FAIL` under the spec's verdict rule.
 5. **Open questions** - what the files could not settle.
 
+In a wave's final verdict the auditor reads section 7 of every spec of the wave and rules on each
+row (the pointer exists, or a `none` row gives a reason why no lasting home is needed), and a missing
+or unsupported row is a finding (D-CLOSE-1).
+
 ```json
 {"envelope_version": "1.0", "work_item": "HUB-SEC-<NNN>", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [], "dod_rows": [], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```

### agents/cs-tooling-engineer.md

```diff
@@ -75,5 +75,5 @@ Each work item runs one bounded loop, in the order of the 5-Phase Protocol:
 | `oscillation` | The same A-B-A-B edit (a fix and its revert) within 4 consecutive attempts |
 | `budget` | As a child: the work item's declared budget, by default 30 tool calls, 50 for a control-plane item (`context/spawn-contract.md` section 6), metered from the transcript, never estimated. Standalone: declared before the loop starts, default 40 tool calls; exceeding it aborts the loop and reports |
-| `success_predicate` | The spec's acceptance command exits with the declared code, the linter `--strict` and the `unittest` suite are green, and the written files equal the scope rows; a delivered script or tool is also observed running on real input (`observation`, `real input`), as `context/spawn-contract.md` section 6 requires |
+| `success_predicate` | The spec's acceptance command exits with the declared code, the linter `--strict` and the `unittest` suite are green, and the written files equal the scope rows; a delivered script or tool is also observed running on real input (`observation`, `real input`), as `context/spawn-contract.md` section 6 requires; when the spec names an observation, the child runs it on the real input itself and lists it in `checks_run`, and without that entry it does not declare `success_predicate` (D-OBS-1) |
 | `escalation_trigger` | A needed third-party dependency, a network call, a change to a gate tool not named in the manifest, a test that can only pass by weakening an assertion, or a contradiction with `context/` -> stop and return to the orchestrator, which escalates to the human (repository owner); never guess |
 
```

### templates/work-item-spec.md

```diff
@@ -97,5 +97,5 @@ How to undo this item exactly. "Undo by hand" is not a rollback; rewrite the ite
 ## 7. Closure
 
-Filled when the item closes, not at issue. One row per S# of section 0: the S# id and where its
+Filled at `done` (acceptance passed on the parent's re-run), before the wave's final verdict, which reads it; not at issue. One row per S# of section 0: the S# id and where its
 durable knowledge now lives. The pointer is one of: a `test` (path), a `validator` rule (tool and
 rule id), a `context/` row (file and section), an `ADR` (path), or `none` with the reason.
```

## Removed lines in the HUB-TLG-824 files against baseline-w2b (parent)

```
== tests/test_subagent_briefing.py
== tests/test_stale_rules.py
-across lines still matches); HTML comments are stripped first, so a clause kept only in a comment is
-missing. FORBIDDEN lists (literal, file globs, reason) rows that must not appear; only a table row
-        elif " ".join(literal.split()) not in " ".join(_strip_comments(_read(path)).split()):
== skills/subagent-briefing/scripts/spawn_brief_builder.py
-            if not any(words in quote for quote in spoken):
== skills/subagent-briefing/scripts/briefing_lib.py
-    (`> - ...`) and empty `>` lines are not quotes."""
-        found.append(match.group(1) if match else body.strip('"'))
-    """(id, words) for each row of an S# table in a section 0 whose second cell holds text in double
-    quotes; a cell without double quotes (a template placeholder) is not a quote claim."""
```

## W2 integration run after A-W2-2 (parent)

```
# W2 integration run after A-W2-2 (parent) 2026-11-09T02:58Z

## validate_repo.py
OVERALL RESULT: PASS
OVERALL (incl. script contract): PASS
validate_repo exit=0

## unittest discover
Ran 881 tests in 75.746s

OK

## loop_auditor --min-score 90
agents/cs-agent-designer.md exit=0
agents/cs-agent-security-auditor.md exit=0
agents/cs-agentic-system-architect.md exit=0
agents/cs-project-planner.md exit=0
agents/cs-prompt-engineer.md exit=0
agents/cs-tooling-engineer.md exit=0

## hitl_gate_validator
workflows/README.md exit=0
workflows/design-ecosystem.md exit=0
workflows/diagnose-runaway.md exit=0
workflows/gate-multiagent-workflow.md exit=0
workflows/harden-agent.md exit=0
workflows/project-planning-pipeline.md exit=0
workflows/team-development.md exit=0

## registration --check
agents/cs-agent-designer.md exit=0
agents/cs-agent-security-auditor.md exit=0
agents/cs-agentic-system-architect.md exit=0
agents/cs-project-planner.md exit=0
agents/cs-prompt-engineer.md exit=0
agents/cs-tooling-engineer.md exit=0

## script contract --strict (W2 Python and all checks)
======================================================================
Files: 27   Errors: 0   Warnings: 0
RESULT: PASS

## acceptance re-runs (full mode)
HUB-TLG-821 exit=0
HUB-AGT-821 exit=0
HUB-ARC-822 exit=0
HUB-AGT-822 exit=0
HUB-TLG-823 exit=0
HUB-TLG-822 exit=0
HUB-ARC-824 exit=0
HUB-AGT-823 exit=0
HUB-TLG-824 exit=0
HUB-AGT-811 exit=0
HUB-TLG-811 exit=0
HUB-ARC-811 exit=0
HUB-AGT-812 exit=0
HUB-TLG-812 exit=0
owner_quotes exit=0

## owner_words_check (skill tool) on this engagement
exit=0
```

## Parent verification of the producers (evidence files)

```
# HUB-AGT-823 - parent evidence

- prompt sent identical to the audited brief: True
- child tool calls (transcript tool_use entries): 15
- envelope validator exit: 0
- git unchanged: True (snap exit 0)
- touched files: agents/cs-agent-security-auditor.md, agents/cs-tooling-engineer.md, planning/paradigm-convergence/audits/HUB-AGT-823-report.md, planning/paradigm-convergence/audits/HUB-AGT-823-snap-before.json, templates/work-item-spec.md
- touched outside scope: none
- acceptance `py -I planning/paradigm-convergence/checks/HUB-AGT-823.py --child` exit: 0

# HUB-TLG-824 - parent evidence

- prompt sent identical to the audited brief: True
- child tool calls (transcript tool_use entries): 29
- envelope validator exit: 0
- git unchanged: True (snap exit 0)
- touched files: planning/paradigm-convergence/audits/HUB-TLG-824-report.md, planning/paradigm-convergence/audits/HUB-TLG-824-snap-before.json, skills/subagent-briefing/scripts/__pycache__/briefing_lib.cpython-312.pyc, skills/subagent-briefing/scripts/briefing_lib.py, skills/subagent-briefing/scripts/spawn_brief_builder.py, tests/test_stale_rules.py, tests/test_subagent_briefing.py
- touched outside scope: none
- acceptance `py -I planning/paradigm-convergence/checks/HUB-TLG-824.py --child` exit: 0

```
