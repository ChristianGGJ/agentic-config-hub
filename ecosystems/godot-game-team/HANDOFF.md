---
name: godot-game-team-handoff
version: "1.0.0"
status: delivered
date: 2026-07-26
owner: cs-agentic-system-architect
recipient: human-reviewer
---

# HANDOFF - godot-game-team ecosystem

Phase 5 artifact for the engagement approved at the manifest gate on 2026-07-25. All four pillars are
delivered and every machine-checkable gate is green. Two registers remain open by explicit decision and are
documented below rather than silently closed.

## 1. What was delivered

| Pillar | Files | Lines | Gate | Result |
|--------|-------|-------|------|--------|
| `context/` | 16 | 2,051 | Human review of facts; valid frontmatter; no instructions; no secrets | 16/16 valid |
| `skills/` | 119 | 19,824 | 22 tools: `py_compile`, `--help`, `--json`, stdlib-only, ASCII, zero cross-skill deps | all green |
| `agents/` | 10 | 2,641 | `loop_auditor.py --min-score 90` | **10/10 at 100/100 HARDENED** |
| `workflows/` | 12 | 2,422 | `hitl_gate_validator.py` (R1-R6) | **12/12 PASS, 0 violations** |
| root (`README`, `MANIFEST`) | 2 | 365 | - | - |
| **Total** | **159** | **27,303** | `validate_repo.py` (hub) | **PASS** |

The team it encodes: a supervisor, four specialist pods (CORE, RUNTIME, DATA, DELIVERY), an adversarial
audit gate, and a human gatekeeper - covering the six technical areas requested plus the planning and
spec-authoring capability added by amendment at the same gate.

## 2. Gate results

### Agents (`loop_auditor.py`, threshold 90)

| Agent | Score | Grade |
|-------|-------|-------|
| godot-tech-lead | 100/100 | HARDENED |
| godot-architecture-agent | 100/100 | HARDENED |
| godot-gameplay-agent | 100/100 | HARDENED |
| godot-performance-agent | 100/100 | HARDENED |
| godot-graphics-agent | 100/100 | HARDENED |
| godot-persistence-agent | 100/100 | HARDENED |
| godot-tooling-agent | 100/100 | HARDENED |
| godot-qa-agent | 100/100 | HARDENED |
| godot-devops-agent | 100/100 | HARDENED |
| godot-code-auditor | 100/100 | HARDENED |

Rubric breakdown, identical for all ten: A Loop Safety 30/30, B HITL Gates 25/25, C Phase Protocol 20/20,
D Boundary Control 15/15, E Output Contract 10/10.

### Workflows (`hitl_gate_validator.py`, rules R1-R6)

All twelve report **PASS with zero violations** - not merely zero CRITICAL/HIGH, but clean on R4, R5 and R6
as well. 24 irreversible steps across the set, every one either `requires_approval` or behind a gate
ancestor. `code-review` is read-only by construction: zero gates, zero irreversible steps.

Double-gated flows (a gate for the manifest, a second for the specific irreversible act):
`editor-tool-plugin` (before touching authored content), `save-system-change` (before a migration),
`asset-import-lfs-onboarding` (before a history rewrite), `release-build-pipeline` (before publishing).

## 3. Integration audit (10 checks)

| # | Check | Result |
|---|-------|--------|
| 1 | Context packs: frontmatter valid, declarative only | 16/16 |
| 2 | Skills: `py_compile`, `--help`, `--json`, stdlib-only | 22/22 tools |
| 3 | **Dogfooding**: all 9 linters over the whole ecosystem | 0 BLOCKING (1 documented advisory set, see 6.4) |
| 4 | Example artifacts validate with their own tools | 9/10 PASS (1 intentional FAIL, see 6.3) |
| 5 | Agents: loop_auditor gate | 10/10 HARDENED |
| 6 | Workflows: HITL gate | 12/12 PASS |
| 7 | Four-pillar dependency direction | clean: context references nothing; no skill references a skill; no agent references a workflow; only workflows sequence agents (all 10 named) |
| 8 | Self-containment | no component references the hub; the single `../../` occurrence in `README.md` is the sentence stating the rule |
| 9 | Skill-overlap sweep | max pair 0.125 (threshold 0.35) |
| 10 | ASCII-only across 159 files | 0 non-ASCII characters |

## 4. Deviations from the approved manifest (disclosed, not empty)

Three, all discovered by verification and all corrected in the manifest rather than hidden:

