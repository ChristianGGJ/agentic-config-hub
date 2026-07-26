## Behavior-tree node kinds with tick semantics.
##
## TEMPLATE: copy to scripts/gd/ai/bt/bt_nodes.gd (or split one class per file if
## the team prefers). Node kinds and arities match the ones validated by
## fsm_spec_validator.py (rules B1-B11), so a validated spec maps 1:1 onto these
## classes.
##
## Model (see references/behavior_tree_patterns.md):
##   SUCCESS  the node achieved its goal
##   FAILURE  the node cannot achieve it now
##   RUNNING  the node needs more ticks
##
## Rules enforced by construction here:
##   - conditions are pure queries (no side effects)
##   - actions do ONE thing and may span ticks with a timeout
##   - composites need 2+ children; decorators wrap exactly 1
##   - leaves read/write the injected blackboard, never the scene tree
class_name BTNode
extends RefCounted

enum Status { SUCCESS, FAILURE, RUNNING }

## Shared data, injected by the tree. Keys are declared in the spec; a leaf never
## invents one.
var blackboard: Dictionary = {}

## Debug label used by the overlay that prints the visited path of the last tick.
var id: StringName = &""


func setup(p_blackboard: Dictionary, p_id: StringName) -> void:
	blackboard = p_blackboard
	id = p_id


func tick(_delta: float) -> Status:
	return Status.FAILURE


## Called when a RUNNING node is abandoned because a higher-priority branch won.
func abort() -> void:
	pass


# --- Composites -------------------------------------------------------------


## Selector: priority / fallback. First child that returns SUCCESS or RUNNING wins.
class Selector extends BTNode:
	var children: Array[BTNode] = []
	var _running_index: int = -1

	func tick(delta: float) -> Status:
		for i in children.size():
			var status: Status = children[i].tick(delta)
			if status == Status.RUNNING:
				if _running_index != -1 and _running_index != i:
					children[_running_index].abort()
				_running_index = i
				return Status.RUNNING
			if status == Status.SUCCESS:
				_reset()
				return Status.SUCCESS
		_reset()
		return Status.FAILURE

	func abort() -> void:
		if _running_index != -1:
			children[_running_index].abort()
		_reset()

	func _reset() -> void:
		_running_index = -1


## Sequence: precondition chain. Fails on the first failure.
class Sequence extends BTNode:
	var children: Array[BTNode] = []
	var _index: int = 0

	func tick(delta: float) -> Status:
		while _index < children.size():
			var status: Status = children[_index].tick(delta)
			if status == Status.RUNNING:
				return Status.RUNNING
			if status == Status.FAILURE:
				_index = 0
				return Status.FAILURE
			_index += 1
		_index = 0
		return Status.SUCCESS

	func abort() -> void:
		if _index < children.size():
			children[_index].abort()
		_index = 0


# --- Decorators -------------------------------------------------------------


## Inverter: flips SUCCESS and FAILURE; RUNNING passes through.
class Inverter extends BTNode:
	var child: BTNode = null

	func tick(delta: float) -> Status:
		var status: Status = child.tick(delta)
		if status == Status.SUCCESS:
			return Status.FAILURE
		if status == Status.FAILURE:
			return Status.SUCCESS
		return Status.RUNNING

	func abort() -> void:
		child.abort()


# --- Leaves -----------------------------------------------------------------


## Condition: a PURE query. No side effects, no blackboard writes.
class Condition extends BTNode:
	## Injected predicate: func(blackboard: Dictionary) -> bool
	var predicate: Callable

	func tick(_delta: float) -> Status:
		return Status.SUCCESS if predicate.call(blackboard) else Status.FAILURE


## Action: does one thing. May return RUNNING across ticks, but never forever:
## every action declares a timeout so a stuck action cannot freeze the AI.
class Action extends BTNode:
	## Injected behavior: func(blackboard: Dictionary, delta: float) -> Status
	var behavior: Callable
	## Seconds before the action gives up and reports FAILURE. 0 = no timeout
	## (allowed only for instantaneous actions).
	var timeout_sec: float = 3.0

	var _elapsed: float = 0.0

	func tick(delta: float) -> Status:
		var status: Status = behavior.call(blackboard, delta)
		if status == Status.RUNNING:
			_elapsed += delta
			if timeout_sec > 0.0 and _elapsed >= timeout_sec:
				_elapsed = 0.0
				return Status.FAILURE
			return Status.RUNNING
		_elapsed = 0.0
		return status

	func abort() -> void:
		_elapsed = 0.0
