# HUB-AGT-843 - the templates restate the contract's class rules without weakening them; the design workflow's machine-readable rollback stops writing git

| Field | Value |
|---|---|
| Work item | `HUB-AGT-843` |
| Engagement / wave | `paradigm-convergence` / W4 (hub plane), amendment A-W4-1; cycle 2 of HUB-AGT-841 and HUB-AGT-842 |
| Single owner | `cs-agent-designer` |
| Work class | M (templates every generated ecosystem consumes and a workflow other sessions run: high-risk items 1 and 3) |
| Delegation reason | lane ownership (the skill's assets, `workflows/**` and `commands/**` are cs-agent-designer's lane) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` section 7b approved at the W4 final gate on `2026-11-09` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | HUB-ARC-843 (the widened checks, done) |
| Ledger state at issue | `assigned`, cycles 1/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-09, chat: "Vamos a continuar con la mejora del hub y los estandares de ecosistemas,"
>
> 2026-11-09, W4 deviations DV-W4-1 and DV-W4-2, option (a): "a en las 2"
>
> 2026-11-09, W4 final gate, option A (amendment A-W4-1): "A"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "los estandares de ecosistemas" | The work-classes template states the resume test, the class guards and the second party exactly as `context/spawn-contract.md` section 11 does (findings SEC841-01, 03); the operating envelope's minimal-risk condition has no discretionary escape (SEC841-04); the handoff ledger offers `PASS_WITH_RISKS` (SEC841-11) |
| S2 | "a en las 2" | DV-W4-2 completed: no step of `workflows/design-ecosystem.md`, prose or JSON, tells any agent to run a git write (SEC841-02) |
| S3 | "A" | The scaffold command tells its reader to run the HITL validator with `--json` and read `result`, because the validator exits 0 even on FAIL (SEC841-13) |

## 1. Scope

**Files written by the owner:** `skills/agentic-system-architect/assets/work-classes-pack-template.md`, `skills/agentic-system-architect/assets/operating-envelope-template.md`, `skills/agentic-system-architect/assets/ecosystem-handoff-template.md`, `workflows/design-ecosystem.md`, `commands/scaffold-ecosystem.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator.
**Out of scope:** every other file, including `ecosystem-manifest-template.md`, `agent-spec-template.md`, `SKILL.md` and the scaffolder. In the workflow keep every step id, its `type`, `irreversible`, `requires_approval` and `depends_on` values. If the change needs another file, stop and report it.

## 2. Content

Read first: `context/spawn-contract.md` section 11 (lines 226-262) and the verdict `planning/paradigm-convergence/audits/HUB-SEC-841-verdict.md` rows SEC841-01, 02, 03, 04, 11 and 13.

1. **Resume test (SEC841-01).** In `work-classes-pack-template.md`, restate the contract's test: someone who was not in the session could finish the item from the owner's request and the version-control diff alone; work that needs the session's reasoning to finish fails it. Keep the template self-contained: no path into the hub.
2. **Class guards (SEC841-03).** Same file, in "Classes" and "Independence": discovery may raise a class and never lowers one without the owner; the class S gate is the owner's explicit reply to an inline manifest (the owner's request verbatim, the files, the acceptance check), recorded in the words of record; file count, command count and the length of a todo list never decide a class; an item the orchestrator owns is never class S, because it has no child to be its second party; name the second party of a class S item: the party that delegated the work re-runs the acceptance, never the executor.
3. **Minimal-risk condition (SEC841-04).** In `operating-envelope-template.md`, any exit signal leads to the minimal-risk condition: remove the qualifier that lets the agent judge whether its own response is safe. A row's "Response" may only add steps before the stop.
4. **Handoff ledger (SEC841-11).** In `ecosystem-handoff-template.md`, the verdict placeholder offers `PASS_WITH_RISKS`.
5. **Workflow JSON rollback (SEC841-02).** In `workflows/design-ecosystem.md`, the `rollback` of the `author-components` step no longer tells the executor to restore modified files with a version-control command: it deletes the newly created files the approved manifest lists, and restoring a modified file is an action awaiting the owner's order. No git command name may appear anywhere in the file, not even in a sentence that forbids it: describe the action instead (as the prose Rollback Plan already does).
6. **Command (SEC841-13).** In `commands/scaffold-ecosystem.md` Step 3, the `hitl_gate_validator.py` line gets `--json`, and the text says to read the `result` key, because the validator exits 0 even on FAIL.
7. English and ASCII in every added or changed line; the template note "keep every rule" stays true.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | widened `checks/HUB-AGT-841.py --child` exit 0: the template contains "not in the session", "diff" and "session's reasoning"; every template stays complete, ASCII and free of hub paths | `planning/paradigm-convergence/checks/HUB-AGT-843.py` A1 |
| A2 | S1 | the work-classes template contains "never lowers", "orchestrator owns is never class S", "words of record", "never decide a class" and "inline manifest" | same, A2 |
| A3 | S1 | the operating envelope no longer contains "clearly safe" | same, A3 |
| A4 | S1 | the handoff template contains `PASS_WITH_RISKS` | same, A4 |
| A5 | S2 | widened `checks/HUB-AGT-842.py --child` exit 0: no git write verb anywhere in the workflow; step flags unchanged; `hitl_gate_validator.py --json` result PASS | same, A5 |
| A6 | S3 | every `python ... hitl_gate_validator.py` line of the command has `--json`; the command says `result`; no new non-ASCII line in any scope file | same, A6 |
| A7 | guard | `python scripts/validate_repo.py` exit 0 (parent only) | same, A7 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-843.py
```

Proven FAIL before the change (stored at `audits/HUB-AGT-843-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `parent (dispatch)`: the scaffolder run in HUB-TLG-842 renders these templates into a scratch ecosystem; `hitl_gate_validator.py --json` on the real workflow (A5) |

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-AGT-843.py --child` (A7 skipped; decision D-ESC-1). Declare `success_predicate` only if that exits 0 AND `deviations` is empty; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. End the report with the envelope in a fenced json block. Run Python with `-B`.

## 4. Rollback

The five files are copied with sha256 under `planning/paradigm-convergence/baseline-w4b/`. Rollback is copying them back. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | A restatement weakens a contract rule again | HIGH | A1 and A2 test the wording; HUB-SEC-842 rules on meaning |
| R2 | Editing a step's flags weakens a gate | MEDIUM | A5 compares every step's flags with the baseline |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-09 | Issued |

## 7. Closure

Filled at `done`.

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | skill assets | `skills/agentic-system-architect/assets/work-classes-pack-template.md` sections "Classes", "The resume test", "Independence"; `operating-envelope-template.md` "Minimal-risk condition"; `ecosystem-handoff-template.md` section 5; rendered into every ecosystem by the scaffolder (`tests/test_ecosystem_scaffolder.py` compares output with the assets); the wording itself is not guarded by a hub test (the engagement checks are not a lasting home) |
| S2 | workflow | `workflows/design-ecosystem.md` step `author-components` rollback and the Rollback Plan; not guarded by a test (backlog: a stale-rule guard forbidding agent git writes in workflow text) |
| S3 | command | `commands/scaffold-ecosystem.md` Step 3; not guarded by a test |
