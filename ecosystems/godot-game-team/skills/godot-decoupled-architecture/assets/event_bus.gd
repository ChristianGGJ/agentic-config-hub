## EventBus - global signal bus (autoload, order 1).
##
## TEMPLATE: copy to scripts/gd/systems/event_bus.gd and register as the autoload
## "EventBus" in Project Settings. Keep the event list in sync with
## context/signal-bus-contract.md - that pack is the contract, this file is its
## implementation.
##
## HARD RULES (see references/event_bus_design.md):
##   B1 zero state      - no variables, no caches, no counters.
##   B2 zero logic      - no functions, no if, no forwarding.
##   B3 not for parent-child talk - use a direct signal on the child.
##   B4 one-way only    - never a request/response channel.
##   B5 data payloads   - ids and values, never live Node references.
##   B6 past tense      - events report facts that already happened.
##   B7 unknown listeners only - 1 emitter + 1 known listener is a direct signal.
##
## Anything added below that is not a `signal` declaration is a defect.
extends Node

# --- Run lifecycle ----------------------------------------------------------

signal run_started(run_id: int)
signal run_ended(run_id: int, outcome: StringName)

# --- Player lifecycle -------------------------------------------------------

signal player_spawned(player_id: int, position: Vector2)
signal player_died(player_id: int, position: Vector2, cause: StringName)

# --- Combat -----------------------------------------------------------------

signal damage_dealt(target_id: int, amount: int, source_id: int, is_critical: bool)
signal entity_died(entity_id: int, position: Vector2, kind: StringName)

# --- Items and inventory ----------------------------------------------------

signal item_picked_up(item_id: StringName, quantity: int)
signal inventory_changed(slot_count: int)

# --- Progression ------------------------------------------------------------

signal checkpoint_reached(checkpoint_id: StringName)

# --- Scene flow -------------------------------------------------------------

signal scene_transition_requested(target_scene: StringName, reason: StringName)
signal scene_transition_finished(target_scene: StringName)

# --- Persistence ------------------------------------------------------------

signal save_requested(slot: int, reason: StringName)
signal save_completed(slot: int, success: bool, error: StringName)

# --- Settings ---------------------------------------------------------------

signal settings_changed(key: StringName)

# --- Debug builds only ------------------------------------------------------
## Emitted by the performance watchdog in debug builds; never in a release build.

signal performance_budget_breached(category: StringName, ms: float)
