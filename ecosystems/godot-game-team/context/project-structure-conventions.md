---
name: "project-structure-conventions-context"
version: "1.0.0"
description: "Canonical folder layout, file and node naming rules, scene granularity, and the autoload registry for the Godot project."
type: "context"
---

> READ-ONLY GROUND TRUTH. This pack fixes WHERE a file goes and WHAT it is called. An agent that
> cannot place a new file in exactly one row of the layout table stops and escalates to the
> architect instead of inventing a location.

## Canonical layout

```
res://
+-- addons/                     editor plugins (each in its own folder with plugin.cfg)
+-- assets/                     source art, audio, fonts (binary; Git LFS tracked)
|   +-- sprites/
|   +-- atlases/                packed sheets + .tres AtlasTexture definitions
|   +-- audio/
|   `-- fonts/
+-- data/                       .tres resources that are game DATA (stats, tables, configs)
+-- scenes/                     .tscn files only
|   +-- actors/                 player, enemies, NPCs
|   +-- levels/
|   +-- ui/
|   `-- systems/                autoload-hosted or manager scenes
+-- scripts/
|   +-- csharp/<Subsystem>/     C# files, PascalCase.cs (see language-split-policy.md)
|   `-- gd/<area>/              GDScript files, snake_case.gd
+-- shaders/                    .gdshader files + shared includes
+-- tests/
|   +-- unit/                   engine-free logic tests
|   `-- integration/            in-engine scene tests (GUT)
+-- tools/                      @tool scripts not shipped as addons
+-- project.godot               GATED file - changes require a human gate
`-- export_presets.cfg          GATED file - never contains secrets
```

Facts:

- A `.tscn` never lives outside `scenes/`; a `.gdshader` never lives outside `shaders/`.
- Generated and cache directories (`.godot/`, `build/`, `export/`, `.mono/`, `bin/`, `obj/`) are
  never committed - see `ci-build-facts.md`.
- A scene and its script are not required to share a folder; the script lives in `scripts/`.

## Naming rules

| Item | Rule | Example |
|------|------|---------|
| GDScript file | `snake_case.gd` | `health_component.gd` |
| C# file | `PascalCase.cs`, matching the single public class | `DamageCalculator.cs` |
| Scene file | `snake_case.tscn` | `player_actor.tscn` |
| Resource file | `snake_case.tres` | `goblin_stats.tres` |
| Shader file | `snake_case.gdshader` | `hit_flash.gdshader` |
| Node in a scene | `PascalCase` | `HealthComponent`, `AnimatedSprite2D` |
| Signal | `snake_case`, **past tense** for events that happened | `damage_dealt`, `item_picked_up` |
| GDScript class name (`class_name`) | `PascalCase` | `class_name HealthComponent` |
| Autoload global name | `PascalCase` | `EventBus`, `SaveService` |
| Group name | `snake_case` | `enemies`, `damageable` |
| Test file (GUT) | `test_<subject>.gd` | `test_health_component.gd` |
| Test file (C#) | `<Subject>Tests.cs` | `DamageCalculatorTests.cs` |

Additional facts:

- Node names are part of the scene contract: renaming a node breaks `$Path` lookups and saved
  scenes that reference it. Nodes referenced from script use scene-unique names (`%Name`) or an
  `@export` reference (see `boundaries-and-forbidden-calls.md`).
- `class_name` is registered globally; two scripts never declare the same `class_name`.

## Scene granularity

| Rule | Statement |
|------|-----------|
| G1 | A scene is a unit that can be instantiated and tested on its own. |
| G2 | An actor scene (player, enemy) is composed of component child nodes, not one god script. |
| G3 | A scene never reaches upward: no `get_parent().get_parent()`, no `/root/...` except the documented autoloads. |
| G4 | A scene exposes its interface as signals plus exported properties; internals are private by convention. |
| G5 | UI scenes never contain gameplay rules; they read state and emit intent. |
| G6 | A scene deeper than 4 nesting levels of composition is a decomposition smell and is reported. |

## Autoload registry (REVIEW)

Autoloads are global and ordered. Order is a fact: an autoload never depends on one declared
after it.

| Order | Global name | Script | Owns |
|-------|-------------|--------|------|
| 1 | `EventBus` | `scripts/gd/systems/event_bus.gd` | Global signal bus only - zero gameplay state (see `signal-bus-contract.md`) |
| 2 | `SaveService` | `scripts/csharp/Persistence/SaveService.cs` | Save/load orchestration (see `save-format-spec.md`) |
| 3 | `PoolService` | `scripts/csharp/Runtime/PoolService.cs` | Object pools registry (see the pooling skill) |
| 4 | `SceneRouter` | `scripts/gd/systems/scene_router.gd` | Scene transitions and loading screens |
| 5 | `GameSettings` | `scripts/csharp/Settings/GameSettings.cs` | Player settings, resolution, input map, volume |

Facts:

- Any other global singleton requires an architect decision and a manifest row; "just add an
  autoload" is the most common source of hidden coupling.
- An autoload holding per-run gameplay state must expose an explicit `reset()` and it must be
  called on new game / load.

## Where does it go? (placement table)

| I am creating | Exact path |
|---------------|-----------|
| A component node script (GDScript) | `scripts/gd/components/<name>.gd` |
| A state class for an FSM | `scripts/gd/states/<actor>/<state>.gd` |
| A behavior-tree node | `scripts/gd/ai/bt/<node>.gd` |
| A core rule / formula (C#) | `scripts/csharp/<Subsystem>/<Name>.cs` |
| A save migration step | `scripts/csharp/Persistence/Migrations/<Version>To<Version>.cs` |
| A pooled projectile scene | `scenes/actors/projectiles/<name>.tscn` |
| A data table / stat block | `data/<domain>/<name>.tres` |
| A 2D shader | `shaders/<effect>.gdshader` |
| A post-process pass | `scenes/systems/postfx/<pass>.tscn` + `shaders/postfx/<pass>.gdshader` |
| An editor plugin | `addons/<plugin_name>/` with `plugin.cfg` + `plugin.gd` |
| A standalone `@tool` script | `tools/<name>.gd` |
| A GUT test of a node | `tests/integration/test_<subject>.gd` |
| An engine-free unit test | `tests/unit/<Subject>Tests.cs` |

If the file fits no row, stop and escalate to the architect (`escalation_trigger`).

## VERIFY / REVIEW list

1. **REVIEW** the autoload registry: names, order, and which are actually needed at project start.
2. **REVIEW** whether `data/` resources are `.tres` (text, diffable, LFS-free) or `.res` (binary).
3. **VERIFY** whether `.uid` files are produced by the installed version and must be committed.

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest
naming this file; every change bumps the version. Adding a row to the placement table is a minor
version bump; changing an existing row is major.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1); autoload registry marked REVIEW. | cs-agentic-system-architect |
