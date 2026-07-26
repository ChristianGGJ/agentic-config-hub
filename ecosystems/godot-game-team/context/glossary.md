---
name: "glossary-context"
version: "2.0.0"
description: "Canonical vocabulary for the godot-game-team ecosystem: engine terms, game-development terms, and process terms - one term, one definition."
type: "context"
---

> READ-ONLY GROUND TRUTH. Agents use the canonical form in all generated code, docs, specs, and
> reports. Encountering a non-canonical alias in existing material is a finding to report, not a
> license to spread it.

## Engine terms

| Term | Canonical form | Never write | Meaning |
|------|----------------|-------------|---------|
| Scene instance | **instance** (noun), created with `instantiate()` | `instance()` (Godot 3 method) | A runtime copy of a `PackedScene` |
| Autoload | **autoload** | "global", "singleton scene" | A node registered in Project Settings, parented to the root before the main scene |
| Global signal bus | **`EventBus`** | "signal manager", "messenger" | The autoload that declares global signals and holds no state |
| Physics step | **physics tick** | "physics frame" | One fixed-step `_physics_process` call (60/s) |
| Rendered frame | **frame** | "tick" | One iteration of the main loop that produces an image |
| Frame budget | **frame budget** | "frame limit" | The 16.67 ms envelope split per category in `performance-budgets.md` |
| Draw call | **draw call** | "batch" (they are not synonyms) | One submission to the GPU; batching reduces their count |
| Batch | **batch** | "draw call" | A group of merged draw commands sharing state |
| Canvas item shader | **canvas_item shader** | "2D material shader" | A shader whose first line is `shader_type canvas_item;` |
| Screen texture | **`screen_texture` uniform** with `hint_screen_texture` | `SCREEN_TEXTURE` (removed in Godot 4) | Sampled copy of the rendered screen |
| Sub-viewport | **`SubViewport`** | "viewport texture" | A nested render target used for composition and post-processing |
| Texture atlas | **atlas** | "spritesheet" when it is an `AtlasTexture` set | One texture holding many sprites so they share a draw call |
| Object pool | **pool** | "cache", "recycler" | A pre-allocated set of reusable instances, activated and deactivated instead of created and freed |
| Editor-time script | **`@tool` script** | "editor script" | A script that also executes inside the editor |
| Editor plugin | **plugin** (in `addons/<name>/`) | "extension", "module" | An `EditorPlugin` declared by `plugin.cfg` |
| Handle | **handle** | "gizmo" (a gizmo is the whole overlay) | A draggable control drawn on the 2D editor overlay |

## Game-development terms

| Term | Canonical form | Never write | Meaning |
|------|----------------|-------------|---------|
| Finite state machine | **FSM** | "state manager" | Explicit states with declared transitions; see the state-machines skill |
| Behavior tree | **BT** | "AI tree" | Composable AI nodes (sequence, selector, condition, action) |
| Component | **component** | "module", "trait" | A child node providing one capability (`HealthComponent`, `HitboxComponent`) |
| Hit detection area (attacker) | **hitbox** | "hurtbox" | The area that deals damage |
| Hit detection area (receiver) | **hurtbox** | "hitbox" | The area that receives damage |
| Actor | **actor** | "entity", "pawn" | A scene representing a player, enemy, or NPC |
| Steady-state gameplay | **steady state** | "normal play" | Gameplay with no level load and no scene transition in progress; the state where 0 instantiations per frame is required |
| Stutter | **stutter** | "lag", "hitch" | A frame whose total time is >= 2x the target frame time |
| Vertical slice | **vertical slice** | "demo", "prototype" | One level playable end to end at shipping quality on the target tier |
| Save slot | **slot** | "profile", "file" | One independent save (`slot_<n>.sav`) |
| Save schema version | **`schema_version`** | "save version", "file version" | The monotonic integer in the save envelope |
| Migration | **migration** | "converter", "upgrader" | A pure function `payload(N) -> payload(N+1)` |
| Atomic save | **atomic write** | "safe save" | The temp-write / verify / rotate protocol in `save-format-spec.md` |
| Hot path | **hot path** | "critical code" | `_process`, `_physics_process`, per-frame signals, or any loop over ~100+ items |

## Process terms

| Term | Canonical form | Never write | Meaning |
|------|----------------|-------------|---------|
| Work item | **work item**, id `GDT-<AREA>-<NNN>` | "ticket", "story" | The unit of tracked work; one owner |
| Plan | **`PLAN.md`** | "roadmap" | The milestone + task DAG artifact with a machine-readable JSON block |
| Spec | **spec** (`specs/GDT-*.md`) | "requirements doc" | The executable description of one work item |
| Manifest | **change manifest** | "changelist" | The Phase 2 artifact: files, risks, rollback, produced before any write |
| HUMAN GATE | **HUMAN GATE** | "review", "sign-off" | A hard stop where a human approves, edits, or rejects |
| HITL | **HITL** | "human review" | Human-in-the-loop flow control requiring approval before risky actions |
| Exit condition | **exit condition** | "stop rule" | One of the six canonical types in `exit-condition-taxonomy.md` |
| Irreversible action | **irreversible action** | "risky action" | An action no rollback undoes: publish, history rewrite, player-save migration |
| Handoff report | **handoff report** | "summary" | The structured end-of-task output: diff vs manifest, verification, deviations, risks |
| Audit verdict | **verdict** (PASS / FAIL) | "approval" | The auditor's output on one artifact |
| Blocking finding | **BLOCKING** | "critical" | A finding that stops handoff |
| Advisory finding | **ADVISORY** | "warning" | A finding a human may waive at a gate, per task, recorded with a reason |
| Capture | **capture** | "benchmark" | A 60-second frame-sample recording on a target tier used as performance evidence |
| Tier | **T1 / T2 / T3** | "low/mid/high spec" | The hardware tiers defined in `performance-budgets.md` |

## Naming rules

1. Agents use the canonical form everywhere: code, scene and node names, specs, commit messages,
   reports.
2. A term missing from this glossary that appears in two artifacts is added here (minor version bump)
   before it spreads further.
3. Two terms never share a definition; if they do, one is retired with a `DEPRECATED` note and a date.

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest naming
this file; every change bumps the version.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Scaffolder placeholder. | ecosystem_scaffolder |
| 2.0.0 | 2026-07-25 | Replaced with the real ecosystem glossary (engine, game, process terms). | cs-agentic-system-architect |
