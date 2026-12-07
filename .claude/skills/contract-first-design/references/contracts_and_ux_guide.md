# Contract-First API, Event & Operational UX Guide (SPEC-UP-04)

This reference defines the normative design rules for **Layer U4 (Operational UX Screen
Contracts)** and **Layer U5 (API Operations, Event Contracts, Pre-Implementation ADRs, Operating
Envelopes, and Bidirectional Traceability)**.

---

## 1. Contract-First API Operations (`api_operations[]`)

Every endpoint or application handler exposed to a UI screen or sibling consumer MUST be defined in
`api_operations[]` before code generation or OpenAPI export.

### 1.1 Required Schema Structure (`^OP-[A-Z0-9-]+$`)

| Field | Contract Rule | Failure Mode if Violated |
|---|---|---|
| `id` | Unique `^OP-[A-Z0-9-]+$` across the Design Package | `SCHEMA_INVALID` / `ORPHAN_REFERENCE` |
| `method` | HTTP verb in `["GET", "POST", "PUT", "PATCH", "DELETE"]` | `SCHEMA_INVALID` |
| `route` | Non-empty route; must exclude profile-forbidden local prefixes (e.g., `/cnd/`) | `PROFILE_VIOLATION` |
| `mutating` | `false` only for pure reads; `true` for any write/state transition | `CROSS_REF_CONTRADICTION` |
| `command_or_query` | Exact CQRS Command or Query identifier (e.g., `ApproveOrderCommand`) | `SCHEMA_INVALID` |
| `permission` | Non-empty RBAC policy string; mandatory on all `mutating: true` operations | `PROFILE_VIOLATION` |
| `req_ids[]` / `rule_ids[]` | Existing `REQ-*` and `BR-*` IDs enforced by this operation | `ORPHAN_REFERENCE` / `TRACEABILITY_GAP` |
| `fsm_transition_ids[]` | Existing `TR-*` transitions executed; `[]` for pure queries | `CROSS_REF_CONTRADICTION` |
| `request_fields[]` / `response_fields[]` | Explicit typed input and output fields for OpenAPI DTO generation | `SCHEMA_INVALID` |
| `error_codes[]` | Explicit non-2xx business/guard/tenancy rejection codes | Operational ambiguity |

### 1.2 OpenAPI Readiness Rules

1. Never use `GET` for state-changing side effects or `mutating: true` operations.
2. When `fsm_transition_ids[]` is non-empty, `mutating` MUST be `true` and `rule_ids[]` MUST cover
   the governing business rules of the referenced transitions (`CROSS_REF_CONTRADICTION`).
3. Multi-tenant mutations MUST rely on authenticated tenant context or validated tenant claims,
   never unverified client-supplied tenant overrides across companies.

---

## 2. AsyncAPI & Domain Event Contracts (`event_contracts[]`)

Cross-aggregate reactions and sibling-module notifications MUST travel through explicit event
contracts (`^EVT-[A-Z0-9-]+$`):

1. **`producer_entity_id`**: MUST match an existing `ENT-*` inside the emitting bounded context.
2. **`name`**: PascalCase past-tense domain event name (e.g., `OrderApproved`,
   `IncomeReconciliationReversed`).
3. **`payload_fields[]`**: Include entity ID, tenant scope (`CompanyId` or `TenantId`), causal
   attributes, and `OccurredAt` timestamp; avoid dumping entire mutable entity graphs.
4. **`consumers[]`**: List every subscribing bounded context or read-model projector.
5. **External Cascade Closure (`FSM_CASCADE_INVALID`)**: If any `state_machines[].transitions[]`
   sets `cascade_target` to a sibling module FSM, `cascade_target.event` MUST match an entry in
   `event_contracts[].name`.

---

## 3. Operational UX Screen Contracts (`ux_screens[]`)

Operational software fails when complex workflows (reconciliations, multi-step approvals, wizards)
are collapsed into generic CRUD screens. Every screen (`^UI-[A-Z0-9-]+$`) binds UX behavior directly
to API contracts, FSM states, permissions, and design-system tokens.

### 3.1 Archetype Selection Decision Matrix

Choose the single `archetype` that matches the user's operational workflow and state it explicitly in
`archetype_rationale`:

