---
name: godot-game-team
status: delivered
mode: "GENERAL (game project, greenfield) + CONTEXTUALIZED (hub rules)"
created: 2026-07-25
owner: cs-agentic-system-architect
target_engine: "Godot 4.5 stable, 2D, C# + GDScript"
target_repo: "(none yet - greenfield; context packs hold canonical engine facts and adopted conventions)"
---

# MANIFEST - godot-game-team ecosystem

Approved four-pillar ecosystem for a professional Godot 4.5 (2D) game development team that
masters six technical areas (architecture and design patterns, performance and memory,
advanced rendering and asset pipeline, persistence and save security, native editor tooling,
CI/CD and testing) plus a planning and spec-authoring capability owned by the team lead.

Delivery is a **full ecosystem in gated waves**: each wave reaches a consistent, machine-checked
bar before the next starts.

## Approved scope decisions (HUMAN GATE, 2026-07-25)

| # | Decision | Value |
|---|----------|-------|
| 1 | Location and visibility | `ecosystems/godot-game-team/` (public product plane, versioned) |
| 2 | Team scope | 10 agents, 18 skills, 12 workflows, 15 context packs |
| 3 | Engine profile | Godot 4.5 stable, 2D; C# for simulation/save/tests, GDScript for scene glue and `@tool` |
| 4 | Target project | Greenfield - no game repository to absorb yet |
| 5 | Amendment (same gate) | Team lead gains a PLANNING mode: turn user ideas into a plan and generate execution specs. Encoded as skills S17 + S18, context pack C13, workflow W01 - never inlined in the agent file |

## Component inventory (H1)

Acceptance criteria per pillar:

| Pillar | Acceptance criterion (machine-checkable unless stated) |
|--------|--------------------------------------------------------|
| context | Human review of facts; frontmatter valid; zero instructions; zero secrets. ~~Every `VERIFY` marker resolved before Wave 5~~ - **criterion amended at the Wave 5 gate (2026-07-26) by explicit human decision: the nine `VERIFY` engine facts ship documented open, with the rule that no generated code path may depend on an unconfirmed one.** See `HANDOFF.md` section 6.1 |
| skills | Zero cross-skill dependencies (`skill_overlap_check.py`); `py_compile` clean; `--help` exit 0; `--json` emits valid JSON; ASCII-only output; no network/LLM calls |
| agents | `loop_auditor.py --min-score 90` exits 0 (HARDENED) |
| workflows | `hitl_gate_validator.py` reports PASS (zero CRITICAL/HIGH, rules R1-R6) |
| ecosystem | `validate_repo.py` PASS + human final gate |

### Pillar CONTEXT (15 packs)

| id | Pack | Holds |
|----|------|-------|
| C01 | `ecosystem-overview` | Topology, pods, gate map, who produces what |
| C02 | `godot-engine-facts` | Godot 4.5 lifecycle, main loop order, signals, autoloads, free semantics, thread rules |
| C03 | `language-split-policy` | Canonical C# vs GDScript boundary per subsystem + interop cost facts |
| C04 | `project-structure-conventions` | Folder layout, naming, scene granularity, autoload registry |
| C05 | `signal-bus-contract` | Canonical event catalog: name, payload, emitter, listeners (REVIEW) |
| C06 | `performance-budgets` | Hardware tiers, 16.67 ms frame breakdown, draw-call/VRAM/alloc ceilings (REVIEW) |
| C07 | `render-pipeline-facts` | Renderer choice, batch breakers, texture import and atlas facts |
| C08 | `save-format-spec` | Save schema version, file layout, atomic-write contract, honest crypto limits |
| C09 | `tooling-editor-facts` | `@tool` semantics, EditorPlugin lifecycle, UndoRedo, gizmo APIs |
| C10 | `ci-build-facts` | Export templates, headless export, GUT CLI, Actions runners, LFS facts |
| C11 | `boundaries-and-forbidden-calls` | Allowed/forbidden paths, forbidden APIs, gated files |
| C12 | `definition-of-done` | DoD per change type, each row tied to a linter/test/gate |
| C13 | `work-item-and-spec-format` | `GDT-<AREA>-<NNN>` ids, plan artifact shape, required spec sections, traceability rule |
| C14 | `exit-condition-taxonomy` | The six canonical exit conditions with this ecosystem's thresholds |
| C15 | `glossary` | Canonical vocabulary: engine, game, team terms |

