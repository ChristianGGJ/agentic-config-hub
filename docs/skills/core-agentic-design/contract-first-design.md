---
title: "Contract-First Design (SPEC-UP-04) - Core Agentic Design & Loop Safety"
description: "Use when defining contract-first REST/OpenAPI API operations, AsyncAPI domain event contracts, operational UI screen contracts with. Agent skill for Claude Code, Codex CLI, Gemini CLI, OpenClaw."
---

# Contract-First Design (SPEC-UP-04)

<div class="page-meta" markdown>
<span class="meta-badge">:material-robot: Core Agentic Design</span>
<span class="meta-badge">:material-identifier: `contract-first-design`</span>
<span class="meta-badge">:material-github: <a href="https://github.com/ChristianGGJ/agentic-config-hub/tree/main/skills/contract-first-design/SKILL.md">Source</a></span>
</div>

<div class="install-banner" markdown>
<span class="install-label">Install:</span> <code>claude /plugin install core-agentic-design</code>
</div>


## Overview

Contract-First Design governs **Layer U4 (Operational UX Screen Contracts)** and **Layer U5 (API
Operations, Event Contracts, Pre-Implementation ADRs, Operating Envelopes, and 100% Bidirectional
Traceability)** before downstream execution planning or coding begins. Multi-module applications
frequently break when workflows are forced into generic CRUD tables, UI mutations slip into
read-only cross-tenant views, frontend components diverge from the design system without review, or
APIs contradict state-machine guards.

This skill freezes typed API, event, and UI contracts in canonical JSON so deterministic `AI-DoR`
validation verifies parity across requirements, rules, state machines, and screens prior to handoff.

## When NOT to Use This Skill

- Performing initial brownfield discovery or logging `POR_DEFINIR` hot spots without grounded
  as-is evidence or domain ownership.
- Writing imperative backend controllers, database migrations, or frontend components before
  contracts pass deterministic `AI-DoR` checks.
- Emitting downstream execution work-item specs (`agentic/specs/*.md` or
  `planning/<engagement>/specs/HUB-*.md`). Under `SPEC-UP-05` (`AGENT-SPEC-BOUNDARY`), upstream
  contract packages feed downstream compilation (`business-review.md`, `technical-review.md`,
  `implementation-plan.md`, `ado-briefs/`, `adr-drafts/`), never `agentic/specs/`.

## Core Capabilities

### 1. Contract-First API Operations & OpenAPI Alignment (`api_operations[]`)

Every operation (`OP-*`, matching `^OP-[A-Z0-9-]+$`) in `contracts_and_ui.api_operations[]` MUST
declare all twelve canonical fields so OpenAPI specs and handlers derive directly from one contract:
- `id`: unique `OP-*` identifier
- `method`: `GET`, `POST`, `PUT`, `PATCH`, or `DELETE`
- `route`: concrete API route (must obey active profile constraints such as prohibiting `/cnd/`
  prefixes under multi-tenant ERP profiles -> `PROFILE_VIOLATION`)
- `mutating`: boolean (`false` for pure queries, `true` for state-changing commands)
- `command_or_query`: exact CQRS command or query name
- `permission`: explicit RBAC permission policy (mandatory non-empty when `mutating: true`)
- `req_ids[]` and `rule_ids[]`: governing `REQ-*` and `BR-*` identifiers
- `fsm_transition_ids[]`: bound `TR-*` transitions (empty `[]` for pure queries)
- `request_fields[]`, `response_fields[]`, and `error_codes[]`: typed contract fields and domain
  rejection codes

**FSM & Parity Rules (`CROSS_REF_CONTRADICTION`):**
- Any `OP-*` with non-empty `fsm_transition_ids[]` MUST declare `mutating: true` (`GET` or
  `mutating: false` bound to a transition fails `CROSS_REF_CONTRADICTION`).
- The operation's `rule_ids[]` MUST match the governing `rule_ids[]` of its bound FSM transitions.

### 2. AsyncAPI & Domain Event Contracts (`event_contracts[]`)

