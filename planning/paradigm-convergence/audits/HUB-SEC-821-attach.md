# HUB-SEC-821 attachment - tool output the parent ran (2026-11-08)

## sha256 of every path on the spec's Reviewed line

```
bf11b69903e144332c5c1b79f9f5d6e6cee60795fb2718a92886474dac9f7526  scripts/friction_bench.py
a493be39e8034098509974e344e3457a5c8249a5ee07dbeae4cbb549162ecbdc  tests/test_friction_bench.py
7d567edd88d90ff4788b3464b4bbbb055cb1e607cab93bcb8cb9881b07244636  planning/paradigm-convergence/bench/README.md
f678dfc5d3ea348d3ce1eb9688d506ef61975d38ff07dc67675995642c40e690  planning/paradigm-convergence/bench/baseline.json
7006958668012ca3c693c36e9792c38abc67a640dac7432b1272dc8260a410e2  planning/paradigm-convergence/bench/baseline.txt
72d7d763da4915401b4328a828090daf5a54fc79da8cee69e4d5e3ecc106ecfa  templates/work-item-spec.md
518ff0a680f582dbd66d94c1c2cfa227414d11c360aa003913fe6811b43d45d9  skills/spec-driven-workflow/SKILL.md
9cfada3201cfa50facf6a329d3a0749d336ff9f780b9ddf28188a4b64cc450dc  context/spawn-contract.md
a427058d18d9713866762581877cd0a9854171a7f64f3d36226abf90cf3afffa  standards/spec-lifecycle.md
ef111fce36b4149aa40327049a6464b98f39ed0dbc1f1c83afbeeb256dfa490c  planning/paradigm-convergence/audits/ARC-823a-diff.json
06fcd7d4549f07494e066e6091d23d6dd8fafe85263ca502a17442dc2bc5e98e  planning/paradigm-convergence/checks/HUB-TLG-821.py
fac3c1622deb7b248d69d5638840420f9939ca0772eabcb21050ae472ff74059  planning/paradigm-convergence/checks/HUB-AGT-821.py
cf8b54d6ed39792498bc311ee60c1d14b6ec40839a79cf3eecce196514c4f583  planning/paradigm-convergence/checks/HUB-ARC-822.py
7f852e9774f0962b913cd4253e49e6802b21397dbc1685e5c99e559cd705c6e6  planning/paradigm-convergence/manifest-w2.md
```

## Diffs against baseline-w2

### templates/work-item-spec.md

```diff
@@ -89,3 +89,18 @@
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
+a product ecosystem may git-ignore and purge closed specs under its own manifest, once every row
+of this section points somewhere durable.
```

### skills/spec-driven-workflow/SKILL.md

```diff
@@ -221,6 +221,22 @@
 
 ---
 
+## Closure Step
+
+**Goal:** A finished spec can be archived without losing anything the requirements taught you.
+
+A spec is a working document; once the work is done it rots if nobody says where its knowledge lives now. When the spec is done, record for each requirement where its `durable knowledge` now lives:
+
+- a **test** (the acceptance criterion became an executable check),
+- a **validator rule** (a tool now enforces it),
+- a **ground-truth document** (a standing project doc states it as a rule),
+- a **decision record** (an ADR explains why it was chosen),
+- or **none**, with the reason it needs no lasting home.
+
+Write one row per requirement: its id, then the pointer. A requirement with no pointer and no stated reason is not closed; either give it a home or write why it has none. Once every row points somewhere durable, the spec may be archived or purged under your team's own retention policy; until then it stays as the only record.
+
+---
+
 ## Integration with TDD Guide
 
 Spec-driven workflow and TDD are complementary, not competing:
```

### context/spawn-contract.md

