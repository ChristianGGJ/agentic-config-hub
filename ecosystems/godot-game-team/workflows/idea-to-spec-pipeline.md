---
name: "idea-to-spec-pipeline"
version: "1.0.0"
description: "Turn a user's game idea into a validated PLAN.md and one executable spec per work item, gated before anything is assigned."
type: "workflow"
---

# Idea -> Spec Pipeline

The entry point of the ecosystem. Everything else starts here: a sentence from the human becomes a
validated plan, and each plan item becomes a contract a pod agent can execute without asking a second
question.

## Purpose

Prevent the two failures that make every later wave expensive:

1. **Invented requirements** - the brief did not say how many enemies per room, so the plan must ask or
   record an assumption, never quietly decide.
2. **Forgotten domains** - no brief mentions save migration, input remapping, accessibility or the build
   pipeline; something must check for them before the plan is approved.

The human gate sits **before** specs are authored and assigned. No implementation exists at that point,
so a rejected plan costs a conversation instead of a rewrite.

## Actors

- **godot-tech-lead** (primary): runs the elicitation loop, decomposes the plan, authors the specs, opens
  the ledger rows.
- **human-reviewer** (gatekeeper): answers the question batches, approves the plan, resolves conflicts.
- **godot-architecture-agent** (consulted, read-only): confirms that a proposed item respects the wiring,
  state and component rules before it is approved.
- **godot-code-auditor** (final check): verifies the spec set independently - shape, traceability, and
  boundary ownership.

## Gate map

```mermaid
graph TD
    coverage["1. Coverage check (read-only)"] --> elicit["2. Elicitation loop (max 3 batches)"]
    elicit --> decompose["3. Decompose into a task DAG"]
    decompose --> validate_plan["4. Validate plan (DAG + coverage)"]
    validate_plan --> gate{"5. HUMAN GATE: approve the plan"}
    gate -- rejected --> decompose
    gate -- approved --> specs["6. Author specs"]
    specs --> validate_specs["7. Validate specs + traceability"]
    validate_specs --> assign["8. Assign and open ledger rows"]
    assign --> audit["9. Independent spec audit"]
```

## Rollback Plan

- **If plan authoring fails:** delete `PLAN.md`; nothing else was written.
- **If spec authoring fails:** delete the spec files created in this run (they are listed in the manifest)
  and close their ledger rows as `dropped`; ids are never reused.
- **If the plan is rejected at the gate:** keep the draft, return to decomposition. No spec exists yet, so
  there is nothing to unwind.

## Escalation

- **Escalation contact:** `human-reviewer`
- **Escalation trigger:** the idea is still not ready after 3 question batches (`max_iterations`), a
  requirements conflict the tech lead cannot resolve, a work item that needs an irreversible action, or a
  coverage ERROR the human declines to resolve either way.

## Exit conditions

`max_iterations` 3 question batches (5 questions each) and 3 audit cycles per spec; `no_progress` a batch
that changes nothing in the plan's shape; `oscillation` the same scope decision reversed twice; `budget`
60 tool calls / 30 minutes for the planning engagement; `success_predicate` plan validator PASS, coverage
zero ERROR, every spec validator PASS, traceability PASS; `escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "idea-to-spec-pipeline",
  "version": "1.0.0",
  "steps": [
    {
      "id": "coverage-check",
      "type": "action",
      "description": "DISCOVERY (read-only): read the idea brief and every context pack, then run scope_coverage_checker.py over the brief to find omitted concern domains and implied prerequisites. No file is written.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "elicitation-loop",
      "type": "action",
      "description": "Ask the human at most 5 questions per batch, highest plan-impact first, for at most 3 batches. Stop at saturation. Every unanswered gap becomes a recorded assumption or a declared exclusion - never an invention.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["coverage-check"]
    },
    {
      "id": "decompose",
      "type": "action",
      "description": "MANIFEST: define milestones with testable exit criteria and decompose them into work items (GDT-<AREA>-<NNN>, one owner, 1-3 ideal days, machine-checkable acceptance) sequenced as an acyclic DAG.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["elicitation-loop"]
    },
    {
      "id": "architecture-review",
      "type": "check",
      "description": "godot-architecture-agent reviews the proposed items read-only: does each respect the wiring, state and component rules, and is any item really two items with different owners?",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["decompose"]
    },
    {
      "id": "validate-plan",
      "type": "check",
      "description": "Run plan_dag_validator.py (ids, owners, cycles, estimates, milestone coverage, critical path) and scope_coverage_checker.py over PLAN.md. Both must be clean before the gate.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["architecture-review"]
    },
    {
      "id": "human-approval",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. Present the plan, the critical path, the assumptions and the declared exclusions. The human approves, edits or rejects. No spec is authored or assigned without approval.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["validate-plan"]
    },
    {
      "id": "write-plan",
      "type": "action",
      "description": "Write the approved PLAN.md, including its machine-readable JSON block and the assumption and exclusion sections.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete PLAN.md; no other file was written in this step.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval"]
    },
    {
      "id": "author-specs",
      "type": "action",
      "description": "Author one spec per approved plan item at specs/GDT-<AREA>-<NNN>.md: nine sections, Scope-Out first, machine-checkable acceptance criteria including the DoD rows for the change type, exhaustive affected paths, fenced verification commands, and all six exit conditions.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete the spec files created in this run (listed in the manifest) and mark their ledger rows dropped; ids are never reused.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["write-plan"]
    },
    {
      "id": "validate-specs",
      "type": "check",
      "description": "Run spec_validator.py over specs/ with --project-root, then spec_traceability_matrix.py against PLAN.md. Every plan item must have exactly one spec and every spec a real plan item.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["author-specs"]
    },
    {
      "id": "assign-and-open-ledger",
      "type": "action",
      "description": "Assign each spec to its owning pod agent and open its Shared Iteration Ledger row (state approved, cycles 0/3). The tech lead is the only writer of the ledger.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Revert the ledger rows added in this run inside MANIFEST.md.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["validate-specs"]
    },
    {
      "id": "independent-spec-audit",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: godot-code-auditor re-runs the spec validator and the traceability matrix independently, checks that each spec's affected paths stay inside its owner's boundaries, and issues a PASS/FAIL verdict cc'd to the tech lead.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["assign-and-open-ledger"]
    }
  ],
  "escalation": {
    "contact": "human-reviewer",
    "trigger": "Idea not ready after 3 question batches, an unresolved requirements conflict, a work item requiring an irreversible action, or a coverage ERROR the human declines to resolve."
  }
}
```
