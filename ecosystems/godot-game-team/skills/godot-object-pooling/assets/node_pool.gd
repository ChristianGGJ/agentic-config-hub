## NodePool - prewarmed pool of reusable node instances.
##
## TEMPLATE: copy to scripts/gd/systems/node_pool.gd. Register one pool per
## poolable scene, or host several inside the PoolService autoload.
##
## Guarantees:
##   1. Prewarm creates every instance at LOAD time. No lazy allocation, because
##      lazy allocation moves the spike instead of removing it.
##   2. acquire()/release() never allocate in steady state.
##   3. A dry pool follows an explicit policy (see dry_policy) and is COUNTED, so
##      "the pool did not help" becomes a measurable fact instead of a guess.
##   4. Released instances stay in the tree but cost nothing: no processing, no
##      physics, not visible, monitoring off (the instance's deactivate() does it).
##
## Poolable instances must implement the reset contract:
##   configure(...)  one call with every parameter
##   activate()      enable processing/visibility/collision
##   deactivate()    disable everything and clear transient state
class_name NodePool
extends Node

enum DryPolicy {
	GROW,      ## allocate one more instance (logs a warning; pool is undersized)
	REUSE,     ## steal the oldest active instance (bullets: acceptable; enemies: not)
	REFUSE,    ## return null; the caller skips the spawn
}

## Scene this pool serves. One pool per scene.
@export var scene: PackedScene

## Instances created at prewarm. Derive it with pool_sizing_calculator.py.
@export var prewarm_count: int = 32

## What happens when every instance is active.
@export var dry_policy: DryPolicy = DryPolicy.GROW

## Where instances are parented while inactive. Injected so the pool does not
## assume the tree shape.
@export var container: Node

var _available: Array[Node] = []
var _active: Array[Node] = []

var _stats := {
	"acquired": 0,
	"released": 0,
	"dry_events": 0,
	"grown": 0,
	"stolen": 0,
	"refused": 0,
}


func _ready() -> void:
	if scene == null:
		push_error("NodePool: 'scene' must be assigned")
		return
	if container == null:
		container = self
	prewarm(prewarm_count)


func _get_configuration_warnings() -> PackedStringArray:
	var warnings: PackedStringArray = []
	if scene == null:
		warnings.append("scene is required: assign the PackedScene this pool serves.")
	if prewarm_count <= 0:
		warnings.append("prewarm_count must be > 0; derive it with pool_sizing_calculator.py.")
	return warnings


## Create `count` instances up front. Called at load time, never during gameplay.
func prewarm(count: int) -> void:
	for _i in count:
		var instance: Node = _create()
		if instance == null:
			return
		_available.append(instance)


## Take an inactive instance. Returns null only under DryPolicy.REFUSE.
func acquire() -> Node:
	var instance: Node = null
	if not _available.is_empty():
		instance = _available.pop_back()
	else:
		_stats["dry_events"] += 1
		match dry_policy:
			DryPolicy.GROW:
				push_warning(
					"NodePool for '%s' ran dry (%d active): growing. Re-run pool_sizing_calculator.py."
					% [scene.resource_path, _active.size()]
				)
				instance = _create()
				_stats["grown"] += 1
			DryPolicy.REUSE:
				if _active.is_empty():
					return null
				instance = _active.pop_front()
				if instance.has_method("deactivate"):
					instance.deactivate()
				_stats["stolen"] += 1
			DryPolicy.REFUSE:
				_stats["refused"] += 1
				return null

	if instance == null:
		return null
	_active.append(instance)
	_stats["acquired"] += 1
	return instance


## Return an instance to the pool. Safe to call from a physics callback.
func release(instance: Node) -> void:
	if instance == null or not is_instance_valid(instance):
		return
	var index := _active.find(instance)
	if index == -1:
		# Not ours (or already released): ignore rather than corrupt the pool.
		return
	_active.remove_at(index)
	if instance.has_method("deactivate"):
		instance.deactivate()
	_available.append(instance)
	_stats["released"] += 1


## Release everything: used on level teardown, never per frame.
func release_all() -> void:
	for instance in _active.duplicate():
		release(instance)


func active_count() -> int:
	return _active.size()


func available_count() -> int:
	return _available.size()


func total_count() -> int:
	return _active.size() + _available.size()


## Debug snapshot. A healthy pool after minutes of play: total_count ==
## prewarm_count and dry_events == 0.
func get_stats() -> Dictionary:
	var snapshot := _stats.duplicate()
	snapshot["active"] = _active.size()
	snapshot["available"] = _available.size()
	snapshot["total"] = total_count()
	snapshot["prewarm_count"] = prewarm_count
	return snapshot


func _create() -> Node:
	if scene == null:
		return null
	var instance: Node = scene.instantiate()  # pool-ok: prewarm/GROW only, never steady state
	container.add_child(instance)
	if instance.has_method("deactivate"):
		instance.deactivate()
	return instance
