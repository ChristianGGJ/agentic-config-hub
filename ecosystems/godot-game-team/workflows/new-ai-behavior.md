---
name: "new-ai-behavior"
version: "1.0.0"
description: "Build enemy or NPC AI from a validated behavior tree or FSM: priority design, dumb leaves, throttled decisions, tests per branch, and an adversarial audit."
type: "workflow"
---

# New AI Behavior

AI has its own flow because it fails differently from other gameplay: it looks fine in a test scene and
falls apart with twenty instances on screen, or it flips between two decisions every tick and nobody can
say why.

## Purpose

Make AI **inspectable and affordable**:

1. The priority order is the document - a designer can read the tree aloud.
2. Leaves stay dumb: a condition answers a question, an action does one thing. A leaf with its own
   `if/elif` chain is an unvalidated FSM hiding inside the tree.
3. Decisions are throttled and staggered, so forty enemies do not all think on the same frame.
4. Every branch has a test, because a branch nobody drives is a branch that breaks silently.

## Actors

- **godot-architecture-agent**: chooses FSM vs behavior tree, designs the priority structure, authors and
  validates the spec.
- **godot-gameplay-agent** (primary): implements the leaves, the blackboard wiring and the tick throttle.
- **godot-qa-agent**: one test per leaf and per priority path.
- **godot-performance-agent** (consulted): captures the worst-case instance count.
- **godot-code-auditor**: adversarial gate.
- **human-reviewer**: HUMAN GATE on the manifest.

## Gate map

```mermaid
graph TD
    discovery["1. Discovery (read-only)"] --> priorities["2. Write the priority list in words"]
    priorities --> spec["3. Author BT/FSM spec"]
    spec --> validate["4. Validate spec (B1-B11 / F1-F11)"]
    validate --> manifest["5. Change manifest"]
    manifest --> gate{"6. HUMAN GATE"}
    gate -- rejected --> priorities
    gate -- approved --> leaves["7. Implement leaves + blackboard"]
    leaves --> throttle["8. Throttle and stagger decisions"]
    throttle --> tests["9. Tests per leaf and per path"]
    tests --> capture["10. Capture at worst-case instance count"]
    capture --> audit["11. Adversarial audit"]
```

## Rollback Plan

- **If implementation fails:** delete the leaf scripts and the blackboard setup created in this run;
  `git checkout` the enemy scenes named in the manifest.
- **If the capture shows the AI is too expensive:** revert the tick rate change and escalate; do not "fix"
  it by cutting a branch the design needs.
- **If the tree misbehaves in play:** the spec is the source of truth - the fix returns to the architect,
  not to an improvised leaf.

## Escalation

- **Escalation contact:** `godot-tech-lead`; `godot-architecture-agent` for design changes;
  `human-reviewer` for gates.
- **Escalation trigger:** the validated structure cannot express the desired behavior, the AI oscillates
  between branches in play, the decision cost cannot meet the physics budget, or 3 cycles exhausted.

## Exit conditions

`max_iterations` 3 implement-and-verify cycles; `no_progress` 2 cycles with the same validator or test
failures; `oscillation` the same leaf logic reversed twice, or the AI itself oscillating between two
branches (a design finding, escalated); `budget` 40 tool calls / 15 minutes per item; `success_predicate`
spec validator PASS, tests green per branch, capture inside the physics budget at worst-case count;
`escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "new-ai-behavior",
  "version": "1.0.0",
  "steps": [
    {
      "id": "discovery",
      "type": "action",
      "description": "DISCOVERY (read-only): read the spec, the existing enemy scenes, and the packs (engine facts, budgets, bus contract). Note the worst-case instance count the AI must survive. No writes.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "priority-list",
      "type": "action",
      "description": "Write the behavior as a priority list in plain words, highest first ('flee when hurt, else chase when visible, else patrol'). If it cannot be read aloud in one sentence per branch, it is too clever.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["discovery"]
    },
    {
      "id": "author-spec",
      "type": "action",
      "description": "godot-architecture-agent translates the list into specs/bt/<actor>.json (selector for priorities, sequence for guarded actions) or an FSM spec when the actor is really mode-based, and declares the blackboard keys.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["priority-list"]
    },
    {
      "id": "validate-spec",
      "type": "check",
      "description": "Run fsm_spec_validator.py: composites have children, leaves have none, decorators wrap exactly one, no shared child or cycle, depth within --max-depth, and the last selector child is an unguarded fallback.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["author-spec"]
    },
    {
      "id": "manifest",
      "type": "action",
      "description": "MANIFEST: the leaf scripts, the blackboard setup, the tick rate and stagger policy, the enemy scenes to modify, the risks, and the rollback plan.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["validate-spec"]
    },
    {
      "id": "human-approval",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. The human approves, edits or rejects the manifest, including the decision tick rate, before any implementation.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["manifest"]
    },
    {
      "id": "implement-leaves",
      "type": "action",
      "description": "IMPLEMENTATION: one script per leaf. Conditions are pure queries with no side effects; actions do one thing and may report RUNNING with a timeout. Leaves read and write only declared blackboard keys and never walk the scene tree.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete the leaf scripts and the blackboard setup created in this run; git checkout the enemy scenes listed in the manifest.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval"]
    },
    {
      "id": "throttle-decisions",
      "type": "action",
      "description": "Tick the tree at the approved rate (5-10 Hz typical), staggered by instance index so instances do not all think on the same frame. Movement stays per physics frame; only the decision is throttled.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Revert the tick and stagger changes named in the manifest.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["implement-leaves"]
    },
    {
      "id": "static-gates",
      "type": "check",
      "description": "Run coupling_scanner.py and instantiation_churn_scanner.py over the AI paths: no tree walking from a leaf, no per-frame group query, no allocation in the tick.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["throttle-decisions"]
    },
    {
      "id": "tests",
      "type": "action",
      "description": "godot-qa-agent adds one test per leaf (condition true/false, action success/failure/timeout) and one per priority path, all deterministic with an injected seeded RNG.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete the test files created in this run.",
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["static-gates"]
    },
    {
      "id": "capture-worst-case",
      "type": "check",
      "description": "Capture 60 s at the worst-case instance count on T1 and analyze it: physics and script p99 inside budget, zero stutters, and no visible one-frame thinking spike from unstaggered ticks.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["tests"]
    },
    {
      "id": "adversarial-audit",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: godot-code-auditor re-runs the validator, the static tools and the tests independently, looks specifically for decision logic hidden inside leaves, and issues PASS or FAIL.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["capture-worst-case"]
    }
  ],
  "escalation": {
    "contact": "godot-tech-lead",
    "trigger": "The validated structure cannot express the behavior, the AI oscillates between branches in play, the decision cost cannot meet the physics budget, or 3 cycles exhausted. Design changes go to godot-architecture-agent; gates to human-reviewer."
  }
}
```
