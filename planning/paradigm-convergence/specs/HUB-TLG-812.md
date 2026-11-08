# HUB-TLG-812 - a data-driven test guards the clauses W1 introduced and forbids the rules they replaced

| Field | Value |
|---|---|
| Work item | `HUB-TLG-812` |
| Engagement / wave | `paradigm-convergence` / W1 |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-11-08` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-AGT-811`, `HUB-TLG-811`, `HUB-ARC-811`, `HUB-AGT-812` (the clauses it guards) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, chat: "ok escribe el blueprint desde las mejoras a extraer de los demas paradicmas revisados hasta lo extraido de Gentle-AI."
>
> 2026-11-08, gate 1: "ok aprobado, procede con W1"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | The standards W1 introduced cannot silently disappear, and the rules they replaced cannot silently come back (blueprint IMP-10) |
| S2 | "lo extraido de Gentle-AI" | The guard is honest about what it proves: the text is present, not that agents comply |

## 1. Scope

**Files written by the owner:** `tests/test_stale_rules.py`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator.
**Out of scope:** every other file; `scripts/validate_repo.py` is not extended (the test runs in `python -m unittest discover -s tests`, which the gates already run). If the change needs another file, stop and report it.

## 2. Content

1. **One module, `tests/test_stale_rules.py`,** stdlib `unittest` only, script contract C1-C8 (ASCII source; no non-ASCII string literal).
2. **Data tables at module level:**
   - `REQUIRED`: (repo-relative file, literal) pairs. Initial rows (from the parent's grep of the W1 changes): `context/spawn-contract.md` -> `| S9 |`, `The list is closed`, `**Checking order.**`; `AGENTS.md` -> `S1-S9`; `templates/work-item-spec.md` -> `## 0. Original request`, `| # | Proves | Criterion (machine-checkable) | Check |`; `skills/subagent-briefing/assets/briefing-config.hub.json` -> `0. Original request`; `agents/cs-agentic-system-architect.md` -> `never summarized, reordered, merged or omitted`; `agents/cs-agent-security-auditor.md` -> `Audited files`.
   - `FORBIDDEN`: (literal, files it must not appear in, reason) rows. Initial rows: `S1-S8` in `AGENTS.md`, `CLAUDE.md`, every `context/*.md`, every `agents/cs-*.md`, `templates/work-item-spec.md` (replaced by S1-S9); `no other cases` in `templates/work-item-spec.md` and `skills/spec-driven-workflow/SKILL.md` (replaced by the reasoned cardinality rule); `spec_quotes[0]` in `skills/subagent-briefing/scripts/spawn_brief_builder.py` (scope located by position, HUB-SEC-811 F1).
   - A Change Log or history table may mention an old rule: lines of a `## Change Log` section are exempt from `FORBIDDEN`.
3. **A function `scan(root)`** returning a list of finding strings (file, rule, literal), empty when every `REQUIRED` literal is present and no `FORBIDDEN` literal appears outside the exemption. Missing files are findings, not crashes. Read files as UTF-8 with CRLF normalized.
4. **Tests:** one asserting `scan(<repo root>) == []`; one RED test per rule kind proving `scan` reports (a temp copy with a forbidden literal injected; a temp copy with a required literal removed); one test that the Change Log exemption holds. No further cases without a stated reason.
5. **Docstring** states, in these words, that the module `proves text, not compliance`: it guards the presence of the clauses, never that any agent obeys them.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | the module exists | `planning/paradigm-convergence/checks/HUB-TLG-812.py` A1 |
| A2 | S2 | `scan(root)` exists; the docstring says `proves text, not compliance` | same script, A2 |
| A3 | S1 | `scan(repo root)` is empty on the current tree | same script, A3 |
| A4 | S1 | each forbidden literal injected, and each required literal removed, in a temp copy makes `scan` report | same script, A4 |
| A5 | guard | the module is green; script contract `--strict` on it | same script, A5 |
| A6 | guard | `python -m unittest discover -s tests` green | same script, A6 |
| A7 | guard | `python scripts/validate_repo.py` exit 0 (parent only) | same script, A7 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-TLG-812.py
```

Proven FAIL before the change on 2026-11-08 (A1-A6 FAIL: the module does not exist).

**The child runs `py planning/paradigm-convergence/checks/HUB-TLG-812.py --child`** (A7 skipped, decision D-ESC-1). Exit conditions: declare `success_predicate` only if that command exits 0 AND `deviations` is empty; if a row fails, or anything departs from this spec, declare `escalation_trigger` (or `max_iterations`) and say why. Run Python with `-B` so no byte-code cache is written outside the grant.

## 4. Rollback

Delete `tests/test_stale_rules.py` (new, untracked). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The test is mistaken for proof that agents follow the rules | MEDIUM | the docstring and the handoff say "proves text, not compliance" |
| R2 | A legitimate future edit trips a FORBIDDEN row | LOW | rows carry a reason; editing the table is a reviewed change |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |
