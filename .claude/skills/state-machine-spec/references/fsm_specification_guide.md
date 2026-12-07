# Formal Finite State Machine & Decision Table Guide (SPEC-UP-03)

This reference provides the engineering standards for **Layer U3**: deterministic finite state
machines (`state_machines[]`), multi-FSM cascades, prohibited transition coverage, and combinatorial
decision tables (`decision_tables[]`).

---

## 1. When an Entity Needs a Formal FSM

Create an `FSM-*` entry whenever an entity has:
- **Sequential lifecycle states** where operations depend on current status (e.g., `Draft`,
  `Submitted`, `Approved`, `Posted`, `Reversed`).
- **Role- or permission-gated transitions** (who may submit vs approve vs reverse).
- **Irreversible or terminal milestones** after which edits are forbidden.
- **Cross-aggregate cascades** triggered upon entering or leaving a state.

Simple configuration flags or static reference catalogs do NOT need an FSM.

---

## 2. State Set Design & Reachability Invariants

### 2.1 Minimal, Orthogonal States

- Model genuine domain lifecycle phases, never UI loading spinners or technical job statuses.
- Keep state names concise `PascalCase` or `snake_case` terms consistent with Ubiquitous Language
  (e.g., `Proposed`, `Approved`, `Rejected`, `Reversed`).
- Set `"terminal": true` ONLY on true sink states where no further business transitions exist.

### 2.2 Graph Checks Performed by `AI-DoR`

1. **Initial State Membership:** `initial_state` MUST match one `states[].name`.
2. **BFS Reachability (`FSM_UNREACHABLE_STATE`):** Starting from `initial_state`, breadth-first
   search over `(from -> to)` in `transitions[]` MUST visit 100% of `states[]`.
3. **Out-Degree Check (`FSM_DEAD_END`):** Every state with `"terminal": false` MUST have at least
   one transition where `tr.from == state.name`.
4. **No Implicit Transitions:** Self-loops or rollback transitions must be explicitly declared in
   `transitions[]`; otherwise they are treated as unauthorized.

---

## 3. Transition Completeness (`FSM_TRANSITION_INCOMPLETE`)

Every object in `transitions[]` MUST populate all nine required attributes with meaningful,
non-whitespace values:

| Field | Rule | Good Example | Bad Example |
|---|---|---|---|
| `id` | Unique `^TR-[0-9]+$` across package | `"TR-001"` | `"T1"` |
| `from` / `to` | Both exist in `states[]` | `"Proposed"` -> `"Approved"` | `"Pending"` (not in `states[]`) |
| `event` | Domain command or trigger name | `"ApproveMatch"` | `""` |
| `guard` | Boolean business predicate evaluated before mutation | `"amount_delta <= tolerance AND approver_id != submitter_id"` | `""` or `"none"` |
| `actor` | Closed actor role allowed to trigger | `"FinanceApprover"` | `""` or `"Anyone"` |
| `permission` | Exact RBAC permission code | `"treasury.reconciliation.approve"` | `""` |
| `effects` | Non-empty list of deterministic state/event outcomes | `["Set approved_at", "Emit MatchApproved"]` | `[]` |
| `rule_ids` | Non-empty list of governing `BR-*` IDs | `["BR-001", "BR-002"]` | `[]` |

---

## 4. Multi-FSM Cascades (`FSM_CASCADE_INVALID`)

When transition `TR-*` triggers an automatic transition in another FSM or emits a domain event
consumed downstream, declare `cascade_target`:

```json
"cascade_target": {
  "fsm_id": "FSM-SETTLEMENT-BATCH",
  "event": "MarkLineCleared"
}
```

Validation rules:
- If `cascade_target` is `null` or omitted, no cross-FSM cascade is assumed.
- If `cascade_target.fsm_id` matches an FSM in the same package's `state_machines[]`, `event` MUST
  match at least one `transitions[].event` inside that target FSM.
- If `cascade_target.fsm_id` refers to an external or sibling module FSM not declared locally,
  `cascade_target.event` MUST match a declared `name` in `contracts_and_ui.event_contracts[]`.
- Avoid circular cascades (`FSM-A -> FSM-B -> FSM-A`) unless an explicit idempotency guard breaks
  re-entry.

---

## 5. Prohibited Transitions & Negative ACs (`FSM_PROHIBITED_UNTESTED`)

Systematic adversarial checks prevent accidental bypass paths:

| Prohibited Category | What to Include | Required `AC-*` `kind` |
|---|---|---|
| **Terminal resurrection** | Every `terminal: true` state -> non-terminal active states | `"illegal_transition"` |
| **Skip-stage shortcut** | `initial_state` -> post-approval states bypassing review | `"illegal_transition"` |
| **Invalid reversal** | Pre-approval states -> `Reversed` / `Refunded` | `"illegal_transition"` |
| **Duplicate terminal exit** | `Approved -> Approved` or `Posted -> Posted` when non-idempotent | `"illegal_transition"` |

Each entry in `prohibited_transitions[]` MUST declare:
- `from`: source state name
- `to`: forbidden target state name
- `reason`: explicit business invariant explaining why the transition is illegal
- `negative_ac_id`: ID (`AC-*`) of an acceptance criterion whose `kind` equals `"illegal_transition"`

---

## 6. Combinatorial Decision Tables (`decision_tables[]`)

Use `decision_tables[]` whenever prose rules mask combinatorial edge cases -- such as reconciliation
tolerances, partial settlement matching, multi-tax rounding, or tiered approvals:

1. Declare `id` (`^DT-[0-9]+$`), `rule_id` (existing `BR-*`), `inputs[]`, and `rows[]`.
2. Always include explicit rows for the **four canonical edge-case classes**:
   - `zero`: zero amount / zero lines / empty set
   - `partial`: subset or partial amount matching (`1:N` / `N:M`)
   - `over_tolerance`: delta strictly exceeding allowed threshold (must reject or route to exception)
   - `negative`: negative or inverted sign values (must reject unless credit-memo rule explicitly permits)

---

## 7. Pre-Handoff FSM Audit Checklist

- [ ] `initial_state` exists in `states[]`.
- [ ] All states are reachable from `initial_state` (`FSM_UNREACHABLE_STATE`).
- [ ] Every state with `terminal: false` has >= 1 outgoing transition (`FSM_DEAD_END`).
- [ ] Every `TR-*` has non-empty `from`, `to`, `event`, `guard`, `actor`, `permission`,
      `effects[]`, and `rule_ids[]` (`FSM_TRANSITION_INCOMPLETE`).
- [ ] Every `cascade_target` resolves to a target FSM event or declared event contract
      (`FSM_CASCADE_INVALID`).
- [ ] Every `prohibited_transitions[]` entry maps to an `AC-*` with `kind: "illegal_transition"`
      (`FSM_PROHIBITED_UNTESTED`).
- [ ] Every mutating API operation bound to `TR-*` sets `mutating: true` and matches `rule_ids[]`
      (`CROSS_REF_CONTRADICTION`).
