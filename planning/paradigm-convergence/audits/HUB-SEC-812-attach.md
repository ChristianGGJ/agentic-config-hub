# HUB-SEC-812 attachment - tool output the parent ran (2026-11-08)

Files not diffed here (templates/work-item-spec.md, skills/spec-driven-workflow/SKILL.md, skills/subagent-briefing/SKILL.md, tests/test_subagent_briefing.py): read them and their baseline copies under planning/paradigm-convergence/baseline/ directly.

## Current sha256 of every reviewed file

```
390253e45cb96b9663b5bfdf676cb46a59c1de2f6695f71293cb45f45be6e0a2  context/spawn-contract.md
334b01c427aa151b7c2eca5514eb01c66bb60e63f22a9222006d43cb01d40127  AGENTS.md
5837694d556515e221a1bb82156d05df97aeea341f4a0cda87634ddd1eb39161  agents/cs-agentic-system-architect.md
935a6421dd7b67306c2a30f76ea4abb3e7fecc1d946cabbb6f4cfff73b2077f9  agents/cs-agent-security-auditor.md
9268119fdb56bf22d9a9fb362b8dd31c6b998f09e36428c5e74ae75016491d49  templates/work-item-spec.md
23d79470c01919edc3172b51b0802d31f8e0911b0107e46b057ada779be0c92f  skills/spec-driven-workflow/SKILL.md
634dca4076e41988bf9711a89752a6e22489dc51201db9f04459bc08ca86314d  skills/subagent-briefing/scripts/spawn_brief_builder.py
f3c50928517501686c2410128f5ad54ca701e11ae3bc8911bfb30c22f5a56435  skills/subagent-briefing/SKILL.md
756dd5c17f132f48c11d06fc716db820b94530bf5797ae6629b83cd0d3f95e8d  tests/test_subagent_briefing.py
```

## Diffs against the baseline copies

### context/spawn-contract.md

```diff
@@ -55,9 +55,9 @@
 | 1 | The child's identity and remit | the child's agent file: frontmatter `description` and `## Role & Expertise` |
 | 2 | The 5-Phase Protocol and the single phase it is authorized for | the child's agent file; the authorization line is generated |
 | 3 | Its write paths, narrowed by the spec's scope rows (Phase 4 only) | `agent-lanes.md` section 2, narrowed by the spec |
-| 4 | The red lines F1-F12 and the child rules S1-S8 | `boundaries.md` Forbidden table; section 5 of this file |
+| 4 | The red lines F1-F12 and the child rules S1-S9 | `boundaries.md` Forbidden table; section 5 of this file |
 | 5 | Its numeric exit conditions | section 6 of this file, or the spec's own budget row when stricter |
-| 6 | The work item: id, task, acceptance command | the spec under `planning/<engagement>/specs/` |
+| 6 | The work item: the owner's original request (verbatim), id, task, acceptance command | the spec under `planning/<engagement>/specs/`; the original request is its section 0 |
 | 7 | The output contract: report plus one return envelope | section 8 of this file |
 | 8 | The depth cap and the parent's verification duty | sections 2 and 7 of this file |
 
@@ -89,6 +89,7 @@
 | S6 | No network call, no package install, no new third-party dependency (F2, F3, F7) |
 | S7 | No irreversible action. Propose it under `awaiting_human_order` with its rollback consequence |
 | S8 | End the report with exactly one return envelope (section 8) |
+| S9 | A finding never widens a grant. Whatever the work turns up - a defect in another file, a better design, a broken neighbor - is reported in the envelope; it authorizes no extra write, scope or phase |
 
 ## 6. A child's exit conditions
 
