# SPEC-UP-01: Proportional Discovery, Brownfield Recon & Expanded ODD

**Document:** `standards/upstream-agentic-standard/spec/spec-up-01-proportional-discovery-brownfield.md`
**Identifier:** `SPEC-UP-01`
**Version:** `1.0.0`
**Date:** `2026-12-07`
**Layer Covered:** `U1` (Operational Discovery, Brownfield Recon, and Exploratory Spikes)
**Evidence Mapping:** `[SRC-UP-01]`, `[SRC-UP-03]`, `[SRC-UP-05]`, `[SRC-UP-07]`, `[SRC-UP-11]`, `[INT-UP-01]`, `[INT-UP-02]`, `[INT-UP-04]`

---

## 1. Purpose and RFC 2119 Conformance

This specification defines the normative rules for **Layer U1** and the **Expanded Organic-Driven Development (ODD)** governance controls applied before any downstream implementation work begins. The keywords **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are to be interpreted as described in RFC 2119.

---

## 2. Preserved Hub Invariants & Upstream Invariants

Any workflow or tool claiming conformance with `upstream-agentic-standard` MUST preserve all eight Hub invariants (`I1`-`I8` in `planning/paradigm-convergence/blueprint.md` section 6) and enforce five upstream invariants:

1. **`I-UP-01` (Zero Silent Invention):** Agents MUST NOT invent unconfirmed business flows, fiscal/accounting rules, permissions, or state transitions. Any unresolved gap MUST be recorded as a `Hot Spot` (`POR_DEFINIR`) or an explicit proposal pending human confirmation.
2. **`I-UP-02` (Deterministic `AI-DoR` Oracle):** Readiness for downstream execution MUST be verified by an offline, Python stdlib-only deterministic validator over structured JSON (`scripts/design_package_validator.py`), never by LLM-as-a-Judge opinion.
3. **`I-UP-03` (Proportional Ceremony by Work Class):** Upstream artifact depth, human gates, and audit tiers MUST scale by work class (`S`, `M`, `L`, `IRREVERSIBLE`) and amortize module knowledge via the Two-Scale Operating Model.
4. **`I-UP-04` (Strict Business vs. Technical Separation):** Business-facing reviews and PBI drafts MUST NOT leak implementation identifiers (class names, DB tables/columns, EF/MediatR patterns, HTTP routes, or status codes). Technical design travels in paired technical artifacts.
5. **`I-UP-05` (Anti-Rot Closure):** Approved upstream knowledge MUST migrate into durable project assets (automated tests, `context/`, ADRs, validator rules) upon delivery closure per `standards/spec-lifecycle.md`.

---

## 3. Two-Scale Operating Model

To prevent redundant upfront modeling on every ticket while protecting cross-module integrity:

- **Scale M -- Module Domain Anchor (`scale: "module_anchor"`):**
  - Built once when opening or structurally redesigning a bounded module, and updated incrementally via delta changes.
  - Holds macro business flows, Ubiquitous Language, Context Map, master entity write-ownership, master FSMs, and UX screen archetypes.
- **Scale H -- Developer Pre-US Loop (`scale: "pre_us_loop"`):**
  - Executed interactively by a developer with an upstream agent before starting a User Story.
  - Loads the Module Domain Anchor (if present) and evaluates only the delta required by the story according to its work class.

---

## 4. Expanded ODD Mechanisms (Upstream)

### 4.1 Work-Class Triage (`S` / `M` / `L` / `IRREVERSIBLE`) & Fast-Track (`D-UP-04`)

1. Work class MUST be determined by the **Resume Test** and the **six high-risk items** (`standards/ecosystem-standard.md` section 4), NEVER by file counts, lines of code, or task list length:
   - High-risk items: (1) data schema or irreversible side effects; (2) security, RBAC permissions, or tenant isolation; (3) contracts consumed by other modules or services; (4) concurrency or idempotency; (5) delivery/environment/migration impact; (6) no automated test would catch a regression.
