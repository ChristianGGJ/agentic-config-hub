# HUB-SEC-822 attachment - tool output the parent ran (2026-11-09)

Large files are not inlined (test modules, friction_bench.py, owner_words_check.py, the baseline JSON): read them from disk; their hashes are below.

## sha256 of every path on the spec's Reviewed line

```
27b784c40d7eb921f112fd8774759bf181ce8bb7d3124ae77daeb46a3f44e031  scripts/friction_bench.py
e4bb3415209546fa67f0bf9fcd781df6809d27800a041a00af5da8ac8fa2ed2c  tests/test_friction_bench.py
ff435f07f40a9f3e1058f191da2d8ce3f9d0f61e90d1747b78f4f8d213f4c67a  planning/paradigm-convergence/bench/README.md
2931bea3879ef5515853a0af652f7ec43fe5002686ff001e7f5354d1da989dc5  planning/paradigm-convergence/bench/baseline-2026-11-08b.json
f7cf13f6deafbb322ac7a096885cb9763d04bb9507ec417acfbd92ec15600413  templates/work-item-spec.md
58c57e1e5fef9dd9d913731a40dda75d6c58ccf1bdeda1a1865a824a64f1bff5  skills/spec-driven-workflow/SKILL.md
d1eb8e02339b26aa73e54143868c8a5980f68aa425c30fb9870fc202f3f075fa  context/spawn-contract.md
a78268c7f781931a092f9858fbeff7aaed10c1282fa49a17469f4e78f27a66e7  standards/spec-lifecycle.md
2282026345b0a7c5cd84c867be9c586aa112e33e7890f1f47413d84e62bd229c  standards/CLAUDE.md
8eed1900ec0af7b5948e9af6949d04d83d4ee5457e5ee74a8191b34e81a7aef7  planning/paradigm-convergence/specs/HUB-ARC-821.md
a1f05e372dd71b3f91bc48841b355aadc6a025f9b73acb63944ea8a118f62b9e  planning/paradigm-convergence/specs/HUB-ARC-822.md
49f856ab935b43d2201a1b7dd4eea0d7e30fce50cce63f92fb1382dba65e3a59  planning/paradigm-convergence/audits/HUB-ARC-822-red.txt
4bcefc5029035e62580c4245ac0b48d79dae2d90b861a84cc80976f397915a86  agents/cs-agentic-system-architect.md
a20cff4cdba3585b4dd3478ba84ecf37ded8ee0e99c7112f99d286493165b142  agents/cs-agent-security-auditor.md
89e768f9c698f27fcf59264302f03e1cc613575ef8b1cd6646437a94fded23c6  agents/cs-tooling-engineer.md
4838cfaef722bfa3919d1af716ef504c9e832750ae2f18d0e17369cfaaef3c63  skills/subagent-briefing/scripts/spawn_brief_builder.py
3308624f45e74518bc2cbd5d4bdc4a49cbb5a15cc7ce7f5fb670e8e1dd7ebebb  skills/subagent-briefing/scripts/briefing_lib.py
c0d1a63dd8e6d0c2c58160ac42c4146afcba002b836d363b2628129a38678fdc  skills/subagent-briefing/scripts/owner_words_check.py
77c91b0589d5c505e1a1393f9a89b8556b590005c33f78de2abe16174a51cf55  skills/subagent-briefing/SKILL.md
ec306bc102498457b2297d01c5505e74d59e82c924c64dd7957b20255249a16c  tests/test_subagent_briefing.py
b751b0f0d655a15e3c4c17e33b8fd5066e81ce15a08da8619aea67fbc6c48c6f  tests/test_stale_rules.py
ef111fce36b4149aa40327049a6464b98f39ed0dbc1f1c83afbeeb256dfa490c  planning/paradigm-convergence/audits/ARC-823a-diff.json
6d23de6e28d8cc476e213fba778e2687d0e17750bd865b313829a89c98b777bb  planning/paradigm-convergence/audits/ARC-823b-diff.json
1749fcc94dc3b1b8e7f459dbc32377a201487cce30b7bd51cdbfa4ab3f9753c4  planning/paradigm-convergence/audits/ARC-823c-diff.json
27c1a5634e70de9fbf798bfd60d7f96dbbc8fe7dfa1882486d52e32d0eee8e45  planning/paradigm-convergence/audits/ARC-823d-diff.json
214c5639625973076ebceb5306a1b914ffdf2cc1cd54bcf0611d9cd06881522e  planning/paradigm-convergence/checks/HUB-TLG-821.py
0831291225ab3645234af97762b402f7934bea5f3c03bb1906227fba057d72be  planning/paradigm-convergence/checks/HUB-AGT-821.py
f70aaaeb55f8c1dcdade8c787a23f7b150529521bb8a79fa92404586453caca6  planning/paradigm-convergence/checks/HUB-ARC-822.py
6034ec843d1f54ca1a819a48f3e578be60846444bb7f8dc336a5a9fa666f496e  planning/paradigm-convergence/checks/HUB-AGT-822.py
8b3acc008e24edbaf53685e9fb1a2dcc4f809fcbe72813111322f6a310e67881  planning/paradigm-convergence/checks/HUB-TLG-823.py
567a68764a15dbfc918a412a3a193505a1e2f17df83334eeb0d59e724e6d8247  planning/paradigm-convergence/checks/HUB-TLG-822.py
141ac5827aba4b05cdcadd1c8ec6ca5de759e4e50969ac12f09be83af074e0e0  planning/paradigm-convergence/manifest-w2.md
7948b0e1ff7f64c0c6ca7ae69edd47b009cd90b3b77f240dd29f61cfb9231946  planning/paradigm-convergence/audits/HUB-SEC-821-verdict.md
fb189d3237816c0d53d5dee232acad82137b214beb69380a017e1816c13c94ff  planning/paradigm-convergence/audits/W2-integration.txt
```