### Pillar SKILLS (18 atomic packages, **22 deterministic tools** delivered; the approved estimate said ~23)

| id | Skill | Area | Tools |
|----|-------|------|-------|
| S01 | `godot-decoupled-architecture` | 1 | `coupling_scanner.py` |
| S02 | `godot-state-machines` | 1 | `fsm_spec_validator.py` |
| S03 | `godot-component-architecture` | 1 | `component_contract_linter.py` |
| S04 | `godot-csharp-gdscript-interop` | 1 | `interop_boundary_scanner.py` |
| S05 | `godot-object-pooling` | 2 | `pool_sizing_calculator.py`, `instantiation_churn_scanner.py` |
| S06 | `godot-profiling-frame-budget` | 2 | `frame_budget_analyzer.py` |
| S07 | `godot-threading-async` | 2 | `thread_safety_linter.py` |
| S08 | `godot-shader-2d` | 3 | `shader_linter.py` |
| S09 | `godot-batching-texture-pipeline` | 3 | `draw_call_estimator.py`, `import_settings_auditor.py` |
| S10 | `godot-viewport-postfx` | 3 | `viewport_chain_validator.py` |
| S11 | `godot-save-serialization` | 4 | `save_schema_migration_validator.py` |
| S12 | `godot-atomic-save-crypto` | 4 | `atomic_save_auditor.py` |
| S13 | `godot-editor-tooling` | 5 | `tool_script_safety_linter.py` |
| S14 | `godot-gut-testing` | 6 | `gut_suite_linter.py` |
| S15 | `godot-git-lfs-assets` | 6 | `lfs_attributes_auditor.py` |
| S16 | `godot-ci-export-pipeline` | 6 | `export_preset_validator.py` |
| S17 | `game-feature-planning` | planning | `plan_dag_validator.py`, `scope_coverage_checker.py` |
| S18 | `game-spec-authoring` | planning | `spec_validator.py`, `spec_traceability_matrix.py` |

**Anti-overlap delimitation** (verified with `skill_overlap_check.py` each wave):

| Pair | Boundary |
|------|----------|
| S01 vs S03 | S01 owns *wiring* (injection, signal bus, no hard node paths); S03 owns *decomposition* into components and their signal contracts |
| S02 vs S03 | S02 owns *behavior over time* (states, transitions, BT nodes); S03 owns *capability containers* (health, hitbox) |
| S09 vs S10 | S09 owns *batch cost and texture pipeline*; S10 owns *viewport composition and post-process passes* |
| S11 vs S12 | S11 owns *schema, versioning, migration*; S12 owns *durability (atomic write, backup, checksum) and encryption* |
| S05 vs S06 | S05 owns *pooling and allocation churn*; S06 owns *measurement and budget verdicts* |
| S17 vs S18 | S17 owns *idea -> plan (WBS + DAG + risks)*; S18 owns *plan -> executable spec (acceptance criteria, owner, verification, traceability)* |

### Pillar AGENTS (10, all -> HARDENED >= 90)

| id | Agent | Model | Pod | Skills orchestrated |
|----|-------|-------|-----|---------------------|
| A01 | `godot-tech-lead` | opus | supervisor | S17, S18, S01, S06 |
| A02 | `godot-architecture-agent` | opus | CORE | S01, S02, S03, S04 |
| A03 | `godot-gameplay-agent` | sonnet | CORE | S02, S03, S05, **S01** (added at delivery: it runs `coupling_scanner.py` in its own self-review) |
| A04 | `godot-performance-agent` | sonnet | RUNTIME | S05, S06, S07 |
| A05 | `godot-graphics-agent` | sonnet | RUNTIME | S08, S09, S10 |
| A06 | `godot-persistence-agent` | sonnet | DATA | S11, S12 |
| A07 | `godot-tooling-agent` | sonnet | DATA | S13, S01 |
| A08 | `godot-qa-agent` | sonnet | DELIVERY | S14, S04 |
| A09 | `godot-devops-agent` | sonnet | DELIVERY | S15, S16 |
| A10 | `godot-code-auditor` | opus | gate | S01, S05, S07, S08, S12, S13 + **S14, S18** (added at delivery: it re-runs the GUT linter and the traceability matrix independently). Read-only: **no Write tool** |

