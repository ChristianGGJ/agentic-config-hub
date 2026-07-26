---
name: "code-review"
version: "1.0.0"
description: "Read-only adversarial audit of a delivered work item: run every applicable tool independently, refute each claim in the handoff report, check boundaries, and issue PASS or FAIL."
type: "workflow"
---

# Code Review (Adversarial Audit)

The gate every other workflow ends in. It writes nothing: its output is a verdict.

## Purpose

Turn "the pod says it is done" into evidence:

1. **Independent re-execution.** Every claim in the handoff report is re-checked by running the tool again,
   not by reading the report.
2. **Refutation, not review.** For each claim the auditor tries to make it false. PASS means the attempt
   failed.
3. **Boundary enforcement.** A file outside the producer's allowed paths is a BLOCKING finding regardless of
   code quality - separation of duties is what makes the audit meaningful.
4. **Cycle accounting.** A malformed handoff is rejected on sight and consumes **no** audit cycle, so a
   producer cannot exhaust an item's budget with three bad submissions.

## Actors

- **godot-code-auditor** (primary, read-only - no `Write` tool at all).
- The **producing pod agent**: receives the findings and remediates them; the auditor never remediates.
- **godot-tech-lead**: receives the verdict (cc) and is the only writer of the ledger.
- **human-reviewer**: receives escalations - third FAIL, player-data risk, or an irreversible action taken
  without a recorded order.

## Gate map

```mermaid
graph TD
    intake["1. Intake: spec + report + diff"] --> contract{"2. Report complete?"}
    contract -- no --> reject["2a. Reject on sight (no cycle consumed)"]
    contract -- yes --> plan["3. Audit manifest: tools by change type"]
    plan --> run["4. Run every tool independently"]
    run --> reverify["5. Re-run the spec's verification commands"]
    reverify --> refute["6. Attempt refutation of each claim"]
    refute --> boundary["7. Boundary + gated-file check"]
    boundary --> irrev{"8. Irreversible action without an order?"}
    irrev -- yes --> escalate["8a. FAIL + escalate to human-reviewer"]
    irrev -- no --> verdict["9. Issue PASS / FAIL verdict"]
```

## Rollback Plan

Nothing to roll back: this workflow writes no file and runs no repository-mutating command. Its only
artifacts are the verdict message and the audit-cycle count reported to the tech lead.

If a verdict is later found to be wrong, the remedy is a **re-audit** with the missing check added to the
audit manifest - not an edit to the previous verdict.

## Escalation

- **Escalation contact:** `human-reviewer`.
- **Escalation trigger:** third FAIL on one artifact (`max_iterations`), any finding implying player-data
  loss, an irreversible action already taken with no recorded human order, or two malformed handoffs from
  the same role.

## Exit conditions

`max_iterations` 3 audit cycles per artifact, then the human decides; `no_progress` two audits with an
identical finding set (remediation is not converging); `oscillation` a finding that appears, disappears and
reappears across audits, or an artifact bounced between two roles twice; `budget` 35 tool calls / 20 minutes
per audit, exceeding it yields a partial verdict that names the checks that did not run;
`success_predicate` every applicable tool ran clean, every DoD row reported, every acceptance criterion
independently re-verified, no refutation succeeded; `escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "code-review",
  "version": "1.0.0",
  "steps": [
    {
      "id": "intake",
      "type": "action",
      "description": "DISCOVERY (read-only): read the work item's spec, the producer's handoff report, the diff, and the context packs the change type touches. Establish exactly what was claimed.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "contract-check",
      "type": "check",
      "description": "Check the handoff report against the output contract. A report missing a required field is REJECTED ON SIGHT and consumes no audit cycle; it returns to the producer via the tech lead. Two malformed handoffs from the same role escalate.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["intake"]
    },
    {
      "id": "audit-manifest",
      "type": "action",
      "description": "MANIFEST: select the tools by change type (coupling, component, interop, churn, thread, shader, viewport, import, save schema, atomic save, tool safety, GUT, LFS, export), the DoD rows that apply, and the claims that will be refuted.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["contract-check"]
    },
    {
      "id": "run-tools",
      "type": "check",
      "description": "Run every selected deterministic tool over the paths the diff actually touched, with --json for the record. Zero BLOCKING is required; every ADVISORY is listed in the verdict.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["audit-manifest"]
    },
    {
      "id": "reverify-acceptance",
      "type": "check",
      "description": "Re-run the spec's own verification commands independently. A report that says 'tests green' is a claim until this step runs them; a capture is trusted only after its header (build, tier, scene, seed) is checked.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["run-tools"]
    },
    {
      "id": "refutation",
      "type": "check",
      "description": "Attempt to refute each claim: was the capture from an exported build on the stated tier with one change? Does the fixture actually load? Is each suppression reason real, or a way past a rule? Record which claims survived.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["reverify-acceptance"]
    },
    {
      "id": "boundary-check",
      "type": "check",
      "description": "Map every file in the diff to its owning pod. A file outside the producer's allowed paths is BLOCKING. A gated file (project.godot, export_presets.cfg, workflows with secrets, .gitattributes implying a rewrite) touched without a recorded order is BLOCKING plus an escalation. A file absent from the manifest is scope creep.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["refutation"]
    },
    {
      "id": "irreversibility-check",
      "type": "check",
      "description": "Look for an irreversible action in the diff - a migration run against real saves, a history rewrite, a published artifact, an overwritten authored scene, an edit-time mutation without UndoRedo. Any of these without a recorded human order is an automatic FAIL and an immediate escalation.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["boundary-check"]
    },
    {
      "id": "issue-verdict",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: confirm every applicable tool ran, then issue the verdict (PASS or FAIL) with findings ranked BLOCKING first, each citing a rule id, a DoD row or an acceptance criterion, plus the audit-cycle accounting. Sent to the producer, cc the tech lead. No file is written.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["irreversibility-check"]
    }
  ],
  "escalation": {
    "contact": "human-reviewer",
    "trigger": "Third FAIL on one artifact, any finding implying player-data loss, an irreversible action already taken with no recorded human order, or two malformed handoffs from the same role."
  }
}
```
