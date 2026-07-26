---
name: "signal-bus-contract-context"
version: "1.0.0"
description: "The canonical global event catalog: event names, payload shapes, emitters and listeners, plus the rules that keep the bus from becoming a god object."
type: "context"
---

> READ-ONLY GROUND TRUTH. The catalog below IS the contract: an event that is not in this table
> does not exist. Adding an event is a context change through the 5-Phase Protocol, not an
> implementation detail.
>
> Marked **REVIEW**: the starter catalog is a professional default for a 2D action game. The human
> confirms, trims, or replaces it in the Wave 1 gate; it is then specialized when the real game
> exists.

## What the bus is

- One autoload (`EventBus`, order 1) that declares signals and nothing else.
- Emitters call `EventBus.<event>.emit(...)`. Listeners connect in `_ready()` and disconnect on
  `_exit_tree()` when they may outlive the emitter.
- The bus is the decoupling mechanism for the Observer pattern: a dying actor emits once, and the
  achievement system, HUD, audio, and analytics react independently without knowing each other.

## What the bus is NOT

| Rule | Statement |
|------|-----------|
| B1 | The bus holds **zero state**. No counters, no "last damage", no caches. State lives in the owning system. |
| B2 | The bus contains **zero logic**. No `if`, no computation, no forwarding one event as another. |
| B3 | The bus is **not** for parent-child communication. A direct signal on the child node is correct there. |
| B4 | The bus is **not** a request channel for a response. Commands that need a result use a direct call to an injected reference. |
| B5 | Payloads carry **data**, not live node references, unless the listener is documented to validate with `is_instance_valid()`. Prefer ids, positions, and values. |
| B6 | Event names are **past tense facts** (`enemy_died`), never imperatives (`kill_enemy`). |
| B7 | An event with exactly one emitter and one listener that are already connected in the same scene does not belong on the bus. |

## Starter catalog (REVIEW)

| Event | Payload | Emitter (owner) | Listeners |
|-------|---------|-----------------|-----------|
| `run_started` | `run_id: int` | `SceneRouter` | analytics, HUD, save |
| `run_ended` | `run_id: int, outcome: StringName` | gameplay director | save, HUD, achievements |
| `player_spawned` | `player_id: int, position: Vector2` | player factory | camera, HUD, minimap |
| `player_died` | `player_id: int, position: Vector2, cause: StringName` | `HealthComponent` (player) | HUD, audio, achievements, save, director |
| `damage_dealt` | `target_id: int, amount: int, source_id: int, is_critical: bool` | `HitboxComponent` | HUD numbers, audio, analytics, screen shake |
| `entity_died` | `entity_id: int, position: Vector2, kind: StringName` | `HealthComponent` | drops, score, VFX pool, achievements |
| `item_picked_up` | `item_id: StringName, quantity: int` | pickup component | inventory, HUD, audio |
| `inventory_changed` | `slot_count: int` | inventory system | HUD |
| `checkpoint_reached` | `checkpoint_id: StringName` | level trigger | save, HUD |
| `scene_transition_requested` | `target_scene: StringName, reason: StringName` | any system | `SceneRouter` |
| `scene_transition_finished` | `target_scene: StringName` | `SceneRouter` | HUD, audio, gameplay director |
| `save_requested` | `slot: int, reason: StringName` | pause menu, checkpoint | `SaveService` |
| `save_completed` | `slot: int, success: bool, error: StringName` | `SaveService` | HUD toast, analytics |
| `settings_changed` | `key: StringName` | settings UI | audio, rendering, input |
| `performance_budget_breached` | `category: StringName, ms: float` | perf watchdog (debug builds) | on-screen debug overlay, log |

Notes:

- `entity_id` / `player_id` are stable integer ids assigned by the spawning system, not
  `get_instance_id()` values that change per run.
- `StringName` is used for enumerated tags so comparisons stay cheap.
- `performance_budget_breached` exists only in debug builds; shipping builds do not emit it.

## Payload rules

1. Payload fields are ordered from most to least specific and never reordered after an event
   ships - reordering silently breaks every listener.
2. Adding a field to an existing event is a **breaking change** to every connected listener in
   GDScript (argument count must match) and requires a minor version bump plus a manifest listing
   every listener.
3. An event with more than 4 payload fields is a smell: pass a data `Resource` or a `Dictionary`
   with a documented shape instead, and record that shape in this pack.

## Connection rules

1. Connect in `_ready()`; do not connect in `_process`.
2. A listener that can be freed while the bus lives must disconnect in `_exit_tree()` or connect
   with `CONNECT_ONE_SHOT` where appropriate. (The engine drops connections to freed objects, but
   an explicit disconnect keeps intent visible and avoids stale re-entry during teardown.)
3. Ordering between listeners of the same event is **not** a contract. A system that requires
   ordering does not belong on the bus.
4. A listener never emits the same event it handles (no feedback loops through the bus).

## VERIFY / REVIEW list

1. **REVIEW** every row of the catalog with the human: names, payloads, whether the event is
   needed at all for the actual game.
2. **REVIEW** the id strategy (`int` ids from a spawner vs `StringName` keys).
3. **REVIEW** whether analytics is in scope; if not, remove those listeners.

## Change Policy

Read-only ground truth. New events, renames, and payload changes happen only through the 5-Phase
Protocol with an approved manifest naming this file. Every change bumps the version and appends a
change-log row; the manifest must list every affected emitter and listener.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1); starter catalog marked REVIEW. | cs-agentic-system-architect |
