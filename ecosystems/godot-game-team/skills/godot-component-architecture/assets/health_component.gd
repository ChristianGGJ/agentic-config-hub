## HealthComponent - owns hit points and nothing else.
##
## TEMPLATE: copy to scripts/gd/components/health_component.gd and add it as a
## child of any actor that can be damaged. Passes component_contract_linter.py
## with zero findings.
##
## Contract:
##   - Reports outward with signals; never touches the actor's properties.
##   - Never reaches a sibling; the actor wires collaborators.
##   - Knows nothing about who owns it (no parent typing), so it is reusable by
##     the player, every enemy, and destructible props.
class_name HealthComponent
extends Node

signal health_changed(current: int, maximum: int)
signal damaged(amount: int, source_id: int)
signal healed(amount: int)
signal died(source_id: int)

## Optional stats resource. When assigned, max_health comes from it so designers
## tune one resource instead of every scene. Duplicate it per instance if the
## resource is shared (see context/godot-engine-facts.md: resources are shared).
@export var stats: CharacterStats

## Fallback when no stats resource is assigned.
@export var max_health: int = 10

## Ignore damage while true (invulnerability windows are driven by the actor).
@export var invulnerable: bool = false

var _current: int = 0
var _maximum: int = 0


func _ready() -> void:
	_maximum = stats.max_health if stats != null else max_health
	_current = _maximum
	health_changed.emit(_current, _maximum)


func _get_configuration_warnings() -> PackedStringArray:
	var warnings: PackedStringArray = []
	if stats == null and max_health <= 0:
		warnings.append("assign a CharacterStats resource or set max_health > 0.")
	return warnings


## Apply damage. Returns the amount actually applied (0 when ignored).
func take_damage(amount: int, source_id: int = 0) -> int:
	if amount <= 0 or invulnerable or _current <= 0:
		return 0
	var applied: int = mini(amount, _current)
	_current -= applied
	damaged.emit(applied, source_id)
	health_changed.emit(_current, _maximum)
	if _current == 0:
		died.emit(source_id)
	return applied


## Restore hit points. Never revives: a dead actor stays dead until the actor
## itself decides otherwise.
func heal(amount: int) -> int:
	if amount <= 0 or _current <= 0:
		return 0
	var applied: int = mini(amount, _maximum - _current)
	if applied == 0:
		return 0
	_current += applied
	healed.emit(applied)
	health_changed.emit(_current, _maximum)
	return applied


func is_alive() -> bool:
	return _current > 0


func get_current() -> int:
	return _current


func get_maximum() -> int:
	return _maximum


func get_ratio() -> float:
	return 0.0 if _maximum <= 0 else float(_current) / float(_maximum)
