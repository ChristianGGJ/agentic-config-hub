# Traceability Matrix: Upstream Agentic Standard

**Document:** `standards/upstream-agentic-standard/conformance/traceability_matrix.md`
**Version:** `1.1.0`
**Date:** `2026-12-07`

---

## 1. Invariant-to-Spec-to-Oracle Traceability

| Invariant / Spec | Normative Rule | Schema Anchor | Validator Error Code(s) | Conformance Fixture(s) / Test Anchor |
|---|---|---|---|---|
| `I-UP-01` / `SPEC-UP-01` section 4.4 | Zero silent invention; `BLOCKING` hot spots (`status != RESOLVED`) & `POR_DEFINIR` flows halt gate | `hot_spots[]`, `business_flows[].origen` | `BLOCKING_OPEN_QUESTION`, `UNCONFIRMED_BUSINESS_FLOW` | `invalid/blocking-open-question.json`, `valid/coni-minimal-design-package.json` |
| `I-UP-02` / `SPEC-UP-05` section 3 | Deterministic `AI-DoR` oracle report bound to artifact SHA-256 digests | `aidor-report.schema.json` (`package_sha256`, `profile_sha256`) | `SCHEMA_INVALID`, all oracle codes | `valid/coni-minimal-design-package.json`, `tests/test_design_package_validator.py` |
| `I-UP-03` / `SPEC-UP-01` section 4.1 | Work-class proportionality (`S/M/L/IRREVERSIBLE`), Resume Test + 6 High-Risk items, Class `S` `D-UP-04` gates | `work_class`, `scale`, `resume_test` | `SCHEMA_INVALID` | `valid/coni-minimal-design-package.json` |
| `I-UP-04` / `SPEC-UP-02` section 2 | Business vs. technical separation; zero tech leaks in PBIs/requirements/flows | `pbi_drafts[]`, `requirements[]`, `business_flows[]`, `business_rules[]` | `PBI_TECH_LEAK` | `invalid/pbi-tech-leak.json`, `valid/coni-minimal-design-package.json` |
| `I-UP-05` / `SPEC-UP-05` section 5 | Anti-rot closure to durable homes (`automated_test`, `context_pack`, `adr`, `validator_rule`, or justified `none`) | `closure_targets[]` | `SCHEMA_INVALID` | `valid/coni-minimal-design-package.json`, `tests/test_design_package_validator.py` |
| `SPEC-UP-01` section 4.2, 4.5 | Bounded brownfield recon (`path:line`, `S9`) and dependency-free `DESIGN-LOG.md` | `as_is_inventory[]` | `SCHEMA_INVALID` | `valid/coni-minimal-design-package.json` |
| `SPEC-UP-01` section 4.3 | Verbatim `L1` intent chain (`REQ-*` -> `source_quote_id`) | `original_request`, `requirements[].source_quote_id` | `INTENT_CHAIN_BROKEN` | `valid/coni-minimal-design-package.json`, `tests/test_design_package_validator.py` |
| `SPEC-UP-01` section 4.6 | Governed exploratory spikes (`EXP-PROBE`, `EXP-SPIKE` with `gate_ref`); throwaway code unconditionally discarded | `spikes[]` (`spike-record.schema.json`) | `SPIKE_NOT_DISCARDED`, `SCHEMA_INVALID` | `valid/coni-minimal-design-package.json`, `tests/test_design_package_validator.py` |
| `SPEC-UP-02` section 4.1-4.3 | Ubiquitous language, Context Map, entity roles, and unique `write_owner` (R-44 defense) | `domain_data_model` (`ubiquitous_language`, `context_map`, `entities[]`) | `DOMAIN_WRITE_OWNER_COLLISION` | `invalid/ownership-collision-r44.json`, `valid/coni-minimal-design-package.json` |
| `SPEC-UP-03` section 2.2-2.6 | Reachable FSM, no non-terminal dead ends, complete guards/actors/permissions, tested prohibited transitions, cascade integrity | `state_machines[]` (`state-machine.schema.json`) | `FSM_UNREACHABLE_STATE`, `FSM_DEAD_END`, `FSM_TRANSITION_INCOMPLETE`, `FSM_CASCADE_INVALID`, `FSM_PROHIBITED_UNTESTED` | `invalid/fsm-deadend-and-missing-guard.json`, `valid/coni-minimal-design-package.json` |
| `SPEC-UP-03` section 3-4 | Decision tables, logical `fields[]` (`constraints`, `cross_aggregate_strategy`), multi-tenancy | `decision_tables[]`, `domain_data_model.entities[].fields` | `SCHEMA_INVALID`, `PROFILE_VIOLATION` | `valid/coni-minimal-design-package.json` |
| `SPEC-UP-04` section 2 | UX screen contracts, aggregated-view read-only (`CompanyId = 0`), `design_system_gap` gate | `contracts_and_ui.ux_screens[]` (`contracts-ui.schema.json`) | `UX_AGGREGATED_MUTATION_FORBIDDEN`, `UX_DESIGN_SYSTEM_GAP_UNGATED` | `valid/coni-minimal-design-package.json`, `tests/test_design_package_validator.py` |
| `SPEC-UP-04` section 3 | API/event contracts, pre-impl ADRs, Operating Envelope & Grimm ODD fitness patterns | `contracts_and_ui`, `adrs[]`, `operating_envelope` | `SCHEMA_INVALID`, `ORPHAN_REFERENCE` | `valid/coni-minimal-design-package.json` |
| `SPEC-UP-04` section 4 | 100% bidirectional traceability & zero intra-package contradictions | `contracts_and_ui`, `state_machines`, `acceptance_criteria` | `ORPHAN_REFERENCE`, `CROSS_REF_CONTRADICTION`, `TRACEABILITY_GAP` | `invalid/pdf-rule-contradiction.json`, `valid/coni-minimal-design-package.json` |
| `SPEC-UP-05` section 2-4 | Acyclic vertical slice DAG, Developer Pre-US Loop, strict boundary (`AGENT-SPEC-BOUNDARY`) | `slices[].depends_on` | `SLICE_CYCLE` | `valid/coni-minimal-design-package.json`, `tests/test_design_package_compiler.py` |
| `SPEC-UP-06` section 2 | Deterministic compilation + SHA-256 `--check` anti-manual-edit | `compile-manifest.json` | `E-OUTPUT-FOREIGN`, `E-OUTPUT-STALE`, `E-OUTPUT-MISSING` | `tests/test_design_package_compiler.py` |
| `SPEC-UP-06` section 3 | Pluggable `enterprise-erp` profile rules (`TenantAwareEntity`, `/cnd/` ban, permissions) | `conformance/profiles/enterprise-erp.json` (`profile.schema.json`) | `PROFILE_VIOLATION` | `conformance/profiles/enterprise-erp.json`, `tests/test_design_package_validator.py` |
| `SPEC-UP-06` section 4 | Offline Pre-Dev friction benchmark contract (`predev_bench.py`, Wave 2) | `design-package.schema.json` / engagement logs | `n/a` (measurement contract) | Deferred to Wave 2 (`predev_bench.py`) |
