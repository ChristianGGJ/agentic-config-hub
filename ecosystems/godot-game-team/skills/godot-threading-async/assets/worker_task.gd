## WorkerTask - the GDScript offload pattern, end to end.
##
## TEMPLATE: copy to scripts/gd/systems/<thing>_generator.gd and adapt.
## Passes thread_safety_linter.py with zero findings.
##
## The pattern (SKILL.md):
##   1. Main thread snapshots inputs into PLAIN DATA (no Node references).
##   2. The task computes and touches nothing from the tree.
##   3. The result is applied on the main thread through call_deferred.
##   4. Teardown waits for the task before the owner is freed.
##
## Every step is load-bearing: step 1 is what makes step 2 legal, and step 4 is
## what stops a thread from writing into a freed object.
class_name WorkerTask
extends Node

## Emitted on the MAIN thread after the result has been applied.
signal generation_finished(cell_count: int)

## Emitted on the MAIN thread if the task produced nothing usable.
signal generation_failed(reason: StringName)

@export var width: int = 128
@export var height: int = 128

## Deterministic seed: randomness inside a task is a finding (T8), so the seed is
## decided on the main thread and passed in.
@export var seed_value: int = 12345

var _task_id: int = -1
var _mutex := Mutex.new()
var _result: PackedInt32Array = PackedInt32Array()


## Start the background generation. Safe to call once per run; a second call while
## the first is running is refused rather than queued.
func start_generation() -> void:
	if _task_id != -1:
		push_warning("WorkerTask: generation already running; ignoring")
		return

	# STEP 1: snapshot inputs as plain data. No nodes, no resources.
	var snapshot := {
		"width": width,
		"height": height,
		"seed": seed_value,
	}

	# Keep the task id (T5): teardown must be able to wait for it.
	_task_id = WorkerThreadPool.add_task(_generate.bind(snapshot))


## STEP 2: runs OFF the main thread. Plain data in, plain data out.
## Forbidden here: get_node, get_tree, add_child, queue_free, signal emission,
## await, load(), randomness.
func _generate(snapshot: Dictionary) -> void:
	var w: int = snapshot["width"]
	var h: int = snapshot["height"]
	var state: int = snapshot["seed"]
	var cells := PackedInt32Array()
	cells.resize(w * h)

	# A deterministic LCG: same seed, same map, every run and every machine.
	for i in cells.size():
		state = (1103515245 * state + 12345) & 0x7FFFFFFF
		cells[i] = 1 if (state % 100) < 45 else 0

	_mutex.lock()
	_result = cells
	_mutex.unlock()

	# STEP 3: hop back to the main thread. Nothing else in this function may
	# touch the tree.
	call_deferred("_apply_result", w, h)


## Runs on the MAIN thread (called through call_deferred).
func _apply_result(w: int, h: int) -> void:
	_task_id = -1

	_mutex.lock()
	var cells := _result
	_mutex.unlock()

	if cells.is_empty():
		generation_failed.emit(&"empty_result")
		return

	# Safe here: this is the main thread, so tree access is legal.
	var filled := 0
	for value in cells:
		filled += value
	print("WorkerTask: generated %dx%d, %d filled cells" % [w, h, filled])
	generation_finished.emit(cells.size())


## STEP 4: never let a task outlive its owner (T5/T7).
func _exit_tree() -> void:
	if _task_id != -1:
		WorkerThreadPool.wait_for_task_completion(_task_id)
		_task_id = -1


func is_running() -> bool:
	return _task_id != -1