| Archetype | When to Use | When NOT to Use |
|---|---|---|
| `crud_list` | Simple flat entity directory with filter/search/create | Multi-panel matching or multi-actor approvals |
| `crud_admin` | Master catalog/configuration administration | High-frequency operational workbenches |
| `reconciliation_workbench` | Side-by-side comparison/matching of two or more lists with live totals/tolerance | Single-record form edit |
| `approval_inbox` | Queue of pending items with state-gated approve/reject/return actions and audit notes | Unstructured read-only analytics |
| `wizard` | Sequential multi-step workflow with per-step validation before final submit | Single-screen flat form |
| `master_detail` | Parent header with tightly coupled editable child line items | Independent unrelated tables |
| `audited_viewer` | Immutable ledger, log, or posted fiscal document inspection with trace drill-down | Screens requiring inline edits |
| `dashboard` | Read-only KPIs, alerts, and navigation drill-downs across records | Direct transactional data entry |

### 3.2 Mandatory Screen States Matrix (`mandatory_states[]`)

Every screen contract MUST explicitly design and list applicable states in `mandatory_states[]`:

| State | Mandatory When | Behavioral Requirement |
|---|---|---|
| `loading` | Always | Skeleton/spinner feedback; prevent duplicate mutating submits while loading |
| `empty` | Always | Clear zero-data state explaining why nothing appears (filters vs no records) |
| `error` | Always | Recoverable retry banner or structured validation/API error mapping from `error_codes[]` |
| `read_only` | Always | Explicit non-editable mode when user lacks write permission or record is in terminal FSM state |
| `destructive_confirm` | Whenever any action sets `confirmation_required: true` | Modal/confirmation guard displaying target record summary and irreversible consequence |
| `aggregated_view_readonly` | Required under multi-tenant profiles (`require_aggregated_view_readonly_state: true`) | Banner indicating cross-company/aggregated view is active with all mutating controls disabled/hidden |

### 3.3 Action-Level FSM, Permission & Aggregated-View Guards

Each object in `actions[]` MUST bind cleanly to backend contracts and lifecycle rules:
- `operation_id`: MUST resolve to an existing `OP-*` in `api_operations[]` (`ORPHAN_REFERENCE`).
- `mutating`: MUST match the referenced `OP-*`'s `mutating` flag (`CROSS_REF_CONTRADICTION`).
- `allowed_fsm_states[]`: Non-empty list of valid FSM state names for stateful records (must exist
  in the entity's `state_machines[].states[]`).
- `permission`: Explicit RBAC policy matching the referenced `OP-*`.
- `allowed_in_aggregated_view`: **MUST be `false` whenever `mutating` is `true`** under profiles
  with `forbid_mutating_in_aggregated_view: true` (`UX_AGGREGATED_MUTATION_FORBIDDEN`). Non-mutating
  inspection/filter actions MAY set `allowed_in_aggregated_view: true`.
- `confirmation_required`: Set `true` for irreversible, reversing, canceling, or deleting actions,
  paired with `destructive_confirm` in `mandatory_states[]`.

### 3.4 Pickers, Dependencies & Form Validations

- **`pickers[]`** (on `actions[]` and top-level `ux_screens[]`): Enumerate searchable selectors,
  cascading parent-child dependencies (e.g., `CompanySelector -> BankAccountPicker`), and active-only
  filter rules.
- **`form_validations[]`**: List deterministic client-mirrored constraints (required fields, max
  lengths, non-negative amounts, tolerance bounds, mandatory reason text on rejections/reversals) so
  UX validation matches server `BR-*` rules without drift.

### 3.5 Design System Verification & `design-change-proposal` Gate

Before approving `ux_screens[]`, inspect the target repository's `design-system.md` (or component
catalog):
- **All patterns/tokens exist:** Set `design_system_gap`:
  `{ "has_gap": false, "proposal_required": false, "notes": "<cite existing tokens/components>" }`.
- **Any pattern/token is missing:** Set `design_system_gap`:
  `{ "has_gap": true, "proposal_required": true, "notes": "<missing pattern and needed tokens>" }`.
- Setting `has_gap: true` with `proposal_required: false` triggers `UX_DESIGN_SYSTEM_GAP_UNGATED`.
  Consuming implementation slices MUST also set `requires_design_change_proposal: true` so a
  `design-change-proposal` executes before frontend implementation.