### Pillar WORKFLOWS (12, all -> hitl_gate_validator PASS)

| id | Workflow | Irreversible step(s) gated |
|----|----------|----------------------------|
| W01 | `idea-to-spec-pipeline` | none (planning only); gate before specs are assigned |
| W02 | `new-gameplay-feature` | file writes against approved spec |
| W03 | `new-ai-behavior` | file writes against approved spec |
| W04 | `performance-regression-hunt` | refactor writes |
| W05 | `shader-vfx-feature` | file writes; import setting changes |
| W06 | `save-system-change` | **save-format migration of existing player saves** |
| W07 | `editor-tool-plugin` | **editor-time mutations of scenes/resources** |
| W08 | `refactor-decoupling-pass` | bulk refactor across scenes |
| W09 | `bug-fix` | file writes |
| W10 | `code-review` | none (read-only audit) |
| W11 | `asset-import-lfs-onboarding` | **`git lfs migrate` history rewrite** |
| W12 | `release-build-pipeline` | **publishing a release artifact / tagging** |

## Wave plan

| Wave | Delivers | Exit gate |
|------|----------|-----------|
| 1 | Scaffold + `MANIFEST.md` + 15 context packs + registry row | Human review of facts (engine version, budgets, event catalog, language split, spec format) |
| 2a | Skills S01-S08 | Zero cross-skill deps + script rules + `py_compile` + `--help` + valid `--json` |
| 2b | Skills S09-S16 | Same |
| 2c | Skills S17-S18 (planning + specs) | Same |
| 3 | Agents A01-A10 | `loop_auditor.py --min-score 90` each |
| 4 | Workflows W01-W12 | `hitl_gate_validator.py` PASS each |
| 5 | Integration audit + `HANDOFF.md` + status `delivered` | `validate_repo.py` PASS + human final gate |

## Engagement exit conditions

| Exit condition | Threshold |
|----------------|-----------|
| `max_iterations` | 3 audit/remediation cycles per component, then escalate to the human |
| `no_progress` | A wave that closes zero components -> stop and escalate |
| `oscillation` | Same artifact bounced between two roles twice -> the human decides |
| `budget` | Declared per wave before it starts (tool calls / wall-clock) |
| `success_predicate` | 10 agents >= 90 HARDENED AND 12 workflows PASS AND `validate_repo.py` PASS |
| `escalation_trigger` | Any Red Line hit, 3 failed audit cycles, or a conflicting requirement |

## Boundaries of this engagement

- **Allowed writes:** `ecosystems/godot-game-team/**` and the `godot-game-team` row in
  `ecosystems/README.md`.
- **Forbidden:** the hub root pillars (`context/`, `skills/`, `agents/`, `workflows/`),
  `.github/`, any secret, and any file not listed in this manifest.
- **Commits:** no commit, push, tag, or other irreversible git operation without an explicit
  per-action human order. Proposed branch: `feature/ecosystems-godot-game-team` from `main`.

## Risks and mitigations

| Risk | Mitigation |
|------|-----------|
| Agents emit Godot 3 APIs (`instance()`, `hint_color`, builtin `SCREEN_TEXTURE`, `yield`) | C02 + C11 pin version facts and forbidden calls; S01/S08 linters detect leftovers |
| Regex-based linters produce false positives | Findings carry severity and an ADVISORY vs BLOCKING class; `--json` for triage; the human decides at the gate |
| `@tool` scripts corrupt scenes at editor time | C09 + S13: `Engine.is_editor_hint()` guards mandatory, editor mutations only through `EditorUndoRedoManager`, no disk writes at editor time |
| A save-format change destroys existing player saves | W06 requires a migration plus a test over legacy save fixtures BEFORE the gate |
| `git lfs migrate` rewrites history | W11 marks the step irreversible with `requires_approval: true` and a documented rollback |
| AES keys committed to the repository | C11 forbids it; `atomic_save_auditor.py` and `export_preset_validator.py` detect hardcoded/missing keys |
| Agents write to `.godot/`, `project.godot`, `export_presets.cfg` | Forbidden paths mirrored into every agent's Boundaries section; changes only through a gate |
| Skill overlap creeps in | Delimitation table above + `skill_overlap_check.py` run in every skills wave |
| Ecosystem grows past this manifest | Phase 4 stops and returns to Phase 2 (Red Line); unapproved components are never implemented |
| Engine facts drift from the installed version | Every uncertain fact is tagged `VERIFY` in its pack and must be resolved against the installed Godot 4.5 docs before Wave 5 |

