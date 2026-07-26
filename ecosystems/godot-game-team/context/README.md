---
name: "godot-game-team-context"
version: "2.0.0"
description: "Context pillar index: the 15 read-only ground-truth packs every agent loads, their owners, and the open REVIEW/VERIFY items."
type: "context"
---

# Context Pillar - godot-game-team

Ground truth for the ecosystem. Agents load these packs in **Phase 1 (DISCOVERY)** and never write
to them during a run. Context states what **is**; it never states what to do.

## The 15 packs

| # | Pack | Loaded by | Holds |
|---|------|-----------|-------|
| 1 | [ecosystem-overview.md](ecosystem-overview.md) | every agent | Topology, pods, handoff artifacts, gate map, irreversible actions |
| 2 | [godot-engine-facts.md](godot-engine-facts.md) | every agent | Pinned versions, node lifecycle, free semantics, signals, autoloads, thread rules, GDScript/C# facts |
| 3 | [language-split-policy.md](language-split-policy.md) | architecture, gameplay, persistence, qa | Which subsystem is C#, which is GDScript, and what crossing costs |
| 4 | [project-structure-conventions.md](project-structure-conventions.md) | every writing agent | Folder layout, naming, scene granularity, autoload registry, placement table |
| 5 | [signal-bus-contract.md](signal-bus-contract.md) | architecture, gameplay, ui-adjacent work | The canonical event catalog and the rules that keep the bus thin |
| 6 | [performance-budgets.md](performance-budgets.md) | performance, graphics, gameplay, tech lead | Tiers, 16.67 ms breakdown, draw-call/VRAM/allocation ceilings, measurement protocol |
| 7 | [render-pipeline-facts.md](render-pipeline-facts.md) | graphics, performance | Renderer, batch breakers, import settings, atlases, screen reads |
| 8 | [save-format-spec.md](save-format-spec.md) | persistence, qa | Envelope, atomic-write protocol, integrity, crypto limits, migration rules |
| 9 | [tooling-editor-facts.md](tooling-editor-facts.md) | tooling | `@tool`, EditorPlugin lifecycle, undo/redo, gizmos, editor hazards |
| 10 | [ci-build-facts.md](ci-build-facts.md) | devops, qa | Export commands, presets, test runners, Git/LFS, Actions, secrets |
| 11 | [boundaries-and-forbidden-calls.md](boundaries-and-forbidden-calls.md) | every agent | Allowed/forbidden paths, gated files, forbidden APIs and patterns, escalation contacts |
| 12 | [definition-of-done.md](definition-of-done.md) | every agent | DoD per change type, each row tied to a check |
| 13 | [work-item-and-spec-format.md](work-item-and-spec-format.md) | tech lead, every agent receiving a spec | Id scheme, plan JSON shape, spec sections, states, traceability |
| 14 | [exit-condition-taxonomy.md](exit-condition-taxonomy.md) | every agent | The six exit conditions with this ecosystem's thresholds |
| 15 | [glossary.md](glossary.md) | every agent | Canonical vocabulary: engine, game, process |

## Reading order for a new agent

1. `ecosystem-overview.md` - where you sit and what you produce.
2. `boundaries-and-forbidden-calls.md` - what you may touch.
3. `godot-engine-facts.md` + `language-split-policy.md` - how the engine behaves and which language you write.
4. `project-structure-conventions.md` - where your files go.
5. Your area pack (`performance-budgets`, `render-pipeline-facts`, `save-format-spec`,
   `tooling-editor-facts`, `ci-build-facts`, `signal-bus-contract`).
6. `work-item-and-spec-format.md` + `definition-of-done.md` + `exit-condition-taxonomy.md` - how work
   arrives, how it ends, and when you stop.

## Open REVIEW items (human decisions, Wave 1 gate)

| Pack | Decision awaiting the human |
|------|-----------------------------|
| `language-split-policy` | The whole subsystem -> language table |
| `signal-bus-contract` | Every event, payload, and the id strategy |
| `performance-budgets` | Every number: tiers, ms split, ceilings, T3 in scope? |
| `project-structure-conventions` | The autoload registry and `.tres` vs `.res` for data |
| `save-format-spec` | Unknown-field policy (M5) and oldest supported version (M7) |
| `ci-build-facts` | The C# test-runner choice (`dotnet test` vs gdUnit4) |
| `work-item-and-spec-format` | Area codes, estimate unit, milestone names |

### Resolved at the Wave 1 gate (2026-07-25)

| Pack | Decision |
|------|----------|
| `render-pipeline-facts` | Renderer: **`mobile` primary, `gl_compatibility` fallback**; shaders validated on both |
| `ci-build-facts` | Platform scope: **Windows only** (two presets: release + debug) |
| `save-format-spec` | Save crypto: **digest-only in v1**, no encryption; AES/HMAC documented as future options |

## Open VERIFY items (engine facts to confirm against the installed Godot 4.5)

1. .NET target framework of the installed build; C# editor hot-reload behavior.
2. `.uid` file semantics and whether they are committed.
3. `Performance` monitor constant names for draw calls / objects in frame.
4. 2D batch-breaker list and instance-uniform support for the selected renderer.
5. `BackBufferCopy` requirement for `hint_screen_texture` in 2D.
6. Built-in atlas packing (if any), max texture size on the lowest target, pixel-perfect setting names.
7. `DirAccess.rename` overwrite behavior on Windows; SHA-256 helper name; cipher used by
   `open_encrypted_with_pass`.
8. `--import` flag availability; export-template install path; GUT CLI flags and nonzero-exit behavior.
9. `@tool` `_process` behavior in the editor; C# `[Tool]` attribute; `EditorInterface` access pattern.

Every VERIFY item must be resolved before Wave 5 closes. Until it is resolved, no generated code
path may depend on it.

## Change Policy

Read-only ground truth. Adding, changing, or retiring a pack happens only through the 5-Phase
Protocol with an approved manifest naming the file; each pack carries its own version and change log.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Scaffolder placeholder index. | ecosystem_scaffolder |
| 2.0.0 | 2026-07-25 | Real index of the 15 Wave 1 packs plus open REVIEW/VERIFY registers. | cs-agentic-system-architect |
