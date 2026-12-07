# Domain-Driven Design & Business Modeling Guide (SPEC-UP-02)

This guide covers the normative modeling patterns for **Layer U2**: EARS requirements, technical
leak prevention, EventStorming business flows, Ubiquitous Language, Context Maps, and single
write-owner enforcement (Rule R-44).

---

## 1. EARS Requirements & Business Rules

Write every functional requirement in `requirements[]` using one of the canonical EARS structures:

| EARS Pattern | Template | Example |
|---|---|---|
| Ubiquitous | `THE SYSTEM SHALL <response>` | `THE SYSTEM SHALL preserve immutable audit timestamps on finalized entries.` |
| Event-driven | `WHEN <trigger> THE SYSTEM SHALL <response>` | `WHEN a treasurer submits a settlement batch THE SYSTEM SHALL verify line totals equal the batch header.` |
| State-driven | `WHILE <state> THE SYSTEM SHALL <response>` | `WHILE a period is Locked THE SYSTEM SHALL reject retroactive posting adjustments.` |
| Precondition-gated | `WHEN <trigger> IF <precondition> THE SYSTEM SHALL <response>` | `WHEN an approver signs off IF the batch amount exceeds the tier limit THE SYSTEM SHALL require secondary sign-off.` |
| Unwanted behavior | `IF <condition> THEN THE SYSTEM SHALL <response>` | `IF tenant context is missing THEN THE SYSTEM SHALL reject the operation and record a security audit entry.` |

**Intent Chain Rule:** Every `REQ-*` MUST specify `source_quote_id` pointing to `L1` or an existing
entry in `original_request.amendments[]` (`L2`, `L3`, ...). Every `BR-*` in `business_rules[]` MUST
link back to one or more `REQ-*` via `req_ids[]` and trace forward to at least one `INV-*` or API
operation plus at least one `AC-*`.

---

## 2. Preventing Technical Leakage (`I-UP-04` / `PBI_TECH_LEAK`)

Business reviews and PBI drafts must be intelligible to product owners and domain experts without
requiring knowledge of framework plumbing.

### Scanned Sections

Deterministic `PBI_TECH_LEAK` checks scan these exact fields:
- `requirements[].ears_text`
- `business_flows[].title`, `actors[]`, `commands[]`, `domain_events[]`, `policies[]`,
  `main_steps[]`, `alternate_flows[]`, `exception_flows[]`
- `business_rules[].description`
- `pbi_drafts[].title`, `actor`, `want`, `so_that`, `why`

### Forbidden vs. Clean Business Phrasing

| Leaked Technical Token (FORBIDDEN) | Clean Domain-Language Replacement |
|---|---|
| `DbContext`, `SaveChangesAsync`, `EntityTypeConfiguration` | "persistent operational ledger", "atomically record", "domain persistence constraint" |
| `MediatR`, `CommandHandler`, `QueryHandler`, `Mapster` | "application command", "approval workflow step", "projected summary view" |
| `Erp.Domain`, `Erp.Infrastructure`, `Namespace.Class` | Bounded context name (e.g., "Treasury context", "Accounting context") |
| `HTTP 409`, `HTTP 403`, `/erp/...`, `/cnd/...`, `/api/...` | "conflict rejection notice", "permission denial", "approval inbox workspace" |
| SQL table/column names (`tbl_invoice_hdr.col_flag`) | Ubiquitous Language term ("Invoice review status") |

---

## 3. Structured Business Flows (EventStorming / Domain Storytelling)

Every `FL-*` object in `business_flows[]` models an operational flow chronologically:

1. **Actors:** Draw strictly from the project's closed actor taxonomy (e.g., `TreasuryAnalyst`,
   `FinanceApprover`, `SystemScheduler`). Avoid vague "User" or "Admin".
2. **Commands & Events:** Express triggers as business intentions (`SubmitReconciliationBatch`) and
   outcomes as past-tense domain milestones (`ReconciliationBatchApproved`).
3. **Policies:** Document automated business reactions (`WHEN BankMovementCleared THEN FlagMatchCandidate`).
4. **Main, Alternate & Exception Flows:** Capture happy path steps in `main_steps[]`, valid
   variations in `alternate_flows[]`, and rule rejections in `exception_flows[]`.
