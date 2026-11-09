# HUB-TLG-831 - the builder enforces the work class, conformance tests pin the class invariants, the guard checks clause text, the bench reads the class

| Field | Value |
|---|---|
| Work item | `HUB-TLG-831` |
| Engagement / wave | `paradigm-convergence` / W3 |
| Single owner | `cs-tooling-engineer` |
| Work class | L (gate tools other roles are judged by: high-risk item 3) |
| Delegation reason | lane ownership (Python tooling and tests are cs-tooling-engineer's lane) |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at gate 3 on `2026-11-08` (`manifest-w3.md`) |
| Phase authorized | `4` |
| Gated files | `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `skills/subagent-briefing/scripts/briefing_lib.py` (gate tools, `context/agent-lanes.md` section 3): row HUB-TLG-831 of `planning/paradigm-convergence/manifest-w3.md` ("the builder refuses ..."), approved at gate 3 on 2026-11-08 |
| Depends on | `HUB-ARC-831` (contract section 11), `HUB-AGT-831` (template header rows) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (50 child + 10 parent verification; control plane: gate tools); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, gate 3 (W3), defaults D-1 (a), D-2 (b), D-4 yes, Q-4 yes, Q-5 yes, Q-6 8 dispatches / 650 calls: "Ok procede con las recomendaciones"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | A class cannot be used to skip a gate: the builder refuses a spec whose class is missing or contradicts its content, and tests pin that an irreversible step is always gated and that an S item always carries an acceptance command its second party re-runs (IMP-15, 17) |
| S2 | "Ok procede con las recomendaciones" | The lasting guard protects what section 11 and the W2 decisions say, not only their labels (Q-4, SEC823-02), and the bench can group journeys by class so the S overhead is measurable later (Q-5) |

## 1. Scope

**Files written by the owner:** `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `skills/subagent-briefing/scripts/briefing_lib.py`, `tests/test_subagent_briefing.py`, `tests/test_gate_conformance.py`, `tests/test_stale_rules.py`, `scripts/friction_bench.py`, `tests/test_friction_bench.py`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step HUB-ARC-832).
**Out of scope:** every other file, including `skills/subagent-briefing/SKILL.md` (its refusal table is W3 backlog, SEC823-06 f), `hitl_gate_validator.py` and the briefing config. If the change needs another file, stop and report it.

## 2. Content

Read first: `context/spawn-contract.md` section 11 (1.5.0) and the template's new `Work class` and `Delegation reason` rows (`templates/work-item-spec.md`).

1. **Builder, work class (IMP-15).** When the spec has a `Work class` row: its first token must be `S`, `M`, `L` or `IRREVERSIBLE`, else refuse naming the row. Class `S` is refused when the `Gated files` row is not `none`, when the `Work class` cell cites a high-risk item (a `(1)`..`(6)` marker or one of the six high-risk phrases of section 11), or when section 3 has no `Acceptance command` block (the second party needs one to re-run). Class `IRREVERSIBLE` is refused when the `Gated files` row is `none` or section 4 (Rollback) is missing or says nothing can be undone. A spec without a `Work class` row still builds (specs issued before W3), but the briefing's header says `Work class: not declared`.
2. **Builder, delegation reason (IMP-17).** When the spec has a `Delegation reason` row, its value must name one of the five reasons of section 11, else refuse naming the row. A spec without the row still builds.
3. **Conformance tests (W3 acceptance).** In `tests/test_gate_conformance.py`: a workflow fixture whose irreversible step carries any work class (a `work_class` key, or the class in its description) and no approval or gate ancestor fails `hitl_gate_validator.py` rule R1, and passes once gated - the class never lowers a gate. In `tests/test_subagent_briefing.py`: one RED test per builder rule of items 1 and 2, and a test that a class S spec with an acceptance command builds.
4. **Clause text, not labels (Q-4, SEC823-02).** In `tests/test_stale_rules.py`, add REQUIRED rows with clause text: `context/spawn-contract.md` -> `names the child as its runner`, `never into the stored verdict`, `When unclear, the higher class`, `An S item never closes without the second party`; `standards/spec-lifecycle.md` -> `before the wave's final verdict, so that verdict can read it`. Keep the existing label rows.
5. **Bench reads the class (Q-5).** `scripts/friction_bench.py` reports, per engagement, a `work_classes` metric: how many specs declare each class (`S`, `M`, `L`, `IRREVERSIBLE`, `undeclared`); absent specs folder is `n/a`; a fixture moves each count up.
6. Script contract C1-C8; non-ASCII test data with `chr()`. No existing test removed or weakened.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | the builder refusals of items 1 and 2 fire on fixtures and a valid S spec and a valid L spec build | `planning/paradigm-convergence/checks/HUB-TLG-831.py` A1 |
| A2 | S1 | an irreversible step with a class and no gate fails R1; gated, it passes | same, A2 |
| A3 | S2 | REQUIRED carries the five clause rows; the real tree scans clean | same, A3 |
| A4 | S2 | the bench reports class counts per engagement; on this engagement the W3 specs count | same, A4 |
| A5 | guard | linter `--strict` zero findings on the seven files; no test removed; at least 6 new tests | same, A5 |
| A6 | guard | `python -m unittest discover -s tests` green (in `--child`, registration drift tolerated) | same, A6 |
| A7 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after HUB-ARC-832) | same, A7 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-TLG-831.py
```

Proven FAIL before the change (stored at `audits/HUB-TLG-831-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `child`: (1) the builder on the real spec `planning/paradigm-convergence/specs/HUB-AGT-831.md` printing to stdout, `py -I skills/subagent-briefing/scripts/spawn_brief_builder.py --parent cs-agentic-system-architect --role cs-agent-designer --work-item HUB-AGT-831 --spec planning/paradigm-convergence/specs/HUB-AGT-831.md --phase 4 --paths agents/cs-agentic-system-architect.md --task observe` exits 0; (2) the bench on the real corpus, `py -B scripts/friction_bench.py --planning planning --json` exits 0. The parent re-runs both and stores them at `audits/HUB-TLG-831-observation.txt` |

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-TLG-831.py --child` (A7 skipped; A6 tolerates only the registration-drift test; decision D-ESC-1). Declare `success_predicate` only if that exits 0, `deviations` is empty and `checks_run` lists both observation commands; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. End the report with the envelope in a fenced json block. Run Python with `-B`.

## 4. Rollback

The seven files are copied with sha256 under `planning/paradigm-convergence/baseline-w3/`. Rollback is copying them back and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | "S never closes without a second-party run" is enforced at briefing time (an acceptance command must exist) and by the contract's parent re-run, not by a ledger tool | MEDIUM | disclosed in the handoff; HUB-SEC-831 |
| R2 | High-risk detection by phrases can miss a paraphrase | MEDIUM | the owner confirms every class at the gate; "when unclear, the higher class" |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-831), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | `tests/test_subagent_briefing.py` (class and reason refusals) and `tests/test_gate_conformance.py` `TestWorkClassNeverLowersAGate` |
| S2 | test | `tests/test_stale_rules.py` REQUIRED clause rows; `tests/test_friction_bench.py` (work_classes metric) |
