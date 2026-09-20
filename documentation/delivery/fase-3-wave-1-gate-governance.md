# Phase 3 Wave 1: HUMAN GATE Governance Specification

**Role:** Universal Agentic System Architect (`agents/cs-agentic-system-architect.md`)
**Wave:** 1 of 6 (premise plane)
**Closes:** Premise finding P1 - the architecture has no human gate
**Status:** SPECIFICATION. This document defines the contract. Wave 5 implements it.
**Conformance test:** `tests/test_gate_conformance.py` (red until Wave 5 lands)

---

## 1. Purpose

Phase 2 replaced the HUMAN GATE with an automated auditor. This document restores it as
a first-class element of the BSP execution model and defines exactly what Wave 5 must
build. It is written so that a reader can implement it without consulting the audit
report.

It changes no runtime code. Nothing in `scripts/` or `.workflow_state.db` is touched by
Wave 1.

---

## 2. The Defect Being Closed

Across the 6 executable workflows, 11 steps declare `requires_approval: true`, guarding
8 steps declared `irreversible: true`. `hitl_gate_validator.py` validates their placement
and returns PASS. `scripts/workflow_runner.py` never reads the field: a search for
`gate|approv|pause|hitl|confirm|interrupt` across its 1,030 lines returns zero matches.

The ledger schema confirms the omission is structural, not incidental:

```
execution_ledger.state CHECK IN (
    PENDING, DISPATCHED, RUNNING, STAGED, AUDITING, SUCCEEDED, FAILED, ESCALATED )
```

`ESCALATED` models the path to a human on **failure**. No state models the path to a
human for **approval**. The state machine cannot express "waiting for a person", so the
runner cannot wait for one.

### 2.1 The gate is not ignored - it is inverted

"Ignores the gate" understates the defect. The runner compiles gate steps into
autonomous agent dispatches. Reproduce it:

```bash
python scripts/workflow_runner.py --workflow workflows/team-development.md \
  --completed discovery,component-inventory --harness claude-code
```

The emitted script creates a worktree for `manifest-gate` and invokes
`claude --agent cs-agent-designer -p "..."` with a prompt whose body is the gate's own
description: *"HUMAN GATE: hard stop. The human-reviewer approves, edits, or rejects the
H1 Component Inventory..."*.

The step that exists to stop execution until a person decides is handed to an agent to
perform - and specifically to `cs-agent-designer`, one of the producers whose work the
gate governs. The producer is dispatched to approve the manifest that authorises its own
tasks.

This is the standing Red Line ("never let a specialist audit their own work") compiled
into the dispatch path. It is the reason criterion C2 exists: a gate that reaches a
harness has already failed, whatever the harness then does with it.

---

## 3. The Two Gate Patterns

The workflows in this repository use two distinct patterns. Any implementation that
handles only one of them is wrong. This is the single most important section of this
document.

### Pattern A - Topological gate (6 of 8 irreversible steps)

A dedicated node of `type: "gate"` sits upstream of the irreversible work. The gate node
performs no work of its own; approving it *is* completing it.

```
[ plan ] --> [ human-approval ]  --> [ scaffold ]
             type: gate              type: action
             requires_approval: true irreversible: true
             irreversible: false     requires_approval: false
```

Used by `design-ecosystem`, `diagnose-runaway`, `gate-multiagent-workflow`,
`harden-agent`, and `project-planning-pipeline`.

### Pattern B - Self-gated step (2 of 8 irreversible steps)

The irreversible step carries the approval requirement itself. The step is both the gate
and the work. Approving it does **not** complete it; approval unblocks its dispatch.

```
[ security-audit ] --> [ integrate ]
                       type: action
                       requires_approval: true
                       irreversible: true
                       rollback: "git revert the integration commit"
```

Used by `team-development.integrate` and `project-planning-pipeline.push-tickets`.

### Consequence

Approval resolves differently per pattern:

| Step shape | On APPROVED the step becomes | Rationale |
|---|---|---|
| `type: "gate"` | `SUCCEEDED` | The node is the decision. There is no work behind it. |
| `type: "action"` + `requires_approval: true` | dispatchable (`PENDING` -> `DISPATCHED`) | The work has not run yet. Marking it SUCCEEDED would **skip the integration entirely**. |

Treating Pattern B like Pattern A silently skips irreversible work while reporting
success. An implementation MUST branch on `type`.

All 11 gates declare `on_failure: "escalate"`, so rejection maps onto semantics the
workflows already declare.

---

## 4. State Machine

One new ledger state is required: `AWAITING_APPROVAL`. Rejection reuses the existing
`ESCALATED` state, honouring each gate's declared `on_failure: "escalate"`.

