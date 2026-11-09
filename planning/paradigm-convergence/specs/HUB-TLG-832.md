# HUB-TLG-832 - a class S spec must carry a real acceptance command

| Field | Value |
|---|---|
| Work item | `HUB-TLG-832` |
| Engagement / wave | `paradigm-convergence` / W3, amendment A-W3-1 |
| Single owner | `cs-tooling-engineer` |
| Work class | M (a gate tool other roles are judged by: high-risk item 3) |
| Delegation reason | lane ownership (Python tooling and tests are cs-tooling-engineer's lane) |
| Issued by | `cs-agentic-system-architect`, from amendment A-W3-1 approved at the W3 final gate on `2026-11-08` (`manifest-w3.md` section 7b) |
| Phase authorized | `4` |
| Gated files | `skills/subagent-briefing/scripts/spawn_brief_builder.py` (gate tool, `context/agent-lanes.md` section 3): row HUB-TLG-832 of `planning/paradigm-convergence/manifest-w3.md` section 7b ("builder: class S needs a fenced block ..."), approved at the W3 final gate on 2026-11-08 |
| Depends on | `HUB-ARC-833` (contract 1.5.1) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (50 child + 10 parent verification; control plane: gate tools); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, W3 final gate, option A (amendment A-W3-1: fix SEC831-01..05; SEC831-04 resolved by accepting backward compatibility for specs without a class and giving HUB-ARC-832 its class): "A"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | A class S item, which closes without an auditor, always gives its second party a real command to re-run (HUB-SEC-831 SEC831-05) |
| S2 | "A" | The refusal is tested on the forms that slipped through: the bare label, an empty block and a placeholder |

## 1. Scope

**Files written by the owner:** `skills/subagent-briefing/scripts/spawn_brief_builder.py`, `tests/test_subagent_briefing.py`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step HUB-ARC-834).
**Out of scope:** every other file, including the other LOW findings of HUB-SEC-831 (backlog). If the change needs another file, stop and report it.

## 2. Content

Read first: `planning/paradigm-convergence/audits/HUB-SEC-831-verdict.md` (SEC831-05) and `context/spawn-contract.md` section 11 (1.5.1).

1. **Builder.** For class S, the spec's section 3 must hold, after the `Acceptance command` label, a fenced code block whose first non-blank line is a command: not empty and not a placeholder (a line containing `<` and `>` around text, as the template's `<one command, ...>`). Otherwise refuse (exit 2) naming the acceptance command. Classes M, L and IRREVERSIBLE are unchanged.
2. **Tests.** One RED test each: label without a block; an empty block; a placeholder block - all refused for class S; a real command builds. Fix the existing S fixture in `WorkClassTests` (it inserted only the label) so it carries a real command; that is not a weakening, it is the fixture the rule now requires - say so in the report.
3. Script contract C1-C8; no existing test removed.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | class S: label only, empty block and placeholder block refused; a real command builds; an L spec unchanged | `planning/paradigm-convergence/checks/HUB-TLG-832.py` A1 |
| A2 | S2 | at least 3 new tests; no test removed; linter `--strict` zero findings on both files | same, A2 |
| A3 | guard | `python -m unittest discover -s tests` green (in `--child`, registration drift tolerated) | same, A3 |
| A4 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after HUB-ARC-834) | same, A4 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-TLG-832.py
```

Proven FAIL before the change (stored at `audits/HUB-TLG-832-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `child`: the builder on the real spec `planning/paradigm-convergence/specs/HUB-AGT-832.md` printing to stdout, `py -I skills/subagent-briefing/scripts/spawn_brief_builder.py --parent cs-agentic-system-architect --role cs-agent-designer --work-item HUB-AGT-832 --spec planning/paradigm-convergence/specs/HUB-AGT-832.md --phase 4 --paths agents/cs-agentic-system-architect.md --task observe` exits 0; the parent re-runs it and stores it at `audits/HUB-TLG-832-observation.txt` |

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-TLG-832.py --child` (A4 skipped; A3 tolerates only the registration-drift test; decision D-ESC-1). Declare `success_predicate` only if that exits 0, `deviations` is empty and `checks_run` lists the observation command; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. End the report with the envelope in a fenced json block. Run Python with `-B`.

## 4. Rollback

Both files are copied with sha256 under `planning/paradigm-convergence/baseline-w3b/`. Rollback is copying them back and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | A real-looking but wrong command still passes; the builder checks presence, not correctness | LOW | the second party runs it; the owner reads it at the inline gate |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the amendment's re-audit (HUB-SEC-832), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | `tests/test_subagent_briefing.py` WorkClassTests (label only, empty block, placeholder refused; a real command builds) |
| S2 | test | same three RED tests |
