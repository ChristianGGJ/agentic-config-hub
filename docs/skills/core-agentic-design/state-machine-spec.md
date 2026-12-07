---
title: "State Machine Spec (SPEC-UP-03) - Core Agentic Design & Loop Safety"
description: "Use when specifying deterministic finite state machines, guarded lifecycle transitions, multi-FSM event cascades, prohibited transitions mapped to. Agent skill for Claude Code, Codex CLI, Gemini CLI, OpenClaw."
---

# State Machine Spec (SPEC-UP-03)

<div class="page-meta" markdown>
<span class="meta-badge">:material-robot: Core Agentic Design</span>
<span class="meta-badge">:material-identifier: `state-machine-spec`</span>
<span class="meta-badge">:material-github: <a href="https://github.com/ChristianGGJ/agentic-config-hub/tree/main/skills/state-machine-spec/SKILL.md">Source</a></span>
</div>

<div class="install-banner" markdown>
<span class="install-label">Install:</span> <code>claude /plugin install core-agentic-design</code>
</div>


## Overview

State Machine Spec governs **Layer U3: Formal Finite State Machines, Decision Tables, and Logical
Lifecycle Verification** before downstream implementation begins. Stateful domain entities rarely fail
on the happy path; they fail on missing permission guards, silent cross-aggregate side effects,
unreachable states, dead ends, or untested illegal transitions (such as reversing an already
closed record).

This skill requires every stateful entity lifecycle to pass deterministic graph, guard, cascade, and
negative-test verification before contracts or code are frozen.

## When NOT to Use This Skill

- Gathering initial brownfield inventory or triaging work class before knowing which entities have
  stateful lifecycles.
- Modeling pure immutable value objects or stateless catalog lookups with no lifecycle transitions.
- Writing imperative application service code or database migration scripts directly.

## Core Capabilities

### 1. Formal FSM Graph Structure (`state_machines[]`)

Every stateful aggregate or entity modeled in `state_machines[]` declares:
- `id`: unique FSM identifier matching `^FSM-[A-Z0-9-]+$`
- `entity_id`: target entity identifier matching `^ENT-[A-Z0-9-]+$`
- `initial_state`: starting state name (MUST exist in `states[]`)
- `states[]`: non-empty array of `{ "name": string, "terminal": boolean }`
- `transitions[]`: array of guarded transitions (`TR-001`, ...)
- `prohibited_transitions[]`: mandatory array of forbidden state pairs mapped to negative tests

### 2. Deterministic Graph & Completeness Rules (5 `FSM_*` Invariants)

Every FSM MUST satisfy all five deterministic checks before passing `AI-DoR`:

| Error Code | Normative Rule |
|---|---|
| `FSM_UNREACHABLE_STATE` | Every declared state in `states[]` MUST be reachable from `initial_state` via zero or more transitions in `transitions[]`. |
| `FSM_DEAD_END` | Every state with `terminal: false` MUST have at least one outgoing transition in `transitions[]`. |
| `FSM_TRANSITION_INCOMPLETE` | Every transition (`TR-*`) MUST declare non-empty `from`, `to`, `event`, `guard`, `actor`, `permission`, non-empty `effects[]`, and non-empty `rule_ids[]`. Both `from` and `to` MUST exist in `states[]`. |
| `FSM_CASCADE_INVALID` | Any non-null `cascade_target` (`{ "fsm_id": ..., "event": ... }`) MUST resolve either to an existing transition `event` in the target local `fsm_id`, or to a declared `event_contracts[]` event name. |
| `FSM_PROHIBITED_UNTESTED` | Every entry in `prohibited_transitions[]` (`from`, `to`, `reason`, `negative_ac_id`) MUST resolve to a declared `AC-*` entry with `kind: "illegal_transition"`. |

### 3. Prohibited Transitions & Negative Acceptance Testing

