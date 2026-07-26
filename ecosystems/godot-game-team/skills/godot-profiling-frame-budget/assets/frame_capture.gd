## FrameCapture - records a frame capture that frame_budget_analyzer.py can read.
##
## TEMPLATE: copy to scripts/gd/debug/frame_capture.gd and add it to a debug scene
## (or an autoload guarded by OS.is_debug_build()). Writes a CSV to user://
## with one row per frame and the columns the analyzer expects.
##
## Protocol (context/performance-budgets.md):
##   - Capture in an EXPORTED build on the target tier, not in the editor.
##   - 60 seconds of worst-case representative gameplay.
##   - Same build settings, tier, scene, and seed for before/after comparisons.
##
## VERIFY before relying on it: the exact Performance monitor constant names for
## draw calls and objects in the installed Godot 4.5 build
## (context/godot-engine-facts.md, VERIFY list item 3).
extends Node

## Seconds to record. 60 is the protocol default.
@export var duration_sec: float = 60.0

## Output file. The analyzer accepts this CSV directly.
@export var output_path: String = "user://profiling/capture.csv"

## Start recording automatically when the scene loads.
@export var autostart: bool = false

var _recording: bool = false
var _elapsed: float = 0.0
var _frame_index: int = 0
var _rows: PackedStringArray = PackedStringArray()


func _ready() -> void:
	set_process(false)
	if autostart:
		start()


func start() -> void:
	if _recording:
		return
	_recording = true
	_elapsed = 0.0
	_frame_index = 0
	_rows = PackedStringArray()
	_rows.append("frame,total_ms,script_ms,physics_ms,render_cpu_ms,other_ms,draw_calls,nodes")
	set_process(true)


func stop() -> void:
	if not _recording:
		return
	_recording = false
	set_process(false)
	_write()


func _process(delta: float) -> void:
	if not _recording:
		return

	var total_ms: float = delta * 1000.0
	var script_ms: float = Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
	var physics_ms: float = Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
	var draw_calls: int = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	var nodes: int = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))

	# Render CPU is not exposed as a single monitor; the remainder of the frame
	# after script and physics is attributed to render CPU plus engine internals.
	# The split is an approximation - the in-editor profiler is the authority when
	# the numbers disagree, and that is stated in the handoff report.
	var remainder: float = maxf(0.0, total_ms - script_ms - physics_ms)
	var render_cpu_ms: float = remainder * 0.8
	var other_ms: float = remainder - render_cpu_ms

	# The row build below is this recorder's own observer cost: one formatted string
	# per frame, in a debug-only tool. It is declared rather than hidden, and it is
	# why a capture is only ever compared with another capture taken while the same
	# recorder was active.
	var row := "%d,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%d" % [_frame_index, total_ms, script_ms, physics_ms, render_cpu_ms, other_ms, draw_calls, nodes]  # pool-ok: debug recorder observer cost
	_rows.append(row)

	_frame_index += 1
	_elapsed += delta
	if _elapsed >= duration_sec:
		stop()


func _write() -> void:
	var dir_path := output_path.get_base_dir()
	if not DirAccess.dir_exists_absolute(dir_path):
		DirAccess.make_dir_recursive_absolute(dir_path)

	var file := FileAccess.open(output_path, FileAccess.WRITE)
	if file == null:
		push_error("FrameCapture: cannot write %s (error %d)" % [output_path, FileAccess.get_open_error()])
		return
	for row in _rows:
		file.store_line(row)
	file.flush()
	file = null
	print("FrameCapture: wrote %d frames to %s" % [_frame_index, output_path])
	print("Analyze with: python frame_budget_analyzer.py <file> --target-fps 60")