## Rollback plan

| Wave | Rollback |
|------|----------|
| 1 | `rm -rf ecosystems/godot-game-team` and revert the `ecosystems/README.md` registry row (folder is new; nothing pre-existing is touched) |
| 2-4 | Delete the components authored in the wave; the ledger states exactly which ids they are |
| 5 | Revert `MANIFEST.md` status to `gated` and remove `HANDOFF.md` |

## Shared Iteration Ledger

The architect (`cs-agentic-system-architect`) is the **only writer** of this table.
States: `pending` / `draft` / `in-audit` / `remediation` / `closed`.

### Wave 1 - context

| id | component | owner | state | cycles (n/3) | score / verdict |
|----|-----------|-------|-------|--------------|-----------------|
| C01 | ecosystem-overview | architect | closed | 0/3 | human review pending |
| C02 | godot-engine-facts | architect | closed | 0/3 | human review pending |
| C03 | language-split-policy | architect | closed | 0/3 | human review pending |
| C04 | project-structure-conventions | architect | closed | 0/3 | human review pending |
| C05 | signal-bus-contract | architect | closed | 0/3 | human review pending (REVIEW pack) |
| C06 | performance-budgets | architect | closed | 0/3 | human review pending (REVIEW pack) |
| C07 | render-pipeline-facts | architect | closed | 0/3 | human review pending |
| C08 | save-format-spec | architect | closed | 0/3 | human review pending |
| C09 | tooling-editor-facts | architect | closed | 0/3 | human review pending |
| C10 | ci-build-facts | architect | closed | 0/3 | human review pending |
| C11 | boundaries-and-forbidden-calls | architect | closed | 0/3 | human review pending |
| C12 | definition-of-done | architect | closed | 0/3 | human review pending |
| C13 | work-item-and-spec-format | architect | closed | 0/3 | v1.1.0 after Wave 2c (nine sections, MANUAL: marker); human review pending (REVIEW pack) |
| C14 | exit-condition-taxonomy | architect | closed | 0/3 | human review pending |
| C15 | glossary | architect | closed | 0/3 | human review pending |

### Wave 2 - skills

| id | component | owner | state | cycles (n/3) | score / verdict |
|----|-----------|-------|-------|--------------|-----------------|
| S01 | godot-decoupled-architecture | architect | closed | 0/3 | gates green (C1-C9 linter; dogfood PASS) |
| S02 | godot-state-machines | architect | closed | 0/3 | gates green (F1-F11 / B1-B11 validator; both example specs PASS) |
| S03 | godot-component-architecture | architect | closed | 0/3 | gates green (K1-K8 linter; 3 asset components PASS) |
| S04 | godot-csharp-gdscript-interop | architect | closed | 0/3 | gates green (I1-I9 scanner; 16 expected I9 advisories on the bus template, documented) |
| S05 | godot-object-pooling | architect | closed | 0/3 | gates green (P1-P8 scanner + sizing calculator) |
| S06 | godot-profiling-frame-budget | architect | closed | 0/3 | gates green (percentiles + baseline comparison; sample captures included) |
| S07 | godot-threading-async | architect | closed | 0/3 | gates green (T1-T8 linter; T4/T5 refined after dogfood false positives) |
| S08 | godot-shader-2d | architect | closed | 0/3 | gates green (H1-H10 linter; 4 shader assets PASS at --max-texture-reads 6) |
| S09 | godot-batching-texture-pipeline | architect | closed | 0/3 | gates green (E1-E7 estimator + M1-M8 import auditor with PNG header parsing) |
| S10 | godot-viewport-postfx | architect | closed | 0/3 | gates green (W1-W11 chain validator; CRT pass asset shader-linter clean) |
| S11 | godot-save-serialization | architect | closed | 0/3 | gates green (G1-G12 schema/migration validator; 3-version example chain passes) |
| S12 | godot-atomic-save-crypto | architect | closed | 0/3 | gates green (A1-A10 auditor; AtomicSaveWriter asset passes its own audit) |
| S13 | godot-editor-tooling | architect | closed | 0/3 | gates green (O1-O10 linter; plugin + @tool assets pass their own audit) |
| S14 | godot-gut-testing | architect | closed | 0/3 | gates green (U1-U10 linter; 7-test model suite passes) |
| S15 | godot-git-lfs-assets | architect | closed | 0/3 | gates green (L1-L8 auditor with suggested .gitattributes output) |
| S16 | godot-ci-export-pipeline | architect | closed | 0/3 | gates green (Q1-Q14 preset + workflow validator; example preset and CI workflow pass) |
| S17 | game-feature-planning | architect | closed | 0/3 | gates green (D1-D13 validator + C1-C5 coverage checker; worked PLAN passes both with zero findings) |
| S18 | game-spec-authoring | architect | closed | 0/3 | gates green (V1-V14 validator + X1-X8 traceability matrix; worked spec passes with zero findings) |

