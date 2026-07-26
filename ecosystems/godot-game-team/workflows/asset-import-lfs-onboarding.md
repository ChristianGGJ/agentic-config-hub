---
name: "asset-import-lfs-onboarding"
version: "1.0.0"
description: "Onboard a batch of binary assets: LFS patterns and ignores first, import settings audited, and - only if history must be rewritten - a gated, frozen, backed-up git lfs migrate executed by a human."
type: "workflow"
---

# Asset Import / LFS Onboarding

Two very different jobs in one flow, separated by a hard line: **configuring LFS for future files** is
routine, and **rewriting history for files already committed** is irreversible.

## Purpose

1. Get `.gitattributes` and `.gitignore` right **before** the first art drop, because they only affect files
   added after they exist.
2. Keep `.tscn` / `.tres` out of LFS so scenes stay diffable, reviewable and mergeable.
3. Audit `.import` settings so pixel art stays crisp and VRAM stays inside budget.
4. When binaries are already in history, treat `git lfs migrate` as what it is: a history rewrite that
   changes every commit hash, requires a freeze, a backup clone, and a re-clone by every collaborator - and
   that a **human** executes, never an agent.

## Actors

- **godot-devops-agent** (primary): patterns, ignores, the audit, and the written migrate procedure.
- **godot-graphics-agent**: owns the `.import` settings and the atlas plan for the incoming assets.
- **godot-code-auditor**: adversarial gate; verifies LFS actually took the files rather than trusting the
  patterns.
- **human-reviewer** (gatekeeper): the only authority for a history rewrite, and the one who runs it.

## Gate map

```mermaid
graph TD
    audit["1. Audit hygiene (read-only)"] --> split{"2. Fixable now or needs rewrite?"}
    split -- fixable --> patterns["3. Patterns + ignores"]
    patterns --> importaudit["4. Import settings audit"]
    importaudit --> verify["5. Verify LFS took the files"]
    verify --> done["6. Adversarial audit"]
    split -- rewrite --> procedure["3a. Write the migrate procedure"]
    procedure --> gate{"4a. HUMAN GATE (per-action order)"}
    gate -- approved --> freeze["5a. Freeze + backup clone"]
    freeze --> migrate["6a. HUMAN runs git lfs migrate"]
    migrate --> reclone["7a. Everyone re-clones + CI green"]
    reclone --> done
```

## Rollback Plan

- **Patterns and ignores:** `git checkout .gitattributes .gitignore`. Nothing else changed.
- **Import settings:** restore the `.import` files from git and re-import.
- **History rewrite:** the **only** rollback is the backup clone taken before the migration, force-pushed
  back. Anything committed to the rewritten history in the meantime is lost, which is exactly why the freeze
  exists. If the backup clone was not taken, there is no rollback at all - so the gate refuses to open
  without it.

## Escalation

- **Escalation contact:** `human-reviewer`.
- **Escalation trigger:** binaries are already in history (any migrate), a credential-like file is found in
  the repository, LFS quota or bandwidth is exhausted, or a fresh clone still yields pointer text after the
  configuration is correct.

## Exit conditions

`max_iterations` 3 configure-and-verify cycles; `no_progress` 2 cycles with the same auditor findings;
`oscillation` the same pattern added and removed twice; `budget` 30 tool calls / 20 minutes for the
configuration path (the migrate itself is human-executed and untimed here); `success_predicate` auditor zero
BLOCKING, `git lfs ls-files` covers every binary type while text formats are absent from it, and a fresh
clone plus `git lfs pull` yields real files; `escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "asset-import-lfs-onboarding",
  "version": "1.0.0",
  "steps": [
    {
      "id": "audit-hygiene",
      "type": "action",
      "description": "DISCOVERY (read-only): run lfs_attributes_auditor.py at the repository root. Split the findings into fixable-now (text in LFS, missing ignores, dead patterns, credential files) and needs-history-rewrite (binaries already committed). No writes.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "manifest",
      "type": "action",
      "description": "MANIFEST: the .gitattributes and .gitignore changes, the .import settings to audit, and - separately - the migrate procedure if history must be rewritten, including the freeze window, the backup clone, and the re-clone instruction for every collaborator.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["audit-hygiene"]
    },
    {
      "id": "human-approval",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. The human approves the configuration changes. A history rewrite requires an explicit per-action order here, and the gate does not open without a confirmed backup clone.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["manifest"]
    },
    {
      "id": "apply-patterns",
      "type": "action",
      "description": "IMPLEMENTATION: write .gitattributes (binaries in LFS, text formats explicitly excluded) and .gitignore (the six generated directories, plus credential patterns). These affect only files added afterwards.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "git checkout .gitattributes and .gitignore; nothing else was changed by this step.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval"]
    },
    {
      "id": "import-settings",
      "type": "action",
      "description": "godot-graphics-agent sets the .import settings for the incoming assets to the project profile (lossless, no mipmaps, nearest filtering, detect_3d off for pixel art) and commits them - they are part of the asset contract.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Restore the .import files from git and re-import the affected assets.",
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["apply-patterns"]
    },
    {
      "id": "history-rewrite",
      "type": "action",
      "description": "ONLY when the manifest included it and the gate approved it: a HUMAN runs git lfs migrate import for the approved patterns, after the freeze and with the backup clone in hand. No agent executes this step.",
      "irreversible": true,
      "requires_approval": true,
      "rollback": "Restore the backup clone taken before the migration and force-push it. Anything committed to the rewritten history in the meantime is lost - which is why the freeze is mandatory. Without a backup clone there is no rollback.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["import-settings"]
    },
    {
      "id": "verify-payloads",
      "type": "check",
      "description": "Verify LFS actually took the files rather than trusting the patterns: git lfs ls-files lists the binaries, text formats are absent from it, and a fresh clone plus git lfs pull yields real files (a pointer file reports as ASCII text).",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["history-rewrite"]
    },
    {
      "id": "reaudit",
      "type": "check",
      "description": "Re-run lfs_attributes_auditor.py and import_settings_auditor.py: zero BLOCKING, no credential file, no oversized texture, and no dead LFS pattern left behind.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["verify-payloads"]
    },
    {
      "id": "adversarial-audit",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: godot-code-auditor re-runs both auditors independently, confirms a CI run with lfs: true produces an artifact with real art, and - for a rewrite - confirms the order, the freeze, the backup and the re-clones were recorded. Issues PASS or FAIL.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["reaudit"]
    }
  ],
  "escalation": {
    "contact": "human-reviewer",
    "trigger": "Binaries already in history (any migrate), a credential-like file found in the repository, LFS quota or bandwidth exhausted, or a fresh clone still yielding pointer text after the configuration is correct."
  }
}
```
