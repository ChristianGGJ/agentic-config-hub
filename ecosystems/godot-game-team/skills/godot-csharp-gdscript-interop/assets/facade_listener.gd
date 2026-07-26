## GDScript side of the facade bridge.
##
## TEMPLATE: copy next to the actor or system that drives combat. Passes
## interop_boundary_scanner.py with zero findings.
##
## What this file demonstrates:
##   - The C# facade arrives by INJECTION (@export), never by get_node path.
##   - It is typed as Node, because GDScript cannot type a C# class.
##   - Signals are connected by their declared names; no string-based Call().
##   - Typed method calls cross the boundary once per event, never per frame.
##   - No conversion of BCL containers; only primitives cross.
extends Node

## The C# CombatFacade node. Typed as Node: GDScript cannot reference a C# type.
@export var combat_facade: Node

## Where damage numbers are shown. Injected, so this script does not know the tree.
@export var hud: Node

## Cached StringName tags (parse-time constants in GDScript, no per-frame cost).
const REASON_INVALID := &"invalid_target"


func _ready() -> void:
	if combat_facade == null:
		push_error("combat_facade must be assigned (the C# CombatFacade node)")
		return

	# Signals declared in C# with [Signal] are connected by their snake_case names.
	combat_facade.damage_resolved.connect(_on_damage_resolved)
	combat_facade.damage_rejected.connect(_on_damage_rejected)


func _get_configuration_warnings() -> PackedStringArray:
	var warnings: PackedStringArray = []
	if combat_facade == null:
		warnings.append("combat_facade is required: assign the CombatFacade node.")
	if hud == null:
		warnings.append("hud is required: assign the HUD that displays damage.")
	return warnings


## Called on a discrete gameplay event - ONE crossing per hit, not per frame.
func attack(target_id: int, raw_amount: int, armor: float) -> int:
	if combat_facade == null:
		return 0
	# Typed method call. No Call("resolve_damage", ...).
	return combat_facade.resolve_damage(target_id, raw_amount, armor)


func _on_damage_resolved(target_id: int, applied: int, is_critical: bool) -> void:
	if hud != null:
		hud.show_damage(target_id, applied, is_critical)
	# Global fact for HUD/audio/analytics that this script does not know about.
	EventBus.damage_dealt.emit(target_id, applied, 0, is_critical)


func _on_damage_rejected(target_id: int, reason: StringName) -> void:
	if reason == REASON_INVALID:
		push_warning("damage rejected for target %d: %s" % [target_id, reason])