### Wave 3 - agents

| id | component | owner | state | cycles (n/3) | score / verdict |
|----|-----------|-------|-------|--------------|-----------------|
| A01 | godot-tech-lead | architect | closed | 0/3 | **100/100 HARDENED** |
| A02 | godot-architecture-agent | architect | closed | 0/3 | **100/100 HARDENED** |
| A03 | godot-gameplay-agent | architect | closed | 0/3 | **100/100 HARDENED** |
| A04 | godot-performance-agent | architect | closed | 0/3 | **100/100 HARDENED** |
| A05 | godot-graphics-agent | architect | closed | 0/3 | **100/100 HARDENED** |
| A06 | godot-persistence-agent | architect | closed | 0/3 | **100/100 HARDENED** |
| A07 | godot-tooling-agent | architect | closed | 0/3 | **100/100 HARDENED** |
| A08 | godot-qa-agent | architect | closed | 0/3 | **100/100 HARDENED** |
| A09 | godot-devops-agent | architect | closed | 0/3 | **100/100 HARDENED** |
| A10 | godot-code-auditor | architect | closed | 0/3 | **100/100 HARDENED** (read-only: no Write tool) |

### Wave 5 - integration and delivery

| id | component | owner | state | cycles (n/3) | score / verdict |
|----|-----------|-------|-------|--------------|-----------------|
| I01 | integration audit (10 checks) | architect | closed | 0/3 | all green; dependency direction and self-containment clean |
| I02 | HANDOFF.md | architect | closed | 0/3 | delivered; 3 deviations disclosed, 2 registers documented open |
| I03 | ecosystems/README.md registry row | architect | closed | 0/3 | status delivered |

### Wave 4 - workflows

| id | component | owner | state | cycles (n/3) | score / verdict |
|----|-----------|-------|-------|--------------|-----------------|
| W01 | idea-to-spec-pipeline | architect | closed | 0/3 | **PASS**, 0 violations (11 steps, 1 gate, 3 irreversible) |
| W02 | new-gameplay-feature | architect | closed | 0/3 | **PASS**, 0 violations (12 steps, 1 gate, 3 irreversible) |
| W03 | new-ai-behavior | architect | closed | 0/3 | **PASS**, 0 violations (12 steps, 1 gate, 3 irreversible) |
| W04 | performance-regression-hunt | architect | closed | 0/3 | **PASS**, 0 violations (10 steps, 1 gate) |
| W05 | shader-vfx-feature | architect | closed | 0/3 | **PASS**, 0 violations (11 steps, 1 gate) |
| W06 | save-system-change | architect | closed | 0/3 | **PASS**, 0 violations (12 steps, 1 gate, 4 irreversible; migration double-gated) |
| W07 | editor-tool-plugin | architect | closed | 0/3 | **PASS**, 0 violations (12 steps, **2 gates**: manifest + authored-content) |
| W08 | refactor-decoupling-pass | architect | closed | 0/3 | **PASS**, 0 violations (9 steps, 1 gate) |
| W09 | bug-fix | architect | closed | 0/3 | **PASS**, 0 violations (9 steps, 1 gate; failing test precedes the gate by design) |
| W10 | code-review | architect | closed | 0/3 | **PASS**, 0 violations (9 steps, read-only: 0 gates, 0 irreversible) |
| W11 | asset-import-lfs-onboarding | architect | closed | 0/3 | **PASS**, 0 violations (9 steps, 1 gate; migrate double-gated, human-executed) |
| W12 | release-build-pipeline | architect | closed | 0/3 | **PASS**, 0 violations (10 steps, 1 gate; publish double-gated, human-executed) |

