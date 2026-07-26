# Traceability and Work-Item States

How a work item moves from idea to done, who is allowed to move it, what the plan-spec-test chain
guarantees, and how audit cycles are counted so a malformed handoff cannot burn one.

---

## 1. The chain

```
idea brief
   -> PLAN.md task (id, owner, milestone, estimate, acceptance sketch)
      -> specs/GDT-<AREA>-<NNN>.md (the executable contract)
         -> implementation (only the affected paths)
            -> test naming the id ("# GDT-GPL-001 - covers ...")
               -> handoff report citing the id
                  -> audit verdict
```

Every arrow is checkable:

| Link | Checked by |
|------|-----------|
| brief -> plan | `scope_coverage_checker.py` (nothing forgotten), `plan_dag_validator.py` (structure) |
| plan -> spec | `spec_traceability_matrix.py` X1/X2/X3 (one spec per task, no orphans) |
| spec -> implementation | the agent's manifest diff (deviations must be empty) |
| spec -> test | `spec_traceability_matrix.py` X4/X5 (id appears in a test) |
| implementation -> done | the spec's own acceptance criteria plus the DoD rows |

The value of putting the id in the test file is exactly this: coverage becomes a measurement instead of
a claim.

---

## 2. State machine

```
proposed --(human approves the plan)--> approved --(owner starts Phase 1)--> in-progress
   in-progress --(delivered)--> in-audit --(PASS)--> done
                                  |
                                  +--(FAIL)--> remediation --> in-audit   [max 3 cycles]
   any state --(cancelled)--> dropped        (id retired, never reused)
```

Who may change what:

| Transition | Who |
|------------|-----|
| `proposed -> approved` | **human** at the plan gate. Never an agent. |
| `approved -> in-progress` | the owning agent, after its own Phase 2 manifest is approved |
| `in-progress -> in-audit` | the owning agent, on delivery |
| `in-audit -> done` | the **auditor**, on PASS. The producer never marks its own work done. |
| `in-audit -> remediation` | the auditor, on FAIL (consumes one audit cycle) |
| `remediation -> in-audit` | the producer, after fixing |
| `* -> dropped` | human |

The tech lead is the only writer of the ledger that aggregates these states
(`MANIFEST.md` in the ecosystem, per `context/ecosystem-overview.md`).

---

## 3. Audit-cycle accounting

Three audit cycles per artifact (`context/exit-condition-taxonomy.md`). What consumes one:

| Event | Consumes a cycle? |
|-------|-------------------|
| Auditor reviews and returns FAIL with findings | **Yes** |
| Auditor reviews and returns PASS | No (the item closes) |
| Spec rejected on sight for a missing required field (contract violation) | **No** |
| Handoff report missing a required field | **No** - rejected, not audited |
| Producer asks a clarifying question | No |
| Human changes the spec mid-flight | No, but the cycle counter resets and the change is logged |

Why the "rejected on sight" exemption matters: without it, a producer could exhaust an artifact's audit
budget by submitting three malformed handoffs, and the item would escalate for the wrong reason. Two
malformed handoffs from the same role escalate the **role**, not the item.

---

## 4. Metadata agreement

The spec repeats four fields from the plan (id, owner, milestone, estimate). Repetition invites drift,
so the matrix checks it:

| Rule | Finding |
|------|---------|
| Spec `plan_task` must exist in the plan | X2 |
| One spec per plan task | X3 |
| Spec milestone equals plan milestone | X6 |
| Spec owner equals plan owner | X7 |

When they disagree, the **plan wins** for sequencing (it owns the DAG) and the spec wins for execution
detail (it owns the contract). Either way the disagreement is fixed before work starts, never reasoned
around.

---

## 5. Done means verified

`done` requires:

1. Every acceptance criterion in the spec reported with its result.
2. Every applicable DoD row for the change type reported.
3. Manifest diff with **empty** deviations.
4. Auditor verdict PASS.
5. Dependencies also `done` - the matrix flags a done item whose dependency is not (X8), because that
   ordering violation usually means someone marked code-written as done.

"The code is written" is `in-progress`. "It passed" is `done`. Conflating them is how a milestone reports
green and then fails at integration.

---

## 6. Reporting

Two artifacts the tech lead produces from this chain:

**Per-milestone status** (from `spec_traceability_matrix.py --json`): tasks specced %, tasks tested %,
state histogram, and the list of blocking gaps.

**Handoff report to the human** (T5): the ledger summary, all verdicts, deviations (must be empty), open
risks, and the exit condition that ended each item. It cites ids, never prose descriptions - an item
without an id is untracked work and is not accepted.

---

## 7. Anti-patterns

| Anti-pattern | Consequence |
|--------------|-------------|
| Work with no id | Untracked; invisible to the matrix and to the ledger |
| Two specs for one task | Two contracts, two owners, guaranteed conflict |
| Tests that never name an item id | Coverage becomes an assertion nobody can verify |
| The producer marking its own item `done` | The audit gate is bypassed |
| Rewriting acceptance criteria to make a FAIL pass | Converts a quality problem into a hidden one |
| A spec edited after work started, without resetting the cycle counter | The audit budget silently shrinks |
| Ids reused after a `dropped` item | History becomes ambiguous; the matrix cannot be trusted |

---

## 8. Checklist before closing a milestone

- [ ] `spec_traceability_matrix.py --plan PLAN.md --specs specs/ --tests tests/ --require-tests` PASS.
- [ ] 100% of the milestone's plan tasks have a spec; 100% have a test where the DoD requires one.
- [ ] Every item is `done`, with an auditor PASS on record.
- [ ] No item is `done` while a dependency is not (X8 clean).
- [ ] The milestone's exit criterion is demonstrated, not assumed.
- [ ] The handoff report cites every id, with deviations empty.
