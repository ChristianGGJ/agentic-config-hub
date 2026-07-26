@tool
## Room marker plugin - the reference EditorPlugin for this ecosystem.
##
## TEMPLATE: copy to addons/room_markers/plugin.gd together with plugin.cfg.
## Passes tool_script_safety_linter.py with zero findings.
##
## What it demonstrates (context/tooling-editor-facts.md):
##   U1-U5  every edit-time mutation goes through EditorUndoRedoManager, one
##          action per user gesture, with an exact undo branch
##   O5     everything registered in _enter_tree() is removed in _exit_tree()
##   gizmos 2D handles drawn on the viewport overlay, hit-tested in pixel space
##   no disk writes at edit time, no queue_free of edited content, no _process
extends EditorPlugin

const HANDLE_RADIUS_PX := 6.0
const MARKER_TYPE_NAME := "RoomMarker"

var _edited_marker: Node2D = null
var _dragging := false


func _enter_tree() -> void:
	# Registration: every add_* here has its remove_* in _exit_tree().
	add_custom_type(
		MARKER_TYPE_NAME,
		"Node2D",
		preload("res://addons/room_markers/room_marker.gd"),
		preload("res://addons/room_markers/icon.svg")
	)


func _exit_tree() -> void:
	# Teardown: a plugin that leaks a custom type corrupts the editor session.
	remove_custom_type(MARKER_TYPE_NAME)
	_edited_marker = null
	_dragging = false


func _handles(object: Object) -> bool:
	return object is Node2D and object.has_method("get_room_extent")


func _edit(object: Object) -> void:
	_edited_marker = object as Node2D
	_dragging = false
	update_overlays()


func _make_visible(visible: bool) -> void:
	if not visible:
		_edited_marker = null
		_dragging = false
		update_overlays()


## Draw the handle on the 2D viewport overlay. Transforms are recomputed every
## draw; caching them across frames is how gizmos end up offset after a zoom.
func _forward_canvas_draw_over_viewport(overlay: Control) -> void:
	if _edited_marker == null or not is_instance_valid(_edited_marker):
		return

	var handle_pos := _handle_screen_position(overlay)
	overlay.draw_circle(handle_pos, HANDLE_RADIUS_PX, Color(1.0, 0.8, 0.2, 0.9))
	overlay.draw_arc(handle_pos, HANDLE_RADIUS_PX + 2.0, 0.0, TAU, 24, Color(0, 0, 0, 0.6), 1.0)


func _forward_canvas_gui_input(event: InputEvent) -> bool:
	if _edited_marker == null or not is_instance_valid(_edited_marker):
		return false

	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_dragging = _is_over_handle(event.position)
			return _dragging
		if _dragging:
			# One undo action per gesture (U5): the drag commits on release, not
			# once per motion event.
			_commit_extent(_extent_from_screen(event.position))
			_dragging = false
			return true

	if event is InputEventMouseMotion and _dragging:
		# Live preview only - no data change until the gesture ends.
		update_overlays()
		return true

	return false


## The only place this plugin changes data. Undoable by construction.
func _commit_extent(new_extent: float) -> void:
	if _edited_marker == null:
		return
	var previous: float = _edited_marker.get_room_extent()
	if is_equal_approx(previous, new_extent):
		return

	var undo_redo := get_undo_redo()
	undo_redo.create_action("Resize room marker")
	undo_redo.add_do_method(_edited_marker, "set_room_extent", new_extent)
	undo_redo.add_undo_method(_edited_marker, "set_room_extent", previous)
	undo_redo.add_do_method(self, "update_overlays")
	undo_redo.add_undo_method(self, "update_overlays")
	undo_redo.commit_action()


func _handle_screen_position(overlay: Control) -> Vector2:
	var xform := _edited_marker.get_viewport_transform() * _edited_marker.get_canvas_transform()
	var local_handle := Vector2(_edited_marker.get_room_extent(), 0.0)
	return xform * (_edited_marker.global_position + local_handle) - overlay.global_position


func _extent_from_screen(screen_pos: Vector2) -> float:
	var xform := _edited_marker.get_viewport_transform() * _edited_marker.get_canvas_transform()
	var world_pos: Vector2 = xform.affine_inverse() * screen_pos
	return maxf(8.0, (world_pos - _edited_marker.global_position).length())


func _is_over_handle(screen_pos: Vector2) -> bool:
	var handle := _handle_screen_position(get_editor_interface().get_editor_viewport_2d())
	return screen_pos.distance_to(handle) <= HANDLE_RADIUS_PX + 4.0
