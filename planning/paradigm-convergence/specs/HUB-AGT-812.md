# HUB-AGT-812 - the orchestrator relays gates losslessly, reads back its writes and proposes commit cuts; the auditor binds every verdict to the sha256 it audited

| Field | Value |
|---|---|
| Work item | `HUB-AGT-812` |
| Engagement / wave | `paradigm-convergence` / W1 |
| Single owner | `cs-agent-designer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-11-08` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-ARC-811` (the spawn-contract wording this item mirrors: section 7 step 5, verdict sha256 and stale verdicts) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, chat: "ok escribe el blueprint desde las mejoras a extraer de los demas paradicmas revisados hasta lo extraido de Gentle-AI."
>
> 2026-11-08, gate 1: "ok aprobado, procede con W1"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | The orchestrator never summarizes the owner's choices at a gate and never trusts its own unread writes (blueprint IMP-05, IMP-06) |
| S2 | "lo extraido de Gentle-AI" | A verdict is bound to the exact bytes it audited, and the handoff proposes reviewable commit cuts for the owner (blueprint IMP-07, IMP-11) |

## 1. Scope

**Files written by the owner:** `agents/cs-agentic-system-architect.md`, `agents/cs-agent-security-auditor.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step ARC-812c).
**Out of scope:** every other file, in particular `context/**` (read `context/spawn-contract.md` section 7 for the wording, never edit it), the frontmatter of both agents (tools, model, skills, limits stay byte for byte), every other agent, every skill. If the change needs another file, stop and report it.

## 2. Content

Write every rule in the hub's own words; copy no external text.

1. **Architect - lossless gate relay (IMP-05).** In `### Approval and Irreversibility` (or `## The 5-Phase Protocol`, Phase 3), state that when the orchestrator presents a gate, a consent request or a child's escalation to the owner, the options and the child's words are relayed whole: `never summarized, reordered, merged or omitted`. A summary may follow, labeled as the orchestrator's.
2. **Architect - read-back (IMP-06).** In `## The 5-Phase Protocol` (Phase 4) or `## Subagent Delegation`, one sentence: the orchestrator `reads back` every write it makes to the `ledger` and to a `spec` (and the manifest) and records nothing as done until the read-back matches. The words `reads back`, `ledger` and `spec` appear in that one sentence.
3. **Architect - commit cuts (IMP-11).** Item 9 of `## Output Contract` (`Proposed atomic commits ...`) gains: the cuts follow the `work unit` (one work item, or one reviewable slice of it), each with its files and a conventional-commit message; they are proposals for the owner's per-action order, never executed.
4. **Auditor - audited files (IMP-07, auditor half).** `## Output Contract` gains an item, before the verdict line: an `Audited files` table with the path and `sha256` of every file the verdict rules on, as read during the audit; a verdict without it is `malformed` and rejected on sight. Mirror `context/spawn-contract.md` section 7 step 5 (the parent compares the hashes; a mismatch makes the verdict stale and the artifact is re-audited). The auditor still writes nothing: it computes no hash itself if it has no shell; it copies the hashes the parent attached for the files it read, and says so when it does.
5. **Unchanged:** both frontmatters; every other section's meaning. Both files keep `loop_auditor.py --min-score 90`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | architect: `never summarized, reordered, merged or omitted` in Approval and Irreversibility or The 5-Phase Protocol | `planning/paradigm-convergence/checks/HUB-AGT-812.py` A1 |
| A2 | S1 | architect: one sentence with `reads back`, `ledger` and `spec` in The 5-Phase Protocol or Subagent Delegation | same script, A2 |
| A3 | S2 | architect: Output Contract item 9 names the `work unit` | same script, A3 |
| A4 | S2 | auditor: Output Contract has `Audited files` with `sha256`; a verdict without it is `malformed` | same script, A4 |
| A5 | guard | `loop_auditor.py --min-score 90` on both files | same script, A5 |
| A6 | guard | no new non-ASCII line in either file | same script, A6 |
| A7 | guard | both frontmatters byte for byte unchanged | same script, A7 |
| A8 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after ARC-812c) | same script, A8 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-812.py
```

Proven FAIL before the change on 2026-11-08 (A1-A4 FAIL; A5-A7 guards PASS).

**The child runs `py planning/paradigm-convergence/checks/HUB-AGT-812.py --child`** (A8 skipped: it depends on the registration the parent recompiles, decision D-ESC-1). Exit conditions: declare `success_predicate` only if that command exits 0 AND `deviations` is empty; if a row fails, or anything departs from this spec, declare `escalation_trigger` (or `max_iterations`) and say why. HTML comments are stripped and phrases are searched only in the named sections.

## 4. Rollback

Both files are tracked; baseline copies with sha256 under `planning/paradigm-convergence/baseline/` (`SHA256SUMS`). Rollback is copying them back (or the owner's `git restore` of the two paths) and recompiling the registration. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The designer edits the orchestrator's own definition, which the orchestrator then runs under | MEDIUM | HUB-SEC-812 audits it; nobody audits their own work |
| R2 | The auditor cannot hash without a shell and invents hashes | MEDIUM | content item 4: it copies the parent's attached hashes and says so |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |
