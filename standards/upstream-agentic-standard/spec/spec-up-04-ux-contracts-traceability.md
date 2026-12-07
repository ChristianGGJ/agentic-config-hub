# SPEC-UP-04: Operational UX Contracts, API/Event Contracts & Traceability

**Document:** `standards/upstream-agentic-standard/spec/spec-up-04-ux-contracts-traceability.md`
**Identifier:** `SPEC-UP-04`
**Version:** `1.0.0`
**Date:** `2026-12-07`
**Layers Covered:** `U4` (Operational UX Screen Contracts) & `U5` (API/Event Contracts, Pre-Impl ADRs, Operating Envelope, Traceability)
**Evidence Mapping:** `[SRC-UP-09]`, `[SRC-UP-10]`, `[SRC-UP-15]`, `[SRC-UP-16]`, `[SRC-UP-17]`, `[SRC-UP-18]`, `[INT-UP-03]`, `[INT-UP-04]`

---

## 1. Purpose and RFC 2119 Conformance

This specification defines **Layers U4 and U5**: structured functional screen contracts (preventing non-CRUD workflows from being squeezed into CRUD templates), immutable API/event contracts, pre-implementation ADRs, Operating Envelopes, and 100% bidirectional traceability.

---

## 2. Layer U4 -- Operational UX Screen Contracts (`contracts_and_ui.ux_screens[]`)

1. Every UI screen in `ux_screens[]` MUST declare:
   - `id` (`UI-*`), `route`,
   - `archetype` (`crud_list`, `crud_admin`, `reconciliation_workbench`, `approval_inbox`, `wizard`, `master_detail`, `audited_viewer`, `dashboard`),
   - `archetype_rationale` (explicit justification why the archetype fits operational usage),
   - `mandatory_states[]`: MUST include `loading`, `empty`, `error`, `read_only`, `destructive_confirm` (when any screen action sets `confirmation_required: true`), and `aggregated_view_readonly` (under multi-tenant profiles),
   - `actions[]`: each UI action MUST declare `id`, `label`, `mutating`, `operation_id`, `allowed_fsm_states[]`, `permission`, and `allowed_in_aggregated_view`, and SHOULD declare `confirmation_required` (default `false`) and `pickers[]` when applicable,
   - `design_system_gap`: object `{ "has_gap": bool, "proposal_required": bool, "notes": str }`.
   Every UI screen SHOULD also declare top-level `pickers[]` and `form_validations[]` when inputs or pickers apply.
2. **Aggregated-View Multi-Tenant Defense:** When a domain profile sets `forbid_mutating_in_aggregated_view: true`, any screen action with `mutating: true` MUST set `allowed_in_aggregated_view: false` (`UX_AGGREGATED_MUTATION_FORBIDDEN`).
3. **Contract & FSM Consistency:** Every screen action MUST reference an existing `operation_id` (`OP-*`), valid `allowed_fsm_states[]` (for stateful entities), and an explicit `permission`.
4. **Design System Gate:** When `design_system_gap.has_gap` is `true`, `design_system_gap.proposal_required` MUST be `true` (`UX_DESIGN_SYSTEM_GAP_UNGATED`) so the downstream workflow triggers a `design-change-proposal` before frontend coding.

---

## 3. Layer U5 -- API, Events, ADRs & Operating Envelope

1. **Contract-First API Operations (`api_operations[]`):** Every operation (`OP-*`) MUST declare `id`, `method`, `route`, `mutating`, `command_or_query`, `permission` (mandatory when `mutating: true`), `req_ids[]`, `rule_ids[]`, `fsm_transition_ids[]`, `request_fields[]`, `response_fields[]`, and `error_codes[]`.
2. **Event Contracts (`event_contracts[]`):** Every domain event (`EVT-*`) emitted across aggregates MUST declare `id`, `name`, `producer_entity_id`, `payload_fields[]`, and `consumers[]`.
3. **Pre-Implementation ADRs (`adrs[]`):** Decisions touching cross-module boundaries, destructive migrations, fiscal/accounting rules, or new UX patterns MUST declare an `ADR-*` entry with context, decision, alternatives considered (minimum 2 including status quo), and consequences.
4. **Operating Envelope & Grimm ODD Fitness (`operating_envelope`):** Class `L` and `IRREVERSIBLE` packages MUST declare `design_assumptions[]`, `out_of_envelope_signals[]`, `minimal_risk_condition`, and `fitness_patterns[]` (with `rationale` per major design element).

---

## 4. 100% Bidirectional Traceability & Contradiction Prevention

1. Every ID reference across `req_ids`, `rule_ids`, `flow_ids`, `entity_ids`, `operation_ids`, `screen_ids`, `ac_ids`, `adr_ids`, and `fsm_transition_ids` MUST resolve to a declared node (`ORPHAN_REFERENCE`).
2. Conflicting bindings between two nodes (for example, an operation marked `mutating: false` bound to an FSM transition, or a rule `BR-*` bound to an `OP-*` whose `fsm_transition_ids` reference a different/contradictory rule set, or superseded/conflicting operation bindings) MUST fail validation (`CROSS_REF_CONTRADICTION`).
3. Every `REQ-*` and `BR-*` MUST map to at least one `OP-*` or `INV-*` and at least one `AC-*` (`TRACEABILITY_GAP`).
