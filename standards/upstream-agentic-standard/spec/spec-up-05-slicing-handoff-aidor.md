# SPEC-UP-05: Vertical Slicing, Developer Pre-US Loop, AI-DoR & Handoff

**Document:** `standards/upstream-agentic-standard/spec/spec-up-05-slicing-handoff-aidor.md`
**Identifier:** `SPEC-UP-05`
**Version:** `1.0.0`
**Date:** `2026-12-07`
**Layer Covered:** `U6` (Vertical Slicing, Developer Pre-US Loop, Deterministic `AI-DoR`, Bridge Handoff, Closure)
**Evidence Mapping:** `[SRC-UP-06]`, `[SRC-UP-07]`, `[INT-UP-02]`, `[INT-UP-04]`

---

## 1. Purpose and RFC 2119 Conformance

This specification defines **Layer U6**: slicing an approved upstream design into acyclic vertical increments, executing the `Developer Pre-US Loop`, gating readiness with the deterministic `AI-DoR` oracle, bridging into downstream execution ecosystems without invading execution spec ownership, and closing durable knowledge.

---

## 2. Vertical Slicing & Acceptance Matrix (`slices[]`, `acceptance_criteria[]`)

1. Each slice (`SL-*`) in `slices[]` MUST represent a vertically verifiable deliverable (`title`, `work_class`, `depends_on[]`, `req_ids[]`, `entity_ids[]`, `operation_ids[]`, `screen_ids[]`, `ac_ids[]`, `pbi_id`).
2. The `depends_on[]` graph across `slices[]` MUST be a DAG (`SLICE_CYCLE`).
3. Every `AC-*` in `acceptance_criteria[]` MUST use structured `given`, `when`, `then`, `kind` (`happy_path`, `business_rule_rejection`, `illegal_transition`, `tenant_isolation`, `ui_state`), and `req_ids[]` / `rule_ids[]`.
4. **Testing Cardinality (`I-UP-02` / ODD):** Size acceptance checks by the requested rules -- at least one RED test criterion per requested rule and one negative criterion per prohibited FSM transition, avoiding ungrounded synthetic padding.

---

## 3. Developer Pre-US Loop

Before starting downstream development on any User Story:
1. **Load Anchor & Recon:** Load the module's `Module Domain Anchor` (if it exists) and run bounded Brownfield Recon.
2. **Triage Class:** Apply the Resume Test + 6 High-Risk items (`SPEC-UP-01` section 4.1). Use Class `S` fast-track only if all `D-UP-04` conditions hold; otherwise run Class `M`, `L`, or `IRREVERSIBLE` depth.
3. **Resolve Blocking Gaps:** Triage any `POR_DEFINIR` hot spot or `EXP-*` spike before freezing contracts.
4. **Validate `AI-DoR`:** Run `design_package_validator.py --strict` against the active domain profile.

---

## 4. Bridge Handoff Boundary (Strict Separation from Execution Specs)

1. Once `AI-DoR` passes and Human Gates approve the package, `design_package_compiler.py` emits:
   - Business & Technical review Markdown views (`business-review.md`, `technical-review.md`),
   - Target `implementation-plan.md` compiled from the single JSON AST,
   - Clean ADO Brief drafts (`ado-briefs/<PBI-ID>.md` business-only, `ado-briefs/<SL-ID>-tasks.md` technical),
   - ADR drafts (`adr-drafts/<ADR-ID>.md`),
   - Per-slice `A#` acceptance checklists (`slice-acceptance-checklist.md`).
2. **Strict Boundary (`AGENT-SPEC-BOUNDARY`):** Upstream Pre-Dev tools and agents MUST NOT write downstream execution work-item specs (`agentic/specs/*.md` or `planning/<engagement>/specs/HUB-*.md`). Authoring and assigning execution specs remains exclusively owned by the downstream orchestrator (`tech-lead-agent` or `cs-agentic-system-architect`).

---

## 5. Anti-Rot Closure (`closure_targets[]`)

Consistent with `standards/spec-lifecycle.md`:
- Every Design Package MUST declare `closure_targets[]` mapping each `REQ-*`/`BR-*`/`INV-*` to its durable post-delivery home (`automated_test`, `context_pack`, `adr`, `validator_rule`, or `none`).
- Any `closure_targets[]` entry with `home_type: "none"` MUST carry a non-trivial justification in `pointer` explaining why no durable home is needed (at least 12 characters; bare `"none"`, `"n/a"`, or `"see notes"` is rejected).
- Once downstream slices close, durable truth lives in executable tests, ADRs, and `context/`, allowing the upstream session package to transition to `exited` without leaving stale prose behind.
