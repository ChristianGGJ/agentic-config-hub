# HUB-AGT-832 - the architect's return step and the template agree with contract 1.5.1 on class S

| Field | Value |
|---|---|
| Work item | `HUB-AGT-832` |
| Engagement / wave | `paradigm-convergence` / W3, amendment A-W3-1 |
| Single owner | `cs-agent-designer` |
| Work class | M (an agent file and a template other roles consume: high-risk item 3) |
| Delegation reason | lane ownership (agents and templates are cs-agent-designer's lane) |
| Issued by | `cs-agentic-system-architect`, from amendment A-W3-1 approved at the W3 final gate on `2026-11-08` (`manifest-w3.md` section 7b) |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-ARC-833` (contract 1.5.1, done) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, W3 final gate, option A (amendment A-W3-1: fix SEC831-01..05; SEC831-04 resolved by accepting backward compatibility for specs without a class and giving HUB-ARC-832 its class): "A"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | The architect's own return step does not contradict the class S exception of contract section 7 step 5 (HUB-SEC-831 SEC831-01) |
| S2 | "A" | The template tells a spec author what contract 1.5.1 says: a class S spec carries sections 0 to 3, and an item the orchestrator owns is never class S (SEC831-02, 03) |

## 1. Scope

**Files written by the owner:** `agents/cs-agentic-system-architect.md`, `templates/work-item-spec.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step HUB-ARC-834).
**Out of scope:** every other file; in the architect file only the `**On return - the half that matters.**` paragraph changes; in the template only the `Work class` header row changes; frontmatter byte for byte. If the change needs another file, stop and report it.

## 2. Content

Read first: `context/spawn-contract.md` section 7 step 5 and section 11 (1.5.1). Plain prose; backticks only for identifiers and paths.

1. **Architect, `**On return - the half that matters.**` paragraph.** Where it says to send the artifact to `cs-agent-security-auditor`, add the exception: a class S item is not sent and closes on that re-run (`context/spawn-contract.md` section 11, D-4).
2. **Template, `Work class` row.** Replace "class S needs only sections 0, 1 and 3" with wording that says class S needs sections 0 to 3 and never applies to an item the orchestrator owns.
3. The agent keeps `loop_auditor.py --min-score 90`; no new non-ASCII line.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | the On return paragraph carries `class S` and D-4; nothing else in the architect file changed | `planning/paradigm-convergence/checks/HUB-AGT-832.py` A1 |
| A2 | S2 | the Work class row says `sections 0 to 3` and names the orchestrator; the old wording is gone; nothing else in the template changed | same, A2 |
| A3 | guard | loop_auditor >= 90; frontmatter unchanged; no new non-ASCII line; the earlier checks `HUB-AGT-821/822/823/824/831.py --child` exit 0 | same, A3 |
| A4 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after HUB-ARC-834) | same, A4 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-832.py
```

Proven FAIL before the change (stored at `audits/HUB-AGT-832-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `parent (dispatch)`: the architect's return step is observed at the next class-S journey (not in this wave); the template is exempt: template |

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-AGT-832.py --child` (A4 skipped; decision D-ESC-1). Declare `success_predicate` only if that exits 0 AND `deviations` is empty; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. End the report with the envelope in a fenced json block. Run Python with `-B`.

## 4. Rollback

Both files are copied with sha256 under `planning/paradigm-convergence/baseline-w3b/`. Rollback is copying them back and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The designer edits the orchestrator's own audit exemption | MEDIUM | HUB-SEC-832 |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the amendment's re-audit (HUB-SEC-832), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | agent | `agents/cs-agentic-system-architect.md` On return paragraph (a home outside the template's pointer list, SEC823-04 backlog); not guarded by a test (backlog) |
| S2 | template | `templates/work-item-spec.md` Work class row; the builder enforces the sections it names (`tests/test_subagent_briefing.py`) |
