# Brownfield Reconnaissance Methodology (SPEC-UP-01)

This reference defines the deterministic procedures for **Layer U1: Proportional Discovery and
Brownfield Reconnaissance** before domain modeling, state machine design, or contract authoring.

---

## 1. Two-Scale Operating Model

To avoid re-discovering an entire subsystem on every ticket while protecting cross-module integrity:

| Scale | Identifier | When to run | Primary artifacts |
|---|---|---|---|
| **Module Domain Anchor** | `scale: "module_anchor"` | Opening a new module, onboarding an unmodeled brownfield subsystem, or changing aggregate/FSM/archetype boundaries | Full `as_is_inventory` across all 4 surfaces, Ubiquitous Language, Context Map, master write-ownership, master FSMs, screen archetypes |
| **Developer Pre-US Loop** | `scale: "pre_us_loop"` | Before implementing a User Story inside an already anchored module | Load anchor + bounded delta recon for the story's touched files + Work-Class Triage (`S`/`M`/`L`/`IRREVERSIBLE`) |

---

## 2. Work-Class Triage Protocol (`S` / `M` / `L` / `IRREVERSIBLE`)

Never infer work class from line counts, file counts, or story points. Evaluate the **Resume Test**
and the **Six High-Risk Items** in order:

### 2.1 The Resume Test

Ask: *"If the session ended right after reading the verbatim owner request `L1` and inspecting
`git diff`, could a fresh engineer reconstruct the full behavior, invariants, and test proof?"*
- If **NO** -> `resumable_from_request_and_diff = false` -> minimum Class `M`.
- If **YES** -> check the six high-risk items below.

### 2.2 The Six High-Risk Items

1. **Data schema or irreversible side effects** (migrations, backfills, deletes, external pushes).
2. **Security, RBAC permissions, or multi-tenant isolation** (tenant filters, auth policies, claims).
3. **Contracts consumed by other modules or services** (APIs, DTOs, domain events, shared schemas).
4. **Concurrency or idempotency** (optimistic locks, state races, retries, deduplication).
5. **Delivery, environment, or deployment migration impact** (feature flags, config, infra).
6. **Regression blindness** (no automated test currently catches a break in the touched path).

### 2.3 Classification Rules & `D-UP-04` Class `S` Fast-Track

| Work Class | Entry Criteria | Required Discovery Depth |
|---|---|---|
| `S` | `resumable_from_request_and_diff == true` AND `high_risk_items == []` AND fully reversible AND inside existing Module Domain Anchor (no new Aggregate Root, no FSM state/transition change, no new external service boundary, no new UX archetype) | Inline manifest confirmed by owner + targeted path/line verification + second-party acceptance check |
| `M` | One or more non-destructive high-risk items OR `resumable == false` within bounded module scope | Full delta `as_is_inventory`, EARS `REQ-*`, confirmed flows, clean PBI drafts, `AI-DoR` PASS |
| `L` | Cross-module boundaries, new aggregates/FSMs, complex combinatorial rules, or multi-slice orchestration | Full `module_anchor` recon, `DESIGN-LOG.md`, `operating_envelope`, Business Gate 1 + Technical Gate 2 |
| `IRREVERSIBLE` | Destructive backfill migration (`destructive_backfill_required`), irreversible data purge, or irreversible external transmission | All Class `L` artifacts + mandatory pre-implementation `ADR-*` + explicit human gate per irreversible action |

**Upward Re-evaluation Rule:** If recon uncovers any high-risk item (for example, a missing tenant
filter or an undocumented foreign consumer) during a Class `S` or `M` investigation, promote the
work class upward immediately and log the trigger in `resume_test.rationale` and `DESIGN-LOG.md`.

---

## 3. Bounded Evidence Budget & 4-Surface Catalog

To prevent context bloat and unbounded repository wandering, run read-only reconnaissance in at most
4 bounded passes (cap: 8-12 file reads per pass unless the module manifest justifies more):

### Pass Order

1. **Pass 1 -- Structure & Context:** Read project context docs, existing Module Domain Anchor (if
   any), module folder tree, and routing/registration entry points.
2. **Pass 2 -- Entities & Persistence:** Locate domain entities, aggregate roots, persistence
   configurations, tenant fields, status columns/enums, and existing invariants.
3. **Pass 3 -- APIs, Commands & Permissions:** Locate controllers/endpoints, command/query handlers,
   middleware/RBAC policies, validation rules, and emitted events.
4. **Pass 4 -- Frontend Routes & Tests:** Locate UI routes, screen components, action bindings,
   aggregated/cross-tenant views, and existing automated test coverage.

### Citation Standard (`as_is_inventory[]`)

Every discovered fact recorded in `as_is_inventory[]` MUST satisfy:
- `id`: unique identifier such as `ASIS-001`
- `path`: exact repository-relative path (forward slashes)
- `line`: positive integer (`>= 1`) pointing to the declaration or behavior line
- `summary`: concise factual statement of what the code/doc actually does (zero speculation)

If a file or line was NOT read directly, it MUST NOT appear in `as_is_inventory[]`.

---

## 4. Intent Chain & Requirement Reconciliation

