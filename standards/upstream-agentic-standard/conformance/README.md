# Upstream Agentic Standard - Conformance Suite

**Document:** `standards/upstream-agentic-standard/conformance/README.md`
**Identifier:** `SPEC-UP-CONF-1.0`
**Version:** `1.0.0`
**Date:** `2026-12-07`
**Status:** Normative Conformance Specification (Hub Plane)

---

## 1. Purpose & Non-Negotiable Oracles

Conformance with `upstream-agentic-standard` (`SPEC-UP-01`..`SPEC-UP-06`) is proven **deterministically and offline**, never by prose checklists or LLM-as-a-Judge scores. Every Design Package and validator implementation MUST pass the binary checks defined below using Python 3.8+ standard library tooling (`C1`-`C8`).

---

## 2. Normative Error Code Catalog

| Error Code | Spec Anchor | Triggers When |
|---|---|---|
| `SCHEMA_INVALID` | `SPEC-UP-06` | Required top-level or nested keys/types violate `design-package.schema.json` for the declared `work_class`, including `destructive_backfill_required` without an `ADR-*` or outside `["L", "IRREVERSIBLE"]`, missing `closure_targets[]` rows for `REQ-*/BR-*/INV-*`, or `home_type: "none"` with `pointer` shorter than 12 chars or bare `"none"`/`"n/a"`/`"see notes"`. |
| `INTENT_CHAIN_BROKEN` | `SPEC-UP-01` section 4.3 | Any `REQ-*` lacks a valid `source_quote_id` in `original_request` (`L1` or `amendments[]`). |
| `BLOCKING_OPEN_QUESTION` | `SPEC-UP-01` section 4.4 | Any `hot_spots[]` entry has `severity: "BLOCKING"` and `status != "RESOLVED"` (including `"POR_DEFINIR"` or `"DEFERRED"`). |
| `UNCONFIRMED_BUSINESS_FLOW` | `SPEC-UP-02` section 3 | Any `business_flows[]` entry in Class `M`/`L`/`IRREVERSIBLE` has `origen: "POR_DEFINIR"`. |
| `PBI_TECH_LEAK` | `SPEC-UP-02` section 2 | Technical implementation tokens (`pbi_forbidden_patterns` plus optional `pbi_prose_forbidden_patterns`) appear in `pbi_drafts`, `requirements`, `business_flows` (including `origen_detail`), `business_rules`, or PBI-linked `acceptance_criteria`. |
| `DOMAIN_WRITE_OWNER_COLLISION` | `SPEC-UP-02` section 4.3 | Two entities or mutable-field/invariant declarations claim distinct `write_owner` values for the same field/mark. |
| `FSM_UNREACHABLE_STATE` | `SPEC-UP-03` section 2.2 | Any declared FSM state cannot be reached from `initial_state`. |
| `FSM_DEAD_END` | `SPEC-UP-03` section 2.3 | Any FSM state with `terminal: false` has zero outgoing transitions. |
| `FSM_TRANSITION_INCOMPLETE` | `SPEC-UP-03` section 2.4 | An FSM transition lacks `guard`, `actor`, `permission`, `effects`, `rule_ids`, or valid `from`/`to` states. |
| `FSM_CASCADE_INVALID` | `SPEC-UP-03` section 2.5 | A transition's `cascade_target` matches neither a `state_machines[]` transition event nor a declared `contracts_and_ui.event_contracts[].name` for external cascades. |
| `FSM_PROHIBITED_UNTESTED` | `SPEC-UP-03` section 2.6 | A `prohibited_transitions[]` entry lacks a valid `negative_ac_id` of `kind: "illegal_transition"`. |
| `UX_AGGREGATED_MUTATION_FORBIDDEN` | `SPEC-UP-04` section 2.2 | A mutating UI action sets `allowed_in_aggregated_view: true` or screen lacks `aggregated_view_readonly` under tenant profile. |
| `UX_DESIGN_SYSTEM_GAP_UNGATED` | `SPEC-UP-04` section 2.4 | `design_system_gap.has_gap: true` without `proposal_required: true`. |
| `ORPHAN_REFERENCE` | `SPEC-UP-04` section 4.1 | Any referenced ID (`REQ-*`, `BR-*`, `FL-*`, `ENT-*`, `OP-*`, `UI-*`, `AC-*`, `ADR-*`, `TR-*`) does not exist. |
| `CROSS_REF_CONTRADICTION` | `SPEC-UP-04` section 4.2 | Linked nodes contradict each other (e.g., `mutating: false` op bound to an FSM transition, or conflicting/mismatched `rule_ids` across transition vs. operation). |
| `TRACEABILITY_GAP` | `SPEC-UP-04` section 4.3 | Any `REQ-*` or `BR-*` lacks downstream coverage in `OP-*`/`INV-*` and `AC-*`. |
| `SLICE_CYCLE` | `SPEC-UP-05` section 2.2 | `slices[].depends_on` contains a cycle. |
| `SPIKE_NOT_DISCARDED` | `SPEC-UP-01` section 4.6 | A `throwaway_code_spike` record has `code_discarded: false`. |
| `PROFILE_VIOLATION` | `SPEC-UP-06` section 3 | Active domain profile rule violated (e.g., missing `TenantAwareEntity`, `/cnd/` local route, missing `permission` on mutation). |

---

## 3. Fixture Contract (`conformance/tests/`)

1. **`valid/` fixtures:** Every `.json` file under `conformance/tests/valid/` MUST exit `0` when run through `scripts/design_package_validator.py --profile conformance/profiles/enterprise-erp.json --strict` (emitting a valid `aidor-report.schema.json` report with a non-null 64-hex `profile_sha256` whenever `--profile` is loaded).
2. **`invalid/` fixtures:** Every `.json` file under `conformance/tests/invalid/` MUST include top-level `expected_errors` (non-empty list of normative error codes above) and MUST exit `1`, emitting every code listed in `expected_errors` (subset rule for general inputs). Furthermore, every shipped fixture in `conformance/tests/invalid/` MUST cleanly isolate its defect so that in `--strict` mode the set of emitted error codes equals `expected_errors` with zero accidental `SCHEMA_INVALID` or `TRACEABILITY_GAP` noise.
3. **Compiler Round-Trip:** Compiling `valid/coni-minimal-design-package.json` with `scripts/design_package_compiler.py` and immediately verifying with `--check` MUST exit `0`.