Every cross-aggregate domain or integration event (`EVT-*`, matching `^EVT-[A-Z0-9-]+$`) MUST
declare:
- `id`, `name`, and `producer_entity_id` (resolving to an `ENT-*` owned by the emitting context)
- `payload_fields[]` (explicit message schema fields, including tenant/correlation identifiers)
- `consumers[]` (explicit downstream bounded contexts or modules)

**Cascade Closure (`FSM_CASCADE_INVALID`):** Whenever a state-machine transition defines a
`cascade_target` pointing to an external/sibling module event, that event `name` MUST exist in
`contracts_and_ui.event_contracts[]`.

### 3. Operational UX Screen Contracts (`ux_screens[]`)

Every screen (`UI-*`, matching `^UI-[A-Z0-9-]+$`) MUST be specified as a structured JSON contract
rather than prose wireframes:
- **Justified Archetype:** Choose from the eight canonical archetypes (`crud_list`, `crud_admin`,
  `reconciliation_workbench`, `approval_inbox`, `wizard`, `master_detail`, `audited_viewer`,
  `dashboard`) and provide a concrete `archetype_rationale` explaining why the operational workflow
  requires that archetype instead of defaulting to CRUD.
- **Mandatory States (`mandatory_states[]`):** MUST declare `loading`, `empty`, `error`,
  `read_only`, `destructive_confirm` (required whenever any action has
  `confirmation_required: true`), and `aggregated_view_readonly` (required under multi-tenant
  profiles enforcing `require_aggregated_view_readonly_state: true`).
- **FSM & Permission-Gated Actions (`actions[]`):** Each action declares `id`, `label`, `mutating`,
  `operation_id` (existing `OP-*`), `allowed_fsm_states[]` (valid states when acting on a stateful
  entity), `permission`, `allowed_in_aggregated_view`, and optional `confirmation_required` and
  `pickers[]`.
- **Aggregated-View Multi-Tenant Guard (`UX_AGGREGATED_MUTATION_FORBIDDEN`):** When the active
  profile sets `forbid_mutating_in_aggregated_view: true`, every UI action with `mutating: true`
  MUST set `allowed_in_aggregated_view: false`.
- **Pickers & Form Validations:** Declare screen-level `pickers[]` (dependent lookups, tenant-scoped
  selectors) and `form_validations[]` (required inputs, cross-field constraints, tolerance caps).
- **Design System Gate (`UX_DESIGN_SYSTEM_GAP_UNGATED`):** Verify every component, layout, and
  token against the target project's `design-system.md`. Record `design_system_gap`:
  `{ "has_gap": bool, "proposal_required": bool, "notes": str }`. Whenever `has_gap` is `true`,
  `proposal_required` MUST be `true` (and consuming slices set
  `requires_design_change_proposal: true`) so a `design-change-proposal` runs before frontend work.

### 4. Pre-Impl ADRs (`adrs[]`) & Operating Envelope (`operating_envelope`)

- Author `ADR-*` (`^ADR-[A-Z0-9-]+$`) for cross-module contracts, destructive/backfill migrations,
  fiscal/accounting rules, `GlobalCatalog` exemptions, or new UX patterns, with `context`,
  `decision`, `alternatives[]` (at least 2 options including status quo), and `consequences[]`.
- For Class `L` and `IRREVERSIBLE` packages, define `operating_envelope` (`design_assumptions[]`,
  `out_of_envelope_signals[]`, `minimal_risk_condition`, and `fitness_patterns[]`).

### 5. Bidirectional Traceability & Boundary Enforcement

- Verify zero `ORPHAN_REFERENCE` across `REQ-*`, `BR-*`, `FL-*`, `ENT-*`, `OP-*`, `UI-*`, `AC-*`,
  `ADR-*`, and `TR-*`.
- Verify zero `TRACEABILITY_GAP`: every `REQ-*` and `BR-*` maps to at least one `OP-*` or `INV-*`
  and at least one `AC-*`.
