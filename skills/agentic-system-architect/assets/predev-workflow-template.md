---
name: "predev-design-workflow"
version: "1.0.0"
description: "Portable gated Pre-Development workflow for __NAME__ supporting both MODULE_ANCHOR (idea-to-design-package) and PRE_US_LOOP (per-story functional and technical shaping) under HITL gates."
type: "workflow"
---

# Pre-Development Design Workflow: __NAME__

A portable, defensive Governed Pre-Development (GPD) workflow for `__NAME__`. It sequences
proportional discovery, bounded brownfield reconnaissance, optional human-gated exploratory
spikes, business and domain modeling, contract-first specification, deterministic validation,
Business Gate 1, Technical Gate 2, and read-only Bridge handoff before downstream execution
planning or code generation begins.

## Purpose

Enforces `context/predev-charter.md`, `context/work-classes.md`, `context/operating-envelope.md`,
and `context/boundaries.md` across both Two-Scale entry points:

- **`MODULE_ANCHOR` (Studio / Subsystem Baseline):** End-to-end design from product brief to a
  validated Design Package (`design/design-package.json`) and compiled Bridge handoff.
- **`PRE_US_LOOP` (Embedded Story Shaping):** Incremental User Story delta shaping paired with
  target architect and PM roles against an existing module anchor (with strict Class `S`
  fast-track eligibility vs. `M`/`L`/`IRREVERSIBLE` ceremony).

All Pre-Dev steps preserve `AGENT-SPEC-BOUNDARY`: this workflow emits `design/` packages and
read-only Bridge artifacts, never downstream execution work-item specs (`specs/`) or
production application code.

## Actors

| Actor | Role | Responsibility |
|---|---|---|
| `solution-designer` / `business-analyst-agent` | agent | Executes discovery, recon, `EXP-PROBE`, domain/business modeling, contract alignment, validation, and handoff (`solution-designer` in Studio; `business-analyst-agent` paired with target architect/PM in Pack). |
| `human-reviewer` | human | Holds Manifest / Spike Gate, **Business Gate 1** (`design/business-review.md`), and **Technical Gate 2** (`design/technical-review.md`); resolves `BLOCKING` `POR_DEFINIR` hot spots on the six consequential axes. |
| `escalation-lead` | human | Escalation contact named in `context/boundaries.md`; adjudicates gate rejections, boundary breaches, or budget/oscillation exits. |

## Gate Map

| Step id | Class | Why it is gated |
|---|---|---|
| `manifest-and-spike-gate` | GATE | Approves the phase manifest (Class `S` inline or `M`/`L`/`IRREVERSIBLE` hard stop) and any optional `EXP-SPIKE` scratch authorization (`gate_ref`) before writes. |
| `execute-optional-spike` | IRREVERSIBLE | Executes scratch spike code in OS temp or granted git-ignored scratch path; requires `gate_ref` and mandatory deletion (`code_discarded: true`). |
| `business-gate-1` | GATE | Freezes verbatim `L1`/`L#` requirements, confirmed business flows, resolved `BLOCKING` hot spots, and zero-leak PBI drafts (`design/business-review.md`). |
| `technical-gate-2` | GATE | Freezes `write_owner` boundaries (`Rule R-44`), FSMs, API/Event/UX contracts, `operating_envelope`, and `closure_targets[]` (`design/technical-review.md`). |
| `release-bridge-handoff` | IRREVERSIBLE | Commits the approved Design Package and read-only Bridge outputs to downstream consumption while honoring `AGENT-SPEC-BOUNDARY`. |

## Definition

The first fenced `json` block below is the machine-validatable workflow definition checked by
`hitl_gate_validator.py`:

