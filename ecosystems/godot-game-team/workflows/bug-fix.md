---
name: "bug-fix"
version: "1.0.0"
description: "Fix a reported defect with a failing test first: reproduce, locate the cause, gate the scoped fix, then prove it with the test that used to fail."
type: "workflow"
---

# Bug Fix

The narrowest flow in the ecosystem, and the one most often done wrong: a fix applied before the bug is
reproduced is a guess, and a fix with no failing test is a fix nobody can prove.

## Purpose

Three properties, in this order:

1. **Reproduce first.** A defect that cannot be reproduced deterministically is investigated, not patched.
2. **A failing test before the fix.** The test is written from the report, it fails, and then it passes. That
   sequence is what proves the fix addresses the reported behavior rather than something adjacent.
3. **Scoped.** The manifest names the files; a bug fix that grows into a refactor stops and returns to
   planning as a separate item.

## Actors

- **godot-qa-agent**: reproduces the defect and writes the failing test.
- The **owning pod agent** (gameplay, graphics, persistence, tooling, performance, devops): applies the fix
  inside its own boundaries.
- **godot-architecture-agent** (consulted): only when the cause is a pattern defect rather than a local one.
- **godot-code-auditor**: adversarial gate; verifies the test failed before and passes after.
- **human-reviewer**: HUMAN GATE on the fix manifest; per-action order if the fix touches anything
  irreversible.

## Gate map

```mermaid
graph TD
    reproduce["1. Reproduce (read-only)"] --> failing["2. Write the FAILING test"]
    failing --> locate["3. Locate the cause"]
    locate --> route{"4. Local defect or pattern defect?"}
    route -- pattern --> escalate["4a. Escalate to the architect"]
    route -- local --> manifest["5. Scoped manifest"]
    manifest --> gate{"6. HUMAN GATE"}
    gate -- rejected --> manifest
    gate -- approved --> fix["7. Apply the scoped fix"]
    fix --> prove["8. The failing test now passes"]
    prove --> regress["9. Full suite still green"]
    regress --> audit["10. Adversarial audit"]
```

## Rollback Plan

- **If the fix does not make the failing test pass:** revert the fix (`git checkout` the manifest's files).
  The test stays - it documents a real defect that is still open.
- **If the fix breaks another test:** revert immediately. Two behaviors are in conflict, which is a design
  question for the architect, not a patch to widen.
- **If the fix grew beyond the manifest:** revert and re-plan. Scope creep inside a bug fix is how a
  one-line defect becomes an unreviewable diff.

## Escalation

- **Escalation contact:** `godot-tech-lead`; `godot-architecture-agent` for pattern defects;
  `human-reviewer` for gates and irreversible actions.
- **Escalation trigger:** the defect cannot be reproduced deterministically, the cause is a pattern defect,
  the fix would exceed the manifest, the fix touches player data, or 3 cycles exhausted.

## Exit conditions

`max_iterations` 3 fix-and-verify cycles; `no_progress` 2 cycles where the failing test still fails;
`oscillation` the same fix applied and reverted twice; `budget` 25 tool calls / 15 minutes per defect;
`success_predicate` the previously failing test passes, the full suite is green, and the static gates for the
touched area are clean; `escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "bug-fix",
  "version": "1.0.0",
  "steps": [
    {
      "id": "reproduce",
      "type": "action",
      "description": "DISCOVERY (read-only): reproduce the defect from the report - same build, same tier, same seed where relevant - and record the exact steps. A defect that cannot be reproduced deterministically is investigated, never patched. No writes.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": []
    },
    {
      "id": "failing-test",
      "type": "action",
      "description": "godot-qa-agent writes a test that encodes the reported behavior and CONFIRMS IT FAILS on the current build. The failing test is the specification of the fix. Classified REVERSIBLE: it only adds a new file, so it precedes the gate deliberately - the gate guards the fix, not the evidence.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": "Delete the test file created in this run.",
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["reproduce"]
    },
    {
      "id": "locate-cause",
      "type": "action",
      "description": "Locate the cause with the static tools and the relevant packs: a coupling defect, a missing guard, an unhandled failure path, a budget breach, or a pattern defect. Classify it as local (this pod fixes it) or pattern (the architect decides).",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["failing-test"]
    },
    {
      "id": "manifest",
      "type": "action",
      "description": "MANIFEST: the smallest set of files that fixes the cause, the risk of behavior change elsewhere, and the rollback plan. If the fix cannot be scoped to those files, it is a redesign and returns to planning.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["locate-cause"]
    },
    {
      "id": "human-approval",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. The human approves the scoped fix. A fix touching player data, a gated file, or another pod's boundary needs an explicit per-action order here.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["manifest"]
    },
    {
      "id": "apply-fix",
      "type": "action",
      "description": "IMPLEMENTATION: apply the fix inside the approved files only. No opportunistic cleanup, no adjacent improvement - those are separate work items with their own specs.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "git checkout the files listed in the approved manifest; the failing test remains as documentation of the open defect.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval"]
    },
    {
      "id": "prove-fix",
      "type": "check",
      "description": "Run the previously failing test: it must now pass. This is the only evidence that the fix addresses the reported behavior rather than something adjacent to it.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["apply-fix"]
    },
    {
      "id": "regression-suite",
      "type": "check",
      "description": "Run the full suite headless plus the static gates for the touched area: nothing else may have broken, and no new BLOCKING finding may appear.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["prove-fix"]
    },
    {
      "id": "adversarial-audit",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: godot-code-auditor confirms the test failed before the fix and passes after, re-runs the suite and the gates independently, checks the diff stayed inside the manifest, and issues PASS or FAIL.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["regression-suite"]
    }
  ],
  "escalation": {
    "contact": "godot-tech-lead",
    "trigger": "The defect cannot be reproduced deterministically, the cause is a pattern defect, the fix would exceed the manifest, the fix touches player data, or 3 cycles exhausted. Pattern defects go to godot-architecture-agent; gates to human-reviewer."
  }
}
```
