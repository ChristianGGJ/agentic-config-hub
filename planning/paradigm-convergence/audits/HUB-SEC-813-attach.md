# HUB-SEC-813 attachment - tool output the parent ran (2026-11-08)

## sha256 of every path on the spec's Reviewed line (N2 practice)

```
b7dcd6384d808e54d9c3a42319690178da0b88e943a8dd5b922eb4d3245f4a4d  tests/test_stale_rules.py
a47222fbdb028d97e39768b4f8a46b97d51a34b8b923928439a4398431c25f08  context/spawn-contract.md
82a47024604d8bf1c204729d14eb30b37317441f76d2efc926f2de1abfd9e926  planning/paradigm-convergence/checks/snap.py
a8f38560d01e8373a3d7673200a5d2fc71430bad5dc5779f4f3ecf18e81518f7  planning/paradigm-convergence/checks/recompile.py
98be215c2a1724ab32b59f8319470e40773f4269edb5001ce2d129e6c4c23608  planning/paradigm-convergence/checks/owner_quotes.py
6302b390c300dd4430feb8ead11007f051e4221a906b4207bd0b27e4c18c89d6  planning/paradigm-convergence/checks/HUB-ARC-811.py
ec134e7b48ec436c49fa174113fe5c1f96b21ab60fb72bc0fae5d44c1c08e288  planning/paradigm-convergence/checks/HUB-AGT-812.py
d1afc04bbd4430e2f52d87d8161cf8d9a8957bd8b470b7ffbdfed77c0288efbd  planning/paradigm-convergence/checks/HUB-TLG-812.py
201e7f7e66dd8919b1dfac0e7550721d447d986a8e74b5ab77b7f2977aca3a67  planning/paradigm-convergence/manifest.md
d41dd3eeaa0dc5f228f3d098ba2c1e647f6afefdb412b7b333320ed62a5f1727  planning/paradigm-convergence/audits/HUB-SEC-812-verdict.md
3ebf4e64dc2c06d71e967fec19e9f54f68e9b5a09cc569c4f3fa7d02f175aefb  planning/paradigm-convergence/audits/W1-integration.txt
```

## context/spawn-contract.md: diff against the pre-W1 baseline (1.2.0 and 1.2.1 together)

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
+| S9 | A finding never widens a grant. Whatever the work turns up - a defect in another file, a better design, a broken neighbor - is reported in the envelope under `open_risks`; it authorizes no extra write, scope or phase |
 
 ## 6. A child's exit conditions
 
@@ -101,7 +102,7 @@
 | `oscillation` | The same A-B-A-B edit or decision within 4 consecutive attempts |
 | `budget` | 30 tool calls for the child; the parent reserves 10 for verification, so an item declares 40 in total. 60 in total when the item touches the control plane: `scripts/validate_repo.py`, `scripts/agent_compiler.py`, `scripts/script_contract_linter.py`, `scripts/workflow_runner.py`, `scripts/team_dispatcher.py`, `mcp_servers/**`, or a gate tool of `agent-lanes.md` section 3. Metered, never estimated: an interactive child by the `tool_use` entries of its transcript; a headless child has no transcript, so its cap is stated in turns (30) and metered by the `num_turns` field of `claude -p --output-format json`. A child's calls count against its parent's engagement budget: delegation buys parallelism, never headroom |
 | `success_predicate` | The spec's acceptance command exits with the declared code, and every scope row is delivered with no deviation |
-| `escalation_trigger` | A needed file outside the grant; a red line; ambiguous or conflicting requirements; a contradiction with `context/` -> stop and return, never guess |
+| `escalation_trigger` | Stop and return, never guess, when one of these appears: a needed file outside the grant; a red line; ambiguous or conflicting requirements; a contradiction with `context/`; a change of scope; a destructive or irreversible effect; a permission or security exposure; verification that would cost more than the remaining budget; an external side effect; a residual risk someone would have to accept; anything touching delivery (commit, push, publish, deploy). The list is closed: a concern outside it is reported in the envelope, not escalated. A trigger declared in the child's agent file or in its spec belongs to the list too, and when two apply the stricter wins. A residual risk recorded in `open_risks`, or an action proposed under `awaiting_human_order`, at the end of a completed deliverable does not by itself fire this trigger |
 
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
 
