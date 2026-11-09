# HUB-TLG-824 - the builder refuses a section 0 without owner words and every unquoted S# claim; REQUIRED clauses cannot hide in the Change Log

| Field | Value |
|---|---|
| Work item | `HUB-TLG-824` |
| Engagement / wave | `paradigm-convergence` / W2, amendment A-W2-2 |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from amendment A-W2-2 approved at the gate on `2026-11-08` (`manifest-w2.md` section 7c) |
| Phase authorized | `4` |
| Gated files | `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `skills/subagent-briefing/scripts/briefing_lib.py` (gate tools, `context/agent-lanes.md` section 3): the builder of row HUB-TLG-824 of `planning/paradigm-convergence/manifest-w2.md` section 7c, approved at the gate on 2026-11-08; the row said "builder" without the file names (DV-W2-4, disclosed) |
| Depends on | `HUB-ARC-824`, `HUB-AGT-823` (the clauses the guard now protects) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (50 child + 10 parent verification; control plane: gate tools); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, amendment A-W2-2 gate (defaults D-OBS-1, D-HASH-1, D-CLOSE-1; Q-W2-2-1 no; Q-W2-2-2 cap 16): "Ok aprovao con las recomendaciones"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | A briefing cannot carry an empty or paraphrased owner request: the builder refuses a section 0 with no owner quote and any S# claim that is not a straight-quoted fragment of one (HUB-SEC-822 SEC822-01) |
| S2 | "Ok aprovao con las recomendaciones" | The lasting guard cannot be satisfied by a Change Log row, and it protects the A-W2-2 decisions (HUB-SEC-822 SEC822-03) |

## 1. Scope

**Files written by the owner:** `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `skills/subagent-briefing/scripts/briefing_lib.py`, `tests/test_subagent_briefing.py`, `tests/test_stale_rules.py`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step HUB-ARC-825).
**Out of scope:** every other file, including `owner_words_check.py`, `spawn_prompt_auditor.py` and the skill's `SKILL.md`; the LOW findings SEC822-09 and SEC822-10 (W3 backlog, owner's decision Q-W2-2-1). If the change needs another file, stop and report it.

## 2. Content

Read first: the stored verdict `planning/paradigm-convergence/audits/HUB-SEC-822-verdict.md` (SEC822-01, SEC822-03) and `context/spawn-contract.md` section 7 step 4 (D-OBS-1).

1. **No owner words, no briefing (SEC822-01 a).** When the spec has a section 0, the builder refuses (exit 2, message naming the section) if it holds no owner quote. A quote whose words are only a placeholder (`<...>`, with or without backticks) does not count as an owner quote.
2. **Every S# claim is checked (SEC822-01 b).** An S# row whose second cell is a placeholder (`<...>`, with or without backticks) is skipped as today. Any other second cell is a quote claim: it must be text in straight double quotes and a substring of an owner quote of section 0; otherwise refuse (exit 2) naming the S#. A cell without quotes and a cell in typographic quotes are both refused. Keep the parsing in `briefing_lib.py` (shared with `owner_words_check.py`; do not edit that tool) and keep its docstrings accurate.
3. **REQUIRED cannot hide in the Change Log (SEC822-03).** In `tests/test_stale_rules.py`, match REQUIRED literals against the same lines FORBIDDEN checks (comments stripped, Change Log table rows exempt), so a clause that survives only in a Change Log table row is reported missing.
4. **Guard the A-W2-2 decisions.** Add REQUIRED rows: `context/spawn-contract.md` -> `D-OBS-1` and `D-HASH-1`; `standards/spec-lifecycle.md` -> `D-CLOSE-1`; `agents/cs-agent-security-auditor.md` -> `D-HASH-1` and `D-CLOSE-1`; `agents/cs-tooling-engineer.md` -> `D-OBS-1`. Add a FORBIDDEN row: `Filled when the item closes` in `templates/work-item-spec.md` (replaced by the D-CLOSE-1 wording). Keep `_mirror()` copying every file the tables reference.
5. **Tests.** One RED test per rule: a section 0 with no quote is refused; a placeholder-only quote is refused; a bare S# cell and a typographic-quoted S# cell are refused; a REQUIRED clause kept only in a Change Log table row is reported. No existing test is removed or weakened. `scan(<repo root>) == []` still holds. Script contract C1-C8; non-ASCII test data with `chr()`.
6. **Observation (D-OBS-1).** Run the spec's observation below yourself and list both commands in `checks_run`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | a section 0 with no owner quote, or only a placeholder quote, is refused naming section 0 | `planning/paradigm-convergence/checks/HUB-TLG-824.py` A1 |
| A2 | S1 | a bare and a typographic-quoted S# cell are refused naming the S#; a placeholder cell is not | same, A2 |
| A3 | guard | a valid spec still builds and passes `spawn_prompt_auditor.py --strict` | same, A3 |
| A4 | S2 | a REQUIRED clause kept only in a Change Log table row is reported | same, A4 |
| A5 | S2 | REQUIRED carries the six A-W2-2 rows; FORBIDDEN the old template sentence; the real tree scans clean | same, A5 |
| A6 | guard | linter `--strict` zero findings on the four files; both modules green; no test removed; at least 2 new briefing tests and 1 new stale test | same, A6 |
| A7 | S1 | observation: the builder briefs the real spec `HUB-AGT-823.md` | same, A7 |
| A8 | guard | `python -m unittest discover -s tests` green (in `--child`, registration drift tolerated) | same, A8 |
| A9 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after HUB-ARC-825) | same, A9 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-TLG-824.py
```

Proven FAIL before the change (stored at `audits/HUB-TLG-824-red.txt`).

**Observation (D-3, D-OBS-1):** the child runs both and lists them in `checks_run`; the parent re-runs them and stores the output at `audits/HUB-TLG-824-observation.txt`: (1) the builder on a real spec, printing to stdout: `py -I skills/subagent-briefing/scripts/spawn_brief_builder.py --parent cs-agentic-system-architect --role cs-agent-designer --work-item HUB-AGT-823 --spec planning/paradigm-convergence/specs/HUB-AGT-823.md --phase 4 --paths agents/cs-agent-security-auditor.md --task observe` exits 0; (2) the guard on the real tree: `py -B -m unittest tests.test_stale_rules` exits 0.

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-TLG-824.py --child` (A9 skipped and A8 tolerates only the registration-drift test: the skill's scripts are compiled into the registration, which the parent recompiles; decision D-ESC-1). Declare `success_predicate` only if that exits 0, `deviations` is empty and `checks_run` lists both observation commands; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. Run Python with `-B`.

## 4. Rollback

The four files are copied with sha256 under `planning/paradigm-convergence/baseline-w2b/`. Rollback is copying them back and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | Stricter S# parsing refuses specs of other engagements that wrote S# cells without quotes | MEDIUM | only new briefings are affected; the refusal names the S#; reported in the handoff |
| R2 | The shared parser change alters `owner_words_check.py` behavior | MEDIUM | its tests stay green (A6, A8); HUB-SEC-823 |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |
| r2 | 2026-11-08 | Before dispatch: the builder refused r1 because the gate tools were not named on the Gated files row; row filled and budget set to the control-plane default (DV-W2-4) |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-823), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | `tests/test_subagent_briefing.py` `test_a_section_zero_without_an_owner_quote_is_refused`, `test_a_placeholder_only_owner_quote_is_refused`, `test_a_bare_or_typographic_s_cell_is_refused_and_a_placeholder_is_not` |
| S2 | test | `tests/test_stale_rules.py` `test_required_clause_only_in_change_log_row_is_reported` and the six A-W2-2 REQUIRED rows |
