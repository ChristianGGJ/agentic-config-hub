# HUB-<AREA>-<NNN> - <one-line title>

<!--
Work-item spec template. One file per work item, at planning/<engagement>/specs/HUB-<AREA>-<NNN>.md,
written only by the orchestrator (context/agent-lanes.md section 2) after the manifest that lists the
item was approved at a human gate. The briefing a child receives quotes this file; a field left as a
placeholder makes the briefing incomplete, so the item is not delegated until every field is filled.
A verdict item (HUB-SEC-*) uses the same template; its acceptance follows
context/spawn-contract.md section 7, "Verdict items". Delete this comment when filling the template.
-->

| Field | Value |
|---|---|
| Work item | `HUB-<AREA>-<NNN>` (area codes: context/agent-lanes.md section 1) |
| Engagement / wave | `<engagement>` / `<wave>` |
| Single owner | `<cs-* role>` (routing: context/agent-lanes.md section 5) |
| Work class | `<S, M, L or IRREVERSIBLE>` per context/spawn-contract.md section 11, with the high-risk item that decided it; class S needs sections 0 to 3 and never applies to an item the orchestrator owns |
| Delegation reason | `<one of the five named reasons of context/spawn-contract.md section 11>` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `<YYYY-MM-DD>` |
| Phase authorized | `<1-5>` (context/spawn-contract.md section 4; only phase 4 grants paths) |
| Gated files | `<path>`: needs a manifest row naming the file, approved at a human gate (context/agent-lanes.md section 3), or `none` |
| Depends on | `<work item ids or owner hand-offs>`, or `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification), or 60 for the control plane (context/spawn-contract.md section 6); `max_iterations` 3 |

## 0. Original request

Paste the owner's request, order or gate answer **verbatim**, in the owner's own language, as a
quote block that carries its date and channel (chat, gate, ticket). One quote per order. The quote
is **immutable** once the spec is issued: when the owner changes the order, append the new words as
a new dated quote below; never edit them into the old one. Then derive the requirements in the
table below. Each S# quotes the fragment of the owner's words it comes from, so every later
criterion can be traced to what the owner actually said. If section 0 and section 2 disagree,
section 0 wins: escalate to the owner instead of choosing between them. When the owner's words
contain a command the briefing auditor forbids (a literal git or `gh` write), the orchestrator must
escalate to the owner and never paraphrase the quote.

> `<the owner's words, exactly as given>`
> - `<YYYY-MM-DD>`, `<chat | gate | ticket>`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | `<fragment of the quote above>` | `<what this item must therefore do>` |
| S2 | `<fragment of the quote above>` | `<what this item must therefore do>` |

## 1. Scope

**Files written by the owner:** `<path>`, `<path>`. Concrete file paths only, no wildcards: the
briefing builder grants exactly these files. Each lies inside the owner's lane
(context/agent-lanes.md section 2); a path outside it splits the item. A verdict item writes none.
**Written by someone else:** `<path> - <who and how>`, or `none`.
**Out of scope:** `<paths and actions the owner must not touch>`.

## 2. Content

What each scope file must contain, stated so the auditor can check it without asking: exact bytes
where bytes matter, the rule or decision each choice follows, and what is explicitly excluded.

## 3. Acceptance

Size the tests by the request, not by habit: one RED test per requested rule (a failing-first test
covering the cases that rule names), one regression test per touched option (proof that each
existing command, option or interface the change touches still behaves as before), and
no further cases without a stated reason; contract checks and adversarial tests of a gate tool are
always permitted. The `Proves` column names the S# ids a row proves; a row that proves no S# (a regression
guard, a contract check) says `guard`.

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | `<observable property>` | `<command>` exits `<code>` |
| A2 | `guard` | `<observable property>` | `<command>` exits `<code>` |

| Observation | Value |
|---|---|
| Observation | runner `child` (the writing child runs it on real input and lists it in `checks_run`) or `parent (dispatch)` (an agent or a workflow, observed by a dispatch after the return), next to `<command, input and the path where its output is stored>`; or `exempt: <class>` (template, standard or `context/`, per decision D-3) |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
<one command, or a short chain, that exits 0 only when A1..An hold>
```

## 4. Rollback

How to undo this item exactly. "Undo by hand" is not a rollback; rewrite the item.

## 5. Risks

| id | Risk | Severity (CRITICAL / HIGH / MEDIUM / LOW) | Owner |
|---|---|---|---|
| R1 | `<risk>` | `<severity>` | `<role or owner>` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `<YYYY-MM-DD>` | Issued |

## 7. Closure

Filled at `done` (acceptance passed on the parent's re-run), before the wave's final verdict, which reads it; not at issue. One row per S# of section 0: the S# id and where its
durable knowledge now lives. The pointer is one of: a `test` (path), a `validator` rule (tool and
rule id), a `context/` row (file and section), an `ADR` (path), or `none` with the reason.

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `<test, validator, context/, ADR or none>` | `<path, tool and rule id, file and section, or the reason for none>` |
| S2 | `<test, validator, context/, ADR or none>` | `<path, tool and rule id, file and section, or the reason for none>` |

Retention rule: in the hub the closed spec stays under `planning/<engagement>/specs/` as a record;
a product ecosystem may git-ignore and purge closed specs under its own manifest, only once the
item is `exited` and every row of this section points somewhere durable. A `none` row counts only
with a reason that says why the requirement needs no `lasting home`.