2. **Class `S` (Fast-Track, `D-UP-04`):** Applies ONLY when ALL of the following hold:
   - Passes the Resume Test (resumable from `L1` + `git diff` alone);
   - Zero of the six high-risk items apply;
   - Fully reversible;
   - Fits strictly inside an existing Module Domain Anchor with **no new Aggregate Root, no FSM state/transition change, no new external service boundary, and no new UX archetype**.
   - Per `standards/ecosystem-standard.md` section 4, Class `S` still MUST receive the owner's explicit reply to an inline manifest recorded in the words of record, MUST pass a second-party acceptance re-run, and MUST NOT apply to an item owned by the orchestrator.
3. **Organic Upward Re-evaluation:** Whenever Brownfield Recon or elicitation reveals a high-risk item or boundary change, the class MUST be promoted upward (`S -> M` or `M -> L`). A class MUST NOT be lowered without explicit owner approval.

### 4.2 Proportional Brownfield Recon + Evidence Budget + Rule `S9`

1. Before proposing any model or contract, upstream discovery MUST inspect existing code/context in bounded read-only batches (`path:line` citations in `as_is_inventory`).
2. Under child rule **`S9`** (*findings do not silently expand authorization*), legacy defects or inconsistencies uncovered during recon MUST be recorded as `hot_spots` or candidate follow-up items and MUST NOT silently expand the current design scope.

### 4.3 Paraphrase-Free Intent Chain

Every requirement (`REQ-*`), business rule (`BR-*`), invariant (`INV-*`), model element, contract, UX action, slice, and acceptance criterion MUST reference its upstream origin by immutable ID (`L1 -> REQ#/BR# -> ENT/FSM -> OP/UI -> SLICE -> AC#`), never by paraphrasing prose. When `original_request` changes, a new dated entry MUST be appended to `original_request.amendments`; old quotes MUST NOT be edited.

### 4.4 Bounded Interrogation & Lossless Blocking Prompts

1. The agent MUST ask the owner/business lead ONLY when an unknown alters one of six consequential axes: (1) functional scope, (2) business rule/invariant, (3) data/irreversibility, (4) security/permissions/tenancy, (5) external contract/boundary, or (6) accepted residual risk.
2. When presenting options or ADR alternatives, the agent MUST present every option verbatim without summarizing, merging, reordering, or omitting alternatives (**Lossless Blocking Prompts**).
3. Unresolved items MUST be logged in `hot_spots` with `status: "POR_DEFINIR"`. Any `hot_spots` item with `severity: "BLOCKING"` and `status != "RESOLVED"` (including `"POR_DEFINIR"` or `"DEFERRED"`) MUST fail the `AI-DoR` gate (`BLOCKING_OPEN_QUESTION`); `"DEFERRED"` is forbidden when `severity` is `"BLOCKING"`.

### 4.5 Dependency-Free Resumable Design State (`DESIGN-LOG.md`)

For Class `M` (>1 session) and Class `L`/`IRREVERSIBLE` initiatives, the workspace MUST maintain a local, append-only `DESIGN-LOG.md` recording verbatim `L#` quotes, dated decisions, resolved/open `hot_spots`, spike observations (`OBS-*`), and read-back confirmations. External memory services that violate `I6` copy-and-run portability MUST NOT be required.

### 4.6 Governed Exploratory Spike Lane (`EXP-* -> OBS-*`)

Technical uncertainty that cannot be resolved by reading existing code/docs MUST use one of two bounded spike modes before freezing design:
- **`read_only_probe` (`EXP-PROBE`):** Read-only queries, code inspection, or local read-only endpoint inspection inside the evidence budget; zero code writes; no separate human gate required.
- **`throwaway_code_spike` (`EXP-SPIKE`):** Executed strictly inside an isolated, git-ignored scratch directory behind a human gate (`gate_ref` REQUIRED) with fixed turn and time budgets; any git `worktree` creation or removal MUST be executed solely by the human owner on a per-action order (`S1`/`I3`), never by an agent. Produces an immutable `OBS-*` record conforming to `spike-record.schema.json`. For every `throwaway_code_spike`, `code_discarded` MUST be `true` before the Design Package can pass `AI-DoR` (`SPIKE_NOT_DISCARDED`, an unconditional core invariant independent of domain profiles); spike code MUST NOT be promoted directly to production.