## Change log

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Manifest approved at the HUMAN GATE with the planning/spec amendment; Wave 1 executed (scaffold + 15 context packs + registry row). | cs-agentic-system-architect |
| 1.1.0 | 2026-07-25 | Wave 1 gate: renderer (`mobile` + `gl_compatibility` fallback), platform scope (Windows only), save crypto (digest-only v1) resolved; the three packs bumped to 1.1.0. | cs-agentic-system-architect |
| 1.2.0 | 2026-07-26 | Wave 2a delivered: skills S01-S08 (9 deterministic tools, 16 references, 20 assets). All script rules verified; every linter dogfooded against the ecosystem's own assets; `thread_safety_linter` rules T4/T5 tightened after that dogfood exposed two false positives. | cs-agentic-system-architect |
| 1.3.0 | 2026-07-26 | Wave 2c delivered: skills S17-S18 (4 tools: plan DAG validator, scope coverage checker, spec validator, traceability matrix) with a worked PLAN, a worked spec, and templates. Dogfooding the tools on their own assets closed four real gaps (manual-criterion declaration, stemming for coverage, exclusion awareness, accessibility/migration gaps in the example plan) and corrected pack C13 to v1.1.0. | cs-agentic-system-architect |
| 1.4.0 | 2026-07-26 | Wave 2b delivered: skills S09-S16 (9 tools). **Skills pillar complete: 18 skills, 22 deterministic tools.** Dogfooding the full tool set over the whole skills tree exposed two precision defects and both were fixed: `component_contract_linter` classified a test FOR a component as a component, and `atomic_save_auditor` classified a debug capture writer and a resource loader as save code. Every linter is now clean over the ecosystem's own assets except the documented EventBus I9 advisories. | cs-agentic-system-architect |
| 1.7.0 | 2026-07-26 | **Wave 5: delivered.** Integration audit run as 10 checks - every gate green, four-pillar dependency direction clean (context references nothing, no skill references a skill, no agent references a workflow, only workflows sequence agents), self-containment clean (no component references the hub; the README's gate commands were rewritten as hub-relative so nothing climbs out of the ecosystem), overlap max 0.125, ASCII clean across 159 files. `HANDOFF.md` issued with **three disclosed deviations** (two agents declared a skill they had been orchestrating undeclared; 22 tools delivered against an estimate of ~23) and the inventory tables above corrected to match delivery. Two registers remain **documented open by explicit human decision**: nine `VERIFY` engine facts and seven `REVIEW` packs. Status: draft -> delivered. | cs-agentic-system-architect |
| 1.6.0 | 2026-07-26 | Wave 4 delivered: workflows W01-W12, **every one PASS with zero violations** (not merely zero CRITICAL/HIGH - R4/R5/R6 are clean too). Beyond the validator, four checks ran over all twelve: frontmatter name matches filename and type is workflow, the JSON block's name and version match the frontmatter, every actor named in prose is a real agent, and every irreversible step has approval or a gate ancestor. Three steps were reclassified after R1 caught a genuine process defect: `save-system-change` produced its fixture BEFORE the gate (the repository must not be touched before approval - the step moved after it), while a new test file, a version bump and a build artifact were wrongly marked irreversible when deleting or `git checkout` undoes them. `code-review` is read-only by construction: zero gates, zero irreversible steps, no file written. | cs-agentic-system-architect |
| 1.5.0 | 2026-07-26 | Wave 3 delivered: agents A01-A10, **every one 100/100 HARDENED** on `loop_auditor.py --min-score 90`. Beyond the rubric, four consistency checks were run over all ten: frontmatter name matches filename, every declared skill exists, the body tool allowlist equals the frontmatter one, and every referenced `../skills/<x>/scripts/<y>.py` path resolves (30 references). Two agents referenced a tool from an undeclared skill (`godot-gameplay-agent` -> decoupled-architecture, `godot-code-auditor` -> gut-testing + spec-authoring); both frontmatter lists were corrected. `godot-code-auditor` ships with **no Write tool** - read-only by construction, so it cannot remediate what it audits. | cs-agentic-system-architect |
