## Composition root - creates instances and INJECTS their dependencies.
##
## TEMPLATE: copy to scripts/gd/systems/<thing>_spawner.gd and adapt.
##
## The pattern: the spawned object never reaches for what it needs. This root is
## the only node that knows both sides, and it hands everything over in ONE call
## (configure) immediately after acquiring the instance. That is constructor
## injection expressed in engine terms, and it is what makes pooling and
## standalone tests possible.
##
## Rules:
##   1. All dependencies of the spawned object arrive through configure(...).
##   2. configure(...) validates its arguments; the object never guesses.
##   3. During physics processing, tree mutation is deferred (see
##      context/godot-engine-facts.md).
##   4. The spawned object emits events; the root does not poll it.
class_name ProjectileSpawner
extends Node2D

## The scene to spawn. Injected in the editor, not loaded by path at runtime.
@export var projectile_scene: PackedScene

## Optional pool. When null, instances are created directly - acceptable outside
## steady-state gameplay only (see context/performance-budgets.md).
@export var pool: Node

## Where projectiles are parented. Injected so the root does not assume the tree
## shape (a coupling defect: rule C9).
@export var projectile_container: Node2D


func _ready() -> void:
	assert(projectile_scene != null, "projectile_scene must be assigned")
	assert(projectile_container != null, "projectile_container must be assigned")


## Spawn one configured projectile. Safe to call from a physics callback.
func spawn(origin: Vector2, direction: Vector2, damage: int, source_id: int) -> void:
	if direction.is_zero_approx():
		push_error("spawn() called with a zero direction; ignoring")
		return

	var projectile: Node2D = _acquire()
	if projectile == null:
		return

	# ONE call, every dependency: no lookups inside the projectile.
	projectile.configure(origin, direction.normalized(), damage, source_id, _release)

	# Tree mutation during physics must be deferred.
	projectile_container.call_deferred("add_child", projectile)


func _acquire() -> Node2D:
	if pool != null:
		return pool.acquire(projectile_scene)
	return projectile_scene.instantiate() as Node2D  # pool-ok: documented no-pool fallback, not steady state


## Handed to the projectile so it can return itself without knowing the pool.
func _release(projectile: Node2D) -> void:
	if pool != null:
		pool.release(projectile)
	else:
		projectile.queue_free()
