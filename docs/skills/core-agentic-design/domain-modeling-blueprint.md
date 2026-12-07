---
title: "Domain Modeling Blueprint (SPEC-UP-02) - Core Agentic Design & Loop Safety"
description: "Use when structuring business requirements into EARS statements, confirmed business flows, bounded contexts, ubiquitous language, and tactical DDD. Agent skill for Claude Code, Codex CLI, Gemini CLI, OpenClaw."
---

# Domain Modeling Blueprint (SPEC-UP-02)

<div class="page-meta" markdown>
<span class="meta-badge">:material-robot: Core Agentic Design</span>
<span class="meta-badge">:material-identifier: `domain-modeling-blueprint`</span>
<span class="meta-badge">:material-github: <a href="https://github.com/ChristianGGJ/agentic-config-hub/tree/main/skills/domain-modeling-blueprint/SKILL.md">Source</a></span>
</div>

<div class="install-banner" markdown>
<span class="install-label">Install:</span> <code>claude /plugin install core-agentic-design</code>
</div>


## Overview

Domain Modeling Blueprint governs **Layer U2: Operational Business Flows, EARS Requirements,
Ubiquitous Language, Strategic Context Maps, and Tactical DDD Data Models**. It bridges raw
product intent and executable contracts while preventing two systemic failures in multi-module
software: **technical leakage into business reviews (`PBI_TECH_LEAK`)** and **conflicting write
ownership across modules (`DOMAIN_WRITE_OWNER_COLLISION` / Rule R-44)**.

## When NOT to Use This Skill

- Performing read-only brownfield codebase reconnaissance (collect verified `as_is_inventory`
  evidence first).
- Specifying formal finite state transitions, prohibited transitions, or API/UI JSON contracts.
- Authoring downstream execution task lists or writing application code.

## Core Capabilities

### 1. EARS Requirements & Business Rules (`requirements[]`, `business_rules[]`)

- Write functional requirements (`REQ-001`, ...) using **EARS syntax**:
  `WHEN <trigger> [IF <precondition>] THE SYSTEM SHALL <observable response>`.
- Link every `REQ-*` to an existing verbatim `L1` or amendment `L#` via `source_quote_id`
  (`INTENT_CHAIN_BROKEN` if missing) and assign `priority` (`MUST` | `SHOULD` | `MAY`).
- Formalize business invariants and policy statements as `business_rules[]` (`BR-001`, ...) with
  verifiable `description` and explicit `req_ids[]`.

### 2. Business Flows & Confirmation Gate (`business_flows[]`)

Capture operational behavior via EventStorming / Domain Storytelling structure:
- Required fields per flow (`FL-001`, ...): `id`, `title`, `actors[]` (closed actor taxonomy),
  `commands[]`, `domain_events[]`, `main_steps[]`, and `origen`.
- Optional/recommended fields: `policies[]`, `alternate_flows[]`, `exception_flows[]`.
- `origen` MUST be `gathered` (confirmed by business), `proposed_validated` (proposed and explicitly
  approved), or `POR_DEFINIR`.
- Any flow with `origen: "POR_DEFINIR"` blocks Class `M`, `L`, and `IRREVERSIBLE` packages with
  `UNCONFIRMED_BUSINESS_FLOW`.

### 3. Technical Leak Isolation (`I-UP-04` / `PBI_TECH_LEAK`)

Business-layer sections -- `requirements[].ears_text`, `business_flows[]`, `business_rules[].description`,
and `pbi_drafts[]` (`title`, `actor`, `want`, `so_that`, `why`) -- **MUST NOT** contain technical
implementation identifiers:
- Class/ORM/framework names (`DbContext`, `MediatR`, `Mapster`, `EntityTypeConfiguration`,
  `SaveChangesAsync`, `CommandHandler`, `QueryHandler`, `Erp.Domain`, `Erp.Infrastructure`)
- HTTP status codes (`HTTP 200`, `HTTP 409`, etc.) or internal route prefixes (`/erp/`, `/cnd/`)
- Database table/column names or framework annotations

Keep PBI drafts strictly business-focused (`actor`, `want`, `so_that`, `why`, `flow_ids`, `rule_ids`,
`ac_ids`) so stakeholders review business outcomes cleanly at Business Gate 1.

### 4. Strategic DDD: Ubiquitous Language & Context Map

- **`ubiquitous_language[]`**: Define every domain term (`term`, `definition`, `owner_context`) so
  distinct concepts never share an overloaded name across modules (for example, `SalesInvoice` vs
  `BankMovement` vs `ReconciliationEntry`).
