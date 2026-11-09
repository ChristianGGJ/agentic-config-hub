# HUB-ARC-824 - spawn contract 1.4.0 and spec lifecycle 1.1.0: the child runs the observation, unhashed files get a named place, closures precede the final verdict

| Field | Value |
|---|---|
| Work item | `HUB-ARC-824` |
| Engagement / wave | `paradigm-convergence` / W2, amendment A-W2-2 |
| Single owner | `cs-agentic-system-architect` |
| Issued by | `cs-agentic-system-architect`, from amendment A-W2-2 approved at the gate on `2026-11-08` (`manifest-w2.md` section 7c) |
| Phase authorized | `4` (the orchestrator's own lane; no child is briefed from this spec) |
| Gated files | `context/spawn-contract.md`, named by the A-W2-2 row of HUB-ARC-824 |
| Depends on | `none` |
| Ledger state at issue | `assigned` |
| Budget | orchestrator calls only, metered in the engagement budget |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, amendment A-W2-2 gate (defaults D-OBS-1, D-HASH-1, D-CLOSE-1; Q-W2-2-1 no; Q-W2-2-2 cap 16): "Ok aprovao con las recomendaciones"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | A rule the contract states binds the child and leaves evidence the parent can check: the observation is run by the writing child and re-run by the parent (SEC822-08, D-OBS-1); unhashed audited files get a named place outside the verbatim verdict (SEC822-02, D-HASH-1) |
| S2 | "Ok aprovao con las recomendaciones" | The closure read is reachable: section 7 is filled at `done`, the wave's final verdict reads it, `closed` follows the verdict (SEC822-04, D-CLOSE-1); every W2 spec carries its section 7 before HUB-SEC-823 |

## 1. Scope

**Files written by the owner:** `context/spawn-contract.md` (gated), `standards/spec-lifecycle.md`, and section 7 of every W2 spec under `planning/paradigm-convergence/specs/`.
**Written by someone else:** none.
**Out of scope:** every other file; the template's and the skill's wording belong to cs-agent-designer.

## 2. Content

1. **Contract section 7 step 4 (D-OBS-1).** A writing child whose spec names an observation runs it on the real input and lists it in `checks_run`; the parent re-runs it; a missing entry means the child cannot declare `success_predicate`.
2. **Contract section 7 step 5 (D-HASH-1).** A file the verdict rules on without an attached hash is listed `NOT PROVIDED`; the parent writes its sha256 from the before-snapshot into `planning/<engagement>/audits/<item>-evidence.md`, never into the stored verdict.
3. **Contract version.** Frontmatter `version` and Change Log at 1.4.0 (the frontmatter still read 1.1.0 through 1.3.1).
4. **Standard 1.1.0 (D-CLOSE-1).** A `done` state between `approved` and `closed`: acceptance passed on the parent's re-run, section 7 filled; the wave's final verdict reads every section 7; `closed` follows the recorded verdict. The Checks row names it.
5. **W2 specs.** `## 7. Closure` with one row per S# on every W2 spec except HUB-SEC-823, filled before HUB-SEC-823 is briefed.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | contract step 4 names the child's run of the observation in `checks_run` and D-OBS-1 | `checks/HUB-ARC-824.py` A1 |
| A2 | S1 | contract step 5 names `NOT PROVIDED`, the evidence file and D-HASH-1, and forbids editing the verdict | same, A2 |
| A3 | S1 | contract frontmatter version and Change Log at 1.4.0 | same, A3 |
| A4 | S2 | standard: a `done` state carries section 7, `closed` follows the verdict, D-CLOSE-1, version 1.1.0 | same, A4 |
| A5 | guard | no new non-ASCII line in either file; `tests.test_stale_rules` green | same, A5 |
| A6 | S2 | every W2 spec except HUB-SEC-823 has `## 7. Closure` with a row for each S# of its section 0 | same, A6 |
| A7 | guard | `validate_repo.py` exit 0 | same, A7 |

**Acceptance command:**

```bash
py planning/paradigm-convergence/checks/HUB-ARC-824.py
```

Proven FAIL before the change (stored at `audits/HUB-ARC-824-red.txt`).

**Observation (D-3):** exempt: context/standards (and planning records for the spec sections).

## 4. Rollback

Copy `baseline-w2b/context/spawn-contract.md` and `baseline-w2b/standards/spec-lifecycle.md` back; remove the section 7 blocks. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The orchestrator writes the item, its check and the closures the auditor will read | MEDIUM | HUB-SEC-823; human-reviewer |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-823), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | context/ | `context/spawn-contract.md` 1.4.0 section 7 steps 4 (D-OBS-1) and 5 (D-HASH-1); guarded by `tests/test_stale_rules.py` REQUIRED (after HUB-TLG-824) |
| S2 | standard (ground-truth document) | `standards/spec-lifecycle.md` 1.1.0 States (`done`, D-CLOSE-1); guarded by `tests/test_stale_rules.py` REQUIRED (after HUB-TLG-824); this section itself on every W2 spec |
