## HurtboxComponent - the area that RECEIVES hits.
##
## TEMPLATE: copy to scripts/gd/components/hurtbox_component.gd. Add as an Area2D
## child of a damageable actor, with a CollisionShape2D child.
##
## Contract:
##   - Receives its HealthComponent by injection (@export), never by lookup.
##   - Reports outward with a signal; the actor decides on reactions
##     (knockback, flash, state change).
##   - Knows nothing about the actor's type, so player and enemies share it.
class_name HurtboxComponent
extends Area2D

## Emitted after a hit is accepted and forwarded to health.
signal hit_received(amount: int, source_id: int, from_direction: Vector2)

## Emitted when a hit is rejected (invulnerable, dead, or on cooldown).
signal hit_ignored(amount: int, source_id: int)

## The health this hurtbox feeds. Injected by the actor scene.
@export var health: HealthComponent

## Seconds of immunity after accepting a hit. 0 disables the cooldown.
@export var hit_cooldown_sec: float = 0.0

var _cooldown_left: float = 0.0


func _ready() -> void:
	set_process(hit_cooldown_sec > 0.0)


func _get_configuration_warnings() -> PackedStringArray:
	var warnings: PackedStringArray = []
	if health == null:
		warnings.append("health is required: assign the actor's HealthComponent.")
	var has_shape := false
	for child in get_children():
		if child is CollisionShape2D:
			has_shape = true
			break
	if not has_shape:
		warnings.append("add a CollisionShape2D child so the hurtbox has an area.")
	return warnings


func _process(delta: float) -> void:
	if _cooldown_left > 0.0:
		_cooldown_left = maxf(0.0, _cooldown_left - delta)


## Called by a HitboxComponent that overlapped this hurtbox.
## Returns the damage actually applied so the attacker can react (hit stop, VFX).
func receive_hit(amount: int, source_id: int, from_direction: Vector2 = Vector2.ZERO) -> int:
	if health == null or _cooldown_left > 0.0 or not health.is_alive():
		hit_ignored.emit(amount, source_id)
		return 0

	var applied: int = health.take_damage(amount, source_id)
	if applied == 0:
		hit_ignored.emit(amount, source_id)
		return 0

	if hit_cooldown_sec > 0.0:
		_cooldown_left = hit_cooldown_sec
	hit_received.emit(applied, source_id, from_direction)
	return applied


func is_on_cooldown() -> bool:
	return _cooldown_left > 0.0