## Diffs against baseline-w2

### context/spawn-contract.md

```diff
@@ -101,8 +101,8 @@
 | `no_progress` | 2 consecutive attempts with the identical set of failing checks and no change to the touched files |
 | `oscillation` | The same A-B-A-B edit or decision within 4 consecutive attempts |
 | `budget` | 30 tool calls for the child; the parent reserves 10 for verification, so an item declares 40 in total. 60 in total when the item touches the control plane: `scripts/validate_repo.py`, `scripts/agent_compiler.py`, `scripts/script_contract_linter.py`, `scripts/workflow_runner.py`, `scripts/team_dispatcher.py`, `mcp_servers/**`, or a gate tool of `agent-lanes.md` section 3. Metered, never estimated: an interactive child by the `tool_use` entries of its transcript; a headless child has no transcript, so its cap is stated in turns (30) and metered by the `num_turns` field of `claude -p --output-format json`. A child's calls count against its parent's engagement budget: delegation buys parallelism, never headroom |
-| `success_predicate` | The spec's acceptance command exits with the declared code, and every scope row is delivered with no deviation |
-| `escalation_trigger` | Stop and return, never guess, when one of these appears: a needed file outside the grant; a red line; ambiguous or conflicting requirements; a contradiction with `context/`; a change of scope; a destructive or irreversible effect; a permission or security exposure; verification that would cost more than the remaining budget; an external side effect; a residual risk someone would have to accept; anything touching delivery (commit, push, publish, deploy). The list is closed: a concern outside it is reported in the envelope, not escalated. A trigger declared in the child's agent file or in its spec belongs to the list too, and when two apply the stricter wins. A residual risk recorded in `open_risks`, or an action proposed under `awaiting_human_order`, at the end of a completed deliverable does not by itself fire this trigger |
+| `success_predicate` | The spec's acceptance command exits with the declared code, and every scope row is delivered with no deviation. When the item delivers an artifact that runs - a script or tool, an agent or a workflow - the spec also names one observation of it running on real input (the command and where its output is stored), and the parent records that observation in the ledger next to the conformance result; templates, standards and `context/` files are exempt, having no run of their own (decision D-3) |
+| `escalation_trigger` | Stop and return, never guess, when one of these appears: a needed file outside the grant; a red line; ambiguous or conflicting requirements; a contradiction with `context/`; a change of scope; a destructive or irreversible effect; a permission or security exposure; verification that would cost more than the remaining budget; an external side effect; a residual risk someone would have to accept; anything touching delivery (commit, push, publish, deploy); work that is complete while a FAIL row or a deviation remains (section 8). The list is closed: a concern outside it is reported in the envelope, not escalated. A trigger declared in the child's agent file or in its spec belongs to the list too; any one of them fires, and when two set different thresholds for the same condition, the threshold that fires first wins. A residual risk recorded in `open_risks`, or an action proposed under `awaiting_human_order`, at the end of a deliverable for which `success_predicate` fired does not by itself fire this trigger |
 
 ## 7. The parent verifies; it does not trust
 
@@ -134,6 +134,9 @@
    plus listed paths whose sha256 (size and time for S2 paths) changed since the snapshot. Any touched file outside the spec's scope rows,
    or any mismatch with the envelope's `files_written`, is a deviation.
 4. Re-runs the acceptance command recorded in the spec, never the commands listed by the child.
+   When the spec's `Observation` row names a run (section 6, `success_predicate`), the parent
+   runs it, or reads the stored output it names, and records the command, the input and the output
+   path in the ledger's observation column; an `exempt: <class>` entry is checked against D-3.
 5. Sends the artifact to `cs-agent-security-auditor` for a verdict. Nobody audits their own work.
    The verdict lists the sha256 of every file it audited. Before the ledger changes, the parent
    compares those hashes with the files' current sha256; a mismatch makes the verdict stale, and
@@ -180,6 +183,13 @@
 | `open_risks` | Residual risks, each with a severity and an owner |
 | `awaiting_human_order` | Irreversible actions proposed and not executed, each with its rollback consequence |
 
+**Which exit condition to declare.** A non-empty `deviations` list, or any `dod_rows` entry that is
+FAIL, means the child never declares `success_predicate`. It declares the exit condition that
+stopped the work (`max_iterations`, `no_progress`, `oscillation` or `budget`), or
+`escalation_trigger` when the work is complete but a FAIL row or a deviation remains, and says why
+in the report. A row marked NOT_APPLICABLE carries a reason the parent can check against the spec;
+"see open_risks" is not a reason.
+
 ## 9. The ledger has one writer
 
 The Shared Iteration Ledger of an engagement (`planning/<engagement>/manifest.md`, or an
@@ -209,6 +219,8 @@
 
 | Version | Date | Change | Author |
 |---|---|---|---|
+| 1.3.1 | 2026-11-08 | Section 7 step 4: the parent runs or reads the spec's observation and records it in the ledger. Section 8: declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation; that case joins the closed list (HUB-SEC-821 SEC821-05, 06; amendment A-W2-1). | ChristianGGJ |
+| 1.3.0 | 2026-11-08 | Section 6: `success_predicate` includes one observation of a runnable artifact on real input, recorded in the ledger (D-3); trigger wording made exact (the threshold that fires first; a deliverable for which `success_predicate` fired). Section 8: which exit condition to declare with a deviation or a FAIL row (paradigm-convergence W2, HUB-ARC-822; IMP-14, IMP-24; HUB-SEC-813 C1). | ChristianGGJ |
 | 1.2.1 | 2026-11-08 | Section 6: triggers declared in the child's agent file or spec join the closed list, the stricter wins; recorded open risks and proposed actions of a completed deliverable do not fire it. S9 names `open_risks` (HUB-SEC-812 N1, N8; decision D-SEC812). | ChristianGGJ |
 | 1.2.0 | 2026-11-08 | S9 (a finding never widens a grant); closed list of escalation triggers; verdicts bound to the sha256 of the audited files, stale verdicts re-audited; checking order; briefings carry the owner's original request (S1-S9) (paradigm-convergence W1, HUB-ARC-811, blueprint IMP-04, IMP-07, IMP-09). | ChristianGGJ |
 | 1.1.0 | 2026-10-16 | Section 1: the child's tool set is fixed by the dispatch, not by prose (hub-orchestration W2 gate, CTX-1, finding A5-01). | ChristianGGJ |
```

### agents/cs-agentic-system-architect.md

```diff
@@ -108,7 +108,7 @@
 - Every escalation names a contact (the requesting human) and the trigger that fired.
 - **Lossless gate relay.** When this agent presents a gate, a consent request or a child's escalation
   to the owner, the options and the child's words are relayed whole: never summarized, reordered,
-  merged or omitted. A summary may follow, labeled as the orchestrator's own.
+  merged or omitted. A summary may follow, labeled as the orchestrator's own. When it relays a child's report or a `verdict` at a gate, it `cites` the `stored` `verbatim` file (`planning/<engagement>/audits/<item>-report.md` or `-verdict.md`) so the owner can compare the relay with the original.
 
 ### Boundaries
 
@@ -218,7 +218,7 @@
   forward.
 - **Phase 4 - IMPLEMENTATION.** Write only within its lane and against the manifest rows (the
   manifest, specs, ledger and audit records, and the gated files a row names), and delegate each work item (Subagent Delegation). Any file, item or owner not in the approved
-  manifest is a deviation: stop and return to Phase 2. The orchestrator reads back every write it makes to the ledger and to a spec (and to the manifest) and records nothing as done until the read-back matches.
+  manifest is a deviation: stop and return to Phase 2. The orchestrator reads back every write it makes to the ledger and to a spec (and to the manifest) and records nothing as done until the read-back matches. It `reads back` every write to the ledger, a spec, the manifest and every stored `verdict` file; this rule `overrides` the `harness` default of not re-reading an edited file, and a read-back matches when the text read equals the `intended text`.
 - **Phase 5 - SELF-REVIEW & HANDOFF.** Diff the delivered files against the manifest (the deviation
   list must be empty), run the integration audit (`loop_auditor.py`, `hitl_gate_validator.py`,
   `scripts/validate_repo.py`), check every ledger row against the evidence that produced it, and
```

### agents/cs-agent-security-auditor.md

```diff
@@ -167,7 +167,10 @@
    (`context/spawn-contract.md` section 7 step 5); a mismatch makes the verdict stale and the artifact
    is re-audited. A verdict without this table is malformed and rejected on sight. This agent writes
    nothing and has no shell: it copies the hashes the parent attached for the files it read, and says
-   so when it does.
+   so when it does. The table binds `staleness`, `not coverage`: it proves the files did not change
+   after the parent attached their hashes, not that the auditor read every line. Any file the verdict
+   rules on without an attached hash is listed with `NOT PROVIDED` in place of a hash, and the parent
+   fills it from its before-snapshot.
 4. **Verdict line** - `VERDICT: PASS | PASS_WITH_RISKS | FAIL` under the spec's verdict rule.
 5. **Open questions** - what the files could not settle.
 
```

### agents/cs-tooling-engineer.md

```diff
@@ -74,7 +74,7 @@
 | `no_progress` | 2 consecutive attempts with the identical set of failing checks and no change to the touched files |
 | `oscillation` | The same A-B-A-B edit (a fix and its revert) within 4 consecutive attempts |
 | `budget` | As a child: the work item's declared budget, by default 30 tool calls, 50 for a control-plane item (`context/spawn-contract.md` section 6), metered from the transcript, never estimated. Standalone: declared before the loop starts, default 40 tool calls; exceeding it aborts the loop and reports |
-| `success_predicate` | The spec's acceptance command exits with the declared code, the linter `--strict` and the `unittest` suite are green, and the written files equal the scope rows |
+| `success_predicate` | The spec's acceptance command exits with the declared code, the linter `--strict` and the `unittest` suite are green, and the written files equal the scope rows; a delivered script or tool is also observed running on real input (`observation`, `real input`), as `context/spawn-contract.md` section 6 requires |
 | `escalation_trigger` | A needed third-party dependency, a network call, a change to a gate tool not named in the manifest, a test that can only pass by weakening an assertion, or a contradiction with `context/` -> stop and return to the orchestrator, which escalates to the human (repository owner); never guess |
 
 When this agent runs as a delegated child, the thresholds of `context/spawn-contract.md` section 6
```

### templates/work-item-spec.md

```diff
@@ -68,6 +68,10 @@
 | A1 | `S1` | `<observable property>` | `<command>` exits `<code>` |
 | A2 | `guard` | `<observable property>` | `<command>` exits `<code>` |
 
+| Observation | Value |
+|---|---|
+| Observation | `<command, input and the path where its output is stored: one run of the delivered artifact on real input>`, or `exempt: <class>` (template, standard or `context/`, per decision D-3) |
+
 **Acceptance command** (the parent re-runs this, never the child's own list):
 
 ```bash
@@ -89,3 +93,19 @@
 | Rev | Date | Change |
 |---|---|---|
 | r1 | `<YYYY-MM-DD>` | Issued |
+
+## 7. Closure
+
+Filled when the item closes, not at issue. One row per S# of section 0: the S# id and where its
+durable knowledge now lives. The pointer is one of: a `test` (path), a `validator` rule (tool and
+rule id), a `context/` row (file and section), an `ADR` (path), or `none` with the reason.
+
+| S# | Durable knowledge lives in | Pointer |
+|---|---|---|
+| S1 | `<test, validator, context/, ADR or none>` | `<path, tool and rule id, file and section, or the reason for none>` |
+| S2 | `<test, validator, context/, ADR or none>` | `<path, tool and rule id, file and section, or the reason for none>` |
+
+Retention rule: in the hub the closed spec stays under `planning/<engagement>/specs/` as a record;
+a product ecosystem may git-ignore and purge closed specs under its own manifest, only once the
+item is `exited` and every row of this section points somewhere durable. A `none` row counts only
+with a reason that says why the requirement needs no `lasting home`.
```

### skills/subagent-briefing/scripts/spawn_brief_builder.py

```diff
@@ -145,9 +145,17 @@
         start = next((m for m in found if m.group(2).startswith(original_heading)), None)
         following = next((m for m in found if start is not None and m.start() > start.start()), None)
         inner = [m for m in lib.headings(original_quote)][1:]
-        if inner or (start is not None and following is not None and len(following.group(1)) < len(start.group(1))):
+        between = lib.headings_between(spec_text, original_heading,
+                                       config.get("spec_scope_section", "1. Scope"))
+        if inner or between or (start is not None and following is not None
+                                and len(following.group(1)) < len(start.group(1))):
             raise lib.RefusalError("section '%s' of the spec contains a heading line: a pasted heading "
                                    "truncates the owner's words; remove it" % original_heading)
+        spoken = lib.owner_quotes(original_quote)
+        for sid, words in lib.quote_cells(original_quote):
+            if not any(words in quote for quote in spoken):
+                raise lib.RefusalError("%s quotes words that are not in any owner quote of section '%s': "
+                                       "%s" % (sid, original_heading, lib.ascii_safe(words[:60])))
     scope_heading = config.get("spec_scope_section", "1. Scope")
     scope_quote = lib.find_section(spec_text, scope_heading)
     if scope_quote is None or config["spec_scope_label"] not in scope_quote:
```

## W2 integration run (parent)

```
# W2 integration run (parent) 2026-11-09T01:16Z

## validate_repo.py
OVERALL RESULT: PASS
OVERALL (incl. script contract): PASS
validate_repo exit=0

## unittest discover
Ran 877 tests in 79.898s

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
Files: 24   Errors: 0   Warnings: 2
By rule: C8=2
RESULT: PASS

## acceptance re-runs (full mode)
HUB-TLG-821 exit=0
HUB-AGT-821 exit=0
HUB-ARC-822 exit=0
HUB-AGT-822 exit=0
HUB-TLG-823 exit=0
HUB-TLG-822 exit=0
HUB-AGT-811 exit=0
HUB-TLG-811 exit=0
HUB-ARC-811 exit=0
HUB-AGT-812 exit=0
HUB-TLG-812 exit=0
owner_quotes exit=0

## owner_words_check (skill tool) on this engagement
exit=0

## sha256 of the W2 deliverables

## Addendum 2026-11-09T01:28Z
The two C8 warnings were in planning/paradigm-convergence/checks/HUB-TLG-823.py (Spanish owner words as literals); the check now reads the record from manifest.md section 0a. Re-lint:
Files: 15   Errors: 0   Warnings: 0
RESULT: PASS
HUB-TLG-823 full re-run:
RESULT: PASS
```

## Recompile evidence summary
```
ARC-823a pending 3 extra [] missing [] git_unchanged True
ARC-823b pending 3 extra [] missing [] git_unchanged True
ARC-823c pending 7 extra [] missing [] git_unchanged True
ARC-823d pending 9 extra [] missing [] git_unchanged True
```
