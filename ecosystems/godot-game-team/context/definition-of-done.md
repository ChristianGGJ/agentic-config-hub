---
name: "definition-of-done-context"
version: "1.0.0"
description: "Definition of Done per change type, each row tied to a concrete linter, test, capture, or gate so completeness is machine-checkable."
type: "context"
---

> READ-ONLY GROUND TRUTH. "Done" is not a feeling. Every row below is a check that either passes or
> fails. An agent declaring a task complete states the result of every applicable row in its handoff
> report; an unrun check is treated as a failed check.

## Universal rows (every change type)

| # | Check | How |
|---|-------|-----|
| U1 | Only files listed in the approved spec/manifest were touched | Diff vs manifest; deviations must be empty |
| U2 | Placement follows `project-structure-conventions.md` | Every new file maps to a row of the placement table |
| U3 | Naming follows the naming rules | File, node, signal, and class names |
| U4 | No forbidden API or pattern from `boundaries-and-forbidden-calls.md` | `coupling_scanner.py`, `instantiation_churn_scanner.py`, and the relevant per-area linters |
| U5 | No secret added | Grep for key/password/token patterns in the diff |
| U6 | Project builds and the game runs | Engine opens the project with zero script errors; `dotnet build` clean if C# changed |
| U7 | Existing tests still green | Test runners from `ci-build-facts.md` |
| U8 | Handoff report produced (summary, manifest diff, verification results, open risks, exit condition reached) | The agent's output contract |
| U9 | No commit, push, or tag performed | Commits are proposed in the report and executed only on an explicit per-action human order |

## Per change type

### A. Gameplay feature or system

| # | Check |
|---|-------|
| A1 | The feature is composed of components (`component_contract_linter.py` clean) or justified as a single unit in the spec |
| A2 | Behavior over time is an FSM/BT spec that validates (`fsm_spec_validator.py` clean): no unreachable states, no dead ends |
| A3 | Cross-system notifications use declared bus events; new events were added to `signal-bus-contract.md` **before** use |
| A4 | Zero hardcoded deep node paths; dependencies are `@export`ed or injected (`coupling_scanner.py` clean) |
| A5 | Steady-state spawning goes through a pool (0 instantiations and 0 `queue_free` per frame) |
| A6 | GUT tests cover the happy path plus at least one failure/edge path |
| A7 | A 60-second capture on T1 shows no category over budget and zero stutters |

### B. Performance change

| # | Check |
|---|-------|
| B1 | A **before** capture exists (same build settings, tier, scene, seed) |
| B2 | An **after** capture exists and `frame_budget_analyzer.py` reports improvement on p99 and stutter count |
| B3 | The change does not trade a budget breach elsewhere (full category table compared, not one number) |
| B4 | Pool sizes are derived, not guessed (`pool_sizing_calculator.py` inputs recorded in the spec) |
| B5 | Threaded work never touches Nodes/SceneTree off the main thread (`thread_safety_linter.py` clean) |
| B6 | No behavior change: gameplay tests still green (optimization is not a redesign) |

### C. Shader / VFX change

| # | Check |
|---|-------|
| C1 | `shader_linter.py` clean: `shader_type` declared, no Godot 3 constructs, no unused uniforms |
| C2 | Compiles and renders on **every** shipped renderer |
| C3 | Draw calls and distinct materials measured before/after (`draw_call_estimator.py` plus a real capture); ceilings from `performance-budgets.md` respected |
| C4 | The material is shared where nodes share the effect; per-node variation uses instance uniforms |
| C5 | Full-screen passes still <= 2 |
| C6 | Import settings for new textures follow `render-pipeline-facts.md` (`import_settings_auditor.py` clean) |
| C7 | The effect degrades gracefully when disabled (accessibility / low-spec toggle) |

### D. Save / persistence change

| # | Check |
|---|-------|
| D1 | `schema_version` bumped by exactly 1 and a migration `N -> N+1` shipped |
| D2 | `save_schema_migration_validator.py` reports an unbroken migration chain |
| D3 | A legacy fixture exists per supported old version and a test loads each one successfully |
| D4 | `atomic_save_auditor.py` clean: temp-write, verify, rotate, no direct write to the final path |
| D5 | Integrity digest computed and verified on load; corrupt file falls back to `.bak` and reports to the player |
| D6 | No `allow_objects` deserialization; payload is plain data |
| D7 | Save write within 100 ms and read within 250 ms on T1 |
| D8 | **HUMAN GATE passed** before any migration that rewrites existing player saves |

### E. Editor tool / plugin change

| # | Check |
|---|-------|
| E1 | `tool_script_safety_linter.py` clean: `is_editor_hint` guards, no edit-time disk writes, no unbounded loops |
| E2 | Every edit-time mutation goes through `EditorUndoRedoManager`; one action per user gesture |
| E3 | Everything registered in `_enter_tree()` is removed in `_exit_tree()` |
| E4 | `plugin.cfg` complete (name, description, author, version, script) |
| E5 | Configuration warnings implemented for required-but-unset exported references |
| E6 | Enabling and disabling the plugin twice in one editor session leaves no leftovers |
| E7 | The tool was exercised on a **copy** of a real scene, never first on authored content |

### F. Test change

| # | Check |
|---|-------|
| F1 | `gut_suite_linter.py` clean: every test asserts, nodes are auto-freed, naming follows `test_*` |
| F2 | Deterministic: fixed seed, fixed tick, no wall-clock dependency |
| F3 | Runs headless (or is explicitly excluded from the default CI job with a reason) |
| F4 | Fails when the behavior it covers is broken (verified by temporarily breaking it) |
| F5 | Runtime of the suite stays within the CI budget declared in `ci-build-facts.md` |

### G. Build / CI / assets change

| # | Check |
|---|-------|
| G1 | `export_preset_validator.py` clean: presets present, no debug flags in release, no missing keys |
| G2 | `lfs_attributes_auditor.py` clean: binaries LFS-tracked, text files not, generated dirs ignored |
| G3 | CI checkout uses `lfs: true`; a build artifact was downloaded and launched to prove assets are real, not LFS pointers |
| G4 | Secrets only via environment variables; nothing echoed into logs |
| G5 | The workflow fails on a failing test (verified: exit codes asserted) |
| G6 | Any history-rewriting step (`git lfs migrate`) passed a **HUMAN GATE** and every clone was notified |

### H. Plan / spec change (tech lead)

| # | Check |
|---|-------|
| H1 | `plan_dag_validator.py` clean: acyclic, no orphan tasks, every task has an owner and an estimate |
| H2 | `scope_coverage_checker.py` clean: no required concern domain omitted (input, save, perf target, audio, accessibility, build targets, test strategy) |
| H3 | `spec_validator.py` clean: every spec has machine-checkable acceptance criteria, an owner agent, verification commands, and affected paths |
| H4 | `spec_traceability_matrix.py` shows plan task -> spec -> test for every item; no gaps |
| H5 | A risk register exists with at least one mitigation per HIGH risk |
| H6 | **HUMAN GATE passed** on the plan before specs are assigned |

## Blocking vs advisory

| Class | Meaning |
|-------|---------|
| **BLOCKING** | The task is not done. No handoff, no merge. All rows above are blocking unless marked otherwise in the task spec. |
| **ADVISORY** | A linter finding the human or the architect may waive at the gate, recorded in the handoff report with the reason. A waiver applies to one task only and never becomes a precedent. |

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest naming
this file; every change bumps the version. An agent never lowers a DoD row to make its own change
pass - it escalates.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1). | cs-agentic-system-architect |
