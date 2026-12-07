# SPEC-UP-06: Canonical JSON Compilation, Domain Profiles & Pre-Dev Benchmarking

**Document:** `standards/upstream-agentic-standard/spec/spec-up-06-profiles-compilation-conformance.md`
**Identifier:** `SPEC-UP-06`
**Version:** `1.0.0`
**Date:** `2026-12-07`
**Scope:** Canonical Compilation, Anti-Manual-Edit Detection, Pluggable Profiles, Script Contract, and Pre-Dev Friction Benchmarking
**Evidence Mapping:** `[SRC-UP-07]`, `[SRC-UP-12]`, `[INT-UP-01]`, `[INT-UP-03]`

---

## 1. Purpose and RFC 2119 Conformance

This specification governs how canonical JSON Design Packages compile into human-reviewable and ecosystem-consumable Markdown artifacts without drift, how pluggable domain profiles extend validation without hardcoding business verticals, and how pre-development friction is benchmarked offline.

---

## 2. Canonical JSON Source & Deterministic Compiler Contract

1. Structured JSON files conforming to `conformance/schemas/design-package.schema.json` MUST be the sole editable source of truth for Class `M`, `L`, and `IRREVERSIBLE` Design Packages.
2. `scripts/design_package_compiler.py` MUST satisfy Python 3.8+ stdlib-only rules (`C1`-`C8`) and emit deterministic outputs with a `DO NOT HAND-EDIT` header banner:
   - `business-review.md`: Gate 1 human review view (`L1`, EARS, flows, rules, hot spots, PBI drafts) containing zero technical identifiers.
   - `technical-review.md`: Gate 2 human review view (as-is recon, DDD ownership matrix, auto-generated Mermaid `stateDiagram-v2` and `erDiagram`, API/Event/UI contracts, ADRs, Operating Envelope, Traceability Matrix).
   - `implementation-plan.md`: target ecosystem implementation plan rendered directly from the JSON AST (preventing cross-section contradictions like `INT-UP-03`).
   - `ado-briefs/`, `adr-drafts/`, and `slice-acceptance-checklist.md`.
   - `compile-manifest.json`: SHA-256 digests of the source JSON and every emitted file.
3. **Anti-Manual-Edit Verification (`--check`):** Running `design_package_compiler.py --check --out <dir>` MUST re-render outputs in memory and verify SHA-256 parity against `compile-manifest.json` and disk files. Missing, stale, or manually modified files MUST exit `1` (`E-OUTPUT-MISSING`, `E-OUTPUT-STALE`, `E-OUTPUT-FOREIGN`).

---

## 3. Pluggable Domain Profiles (`conformance/profiles/*.json`)

1. Domain-specific checks MUST live in data-driven JSON profile files conforming to `profile.schema.json`, never hardcoded inside generic validation engines. Core invariants such as `SPIKE_NOT_DISCARDED` remain unconditional and MUST NOT be relaxed by any profile.
2. The v1 reference profile `conformance/profiles/enterprise-erp.json` MUST encode:
   - `require_tenant_aware_aggregate_roots`: `true`
   - `forbid_mutating_in_aggregated_view`: `true`
   - `require_aggregated_view_readonly_state`: `true`
   - `require_permission_on_mutations`: `true`
   - `forbidden_local_route_prefixes`: `["/cnd/"]`
   - `require_design_system_proposal_on_gap`: `true`
   - `pbi_forbidden_patterns`: regex/literal patterns flagging leaked technical terms (`DbContext`, `Erp.Domain`, `Erp.Infrastructure`, `MediatR`, `Mapster`, `EntityTypeConfiguration`, `HTTP \d{3}`, `/erp/`, `/cnd/`, `CommandHandler`, `QueryHandler`, `SaveChangesAsync`).

---

## 4. Offline Pre-Dev Friction Benchmark Contract (`predev_bench.py`)

To govern process thresholds by measured evidence rather than intuition (`R8` in `planning/paradigm-convergence/blueprint.md`):
1. A sibling offline script (`scripts/predev_bench.py`, Wave 2) MUST follow the exact contract of `scripts/friction_bench.py`: Python 3.8+ stdlib-only (`C1`-`C8`), offline, `--help` and `--json`, explicit `"n/a"` for unrecorded metrics, and **no composite score**.
2. Tracked dimensions per engagement: `owner_questions`, `gate_review_rounds`, `blocking_por_definir_count`, `work_class_escalations` (`S->M->L`), `post_handoff_design_defects`, and `scope_deviations`.
3. Reports MUST link by engagement identifier alongside `friction_bench.py` execution metrics so upstream rigor can be evaluated against downstream rework.
