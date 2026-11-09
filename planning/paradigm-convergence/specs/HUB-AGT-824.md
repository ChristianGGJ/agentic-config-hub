# HUB-AGT-824 - the template's Observation row names its runner; the tooling engineer runs only an observation assigned to it

| Field | Value |
|---|---|
| Work item | `HUB-AGT-824` |
| Engagement / wave | `paradigm-convergence` / W2, amendment A-W2-3 |
| Single owner | `cs-agent-designer` |
| Issued by | `cs-agentic-system-architect`, from amendment A-W2-3 approved at the W2 final gate on `2026-11-08` (`manifest-w2.md` section 7d) |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-ARC-826` (contract 1.4.1, done) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, final gate W2 (second presentation), option B (amendment A-W2-3, SEC823-01): "B"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | Every spec says who runs its observation, so D-OBS-1 can be met by every role and checked on return (HUB-SEC-823 SEC823-01) |
| S2 | "B" | The template and the tooling engineer's row say what contract 1.4.1 step 4 says |

## 1. Scope

**Files written by the owner:** `templates/work-item-spec.md`, `agents/cs-tooling-engineer.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step HUB-ARC-827).
**Out of scope:** every other file; the frontmatter stays byte for byte; in the template only the Observation row of section 3 changes; in the agent file only the `success_predicate` row changes. If the change needs another file, stop and report it.

## 2. Content

Read first: `context/spawn-contract.md` section 7 step 4 (1.4.1) and the stored verdict `planning/paradigm-convergence/audits/HUB-SEC-823-verdict.md` (SEC823-01).

1. **Template, section 3, the Observation row.** Make the row name its runner: `child` (the writing child runs it on real input and lists it in `checks_run`) or `parent (dispatch)` (an agent or a workflow, observed by a dispatch after the return), next to the command, input and output path; or `exempt: <class>` as today. Use those two literal tokens.
2. **`agents/cs-tooling-engineer.md`, `success_predicate` row.** Replace "when the spec names an observation, the child runs it on the real input itself" with wording that applies only when the spec assigns the observation to the child; keep `checks_run` and D-OBS-1 in the row. Use the phrase `assigns the observation to the child`.
3. Plain prose, backticks only for identifiers and literal tokens (SEC822-06). No new non-ASCII line. The agent keeps `loop_auditor.py --min-score 90`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | the template's Observation row carries `child` and `parent (dispatch)` and the word runner; it is the only changed line of the template | `planning/paradigm-convergence/checks/HUB-AGT-824.py` A1 |
| A2 | S2 | the tooling engineer row says `assigns the observation to the child`, keeps `checks_run` and D-OBS-1, and drops the old wording; it is the only changed line of the file | same, A2 |
| A3 | guard | loop_auditor >= 90; frontmatter unchanged; no new non-ASCII line | same, A3 |
| A4 | guard | the earlier checks `HUB-AGT-821.py --child`, `HUB-AGT-822.py --child`, `HUB-AGT-823.py --child` still exit 0 | same, A4 |
| A5 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after HUB-ARC-827) | same, A5 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-824.py
```

Proven FAIL before the change (stored at `audits/HUB-AGT-824-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `parent (dispatch)`: the tooling engineer's row is observed in its next dispatch, after this wave; until then recorded as not yet observed. The template is exempt: template |

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-AGT-824.py --child` (A5 skipped: the agent is compiled into the registration, which the parent recompiles; decision D-ESC-1). Declare `success_predicate` only if that exits 0 AND `deviations` is empty; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. Run Python with `-B`.

## 4. Rollback

Both files are copied with sha256 under `planning/paradigm-convergence/baseline-w2c/`. Rollback is copying them back and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | Specs written before this change carry no runner | LOW | the contract's default (section 7 step 4) covers them |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-824), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | template | `templates/work-item-spec.md` section 3 Observation row (runner `child` or `parent (dispatch)`); not guarded by a test (W3, SEC823-02) |
| S2 | agent | `agents/cs-tooling-engineer.md` `success_predicate` row (`assigns the observation to the child`); the label D-OBS-1 is guarded by `tests/test_stale_rules.py` REQUIRED |