@@ -101,7 +102,7 @@
 | `oscillation` | The same A-B-A-B edit or decision within 4 consecutive attempts |
 | `budget` | 30 tool calls for the child; the parent reserves 10 for verification, so an item declares 40 in total. 60 in total when the item touches the control plane: `scripts/validate_repo.py`, `scripts/agent_compiler.py`, `scripts/script_contract_linter.py`, `scripts/workflow_runner.py`, `scripts/team_dispatcher.py`, `mcp_servers/**`, or a gate tool of `agent-lanes.md` section 3. Metered, never estimated: an interactive child by the `tool_use` entries of its transcript; a headless child has no transcript, so its cap is stated in turns (30) and metered by the `num_turns` field of `claude -p --output-format json`. A child's calls count against its parent's engagement budget: delegation buys parallelism, never headroom |
 | `success_predicate` | The spec's acceptance command exits with the declared code, and every scope row is delivered with no deviation |
-| `escalation_trigger` | A needed file outside the grant; a red line; ambiguous or conflicting requirements; a contradiction with `context/` -> stop and return, never guess |
+| `escalation_trigger` | Stop and return, never guess, when one of these appears: a needed file outside the grant; a red line; ambiguous or conflicting requirements; a contradiction with `context/`; a change of scope; a destructive or irreversible effect; a permission or security exposure; verification that would cost more than the remaining budget; an external side effect; a residual risk someone would have to accept; anything touching delivery (commit, push, publish, deploy). The list is closed: a concern outside it is reported in the envelope, not escalated |
 
 ## 7. The parent verifies; it does not trust
 
@@ -134,6 +135,14 @@
    or any mismatch with the envelope's `files_written`, is a deviation.
 4. Re-runs the acceptance command recorded in the spec, never the commands listed by the child.
 5. Sends the artifact to `cs-agent-security-auditor` for a verdict. Nobody audits their own work.
+   The verdict lists the sha256 of every file it audited. Before the ledger changes, the parent
+   compares those hashes with the files' current sha256; a mismatch makes the verdict stale, and
+   the artifact is re-audited, never recorded on the old verdict.
+
+**Checking order.** Generators and formatters (the agent compiler, the docs generator, any
+formatter) run before verification, never after it, and any check that runs after verification
+must leave every byte unchanged. Otherwise the bytes that were verified are not the bytes that
+are delivered.
 
 A parent that cannot verify a claim escalates to the human rather than accepting it.
 
@@ -200,5 +209,6 @@
 
 | Version | Date | Change | Author |
 |---|---|---|---|
+| 1.2.0 | 2026-11-08 | S9 (a finding never widens a grant); closed list of escalation triggers; verdicts bound to the sha256 of the audited files, stale verdicts re-audited; checking order; briefings carry the owner's original request (S1-S9) (paradigm-convergence W1, HUB-ARC-811, blueprint IMP-04, IMP-07, IMP-09). | ChristianGGJ |
 | 1.1.0 | 2026-10-16 | Section 1: the child's tool set is fixed by the dispatch, not by prose (hub-orchestration W2 gate, CTX-1, finding A5-01). | ChristianGGJ |
 | 1.0.0 | 2026-10-16 | Initial spawn contract, adopted from Al-Tiket section 6 (hub-orchestration W1, decisions D-1, D-5, D-6, D-8, D-9, D-10; audit HUB-SEC-001 remediated). | ChristianGGJ |
```

### AGENTS.md

```diff
@@ -43,5 +43,5 @@
   stop), IMPLEMENTATION (strictly against the approved manifest), SELF-REVIEW and HANDOFF.
 - Every irreversible action waits for a human order. Never start a session in a permission-bypass
   mode.
-- The red lines are `context/boundaries.md` F1-F12 and the child rules S1-S8 of
+- The red lines are `context/boundaries.md` F1-F12 and the child rules S1-S9 of
   `context/spawn-contract.md` section 5.
