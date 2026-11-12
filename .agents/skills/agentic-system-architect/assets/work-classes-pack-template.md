# Work Classes: __NAME__

> Template usage: this pack restates the rules the ecosystem's own orchestrator applies. It is
> self-contained: adapt the wording to the ecosystem, but keep every rule. Remove this note.

## Classes

The orchestrator proposes a class per work item; the owner confirms it at the gate. When the
class is unclear, the higher class applies. Discovery may raise a class; it never lowers one
without the owner. File count, command count and the length of a todo list never decide a class.
An item the orchestrator owns is never class S, because it has no child to be its second party.

| Class | Test | Gate | Audit depth |
|---|---|---|---|
| **S** | Passes the resume test, is reversible, stays in one lane and names no high-risk item | The owner's explicit reply to an inline manifest | Passive: deterministic checks and a second party's re-run of the acceptance command |
| **M** | Fails the resume test, or names one high-risk item | A hard gate on the manifest | The auditor, one lens |
| **L** | Names several items, or several high-risk items | A hard gate on the manifest | The auditor, full review |
| **IRREVERSIBLE** | Has any irreversible effect | A hard gate before each irreversible action | The auditor, full review, plus a rollback per action |

## The resume test

A work item passes the resume test when someone who was not in the session could finish it from
the owner's request and the version-control diff alone. Work that needs the session's reasoning to
finish fails the test. An item that fails it is at least class M.

## High-risk items

An item naming any of these is at least class M:

1. Data, or an irreversible effect.
2. Security: secrets, permissions, trust boundaries.
3. Contracts that others consume: interfaces, schemas, public names.
4. Concurrency: shared state, ordering, retries of non-idempotent actions.
5. Delivery or environment: commit, push, publish, deploy, configuration of a live system.
6. No test would catch a regression.

Every irreversible action is gated per action, whatever the class. One approval never covers a
later action.

## Intent chain

The owner's intent travels unbroken from request to verdict:

`L1 -> S# -> A# -> dod_rows -> verdict`

- **L1** is the owner's request, quoted verbatim and never edited.
- Each **S#** quotes the owner's words it derives from.
- Each **A#** acceptance row names the S# it proves.
- Each entry of **dod_rows** in a return envelope cites its S#.
- The **verdict** cites the sha256 of every file it audited.

A child receives a reference to the spec and its S# rows, never a paraphrase. A changed
requirement is a new dated quote, not an edit of the old one.

## Definition of done

Work is done only when all the layers that apply to its class hold:

1. **Conformance** - the spec's acceptance command, re-run by the party that delegated the work,
   never the executor's own list of checks.
2. **Independent verdict** - the auditor's verdict, bound to the sha256 of what it audited. Not
   required for class S, which closes on the re-run in layer 1.
3. **Observation** - for class L and IRREVERSIBLE work on an artifact that runs: a captured trace
   rated healthy, an evaluation at or above its baseline, or the owner's smoke test recorded with
   the owner's own words.

A verdict computed over bytes that later changed is stale and is never recorded.

## Independence

The class S gate is the owner's explicit reply to an inline manifest (the owner's request verbatim,
the files, the acceptance check), recorded in the words of record. The second party of a class S
item is the party that delegated the work: it re-runs the acceptance, never the executor.

The rule is that nobody audits their own work. The role that produced an artifact never issues the verdict on it,
and a role that finds a defect in someone else's lane reports it; it does not fix it in place.