5. **Confirmation Flag (`origen`):**
   - `gathered`: directly stated or confirmed by business owner/transcript.
   - `proposed_validated`: proposed by designer and explicitly confirmed by owner (`L#` quote).
   - `POR_DEFINIR`: inferred/unconfirmed; **blocks `AI-DoR` (`UNCONFIRMED_BUSINESS_FLOW`)** for
     Class `M`, `L`, and `IRREVERSIBLE` packages.

---

## 4. Strategic DDD: Ubiquitous Language & Context Map

### 4.1 Disambiguating Terms (`ubiquitous_language[]`)

When two bounded contexts use similar nouns (for instance `Invoice` in Billing vs `JournalVoucher`
in Accounting vs `BankStatementLine` in Treasury), register separate entries with explicit
`owner_context` and sharp boundaries so downstream teams never merge distinct aggregates.

### 4.2 Context Map Composition Strategies (`context_map[]`)

Select both `relationship` (`ACL`, `OpenHost`, `SharedKernel`, `CustomerSupplier`, `Conformist`)
and `composition_strategy` explicitly:

| Strategy | Code | When to Choose |
|---|---|---|
| Batch Sync | `A-Batch` | Periodic reconciliation or bulk ledger imports with tolerant latency |
| Immutable Snapshot | `B-Snapshot` | Capturing point-in-time external terms (prices, tax rates, customer names) at transaction freeze |
| Typed Cross-Aggregate Ref | `C-TypedRef` | Referencing a foreign aggregate by strongly typed ID without loading its internal graph |
| Local FK Join | `D-LocalFK` | Entities inside the **same** bounded context sharing a single relational transaction boundary |
| Async Read Projection | `E-AsyncProjection` | Cross-module dashboards or workbenches powered by domain events and read models |

---

## 5. Tactical DDD & Single Write Ownership (Rule R-44)

### 5.1 Entity Roles (`domain_data_model.entities[].role`)

- **`AggregateRoot`**: Consistency and transaction boundary; owns state lifecycle, enforces
  invariants, emits domain events.
- **`InternalEntity`**: Child entity mutated solely through its owning `AggregateRoot`.
- **`ValueObject`**: Immutable attribute bundle identified by value (Money, DateRange, TaxSplit).
- **`Snapshot`**: Immutable local copy of foreign context data frozen at an operational milestone.
- **`ReadModel`**: Query-only projection built from events/queries; never accepts direct writes.

### 5.2 Preventing `DOMAIN_WRITE_OWNER_COLLISION`

Deterministic validation rejects any model where:
1. A `mutable_fields[]` entry declares a `write_owner` different from its parent entity's `write_owner`.
2. An `invariants[]` entry declares a `write_owner` different from its parent entity's `write_owner`.
3. Two different `entities[]` claim the same `mutable_fields[].field` name under different `write_owner` values.
4. Two different `entities[]` declare the same `name` under different `write_owner` values.

**Example Conflict & Fix:**
- *Wrong:* `CONI` module and `CONE` module both declare `write_owner` on `ReconciliationReviewMark`.
- *Right:* `ReconciliationAggregate` (`write_owner: "TreasuryReconciliation"`) owns `ReconciliationReviewMark`; `AccountingModule` emits `AccountingEntryPosted` (`EVT-*`), and `TreasuryReconciliation` handles the event through its own command to update its mark.

---

## 6. Multi-Tenancy & Schema Migration Rules (`SPEC-UP-03` alignment)

| Check | Rule | Consequence if Violated |
|---|---|---|
| `AggregateRoot` tenancy | Must set `tenant_policy: "TenantAwareEntity"` under tenant profiles | `PROFILE_VIOLATION` unless an `ADR-*` explicitly cites the entity ID/name and `GlobalCatalog` |
| `InternalEntity` tenancy | Must set `tenant_policy: "InheritedFromRoot"` | `PROFILE_VIOLATION` |
| `migration_class` | `none` or `additive` allowed in Class M; `destructive_backfill_required` requires an `ADR-*` and `work_class` `L` or `IRREVERSIBLE` | `SCHEMA_INVALID` |
| `fields[].cross_aggregate_strategy` | `LocalFK` (same aggregate/context), `TypedRef` (foreign aggregate ID), `Snapshot` (frozen copy), `None` (primitive/local field) | Forces explicit decoupling instead of accidental cross-aggregate navigation |
