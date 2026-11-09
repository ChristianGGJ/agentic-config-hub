# HUB-AGT-823 - the auditor names where unhashed files go and reads closures; the tooling engineer runs its observation; the template fills closures at done

| Field | Value |
|---|---|
| Work item | `HUB-AGT-823` |
| Engagement / wave | `paradigm-convergence` / W2, amendment A-W2-2 |
| Single owner | `cs-agent-designer` |
| Issued by | `cs-agentic-system-architect`, from amendment A-W2-2 approved at the gate on `2026-11-08` (`manifest-w2.md` section 7c; scope widened by DV-W2-3, owner: "A") |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-ARC-824` (contract 1.4.0 and standard 1.1.0, done) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, amendment A-W2-2 gate (defaults D-OBS-1, D-HASH-1, D-CLOSE-1; Q-W2-2-1 no; Q-W2-2-2 cap 16): "Ok aprovao con las recomendaciones"
>
> 2026-11-08, deviation DV-W2-3, option A (add `templates/work-item-spec.md` to the scope of HUB-AGT-823): "A"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | The agent files say what contract 1.4.0 says: unhashed audited files are filled by the parent in its evidence file, never in the verdict (SEC822-02, D-HASH-1); a writing tooling child runs its spec's observation and lists it in `checks_run` (SEC822-08, D-OBS-1) |
| S2 | "Ok aprovao con las recomendaciones" | The auditor reads every spec's section 7 in a wave's final verdict, so the closure read is reachable (SEC822-04, D-CLOSE-1) |
| S3 | "A" | The template's section 7 says it is filled at `done`, before the wave's final verdict, as standard 1.1.0 says (DV-W2-3) |

## 1. Scope

**Files written by the owner:** `agents/cs-agent-security-auditor.md`, `agents/cs-tooling-engineer.md`, `templates/work-item-spec.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step HUB-ARC-825).
**Out of scope:** every other file; both frontmatters stay byte for byte; template sections 0 to 6 stay byte for byte; every clause added in W1 and W2 stays (staleness, not coverage; `NOT PROVIDED`; the observation on real input; purge only at `exited`; a `none` row needs a reason why no lasting home is needed). If the change needs another file, stop and report it.

## 2. Content

Write in the hub's own words. Read first: `context/spawn-contract.md` section 7 steps 4 and 5 (1.4.0), `standards/spec-lifecycle.md` States (1.1.0), and the stored verdict `planning/paradigm-convergence/audits/HUB-SEC-822-verdict.md` (SEC822-02, 04, 08, and SEC822-06 on style).

1. **Auditor, Output Contract item 3 (SEC822-02, D-HASH-1).** Replace the end of the `NOT PROVIDED` sentence ("and the parent fills it from its before-snapshot") with one that names the place: the parent fills it from its before-snapshot in `audits/<item>-evidence.md`, never in the stored verdict, which stays verbatim (D-HASH-1).
2. **Auditor, closures (SEC822-04, D-CLOSE-1).** In `## Output Contract` (a new numbered item, or a sentence in item 1 or 2): in a wave's final verdict the auditor reads section 7 of every spec of the wave and rules on each row - the pointer exists, or a `none` row gives a reason why no lasting home is needed - and a missing or unsupported row is a finding (D-CLOSE-1).
3. **Tooling engineer, `success_predicate` row (SEC822-08, D-OBS-1).** Extend the row: when the spec names an observation, the child runs it on the real input itself and lists it in `checks_run`; without that entry it does not declare `success_predicate` (D-OBS-1).
4. **Template, `## 7. Closure`, first sentence (DV-W2-3).** Replace "Filled when the item closes, not at issue." with a sentence saying it is filled at `done` (acceptance passed on the parent's re-run), before the wave's final verdict, which reads it; not at issue. Nothing else in the template changes.
5. **Style (SEC822-06).** Plain prose: no backticks around ordinary words. Backticks only for identifiers, file paths and literal tokens (`checks_run`, `NOT PROVIDED`, `done`, `audits/<item>-evidence.md`).
6. All files keep `loop_auditor.py --min-score 90` (agents), their frontmatter byte for byte, and gain no non-ASCII line.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | auditor Output Contract: `NOT PROVIDED` filled in `audits/<item>-evidence.md`, never in the verdict, D-HASH-1 | `planning/paradigm-convergence/checks/HUB-AGT-823.py` A1 |
| A2 | S2 | auditor Output Contract: one sentence with section 7, final verdict and D-CLOSE-1 | same, A2 |
| A3 | S1 | tooling engineer `success_predicate` row: `checks_run` and D-OBS-1 | same, A3 |
| A4 | S3 | template section 7: the old sentence gone; `done` and final verdict present; sections 0-6 byte for byte | same, A4 |
| A5 | guard | loop_auditor >= 90 on both agents; frontmatters unchanged; no new non-ASCII line; W1 and W2 clauses kept | same, A5 |
| A6 | guard | every new backtick span in the changed lines is an identifier, a path or an uppercase token (SEC822-06) | same, A6 |
| A7 | guard | the earlier checks `HUB-AGT-821.py --child` and `HUB-AGT-822.py --child` still exit 0 | same, A7 |
| A8 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after HUB-ARC-825) | same, A8 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-823.py
```

Proven FAIL before the change (stored at `audits/HUB-AGT-823-red.txt`).

**Observation (D-3):** run by the parent, because the observation of an agent is a dispatch and a child cannot spawn: the tooling engineer's row in the HUB-TLG-824 dispatch (its `checks_run` lists the spec's observation; `audits/HUB-TLG-824-report.md`), and the auditor's rules in HUB-SEC-823 (it reads the W2 closures; `audits/HUB-SEC-823-verdict.md`). The template is exempt: template.

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-AGT-823.py --child` (A8 skipped: the agents are compiled into the registration, which the parent recompiles; decision D-ESC-1). Declare `success_predicate` only if that exits 0 AND `deviations` is empty; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. Run Python with `-B`.

## 4. Rollback

The three files are copied with sha256 under `planning/paradigm-convergence/baseline-w2b/`. Rollback is copying them back and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | A closure read turns into another word check | MEDIUM | HUB-SEC-823 rules on the closures themselves, not on the words |
| R2 | The observation duty is still prose for a child | MEDIUM | the parent checks `checks_run` on return (contract 1.4.0 step 4) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-823), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | `tests/test_stale_rules.py` REQUIRED (`agents/cs-agent-security-auditor.md` D-HASH-1; `agents/cs-tooling-engineer.md` D-OBS-1); the rules live in the two agent files |
| S2 | test | `tests/test_stale_rules.py` REQUIRED (`agents/cs-agent-security-auditor.md` D-CLOSE-1); the auditor's closure read in its Output Contract |
| S3 | test | `tests/test_stale_rules.py` FORBIDDEN (`Filled when the item closes` in `templates/work-item-spec.md`) and REQUIRED (`## 7. Closure`) |
