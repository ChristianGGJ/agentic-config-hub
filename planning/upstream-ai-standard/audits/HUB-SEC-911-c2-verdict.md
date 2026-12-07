# Audit Verdict: HUB-SEC-911 (Cycle 2 Re-Audit of HUB-ARC-911 r2)

**Auditor:** `cs-agent-security-auditor` (Phase 1 - DISCOVERY, strictly read-only)
**Work Item:** `HUB-SEC-911` (`planning/upstream-ai-standard/specs/HUB-SEC-911.md`)
**Coverage:** 24 / 24 remediated files of `HUB-ARC-911` r2 read in full (100% file and line coverage), cross-checked against the Cycle 1 verdict (`planning/upstream-ai-standard/audits/HUB-SEC-911-verdict.md`) and 3 ground-truth files (`standards/ecosystem-standard.md`, `standards/spec-lifecycle.md`, `planning/paradigm-convergence/blueprint.md`). All 24 audited files are pure English and pure ASCII (`I7`); `standards/CLAUDE.md` is 184 lines (`<= 200`) and counts `8 standards` (`line 183`).

---

## 1. Disposition Table (Cycle 1 Findings `SEC911-01`..`SEC911-10`)

| Cycle 1 ID | Cycle 1 Severity | Disposition | Cycle 2 Verification Evidence |
|---|---|---|---|
| `SEC911-01` | `HIGH` | `CONFIRMED-FIXED` | `spec-up-01-proportional-discovery-brownfield.md:70` and `conformance/README.md:23` now trigger `BLOCKING_OPEN_QUESTION` for any `severity: "BLOCKING"` with `status != "RESOLVED"` (explicitly including `"POR_DEFINIR"` and `"DEFERRED"`) and forbid `"DEFERRED"` on `"BLOCKING"` hot spots. `design-package.schema.json:109-114` enforces `if severity == "BLOCKING" then status != "DEFERRED"`. |
| `SEC911-02` | `HIGH` | `CONFIRMED-FIXED` | `domain-data-model.schema.json:79-89` now requires `constraints` (`string[]`) and `cross_aggregate_strategy` (`["LocalFK", "TypedRef", "Snapshot", "None"]`); `valid/coni-minimal-design-package.json:151-155` and all 5 `invalid/*.json` fixtures populate them (`pbi-tech-leak.json:79`, `fsm-deadend-and-missing-guard.json:84`, `ownership-collision-r44.json:92,103`, `pdf-rule-contradiction.json:84`, `blocking-open-question.json:87`). `spec-up-02-business-flows-domain-modeling.md:29` and `spec-up-04-ux-contracts-traceability.md:25,27` align `MUST` vs `SHOULD` for `policies[]`, `alternate_flows[]`, `exception_flows[]`, `pickers[]`, `form_validations[]`, and `confirmation_required`. |
| `SEC911-03` | `HIGH` | `CONFIRMED-FIXED` | `spec-up-01-proportional-discovery-brownfield.md:80` restricts agent-executed `throwaway_code_spike` strictly to an isolated, git-ignored scratch directory behind a human gate (`gate_ref` REQUIRED) and mandates that any git `worktree` creation/removal MUST be executed solely by the human owner on a per-action order (`S1`/`I3`), never by an agent. `spike-record.schema.json:15-23` enforces non-empty string `gate_ref` when `mode == "throwaway_code_spike"`, and `valid/coni-minimal-design-package.json:52` supplies `gate_ref`. |
| `SEC911-04` | `MEDIUM` | `CONFIRMED-FIXED` | `require_discarded_throwaway_spikes` has been removed from `profile.schema.json:6-29` and `enterprise-erp.json:1-29`. `spec-up-01-proportional-discovery-brownfield.md:80` and `spec-up-06-profiles-compilation-conformance.md:33` declare `SPIKE_NOT_DISCARDED` an unconditional core invariant independent of domain profiles. |
| `SEC911-05` | `MEDIUM` | `PARTIAL` | The two Cycle 1 sub-cases were fixed: `pdf-rule-contradiction.json:69,165-173,193` now covers `BR-002` with `AC-002`, `ownership-collision-r44.json:68-82,160-185` now populates `ubiquitous_language`, `context_map`, `ADR-CONE-001`, and `fitness_patterns`, and `conformance/README.md:46` defines exact-set `--strict` isolation. However, all 5 `invalid/*.json` fixtures still fail exact-set isolation against `SPEC-UP-05:52` (`closure_targets[]` missing `BR-*` and `INV-*` entries; see `SEC911-05` in Section 2). |
| `SEC911-06` | `MEDIUM` | `CONFIRMED-FIXED` | `spec-up-06-profiles-compilation-conformance.md:20` and `spec-up-05-slicing-handoff-aidor.md:31` now include `IRREVERSIBLE` (`Class M, L, and IRREVERSIBLE`). `spec-up-01-proportional-discovery-brownfield.md:54` explicitly incorporates Class `S` rules from `standards/ecosystem-standard.md:49,56-57` (owner's explicit reply to inline manifest in words of record, second-party acceptance re-run, never orchestrator-owned). |
| `SEC911-07` | `MEDIUM` | `CONFIRMED-FIXED` | `conformance/traceability_matrix.md:13-30` now covers `I-UP-01..05` (`aidor-report.schema.json`, `resume_test`, `closure_targets[]`), all `SPEC-UP-01..06` normative sections (`as_is_inventory[]`, `DESIGN-LOG.md`, `EXP/OBS`, `decision_tables[]`, `adrs[]`, `operating_envelope`, `AGENT-SPEC-BOUNDARY`, `predev_bench.py`), and maps `PROFILE_VIOLATION` (`line 29`) to `conformance/profiles/enterprise-erp.json` and `tests/test_design_package_validator.py`. |
| `SEC911-08` | `MEDIUM` | `CONFIRMED-FIXED` | `aidor-report.schema.json:6-23` now requires `package_sha256` (`^[0-9a-f]{64}$`) and `profile_sha256` (`["string", "null"]`, `^[0-9a-f]{64}$`). |
| `SEC911-09` | `LOW` | `CONFIRMED-FIXED` | `wave1_sources_catalog.md:34` (`[SRC-UP-07]`) now includes `https://github.com/Gentleman-Programming/gentle-shell/issues/1713` (`issue #1713 2026-10-03`), and `line 45` (`[SRC-UP-13]`) now includes publisher and ISBN (`Addison-Wesley, ISBN 0-321-12521-5`). |
| `SEC911-10` | `LOW` | `PARTIAL` | Fixed: `(a)` `EVT-002` `IncomeReconciliationReversed` added to `valid/coni-minimal-design-package.json:263-269`; `(b)` `amendments[].id` (`^L([2-9]|[1-9][0-9]+)$`, `design-package.schema.json:74`), `as_is_inventory[].id` `minLength: 1` (`line 89`), `operating_envelope` conditional on `work_class` in `["L", "IRREVERSIBLE"]` (`lines 33-38`), and `SPEC-UP-05:53` non-trivial `none` justification rule (`>= 12` chars, rejecting `"none"`, `"n/a"`, `"see notes"`); `(c)` `cascade_target` `required: ["fsm_id", "event"]` (`state-machine.schema.json:43`); `(d)` `destructive_confirm` conditioned on `confirmation_required: true` (`spec-up-04:24`). Open: `design-package.schema.json:299` still accepts `minLength: 1` when `home_type == "none"`, and `(e)` 9 of 19 error codes in `conformance/README.md` still lack standalone `invalid/*.json` fixtures (targeted for `HUB-TLG-911` / W1-W2). |

---

## 2. Findings

| ID | Severity | Location (`file:line` / JSON path) | Finding | Proposed Fix | Addressed To |
|---|---|---|---|---|---|
| `SEC911-05` | `MEDIUM` | `standards/upstream-agentic-standard/conformance/README.md:46`; `standards/upstream-agentic-standard/spec/spec-up-05-slicing-handoff-aidor.md:52`; `standards/upstream-agentic-standard/conformance/traceability_matrix.md:17`; `conformance/tests/invalid/pbi-tech-leak.json:182-184`; `fsm-deadend-and-missing-guard.json:195-197`; `ownership-collision-r44.json:200-202`; `pdf-rule-contradiction.json:196-198`; `blocking-open-question.json:165-167` | **All 5 negative conformance fixtures violate `SPEC-UP-05` section 5 (`closure_targets[]`) and break `--strict` exact-set defect isolation.** `conformance/README.md:46` requires every `invalid/*.json` fixture in `--strict` mode to emit error codes equal to `expected_errors` with zero accidental `SCHEMA_INVALID` or `TRACEABILITY_GAP` noise. `SPEC-UP-05:52` mandates mapping *each* `REQ-*/BR-*/INV-*` in `closure_targets[]`, and `traceability_matrix.md:17` maps `I-UP-05 / SPEC-UP-05 section 5` to `SCHEMA_INVALID`. Yet every `invalid/*.json` fixture maps only `REQ-001` in `closure_targets[]` and omits its declared `BR-001` (`BR-002` in `pdf-rule-contradiction.json`) and `INV-001`, which will emit unexpected `SCHEMA_INVALID` noise when `HUB-TLG-911` enforces `I-UP-05`. | Add `closure_targets[]` rows for `BR-001`, `INV-001` (and `BR-002` in `pdf-rule-contradiction.json`) to all 5 `conformance/tests/invalid/*.json` fixtures, matching `valid/coni-minimal-design-package.json:412-418`. | `HUB-ARC-911` (`cs-agentic-system-architect` / before or alongside `HUB-TLG-911`) |
| `SEC911-10` | `LOW` | `standards/upstream-agentic-standard/conformance/schemas/design-package.schema.json:291-302`; `standards/upstream-agentic-standard/conformance/tests/invalid/` | **Remaining schema tightening and negative fixture coverage items from Cycle 1.** (1) `design-package.schema.json:299` sets `"pointer": { "type": "string", "minLength": 1 }` without a conditional `if home_type == "none" then minLength: 12` constraint, leaving `SPEC-UP-05:53` length enforcement solely to the Python validator. (2) 9 of 19 normative error codes in `conformance/README.md` (`SCHEMA_INVALID`, `INTENT_CHAIN_BROKEN`, `FSM_CASCADE_INVALID`, `UX_AGGREGATED_MUTATION_FORBIDDEN`, `UX_DESIGN_SYSTEM_GAP_UNGATED`, `TRACEABILITY_GAP`, `SLICE_CYCLE`, `SPIKE_NOT_DISCARDED`, `PROFILE_VIOLATION`) lack standalone `invalid/*.json` fixtures (unit-test coverage is currently anchored to `HUB-TLG-911` / `912`). | Enforce `"minLength": 12` when `home_type == "none"` via schema `if/then` (or verify validator enforcement in `HUB-TLG-911`), and deliver negative fixtures/unit tests for the remaining 9 error codes in `HUB-TLG-911` / W2. | `HUB-ARC-911` / `HUB-TLG-911` (`cs-agentic-system-architect`, `cs-tooling-engineer`) |
| `SEC911-11` | `LOW` | `spec-up-03-state-machines-data-model.md:26,43`; `conformance/README.md:21-39`; `conformance/schemas/state-machine.schema.json:38-50`; `conformance/schemas/aidor-report.schema.json:23` | **Minor spec-to-validator contract clarifications for `HUB-TLG-911`.** (1) `SPEC-UP-03:26` allows `cascade_target` (`{fsm_id, event}`) to reference either `state_machines[]` or a `"declared external event contract"`, whereas `conformance/README.md:30` triggers `FSM_CASCADE_INVALID` whenever `cascade_target` points to an undeclared FSM or transition/event (`state-machine.schema.json:43-47` has no `event_contract_id` property). (2) `SPEC-UP-03:43` requires `migration_class: "destructive_backfill_required"` to declare an `ADR-*` and Class `L`/`IRREVERSIBLE`, without naming which error code (`SCHEMA_INVALID` vs `PROFILE_VIOLATION`) fires on violation. (3) `aidor-report.schema.json:23` permits `"profile_sha256": null` regardless of whether `profile` is populated, relying on `HUB-TLG-911` to emit `null` only when no `--profile` file is loaded. | Clarify `FSM_CASCADE_INVALID` external-event matching and `destructive_backfill_required` error code mapping in `conformance/README.md` / `HUB-TLG-911`, and require non-null `profile_sha256` in `HUB-TLG-911` whenever a profile file is loaded. | `HUB-TLG-911` (`cs-tooling-engineer` / `cs-agentic-system-architect`) |

---

## 3. Audited Files

No shell tool is available to `cs-agent-security-auditor`; every `sha256` digest below is copied verbatim from the parent's attached `planning/upstream-ai-standard/audits/HUB-SEC-911-c2-files.txt` tool output, and every listed file was read completely during this audit.

| # | Path | `sha256` |
|---|---|---|
| 1 | `standards/upstream-agentic-standard/context/wave1_sources_catalog.md` | `393b409323a589cf02e91a2faf3a0aab8ac1b2a6ccd8094b93c0638278d7fb13` |
| 2 | `standards/upstream-agentic-standard/spec/spec-up-01-proportional-discovery-brownfield.md` | `31f1b39a3ba11cca99846a1d57976746a618b4cc5dc563e4a1d0e6b714cdeb70` |
| 3 | `standards/upstream-agentic-standard/spec/spec-up-02-business-flows-domain-modeling.md` | `73e8748dd58b761b9a8322b637a0a5760ad457acd6c56726dd2f6b37ffe520a4` |
| 4 | `standards/upstream-agentic-standard/spec/spec-up-03-state-machines-data-model.md` | `33bd903a74873d2ba0f585572d27bfaa95af2378fcf7904ca690ba45ef243329` |
| 5 | `standards/upstream-agentic-standard/spec/spec-up-04-ux-contracts-traceability.md` | `0723cbb7570cf08a03c8daa3749ee1e5046d6d20bfc9858094df3b77df0e52b6` |
| 6 | `standards/upstream-agentic-standard/spec/spec-up-05-slicing-handoff-aidor.md` | `c55bd40b2d5365ea9630af1dab3deceb8fe1c9dc30bcb58e5c3c661b8643bf28` |
| 7 | `standards/upstream-agentic-standard/spec/spec-up-06-profiles-compilation-conformance.md` | `2c007a5f69c371bd00c15d494572205b4363d801b0d094db0e95a502ba860c5c` |
| 8 | `standards/upstream-agentic-standard/conformance/README.md` | `a7368ca877cf994b02b393e5f607c9d9c3ea1e7dd7a35503819920d75e592913` |
| 9 | `standards/upstream-agentic-standard/conformance/traceability_matrix.md` | `2189e7c0599427eb8d5bf2d5e7af52650d18e86ea9423dea815f72682157eb756` |
| 10 | `standards/upstream-agentic-standard/conformance/schemas/design-package.schema.json` | `86d81704627aff169f9d8232f438a31bb437f1ebf68e419da20cdcc011fdfdef` |
| 11 | `standards/upstream-agentic-standard/conformance/schemas/state-machine.schema.json` | `0c53bdb9ba71c245d9fb01728ea36de6ae9561ef51b1fb5bdbeee527ec8f31fe` |
| 12 | `standards/upstream-agentic-standard/conformance/schemas/domain-data-model.schema.json` | `5fc7bcc956bd0daffb20f0e4dfb99613dafe43e152038d68e102c2727f0940f8` |
| 13 | `standards/upstream-agentic-standard/conformance/schemas/contracts-ui.schema.json` | `7ae0ddf25bf305472136f26eae65991c121592f70f9132a7528cae4783011fda` |
| 14 | `standards/upstream-agentic-standard/conformance/schemas/aidor-report.schema.json` | `0d05712c055a5b76eaf5affb13c0758133a81920f45f188e4c0781edab00ebe3` |
| 15 | `standards/upstream-agentic-standard/conformance/schemas/profile.schema.json` | `006384a9e2200e8d051a0c7dfe8c7d469c5df8b562a69284d53d67206c762a58` |
| 16 | `standards/upstream-agentic-standard/conformance/schemas/spike-record.schema.json` | `5ef2f9beb6b01d37fe80acacb0c584bf81ca70888b981b7e2fa14a14212d83b1` |
| 17 | `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json` | `b5d88dd77227f0d86fe40801ee4939b846d38491fe31b457792ac89c939ff32e` |
| 18 | `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json` | `25b389c941cc92fa85ec72b994a2b4a6118980c7530f2d64602024cb9f3c597c` |
| 19 | `standards/upstream-agentic-standard/conformance/tests/invalid/pbi-tech-leak.json` | `4b52df321dd2b9a7b7055bcd15b4e32ce96d68e195805a83bf214b85ea975eba` |
| 20 | `standards/upstream-agentic-standard/conformance/tests/invalid/fsm-deadend-and-missing-guard.json` | `cf1a734c9ab67509eac7168642ac2a974202f85e0b7b4eaa4d3b1e46d9ebd0cc` |
| 21 | `standards/upstream-agentic-standard/conformance/tests/invalid/ownership-collision-r44.json` | `980986b0202f567fc85d6de6e07552c2cc70389673c51a78fcac8d1b4d9301a2` |
| 22 | `standards/upstream-agentic-standard/conformance/tests/invalid/pdf-rule-contradiction.json` | `60c84f835d33ae279a9d06d4a2405e1ccb503fd615ef506ba8a6f69baccacdee` |
| 23 | `standards/upstream-agentic-standard/conformance/tests/invalid/blocking-open-question.json` | `c6fcb0b6709bd069014b2c1641a3959e4d0a837ee27aadb51190d33ad55196de` |
| 24 | `standards/CLAUDE.md` | `27526f730dac007b30a2928f27057417ec096142050963827dd3cc65852e8fba` |

---

## 4. Verdict

VERDICT: PASS_WITH_RISKS

*(Per `HUB-SEC-911.md` verdict rule: zero `CRITICAL` and zero `HIGH` findings remain -- `SEC911-01`, `SEC911-02`, and `SEC911-03` are `CONFIRMED-FIXED`; one `MEDIUM` finding remains open -- `SEC911-05` partial remediation on `closure_targets[]` isolation across the 5 `invalid/*.json` fixtures.)*

---

## 5. Open Questions

1. Should `HUB-ARC-911` add the missing `BR-*` and `INV-*` entries to `closure_targets[]` across the 5 `invalid/*.json` fixtures before `HUB-TLG-911` implements the validator, or let `HUB-TLG-911` fix/verify them when building the conformance suite?
2. For `SPEC-UP-03` section 2.5 (`cascade_target`), when `cascade_target` points to an external aggregate event rather than a local `state_machines[]` entry, should `HUB-TLG-911` match `cascade_target.event` against `contracts_and_ui.event_contracts[].name`?
3. Should `migration_class: "destructive_backfill_required"` without an `ADR-*` or without `L`/`IRREVERSIBLE` emit `SCHEMA_INVALID` or `PROFILE_VIOLATION` in `design_package_validator.py`?

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-911", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "All 5 invalid/*.json conformance fixtures omit BR-* and INV-* entries from closure_targets[] (mapping only REQ-001), which triggers accidental SCHEMA_INVALID noise under SPEC-UP-05 section 5 and breaks the --strict exact-set isolation rule in conformance/README.md line 46 during HUB-TLG-911", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "9 of 19 normative error codes in conformance/README.md still lack standalone conformance/tests/invalid/*.json regression fixtures prior to HUB-TLG-911 test completion", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```