@@ -200,5 +209,7 @@
 
 | Version | Date | Change | Author |
 |---|---|---|---|
+| 1.2.1 | 2026-11-08 | Section 6: triggers declared in the child's agent file or spec join the closed list, the stricter wins; recorded open risks and proposed actions of a completed deliverable do not fire it. S9 names `open_risks` (HUB-SEC-812 N1, N8; decision D-SEC812). | ChristianGGJ |
+| 1.2.0 | 2026-11-08 | S9 (a finding never widens a grant); closed list of escalation triggers; verdicts bound to the sha256 of the audited files, stale verdicts re-audited; checking order; briefings carry the owner's original request (S1-S9) (paradigm-convergence W1, HUB-ARC-811, blueprint IMP-04, IMP-07, IMP-09). | ChristianGGJ |
 | 1.1.0 | 2026-10-16 | Section 1: the child's tool set is fixed by the dispatch, not by prose (hub-orchestration W2 gate, CTX-1, finding A5-01). | ChristianGGJ |
 | 1.0.0 | 2026-10-16 | Initial spawn contract, adopted from Al-Tiket section 6 (hub-orchestration W1, decisions D-1, D-5, D-6, D-8, D-9, D-10; audit HUB-SEC-001 remediated). | ChristianGGJ |
```

## Probes the parent ran on its own fixes
```
N6 snap.py: in a scratch repo, a new file 'revisi<U+00F3>n.md' -> new snap reports the raw name; the old copy reported the C-quoted octal name. Existing non-ASCII files are now hashed (not 'missing').
N5 owner_quotes.py: a spec whose section 0 has no quote -> FAIL '<no owner quote in section 0>'; the template form '> words' + '> - date, channel' -> read and PASS.
```

## W1 integration run

```
# W1 integration run (parent) 2026-11-08T23:26Z

## validate_repo.py
OVERALL RESULT: PASS
SCRIPT CONTRACT (stdlib / --help / --json / ASCII output)
REGISTRATION (agent_compiler.py --check, no drift)
SPAWN TOOL (only the orchestrator holds agent_spawn)
OVERALL (incl. script contract): PASS
validate_repo exit=0

## unittest discover
Ran 849 tests in 68.743s

OK

## loop_auditor --min-score 90 (every agent)
agents/cs-agent-designer.md exit=0
agents/cs-agent-security-auditor.md exit=0
agents/cs-agentic-system-architect.md exit=0
agents/cs-project-planner.md exit=0
agents/cs-prompt-engineer.md exit=0
agents/cs-tooling-engineer.md exit=0

## hitl_gate_validator (every workflow)
workflows/README.md exit=0
workflows/design-ecosystem.md exit=0
workflows/diagnose-runaway.md exit=0
workflows/gate-multiagent-workflow.md exit=0
workflows/harden-agent.md exit=0
workflows/project-planning-pipeline.md exit=0
workflows/team-development.md exit=0

## registration --check (every agent)
agents/cs-agent-designer.md exit=0
agents/cs-agent-security-auditor.md exit=0
agents/cs-agentic-system-architect.md exit=0
agents/cs-project-planner.md exit=0
agents/cs-prompt-engineer.md exit=0
agents/cs-tooling-engineer.md exit=0

## script contract --strict (W1 Python)
Files: 12   Errors: 0   Warnings: 1 (planning/paradigm-convergence/checks/HUB-TLG-811.py:114, C7; fixed after this run with chr(), re-lint: 0 warnings)
By rule: C7=1
RESULT: PASS

## acceptance re-runs (full mode)
HUB-AGT-811 exit=0
HUB-TLG-811 exit=0
HUB-ARC-811 exit=0
HUB-AGT-812 exit=0
HUB-TLG-812 exit=0
owner_quotes exit=0
```
