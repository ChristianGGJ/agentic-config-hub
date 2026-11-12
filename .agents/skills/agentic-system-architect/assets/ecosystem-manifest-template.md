---
name: "__NAME__"
status: draft
version: "0.1.0"
owner: "<owner>"
---

# Manifest: __NAME__

> Template usage: replace every `<...>`. `status` moves `draft` -> `gated` -> `delivered`, and only
> the owner's explicit reply at the gate moves it past `draft`. Section 0 is never edited after it is written.

## 0. Original request

The owner's words, verbatim, in the owner's language, with the date. Immutable: a changed
requirement is a new dated quote below, never an edit of an old one.

> <date>, <channel>: "<the owner's request, quoted exactly>"

| S# | Owner's words (verbatim quote) | Requirement derived |
|---|---|---|
| S1 | "<quote>" | <what the ecosystem must therefore do> |
| S2 | "<quote>" | <requirement> |

## Component inventory

One row per component. Each component has exactly one accountable owner role, one work class and
the S# it serves.

| Id | Component | Pillar | Purpose | Owner role | Work class | S# |
|---|---|---|---|---|---|---|
| C1 | <name> | <context / skills / agents / workflows> | <one line> | <role> | <S / M / L / IRREVERSIBLE> | S1 |
| C2 | <name> | <pillar> | <one line> | <role> | <class> | S2 |

## Design decisions

Every decision that shaped the ecosystem, with the reason it was taken. A decision without a
rationale cannot be reviewed at the gate.

| Id | Decision | Rationale | Alternative rejected | S# |
|---|---|---|---|---|
| D1 | <what was decided> | <why, in one or two sentences> | <what else was considered and why not> | S1 |
| D2 | <decision> | <rationale> | <alternative> | S2 |

## Fitness criteria

The patterns that judge whether the ecosystem is fit for its purpose, not merely well formed.
Each one is checkable by a person or a tool.

| Id | Pattern | How it is judged | Source |
|---|---|---|---|
| F1 | <e.g. every agent declares all six exit conditions> | <e.g. the loop auditor scores at least 90> | <standard or decision> |
| F2 | <e.g. every irreversible step has a gate before it> | <e.g. the gate validator reports PASS> | <source> |
| F3 | <a pattern specific to this ecosystem's purpose> | <how> | <source> |

## Budget

| Item | Limit | Metered by |
|---|---|---|
| Tool calls per work item | <e.g. 40 in total> | <the transcript, never an estimate> |
| Wall clock per engagement | <e.g. 1 day> | <how> |
| Audit cycles per component | <e.g. 3> | <the ledger> |

## Rollback

How to undo this ecosystem, and what each step costs.

| Step | Action | Consequence |
|---|---|---|
| 1 | <e.g. remove the generated folder> | <what is lost> |
| 2 | <e.g. restore the previous registration> | <what is lost> |

## Words of record

The owner's own words at each gate, quoted whole and dated. An agent never writes these on the
owner's behalf and never paraphrases them.

| Date | Gate | The owner's words | Decision |
|---|---|---|---|
| <date> | <gate id> | "<quote>" | <approved / edited / rejected> |