- **`context_map[]`**: Declare every sibling or external Bounded Context touched (`context`,
  `relationship` such as `ACL`, `OpenHost`, `SharedKernel`, `CustomerSupplier`, `ownership` `local`
  or `remote`, and `composition_strategy` such as `A-Batch`, `B-Snapshot`, `C-TypedRef`,
  `D-LocalFK`, `E-AsyncProjection`).

### 5. Tactical DDD & Single Write Ownership (`DOMAIN_WRITE_OWNER_COLLISION` / Rule R-44)

Every entity in `domain_data_model.entities[]` (`ENT-*`) MUST declare:
- `role`: `AggregateRoot`, `InternalEntity`, `ValueObject`, `Snapshot`, or `ReadModel`
- `write_owner`: the single module/context permitted to mutate this entity
- `mutable_fields[]`: every mutable field or status flag (`field`, `write_owner`)
- `invariants[]`: domain invariants (`INV-*`, `rule_id` `BR-*`, `expression`, `write_owner`)
- `tenant_policy`: `TenantAwareEntity`, `InheritedFromRoot`, or `GlobalCatalog`
- `migration_class`: `none`, `additive`, or `destructive_backfill_required`
- `fields[]`: logical fields (`name`, `logical_type`, `nullable`, `constraints[]`,
  `cross_aggregate_strategy`: `LocalFK` | `TypedRef` | `Snapshot` | `None`)

**Rule R-44 Prohibitions:**
- Every `mutable_fields[].write_owner` and `invariants[].write_owner` MUST equal the parent
  entity's `write_owner`.
- No mutable field name or entity name may be claimed by two distinct `write_owner` modules across
  the model (`DOMAIN_WRITE_OWNER_COLLISION`).
- Cross-context reactions MUST travel via domain events or explicit owner commands, never direct
  foreign-table mutation.
- Under multi-tenant profiles, `AggregateRoot` requires `TenantAwareEntity` (unless an `ADR-*`
  explicitly exempts it as `GlobalCatalog`), and `InternalEntity` requires `InheritedFromRoot`.
- Any `destructive_backfill_required` entity forces `work_class` `L` or `IRREVERSIBLE` and requires
  a linked `ADR-*`.

## Workflow -- 5 Steps

1. **Formalize EARS & Business Rules:** Convert verbatim quotes into `REQ-*` (`source_quote_id`)
   and verifiable `BR-*` rules without any technical tokens.
2. **Model & Confirm Business Flows:** Author `FL-*` flows with actors, commands, events, policies,
   alternate/exception paths, and confirm `origen` (`gathered` or `proposed_validated`); draft
   clean `PBI-*` items.
3. **Establish Ubiquitous Language & Context Map:** Disambiguate shared terms and define explicit
   upstream/downstream `context_map[]` relationships and composition strategies.
4. **Assign Tactical Entities & Write Ownership (R-44):** Declare `entities[]` with logical fields,
   tenancy policies, migration classes, invariants (`INV-*`), and single non-colliding `write_owner`.
5. **Run Leak & Ownership Audit:** Scan all business prose for `PBI_TECH_LEAK` terms, verify zero
   `DOMAIN_WRITE_OWNER_COLLISION` conflicts, and verify `BR-*` -> `INV-*` linkages.

## References & Assets

- [DDD Modeling Guide](https://github.com/ChristianGGJ/agentic-config-hub/tree/main/skills/domain-modeling-blueprint/references/ddd_modeling_guide.md) - EARS patterns, technical-leak blocklist,
  Context Map composition strategies (A-E), Rule R-44 collision patterns, and tenancy/migration
  rules.
- [Domain Model Template](https://github.com/ChristianGGJ/agentic-config-hub/tree/main/skills/domain-modeling-blueprint/assets/domain-model.template.json) - Canonical JSON template aligned with
  `domain-data-model.schema.json` and `SPEC-UP-02` business-layer structures.

## Anti-Patterns to Avoid

- **Technical leakage in PBIs/EARS (`PBI_TECH_LEAK`)** - mentioning `DbContext`, `MediatR`, HTTP
  status codes, or routes inside requirements, flows, rules, or PBI drafts.
- **Dual write ownership (`DOMAIN_WRITE_OWNER_COLLISION`)** - letting two modules mutate the same
  field (such as a reconciliation mark or approval status flag) directly.
- **Unconfirmed flows (`UNCONFIRMED_BUSINESS_FLOW`)** - leaving `origen: "POR_DEFINIR"` on Class
  `M`, `L`, or `IRREVERSIBLE` designs.
- **Missing ADR on `GlobalCatalog` or `destructive_backfill_required`** - triggers `PROFILE_VIOLATION`
  or `SCHEMA_INVALID` during deterministic validation.