Do not leave impossible state jumps implicit. Explicitly enumerate forbidden transitions -- especially:
- Any exit out of a `terminal: true` state (e.g., `Rejected -> Approved`, `Reversed -> Approved`)
- Skipping mandatory review steps (e.g., `Draft -> Posted` skipping `Approved`)
- Reversing un-committed states (e.g., `Proposed -> Reversed`)

Map each entry in `prohibited_transitions[]` via `negative_ac_id` to an `AC-*` with
`kind: "illegal_transition"` so automated test suites pin every impossible business transition.

### 4. Combinatorial Decision Tables (`decision_tables[]`)

When business rules involve combinatorial conditions, matching cardinality (`1:1`, `1:N`, `N:M`),
tolerances, rounding, or tax/fee thresholds, model them in `decision_tables[]`:
- `id`: `^DT-[0-9]+$`
- `rule_id`: linked `BR-*` business rule identifier
- `inputs[]`: ordered list of evaluated condition inputs
- `rows[]`: deterministic truth/condition rows specifying inputs, expected outcome, and mandatory
  boundary cases (`zero`, `partial`, `within_tolerance`, `over_tolerance`, `negative`)

### 5. Cross-Reference Parity with API Operations & UI Actions

When an FSM transition (`TR-*`) is invoked through an API operation (`OP-*`) or UI action:
- The binding `OP-*` MUST declare `mutating: true` (a `GET` or `mutating: false` operation binding
  `fsm_transition_ids` triggers `CROSS_REF_CONTRADICTION`).
- The operation's `rule_ids[]` MUST match the union of `rule_ids[]` on its bound transitions.
- Every UI action `allowed_fsm_states[]` MUST name states that exist in `states[]`.

## Workflow -- 5 Steps

1. **Select Stateful Entities:** Identify every `ENT-*` whose business lifecycle enforces distinct
   operational states, permissions per transition, or terminal locks.
2. **Define Initial & Terminal States:** Enumerate minimal non-overlapping `states[]`, designate
   `initial_state`, and mark true end states `terminal: true`.
3. **Specify Complete Guarded Transitions & Cascades:** Author `TR-*` entries with explicit `guard`,
   `actor`, `permission`, `effects[]`, `rule_ids[]`, and validated `cascade_target` links.
4. **Pin Prohibited Transitions & Decision Tables:** Enumerate `prohibited_transitions[]` with
   `negative_ac_id` (`kind: "illegal_transition"`) and author `decision_tables[]` for tolerance or
   combinatorial rules.
5. **Audit Graph & Parity:** Verify reachability from `initial_state`, out-degree >= 1 on all
   `terminal: false` states, cascade targets, negative AC links, and API/UI rule parity.

## References & Assets

- [FSM Specification Guide](https://github.com/ChristianGGJ/agentic-config-hub/tree/main/skills/state-machine-spec/references/fsm_specification_guide.md) - State granularity rules, guard
  and RBAC expression patterns, cascade design, prohibited transition enumeration, decision table
  edge-case matrix, and graph audit checklist.
- [State Machine Template](https://github.com/ChristianGGJ/agentic-config-hub/tree/main/skills/state-machine-spec/assets/state-machine.template.json) - Canonical JSON template conforming
  to `state-machine.schema.json` plus companion `decision_tables` and `illegal_transition` ACs.

## Anti-Patterns to Avoid

- **Non-terminal dead ends (`FSM_DEAD_END`)** - forgetting to add a cancellation/completion edge or
  marking an end state `terminal: false`.
- **Unreachable states (`FSM_UNREACHABLE_STATE`)** - defining legacy or speculative states that no
  transition from `initial_state` can reach.
- **Placeholder guards or permissions (`FSM_TRANSITION_INCOMPLETE`)** - leaving `guard`, `actor`,
  `permission`, `effects`, or `rule_ids` empty.
- **Silent cross-aggregate side effects (`FSM_CASCADE_INVALID`)** - cascading to an unmodeled
  target event without a matching local FSM or declared domain event contract.
- **Untested illegal transitions (`FSM_PROHIBITED_UNTESTED`)** - listing prohibited jumps without
  binding each to an `illegal_transition` acceptance criterion.
