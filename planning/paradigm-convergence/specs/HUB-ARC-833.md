# HUB-ARC-833 - spawn contract 1.5.1 and AGENTS.md: class S closes without the auditor, the orchestrator's items are never S, an S spec carries sections 0 to 3

| Field | Value |
|---|---|
| Work item | `HUB-ARC-833` |
| Engagement / wave | `paradigm-convergence` / W3, amendment A-W3-1 |
| Single owner | `cs-agentic-system-architect` |
| Work class | L (contracts others consume: high-risk item 3) |
| Delegation reason | none: the orchestrator's own lane, no child is briefed |
| Issued by | `cs-agentic-system-architect`, from amendment A-W3-1 approved at the W3 final gate on `2026-11-08` (`manifest-w3.md` section 7b) |
| Phase authorized | `4` (the orchestrator's own lane; no child is briefed from this spec) |
| Gated files | `context/spawn-contract.md`, `AGENTS.md`, named by row HUB-ARC-833 of `manifest-w3.md` section 7b |
| Depends on | `none` |
| Ledger state at issue | `assigned` |
| Budget | orchestrator calls only, metered in the engagement budget |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, W3 final gate, option A (amendment A-W3-1: fix SEC831-01..05; SEC831-04 resolved by accepting backward compatibility for specs without a class and giving HUB-ARC-832 its class): "A"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | The ground truth says one thing about class S: it closes on the second party's re-run without an auditor dispatch, everywhere the auditor step is stated (SEC831-01); an orchestrator-owned item is never S (SEC831-03) |
| S2 | "A" | The S path is usable as written: an S spec carries sections 0 to 3 and its short briefing is the builder's output (SEC831-02); the record matches the approved decisions (SEC831-04, 05) |

## 1. Scope

**Files written by the owner:** `context/spawn-contract.md` (gated), `AGENTS.md` (gated), `planning/paradigm-convergence/specs/HUB-ARC-832.md` (Work class row), `planning/paradigm-convergence/manifest-w3.md` (success_predicate wording).
**Written by someone else:** none.
**Out of scope:** every other file; sections 1-11 keep their numbers.

## 2. Content

1. **Contract section 7 step 5:** one sentence: a class S item is the exception, not sent to the auditor, closing on the parent's re-run of step 4 (section 11, D-4).
2. **Contract section 11:** the S row's artifacts read "a spec with sections 0 to 3; its short briefing is the one the builder generates from it"; the "For every class" paragraph adds that an item the orchestrator owns is never class S, having no child to be its second party.
3. **Version** 1.5.1 in the frontmatter and the Change Log.
4. **`AGENTS.md`:** the delegation bullet adds the same class S exception.
5. **HUB-ARC-832 spec:** a `Work class` row (S is excluded: the orchestrator owns it; class M, high-risk item 3, the registration other roles load) with a revision row.
6. **`manifest-w3.md` success_predicate:** the conformance bullet says what the tests prove: an irreversible step is always gated whatever its class, and the builder refuses a class S spec without a real acceptance command; that the parent re-runs it before closure is the contract's rule, not a tool's.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | step 5 carries the class S exception with D-4; `AGENTS.md` too | `checks/HUB-ARC-833.py` A1 |
| A2 | S1 | section 11 says an orchestrator-owned item is never class S | same, A2 |
| A3 | S2 | section 11's S row says sections 0 to 3 and the builder's briefing; no "sections 0, 1 and 3" left in the contract | same, A3 |
| A4 | S2 | HUB-ARC-832 has a Work class row; the W3 success_predicate no longer claims tests prove closure | same, A4 |
| A5 | guard | version 1.5.1 or later equals the newest log row; no new non-ASCII line; `tests.test_stale_rules` green; `validate_repo.py` exit 0 | same, A5 |

**Acceptance command:**

```bash
py planning/paradigm-convergence/checks/HUB-ARC-833.py
```

Proven FAIL before the change (stored at `audits/HUB-ARC-833-red.txt`).

| Observation | Value |
|---|---|
| Observation | exempt: context/ (D-3) |

## 4. Rollback

Copy the `baseline-w3b/` copies of the four files back. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The orchestrator again writes the rule that exempts work from audit | HIGH | HUB-SEC-832; the owner at the final gate |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the amendment's re-audit (HUB-SEC-832), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | context/ | `context/spawn-contract.md` 1.5.1 section 7 step 5 and section 11 (class S exception, orchestrator never S); `AGENTS.md` delegation bullet; clause text not guarded by a test (backlog, SEC823-02 class) |
| S2 | context/ | `context/spawn-contract.md` 1.5.1 section 11 S row (sections 0 to 3, the builder's briefing), enforced by the builder (`tests/test_subagent_briefing.py` WorkClassTests); the W3 record in `manifest-w3.md` sections 1 and 7a |
