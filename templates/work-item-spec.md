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
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `<YYYY-MM-DD>` |
| Phase authorized | `<1-5>` (context/spawn-contract.md section 4; only phase 4 grants paths) |
| Gated files | `<path>`: needs a manifest row naming the file, approved at a human gate (context/agent-lanes.md section 3), or `none` |
| Depends on | `<work item ids or owner hand-offs>`, or `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification), or 60 for the control plane (context/spawn-contract.md section 6); `max_iterations` 3 |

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

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | `<observable property>` | `<command>` exits `<code>` |
| A2 | `<observable property>` | `<command>` exits `<code>` |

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
