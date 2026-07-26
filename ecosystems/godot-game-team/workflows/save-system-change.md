---
name: "save-system-change"
version: "1.0.0"
description: "Change the save format safely: schema bump, pure migration, legacy fixture from the shipped build, failure-path tests, and a hard human gate before any migration touches real player saves."
type: "workflow"
---

# Save System Change

The most dangerous flow in the ecosystem. Every other mistake costs a session; a save mistake costs a
player's progress, and no rollback recovers it.

## Purpose

Make a format change survivable:

1. `schema_version` advances by exactly **one**, with a migration for that step.
2. The migration is a **pure function** - no disk, no SceneTree, no globals - so it can be tested.
3. A **fixture produced by the currently shipped build** proves the migration on a real file, not on an
   assumption.
4. The **six failure paths** (too new, too old, truncated, corrupt, missing field, migration throws) are
   tested, because those are the ones players hit.
5. Migrations are **forward-only**: after one runs, the previous build cannot read the file. That fact is
   stated in the manifest, in those words, before the gate.

## Actors

- **godot-persistence-agent** (primary): schema, migration, writer.
- **godot-qa-agent**: fixture tests and the six failure paths.
- **godot-gameplay-agent** (consulted): confirms what must persist and what is derived.
- **godot-code-auditor**: adversarial gate; a migration run without a recorded order is an automatic FAIL.
- **human-reviewer** (gatekeeper): the **only** authority for a migration against real saves.

## Gate map

```mermaid
graph TD
    discovery["1. Discovery: validate current schema"] --> planfix["2. Plan the fixture (no writes yet)"]
    planfix --> design["3. Design the schema delta + change ops"]
    design --> manifest["4. Manifest incl. irreversibility statement"]
    manifest --> gate{"5. HUMAN GATE (per-action order)"}
    gate -- rejected --> design
    gate -- approved --> fixture["6. Produce fixture from the SHIPPED build"]
    fixture --> migration["7. Implement pure migration"]
    migration --> writer["8. Atomic writer + digest"]
    writer --> validate["9. Schema + writer audits"]
    validate --> fixtures["10. Fixture + failure-path tests"]
    fixtures --> timing["11. Durability + timing budgets"]
    timing --> audit["12. Adversarial audit"]
```

## Rollback Plan

- **Before the gate:** nothing has run; delete the draft schema entry and the migration class.
- **After implementation, before release:** revert the migration class, the schema entry and the writer
  changes with `git checkout`; no player file has been touched yet.
- **After a migration has run against real saves: there is no rollback.** The file has been rewritten in the
  new shape and the previous build cannot read it. The recovery options are (a) ship a forward fix in
  `N+2`, (b) rely on the one-generation `.bak`, or (c) accept a documented data-loss window. This is why the
  gate exists and why the manifest must state it explicitly.

## Escalation

- **Escalation contact:** `human-reviewer` (always, for anything touching real saves); `godot-tech-lead` for
  scope and ambiguity.
- **Escalation trigger:** a migration would touch real player saves, a rollback is impossible, a fixture
  fails to load for an unclear reason, `oldest_supported` would rise (dropping saves that still exist), or
  3 cycles exhausted.

## Exit conditions

