# HUB-TLG-102 - the compiler removes what it no longer produces and survives an interrupted run

| Field | Value |
|---|---|
| Work item | `HUB-TLG-102` (absorbs HUB-TLG-103, decision D-1: one writer per file) |
| Engagement / wave | `hub-tooling-fixes` / `W1` |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `none` (`scripts/agent_compiler.py` is in the owner's lane; its outputs under `.claude/` and `.agents/` are never written by hand and are not in scope) |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 90 tool calls (70 child + 20 parent verification), control plane; `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/agent_compiler.py`, `tests/test_agent_compiler.py`.
**Written by someone else:** `planning/hub-tooling-fixes/**` - the orchestrator.
**Out of scope:** the hub's own `.claude/`, `.agents/` and `scripts/harness/compile-report.json` (recompiled by the orchestrator at integration), `scripts/harness/compile-report.schema.json` and the tables under `scripts/harness/tables/`, `tests/fixtures/**`, every other file. If the fix needs a schema or fixture change, stop and report it in the envelope instead of writing it.

## 2. Content

Defects T2 and T3 (manifest section 2), reproduced 2026-10-18 by `planning/hub-tooling-fixes/checks/HUB-TLG-102.py` on copies of `tests/fixtures/compiler` in scratch folders:

- **T2a (DV-26).** A file removed from a skill's source (`fx-skill/references/notes.md`) stays in `.claude/skills/fx-skill/` and `.agents/skills/fx-skill/` after a compile (listed only as `stale`), and `--check` then exits 1 with two `extra` drift rows.
- **T2b.** In an `--all` run, agent sources removed from the `--sources` folders leave their compiled agents in `.claude/agents/` and `.agents/agents/`, their entries in the report, and the folder of a skill no remaining agent lists, and `--check` exits 0 without seeing any of it.
- **T3 (DV-21, trigger reconstructed).** A compile killed (hard exit, no cleanup) right after its first file write leaves one new skill file and the old report. The next compile exits 1 with `E-OUTPUT-FOREIGN`: it reads its own file as a hand edit, and the tree stays stuck until a human intervenes. A write error raised inside the run already rolls back correctly today (`commit()`); that behaviour must be kept and must cover removals too.

Required behaviour:

1. **Removal of what the compiler owns and no longer produces.** A compile removes, in the same all-or-nothing group as its writes:
   - every file inside a skill folder the report records as the compiler's that the run no longer produces (T2a);
   - in an `--all` run only: the outputs and the report entry of every agent the report records whose source is not in the `--sources` folders, and the registration folder of every skill the report records that no agent of the run lists (T2b).
   It removes nothing else: never a file in a folder the report does not record, never a file it did not record, and an `--agent` subset run removes nothing outside the skill folders of its own agents. `--check` reports each such pending removal as drift (state `extra`) and `--dry-run` lists it; neither removes anything. Empty folders left by a removal are removed too.
2. **Hand edits stay protected.** An unrecorded file inside a recorded skill folder, and a hand edit of a recorded file, are still refused with `E-OUTPUT-FOREIGN` and left untouched.
3. **Rollback covers removals.** A failure inside the commit group restores every file written and every file removed by the run, byte for byte, and the run exits 1 with `E-WRITE-FAILED`.
4. **An interrupted run is recoverable.** After a run killed at any point of its commit, the next compile succeeds (exit 0) without a human step and `--check` is then clean; but a genuine hand edit made after that interrupted run is still refused (requirement 2). The design is the owner's choice (for example a pending record written before the first write and honoured or cleared by the next run); it must be stated in the envelope with the reason. The check injects the kill and the error by patching `agent_compiler._write_atomic(path, data)`, so that function must remain the single primitive every file write of a run goes through.
5. Existing tests in `tests/test_agent_compiler.py` stay green and are not weakened (no assertion removed or loosened; a test changed only where it pinned the old non-removal behaviour - say which in the envelope). New tests cover requirements 1-4 and fail on today's compiler.
6. Script contract C1-C8 holds; the module and its output stay ASCII.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | T2a: one compile removes the orphan file from both registrations; `--check` exits 0 with no drift | `planning/hub-tooling-fixes/checks/HUB-TLG-102.py` part A |
| A2 | T2b: an `--all` run removes the outputs, report entries and orphan skill folder of removed sources; `--check` clean | same script, part B |
| A3 | nothing else is removed and hand edits stay refused (foreign folder, unrecorded file, hand-edited recorded file, `--agent` subset run) | same script, part C |
| A4 | T3: after a run killed right after its first write, the next compile exits 0 and `--check` is clean | same script, part D |
| A5 | an injected write error rolls back every write and removal of the run: tree byte-identical, exit 1 `E-WRITE-FAILED`, a clean compile follows | same script, part E |
| A6 | the compiler suite is green, has more tests than the baseline, and the new suite fails against the baseline compiler | same script, part F |
| A7 | `scripts/agent_compiler.py` passes the script contract | same script, part G |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-tooling-fixes/checks/HUB-TLG-102.py
```

## 4. Rollback

Both files are tracked in git and unchanged since HEAD 655d2dc; the parent keeps a baseline copy under `planning/hub-tooling-fixes/baseline/HUB-TLG-102/`. Rollback is copying the baseline back (or the owner's `git restore` of the two paths). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | A removal rule deletes a file a human made | HIGH | cs-agent-security-auditor (HUB-SEC-101 checks A3 and the removal rule against the report) |
| R2 | The first hub recompile after the fix removes registrations the hub still needs | MEDIUM | cs-agentic-system-architect (runs `--dry-run` first and reads every removal before compiling) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