### 4.1 Verbatim `original_request` Preservation

- Record `L1` verbatim with exact `date` (`YYYY-MM-DD`), `channel` (`chat`, `ado`, `email`, etc.),
  and `verbatim` text.
- When scope is refined or clarified, append an object to `original_request.amendments[]` with
  `id` (`L2`, `L3`, ...), `date`, `channel`, and `verbatim`. **Never edit `L1` or earlier `L#` text.**
- Every `REQ-*` in `requirements[]` MUST cite `source_quote_id` (`^L[0-9]+$`) matching `L1` or an
  existing amendment `id` (enforced by `INTENT_CHAIN_BROKEN`).

### 4.2 Baseline Reconciliation Matrix

Map every `REQ-*` against `as_is_inventory[]` to expose reuse vs net-new work early:

| Status | Meaning | Next Action |
|---|---|---|
| `EXISTS_MATCH` | Existing code already implements the requirement with compatible tenancy/RBAC | Cite `ASIS-*`, verify existing automated test covers it (`high_risk_items` check) |
| `EXISTS_DELTA` | Capability exists partially or with different validation/permissions/tenancy | Model delta, inspect downstream consumers, check whether `migration_class` changes |
| `MISSING` | No as-is implementation exists | Design net-new flow/entity/contract inside authorized scope |
| `CONFLICT` | As-is implementation contradicts `REQ-*` or another module's expectation | Log `BLOCKING` `HS-*` hot spot and escalate via Lossless Blocking Prompt |

Record explicitly rejected or deferred capabilities in `out_of_scope[]` (`OOS-001`, `statement`,
`reason`) so downstream agents do not accidentally build them.

---

## 5. Hot Spots, Consequential Axes & Lossless Prompts

### 5.1 Six Consequential Interrogation Axes

Only interrupt the owner or business lead when an unresolved question alters one of these axes:

1. **Functional scope** (included vs excluded capability, actor boundaries)
2. **Business rule or invariant** (calculations, tolerances, eligibility, precedence)
3. **Data or irreversibility** (schema changes, backfills, audit retention, deletions)
4. **Security, permissions, or tenancy** (who can act, tenant vs global scope, aggregated views)
5. **External contract or boundary** (API payload, domain event schema, third-party integration)
6. **Accepted residual risk** (known technical debt, deferred coverage, manual fallback)

Cosmetic naming or internal implementation details are NOT escalated as blocking hot spots.

### 5.2 Hot Spot Validation Rules (`HS-*`)

| `severity` | Allowed `status` values | `AI-DoR` outcome |
|---|---|---|
| `BLOCKING` | `POR_DEFINIR`, `RESOLVED` (`DEFERRED` is schema-invalid!) | Fails with `BLOCKING_OPEN_QUESTION` unless `status == "RESOLVED"` |
| `NON_BLOCKING` | `POR_DEFINIR`, `RESOLVED`, `DEFERRED` | Emits warning `NON_BLOCKING_OPEN_QUESTION` if unresolved; does not block |

### 5.3 Lossless Blocking Prompt Format

When asking the owner to resolve a `BLOCKING` hot spot or choose between design alternatives:
- State the `HS-*` ID and affected `REQ-*` / `ASIS-*` references.
- List **every candidate option verbatim** with pros, cons, and risk impact; do NOT merge,
  summarize away, reorder, or pre-prune valid alternatives.
- Record the owner's verbatim reply as an amendment (`L#`) and set `status: "RESOLVED"` plus
  `resolution` citing the `L#` ID.

---

## 6. Rule `S9` Defect Containment Protocol

Brownfield recon frequently uncovers pre-existing bugs (missing null checks, inconsistent routes,
dead code, missing tenant checks outside the target feature). Under child rule **`S9`**:

1. **Do NOT silently expand the current change scope** to fix unrelated legacy defects.
2. Check whether the legacy defect directly blocks or violates a security/tenancy invariant of the
   requested feature:
   - **If it directly blocks safe delivery of `REQ-*`**: log a `BLOCKING` `HS-*` and request
     explicit owner/orchestrator scope promotion (`L#` amendment or new work item).
   - **If it is adjacent / unrelated**: log a `NON_BLOCKING` `HS-*` (or candidate follow-up risk)
     citing exact `path:line` so the orchestrator can schedule a separate work item.

---

## 7. Resumable `DESIGN-LOG.md` Format

For Class `M` (> 1 session) and all Class `L` / `IRREVERSIBLE` initiatives, append chronologically:

```markdown
# Design Log: <Package ID> - <Title>

## [YYYY-MM-DD] Triage & Verbatim Request
- Scale: module_anchor | Work Class: L | High-risk items: [...]
- L1 (chat, YYYY-MM-DD): "<verbatim quote>"

## [YYYY-MM-DD] Recon Batch Summary
- Inspected N files (ASIS-001..ASIS-012); S9 follow-ups logged: [...]

## [YYYY-MM-DD] Hot Spot & Decision Register
- HS-001 (BLOCKING -> RESOLVED via L2): "<decision and L2 verbatim reference>"
- Probe OBS-001 (EXP-001 read_only_probe): "<factual observation>"
```