```

### agents/cs-agentic-system-architect.md

```diff
@@ -106,6 +106,9 @@
 - Reversible writes (its own manifest, specs and ledger; a specialist's scaffolding) proceed only in
   Phase 4, strictly against the approved manifest.
 - Every escalation names a contact (the requesting human) and the trigger that fired.
+- **Lossless gate relay.** When this agent presents a gate, a consent request or a child's escalation
+  to the owner, the options and the child's words are relayed whole: never summarized, reordered,
+  merged or omitted. A summary may follow, labeled as the orchestrator's own.
 
 ### Boundaries
 
@@ -215,7 +218,7 @@
   forward.
 - **Phase 4 - IMPLEMENTATION.** Write only within its lane and against the manifest rows (the
   manifest, specs, ledger and audit records, and the gated files a row names), and delegate each work item (Subagent Delegation). Any file, item or owner not in the approved
-  manifest is a deviation: stop and return to Phase 2.
+  manifest is a deviation: stop and return to Phase 2. The orchestrator reads back every write it makes to the ledger and to a spec (and to the manifest) and records nothing as done until the read-back matches.
 - **Phase 5 - SELF-REVIEW & HANDOFF.** Diff the delivered files against the manifest (the deviation
   list must be empty), run the integration audit (`loop_auditor.py`, `hitl_gate_validator.py`,
   `scripts/validate_repo.py`), check every ledger row against the evidence that produced it, and
@@ -281,7 +284,7 @@
 7. **Open risks** - each with a severity and an owner.
 8. **Items awaiting a human order** - irreversible actions proposed and not executed, with their
    rollback consequence.
-9. **Proposed atomic commits (NOT executed - await a per-action human order)**.
+9. **Proposed atomic commits (NOT executed - await a per-action human order)**: the cuts follow the work unit (one work item, or one reviewable slice of it), each with its files and a conventional-commit message; they are proposals for the owner's per-action order, never executed.
 
 ```json
 {"envelope_version": "1.0", "work_item": "HUB-ARC-<NNN>", "producer": "cs-agentic-system-architect", "recipient": "human-reviewer", "phase_reached": 5, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [], "dod_rows": [], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```

### agents/cs-agent-security-auditor.md

```diff
@@ -162,8 +162,14 @@
    NOT-FIXED, with evidence.
 2. **Findings** - id, severity (CRITICAL / HIGH / MEDIUM / LOW), file and line or a quote, the
    finding, a proposed fix, and the wave or role it is addressed to.
-3. **Verdict line** - `VERDICT: PASS | PASS_WITH_RISKS | FAIL` under the spec's verdict rule.
-4. **Open questions** - what the files could not settle.
+3. **Audited files** - a table with the path and `sha256` of every file the verdict rules on, as read
+   during the audit. The parent compares these hashes with the files' current sha256
+   (`context/spawn-contract.md` section 7 step 5); a mismatch makes the verdict stale and the artifact
+   is re-audited. A verdict without this table is malformed and rejected on sight. This agent writes
+   nothing and has no shell: it copies the hashes the parent attached for the files it read, and says
+   so when it does.
+4. **Verdict line** - `VERDICT: PASS | PASS_WITH_RISKS | FAIL` under the spec's verdict rule.
+5. **Open questions** - what the files could not settle.
 
 ```json
 {"envelope_version": "1.0", "work_item": "HUB-SEC-<NNN>", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [], "dod_rows": [], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```

### skills/subagent-briefing/scripts/spawn_brief_builder.py

```diff
@@ -138,7 +138,22 @@
         if part is None:
             raise lib.RefusalError("the spec has no section '%s'" % heading)
         spec_quotes.append(part)
-    own_rows, other_rows = lib.labeled_tokens(spec_quotes[0], config["spec_scope_label"])
+    original_heading = config.get("spec_original_section", "0. Original request")
+    if original_heading in config["spec_sections"]:
+        original_quote = spec_quotes[config["spec_sections"].index(original_heading)]
+        found = lib.headings(spec_text)
+        start = next((m for m in found if m.group(2).startswith(original_heading)), None)
+        following = next((m for m in found if start is not None and m.start() > start.start()), None)
+        inner = [m for m in lib.headings(original_quote)][1:]
+        if inner or (start is not None and following is not None and len(following.group(1)) < len(start.group(1))):
+            raise lib.RefusalError("section '%s' of the spec contains a heading line: a pasted heading "
+                                   "truncates the owner's words; remove it" % original_heading)
+    scope_heading = config.get("spec_scope_section", "1. Scope")
+    scope_quote = lib.find_section(spec_text, scope_heading)
+    if scope_quote is None or config["spec_scope_label"] not in scope_quote:
+        raise lib.RefusalError("the spec's section '%s' does not carry the scope line '%s'"
+                               % (scope_heading, config["spec_scope_label"]))
+    own_rows, other_rows = lib.labeled_tokens(scope_quote, config["spec_scope_label"])
     gated_rows = lib.row_tokens(lib.spec_field(spec_text, "Gated files"))
     gated = lib.gated_globs(quote("gated"))
     for path in args.paths:
```

## Acceptance re-runs (parent, full mode)

### py planning/paradigm-convergence/checks/HUB-ARC-811.py
```
A1 PASS - section 5 has S9: a finding never widens a grant
A2 PASS - section 6 escalation_trigger is a closed list with the eleven triggers
A3 PASS - section 7: verdict lists audited sha256; parent compares; mismatch = stale verdict
A4 PASS - section 7 states the checking order (generate before verify; later checks byte-neutral)
A5 PASS - S1-S8 replaced by S1-S9 in section 3 and AGENTS.md
A6 PASS - Change Log 1.2.0; section 3 element 6 names the original request
A7 PASS - spawn-contract.md ASCII
A8 PASS - briefing suite (0) and validate_repo.py (0) green
RESULT: PASS
exit=0
```

### py planning/paradigm-convergence/checks/HUB-AGT-812.py
```
A1 PASS - architect: lossless gate relay in Approval and Irreversibility or The 5-Phase Protocol
A2 PASS - architect: one sentence makes the orchestrator read back every ledger and spec write
A3 PASS - architect: Output Contract item 9 proposes commit cuts per work unit
A4 PASS - auditor: Output Contract requires an audited-files table with sha256; a verdict without it is malformed
A5 PASS - loop_auditor --min-score 90 on both (0, 0)
A6 PASS - no new non-ASCII line in either file
A7 PASS - frontmatter of both agents unchanged (tools, model, skills)
A8 PASS - validate_repo.py exit 0 (0)
RESULT: PASS
exit=0
```

### py planning/paradigm-convergence/checks/owner_quotes.py
```
PASS HUB-AGT-811.md: Vamos a analizar el cambiar el paradicma del ecosistema, lan
PASS HUB-AGT-811.md: ok escribe el blueprint desde las mejoras a extraer de los d
PASS HUB-AGT-811.md: ok aprobado, procede con W1
PASS HUB-AGT-811.md: ok procede con las recomendaciones
PASS HUB-AGT-812.md: Vamos a analizar el cambiar el paradicma del ecosistema, lan
PASS HUB-AGT-812.md: ok escribe el blueprint desde las mejoras a extraer de los d
PASS HUB-AGT-812.md: ok aprobado, procede con W1
PASS HUB-SEC-811.md: Vamos a analizar el cambiar el paradicma del ecosistema, lan
PASS HUB-SEC-811.md: ok aprobado, procede con W1
PASS HUB-SEC-811.md: si
PASS HUB-SEC-812.md: Vamos a analizar el cambiar el paradicma del ecosistema, lan
PASS HUB-SEC-812.md: ok aprobado, procede con W1
PASS HUB-SEC-812.md: ok procede con las recomendaciones
PASS HUB-TLG-811.md: Vamos a analizar el cambiar el paradicma del ecosistema, lan
PASS HUB-TLG-811.md: ok escribe el blueprint desde las mejoras a extraer de los d
PASS HUB-TLG-811.md: ok aprobado, procede con W1
PASS HUB-TLG-811.md: ok procede con las recomendaciones
PASS HUB-TLG-811.md: ok procede
PASS HUB-TLG-812.md: Vamos a analizar el cambiar el paradicma del ecosistema, lan
PASS HUB-TLG-812.md: ok escribe el blueprint desde las mejoras a extraer de los d
PASS HUB-TLG-812.md: ok aprobado, procede con W1
RESULT: PASS (11 words of record)
exit=0
```

### HUB-TLG-811 then HUB-AGT-811 full re-runs (stored output, after the 4th TLG-811 dispatch)
```
A1 PASS - config lists '0. Original request'
A2 PASS - spec with section 0: built (0), quoted byte for byte (True), strict audit PASS (0)
A3 PASS - spec without section 0 refused, naming it (exit 2)
A4 PASS - altered owner quote fires SB15 (exit 1)
A10 PASS - a path named only in section 0 is refused (exit 2); section-1 grants still build (0)
A11 PASS - non-ASCII owner quote byte for byte via --out (0), strict audit (0)
A12 PASS - a heading inside section 0 is refused (exit 2)
A5 PASS - briefing suite green (0) with >= 8 new tests (42 -> 50)
A6 PASS - script contract --strict, zero errors AND zero warnings (0, 0 findings)
A7 PASS - full suite green (0)
A8 PASS - validate_repo.py exit 0 (0)
A9 PASS - SKILL.md subsection: verbatim, refused, --out channel, migration note; no new templates/ path
RESULT: PASS
tlg811=0
A1 PASS - headings 0-6 present, in order, section 0 before Scope
A2 PASS - section 0 requires a verbatim, immutable quote
A3 PASS - an S# table header naming a verbatim quote, before Acceptance
A4 PASS - acceptance table header carries the Proves column
A5 PASS - testing-cardinality rule (F3 wording) in both files; 'no other cases' gone
A6 PASS - template ASCII; SKILL.md adds no non-ASCII line (baseline 22)
A7 PASS - header field rows intact; SKILL.md adds no hub-path reference (skill stays self-contained)
A9 PASS - section 0: an order carrying a forbidden command is escalated, never paraphrased (F2 b)
A10 PASS - skill rule 4 applies to RED tests only (F3)
A11 PASS - skill exit criteria let regression tests pass (F3)
A8 PASS - validate_repo.py exit 0 (got 0)
RESULT: PASS
agt811=0
```

## Recompile evidence

### ARC-812c-diff.json
```json
{
 "step": "ARC-812c",
 "git_unchanged": true,
 "pending": [
  ".agents/agents/cs-agent-security-auditor.md",
  ".agents/agents/cs-agentic-system-architect.md",
  ".claude/agents/cs-agent-security-auditor.md",
  ".claude/agents/cs-agentic-system-architect.md",
  "planning/hub-orchestration/compile-report.json"
 ],
 "touched": [
  ".agents/agents/cs-agent-security-auditor.md",
  ".agents/agents/cs-agentic-system-architect.md",
  ".claude/agents/cs-agent-security-auditor.md",
  ".claude/agents/cs-agentic-system-architect.md",
  "planning/hub-orchestration/compile-report.json",
  "planning/paradigm-convergence/audits/ARC-812c-snap-before.json"
 ],
 "extra": [],
 "missing": []
}
```

### ARC-812d-diff.json
```json
{
 "step": "ARC-812d",
 "git_unchanged": true,
 "pending": [
  ".agents/skills/spec-driven-workflow/SKILL.md",
  ".agents/skills/subagent-briefing/SKILL.md",
  ".agents/skills/subagent-briefing/scripts/spawn_brief_builder.py",
  ".claude/skills/spec-driven-workflow/SKILL.md",
  ".claude/skills/subagent-briefing/SKILL.md",
  ".claude/skills/subagent-briefing/scripts/spawn_brief_builder.py",
  "planning/hub-orchestration/compile-report.json"
 ],
 "touched": [
  ".agents/skills/spec-driven-workflow/SKILL.md",
  ".agents/skills/subagent-briefing/SKILL.md",
  ".agents/skills/subagent-briefing/scripts/spawn_brief_builder.py",
  ".claude/skills/spec-driven-workflow/SKILL.md",
  ".claude/skills/subagent-briefing/SKILL.md",
  ".claude/skills/subagent-briefing/scripts/spawn_brief_builder.py",
  "planning/hub-orchestration/compile-report.json",
  "planning/paradigm-convergence/audits/ARC-812d-snap-before.json"
 ],
 "extra": [],
 "missing": []
}
```
