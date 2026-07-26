## PoolableProjectile - a pooled instance implementing the full reset contract.
##
## TEMPLATE: copy to scripts/gd/actors/projectiles/poolable_projectile.gd and
## attach to the projectile scene served by a NodePool.
##
## The reset contract (see SKILL.md):
##   configure(...)  ONE call with every parameter; reads nothing from the world
##   activate()      enable processing, visibility, collision monitoring, lifetime
##   deactivate()    disable all of it and clear EVERY mutated field
##
## Why "every mutated field" matters: a field left over from the previous use
## produces a bug that only appears after reuse - a projectile that arrives
## pre-damaged, or one that dies instantly because its lifetime timer was not
## reset. Those are the hardest bugs in a pooled game to reproduce.
class_name PoolableProjectile
extends Area2D

signal hit_something(target_id: int)

@export var speed: float = 600.0
@export var lifetime_sec: float = 1.5

## Injected by the spawner; the projectile never looks the pool up.
var _release_callback: Callable = Callable()

var _direction: Vector2 = Vector2.ZERO
var _damage: int = 0
var _source_id: int = 0
var _time_left: float = 0.0
var _active: bool = false


func _ready() -> void:
	deactivate()
	area_entered.connect(_on_area_entered)


## ONE call with every parameter (composition-root pattern). No world access.
func configure(
	p_position: Vector2,
	p_direction: Vector2,
	p_damage: int,
	p_source_id: int,
	p_release_callback: Callable
) -> void:
	global_position = p_position
	_direction = p_direction.normalized()
	_damage = p_damage
	_source_id = p_source_id
	_release_callback = p_release_callback
	rotation = _direction.angle()


func activate() -> void:
	_time_left = lifetime_sec
	_active = true
	visible = true
	monitoring = true
	monitorable = true
	set_physics_process(true)


## Disable everything and clear EVERY mutated field. A deactivated instance stays
## in the tree and must cost nothing.
func deactivate() -> void:
	_active = false
	visible = false
	monitoring = false
	monitorable = false
	set_physics_process(false)

	_direction = Vector2.ZERO
	_damage = 0
	_source_id = 0
	_time_left = 0.0
	rotation = 0.0
	global_position = Vector2.ZERO


func _physics_process(delta: float) -> void:
	if not _active:
		return
	global_position += _direction * speed * delta
	_time_left -= delta
	if _time_left <= 0.0:
		_expire()


func _on_area_entered(area: Area2D) -> void:
	if not _active:
		return
	if area is not HurtboxComponent:
		return
	var hurtbox: HurtboxComponent = area
	var applied: int = hurtbox.receive_hit(_damage, _source_id, _direction)
	if applied > 0:
		hit_something.emit(hurtbox.get_instance_id())
	_expire()


## Release to the pool - NEVER queue_free() on a pooled instance.
func _expire() -> void:
	_active = false
	set_physics_process(false)
	if _release_callback.is_valid():
		_release_callback.call(self)
	else:
		# No pool attached (e.g. a standalone test scene): deactivate in place.
		deactivate()
