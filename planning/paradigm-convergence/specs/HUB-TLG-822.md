# HUB-TLG-822 - the stale-rule guard checks clause text, ignores comments, keeps its exemption narrow and reports globs that match nothing

| Field | Value |
|---|---|
| Work item | `HUB-TLG-822` |
| Engagement / wave | `paradigm-convergence` / W2 |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-11-08` (`manifest-w2.md`) |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-ARC-822`, `HUB-AGT-821`, `HUB-AGT-822` (the clauses it guards) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, gate 2 (W2): "ok aprobado, procede con W2"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | The lasting guard protects what the clauses say, not just their labels, so a W1 or W2 rule cannot be inverted or deleted with the suite green (HUB-SEC-813 T1) |
| S2 | "ok aprobado, procede con W2" | The guard is precise: comments do not satisfy it, its exemption cannot hide a live stale rule, and a glob that matches nothing is reported (HUB-SEC-813 T2, T3) |

## 1. Scope

**Files written by the owner:** `tests/test_stale_rules.py`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator.
**Out of scope:** every other file. If the change needs another file, stop and report it.

## 2. Content

1. **REQUIRED gains clause text (T1).** Keep every existing row and add these (file, literal) rows, matched with whitespace collapsed as today: `context/spawn-contract.md` -> `A finding never widens a grant`, `under `open_risks``, `belongs to the list too`, `the threshold that fires first wins`, `declares the exit condition that`, `observation of it running on real input`; `agents/cs-agent-security-auditor.md` -> `A verdict without this table is malformed`; `templates/work-item-spec.md` -> `## 7. Closure`.
2. **Comments do not count (T2).** Strip HTML comments (`<!-- ... -->`) before matching REQUIRED literals, so a clause kept only inside a comment is reported missing.
3. **Narrow Change Log exemption (T2).** A FORBIDDEN literal is exempt only on a table row (a line starting with `|`) inside a `## Change Log` section. Any other line - prose under the log, a line after the log table, a line under a `###` heading inside the log - is checked. Ignore headings inside fenced code blocks when finding the section.
4. **Wider FORBIDDEN coverage (T3).** The `S1-S8` row also covers `skills/**/*.md`, `skills/**/*.json` and `workflows/*.md`. A FORBIDDEN glob that matches no file is itself a finding (naming the glob), so a mistyped path cannot pass silently. Keep `_mirror()` copying every file the tables reference, including the new globs.
5. **Tests:** one RED test per rule (a required clause only in a comment is reported; a stale literal after the Change Log table is reported while one in a log table row is exempt; a stale literal in a skill and in a workflow is reported; a zero-match glob is reported); `scan(<repo root>) == []` still holds. The docstring keeps `proves text, not compliance`. Script contract C1-C8; non-ASCII test data, if any, with `chr()`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | REQUIRED carries the eight clause rows | `planning/paradigm-convergence/checks/HUB-TLG-822.py` A1 |
| A2 | S2 | a required clause only inside an HTML comment is reported | same script, A2 |
| A3 | S2 | a stale rule after the Change Log table is reported; inside a log table row it is exempt | same script, A3 |
| A4 | S2 | FORBIDDEN covers `skills/**/*.md` and `workflows/*.md` | same script, A4 |
| A5 | S2 | a FORBIDDEN glob with zero matches is reported; the real tree scans clean | same script, A5 |
| A6 | guard | module green; linter `--strict` zero findings; docstring kept | same script, A6 |
| A7 | guard | `python -m unittest discover -s tests` green | same script, A7 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-TLG-822.py
```

Proven FAIL before the change on 2026-11-08 (A1-A5 FAIL; A6 guard PASS; A7 was red only from registration drift during HUB-AGT-822 and is green after ARC-823c).

**Observation (D-3):** the guard runs in the full suite on the real tree (`python -m unittest discover -s tests`); the parent records that run.

**Exit conditions.** No row depends on the registration, so run the full command. Declare `success_predicate` only if it exits 0 AND `deviations` is empty; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. Run Python with `-B`.

## 4. Rollback

The file is tracked (committed in W1); a copy with sha256 is under `planning/paradigm-convergence/baseline-w2/`. Rollback is copying it back. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The wider globs make the guard slow or noisy | LOW | the zero-match rule and a clean real-tree scan (A5) |
| R2 | The guard is read as proof that agents comply | MEDIUM | the docstring and the handoff say it proves text, not compliance |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-823), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | `tests/test_stale_rules.py` REQUIRED clause rows and `test_missing_required_literal_is_reported` |
| S2 | test | `tests/test_stale_rules.py` `test_required_clause_only_in_comment_is_reported`, `test_stale_prose_in_or_after_change_log_is_reported`, `test_zero_match_glob_is_reported` |