| # | Deviation | Why |
|---|-----------|-----|
| 1 | `godot-gameplay-agent` declares **S01** in addition to S02/S03/S05 | It runs `coupling_scanner.py` in its own self-review; the consistency check found it orchestrating an undeclared skill |
| 2 | `godot-code-auditor` declares **S14 and S18** in addition to the six linters listed | It re-runs the GUT linter and the traceability matrix independently during an integration audit |
| 3 | **22** deterministic tools delivered where the manifest estimated "~23" | The estimate double-counted; the delivered set is complete against the 18 declared skills |
| 4 | The context acceptance criterion said *"every `VERIFY` marker resolved before Wave 5"*; delivery ships with nine open | **Criterion amended at the Wave 5 gate by explicit human decision.** The amendment carries a condition: no generated code path may depend on an unconfirmed fact, and each marker stays inline in the template that touches it |

The manifest's inventory tables and that acceptance criterion were updated to match delivery, with the
reason recorded in its change log. No component was delivered that no manifest row covers, and no criterion
was quietly relaxed - deviation 4 is an amendment with an owner and a date.

## 5. What verification found that the gates alone would not

The gates score keywords and structure. Four rounds of running the tools against the ecosystem's **own**
material found nine real defects that no synthetic test would have surfaced:

| Round | Defect found | Fix |
|-------|--------------|-----|
| Wave 2a | `thread_safety_linter` T4 fired on the mere existence of a thread | Rule tightened: it now needs a shared-state write with no synchronization primitive |
| Wave 2a | T5 flagged `await Task.Run(...)` as fire-and-forget | An `await` **is** the join; only unawaited calls are flagged |
| Wave 2a | `CombatFacade.cs` had no cancellation although the skill's own reference demands it | `CancellationTokenSource` added, cancelled in `_ExitTree` |
| Wave 2c | Criteria needing a human had no way to be declared | `MANUAL:` marker introduced, plus rule D13 when a task is entirely manual |
| Wave 2c | Coverage matching missed morphology ("saveable" vs "save") | Light stemming plus identifier splitting |
| Wave 2c | A term mentioned **to exclude it** triggered its prerequisites | Exclusion awareness (rule C5): a declared exclusion is a decision, not a gap |
| Wave 2b | `component_contract_linter` treated a test **for** a component as a component | Test files excluded from component detection |
| Wave 2b | `atomic_save_auditor` treated a capture writer and a resource loader as save code | Detection now needs a save-specific artifact plus disk access |
| Wave 4 | `save-system-change` wrote its fixture **before** the human gate | Step moved after the gate: the repository is not touched before approval |

Plus two classification corrections in Wave 4: a new test file, a version bump and a build artifact were
marked irreversible when deleting or `git checkout` undoes them.

## 6. Open risks

### 6.1 Nine `VERIFY` engine facts - **open by decision**

Documented pending at the human's instruction. No generated code path depends on an unconfirmed fact; the
templates that touch them carry the marker inline. The register lives in
[context/README.md](context/README.md).

| # | Fact to confirm | Where it matters | How to resolve |
|---|-----------------|------------------|----------------|
| 1 | .NET target framework of the installed Godot 4.5 build; C# editor hot-reload behavior | `language-split-policy`, interop skill | `godot --version` plus the .NET build's project template |
| 2 | `.uid` file semantics; whether they are committed | `project-structure-conventions`, LFS skill | Open the project once; check what appears next to a script |
| 3 | `Performance` monitor constant names for draw calls / objects | profiling skill's capture script | Autocomplete on `Performance.` in the editor |
| 4 | 2D batch-breaker list and instance-uniform support for the `mobile` renderer | batching skill, shader skill | Engine docs for the installed version; a two-material test scene |
| 5 | `BackBufferCopy` requirement for `hint_screen_texture` in 2D | viewport skill, water/CRT shaders | A screen-reading shader with and without the node |
| 6 | Built-in atlas packing; max texture size on the lowest target; pixel-perfect setting names | batching skill, import auditor | Import dock; Project Settings search |
| 7 | `DirAccess.rename` overwrite behavior on Windows; SHA-256 helper name; cipher of `open_encrypted_with_pass` | save skills, `AtomicSaveWriter.cs` | A throwaway script writing two files and renaming one onto the other |
| 8 | `--import` flag availability; export-template install path; GUT CLI flags and nonzero-exit behavior | CI skill, `godot-ci.yml` | `godot --help`; break one test on purpose and read the exit code |
| 9 | `@tool` `_process` behavior; C# `[Tool]` attribute; `EditorInterface` access pattern | tooling skill, plugin assets | A `@tool` script with a print in `_process`; autocomplete on `EditorInterface` |

