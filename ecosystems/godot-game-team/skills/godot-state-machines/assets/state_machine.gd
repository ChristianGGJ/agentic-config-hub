## StateMachine - owns the active state and performs transitions.
##
## TEMPLATE: copy to scripts/gd/states/state_machine.gd. Add it as a child of the
## actor with one child node per state (each extending State), named exactly like
## the ids in specs/fsm/<actor>.json.
##
## Guarantees:
##   1. Exactly ONE active state. No boolean anywhere duplicates it.
##   2. Transition order is always exit() -> swap -> enter(). Never enter first.
##   3. A transition to an unknown id is an error, not a silent no-op.
##   4. Optional strict mode rejects transitions that the spec does not declare.
##
## The machine forwards _process / _physics_process / _unhandled_input to the
## active state, so no state runs its own engine callbacks.
class_name StateMachine
extends Node

## Emitted after every completed transition. Useful for animation debugging and
## for the debug overlay; gameplay must not depend on it for ordering.
signal state_changed(from_id: StringName, to_id: StringName)

## The actor these states drive. Injected here so states never look it up.
@export var actor: Node

## Id of the initial state; must match the spec's "initial".
@export var initial_state: StringName = &"Idle"

## Optional: declared transitions, mirroring the validated spec, as
## {"Idle": ["Walk", "Jump"], ...}. When non-empty, undeclared transitions are
## rejected with an error instead of being performed.
@export var allowed_transitions: Dictionary = {}

var current_state: State = null
var current_id: StringName = &""

var _states: Dictionary = {}          # StringName -> State


func _ready() -> void:
	if actor == null:
		push_error("StateMachine: 'actor' must be assigned")
		set_process(false)
		set_physics_process(false)
		return

	for child in get_children():
		if child is State:
			var id := StringName(child.name)
			_states[id] = child
			child.actor = actor
			child.machine = self
			child.transition_requested.connect(_on_transition_requested)

	if _states.is_empty():
		push_error("StateMachine: no State children found")
		return
	if not _states.has(initial_state):
		push_error("StateMachine: initial_state '%s' is not a child state" % initial_state)
		return

	current_id = initial_state
	current_state = _states[current_id]
	current_state.enter({})


func _get_configuration_warnings() -> PackedStringArray:
	var warnings: PackedStringArray = []
	if actor == null:
		warnings.append("actor is required: assign the node these states drive.")
	var has_state := false
	for child in get_children():
		if child is State:
			has_state = true
			break
	if not has_state:
		warnings.append("add one child State node per state id in the spec.")
	return warnings


func _process(delta: float) -> void:
	if current_state != null:
		current_state.update(delta)


func _physics_process(delta: float) -> void:
	if current_state != null:
		current_state.physics_update(delta)


func _unhandled_input(event: InputEvent) -> void:
	if current_state != null:
		current_state.handle_input(event)


## Perform a transition. Called by states through transition_requested; may also
## be called by the actor for externally forced changes (e.g. death).
func transition_to(target_id: StringName, msg: Dictionary = {}) -> void:
	if not _states.has(target_id):
		push_error("StateMachine: unknown target state '%s'" % target_id)
		return
	if target_id == current_id:
		return
	if not allowed_transitions.is_empty():
		var allowed: Array = allowed_transitions.get(String(current_id), [])
		if not allowed.has(String(target_id)):
			push_error(
				"StateMachine: transition '%s' -> '%s' is not declared in the spec"
				% [current_id, target_id]
			)
			return

	var from_id := current_id
	if current_state != null:
		current_state.exit()
	current_id = target_id
	current_state = _states[target_id]
	msg["from"] = String(from_id)
	current_state.enter(msg)
	state_changed.emit(from_id, target_id)


func has_state(id: StringName) -> bool:
	return _states.has(id)


func _on_transition_requested(target_id: StringName, msg: Dictionary) -> void:
	transition_to(target_id, msg)
