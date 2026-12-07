# Wave 1 Sources Catalog: Upstream Agentic Standard

**Document:** `standards/upstream-agentic-standard/context/wave1_sources_catalog.md`
**Standard:** `upstream-agentic-standard` (`GPD Pre-Dev`)
**Version:** `1.0.0`
**Date:** `2026-12-07`
**Status:** Normative Evidence Baseline (Hub Plane)

---

## 1. Purpose

This catalog pins every external methodology, specification, critique, and internal repository artifact that grounds `SPEC-UP-01` through `SPEC-UP-06`. Every external claim carries an explicit source URL and access/publication date per hub audit rules (`CLAUDE.md` Phase 3 audit standard).

---

## 2. External Sources

### 2.1 Spec-Driven Development (SDD) & Enterprise Brownfield Critiques

| ID | Source | Author / Maintainer | Date | Supports |
|---|---|---|---|---|
| `[SRC-UP-01]` | `https://github.com/github/spec-kit` (`spec-driven.md`) | GitHub | Fetched `2026-11-08` (referenced `2026-12-07`) | Constitution guardrails, test-first specs, explicit clarification gate (`[NEEDS CLARIFICATION]` blocking) before design. |
| `[SRC-UP-02]` | `https://kiro.dev/docs/specs` | AWS Kiro | `2026-10-15` | `requirements -> design -> tasks` artifact separation, EARS syntax (`WHEN ... IF ... THE SYSTEM SHALL ...`), requirement-to-task traceability. |
| `[SRC-UP-03]` | `https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html` | Birgitta Boeckeler | `2025-10-15` | Three SDD maturity levels (`spec-first`, `spec-anchored`, `spec-as-source`), markdown review overhead critique, brownfield implicit-contract risk, and change-scoped specs. |
| `[SRC-UP-04]` | `https://www.thoughtworks.com/radar` (SDD, Spec Kit, OpenSpec) | Thoughtworks | `2025-11` / `2026-04` | OpenSpec brownfield delta-spec pattern (`Added/Modified/Removed`) and archive merge; warnings on instruction bloat and context rot. |
| `[SRC-UP-05]` | `https://marmelab.com/blog/2025/11/12/spec-driven-development-waterfall-strikes-back.html` | Francois Zaninotto | `2025-11-12` | Critique of uniform BDUF ("Waterfall Strikes Back") when heavy ceremony is forced onto small changes. |
| `[SRC-UP-06]` | `https://oreillyradar.substack.com/p/when-ai-writes-the-code-specifications` | Eisele (O'Reilly Radar) | `2026-08-17` | Ephemeral specifications: migrating durable knowledge into tests/validators/ground-truth at closure. |

### 2.2 Expanded Organic-Driven Development (ODD) & Related Paradigms

| ID | Source | Author / Maintainer | Date | Supports |
|---|---|---|---|---|
| `[SRC-UP-07]` | `https://github.com/Gentleman-Programming/gentle-ai` (MIT license; `docs/usage.md`, `docs/trigger-rules.md`, `odd/tasks/task-size-canon.md`, `bench/`) and `https://github.com/Gentleman-Programming/gentle-shell/issues/1713` | Gentleman Programming | Fetched `2026-11-08` (`main`, issue `#1713` `2026-10-03`) | Organic-Driven Development: Resume Test + 6 High-Risk items, paraphrase-loss prevention (`#1713`), evidence budget, lossless blocking prompts, read-back verification, testing cardinality, offline friction benchmark. (External dependencies like Engram and YOLO modes explicitly rejected under Hub `I6`/`I3`). |
| `[SRC-UP-08]` | `https://www.infoq.com/articles/observability-driven-development/` & `https://threadreaderapp.com/thread/1822853911172284683` | Charity Majors | `2019-01-31` / `2024-08-12` | Observability-Driven Development: "done" requires runtime/operational observation (`Slice 0` / telemetry hooks), not merge alone. |
| `[SRC-UP-09]` | `https://www.jasss.org/23/2/7.html` (DOI `10.18564/jasss.4259`) | Grimm et al. | `2020-03-31` | ODD Protocol (Overview, Design concepts, Details): mandatory rationale per design element and `patterns` as fitness-for-purpose criteria. |
| `[SRC-UP-10]` | `https://www.ccam.eu/new-iso-standard-regarding-specification-for-operational-design-domain/` (ISO 34503 / SAE J3016) | CCAM / ISO | `2023` | Operational Design Domain: bounded operating envelope, out-of-envelope detection signals, and minimal-risk fallback condition. |
| `[SRC-UP-11]` | `https://github.com/artificial-intelligence-engineering/pocli/issues/34` | javiroman | `2026-11-04` | Exploratory `EXP-* / OBS-*` lane paired with normative SDD under governed agentic development (adopted as bounded Read-only Probe + Throwaway Code Spike). |
| `[SRC-UP-12]` | `https://arxiv.org/abs/2411.13768` | Xia, Lu, Zhu et al. | v1 `2024-11-21` / v3 `2025-11-17` | EDDOps: continuous evaluation and closing the loop between specification, test/eval datasets, and production observations. |

### 2.3 Classical Software & Domain Engineering Standards

| ID | Source | Author | Date | Supports |
|---|---|---|---|---|
| `[SRC-UP-13]` | *Domain-Driven Design: Tackling Complexity in the Heart of Software* (Addison-Wesley, ISBN 0-321-12521-5) | Eric Evans | `2003` (reference canon) | Ubiquitous Language, Bounded Contexts, Context Maps, Aggregate Roots, Entities, Value Objects, Invariants. |
| `[SRC-UP-14]` | *Introducing EventStorming* (`https://www.eventstorming.com/`) | Alberto Brandolini | `2013-2021` (accessed `2026-12-07`) | Timeline modeling of Actors -> Commands -> Policies -> Domain Events -> Read Models and Hot Spots. |
| `[SRC-UP-15]` | `https://c4model.com/` | Simon Brown | Accessed `2026-12-07` | C4 Model (System Context, Containers, Components) in text/Mermaid for AI spatial awareness. |
| `[SRC-UP-16]` | `https://arc42.org/` | Gernot Starke & Peter Hruschka | Accessed `2026-12-07` | Quality goals, cross-cutting constraints (multi-tenancy, idempotency, auditability), runtime views. |
| `[SRC-UP-17]` | `https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions` | Michael Nygard | `2011-11-15` | Architecture Decision Records (ADRs): context, decision, alternatives considered, consequences. |
| `[SRC-UP-18]` | `https://spec.openapis.org/` & `https://www.asyncapi.com/` | OpenAPI / AsyncAPI Initiatives | Accessed `2026-12-07` | Contract-First HTTP API and asynchronous domain event contracts as immutable boundaries before code generation. |

---

## 3. Internal Repository Evidence Baseline

| ID | Repository Path | Date | Evidence Established |
|---|---|---|---|
| `[INT-UP-01]` | `planning/paradigm-convergence/blueprint.md` | `2026-11-08` | Governed Proportional Development (GPD) verdict, invariants `I1`-`I8`, and W1-W4 convergence mechanisms. |
| `[INT-UP-02]` | `standards/ecosystem-standard.md` (v1.0.1) & `standards/spec-lifecycle.md` (v1.1.0) | `2026-11-08` / `2026-11-09` | Work classes `S/M/L/IRREVERSIBLE`, `L1 -> S# -> A# -> dod_rows -> verdict` chain, three-layer Done, and anti-rot Spec Closure. |
| `[INT-UP-03]` | `ecosystems/_local/consede-erp/agentic/context/implementation-plans/purchase-order-redesign.md` | `2026-07-16` / `2026-07-20` | Concrete intra-plan prose drift: Section 1 line 29 updated PDF generation to manual by Abastecimientos while Sections 2 and 3 (lines 52, 93) retained PDF generation on authorization; line 34 carried an inline unvalidated assumption. |
| `[INT-UP-04]` | `planning/upstream-ai-standard/scope.md` | `2026-12-07` | ERP execution gap analysis: `Origen: POR DEFINIR` deadlocks, `Disbursement.ClearReviewMark` vs. `ResultadoDelCruce` (`R-44`) write-ownership collision, non-CRUD `CONI`/`CONE` workbench UX, `CompanyId = 0` aggregated read-only defense, Two-Scale model. |
| `[INT-UP-05]` | `ecosystems/godot-game-team/workflows/idea-to-spec-pipeline.md` | `2026-07-25` | Existing hub-ecosystem planning pipeline precedent lacking formal domain, FSM, data, and UX contract layers. |
