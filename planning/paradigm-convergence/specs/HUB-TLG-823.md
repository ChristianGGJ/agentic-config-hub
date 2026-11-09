# HUB-TLG-823 - the builder refuses a truncated section 0 and an S# the owner never said; a reusable owner-words check

| Field | Value |
|---|---|
| Work item | `HUB-TLG-823` |
| Engagement / wave | `paradigm-convergence` / W2 |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-11-08` (`manifest-w2.md`) |
| Phase authorized | `4` |
| Gated files | `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `skills/subagent-briefing/scripts/briefing_lib.py`, `skills/subagent-briefing/scripts/owner_words_check.py` (gate tools, `context/agent-lanes.md` section 3): named by row HUB-TLG-823 of `planning/paradigm-convergence/manifest-w2.md`, approved at the gate on 2026-11-08 |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (50 child + 10 parent verification; control plane: gate tools); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, gate 2 (W2): "ok aprobado, procede con W2"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | A briefing cannot carry a truncated owner request, nor a requirement that claims to quote the owner but does not (HUB-SEC-812 F8 residual, HUB-SEC-811 F5, HUB-SEC-813 O1) |
| S2 | "ok aprobado, procede con W2" | Any engagement, not only this one, can check its specs' section 0 against the owner's words of record (IMP-23) |

## 1. Scope

**Files written by the owner:** `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `skills/subagent-briefing/scripts/briefing_lib.py`, `skills/subagent-briefing/scripts/owner_words_check.py`, `skills/subagent-briefing/SKILL.md`, `tests/test_subagent_briefing.py`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step ARC-823).
**Out of scope:** every other file, including `skills/subagent-briefing/scripts/spawn_prompt_auditor.py` and the config (change them only if a refusal below cannot be expressed in the builder; then stop and report). If the change needs another file, stop and report it.

## 2. Content

1. **Truncation guard (F8 residual).** The builder refuses (exit 2, message naming `0. Original request`) a spec in which any heading line appears between the `0. Original request` heading and the `1. Scope` heading, whatever its level. Today only a deeper heading inside the quote or a shallower one after it is refused; a same-level `## x` pasted into section 0 silently cuts the owner's words.
2. **S# quote guard (F5, O1).** The builder refuses (exit 2, naming the S# id) a spec whose S# table has an owner-quote cell (the second column, the text inside its double quotes) that is not a substring of any owner quote of section 0. Owner quotes are read in both forms: the one-line form `> <date>, <channel>: "<words>"` and the template form `> <words>` followed by `> - <date>, <channel>`; attribution lines (`> - ...`) and empty `>` lines are not quotes. Put the parser in `briefing_lib.py` so the builder and the tool below share it.
3. **`owner_words_check.py` (IMP-23).** `py skills/subagent-briefing/scripts/owner_words_check.py --record <file> --specs <dir> [--json]`. The record is the table of the section whose heading contains `words of record` in `<file>`; each row's last cell holds the owner's words in double quotes. For every `*.md` in `<dir>`: section 0 must yield at least one owner quote, and every quote must equal an entry on record. Exit 0 when all hold, 1 otherwise, 2 on a usage error. Stdlib, `--help`, `--json`, ASCII output (C1-C8). It generalizes `planning/paradigm-convergence/checks/owner_quotes.py`.
4. **SKILL.md.** Document both refusals (name the `same-level` heading case and the `S#` case) and the tool `owner_words_check.py` with its usage, in the hub voice; no path into `templates/`.
5. **Tests** in `tests/test_subagent_briefing.py`: one RED test per rule (same-level heading refused; S# quote not in section 0 refused; owner_words_check passes on record, fails on a missing quote and on a section 0 without quotes, reads the template form); one regression test that a valid spec still builds and audits clean. No further cases without a stated reason; contract checks and adversarial tests of the gate tool are always permitted.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | a same-level heading between sections 0 and 1 is refused, naming section 0 | `planning/paradigm-convergence/checks/HUB-TLG-823.py` A1 |
| A2 | S1 | an S# owner-quote cell not found in section 0 is refused, naming the S# | same script, A2 |
| A3 | guard | a valid spec still builds and passes `spawn_prompt_auditor.py --strict` | same script, A3 |
| A4 | S2 | owner_words_check: on record 0, missing quote 1, no quote 1, template form 0, `--help` 0 | same script, A4 |
| A5 | S1 | SKILL.md documents the tool and both refusals | same script, A5 |
| A6 | guard | linter `--strict` zero findings on the changed scripts and test; briefing suite green with 3 or more new tests | same script, A6 |
| A7 | guard | full suite green (the `--child` run tolerates only the registration-drift test) | same script, A7 |
| A8 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after ARC-823) | same script, A8 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-TLG-823.py
```

Proven FAIL before the change on 2026-11-08 (A1, A2, A4, A5, A6 FAIL; A3, A7 guards PASS).

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-TLG-823.py --child` (A7 tolerates only the registration-drift test and A8 is skipped: the skill is compiled into the registration, which the parent recompiles; decision D-ESC-1). Declare `success_predicate` only if that exits 0 AND `deviations` is empty; otherwise declare `escalation_trigger` (or `max_iterations`) and say why. Run Python with `-B`. Write non-ASCII test data with `chr()`, never as a literal (C7).

## 4. Rollback

The tracked files have copies with sha256 under `planning/paradigm-convergence/baseline-w2/`; `owner_words_check.py` is new (delete it). Rollback is copying back, deleting and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The S# guard refuses legitimate specs whose S# paraphrases on purpose | MEDIUM | the template's S# column is defined as a verbatim quote; HUB-SEC-822 |
| R2 | A builder change breaks briefing for every role | HIGH | A3, A6, A7; HUB-SEC-822; baselines |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-823), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | `tests/test_subagent_briefing.py` `test_a_same_level_heading_inside_section_zero_is_refused`, `test_an_s_quote_not_in_section_zero_is_refused` |
| S2 | validator | `skills/subagent-briefing/scripts/owner_words_check.py` (exit 1 on a quote missing from the record); tests `test_quotes_on_record_pass`, `test_a_quote_missing_from_the_record_fails` |