`max_iterations` 3 implement-and-verify cycles; `no_progress` 2 cycles with the same validator findings and
no fixture newly loading; `oscillation` the same schema change applied and reverted twice; `budget` 40 tool
calls / 20 minutes per item; `success_predicate` schema validator PASS, writer auditor zero BLOCKING, every
fixture loads, all six failure paths green, write < 100 ms and read < 250 ms on T1;
`escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "save-system-change",
  "version": "1.0.0",
  "steps": [
    {
      "id": "discovery",
      "type": "action",
      "description": "DISCOVERY (read-only): read the save spec, the current schema history, the existing writer and the fixtures. Run save_schema_migration_validator.py to confirm the history is sound BEFORE changing it. No writes.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "plan-fixture",
      "type": "action",
      "description": "DISCOVERY (read-only): plan the fixture that will prove the migration - which build produces it, which mid-run state it must capture, and where it will live (tests/fixtures/saves/v<N>.sav). Nothing is written to the repository before the gate.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["discovery"]
    },
    {
      "id": "design-delta",
      "type": "action",
      "description": "Design the schema delta: bump current_version by exactly 1, declare every field change as an explicit op (add / remove / rename / convert) with a justified default, and confirm no field type changes without a convert step.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["plan-fixture"]
    },
    {
      "id": "manifest",
      "type": "action",
      "description": "MANIFEST: the schema entry, the migration class, the writer changes, the fixture, the tests, and an IRREVERSIBILITY STATEMENT saying whether this change migrates existing player saves and that migrations are forward-only.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["design-delta"]
    },
    {
      "id": "human-approval",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. human-reviewer reads the irreversibility statement and gives an explicit per-action order. No migration is implemented or run without it.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["manifest"]
    },
    {
      "id": "produce-fixture",
      "type": "action",
      "description": "IMPLEMENTATION: produce the save file with the CURRENTLY SHIPPED build, mid-run rather than fresh, and add it as tests/fixtures/saves/v<N>.sav. A hand-written fixture encodes today's assumptions and proves nothing.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete the newly added fixture file. Existing fixtures are never edited or deleted - they are the evidence for earlier migrations.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval"]
    },
    {
      "id": "implement-migration",
      "type": "action",
      "description": "Write the migration N -> N+1 as a PURE function (payload in, payload out; no disk, no SceneTree, no globals), supplying an explicit default for every added field with the reasoning in a comment.",
      "irreversible": true,
      "requires_approval": true,
      "rollback": "Revert the migration class and the schema entry with git checkout. NOTE: once this migration has run against real player saves there is no rollback - the file is rewritten and the previous build cannot read it.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["produce-fixture"]
    },
    {
      "id": "atomic-writer",
      "type": "action",
      "description": "Implement or update the writer to the seven-step protocol: serialize in memory, digest, write .tmp, flush, read back and verify, rotate (delete .bak, rename current to .bak, rename .tmp to current), report. A stale .tmp at startup is discarded, never promoted.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "git checkout the writer files listed in the manifest; no player file was modified by this step.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["implement-migration"]
    },
    {
      "id": "schema-and-writer-audit",
      "type": "check",
      "description": "Run save_schema_migration_validator.py (contiguous versions, no chain gap, fixture per supported version, no unserializable type) and atomic_save_auditor.py (temp write, digest, rotation, backup, no key literal, no allow_objects).",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["atomic-writer"]
    },
    {
      "id": "fixture-and-failure-tests",
      "type": "action",
      "description": "godot-qa-agent adds one test per supported fixture version (loads through the chain, asserts the migrated shape and one surviving value) plus the six failure paths: too new, too old, truncated, corrupt JSON, missing field, migration throws.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete the test files created in this run; fixtures are untouched.",
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["schema-and-writer-audit"]
    },
    {
      "id": "durability-and-timing",
      "type": "check",
      "description": "Run the durability suite: interrupted write leaves the slot intact and the .tmp is discarded at startup; a truncated slot falls back to .bak AND tells the player; both-corrupt reports clearly. Confirm write < 100 ms and read < 250 ms on T1.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["fixture-and-failure-tests"]
    },
    {
      "id": "adversarial-audit",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: godot-code-auditor re-runs the validator, the auditor and every fixture test independently, and verifies that no migration ran against real saves without a recorded human order - which would be an automatic FAIL and an immediate escalation.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["durability-and-timing"]
    }
  ],
  "escalation": {
    "contact": "human-reviewer",
    "trigger": "A migration would touch real player saves, a rollback is impossible, a fixture fails to load for an unclear reason, oldest_supported would rise, or 3 cycles exhausted."
  }
}
```
