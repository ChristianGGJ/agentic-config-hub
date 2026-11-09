# HUB-AGT-822 - the audited-files table states what it proves; gate relays and read-backs leave evidence

| Field | Value |
|---|---|
| Work item | `HUB-AGT-822` |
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
> 2026-11-08, amendment A-W2-1: "ok aprobado, procede con la enmienda"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | What a verdict's hash table proves is stated honestly, and the owner can check that a gate relayed the child's words whole (HUB-SEC-812 N2, N3) |
| S2 | "ok aprobado, procede con W2" | The orchestrator's read-back rule is checkable and covers the records that matter most (HUB-SEC-812 N4) |

## 1. Scope

**Files written by the owner:** `agents/cs-agentic-system-architect.md`, `agents/cs-agent-security-auditor.md`, `agents/cs-tooling-engineer.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step ARC-823).
**Out of scope:** every other file; both frontmatters stay byte for byte; the W1 clauses (lossless relay, read-back, commit cuts by work unit, the audited-files item) stay and are extended, not replaced. If the change needs another file, stop and report it.

## 2. Content

Write in the hub's own words; copy no external text. The stored verdicts `planning/paradigm-convergence/audits/HUB-SEC-812-verdict.md` (N2, N3, N4) explain each finding.

1. **Auditor, Output Contract item 3 (N2).** Add: the table binds `staleness`, `not coverage` - it proves the files did not change after the parent attached their hashes, not that the auditor read every line; any file the verdict rules on without an attached hash is listed with `NOT PROVIDED` in place of a hash, and the parent fills it from its before-snapshot.
2. **Architect, `### Approval and Irreversibility` (N3).** Extend the lossless-relay bullet: when the orchestrator relays a child's report or a `verdict` at a gate, it `cites` the `stored` `verbatim` file (`planning/<engagement>/audits/<item>-report.md` or `-verdict.md`) so the owner can compare the relay with the original. One sentence carrying those words.
3. **Architect, read-back (N4).** Extend the Phase 4 read-back sentence (or add one in `## Subagent Delegation`): the orchestrator `reads back` every write to the ledger, a spec, the manifest and every stored `verdict` file; this rule `overrides` the `harness` default of not re-reading an edited file; a read-back matches when the text read equals the `intended text`. The three ideas may be in two sentences, but each phrase must appear.
4. **`agents/cs-tooling-engineer.md` (HUB-SEC-821 SEC821-12, amendment A-W2-1).** Its exit-condition table restates `success_predicate` without the observation that `context/spawn-contract.md` section 6 now requires. Align that row: it adds that a delivered script or tool is also observed running on real input (`observation`, `real input`), as the contract says. Nothing else in that file changes.
5. All three files keep `loop_auditor.py --min-score 90`, their frontmatter byte for byte, and gain no non-ASCII line.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | auditor item 3: staleness, not coverage; NOT PROVIDED | `planning/paradigm-convergence/checks/HUB-AGT-822.py` A1 |
| A2 | S1 | architect: a relay cites the stored verbatim file of a report or verdict | same script, A2 |
| A3 | S2 | architect: read-back covers verdict files, overrides the harness default, defines a match | same script, A3 |
| A4 | guard | `loop_auditor.py --min-score 90` on both | same script, A4 |
| A5 | guard | no new non-ASCII line | same script, A5 |
| A6 | guard | frontmatters unchanged; W1 clauses still present | same script, A6 |
| A7 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after ARC-823) | same script, A7 |
| A8 | S2 | `cs-tooling-engineer.md`: its `success_predicate` row names the observation on real input; frontmatter unchanged; loop_auditor >= 90 | same script, A8 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-822.py
```

Proven FAIL before the change on 2026-11-08 (A1-A3 FAIL; A4-A6 guards PASS).

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-AGT-822.py --child` (A7 skipped: the agents are compiled into the registration, which the parent recompiles; decision D-ESC-1). Declare `success_predicate` only if that exits 0 AND `deviations` is empty; otherwise declare `escalation_trigger` (or `max_iterations`) and say why. HTML comments are stripped and phrases are searched only in the named sections.

## 4. Rollback

Both files are tracked; copies with sha256 under `planning/paradigm-convergence/baseline-w2/`. Rollback is copying them back and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The designer edits the orchestrator's own definition | MEDIUM | HUB-SEC-822; nobody audits their own work |
| R2 | The read-back rule makes every write cost one more call | LOW | the friction bench measures it in the next engagement |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |
| r2 | 2026-11-08 | Before dispatch: scope adds `agents/cs-tooling-engineer.md` (amendment A-W2-1, SEC821-12); A8 |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-823), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | `tests/test_stale_rules.py` REQUIRED (`never summarized, reordered, merged or omitted`; `A verdict without this table is malformed`); the relay-cites-the-stored-file sentence itself is not guarded (W3 backlog, SEC822-06) |
| S2 | none | the read-back rule lives in `agents/cs-agentic-system-architect.md` Phase 4, a file outside the four pointer classes, and no test guards it; recorded here as an open gap for W3, not as a home |
