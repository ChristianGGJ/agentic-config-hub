## State - base class for every state in a node-based FSM.
##
## TEMPLATE: copy to scripts/gd/states/state.gd. Each concrete state extends it
## and lives at scripts/gd/states/<actor>/<state_id>.gd, named EXACTLY after its
## id in specs/fsm/<actor>.json.
##
## Contract (see references/fsm_patterns.md):
##   enter(msg)        turn things ON  (animation, collision layer, timers)
##   exit()            turn OFF exactly what enter turned on (symmetry rule)
##   update(delta)     non-physics frame logic
##   physics_update()  movement and collision; called by the machine
##   handle_input()    input that only matters in this state
##
## A state NEVER assigns the machine's current state. It requests a change and
## the machine performs exit -> swap -> enter in that order.
class_name State
extends Node

## Requested target state id. The machine listens and performs the transition.
signal transition_requested(target_state_id: StringName, msg: Dictionary)

## The owning actor, injected by the machine in _ready(). Never fetched with a
## path lookup (coupling rule C3/C5).
var actor: Node = null

## The machine that owns this state, injected by the machine.
var machine: Node = null


## Called when the machine enters this state. `msg` carries optional transition
## data (e.g. {"from": "Jump", "impact_speed": 420.0}).
func enter(_msg: Dictionary = {}) -> void:
	pass


## Called when the machine leaves this state. Undo everything enter() did:
## disconnect one-shot signals, stop timers, restore collision layers.
func exit() -> void:
	pass


## Per rendered frame. Timers, animation checks, cosmetic work.
func update(_delta: float) -> void:
	pass


## Per physics tick. Movement, collision, velocity. The machine forwards this
## from _physics_process so no state runs its own.
func physics_update(_delta: float) -> void:
	pass


## Input relevant to this state only. Global input (pause) belongs elsewhere.
func handle_input(_event: InputEvent) -> void:
	pass


## Helper: request a transition with optional data.
func request(target_state_id: StringName, msg: Dictionary = {}) -> void:
	transition_requested.emit(target_state_id, msg)
