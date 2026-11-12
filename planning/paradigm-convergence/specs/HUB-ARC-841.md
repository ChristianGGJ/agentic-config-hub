# HUB-ARC-841 - the ecosystem standard names what every generated ecosystem carries

| Field | Value |
|---|---|
| Work item | `HUB-ARC-841` |
| Engagement / wave | `paradigm-convergence` / W4 (hub plane) |
| Single owner | `cs-agentic-system-architect` |
| Work class | M (a standard every ecosystem consumes: high-risk item 3; an item the orchestrator owns is never class S) |
| Delegation reason | none: the orchestrator's own lane (`standards/**`); audited by HUB-SEC-841 |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` section 3 approved at gate G4 on `2026-11-09` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | none |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 25 tool calls; `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-09, chat: "Vamos a continuar con la mejora del hub y los estandares de ecosistemas,"
>
> 2026-11-09, W4 pre-gate decisions (D-9 (c), D-6 (a), Q-5 (a), budget): "ok procede con las recomendaciones"
>
> 2026-11-09, gate G4: "si procede"
>
> 2026-11-09, W4 deviations DV-W4-1 and DV-W4-2, option (a): "a en las 2"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "los estandares de ecosistemas" | One normative standard names the files and packs every generated ecosystem carries: `MANIFEST.md`, `HANDOFF.md`, `context/operating-envelope.md`, `context/work-classes.md`, plus the intent chain, the work classes, the three-layer done and the spec lifecycle |
| S2 | "ok procede con las recomendaciones" | D-9 (c): the packs are layout-neutral; the standard names both layouts (`ecosystems/<project-name>/` and `agentic/`) and records the harness-native promotion as the next engagement, never the default |

## 1. Scope

**Files written by the owner:** `standards/ecosystem-standard.md`, `standards/CLAUDE.md` (r2: the standards list and count only, DV-W4-1).
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator.
**Out of scope:** every other file; `ecosystems/README.md` (pilot manifest, G4b, Q-W4-1 (a)).

## 2. Content

1. Required files and packs (S1), each with what it must contain and the template it comes from in `skills/agentic-system-architect/assets/`.
2. Layouts (S2): v1 and harness-native; the packs live under `context/` in both.
3. Intent chain, work classes (portable copy of `context/spawn-contract.md` section 11), three-layer done, spec lifecycle (pointer to `standards/spec-lifecycle.md`).
4. Gates every ecosystem passes; the next engagement (harness-native promotion, D-29 of harness-native-standards).
5. English and ASCII; Change Log row 1.0.0.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | the standard exists and names the four files, the four asset templates, the intent chain, the four classes and the three layers of done | `planning/paradigm-convergence/checks/HUB-ARC-841.py` A1 |
| A2 | S2 | it names `ecosystems/<project-name>/` and `agentic/`, says the packs live under `context/`, and records the harness-native promotion as the next engagement, not the default | same, A2 |
| A3 | guard | ASCII only; a Change Log row 1.0.0; `validate_repo.py` exit 0 | same, A3 |
| A4 | S1 | r2 (DV-W4-1): `standards/CLAUDE.md` lists `ecosystem-standard.md` and counts 7 standards; every other line equals its baseline | same, A4 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-ARC-841.py
```

Proven FAIL before the change (stored at `audits/HUB-ARC-841-red.txt`).

| Observation | Value |
|---|---|
| Observation | exempt: standard (prose; it runs nowhere) |

## 4. Rollback

New file: rollback is deleting it. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The standard names asset files before HUB-AGT-841 writes them | LOW | HUB-AGT-841 acceptance checks the same names |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-09 | Issued |
| r2 | 2026-11-09 | DV-W4-1, owner "a en las 2": `standards/CLAUDE.md` (list and count) added to the scope; acceptance row A4 |

## 7. Closure

Filled at `done`.

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | standard | `standards/ecosystem-standard.md` section 2; the scaffolder's emitted files are guarded by `tests/test_ecosystem_scaffolder.py` (HUB-TLG-841) |
| S2 | standard | `standards/ecosystem-standard.md` sections 1 and 7; not guarded by a test (prose) |
