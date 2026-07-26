---
name: "release-build-pipeline"
version: "1.0.0"
description: "Take a verified build to a published release: full pre-release checklist, artifact launched on a clean machine, then a human-executed tag and publish in a manually triggered workflow."
type: "workflow"
---

# Release / Build Pipeline

The last flow, and the only one whose final action cannot be undone: once a build is downloadable, it exists
on players' disks whatever happens next.

## Purpose

Make the irreversible step boring:

1. **Every pre-release check green first** - tests, static gates, budgets on the target tier, save migration
   proven against fixtures, export configuration validated.
2. **The artifact is launched by a human** on a clean machine. "It exported" is not "it runs".
3. **Publishing happens in a separate, manually triggered workflow** with least privilege - never on push.
4. **The tag and the publish are executed by the human**, after an explicit per-action order. No agent holds
   that authority.

## Actors

- **godot-devops-agent** (primary): runs the checklist, prepares the version and the artifact, writes the
  release procedure.
- **godot-qa-agent**: confirms the suite is green and can fail the job.
- **godot-performance-agent**: provides the T1 captures the checklist requires.
- **godot-persistence-agent**: confirms the migration chain is proven against every supported fixture.
- **godot-code-auditor**: adversarial gate on the release readiness evidence.
- **human-reviewer** (gatekeeper): gives the per-action order and **executes** the tag and the publish.

## Gate map

```mermaid
graph TD
    checklist["1. Pre-release checklist (read-only)"] --> build["2. Build + export (CI)"]
    build --> verify["3. Verify artifact non-empty"]
    verify --> launch["4. Human launches it on a clean machine"]
    launch --> version["5. Version bump + artifact naming"]
    version --> audit["6. Adversarial audit of the evidence"]
    audit --> gate{"7. HUMAN GATE (per-action order)"}
    gate -- rejected --> checklist
    gate -- approved --> publish["8. HUMAN runs the release workflow"]
    publish --> confirm["9. Verify the published build"]
```

## Rollback Plan

- **Before publishing:** delete the artifact and revert the version bump. No consequence.
- **Published but not downloaded:** unpublish and treat it as never released - possible only for a very short
  window.
- **Published and downloaded: there is no rollback.** The only remedy is a new release. If the build shipped a
  save migration, players who ran it have files the previous build cannot read, so a "rollback" release would
  also need a forward fix.
- **Secret leaked in a published build:** rotate the secret; the leaked one is compromised permanently.

## Escalation

- **Escalation contact:** `human-reviewer`.
- **Escalation trigger:** any pre-release check red, an artifact that does not launch, a save migration not
  proven against fixtures, a secret found in the repository or the build, or a request to publish on push.

## Exit conditions

`max_iterations` 3 build-and-verify cycles before the gate; `no_progress` 2 cycles with the same failing
check; `oscillation` the same pipeline change applied and reverted twice; `budget` 30 tool calls / 30 minutes
for the preparation (the publish itself is human-executed); `success_predicate` every checklist row green, the
artifact launched on a clean machine, and the auditor PASS on the evidence; `escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "release-build-pipeline",
  "version": "1.0.0",
  "steps": [
    {
      "id": "pre-release-checklist",
      "type": "check",
      "description": "DISCOVERY (read-only): confirm every row of the definition-of-done release checklist - both test layers green, static gates green, T1 budgets captured with zero stutters, save migration proven against every supported fixture, export_preset_validator.py clean with --workflow. No writes.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": []
    },
    {
      "id": "manifest",
      "type": "action",
      "description": "MANIFEST: the version bump, the artifact name (<game>-<version>-windows-<sha>.zip), the release workflow inputs, the secrets required by name, and the rollback reality - once downloaded, a build cannot be recalled.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["pre-release-checklist"]
    },
    {
      "id": "version-bump",
      "type": "action",
      "description": "Bump the version in its single source of truth so the build reads it and displays it in-game; a bug report must be able to name the exact build. Classified REVERSIBLE: one file, git checkout, nothing published.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": "git checkout the version file; no artifact has been published at this point.",
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["manifest"]
    },
    {
      "id": "build-and-export",
      "type": "action",
      "description": "Run the build pipeline: checkout with lfs: true, import, static gates, dotnet test, GUT headless, then godot --headless --export-release for the Windows preset into build/. Classified REVERSIBLE: the output lives in a git-ignored directory and is deleted to undo.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": "Delete the artifact directory; the repository is unchanged apart from the version bump.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["version-bump"]
    },
    {
      "id": "verify-artifact",
      "type": "check",
      "description": "Verify the artifact exists and is non-empty, and that its assets are real files rather than LFS pointer text. A zero-byte or pointer-art artifact is a silent failure this step exists to catch.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["build-and-export"]
    },
    {
      "id": "human-launch-check",
      "type": "check",
      "description": "A human downloads the artifact and launches it on a CLEAN machine: it reaches the main menu, the art is real, and the version displayed matches the bump. 'It exported' is not 'it runs'.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["verify-artifact"]
    },
    {
      "id": "evidence-audit",
      "type": "check",
      "description": "godot-code-auditor audits the release evidence independently: captures from exported builds on the stated tier, fixture tests green, export validator clean, no secret in the repository or the build, and the checklist rows actually demonstrated rather than asserted.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-launch-check"]
    },
    {
      "id": "release-gate",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. human-reviewer reviews the evidence and gives an explicit per-action order to publish. Publishing is irreversible; no agent holds this authority.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["evidence-audit"]
    },
    {
      "id": "publish",
      "type": "action",
      "description": "A HUMAN triggers the separate, manually dispatched release workflow, which tags the commit and publishes the artifact. Least privilege: this workflow is workflow_dispatch only and never runs on push.",
      "irreversible": true,
      "requires_approval": true,
      "rollback": "None once downloaded. A published build can only be superseded by a new release; if it shipped a save migration, the successor must also carry a forward fix.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["release-gate"]
    },
    {
      "id": "post-release-verification",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: download the PUBLISHED artifact on a clean machine, confirm it launches and reports the tagged version, and record the release in the handoff report with every checklist result.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["publish"]
    }
  ],
  "escalation": {
    "contact": "human-reviewer",
    "trigger": "Any pre-release check red, an artifact that does not launch, a save migration not proven against fixtures, a secret found in the repository or the build, or a request to publish on push."
  }
}
```
