# HUB-AGT-821 - a closed spec says where its durable knowledge went

| Field | Value |
|---|---|
| Work item | `HUB-AGT-821` |
| Engagement / wave | `paradigm-convergence` / W2 |
| Single owner | `cs-agent-designer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-11-08` (`manifest-w2.md`) |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, gate 2 (W2): "ok aprobado, procede con W2"
>
> 2026-11-08, amendment A-W2-1 (appended for cycle 2): "ok aprobado, procede con la enmienda"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | A spec does not rot in place: at closure it states where each requirement's lasting knowledge now lives (blueprint IMP-13) |
| S2 | "ok aprobado, procede con W2" | The closure follows the gate's decision D-5: hub specs stay as records; product ecosystems may purge theirs under their own manifest |

## 1. Scope

**Files written by the owner:** `templates/work-item-spec.md`, `skills/spec-driven-workflow/SKILL.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step ARC-823).
**Out of scope:** every other file; sections 0 to 6 of the template keep their headings, field rows and meaning; the skill's pre-existing non-ASCII lines stay (add none). If the change needs another file, stop and report it.

## 2. Content

Write in the hub's own words; copy no external text.

1. **`templates/work-item-spec.md` - new `## 7. Closure`,** after `## 6. Revisions`. Filled when the item closes (not at issue). A table, one row per S#: the S# id and where its durable knowledge went - a `test` (path), a `validator` rule (tool and rule id), a `context/` row (file and section), an `ADR` (path), or `none` with the reason. Then one sentence with the D-5 rule: in the hub the closed spec stays under `planning/<engagement>/specs/` as a record; a product ecosystem may git-ignore and purge closed specs under its own manifest, once every row of this section points somewhere durable. The words `S#`, `test`, `validator`, `context/`, `ADR`, `none`, `planning/`, `product ecosystem` and `purge` appear in the section.
2. **`skills/spec-driven-workflow/SKILL.md` - a Closure step** (a heading containing the word `Closure`, after Self-Review or as its last step): when a spec is done, record for each requirement where its `durable knowledge` now lives (test, validator rule, ground-truth document, decision record), so the spec can be archived without losing anything. The skill stays self-contained: no new reference to `templates/`, `../` or any hub path.
**Cycle 2 (audit HUB-SEC-821, amendment A-W2-1).**

4. **Observation row (SEC821-05).** In the template's section 3, after the acceptance table and before the acceptance command, add a one-row table or line named `Observation` where the spec names one run of the delivered artifact on real input - the command, the input and where the output is stored - or `exempt: <class>` (template, standard or `context/`, per decision D-3). The words `Observation` and `exempt: <class>` appear in section 3.
5. **Purge rule aligned with `standards/spec-lifecycle.md` (SEC821-07, 08).** In the template's section 7 retention sentence: a product ecosystem may purge a spec only once it is `exited`, and a `none` row counts only with a reason that says why the requirement needs no `lasting home`. In the skill's Closure step, the same two conditions in its own words (`exited`, `lasting home`), without hub paths.

3. **Unchanged:** everything W1 introduced (section 0, S#, Proves, the cardinality rule); the W1 acceptance check `HUB-AGT-811.py --child` keeps passing.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | template headings 0 to 7 present and in order; 7 is `Closure` | `planning/paradigm-convergence/checks/HUB-AGT-821.py` A1 |
| A2 | S1 | the Closure section names S#, test, validator, `context/`, ADR and none | same script, A2 |
| A3 | S2 | the Closure section states the D-5 rule (`planning/`, product ecosystem, purge) | same script, A3 |
| A4 | S1 | the skill has a Closure step about durable knowledge, with no new hub path | same script, A4 |
| A5 | guard | template ASCII; skill adds no non-ASCII line; `HUB-AGT-811.py --child` still passes | same script, A5 |
| A6 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after ARC-823) | same script, A6 |
| A7 | S1 | template section 3 has an `Observation` row with `exempt: <class>` | same script, A7 |
| A8 | S2 | template Closure: purge only once `exited`; `none` needs a no-`lasting home` reason | same script, A8 |
| A9 | S1 | skill Closure step states the same two conditions | same script, A9 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-821.py
```

Proven FAIL before the change on 2026-11-08 (A1-A4 FAIL; A5 guard PASS). Cycle 2: A7-A9 FAIL on the cycle-1 files; A1 now also compares sections 0-2 and 4-6 byte for byte with the baseline (SEC821-10).

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-AGT-821.py --child` (A6 skipped: the skill is compiled into the registration, which the parent recompiles; decision D-ESC-1). Declare `success_predicate` only if that exits 0 AND `deviations` is empty; otherwise declare `escalation_trigger` (or `max_iterations`) and say why. HTML comments are stripped before any phrase is searched.

## 4. Rollback

Both files are tracked; copies with sha256 under `planning/paradigm-convergence/baseline-w2/`. Rollback is copying them back (or the owner's `git restore` of the two paths) and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The Closure section is filled with `none` by habit | MEDIUM | `none` requires a reason; the auditor reads closures at handoff |
| R2 | The briefing builder starts parsing section 7 | LOW | it parses only the configured sections 0-3 |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |
| r2 | 2026-11-08 | Cycle 2 after HUB-SEC-821 (amendment A-W2-1): Observation row; purge rule aligned with the standard; A1 byte comparison |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-823), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | `tests/test_stale_rules.py` REQUIRED (`templates/work-item-spec.md`, `## 7. Closure`); `standards/spec-lifecycle.md` States |
| S2 | standard (ground-truth document) | `standards/spec-lifecycle.md` Retention (decision D-5); not guarded by a test (W3 backlog) |
