# HUB-TLG-811 - every briefing quotes the owner's original request verbatim; a spec without it is refused

| Field | Value |
|---|---|
| Work item | `HUB-TLG-811` |
| Engagement / wave | `paradigm-convergence` / W1 |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-11-08` |
| Phase authorized | `4` |
| Gated files | `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `skills/subagent-briefing/scripts/spawn_prompt_auditor.py`, `skills/subagent-briefing/scripts/briefing_lib.py` (gate tools, `context/agent-lanes.md` section 3): named by row HUB-TLG-811 of `planning/paradigm-convergence/manifest.md`, approved at the gate on 2026-11-08 |
| Depends on | `HUB-AGT-811` (fixes the section name `## 0. Original request`) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (50 child + 10 parent verification; control plane: gate tools); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, chat: "ok escribe el blueprint desde las mejoras a extraer de los demas paradicmas revisados hasta lo extraido de Gentle-AI."
>
> 2026-11-08, gate 1: "ok aprobado, procede con W1"
>
> 2026-11-08, disposition D-SEC811 (appended for audit cycle 2): "ok procede con las recomendaciones"
>
> 2026-11-08, budget D-BUD-1 (appended for the test fix): "ok procede"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | Every briefing a child receives carries the owner's words byte for byte, so no paraphrase stands between the owner and the worker (blueprint IMP-03) |
| S2 | "lo extraido de Gentle-AI" | A spec that lacks the owner's words cannot be briefed, and a briefing that alters them fails its audit (blueprint IMP-03, theme T2) |

## 1. Scope

**Files written by the owner:** `skills/subagent-briefing/assets/briefing-config.hub.json`, `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `skills/subagent-briefing/scripts/spawn_prompt_auditor.py`, `skills/subagent-briefing/scripts/briefing_lib.py`, `skills/subagent-briefing/SKILL.md`, `tests/test_subagent_briefing.py`, `skills/subagent-briefing/assets/fixtures/original-request-spec.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator.
**Out of scope:** every other file: `templates/**`, `context/**`, `agents/**`, the other briefing assets and fixtures, `skills/subagent-briefing/scripts/handoff_envelope_validator.py`, every ecosystem copy of this skill (W4). If the change needs another file, stop and report it in the envelope instead of writing it. Write only the fixture path listed; if the existing fixture layout makes another name necessary, stop and report.

## 2. Content

Discovery (parent, 2026-11-08): `spawn_brief_builder.py` iterates `config["spec_sections"]` and parses the granted paths from `spec_quotes[0]`, so the first configured section must be Scope; `spawn_prompt_auditor.py` (SB15) reads the same list. A missing configured section raises a refusal.

1. **Config.** `spec_sections` gains `0. Original request`, placed first so the briefing shows the owner's words before the scope.
2. **Builder.** Locate the scope by its heading (`1. Scope`) or by the configured `spec_scope_label`, never by list position. Quote every configured section, including section 0, byte for byte as today. A spec without a configured section is refused with a message naming the missing heading (already the behavior; keep it).
3. **Auditor.** SB15 (strict) already requires every configured spec section quoted verbatim; it must cover section 0 through the config, so an altered owner quote fires SB15. Do not add a new SB id unless SB15 cannot express it; if you add one, document it in SKILL.md's rule table.
4. **SKILL.md.** State in the hub voice that briefings quote the owner's original request (section 0 of the work-item spec) verbatim, that a spec without it is refused, and why (a paraphrase between the owner and the worker loses requirements). The skill stays self-contained: it may name the section heading but adds no path into `templates/`.
5. **Tests** in `tests/test_subagent_briefing.py`, sized by the cardinality rule: one RED test per requested rule (a spec with section 0 is quoted byte for byte; a spec without it is refused; an altered quote fires SB15), one regression test per touched option (granted paths still parse from Scope with section 0 first; `--paths` refusals unchanged), no other cases. Each RED test fails on the baseline scripts; each regression test passes on the baseline scripts and after the change. Use the fixture path of the scope for the spec with section 0. Existing tests stay green and are not weakened.
6. Script contract C1-C8 on every changed Python file; ASCII output.

**Cycle 2 (audit HUB-SEC-811, decision D-SEC811).**

