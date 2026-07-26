---
name: "vertical-slice-plan"
version: "1.0.0"
description: "Worked example of the plan artifact: two milestones, eleven owned tasks, machine-checkable acceptance criteria."
type: "asset"
---

# PLAN - vertical slice (worked example)

TEMPLATE: copy to the project root as `PLAN.md`. The prose below is for humans; the
fenced `json` block is the authority, and `plan_dag_validator.py` validates it.
Prose that contradicts the JSON is a defect.

This example passes the validator with zero findings and is deliberately small:
eleven tasks, two milestones, every task owned by exactly one agent, every
acceptance criterion checkable by a command or a threshold.

## Idea brief (input)

> "A 2D action game where one hit kills, you clear a room of enemies, and death
> restarts the room instantly. I want it to feel snappy and run on my old laptop."

## What the plan turns that into

| Milestone | Meaning | Exit gate |
|-----------|---------|-----------|
| M0 Foundations | The project can be built, tested, and linted before any gameplay exists | CI green on an empty build |
| M1 Vertical slice | One room playable end to end, on budget, saveable, exported | The exit criteria in the JSON below |

Everything the brief did **not** say is recorded as an assumption or a question, not
invented: enemy count per room, checkpoint policy, controller support, audio scope.
`scope_coverage_checker.py` is what surfaces those gaps before the plan is approved.

## Machine-readable plan

```json
{
  "name": "vertical-slice",
  "version": "1.0.0",
  "milestones": [
    {
      "id": "M0",
      "title": "Foundations",
      "exit_criteria": "CI runs GUT headless and every static linter on an empty build, and fails on a failing test"
    },
    {
      "id": "M1",
      "title": "Vertical slice",
      "exit_criteria": "One room playable end to end at 60 FPS on T1 with zero stutters, saveable and loadable, exported for Windows"
    }
  ],
  "tasks": [
    {
      "id": "GDT-ARC-001",
      "title": "Define the component contract and the event bus baseline",
      "area": "ARC",
      "owner": "godot-architecture-agent",
      "milestone": "M0",
      "estimate_days": 2,
      "depends_on": [],
      "acceptance": [
        "coupling_scanner.py reports zero BLOCKING findings over scripts/",
        "MANUAL: context/signal-bus-contract.md lists every event used, human-approved before any code uses it"
      ],
      "risk": "Pattern churn if the core loop changes after this lands"
    },
    {
      "id": "GDT-OPS-001",
      "title": "Set up repo hygiene and the CI skeleton",
      "area": "OPS",
      "owner": "godot-devops-agent",
      "milestone": "M0",
      "estimate_days": 2,
      "depends_on": [],
      "acceptance": [
        "lfs_attributes_auditor.py exits 0 on a clean checkout",
        "CI runs every static linter of this ecosystem and fails the empty build on any BLOCKING finding",
        "CI runs gut headless and returns a non-zero exit code when a test fails"
      ],
      "risk": "LFS quota on the hosted provider"
    },
    {
      "id": "GDT-ARC-002",
      "title": "Author the player movement FSM spec",
      "area": "ARC",
      "owner": "godot-architecture-agent",
      "milestone": "M0",
      "estimate_days": 1,
      "depends_on": ["GDT-ARC-001"],
      "acceptance": [
        "fsm_spec_validator.py specs/fsm/player.json reports PASS with zero findings"
      ],
      "risk": ""
    },
    {
      "id": "GDT-GPL-001",
      "title": "Implement the player controller states from the approved spec",
      "area": "GPL",
      "owner": "godot-gameplay-agent",
      "milestone": "M1",
      "estimate_days": 3,
      "depends_on": ["GDT-ARC-002"],
      "acceptance": [
        "GUT test test_player_states.gd passes and drives every declared transition",
        "coupling_scanner.py reports zero BLOCKING findings over scripts/gd/states/player"
      ],
      "risk": "Feel is subjective; tuning may need a second pass after playtest"
    },
    {
      "id": "GDT-GPL-002",
      "title": "Add HealthComponent and hurtbox to the player and one enemy",
      "area": "GPL",
      "owner": "godot-gameplay-agent",
      "milestone": "M1",
      "estimate_days": 2,
      "depends_on": ["GDT-ARC-001"],
      "acceptance": [
        "component_contract_linter.py reports zero BLOCKING findings",
        "GUT test asserts damage reduces health and emits died exactly once"
      ],
      "risk": ""
    },
    {
      "id": "GDT-PRF-001",
      "title": "Pool projectiles and hit sparks",
      "area": "PRF",
      "owner": "godot-performance-agent",
      "milestone": "M1",
      "estimate_days": 2,
      "depends_on": ["GDT-GPL-002"],
      "acceptance": [
        "instantiation_churn_scanner.py reports zero BLOCKING findings",
        "60 s T1 capture shows 0 instantiations per frame and zero stutters"
      ],
      "risk": "Pool sizes depend on the final enemy count per room"
    },
    {
      "id": "GDT-GFX-001",
      "title": "Hit flash shader driven by the damaged signal",
      "area": "GFX",
      "owner": "godot-graphics-agent",
      "milestone": "M1",
      "estimate_days": 1,
      "depends_on": ["GDT-GPL-002"],
      "acceptance": [
        "shader_linter.py exits 0 for shaders/hit_flash.gdshader",
        "T1 capture keeps draw calls <= 300 with the effect at maximum density"
      ],
      "risk": ""
    },
    {
      "id": "GDT-SAV-001",
      "title": "Save and load one slot with atomic write and digest",
      "area": "SAV",
      "owner": "godot-persistence-agent",
      "milestone": "M1",
      "estimate_days": 3,
      "depends_on": ["GDT-GPL-001"],
      "acceptance": [
        "atomic_save_auditor.py reports zero BLOCKING findings",
        "save_schema_migration_validator.py exits 0 for schema_version 1 with the migration chain scaffold in place",
        "save write < 100 ms and read < 250 ms on T1",
        "GUT test loads a truncated save fixture and asserts the .bak is used and save_completed reports the error"
      ],
      "risk": "Room state shape will change while the slice is tuned"
    },
    {
      "id": "GDT-TOL-001",
      "title": "Room marker editor tool with undo support",
      "area": "TOL",
      "owner": "godot-tooling-agent",
      "milestone": "M1",
      "estimate_days": 2,
      "depends_on": ["GDT-ARC-001"],
      "acceptance": [
        "tool_script_safety_linter.py reports zero BLOCKING findings",
        "enabling and disabling the plugin twice in one editor session leaves zero leftovers"
      ],
      "risk": "Editor-time bugs can damage authored scenes; test on copies only"
    },
    {
      "id": "GDT-QA-001",
      "title": "GUT suite covering the vertical slice",
      "area": "QA",
      "owner": "godot-qa-agent",
      "milestone": "M1",
      "estimate_days": 2,
      "depends_on": ["GDT-GPL-001", "GDT-GPL-002"],
      "acceptance": [
        "gut_suite_linter.py exits 0 for tests/",
        "MANUAL: breaking one assertion on purpose turns the suite red (mutation spot-check)"
      ],
      "risk": ""
    },
    {
      "id": "GDT-OPS-002",
      "title": "Windows release export in CI with a downloadable artifact",
      "area": "OPS",
      "owner": "godot-devops-agent",
      "milestone": "M1",
      "estimate_days": 1,
      "depends_on": ["GDT-OPS-001", "GDT-QA-001"],
      "acceptance": [
        "export_preset_validator.py exits 0",
        "MANUAL: the downloaded artifact launches and reaches the main menu on a clean machine"
      ],
      "risk": "Export templates must match the engine version exactly"
    }
  ]
}
```