```
PENDING
  |
  +-- requires_approval == false --> DISPATCHED --> RUNNING --> STAGED --> SUCCEEDED
  |
  +-- requires_approval == true  --> AWAITING_APPROVAL
                                        |
                                        +-- REJECTED --> ESCALATED  (terminal)
                                        |
                                        +-- APPROVED
                                              |
                                              +-- type == "gate"  --> SUCCEEDED
                                              |
                                              +-- otherwise       --> DISPATCHED --> ... --> SUCCEEDED
```

**Required CHECK constraint after migration:**

```
state IN ('PENDING','DISPATCHED','RUNNING','STAGED','AUDITING',
          'AWAITING_APPROVAL','SUCCEEDED','FAILED','ESCALATED')
```

---

## 5. Where the Gate Is Enforced

`WorkflowDAG.get_frontier()` (`scripts/workflow_runner.py:153`) is the single chokepoint:
every dispatch in the system originates there. It currently returns every step whose
`depends_on` set is satisfied, with no awareness of approval.

Wave 5 MUST split its result:

```python
# Required shape. Names are normative.
def get_frontier(self, completed, approved):
    """Returns (dispatchable, awaiting_approval)."""
```

- `dispatchable` - steps whose dependencies are met AND which are not gated, or whose
  gate has been approved.
- `awaiting_approval` - steps whose dependencies are met but whose approval is absent.

A step in `awaiting_approval` MUST NOT be passed to any harness adapter
(`ClaudeCodeHarnessAdapter`, `AntigravityHarnessAdapter`, or any future adapter). This is
the hard boundary: a gate that reaches a harness is a gate that has failed.

Blocking of downstream work needs no new mechanism. An unapproved gate is simply not in
`completed`, so `depends_on` withholds its dependents exactly as it already does for
incomplete work.

---

## 6. Approval Contract

### 6.1 The `approval_log` table

Approvals must be as auditable as audits. A new table, written once per decision, never
updated:

```sql
CREATE TABLE approval_log (
    approval_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id                 TEXT NOT NULL,
    workflow_name           TEXT NOT NULL,
    superstep               INTEGER NOT NULL,
    decision                TEXT NOT NULL CHECK (decision IN ('APPROVED','REJECTED')),
    approver                TEXT NOT NULL,
    rationale               TEXT,
    approved_payload_sha256 TEXT NOT NULL,
    requested_at            TIMESTAMP NOT NULL,
    decided_at              TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES execution_ledger(task_id) ON DELETE CASCADE
);
```

### 6.2 `approved_payload_sha256` - the binding field

An approval authorises **specific content**, not a step name. The field stores the
SHA-256 of the material the human saw when deciding: the step definition plus the
manifest or artifact under review.

If that hash no longer matches at dispatch time, the approval is **void** and the step
returns to `AWAITING_APPROVAL`. Without this field, a system can present one manifest for
approval and execute another - the exact failure class this wave exists to close.

### 6.3 Rules

1. **Named approver.** `approver` is mandatory and must be non-empty. Anonymous approval
   is refused.