7. **F1 - scope by heading.** The builder takes the granted and excluded paths only from section `1. Scope` (located with the existing section finder by heading, or a config key naming the heading), never from the first section that contains the label. A path named only in section 0 is refused; the scope label inside section 0 changes nothing. One RED test.
8. **F8 - a heading inside section 0 is refused** (exit 2, naming section 0), because a pasted heading silently truncates the owner's words. One RED test.
9. **F7 - delivery channel.** A test with a non-ASCII owner quote (a new fixture is not needed: build it in the test's temp folder) proves byte equality through `--out`. SKILL.md names `--out` (or `--json`) as the channel that keeps the owner's words byte for byte; stdout is ASCII-folded.
10. **F10 - migration.** SKILL.md states that a spec written before section 0 existed is refused until section 0 is added; the phrase `before section 0` appears in the subsection.
11. SKILL.md's subsection keeps saying the scope is found by heading, never by position, and is now true to the code (A10 probes it).
12. **Test fix (parent re-run after ARC-812d).** `tests/test_subagent_briefing.py:691` carries a non-ASCII string literal (C7 warning), and `test_script_contract_linter.TestTheRepositoryItselfIsClean` rejects any finding in `tests/`, so the full suite fails. Write the non-ASCII characters as `\u` escapes so the source file is ASCII while the test still feeds a non-ASCII owner quote to the builder. No other change.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | config lists `0. Original request` | `planning/paradigm-convergence/checks/HUB-TLG-811.py` A1 |
| A2 | S1 | a spec with section 0 builds, its quote appears byte for byte, strict audit PASS | same script, A2 |
| A3 | S2 | a spec without section 0 is refused, naming it | same script, A3 |
| A4 | S2 | an altered owner quote fires SB15 | same script, A4 |
| A5 | guard | briefing suite green with at least 8 new tests over the baseline (3 more than cycle 1: F1, F8, F7) | same script, A5 |
| A6 | guard | script contract `--strict` on the three scripts and the test file: zero errors and zero warnings | same script, A6 |
| A7 | guard | `python -m unittest discover -s tests` green | same script, A7 |
| A8 | guard | `python scripts/validate_repo.py` exit 0 | same script, A8 |
| A9 | S1 | SKILL.md subsection "The owner's original request": verbatim, refused, `--out`, `before section 0`, position; no new `templates/` path | same script, A9 |
| A10 | S2 | a path named only in section 0 is refused; section-1 grants still build | same script, A10 |
| A11 | S1 | a non-ASCII owner quote is byte for byte through `--out` and audits clean | same script, A11 |
| A12 | S2 | a heading inside section 0 is refused | same script, A12 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-TLG-811.py
```

Proven FAIL before the change on 2026-11-08 (A1-A5 FAIL; A6-A8 guards PASS). Cycle 2 rows proven FAIL on the cycle-1 files (A5, A9, A10, A12; A11 is a guard: it already holds).

**The child runs `py planning/paradigm-convergence/checks/HUB-TLG-811.py --child`** (A7 runs the full suite tolerating only `test_real_tree_has_no_drift`; A8 skipped; decision D-ESC-1) and declares `success_predicate` only if that exits 0; otherwise `escalation_trigger` or `max_iterations`, never `success_predicate` with a failing row. The parent re-runs the full command after the recompile.

**Registration drift is expected (manifest DV-4, amendment A-1).** The compiler copies this skill into `.claude/skills/` and `.agents/skills/`; changing it drifts those copies until the parent recompiles (step ARC-812b, after your return). If A7 or A8 fail only on registration drift (the validator's REGISTRATION section, or a test that compares the real tree's registration), report that row FAIL with the reason "registration drift, pending ARC-812b" and do not treat it as your defect; any other failure in A7 or A8 is yours. Never write the generated copies yourself (S4).

## 4. Rollback

Every scope file except the new fixture is tracked; baseline copies with sha256 under `planning/paradigm-convergence/baseline/` (`SHA256SUMS`). Rollback is copying them back (or the owner's `git restore` of those paths) and deleting the new fixture. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | A builder change breaks briefing for every role | HIGH | A2, A5, A7; HUB-SEC-811 |
| R2 | The 292 existing specs can no longer be briefed | LOW | accepted at gate 1 (Q-4): new specs only |
| R3 | A non-ASCII owner quote reaches stdout and breaks cp1252 consoles (C4) | MEDIUM | the builder writes the briefing to `--out`; stdout output stays ASCII-safe (test it if the builder echoes the briefing) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |
| r2 | 2026-11-08 | Before dispatch: registration-drift note for A7/A8 (DV-4) |
| r5 | 2026-11-08 | Item 12 (C7 literal in the F7 test); A6 counts warnings; `--child` A7 runs the suite except the registration-drift test (D-BUD-1) |
| r4 | 2026-11-08 | Audit cycle 2 after HUB-SEC-811: F1, F7, F8, F10; A5 raised, A9 anchored, A10-A12 added; `--child` mode (D-ESC-1, D-SEC811) |
| r3 | 2026-11-08 | After cycle 1: A9 added (content item 4 had no check - the parent's gap); regression tests pass on the baseline, only RED tests fail there (the r1 wording was wrong) |