```json
{
  "name": "__NAME__-predev-workflow",
  "version": "1.0.0",
  "steps": [
    {
      "id": "triage-and-intent",
      "type": "action",
      "description": "Phase 1 DISCOVERY (read-only): Load context/predev-charter.md, context/work-classes.md, and context/operating-envelope.md; apply Resume Test and Six High-Risk Items to triage Work Class (S, M, L, or IRREVERSIBLE) and Two-Scale mode (MODULE_ANCHOR vs PRE_US_LOOP); capture verbatim L1/L# owner quotes.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "bounded-recon-and-probe",
      "type": "action",
      "description": "Phase 1 DISCOVERY (read-only): Perform bounded brownfield recon (path:line citations) and optional read-only EXP-PROBE under AML.T0051 untrusted-data isolation, S2 secret exclusion, and S9 non-expansion; log unresolved items as POR_DEFINIR hot spots (HS-*) and promote work class upward if hidden risks emerge.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["triage-and-intent"]
    },
    {
      "id": "manifest-and-spike-gate",
      "type": "gate",
      "description": "Phase 2 MANIFEST and Phase 3 HUMAN GATE: Present target design/ files, checks, risks, rollback plan, and any requested EXP-SPIKE (falsifiable question, fixed budget, OS temp or granted git-ignored scratch path). Hard stop until human-reviewer explicitly approves.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["bounded-recon-and-probe"]
    },
    {
      "id": "execute-optional-spike",
      "type": "action",
      "description": "Phase 4 OPTIONAL EXP-SPIKE (IRREVERSIBLE if executed): If authorized by gate_ref, run bounded throwaway scratch code strictly in OS temp or the spec-granted git-ignored scratch path, record immutable OBS-* findings in design/DESIGN-LOG.md, and delete all scratch code (code_discarded: true). Record zero-write no-op if no spike was requested.",
      "irreversible": true,
      "requires_approval": true,
      "rollback": "Delete every scratch spike file created in the OS temp directory or granted git-ignored scratch path, confirm clean workspace status with zero leftover scratch files, log code_discarded: true in design/DESIGN-LOG.md, and escalate any residual workspace mutation.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["manifest-and-spike-gate"]
    },
    {
      "id": "verify-spike-discard",
      "type": "check",
      "description": "Verify every throwaway EXP-SPIKE carries gate_ref and code_discarded: true, confirm zero scratch artifacts remain in tracked or untracked workspace paths, and ensure OBS-* learnings feed ADRs or contracts rather than application code.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["execute-optional-spike"]
    },
    {
      "id": "shape-business-and-domain-model",
      "type": "action",
      "description": "Phase 4 IMPLEMENTATION (Modeling): Author canonical JSON in design/design-package.json and design/DESIGN-LOG.md covering EARS requirements (source_quote_id), confirmed business flows (origen != POR_DEFINIR), zero-leak PBI drafts (zero PBI_TECH_LEAK), Ubiquitous Language, single write_owner entities (Rule R-44), and deterministic FSMs.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["verify-spike-discard"]
    },
    {
      "id": "author-contracts-and-validate",
      "type": "action",
      "description": "Phase 4 IMPLEMENTATION (Contracts & Validation): Author API/Event/UX contracts (aggregated_view_readonly, design_system_gap), acyclic slices, acceptance criteria, and closure_targets[]; validate canonical JSON deterministically and generate design/business-review.md and design/technical-review.md (bounded retries max 3; stop on no_progress or oscillation).",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["shape-business-and-domain-model"]
    },
    {
      "id": "business-gate-1",
      "type": "gate",
      "description": "HUMAN GATE (Business Gate 1): Hard stop on design/business-review.md. human-reviewer verifies L1/L# traceability, confirmed business flows, zero unresolved BLOCKING hot spots, out-of-scope boundaries, and zero PBI_TECH_LEAK tokens before technical design freezes.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["author-contracts-and-validate"]
    },
    {
      "id": "technical-gate-2",
      "type": "gate",
      "description": "HUMAN GATE (Technical Gate 2): Hard stop on design/technical-review.md. human-reviewer approves brownfield inventory citations, single write_owner boundaries, FSM transitions and negative checks, API/Event/UX contracts, operating_envelope, closure_targets, and AGENT-SPEC-BOUNDARY compliance.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["business-gate-1"]
    },
    {
      "id": "release-bridge-handoff",
      "type": "action",
      "description": "BRIDGE HANDOFF (IRREVERSIBLE upstream commitment): Freeze the Gate 1 and Gate 2 approved Design Package and release read-only Bridge artifacts (implementation-plan.md, ado-briefs/, adr-drafts/, slice-acceptance-checklist.md) to downstream planning/architect consumption while strictly respecting AGENT-SPEC-BOUNDARY (zero writes to specs/).",
      "irreversible": true,
      "requires_approval": true,
      "rollback": "Mark the released Design Package revision superseded in design/design-package.json, append a retraction notice in design/DESIGN-LOG.md, re-generate Bridge artifacts, and notify downstream owners to halt execution spec generation; any version-control revert awaits an explicit human order.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["technical-gate-2"]
    },
    {
      "id": "self-review-and-handoff",
      "type": "check",
      "description": "Phase 5 SELF-REVIEW & HANDOFF: Confirm zero manual-edit drift on compiled views, verify code_discarded: true on all spikes, confirm zero files exist under specs/, diff touched paths against the manifest, and emit the structured handoff report.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["release-bridge-handoff"]
    }
  ],
  "escalation": {
    "contact": "human-reviewer / escalation-lead (per context/boundaries.md)",
    "trigger": "Gate rejection at manifest-and-spike-gate, business-gate-1, or technical-gate-2; unresolved BLOCKING POR_DEFINIR hot spots; AI-DoR no_progress or oscillation; SPIKE_NOT_DISCARDED failure; or any AGENT-SPEC-BOUNDARY / AML.T0051 / S2 breach."
  }
}
```

## Rollback Plan

- **Discovery & Modeling (`triage-and-intent`, `bounded-recon-and-probe`, `shape-business-and-domain-model`, `author-contracts-and-validate`):** Discovery and `EXP-PROBE` perform zero writes. Edits under `design/` affect only local workspace files; restore by updating `design/design-package.json` and regenerating compiled views (any version-control checkout requires an explicit human order).
- **Optional `execute-optional-spike`:** Delete all scratch files in the OS temp or granted git-ignored scratch directory, verify clean workspace status, and record `code_discarded: true` in `design/DESIGN-LOG.md`.
- **Bridge Freeze (`release-bridge-handoff`):** Mark the Design Package revision superseded in `design/design-package.json`, log the retraction in `design/DESIGN-LOG.md`, regenerate Bridge views, and notify downstream planners and architects to pause consumption.

## Escalation

- **Contact:** The `human-reviewer` and escalation role declared in `context/boundaries.md`.
- **Triggers:** Any gate rejection, unresolved `BLOCKING` hot spots on the six consequential axes, `no_progress` across 2 cycles, A-B-A-B `oscillation`, `budget` ceiling, `SPIKE_NOT_DISCARDED`, manual-edit drift on compiled Markdown views, or `AGENT-SPEC-BOUNDARY` violations.
- **Payload:** Workflow name, failing step id, current phase, Work Class, counters, last observation, and the single blocking decision required from the human.