**Risk if left open:** a template that depends on an unconfirmed API fails at first use rather than at
review. Item 7 is the highest-consequence one (it guards the atomic-save rotation on Windows) and item 8 the
most likely to cause a false green (a GUT run that cannot fail the CI job).

### 6.2 Seven packs with open `REVIEW` decisions

Defaults were authored and marked, not silently adopted: `language-split-policy` (the whole subsystem
table), `signal-bus-contract` (every event and payload), `performance-budgets` (every number, and whether
tier T3 is in scope), `project-structure-conventions` (autoload registry, `.tres` vs `.res`),
`save-format-spec` (unknown-field policy M5, oldest supported version M7), `ci-build-facts` (C# test runner),
`work-item-and-spec-format` (area codes, estimate unit, milestone names).

Three decisions were already resolved at the Wave 1 gate: renderer (`mobile` primary, `gl_compatibility`
fallback), platform scope (Windows only), save crypto (digest-only in v1).

### 6.3 One example asset FAILs on purpose

`skills/godot-profiling-frame-budget/assets/sample_capture.csv` contains a deliberate stutter so the analyzer
report shows a real FAIL. It is documented as such in that skill's asset table. Anyone wiring the ecosystem
into CI must exclude it, or CI will report a failure that is the asset doing its job.

### 6.4 Seventeen advisory findings that are correct

`interop_boundary_scanner.py` reports one I9 advisory per signal on `assets/EventBus.cs` ("declared but
never emitted in this file"). That is what a bus is: it declares events; the emitters live in the systems
that own them. Documented in the asset header. They are advisories, so no gate blocks - and the day a
signal there is emitted by nobody at all, the same advisory is the reminder to delete it.

### 6.5 Greenfield

There is no game repository yet. `context/` holds canonical engine facts plus the conventions this team
adopts. When a real project exists, the first pass should specialize `signal-bus-contract`,
`project-structure-conventions` and `performance-budgets` against it - which is exactly what the REVIEW
markers are for.

## 7. Declared exclusions

Not delivered, by decision, and therefore not gaps: 3D (2D only), platforms other than Windows,
multiplayer or netcode, localization pipeline, monetization or storefront, analytics and telemetry, design
and narrative roles (no game-designer or audio agent), live-ops, and console certification.

## 8. How to start using it

1. Read `context/` - it is ground truth and read-only for agents.
2. Fill `skills/game-feature-planning/assets/idea-brief.template.md` with the game idea.
3. Give it to `godot-tech-lead` through `workflows/idea-to-spec-pipeline.md`. It will run the coverage
   checker, ask at most three batches of five questions, and produce `PLAN.md` plus one spec per work item.
4. Approve the plan at the HUMAN GATE. Nothing is assigned before that.
5. Each spec is then executed by its owning pod through the matching workflow, audited by
   `godot-code-auditor`, and closed in the ledger by the tech lead.
6. Close the nine `VERIFY` items the first time an agent needs one - and settle the seven `REVIEW` packs
   when the real project exists.

## 9. Verification commands for this handoff

Run from the hub root to reproduce every gate result above:

```bash
for f in ecosystems/godot-game-team/agents/*.md; do
  python skills/agentic-system-architect/scripts/loop_auditor.py "$f" --min-score 90
done

for f in ecosystems/godot-game-team/workflows/*.md; do
  python skills/agentic-system-architect/scripts/hitl_gate_validator.py "$f"
done

python skills/agentic-system-architect/scripts/skill_overlap_check.py \
    ecosystems/godot-game-team/skills --threshold 0.35
python scripts/validate_repo.py
```

## 10. Proposed atomic commits (NOT executed - awaiting a per-action human order)

```text
1. feat(ecosystems): scaffold godot-game-team with 15 context packs
2. feat(ecosystems): add architecture and runtime skills S01-S08 with 9 tools
3. feat(ecosystems): add planning and spec-authoring skills S17-S18 with 4 tools
4. feat(ecosystems): add pipeline and persistence skills S09-S16 with 9 tools
5. feat(ecosystems): add 10 HARDENED agents for the godot-game-team
6. feat(ecosystems): add 12 gated workflows for the godot-game-team
7. docs(ecosystems): deliver godot-game-team HANDOFF and register the ecosystem
```

Branch proposed: `feature/ecosystems-godot-game-team` from `main` (this repository has no `dev` branch).
No commit, push or tag has been executed.

---

**Sign-off requested from `human-reviewer`:** the four pillars are delivered and every machine-checkable
gate is green. The two open registers (nine `VERIFY` engine facts, seven `REVIEW` packs) are documented
pending by explicit decision, not overlooked.
