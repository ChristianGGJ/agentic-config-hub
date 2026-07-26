@tool
## RoomMarker - a @tool node that draws its own extent in the editor.
##
## TEMPLATE: copy to addons/room_markers/room_marker.gd (registered as a custom
## type by plugin.gd). Passes tool_script_safety_linter.py with zero findings.
##
## What it demonstrates:
##   - Engine.is_editor_hint() guards separate authoring behavior from gameplay
##     behavior, so nothing gameplay-related runs while a designer edits (O1).
##   - _get_configuration_warnings() turns a misconfiguration into a yellow
##     triangle in the scene tree instead of a runtime failure (O9).
##   - No disk writes, no queue_free, no _process: the editor stays responsive
##     and authored content is never destroyed (O2, O4, O6).
class_name RoomMarker
extends Node2D

## Emitted at runtime when the player enters this room. Never emitted at edit time.
signal room_entered(room_id: StringName)

## Stable id used by the save system - a name, never a path.
@export var room_id: StringName = &"":
	set(value):
		room_id = value
		update_configuration_warnings()

## Radius of the room in pixels. Driven by the plugin's drag handle (undoable).
@export_range(8.0, 4096.0, 1.0) var room_extent: float = 128.0:
	set(value):
		room_extent = maxf(8.0, value)
		queue_redraw()

## Colour of the editor-only outline. Has no effect in a running game.
@export var editor_outline_color: Color = Color(0.2, 0.9, 1.0, 0.6)


func _ready() -> void:
	if Engine.is_editor_hint():
		# Editor: draw only. No timers, no signals, no gameplay side effects.
		queue_redraw()
		return

	# Runtime only.
	set_notify_transform(false)


func _draw() -> void:
	# The outline exists to help authoring; a shipped build never draws it.
	if not Engine.is_editor_hint():
		return
	draw_arc(Vector2.ZERO, room_extent, 0.0, TAU, 48, editor_outline_color, 2.0)
	draw_line(Vector2.ZERO, Vector2(room_extent, 0.0), editor_outline_color, 1.0)


func _get_configuration_warnings() -> PackedStringArray:
	var warnings: PackedStringArray = []
	if room_id == &"":
		warnings.append("room_id is required: the save system stores this id, not the node path.")
	if room_extent < 16.0:
		warnings.append("room_extent below 16 px is probably a mistake.")
	return warnings


## Read by the plugin to place its handle. Pure getter, safe at edit time.
func get_room_extent() -> float:
	return room_extent


## Written by the plugin through an undoable action. Never called per frame.
func set_room_extent(value: float) -> void:
	room_extent = value
	queue_redraw()


## Runtime API: called by the room detection area, guarded so it cannot fire
## while a designer is editing the scene.
func notify_player_entered() -> void:
	if Engine.is_editor_hint():
		return
	room_entered.emit(room_id)