## Assumptions (recorded, not invented)

1. One room, one enemy type for the slice. More enemy types are M2 work.
2. Keyboard plus one gamepad layout; full input remapping (rebind, deadzone) ships with M1
   because it is also the accessibility baseline.
3. Accessibility for the slice: screen-shake toggle, no colour-only signalling, and key
   rebinding. Subtitles and font scaling are declared out of scope below.
4. No audio beyond a placeholder hit sound and one music loop.
5. T1 (integrated GPU laptop, 1080p) is the performance target - it matches "my old laptop".
6. Save format starts at `schema_version` 1 with the migration chain scaffolded from day one,
   because the room-state shape will change while the slice is tuned.

## Out of scope for this plan (declared, not forgotten)

These are **excluded**, not pending - each becomes its own plan when it is wanted:

- Localization: English only; no string extraction pass yet.
- Online leaderboard and any account or cloud data handling (the brief mentions it as "later").
- Monetization, store page, and age-rating submission.
- Subtitles, font scaling, and a colourblind palette pass.
- Multiplayer of any kind.
- Analytics and telemetry.

Declaring them here is what lets `scope_coverage_checker.py` distinguish "forgotten" from
"decided" - a missing domain is a defect, a declared exclusion is a decision.

## Open questions for the human

1. How many enemies per room at the worst case? (drives pool sizes and the capture scene)
2. Does death restart the room from a checkpoint, or reload the save slot?
3. Is the save slot per-room progress, or per-run?
