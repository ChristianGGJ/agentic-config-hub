---
name: "new-gameplay-feature"
version: "1.0.0"
description: "Implement an approved gameplay work item: architecture decision, state graph, components, pooled spawning, tests, capture, and an adversarial audit."
type: "workflow"
---

# New Gameplay Feature

The main production flow. Takes one approved spec and turns it into working gameplay that is decoupled,
tested, and inside the frame budget.

## Purpose

Keep four things true at once, which is exactly what a feature built in a hurry breaks:

1. The feature is **composed** (components and states), not a god script.
2. Nothing reaches through the tree: dependencies are injected.
3. Steady-state spawning allocates nothing per frame.
4. The behavior is covered by tests that can actually fail.

The architecture decision happens **before** implementation, so the pod is never inventing a second
architecture inside a feature.

## Actors

- **godot-architecture-agent**: decides or confirms the wiring, the state model and the component split;
  authors and validates the state spec.
- **godot-gameplay-agent** (primary): implements the states, components and spawners.
- **godot-qa-agent**: writes the coverage, including the failure paths.
- **godot-performance-agent** (consulted): takes the capture when the feature is spawn-heavy.
- **godot-code-auditor**: adversarial gate on the delivered diff.
- **human-reviewer**: HUMAN GATE on the change manifest; per-action orders for anything irreversible.

## Gate map

```mermaid
graph TD
    discovery["1. Discovery (read-only)"] --> arch["2. Architecture decision + state spec"]
    arch --> validate_spec["3. Validate state spec"]
    validate_spec --> manifest["4. Change manifest"]
    manifest --> gate{"5. HUMAN GATE"}
    gate -- rejected --> manifest
    gate -- approved --> implement["6. Implement states + components"]
    implement --> pool["7. Route spawning through a pool"]
    pool --> tests["8. Tests (happy + failure paths)"]
    tests --> capture["9. T1 capture"]
    capture --> selfreview["10. Self-review"]
    selfreview --> audit["11. Adversarial audit"]
```

## Rollback Plan

- **If implementation fails:** delete the files created in this run and `git checkout` the modified scenes
  and scripts - the manifest lists both sets explicitly.
- **If the capture shows a breach:** the feature stays unmerged; the item returns to Phase 2 with the
  capture attached, or escalates to the performance agent.
- **If a scene was overwritten incorrectly:** restore it from git; this is why scene edits are named in the
  manifest and gated rather than improvised.

## Escalation

- **Escalation contact:** `godot-tech-lead` (craft and scope), `human-reviewer` (gates and irreversible
  actions).
- **Escalation trigger:** the approved design does not fit the requirement, an ambiguity in the spec,
  3 self-review cycles exhausted (`max_iterations`), a needed gated file, or a budget the feature cannot
  meet.

## Exit conditions

`max_iterations` 3 implement-and-self-review cycles; `no_progress` 2 cycles with the same failing checks;
`oscillation` an A-B-A-B fix pattern within a window of 4; `budget` 40 tool calls / 15 minutes per item;
`success_predicate` every acceptance criterion in the spec passes; `escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "new-gameplay-feature",
  "version": "1.0.0",
  "steps": [
    {
      "id": "discovery",
      "type": "action",
      "description": "DISCOVERY (read-only): read the spec, the context packs it names, the existing actor scene and scripts. Confirm the state spec still validates. No writes.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "architecture-decision",
      "type": "action",
      "description": "godot-architecture-agent decides or confirms the wiring (injection vs bus event), the behavior model (FSM or BT), and the component split; records it in an ADR and authors specs/fsm/<actor>.json if needed.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["discovery"]
    },
    {
      "id": "validate-state-spec",
      "type": "check",
      "description": "Run fsm_spec_validator.py over the state or behavior spec: no unreachable state, no dead end, no nondeterministic trigger, depth and size within thresholds. Fix on paper, never in five scripts.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["architecture-decision"]
    },
    {
      "id": "manifest",
      "type": "action",
      "description": "MANIFEST: the exact file table (one script per state id, component wiring, scene edits), the pool sizes with their derivation inputs, the risks, and the rollback plan naming which files to delete and which to git checkout.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["validate-state-spec"]
    },
    {
      "id": "human-approval",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. The human approves, edits or rejects the manifest. No write occurs before approval; a scene edit without a gate is an unreviewable change to authored content.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["manifest"]
    },
    {
      "id": "implement-states-and-components",
      "type": "action",
      "description": "IMPLEMENTATION: write one script per state id from the approved spec using the state contract (enter/exit symmetry, transitions requested not performed), wire components by exported reference, and delete every mode boolean the machine replaces.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete the created scripts and git checkout the modified scenes and actor scripts listed in the approved manifest.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval"]
    },
    {
      "id": "route-spawning-through-pool",
      "type": "action",
      "description": "Anything spawned during play acquires from a prewarmed pool and releases instead of freeing. Pool sizes come from pool_sizing_calculator.py with the inputs recorded in the manifest.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Revert the pool registration and the spawner changes named in the manifest.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["implement-states-and-components"]
    },
    {
      "id": "static-gates",
      "type": "check",
      "description": "Run coupling_scanner.py, component_contract_linter.py and instantiation_churn_scanner.py over the touched paths. Zero BLOCKING findings required.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["route-spawning-through-pool"]
    },
    {
      "id": "tests",
      "type": "action",
      "description": "godot-qa-agent covers the happy path, the boundaries and at least one failure path, plus one test per declared transition. The suite runs headless and the work-item id appears in the test header.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete the test files created in this run.",
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["static-gates"]
    },
    {
      "id": "capture",
      "type": "check",
      "description": "Take a 60 s T1 capture of the worst-case scene and analyze it with frame_budget_analyzer.py: no category over budget, zero stutters, 0 instantiations and 0 frees per frame in steady state.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["tests"]
    },
    {
      "id": "self-review",
      "type": "check",
      "description": "SELF-REVIEW: run the agent's checklist, audit the diff against the manifest (deviations must be empty), and produce the handoff report with every criterion's result.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["capture"]
    },
    {
      "id": "adversarial-audit",
      "type": "check",
      "description": "HANDOFF: godot-code-auditor re-runs every applicable tool and the spec's own verification commands independently, attempts to refute each claim, checks boundary ownership, and issues PASS or FAIL cc'd to the tech lead.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["self-review"]
    }
  ],
  "escalation": {
    "contact": "godot-tech-lead",
    "trigger": "The approved design does not fit the requirement, a spec ambiguity, 3 self-review cycles exhausted, a gated file needed, or a budget the feature cannot meet. Gates and irreversible actions escalate to human-reviewer."
  }
}
```
