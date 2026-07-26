---
name: "refactor-decoupling-pass"
version: "1.0.0"
description: "Remove coupling defects (hardcoded paths, sibling reaches, cross-language string calls) one node at a time, with behavior held constant and the tests as the proof."
type: "workflow"
---

# Refactor / Decoupling Pass

The maintenance flow. Runs when the coupling scanner has accumulated BLOCKING findings, or when a scene can
no longer be instantiated on its own.

## Purpose

Refactor without becoming a redesign:

1. **Behavior is held constant.** The existing tests are the contract; a refactor that changes them is a
   redesign and returns to planning.
2. **One node at a time**, re-scanning after each. A bulk edit across scenes hides which change broke what.
3. Each finding maps to a **named refactor** (C1-C9, I1-I9), decided in the manifest before any edit.
4. A refactor spanning more than one scene is a **COSTLY** action: it needs the gate plus an approved
   rollback plan.

## Actors

- **godot-architecture-agent** (primary): triages the findings and decides each refactor.
- **godot-gameplay-agent**: applies the refactor inside its own files when the change is in gameplay code.
- **godot-qa-agent**: confirms the tests still pass unchanged - the definition of "behavior held".
- **godot-code-auditor**: adversarial gate; verifies the scanner is clean and the tests were not edited.
- **human-reviewer**: HUMAN GATE on the manifest; per-action order for a multi-scene refactor.

## Gate map

```mermaid
graph TD
    scan["1. Scan + triage (read-only)"] --> map["2. Map findings to named refactors"]
    map --> manifest["3. Manifest incl. per-file rollback"]
    manifest --> gate{"4. HUMAN GATE"}
    gate -- rejected --> map
    gate -- approved --> refactor["5. Refactor one node at a time"]
    refactor --> rescan["6. Re-scan after each node"]
    rescan --> tests["7. Existing tests unchanged and green"]
    tests --> standalone["8. Scenes instantiate standalone"]
    standalone --> audit["9. Adversarial audit"]
```

## Rollback Plan

- **Per node:** `git checkout` the single file just refactored; the loop is designed so one node is the unit
  of rollback.
- **Whole pass:** `git checkout` every file listed in the approved manifest. Because behavior was held
  constant, a full revert restores a known-good state.
- **If a test had to change:** stop. That means behavior changed, so the pass is reverted and the work
  returns to planning as a redesign item.

## Escalation

- **Escalation contact:** `godot-tech-lead`; `human-reviewer` for multi-scene refactors.
- **Escalation trigger:** a finding cannot be fixed without changing behavior, a suppression is being used
  to hide a defect rather than document a decision, the refactor spans scenes owned by another pod, or
  3 cycles exhausted.

## Exit conditions

`max_iterations` 3 refactor-and-rescan cycles per finding group; `no_progress` 2 cycles with the same
BLOCKING findings; `oscillation` the same file refactored and reverted twice; `budget` 40 tool calls /
20 minutes per pass; `success_predicate` scanners zero BLOCKING over the touched paths, tests unchanged and
green, touched scenes instantiate standalone; `escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "refactor-decoupling-pass",
  "version": "1.0.0",
  "steps": [
    {
      "id": "scan-and-triage",
      "type": "action",
      "description": "DISCOVERY (read-only): run coupling_scanner.py and interop_boundary_scanner.py with --json over the target paths, group findings by rule, and record which suppressions already exist and whether their reasons are real. No writes.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "map-refactors",
      "type": "action",
      "description": "Map each BLOCKING finding to its named refactor using the rule-to-refactor tables: which reference becomes an @export, which parent wires which children, which bus event replaces a reach, which bridge pattern replaces a string call.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["scan-and-triage"]
    },
    {
      "id": "manifest",
      "type": "action",
      "description": "MANIFEST: the ordered list of nodes to refactor, the per-file rollback, the tests that must stay green unchanged, and an explicit note when the pass spans more than one scene (a COSTLY action).",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["map-refactors"]
    },
    {
      "id": "human-approval",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. The human approves the refactor list and the rollback plan. A multi-scene refactor requires an explicit per-action order at this gate.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["manifest"]
    },
    {
      "id": "refactor-one-node",
      "type": "action",
      "description": "IMPLEMENTATION: refactor a single node - replace the path lookup with an injected reference, move the wiring to the parent, or replace the cross-language string call with a signal or typed method. Behavior is not changed.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "git checkout the single file just refactored; one node is the unit of rollback by design.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval"]
    },
    {
      "id": "rescan",
      "type": "check",
      "description": "Re-run the scanners over the touched paths after each node. The finding count must fall monotonically; if it does not, the refactor introduced a new coupling and is reverted.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["refactor-one-node"]
    },
    {
      "id": "tests-unchanged",
      "type": "check",
      "description": "Run the existing suite headless WITHOUT editing any test. Green and unchanged is the definition of 'behavior held constant'; a test that had to change means this was a redesign, and the pass is reverted.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["rescan"]
    },
    {
      "id": "standalone-instantiation",
      "type": "check",
      "description": "Confirm every touched scene instantiates standalone in a GUT test - the acceptance criterion for decoupling, and the reason the pass was run at all.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["tests-unchanged"]
    },
    {
      "id": "adversarial-audit",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: godot-code-auditor re-runs the scanners and the suite independently, verifies no test file was modified, checks every remaining suppression has a real reason, and issues PASS or FAIL.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["standalone-instantiation"]
    }
  ],
  "escalation": {
    "contact": "godot-tech-lead",
    "trigger": "A finding cannot be fixed without changing behavior, a suppression is hiding a defect instead of documenting a decision, the refactor spans another pod's scenes, or 3 cycles exhausted. Multi-scene refactors escalate to human-reviewer."
  }
}
```
