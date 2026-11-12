# HUB-AGT-842 - the design workflow and the scaffold command describe the real scaffolder output; the workflow's rollback stops writing git

| Field | Value |
|---|---|
| Work item | `HUB-AGT-842` |
| Engagement / wave | `paradigm-convergence` / W4 (hub plane) |
| Single owner | `cs-agent-designer` |
| Work class | M (a workflow and a command other sessions run: high-risk item 3; the rollback concerns irreversible effects: item 1) |
| Delegation reason | lane ownership (`workflows/**` and `commands/**` are cs-agent-designer's lane) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` section 3 approved at gate G4 on `2026-11-09` and deviation DV-W4-2 approved on `2026-11-09` (section 7a) |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-TLG-841` (the scaffolder emits 12 files, done) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-09, chat: "Vamos a continuar con la mejora del hub y los estandares de ecosistemas,"
>
> 2026-11-09, gate G4: "si procede"
>
> 2026-11-09, W4 deviations DV-W4-1 and DV-W4-2, option (a): "a en las 2"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "los estandares de ecosistemas" | `workflows/design-ecosystem.md` and `commands/scaffold-ecosystem.md` describe what the scaffolder now emits (the 12 files of `standards/ecosystem-standard.md` section 2) and use it: the MANIFEST step fills the generated `MANIFEST.md`; the self-review checks the operating envelope (blueprint IMP-20) |
| S2 | "a en las 2" | DV-W4-2: the workflow's rollback no longer tells any agent to run the two git commands of its "If Implementation Fails" bullet (a hard reset to HEAD and a forced clean of untracked files); it deletes only the files the approved manifest lists, and any git write is an action awaiting the owner's order |

## 1. Scope

**Files written by the owner:** `workflows/design-ecosystem.md`, `commands/scaffold-ecosystem.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator.
**Out of scope:** every other file. In the workflow keep every step id, its `type`, `irreversible`, `requires_approval` and `depends_on` values; descriptions and prose may change. If the change needs another file, stop and report it.

## 2. Content

Read first: `standards/ecosystem-standard.md`, then run `py -B skills/agentic-system-architect/scripts/ecosystem_scaffolder.py demo --output <a temporary directory> --dry-run` to see the real output.

1. **Workflow, `scaffold` step description:** names the four new files (`MANIFEST.md`, `HANDOFF.md`, `context/operating-envelope.md`, `context/work-classes.md`) along with the pillars.
2. **Workflow, `manifest` step description:** the approved manifest is written into the generated `MANIFEST.md` (owner's request verbatim, a work class and S# per component, a rationale per design decision).
3. **Workflow, a review step description (`audit-safety` or `verify-repo`):** checks that `context/operating-envelope.md` is filled (no `<...>` placeholder left) and names the observation that detects leaving the envelope.
4. **Workflow, "Rollback Plan" section (S2):** remove the fenced block with the two git commands under "If Implementation Fails" (the hard reset and the forced clean); say instead that the executor deletes only the files the approved manifest lists, and that any git write is listed as an action awaiting the owner's order, never run by an agent.
5. **Command:** the dry-run and run steps show the 12-file output; Step 4 item 2 fills the generated `MANIFEST.md` instead of creating it from a reference file; mention `HANDOFF.md` at delivery.
6. English and ASCII in every added or changed line.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | the workflow's `scaffold` step names the four new files; the `manifest` step names `MANIFEST.md`; some review step names `operating-envelope.md`; the command names all four new files and no longer points `MANIFEST.md` at `hitl_defensive_architectures.md` | `planning/paradigm-convergence/checks/HUB-AGT-842.py` A1 |
| A2 | S2 | the workflow no longer contains the two git command strings of the old bullet (the check searches for them); its rollback text says `awaiting the owner's order` (or `owner's order`) | same, A2 |
| A3 | guard | `hitl_gate_validator.py --json` result `PASS` on the workflow; every step keeps its id, `type`, `irreversible`, `requires_approval` and `depends_on` against the baseline; no new non-ASCII line in either file | same, A3 |
| A4 | guard | `python scripts/validate_repo.py` exit 0 (parent only) | same, A4 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-842.py
```

Proven FAIL before the change (stored at `audits/HUB-AGT-842-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `parent (dispatch)`: `hitl_gate_validator.py --json` on the real workflow file (A3); a run of the workflow itself happens in the pilot (G4b) |

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-AGT-842.py --child` (A4 skipped; decision D-ESC-1). Declare `success_predicate` only if that exits 0 AND `deviations` is empty; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. End the report with the envelope in a fenced json block. Run Python with `-B`.

## 4. Rollback

Both files are copied with sha256 under `planning/paradigm-convergence/baseline-w4/`. Rollback is copying them back. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | Editing a step's flags weakens a gate | MEDIUM | A3 compares every step's flags with the baseline |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-09 | Issued; before the brief was sent, the two git command strings were replaced by descriptions, because `spawn_prompt_auditor.py` rule SB13 refuses a brief that quotes them (pre-edit copy: `audits/HUB-AGT-842-spec-pre-sb13.md`) |

## 7. Closure

Filled at `done`.

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | workflow | `workflows/design-ecosystem.md` steps `scaffold`, `manifest`, `audit-safety`; `commands/scaffold-ecosystem.md` steps 1, 2 and 4; not guarded by a test (prose; the scaffolder's output itself is guarded by `tests/test_ecosystem_scaffolder.py`) |
| S2 | workflow | `workflows/design-ecosystem.md` Rollback Plan; not guarded by a test (backlog: a stale-rule guard forbidding agent git writes in workflow prose) |