2. **No self-approval.** An approver identity belonging to an agent in the run is
   refused. This makes the standing Red Line ("never let a specialist audit their own
   work") executable rather than advisory.
3. **Append-only.** A decision is never updated or deleted. A changed decision is a new
   row; the latest row for a `task_id` governs.
4. **Rejection requires a rationale.** `APPROVED` may omit it; `REJECTED` may not.
5. **No blanket approval.** One decision authorises one `task_id` in one workflow run.
   There is no "approve all" and no session-wide consent.

---

## 7. Headless Behaviour

A gate must not block an unattended process forever. On reaching a frontier that contains
only unapproved gates, the runner MUST:

1. Write `AWAITING_APPROVAL` rows for each pending gate, with `requested_at` set.
2. Emit the pending set (human-readable, and `EVT_AWAITING_APPROVAL` in IPC mode).
3. Exit cleanly with a **distinguishable exit code**.

**Exit codes are normative:**

| Code | Meaning |
|---|---|
| 0 | Workflow complete, nothing pending |
| 1 | Error or failure |
| 2 | Halted awaiting human approval - **not an error** |

Code 2 must be distinct from 1. A CI or wrapper script that treats "awaiting approval" as
a failure will be patched to ignore it, which removes the gate.

Resumption uses the existing `--resume` path: after a decision is recorded, `--resume`
recomputes the frontier and proceeds.

### Required CLI surface

```
--list-gates                      Show pending gates for the workflow
--approve <task_id> --approver <name> [--rationale "..."]
--reject  <task_id> --approver <name>  --rationale "..."
```

### Required IPC surface

Events: `EVT_AWAITING_APPROVAL`. Commands: `APPROVE_GATE`, `REJECT_GATE`, carrying the
same fields as the CLI.

`scripts/workflow_monitor.py` MUST surface pending gates in all three modes (snapshot,
watch, web). A pending gate that is invisible on the dashboard is a stalled workflow with
no explanation.

---

## 8. Migration Requirement

This is the highest-risk element of Wave 5 and the reason it is specified here.

`StatePersistenceEngine._init_db()` uses `CREATE TABLE IF NOT EXISTS`. An existing
database therefore **never receives a schema change**. Adding `AWAITING_APPROVAL` to the
CHECK constraint without a migration produces this failure:

- A fresh database gets the new constraint and the gate works.
- The existing `.workflow_state.db` (22 committed contracts, 14 audit records) keeps the
  old constraint. The runner attempts to write `AWAITING_APPROVAL`, the CHECK rejects it,
  and **the gate raises an exception instead of blocking**.

That failure mode **opens the door**: the natural response to "the gate throws an error"
is to remove the gate. A control that fails open is worse than no control, because it is
trusted.

SQLite cannot alter a CHECK constraint in place; the table must be rebuilt.

**Wave 5 MUST therefore deliver:**

1. A `schema_version` table with an integer version.
2. Version detection on every open. An unknown or older version triggers migration;
   it never proceeds on a stale schema.
3. A file-level backup of the database taken before migration.
4. Post-migration verification: row counts preserved across all four tables, and every
   `committed_contracts.sha256_checksum` unchanged. The database is a forensic artifact;
   a migration that alters it has corrupted evidence.
5. **Refuse to run on migration failure.** Never fall back to the old schema and
   continue.

---

## 9. Reconciling the Phase 2 FSM With the 5-Phase Protocol

The central Phase 2 specification (section 5) defines the audit feedback FSM. Its PASS
branch reads:

```
EVALUADOR_FSM --> CAPA_3_CONSOLIDACION: Score >= 90 & 0 Defectos Criticos [PASS]
CAPA_3_CONSOLIDACION --> [*]: Commit Atomico ACID (committed_contracts)
```

A PASS verdict reaches an atomic commit with no human in the path. The human appears only
on the FAIL branch. **Corrected PASS branch:**

```
EVALUADOR_FSM --> CAPA_3_CONSOLIDACION: Score >= 90 & 0 Defectos Criticos [PASS]
CAPA_3_CONSOLIDACION --> HUMAN_GATE: step.requires_approval == true
CAPA_3_CONSOLIDACION --> [*]: step.requires_approval == false [Commit Atomico ACID]
HUMAN_GATE --> [*]: APPROVED [Commit Atomico ACID]
HUMAN_GATE --> ESCALACION_HUMANA: REJECTED
```

An automated PASS is a necessary condition for commit, never a sufficient one, wherever
the workflow declares a gate.

### Phase mapping

The 5-Phase Protocol appears zero times in the Phase 2 specification. It is already
encoded in the workflow step descriptions and maps onto step shapes as follows:

| Phase | Step shape | Gate |
|---|---|---|
| 1 DISCOVERY (read-only) | `type: action`, `irreversible: false` | none |
| 2 MANIFEST | `type: action`, produces H1 | none |
| 3 HUMAN GATE | `type: gate`, `requires_approval: true` | **this specification** |
| 4 IMPLEMENTATION | `type: action`, may be `irreversible: true` | Pattern A upstream, or Pattern B in place |
| 5 SELF-REVIEW & HANDOFF | `type: check`, produces H5 | none |

---

## 10. Conformance Criteria for Wave 5

Numbered and machine-checkable. `tests/test_gate_conformance.py` encodes C1 through C6.

| # | Criterion |
|---|---|
| C1 | `get_frontier()` returns a two-part result; a step with `requires_approval: true` and no approval appears only in `awaiting_approval`. |
| C2 | No step in `awaiting_approval` is passed to any harness adapter. |
| C3 | A `type: "gate"` step resolves to `SUCCEEDED` on approval. A `type: "action"` step with `requires_approval: true` becomes dispatchable and still executes its work. |
| C4 | A run halting on a gate exits with code 2 and writes `AWAITING_APPROVAL` rows. |
| C5 | An approval with an empty `approver`, or a `REJECTED` decision with no rationale, is refused. |
| C6 | An approval whose `approved_payload_sha256` no longer matches is void; the step returns to `AWAITING_APPROVAL`. |
| C7 | Opening a database at an older `schema_version` triggers backup, migration and verification, or refuses to run. Verified manually against a copy of the current ledger; not covered by C1-C6. |

Wave 5 is complete when C1-C6 pass and C7 is demonstrated on a copy of
`.workflow_state.db` with all 22 contract checksums intact.

---

## 11. Scope and Rollback

**In scope for Wave 1:** this document and `tests/test_gate_conformance.py`.

**Explicitly out of scope:** `scripts/workflow_runner.py`, `scripts/workflow_monitor.py`,
the database schema, and `.workflow_state.db`. Wave 1 specifies; Wave 5 implements.
Implementing ahead of an approved design is the practice that produced the defect this
wave closes.

**Rollback:** both artifacts are new files. Deleting them reverts the wave completely.
No existing file is modified.

---

**Wave 1 status:** delivered, pending human review.
**Next gate:** Wave 2 (de-stale the API specification) opens with its own manifest.
