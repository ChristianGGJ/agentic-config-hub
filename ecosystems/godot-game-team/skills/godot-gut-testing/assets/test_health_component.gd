## test_health_component.gd - the reference GUT test for this ecosystem.
##
## TEMPLATE: copy to tests/integration/test_<subject>.gd.
## Passes gut_suite_linter.py with zero findings.
##
## What it demonstrates:
##   - The component is instantiated ALONE: no actor, no level, no autoload. That
##     is the acceptance test for the component contract (see the component skill).
##   - Every test asserts something that can fail.
##   - Nodes go through add_child_autofree, so nothing leaks into the next test.
##   - Determinism: no randomness, no wall clock, no timers as deadlines.
##   - before_each / after_each own the shared setup and teardown.
##
## Traceability: the work-item id appears in this header so
## spec_traceability_matrix.py can link plan -> spec -> test.
## GDT-GPL-002 - HealthComponent and hurtbox
extends GutTest

var health: HealthComponent


func before_each() -> void:
	health = add_child_autofree(HealthComponent.new())
	health.max_health = 10
	health.stats = null
	health._ready()


func after_each() -> void:
	health = null


func test_starts_at_full_health() -> void:
	assert_eq(health.get_current(), 10, "a fresh component starts full")
	assert_eq(health.get_maximum(), 10)
	assert_true(health.is_alive())


func test_damage_reduces_health_and_emits_damaged() -> void:
	watch_signals(health)
	var applied := health.take_damage(3, 42)
	assert_eq(applied, 3, "returns the amount actually applied")
	assert_eq(health.get_current(), 7)
	assert_signal_emitted(health, "damaged")
	assert_signal_emitted_with_parameters(health, "damaged", [3, 42])


func test_damage_is_clamped_and_death_emits_once() -> void:
	watch_signals(health)
	var applied := health.take_damage(999, 0)
	assert_eq(applied, 10, "damage is clamped to remaining health")
	assert_eq(health.get_current(), 0)
	assert_false(health.is_alive())
	assert_signal_emit_count(health, "died", 1, "died fires exactly once")


func test_damage_after_death_is_ignored() -> void:
	health.take_damage(10, 0)
	watch_signals(health)
	var applied := health.take_damage(5, 0)
	assert_eq(applied, 0, "a dead component takes no further damage")
	assert_signal_not_emitted(health, "damaged")


func test_invulnerable_ignores_damage() -> void:
	health.invulnerable = true
	watch_signals(health)
	assert_eq(health.take_damage(4, 0), 0)
	assert_eq(health.get_current(), 10)
	assert_signal_not_emitted(health, "damaged")


func test_heal_never_exceeds_maximum_and_never_revives() -> void:
	health.take_damage(4, 0)
	assert_eq(health.heal(2), 2)
	assert_eq(health.get_current(), 8)
	assert_eq(health.heal(99), 2, "healing is clamped to the maximum")
	assert_eq(health.get_current(), 10)

	health.take_damage(10, 0)
	assert_eq(health.heal(5), 0, "healing never revives a dead component")
	assert_false(health.is_alive())


func test_ratio_is_safe_at_zero_maximum() -> void:
	var zeroed: HealthComponent = add_child_autofree(HealthComponent.new())
	zeroed.max_health = 0
	zeroed._ready()
	assert_eq(zeroed.get_ratio(), 0.0, "ratio must not divide by zero")
