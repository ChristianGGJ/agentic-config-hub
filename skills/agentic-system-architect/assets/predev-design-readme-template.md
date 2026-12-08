---
name: "__NAME__-design-workspace"
version: "1.0.0"
description: "Portable guide to the design/ workspace artifacts, compiled gate views, Bridge exports, and readiness checks for __NAME__."
type: "context"
---

# Design Workspace Guide: __NAME__

The `design/` directory is the Pre-Development workspace for `__NAME__`. It stores the
canonical Design Package JSON AST, the resumable design log, compiled Human Gate views, and
read-only Bridge exports handed off to downstream planning and delivery roles.

This guide operates under `context/predev-charter.md`, `context/work-classes.md`,
`context/operating-envelope.md`, and `context/boundaries.md`.

## 1. Workspace Artifacts

| Artifact | Authority | Purpose & Contents |
|---|---|---|
| `design/design-package.json` | Canonical source of truth (human + Pre-Dev agent edits via approved manifest) | Canonical Design Package (`DP-*`) holding `original_request` (`L1`/`L#`), `work_class`, `scale` (`module_anchor` or `pre_us_loop`), `as_is_inventory` (`path:line`), `hot_spots` (`HS-*`), `requirements` (`REQ-*`), `business_flows` (`FL-*`), `business_rules` (`BR-*`), `pbi_drafts`, `domain_data_model` (`ENT-*`, single `write_owner`), `state_machines`, `contracts_and_ui`, `adrs`, `spikes` (`EXP-*`/`OBS-*`), `slices` (`SL-*`), `acceptance_criteria` (`AC-*`), and `closure_targets`. |
| `design/DESIGN-LOG.md` | Append-only workspace journal | Resumable session history required for Class `M` (>1 session), `L`, and `IRREVERSIBLE` efforts: verbatim `L#` amendments, dated decisions, `HS-*` resolutions, `OBS-*` spike records, and read-back confirmations. |
| `design/business-review.md` | Compiled (`DO NOT HAND-EDIT`) | **Business Gate 1** review artifact generated from `design-package.json`. Shows verbatim `L1`/`L#` traceability, confirmed business flows (`origen != POR_DEFINIR`), resolved `BLOCKING` hot spots, out-of-scope (`OOS-*`), and zero-leak PBI drafts (`PBI_TECH_LEAK` free). |
| `design/technical-review.md` | Compiled (`DO NOT HAND-EDIT`) | **Technical Gate 2** review artifact generated from `design-package.json`. Shows `as_is_inventory` citations, `Rule R-44` single `write_owner` assignments, FSM diagrams and transition guards, API/Event/UX contracts (`aggregated_view_readonly`, `design_system_gap`), ADRs, `operating_envelope`, and `closure_targets`. |
| Bridge exports (`implementation-plan.md`, `ado-briefs/`, `adr-drafts/`, `slice-acceptance-checklist.md`, `compile-manifest.json`) | Compiled read-only handoff (`DO NOT HAND-EDIT`) | Downstream-ready outputs released only after Business Gate 1 and Technical Gate 2 pass. Consumed by project planning and delivery orchestration without manual edits. |

## 2. Gate Checks & Invariants

Before requesting **Business Gate 1**, **Technical Gate 2**, or **Bridge Handoff**, verify:

1. **Deterministic Readiness (`AI-DoR`):** Validate `design/design-package.json` against the
   active profile and confirm `0` errors before presenting Gate 1 or Gate 2.
2. **Zero Manual Drift (`DO NOT HAND-EDIT`):** Never edit `design/business-review.md`,
   `design/technical-review.md`, or compiled Bridge files by hand. Always modify
   `design/design-package.json`, re-validate, and regenerate compiled views so parity checks
   exit `0`.
3. **Zero Technical Leaks (`PBI_TECH_LEAK`):** Keep `requirements`, `business_flows`,
   `business_rules`, `pbi_drafts`, and `design/business-review.md` strictly in domain language
   (no class names, DB tables/columns, ORM/framework symbols, HTTP routes, or status codes).
4. **Zero Unresolved Blocking Questions:** Every `HS-*` item with `severity: "BLOCKING"` must
   reach `status: "RESOLVED"` via Lossless Blocking Prompts before Gate 1 closes.
5. **Spike Anti-Rot (`code_discarded: true`):** Every `throwaway_code_spike` (`EXP-SPIKE`)
   must carry a `gate_ref`, an immutable `OBS-*` finding, and `code_discarded: true` with zero
   scratch files remaining in tracked or untracked workspace paths.
6. **`AGENT-SPEC-BOUNDARY`:** Neither `design/` tools nor Pre-Dev agents ever generate
   downstream execution work-item specs (`specs/`) or production application code. Execution
   specs remain owned exclusively by the downstream delivery orchestrator after Bridge handoff.

## 3. Lifecycle & Anti-Rot Closure

- Once all slices (`SL-*`) in a Design Package complete delivery and durable knowledge is
  transferred to automated tests, context packs, ADRs, or validator rules (`closure_targets[]`),
  close the upstream Design Package cleanly per `context/work-classes.md` so stale design prose
  never accumulates as competing truth.