---

## 4. Pre-Impl ADRs (`adrs[]`) & Operating Envelope (`operating_envelope`)

1. **ADRs (`^ADR-[A-Z0-9-]+$`):** Mandatory when a contract crosses bounded-context boundaries,
   requires `destructive_backfill_required`, alters fiscal/accounting rules, uses `GlobalCatalog`
   tenancy exemption, or introduces a new UX pattern. Each ADR MUST include at least **two**
   `alternatives[]` (including status quo).
2. **Operating Envelope (Class `L` and `IRREVERSIBLE`):**
   - `design_assumptions[]`: quantitative volume/concurrency/data assumptions (e.g., max rows per
     workbench filter).
   - `out_of_envelope_signals[]`: runtime telemetry thresholds indicating assumptions no longer hold.
   - `minimal_risk_condition`: deterministic safe fallback (e.g., halt batch action, preserve current
     FSM state, notify lead).
   - `fitness_patterns[]`: `{ "element": ..., "rationale": ..., "criterion": ... }` justifying major
     contract and architectural choices against the domain.

---

## 5. Normative Error Codes & Anti-Patterns

| Error Code / Guard | Trigger Condition | Remediation |
|---|---|---|
| `UX_AGGREGATED_MUTATION_FORBIDDEN` | Mutating UI action has `allowed_in_aggregated_view: true` or screen omits `aggregated_view_readonly` under tenant profile | Set `allowed_in_aggregated_view: false` on every mutating action and add `aggregated_view_readonly` to `mandatory_states[]` |
| `UX_DESIGN_SYSTEM_GAP_UNGATED` | `design_system_gap.has_gap: true` with `proposal_required: false` | Set `proposal_required: true`, document missing component in `notes`, and mark slice `requires_design_change_proposal: true` |
| `CROSS_REF_CONTRADICTION` | `mutating: false` op bound to `TR-*`, UI action `mutating` disagrees with `OP-*`, or mismatched `rule_ids[]` | Synchronize `mutating`, `permission`, `fsm_transition_ids[]`, and `rule_ids[]` across `FSM`, `OP`, and `UI` |
| `ORPHAN_REFERENCE` | UI `operation_id` or `OP-*` `req_ids`/`rule_ids`/`fsm_transition_ids` points to nonexistent ID | Declare the missing node or remove the stale ID reference |
| `TRACEABILITY_GAP` | `REQ-*` or `BR-*` lacks downstream `OP-*`/`INV-*` and `AC-*` coverage | Bind every requirement and rule to executable operations/invariants and acceptance criteria |
| `PROFILE_VIOLATION` | Missing `permission` on mutation or forbidden route prefix (e.g., `/cnd/`) | Supply explicit RBAC permission and move API route to allowed prefix (e.g., `/erp/`) |
| `AGENT-SPEC-BOUNDARY` | Upstream design tool emits `agentic/specs/*.md` or execution work-item specs | Emit canonical JSON only; let downstream orchestrator derive execution specs after `AI-DoR` |

---

## 6. Pre-Handoff Verification Checklist

- [ ] Every `OP-*` defines all 12 required schema fields, explicit `permission` on mutations, and
      compliant route prefixes.
- [ ] Every `OP-*` bound to `TR-*` has `mutating: true` and matching `rule_ids[]`
      (`CROSS_REF_CONTRADICTION`).
- [ ] Every cross-module FSM `cascade_target` matches a declared `EVT-*` `name`.
- [ ] Every `UI-*` justifies its `archetype` and declares `loading`, `empty`, `error`, `read_only`,
      `destructive_confirm` (when confirmations exist), and `aggregated_view_readonly`.
- [ ] Every mutating UI action sets `allowed_in_aggregated_view: false`
      (`UX_AGGREGATED_MUTATION_FORBIDDEN`).
- [ ] Every `design_system_gap.has_gap: true` sets `proposal_required: true`
      (`UX_DESIGN_SYSTEM_GAP_UNGATED`).
- [ ] Zero `ORPHAN_REFERENCE`, zero `TRACEABILITY_GAP`, and zero emitted `agentic/specs/*.md` files.