- Enforce `AGENT-SPEC-BOUNDARY`: never generate `agentic/specs/*.md` or execution work-item specs.

## Workflow -- 5 Steps

1. **Define Contract-First API Operations:** Author `api_operations[]` (`OP-*`) with OpenAPI-ready
   methods, routes, explicit permissions, request/response fields, error codes, and FSM bindings.
2. **Define AsyncAPI Event Contracts:** Author `event_contracts[]` (`EVT-*`) for every cross-context
   event and confirm every external `FSM-*` cascade target resolves cleanly.
3. **Author Operational UX Screen Contracts:** Specify `ux_screens[]` (`UI-*`) with justified
   archetypes, mandatory states (`aggregated_view_readonly`, `destructive_confirm`), FSM/permission
   action guards (`allowed_in_aggregated_view: false` for mutations), pickers, validations, and
   `design-system.md` gap checks.
4. **Capture ADRs, Operating Envelope & Traceability:** Record required `adrs[]`, Class `L`/`IRREVERSIBLE`
   `operating_envelope`, and verify 100% bidirectional ID resolution (`REQ/BR -> OP/UI -> AC`).
5. **Audit & Package Contracts:** Populate `assets/contracts-ui.template.json`, verify zero `UX_*`,
   `CROSS_REF_CONTRADICTION`, `ORPHAN_REFERENCE`, or `TRACEABILITY_GAP` defects, and hand off
   without emitting `agentic/specs/`.

## References & Assets

- [Contracts and UX Guide](https://github.com/ChristianGGJ/agentic-config-hub/tree/main/skills/contract-first-design/references/contracts_and_ux_guide.md) - OpenAPI/AsyncAPI rules,
  8-archetype selection matrix, mandatory UI states, aggregated-view & design-system gates,
  traceability checks, and anti-pattern remediation.
- [Contracts and UI Template](https://github.com/ChristianGGJ/agentic-config-hub/tree/main/skills/contract-first-design/assets/contracts-ui.template.json) - Canonical JSON template aligned
  with `contracts-ui.schema.json` and `SPEC-UP-04`.

## Examples

### Example 1: Mutating Action Blocked in Aggregated View

```json
{
  "id": "ACT-APPROVE-ORDER",
  "label": "Approve Order",
  "mutating": true,
  "operation_id": "OP-ORDER-APPROVE",
  "allowed_fsm_states": ["Submitted"],
  "permission": "orders.approval.approve",
  "allowed_in_aggregated_view": false,
  "pickers": ["DepartmentCostCenterPicker"],
  "confirmation_required": false
}
```

### Example 2: Gated Design System Gap (`design-change-proposal` Trigger)

```json
"design_system_gap": {
  "has_gap": true,
  "proposal_required": true,
  "notes": "SplitAllocationDrawer pattern is missing from design-system.md; run design-change-proposal before frontend coding."
}
```

## Anti-Patterns to Avoid

- **Mutating action in aggregated view (`UX_AGGREGATED_MUTATION_FORBIDDEN`)** - setting
  `allowed_in_aggregated_view: true` on a `mutating: true` UI action or omitting
  `aggregated_view_readonly`.
- **Ungated design-system gap (`UX_DESIGN_SYSTEM_GAP_UNGATED`)** - setting
  `design_system_gap.has_gap: true` with `proposal_required: false`.
- **Contradictory operation-FSM binding (`CROSS_REF_CONTRADICTION`)** - linking a `GET` /
  `mutating: false` operation to an `fsm_transition_ids[]` entry or mismatching `rule_ids[]`.
- **Orphan or unverified contracts (`ORPHAN_REFERENCE`, `TRACEABILITY_GAP`)** - UI actions calling
  undeclared `OP-*` IDs or `REQ-*`/`BR-*` lacking downstream `OP-*` and `AC-*` coverage.
- **Emitting downstream specs (`AGENT-SPEC-BOUNDARY`)** - writing `agentic/specs/*.md` from an
  upstream design package instead of handing off canonical JSON for compilation.
