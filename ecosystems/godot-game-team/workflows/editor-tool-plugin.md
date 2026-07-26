---
name: "editor-tool-plugin"
version: "1.0.0"
description: "Build an editor tool or plugin safely: guards, undo support, clean teardown, exercised on a copied scene, and a reviewed scene diff before it ever touches authored content."
type: "workflow"
---

# Editor Tool / Plugin

The flow whose asymmetry drives every step: editor code operates on the developer's **unsaved work**. A
runtime bug costs a session; an editor bug deletes authored content or leaves a change nobody can undo.

## Purpose

Ship tools that cannot damage the project:

1. Runtime behavior is guarded by `Engine.is_editor_hint()`, so gameplay never runs while authoring.
2. Every edit-time mutation goes through `EditorUndoRedoManager`, **one action per user gesture**.
3. Everything registered in `_enter_tree()` is removed in `_exit_tree()`, so the editor session stays clean.
4. The tool is exercised on a **copy** first, and the scene diff is reviewed for content it added silently.
5. No disk write happens at edit time.

## Actors

- **godot-tooling-agent** (primary): the plugin, the `@tool` scripts, the gizmos and inspectors.
- **godot-architecture-agent** (consulted): confirms the tool respects injection and component contracts.
- **godot-code-auditor**: adversarial gate; an unundoable mutation is a BLOCKING finding.
- **human-reviewer**: HUMAN GATE on the manifest, and a per-action order before the tool is used on
  authored content.

## Gate map

```mermaid
graph TD
    discovery["1. Discovery: audit existing tooling"] --> design["2. Design the tool + registrations"]
    design --> manifest["3. Manifest incl. the scene COPY to use"]
    manifest --> gate{"4. HUMAN GATE"}
    gate -- rejected --> design
    gate -- approved --> implement["5. Implement guards + undo"]
    implement --> lint["6. Tool safety lint"]
    lint --> copyscene["7. Exercise on a copied scene"]
    copyscene --> diff["8. Review the scene diff"]
    diff --> cycle["9. Enable/disable twice"]
    cycle --> gate2{"10. GATE: use on authored content"}
    gate2 --> audit["11. Adversarial audit"]
```

## Rollback Plan

- **If the plugin misbehaves:** disable it, delete the `addons/<plugin>/` folder created in this run, and
  restore the copied test scene. Nothing authored was touched, because the tool was only ever run on a copy.
- **If a tool did change authored content:** restore the affected scene from git immediately and escalate -
  that is a Red Line event, not a bug to iterate on.
- **If the plugin leaked editor state:** restart the editor after removing the registrations; the
  `_exit_tree()` fix is the real repair.

## Escalation

- **Escalation contact:** `godot-tech-lead`; `human-reviewer` for edit-time writes and any content damage.
- **Escalation trigger:** the tool would need to write files at edit time, authored content changed
  unexpectedly, a `VERIFY` editor fact is unconfirmed, the tool would add an autoload, or 3 cycles
  exhausted.

## Exit conditions

`max_iterations` 3 implement-and-verify cycles; `no_progress` 2 cycles with the same linter findings;
`oscillation` the same gizmo or undo change applied and reverted twice; `budget` 30 tool calls / 20 minutes
per item; `success_predicate` tool linter zero BLOCKING, undo verified, enable/disable twice with no
leftovers, copy-scene diff clean; `escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "editor-tool-plugin",
  "version": "1.0.0",
  "steps": [
    {
      "id": "discovery",
      "type": "action",
      "description": "DISCOVERY (read-only): read the spec and the tooling pack; audit any existing plugin with tool_script_safety_linter.py before adding to it. Note which VERIFY editor facts the tool would depend on. No writes.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "design-tool",
      "type": "action",
      "description": "Design the tool: what it previews or edits, every registration it will make in _enter_tree() with its matching removal, the undo action names, and the cheaper alternative (export hints) that might remove the need for a plugin.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["discovery"]
    },
    {
      "id": "manifest",
      "type": "action",
      "description": "MANIFEST: plugin.cfg, the @tool scripts, each add_*/remove_* pair, the *_toolcheck.tscn COPY the tool will be exercised on, the risks, and the rollback plan.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["design-tool"]
    },
    {
      "id": "human-approval",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. The human approves the manifest, including which scene copy will be used. A tool that mutates edited scenes needs this approval before any implementation.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["manifest"]
    },
    {
      "id": "implement-tool",
      "type": "action",
      "description": "IMPLEMENTATION: @tool first line; every runtime behavior guarded by Engine.is_editor_hint(); drawing in _draw or the viewport overlay with transforms recomputed per draw; configuration warnings for every required export; no disk write, no queue_free, no unbounded loop, no _process.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete the addons/<plugin>/ folder and the tools/ scripts created in this run; disable the plugin in the editor.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval"]
    },
    {
      "id": "implement-undo",
      "type": "action",
      "description": "Route every edit-time mutation through EditorUndoRedoManager: create_action, add_do_*, add_undo_* with the previous value captured BEFORE mutating, commit_action - one action per user gesture, committed on release rather than per motion event.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Revert the plugin script to the pre-undo revision listed in the manifest.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["implement-tool"]
    },
    {
      "id": "tool-safety-lint",
      "type": "check",
      "description": "Run tool_script_safety_linter.py over addons/ and tools/: guards present, no edit-time disk write, mutations undoable, registrations paired, plugin.cfg complete, no EditorInterface outside @tool.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["implement-undo"]
    },
    {
      "id": "exercise-on-copy",
      "type": "action",
      "description": "Duplicate a real scene as <name>_toolcheck.tscn and exercise the tool there: use it, undo everything, disable the plugin. NEVER on authored content at this stage.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete the *_toolcheck.tscn copy; authored scenes were not touched.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["tool-safety-lint"]
    },
    {
      "id": "review-scene-diff",
      "type": "check",
      "description": "Review the git diff of the copied scene: unexpected nodes mean the tool added content silently (an owner-set node is saved into the scene file). Confirm Ctrl+Z restored the exact previous values.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["exercise-on-copy"]
    },
    {
      "id": "enable-disable-cycle",
      "type": "check",
      "description": "Enable and disable the plugin twice in one editor session: no leftover dock, no duplicated custom type, no stale registration. The second cycle finds what the first hides.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["review-scene-diff"]
    },
    {
      "id": "authored-content-gate",
      "type": "gate",
      "description": "GATE: before the tool is used on real authored content for the first time, human-reviewer gives an explicit per-action order. Until then the tool is only run on copies.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["enable-disable-cycle"]
    },
    {
      "id": "adversarial-audit",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: godot-code-auditor re-runs the linter, checks every registration pair, verifies the undo branch restores exactly, and confirms the tool was exercised on a copy with a reviewed diff. Issues PASS or FAIL.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["authored-content-gate"]
    }
  ],
  "escalation": {
    "contact": "human-reviewer",
    "trigger": "The tool would write files at edit time, authored content changed unexpectedly, a VERIFY editor fact is unconfirmed, the tool would add an autoload, or 3 cycles exhausted."
  }
}
```
