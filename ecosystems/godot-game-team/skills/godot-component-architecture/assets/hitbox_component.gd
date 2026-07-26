## HitboxComponent - the area that DEALS hits.
##
## TEMPLATE: copy to scripts/gd/components/hitbox_component.gd. Add as an Area2D
## child of anything that can damage: a weapon swing, a projectile, a spike trap.
##
## Contract:
##   - Talks only to HurtboxComponent (a capability type), never to actor types.
##   - Reports outward with signals; the owner decides on hit stop, VFX, sound.
##   - Emits the global damage_dealt event so HUD/audio/analytics can react
##     without the hitbox knowing they exist (see the signal bus contract).
class_name HitboxComponent
extends Area2D

## Emitted for each hurtbox that accepted damage this activation.
signal hit_landed(target_id: int, applied: int)

## Emitted when the hitbox overlapped a hurtbox that rejected the hit.
signal hit_blocked(target_id: int)

## Damage per hit. Designers tune this per scene, or the owner overrides it at
## runtime through configure().
@export var damage: int = 1

## Id of the entity credited with the damage (0 = unattributed). Set by the
## spawner or the owning actor - never discovered by walking the tree.
@export var source_id: int = 0

## When true the hitbox damages each hurtbox at most once per activation, which
## is what a single swing or a single projectile should do.
@export var once_per_activation: bool = true

var _already_hit: Array[int] = []


func _ready() -> void:
	monitoring = false
	area_entered.connect(_on_area_entered)


func _get_configuration_warnings() -> PackedStringArray:
	var warnings: PackedStringArray = []
	if damage <= 0:
		warnings.append("damage should be > 0 for a hitbox.")
	var has_shape := false
	for child in get_children():
		if child is CollisionShape2D:
			has_shape = true
			break
	if not has_shape:
		warnings.append("add a CollisionShape2D child so the hitbox has an area.")
	return warnings


## Injected configuration, called by the owner right after spawn.
func configure(p_damage: int, p_source_id: int) -> void:
	damage = p_damage
	source_id = p_source_id


## Open the hitbox for one attack window.
func activate() -> void:
	_already_hit.clear()
	monitoring = true


## Close it. Always paired with activate() by the owning state or animation.
func deactivate() -> void:
	monitoring = false
	_already_hit.clear()


func _on_area_entered(area: Area2D) -> void:
	if area is not HurtboxComponent:
		return
	var hurtbox: HurtboxComponent = area
	var target_id: int = hurtbox.get_instance_id()
	if once_per_activation and _already_hit.has(target_id):
		return

	var direction: Vector2 = (hurtbox.global_position - global_position).normalized()
	var applied: int = hurtbox.receive_hit(damage, source_id, direction)
	if once_per_activation:
		_already_hit.append(target_id)

	if applied > 0:
		hit_landed.emit(target_id, applied)
		EventBus.damage_dealt.emit(target_id, applied, source_id, false)
	else:
		hit_blocked.emit(target_id)