```diff
@@ -101,8 +101,8 @@
 | `no_progress` | 2 consecutive attempts with the identical set of failing checks and no change to the touched files |
 | `oscillation` | The same A-B-A-B edit or decision within 4 consecutive attempts |
 | `budget` | 30 tool calls for the child; the parent reserves 10 for verification, so an item declares 40 in total. 60 in total when the item touches the control plane: `scripts/validate_repo.py`, `scripts/agent_compiler.py`, `scripts/script_contract_linter.py`, `scripts/workflow_runner.py`, `scripts/team_dispatcher.py`, `mcp_servers/**`, or a gate tool of `agent-lanes.md` section 3. Metered, never estimated: an interactive child by the `tool_use` entries of its transcript; a headless child has no transcript, so its cap is stated in turns (30) and metered by the `num_turns` field of `claude -p --output-format json`. A child's calls count against its parent's engagement budget: delegation buys parallelism, never headroom |
-| `success_predicate` | The spec's acceptance command exits with the declared code, and every scope row is delivered with no deviation |
-| `escalation_trigger` | Stop and return, never guess, when one of these appears: a needed file outside the grant; a red line; ambiguous or conflicting requirements; a contradiction with `context/`; a change of scope; a destructive or irreversible effect; a permission or security exposure; verification that would cost more than the remaining budget; an external side effect; a residual risk someone would have to accept; anything touching delivery (commit, push, publish, deploy). The list is closed: a concern outside it is reported in the envelope, not escalated. A trigger declared in the child's agent file or in its spec belongs to the list too, and when two apply the stricter wins. A residual risk recorded in `open_risks`, or an action proposed under `awaiting_human_order`, at the end of a completed deliverable does not by itself fire this trigger |
+| `success_predicate` | The spec's acceptance command exits with the declared code, and every scope row is delivered with no deviation. When the item delivers an artifact that runs - a script or tool, an agent or a workflow - the spec also names one observation of it running on real input (the command and where its output is stored), and the parent records that observation in the ledger next to the conformance result; templates, standards and `context/` files are exempt, having no run of their own (decision D-3) |
+| `escalation_trigger` | Stop and return, never guess, when one of these appears: a needed file outside the grant; a red line; ambiguous or conflicting requirements; a contradiction with `context/`; a change of scope; a destructive or irreversible effect; a permission or security exposure; verification that would cost more than the remaining budget; an external side effect; a residual risk someone would have to accept; anything touching delivery (commit, push, publish, deploy). The list is closed: a concern outside it is reported in the envelope, not escalated. A trigger declared in the child's agent file or in its spec belongs to the list too; any one of them fires, and when two set different thresholds for the same condition, the threshold that fires first wins. A residual risk recorded in `open_risks`, or an action proposed under `awaiting_human_order`, at the end of a deliverable for which `success_predicate` fired does not by itself fire this trigger |
 
 ## 7. The parent verifies; it does not trust
 
@@ -180,6 +180,11 @@
 | `open_risks` | Residual risks, each with a severity and an owner |
 | `awaiting_human_order` | Irreversible actions proposed and not executed, each with its rollback consequence |
 
+**Which exit condition to declare.** A non-empty `deviations` list, or any `dod_rows` entry that is
+FAIL, means the child declares `escalation_trigger` (or `max_iterations` when that cap is what
+stopped it), never `success_predicate`, and says why in the report. A row marked NOT_APPLICABLE
+carries a reason the parent can check against the spec; "see open_risks" is not a reason.
+
 ## 9. The ledger has one writer
 
 The Shared Iteration Ledger of an engagement (`planning/<engagement>/manifest.md`, or an
@@ -209,6 +214,7 @@
 
 | Version | Date | Change | Author |
 |---|---|---|---|
+| 1.3.0 | 2026-11-08 | Section 6: `success_predicate` includes one observation of a runnable artifact on real input, recorded in the ledger (D-3); trigger wording made exact (the threshold that fires first; a deliverable for which `success_predicate` fired). Section 8: which exit condition to declare with a deviation or a FAIL row (paradigm-convergence W2, HUB-ARC-822; IMP-14, IMP-24; HUB-SEC-813 C1). | ChristianGGJ |
 | 1.2.1 | 2026-11-08 | Section 6: triggers declared in the child's agent file or spec join the closed list, the stricter wins; recorded open risks and proposed actions of a completed deliverable do not fire it. S9 names `open_risks` (HUB-SEC-812 N1, N8; decision D-SEC812). | ChristianGGJ |
 | 1.2.0 | 2026-11-08 | S9 (a finding never widens a grant); closed list of escalation triggers; verdicts bound to the sha256 of the audited files, stale verdicts re-audited; checking order; briefings carry the owner's original request (S1-S9) (paradigm-convergence W1, HUB-ARC-811, blueprint IMP-04, IMP-07, IMP-09). | ChristianGGJ |
 | 1.1.0 | 2026-10-16 | Section 1: the child's tool set is fixed by the dispatch, not by prose (hub-orchestration W2 gate, CTX-1, finding A5-01). | ChristianGGJ |
```

## Acceptance re-runs (parent, full mode)

### py planning/paradigm-convergence/checks/HUB-TLG-821.py
```
A1 PASS - scripts/friction_bench.py exists; --help exit 0 and names --json
A2 PASS - known engagement measured exactly (exit 0; got {"child_turns": 15, "cost_usd": 1.5, "decisions": 2, "dispatches": 3, "duration_s": 3.0, "escalations": 1, "remediation_cycles": 1, "verdicts": {"FAIL": 1, "PASS": 1, "PASS_WITH_RISKS": 1}})
A3 PASS - an engagement with no artifacts reports every metric n/a, never 0
A4 PASS - no composite score anywhere in the output
A5 PASS - every metric moves up when artifacts are added and down when removed
A6 PASS - real corpus: exit 0, 15 engagements with measured child turns, ASCII output True
A7 PASS - tests green (0); script contract --strict, zero findings (0, 0)
A8 PASS - full suite green (0)
RESULT: PASS
exit=0
```

### py planning/paradigm-convergence/checks/HUB-AGT-821.py
```
A1 PASS - template headings 0-7 present and in order; 7 is Closure
A2 PASS - Closure records, per S#, where its durable knowledge went: test, validator rule, context/ row, ADR, or none
A3 PASS - Closure states the D-5 rule: hub specs stay under planning/; product ecosystems may purge under their own manifest
A4 PASS - skill: a Closure step that says where durable knowledge goes; no hub path
A5 PASS - template ASCII; skill adds no non-ASCII line; the W1 check HUB-AGT-811 --child still passes (0)
A6 PASS - validate_repo.py exit 0 (0)
RESULT: PASS
exit=0
```

### py planning/paradigm-convergence/checks/HUB-ARC-822.py
```
A1 PASS - success_predicate row: an observation of a runnable artifact on real input, recorded in the ledger; exempt classes; D-3
A2 PASS - section 8: a non-empty deviations list or a FAIL row never declares success_predicate (IMP-24)
A3 PASS - C1 wording: the threshold that fires first; a deliverable for which success_predicate fired
A4 PASS - Change Log 1.3.0
A5 PASS - standards/spec-lifecycle.md: open -> approved -> closed -> exited, section 7, the D-5 purge rule
A6 PASS - both files ASCII
A7 PASS - briefing and stale-rule suites green (0); W1 contract check still passes (0)
RESULT: PASS
exit=0
```

## Parent's hand cross-check of the verdict metric
```
paradigm-convergence: manual 3 PASS_WITH_RISKS, tool {FAIL 0, PASS 0, PASS_WITH_RISKS 3}
hub-backlog-1: manual 1 PASS + 1 FAIL, tool {FAIL 1, PASS 1, PASS_WITH_RISKS 0} (r1 tool had reported 21 PASS)
consede-erp-lifecycle: manual 3 PASS_WITH_RISKS, tool {FAIL 0, PASS 0, PASS_WITH_RISKS 3}
```

## ARC-823a recompile evidence
```json
{
 "step": "ARC-823a",
 "git_unchanged": true,
 "pending": [
  ".agents/skills/spec-driven-workflow/SKILL.md",
  ".claude/skills/spec-driven-workflow/SKILL.md",
  "planning/hub-orchestration/compile-report.json"
 ],
 "touched": [
  ".agents/skills/spec-driven-workflow/SKILL.md",
  ".claude/skills/spec-driven-workflow/SKILL.md",
  "planning/hub-orchestration/compile-report.json",
  "planning/paradigm-convergence/audits/ARC-823a-dry-run.txt",
  "planning/paradigm-convergence/audits/ARC-823a-snap-before.json",
  "planning/paradigm-convergence/baseline/ARC-823a/.agents/skills/spec-driven-workflow/SKILL.md",
  "planning/paradigm-convergence/baseline/ARC-823a/.claude/skills/spec-driven-workflow/SKILL.md",
  "planning/paradigm-convergence/baseline/ARC-823a/planning/hub-orchestration/compile-report.json"
 ],
 "extra": [],
 "missing": []
}
```
