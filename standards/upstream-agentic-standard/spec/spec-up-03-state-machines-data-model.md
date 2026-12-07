# SPEC-UP-03: State Machines, Decision Tables & Logical Data Model

**Document:** `standards/upstream-agentic-standard/spec/spec-up-03-state-machines-data-model.md`
**Identifier:** `SPEC-UP-03`
**Version:** `1.0.0`
**Date:** `2026-12-07`
**Layer Covered:** `U3` (Formal State Machines, Decision Tables, and Logical Data Model)
**Evidence Mapping:** `[SRC-UP-07]`, `[SRC-UP-13]`, `[INT-UP-03]`, `[INT-UP-04]`

---

## 1. Purpose and RFC 2119 Conformance

This specification defines **Layer U3**: deterministic verification of entity lifecycles (Finite State Machines), combinatorial business logic (Decision Tables), and logical data/tenancy constraints prior to implementation.

---

## 2. Formal State Machine Rules (`state_machines[]`)

Every stateful entity or lifecycle modeled in `state_machines[]` MUST conform to `state-machine.schema.json` and pass all deterministic graph checks:

1. **Initial State Validity:** `initial_state` MUST exist in `states[]`.
2. **Graph Reachability (`FSM_UNREACHABLE_STATE`):** Every declared state in `states[]` MUST be reachable from `initial_state` via zero or more transitions in `transitions[]`.
3. **No Non-Terminal Dead Ends (`FSM_DEAD_END`):** Every state with `terminal: false` MUST have at least one outgoing transition in `transitions[]`.
4. **Transition Completeness (`FSM_TRANSITION_INCOMPLETE`):** Every transition (`TR-*`) MUST declare non-empty `from`, `to`, `event`, `guard`, `actor`, `permission`, `effects[]`, and `rule_ids[]`. Both `from` and `to` MUST exist in `states[]`.
5. **Multi-FSM Cascade Integrity (`FSM_CASCADE_INVALID`):** When a transition declares `cascade_target` (`fsm_id`, `event`), the target `fsm_id` and `event` MUST exist in the Design Package's `state_machines[]` (or declared external event contract), preventing silent cross-aggregate side effects.
6. **Prohibited Transitions Tested (`FSM_PROHIBITED_UNTESTED`):** Every entry in `prohibited_transitions[]` (`from`, `to`, `reason`, `negative_ac_id`) MUST map to an acceptance test (`AC-*`) with `kind: "illegal_transition"`, ensuring impossible business transitions are pinned by negative tests.

---

## 3. Decision Tables (`decision_tables[]`)

When business rules involve combinatorial conditions, tolerances, rounding, tax rules, or N:M matching cardinality (for example `CONI`/`CONE` partial vs. full reconciliation tolerances):
- Each table SHOULD declare `id` (`DT-*`), `rule_id` (`BR-*`), `inputs[]`, `rows[]` (condition combinations + expected outcome), and edge cases (`zero`, `partial`, `over_tolerance`, `negative`).

---

## 4. Logical Data Model & Multi-Tenancy

1. Every entity in `domain_data_model.entities[]` that stores persistent state MUST declare its logical `fields[]` (name, logical type, nullable, constraints) and cross-aggregate reference strategy (`LocalFK`, `TypedRef`, `Snapshot`, or `None`).
2. Under multi-tenant profiles (such as `enterprise-erp`), every `AggregateRoot` MUST declare `tenant_policy: "TenantAwareEntity"` (unless explicitly exempted by a documented `ADR-*` as a `GlobalCatalog`).
3. Every `InternalEntity` MUST declare `tenant_policy: "InheritedFromRoot"`.
4. Any schema change tagged `migration_class: "destructive_backfill_required"` MUST declare a pre-implementation `ADR-*` and automatically promotes the Design Package to at least Class `L` / `IRREVERSIBLE` gate scrutiny.
