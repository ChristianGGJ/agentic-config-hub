# SPEC-UP-02: Business Flows, EARS Requirements & Domain Modeling

**Document:** `standards/upstream-agentic-standard/spec/spec-up-02-business-flows-domain-modeling.md`
**Identifier:** `SPEC-UP-02`
**Version:** `1.0.0`
**Date:** `2026-12-07`
**Layer Covered:** `U2` (Operational Flows, EARS, Ubiquitous Language, Strategic & Tactical DDD)
**Evidence Mapping:** `[SRC-UP-02]`, `[SRC-UP-13]`, `[SRC-UP-14]`, `[INT-UP-04]`

---

## 1. Purpose and RFC 2119 Conformance

This specification defines **Layer U2**: capturing verified operational flows, formalizing EARS requirements, establishing Ubiquitous Language, and enforcing Strategic and Tactical Domain-Driven Design boundaries -- especially unique write ownership across aggregates.

---

## 2. EARS Requirements & Business Rules

1. Functional requirements (`requirements[]`) SHOULD follow EARS phrasing (`WHEN <trigger> [IF <precondition>] THE SYSTEM SHALL <observable response>`).
2. Every `REQ-*` MUST carry `source_quote_id` pointing to `original_request` (`L1` or an `amendments[]` entry).
3. Business rules (`business_rules[]`) MUST carry unique IDs (`BR-*`), verifiable descriptions, and `req_ids[]` links.
4. Business-layer entries (`requirements`, `business_flows`, `business_rules`, `pbi_drafts`) MUST NOT contain technical implementation leaks (class names, ORM/framework names, DB table/column identifiers, HTTP status codes, or endpoint routes) per `I-UP-04`.

---

## 3. Structured Business Flows (EventStorming / Domain Storytelling)

1. Every flow in `business_flows[]` MUST declare `id` (`FL-*`), `title`, `actors[]` (drawn from the project's closed actor taxonomy), `commands[]`, `domain_events[]`, `main_steps[]`, and `origen`, and SHOULD declare `policies[]`, `alternate_flows[]`, and `exception_flows[]` when applicable.
2. `origen` MUST be one of `gathered` (confirmed by business/owner), `proposed_validated` (proposed and explicitly confirmed), or `POR_DEFINIR` (unconfirmed).
3. A flow with `origen: "POR_DEFINIR"` MUST block execution (`UNCONFIRMED_BUSINESS_FLOW`) for Class `M`, `L`, and `IRREVERSIBLE` packages.

---

## 4. Strategic & Tactical DDD (`domain_data_model`)

### 4.1 Ubiquitous Language & Context Map

1. `ubiquitous_language[]` MUST define domain terms concisely so upstream and downstream agents share exact vocabulary without conflating concepts across modules (e.g., an accounting `Invoice` vs. a `BankMovement` vs. a `Reconciliation`).
2. `context_map[]` MUST declare each external or sibling Bounded Context touched, relationship pattern (`ACL`, `OpenHost`, `SharedKernel`, `CustomerSupplier`), local vs. remote ownership, and composition strategy (for example `A` batch, `B` snapshot, `C` typed ref, `D` local FK JOIN, `E` async projection).

### 4.2 Entities, Roles, and Unique Write Ownership

Every entity in `domain_data_model.entities[]` MUST declare:
- `id` (`ENT-*`), `name`, `role` (`AggregateRoot`, `InternalEntity`, `ValueObject`, `Snapshot`, or `ReadModel`),
- `write_owner`: the single owning module/aggregate authorized to mutate it,
- `tenant_policy`: explicit tenancy policy (`TenantAwareEntity`, `InheritedFromRoot`, or `GlobalCatalog`),
- `migration_class`: (`none`, `additive`, or `destructive_backfill_required`),
- `mutable_fields[]`: each mutable field/mark (`field`, `write_owner`),
- `invariants[]`: each invariant (`id: INV-*`, `rule_id`, `expression`, `write_owner`).

### 4.3 Ownership Collision Prohibition (R-44 Defense)

1. No mutable field or state mark (such as a review mark or reconciliation status flag) MAY have two distinct `write_owner` declarations across the package (`DOMAIN_WRITE_OWNER_COLLISION`).
2. Cross-context reactions MUST occur via declared Domain Events (`event_contracts`) or explicit command contracts owned by the target aggregate's module, never by direct foreign mutation.
