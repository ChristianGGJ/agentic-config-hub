## Spec Authoring Rules

Each of the nine sections, what makes it correct, and the conversion catalog that turns a wish into a
criterion a machine can settle.

---

## 1. Goal

One paragraph, observable outcome, no implementation.

| Weak | Strong |
|------|--------|
| "Refactor the player script into states." | "The player moves, jumps, attacks, takes damage and dies per the approved state graph; no illegal combination (attacking while dead) is reachable." |
| "Add pooling." | "Steady-state combat allocates nothing: a 60 s capture shows zero instantiations and zero frees per frame with no stutters." |

Implementation belongs in the plan's title and the affected paths. The goal is what a reviewer checks
the finished work against when they have forgotten the discussion.

---

## 2. Context to read

The reading list for Phase 1. Rules:

1. Every entry must exist (`spec_validator.py --project-root` checks it).
2. Always include the **area's** context pack: budgets for a performance item, the save spec for a
   persistence item, the tooling facts for an editor item.
3. Include the specific existing files the agent must not contradict - a similar handler, the scene it
   will modify.
4. Keep it to what is genuinely needed. A list of twelve files is a list nobody reads.

---

## 3. Scope: write Out first

`Out:` is the section that prevents the most damage, and it is the one most often left empty - which is
why the validator rejects an empty one (V10).

```markdown
**In:** the six states in the approved spec, their transitions and guards, and the wiring in
player_actor.tscn. Input for keyboard and one gamepad layout.

**Out:** dash and double jump (GDT-GPL-004), enemy AI (GDT-GPL-003), the hit-flash visual
(GDT-GFX-001), audio, and any change to the approved FSM spec itself - a needed change returns
to the architect.
```

Pattern worth copying: each exclusion names **where it lives instead** (another item id, or a role).
That converts "not now" into "there, by them", which is what stops the agent from helpfully doing it.

---

## 4. Acceptance criteria: the conversion catalog

| Wish | Criterion |
|------|-----------|
| "clean architecture" | `coupling_scanner.py <paths>` reports zero BLOCKING findings |
| "components are proper" | `component_contract_linter.py <dir>` reports zero BLOCKING findings |
| "the state machine is right" | `fsm_spec_validator.py specs/fsm/<actor>.json` reports PASS |
| "performs well" | 60 s T1 capture: script p99 <= 4.0 ms, physics p99 <= 3.0 ms, zero stutters |
| "no allocation churn" | `instantiation_churn_scanner.py <dir>` zero BLOCKING; capture shows 0 instantiations per frame |
| "shader is fine" | `shader_linter.py <file>` exits 0; draw calls <= 300 at max density |
| "saving is safe" | `atomic_save_auditor.py` zero BLOCKING; GUT test loads a truncated fixture and asserts `.bak` fallback |
| "migration works" | `save_schema_migration_validator.py` exits 0; a v1 fixture loads under the current build |
| "the tool is safe" | `tool_script_safety_linter.py` zero BLOCKING; enable/disable twice leaves zero leftovers |
| "tests exist" | `gut_suite_linter.py` exits 0; the suite fails when an assertion is broken |
| "the build works" | `export_preset_validator.py` exits 0; MANUAL: the artifact launches on a clean machine |
| "it feels good" | MANUAL: a designer plays the room and reports no stuck state or input lag |

Rules:

1. A criterion names the **tool or the number**, not the intention.
2. A criterion that needs a human keeps `MANUAL:`. That is a declaration, not an escape hatch - and
   `plan_dag_validator.py` warns when *every* criterion of a task is MANUAL.
3. Pull the mandatory rows from `context/definition-of-done.md` for the change type; a persistence item
   without the migration and fixture rows is incomplete regardless of what else it lists.
4. Prefer criteria that fail loudly: "grep returns nothing" beats "the code no longer uses X".

---

## 5. Affected paths

Exhaustive, prefixed, and honest:

```markdown
- create: scripts/gd/states/player/idle.gd
- modify: scenes/actors/player_actor.tscn
- delete: scripts/gd/actors/player_legacy.gd
```

Consequences that make this section load-bearing:

- The implementing agent may write **only** these paths (its boundary section says so).
- A discovery mid-work returns the item to Phase 2 - which is the mechanism that keeps scope creep
  visible instead of silent.
- `delete:` entries are irreversible-class actions: they require the gate before Phase 4.

---

## 6. Verification commands

A fenced block, real paths, no prose. The agent runs it; CI runs the same lines; the handoff pastes the
output. Prose instructions ("run the tests") produce three different interpretations.

---

## 7. Exit conditions per change type

All six canonical types always appear; the values differ:

| Change type | `budget` | `success_predicate` | Notes |
|-------------|----------|---------------------|-------|
| Gameplay feature | 40 calls / 15 min | criteria + capture within budget | Tuning may need a second item, not a longer budget |
| Performance | 30 calls / 20 min | analyzer `outcome: IMPROVED`, no traded breach | Needs a baseline capture before Phase 4 |
| Shader / VFX | 25 calls / 15 min | linter clean + both renderers compile | Renderer check is not optional |
| Persistence | 40 calls / 20 min | migration + fixture tests green | Player-data migration needs a HUMAN GATE |
| Editor tool | 30 calls / 20 min | linter clean + enable/disable clean | Test on copies only |
| Build / CI | 25 calls / 20 min | preset validator + artifact launch | Secrets never in the repo |

`escalation_trigger` always names a human or the tech lead. An exit-condition block that omits one of
the six is a WARN (V13) because the missing one is exactly the loop that will run away.

---

## 8. Risks and rollback

Rollback is a **procedure**, not a hope:

| Change | Rollback |
|--------|----------|
| New files only | Delete the listed files |
| Modified scenes | `git checkout` the listed scenes; confirm no `.tscn` merge residue |
| Save format change | The migration is forward-only: rollback requires the pre-migration backup, so the gate is mandatory |
| LFS history rewrite | Not rollbackable per clone: every clone re-clones. Gate + broadcast |
| Published release | Not rollbackable: only a new release. Gate |

If the rollback line reads "not possible", the item is irreversible-class and needs its HUMAN GATE
before Phase 4 - which is precisely why the section exists.

---

## 9. Handoff

The default contract: manifest diff with **empty** deviations, every criterion's result, the exit
condition reached, capture or log paths, open risks, and the next receiver (usually
`godot-code-auditor`). A handoff missing a required field is rejected on sight without consuming an
audit cycle.

---

## 10. Checklist before assigning a spec

- [ ] Frontmatter complete and matching the plan item (id, owner, milestone, estimate).
- [ ] Filename equals the id.
- [ ] All nine sections present, in order.
- [ ] `Scope: Out` non-empty, and each exclusion names where it lives instead.
- [ ] Every criterion is a command, a threshold, a verdict, or `MANUAL:`.
- [ ] DoD rows for the change type included.
- [ ] Affected paths exhaustive; `delete:` entries flagged for the gate.
- [ ] Verification block fenced, with real paths.
- [ ] All six exit conditions present with concrete values and a named escalation target.
- [ ] Rollback is a procedure, or the item is declared irreversible.
- [ ] `spec_validator.py` PASS.
