---
name: "performance-regression-hunt"
version: "1.0.0"
description: "Find and fix a frame-budget breach with evidence: baseline capture, triage, one change, after capture, and a comparison that must show IMPROVED."
type: "workflow"
---

# Performance Regression Hunt

The flow that turns "it feels laggy" into a number, a cause, and a proven fix.

## Purpose

Enforce the discipline that makes performance work honest:

1. **Baseline first.** The capture is taken before any code is touched, in an exported build on the target
   tier.
2. **One hypothesis, one measurement.** Changing three things and re-capturing once teaches nothing.
3. **Judged on p99 and stutters**, never on average FPS - the average hides exactly the frames a player
   feels.
4. **No traded breaches.** A change that halves script time by pushing work into physics is not an
   improvement.

A performance claim with no capture attached is rejected at review, which is why the capture steps are
gates in their own right.

## Actors

- **godot-performance-agent** (primary): captures, triages, implements the single change, re-captures.
- **godot-graphics-agent**: receives GPU, draw-call and shader-cost findings.
- **godot-gameplay-agent**: receives per-frame logic findings in its own code.
- **godot-qa-agent**: owns the tests that must stay green across the optimization.
- **godot-code-auditor**: adversarial gate - verifies the captures are comparable and the claim survives.
- **human-reviewer**: HUMAN GATE on the manifest; per-action order for `project.godot` or a bulk refactor.

## Gate map

```mermaid
graph TD
    baseline["1. Baseline capture (read-only)"] --> analyze["2. Analyze + triage"]
    analyze --> route{"3. Owner of the bottleneck?"}
    route -- other pod --> handoff["3a. Hand the finding over"]
    route -- this pod --> manifest["4. Manifest: ONE change"]
    manifest --> gate{"5. HUMAN GATE"}
    gate -- rejected --> manifest
    gate -- approved --> change["6. Apply the single change"]
    change --> after["7. After capture"]
    after --> compare["8. Compare (must be IMPROVED)"]
    compare --> regress["9. Regression tests still green"]
    regress --> audit["10. Adversarial audit"]
```

## Rollback Plan

- **If the change does not improve p99 or the stutter count:** revert it entirely. An unproven optimization
  is complexity with no payment, and the baseline capture is the evidence for reverting.
- **If a bulk refactor is involved:** the manifest's rollback names every file to `git checkout`; the
  refactor is a COSTLY action and never proceeds without that plan approved.
- **If `project.godot` was changed:** revert the setting; global behavior changes are gated precisely
  because they are hard to attribute later.

## Escalation

- **Escalation contact:** `godot-tech-lead`; `human-reviewer` for gated settings and bulk refactors.
- **Escalation trigger:** the budget cannot be met without a design change, the bottleneck belongs to
  another pod, the captures cannot be made comparable, or 3 measure-change-measure cycles produced no
  IMPROVED outcome.

## Exit conditions

`max_iterations` 3 measure-change-measure cycles; `no_progress` 2 cycles where p99 and stutters do not
improve (the hypothesis was wrong); `oscillation` the same optimization applied and reverted twice;
`budget` 30 tool calls / 20 minutes plus one capture pair; `success_predicate` analyzer reports IMPROVED
with no traded breach and the tests still green; `escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "performance-regression-hunt",
  "version": "1.0.0",
  "steps": [
    {
      "id": "baseline-capture",
      "type": "action",
      "description": "DISCOVERY (read-only): export a release build, record 60 s of worst-case gameplay on the target tier with a fixed seed, and file the capture with its header (build, tier, scene, seed, routine). No code is touched.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "analyze-and-triage",
      "type": "check",
      "description": "Run frame_budget_analyzer.py against the per-category budget: percentiles, breach table, stutter list, draw calls. Then triage with the decision tree to name the guilty category and one hypothesis.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["baseline-capture"]
    },
    {
      "id": "static-confirmation",
      "type": "check",
      "description": "Confirm the hypothesis statically: instantiation_churn_scanner.py for allocation spikes, thread_safety_linter.py for offload candidates, or hand the finding to the graphics pod when the evidence points at draw calls or GPU fill.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["analyze-and-triage"]
    },
    {
      "id": "manifest-single-change",
      "type": "action",
      "description": "MANIFEST: exactly ONE change, the files it touches, the pool sizes with their derivation inputs where relevant, the risk of behavior change, and the rollback plan. More than one change makes the after-capture uninterpretable.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["static-confirmation"]
    },
    {
      "id": "human-approval",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. The human approves the single change plus the baseline evidence. A bulk refactor or a project.godot setting additionally needs a per-action order.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["manifest-single-change"]
    },
    {
      "id": "apply-change",
      "type": "action",
      "description": "IMPLEMENTATION: apply the approved change only - pooling, cached lookup, throttled tick, or thread offload with a deferred apply. Nothing else in the same cycle.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Revert the files listed in the approved manifest with git checkout; the baseline capture remains the reference.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval"]
    },
    {
      "id": "after-capture",
      "type": "action",
      "description": "Record the after capture with IDENTICAL settings: same build configuration, tier, scene, seed, routine and duration. Any difference invalidates the comparison.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["apply-change"]
    },
    {
      "id": "compare",
      "type": "check",
      "description": "Run frame_budget_analyzer.py with --baseline. Require outcome IMPROVED (p99 down, stutters not up) and check the full category table for a breach traded from one category into another.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["after-capture"]
    },
    {
      "id": "regression-tests",
      "type": "check",
      "description": "Run the existing suite headless: an optimization is not a redesign, so gameplay behavior must be unchanged and every test still green.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["compare"]
    },
    {
      "id": "adversarial-audit",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: godot-code-auditor verifies both captures came from exported builds on the stated tier with one change between them, re-runs the analyzer and the suite independently, and issues PASS or FAIL.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["regression-tests"]
    }
  ],
  "escalation": {
    "contact": "godot-tech-lead",
    "trigger": "The budget cannot be met without a design change, the bottleneck belongs to another pod, the captures cannot be made comparable, or 3 cycles produced no IMPROVED outcome. Gated settings and bulk refactors escalate to human-reviewer."
  }
}
```
