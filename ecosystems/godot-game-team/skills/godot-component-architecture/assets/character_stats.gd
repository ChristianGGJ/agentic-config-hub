## CharacterStats - data-only Resource that components read.
##
## TEMPLATE: copy to scripts/gd/data/character_stats.gd and create instances as
## .tres files under data/ (see context/project-structure-conventions.md).
##
## Why a Resource instead of exported values on each scene:
##   - One file tunes every instance of that character.
##   - Designers edit data without opening a scene or a script.
##   - Tests load a fixture .tres instead of building a scene.
##
## CAUTION (context/godot-engine-facts.md): resources are SHARED by default. Two
## actors with the same .tres share one instance. Data that must vary per instance
## is duplicated explicitly (duplicate()) or set resource_local_to_scene.
##
## Rules:
##   - Data only: no behavior that belongs to a component, no node references.
##   - Every field has a default so a fresh .tres is valid.
class_name CharacterStats
extends Resource

@export_group("Vitality")
@export var max_health: int = 10
@export var contact_damage: int = 0

@export_group("Movement")
@export var move_speed: float = 120.0
@export var acceleration: float = 900.0
@export var friction: float = 1200.0
@export var jump_velocity: float = -320.0

@export_group("Combat")
@export var attack_damage: int = 1
@export var attack_cooldown_sec: float = 0.35
@export var knockback_strength: float = 180.0

@export_group("Identity")
## Stable tag used in save data and analytics payloads. Never a display name.
@export var kind: StringName = &"unset"


## Returns true when the resource is filled in enough to be used. Components call
## this in their configuration warnings so a half-authored .tres is caught in the
## editor instead of at runtime.
func is_valid() -> bool:
	return max_health > 0 and move_speed > 0.0 and kind != &"unset"
