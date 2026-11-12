# HUB-TLG-841 - the scaffolder emits the ecosystem standard's four files, rendered from the skill's templates

| Field | Value |
|---|---|
| Work item | `HUB-TLG-841` |
| Engagement / wave | `paradigm-convergence` / W4 (hub plane) |
| Single owner | `cs-tooling-engineer` |
| Work class | M (a generator every new ecosystem consumes: high-risk item 3) |
| Delegation reason | lane ownership (every skill's scripts and `tests/` are cs-tooling-engineer's lane) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.md` section 3 approved at gate G4 on `2026-11-09` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-AGT-841` (the four templates, done) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (50 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-09, chat: "Vamos a continuar con la mejora del hub y los estandares de ecosistemas,"
>
> 2026-11-09, W4 pre-gate decisions (D-9 (c), D-6 (a), Q-5 (a), budget): "ok procede con las recomendaciones"
>
> 2026-11-09, gate G4: "si procede"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "los estandares de ecosistemas" | `ecosystem_scaffolder.py` emits `MANIFEST.md`, `HANDOFF.md`, `context/operating-envelope.md` and `context/work-classes.md` in addition to its 8 current files (`standards/ecosystem-standard.md` section 2) |
| S2 | "ok procede con las recomendaciones" | One source per text: the four files are rendered from `skills/agentic-system-architect/assets/` (the scaffolder's own skill), replacing only `__NAME__`; the output stays self-contained |
| S3 | "si procede" | A new test file proves S1 and S2 and that the generated agent and workflow still pass the hub's gates |

## 1. Scope

**Files written by the owner:** `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`, `tests/test_ecosystem_scaffolder.py`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator; the generated registration - the orchestrator (step HUB-ARC-842b).
**Out of scope:** every other file, including every file under `skills/agentic-system-architect/assets/` (HUB-AGT-841, read-only here), `SKILL.md`, `commands/` and `workflows/` (HUB-AGT-842). If the change needs another file, stop and report it.

## 2. Content

Read first: `standards/ecosystem-standard.md` section 2 and the four templates named below.

1. **Mapping.** `MANIFEST.md` from `ecosystem-manifest-template.md`; `HANDOFF.md` from `ecosystem-handoff-template.md`; `context/operating-envelope.md` from `operating-envelope-template.md`; `context/work-classes.md` from `work-classes-pack-template.md`. The asset folder is resolved relative to the script file (`<script dir>/../assets`), so the registered copies under `.claude/skills/` and `.agents/skills/` work the same way.
2. **Rendering.** Read each template as UTF-8 text, replace `__NAME__` with the ecosystem name, write it. No other change. The template text is not duplicated into the script. A missing template is an error: exit 1 with an ASCII message naming the path, and nothing written.
3. **Pillars.** Root files (`MANIFEST.md`, `HANDOFF.md`) are always created, like `README.md`; the two `context/` files follow the `context` pillar. `--dry-run`, `--force`, `--json` and the exit codes keep their meaning. The docstring and "Next steps" mention the new files.
4. **Tests** (`tests/test_ecosystem_scaffolder.py`, stdlib `unittest`, temporary directories only): dry-run lists the 12 files; a real run writes them; each of the four files equals its template with `__NAME__` replaced (compare after normalizing line endings to LF); `--pillars agents` creates `README.md`, `MANIFEST.md`, `HANDOFF.md` and the example agent only; no generated file contains `../../`; the generated agent scores `loop_auditor.py --min-score 90` and the generated workflow's `hitl_gate_validator.py --json` result is `PASS` (read the JSON); a missing template makes the run exit 1 and write nothing.
5. Script contract C1-C8: stdlib only, ASCII output, Python 3.8 syntax.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | `--dry-run --json` lists exactly the 12 expected files; a real run into a temporary directory writes them; `--pillars agents` writes exactly README, MANIFEST, HANDOFF and the example agent | `planning/paradigm-convergence/checks/HUB-TLG-841.py` A1 |
| A2 | S2 | each of the four outputs equals its template with `__NAME__` replaced (LF-normalized); no output contains `__NAME__` or `../../`; the script source does not contain the templates' headings (no duplicated text); the templates are byte-identical to their state at HUB-AGT-841's closure (`audits/HUB-AGT-841-asset-hashes.json`) | same, A2 |
| A3 | S3 | `tests/test_ecosystem_scaffolder.py` exists with at least 6 test methods and passes; the generated agent scores >= 90 and the generated workflow's JSON result is `PASS`; `script_contract_linter.py --strict` exits 0 on the script and the test | same, A3 |
| A4 | guard | `python scripts/validate_repo.py` exit 0 and the full `unittest` suite green (parent only, after HUB-ARC-842b) | same, A4 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-TLG-841.py
```

Proven FAIL before the change (stored at `audits/HUB-TLG-841-red.txt`).

| Observation | Value |
|---|---|
| Observation | runner `child` (D-OBS-1): run `py -B skills/agentic-system-architect/scripts/ecosystem_scaffolder.py obs-eco --output <a temporary directory>`, then `loop_auditor.py <tmp>/obs-eco/agents/example-agent.md --min-score 90` and `hitl_gate_validator.py <tmp>/obs-eco/workflows/example-workflow.md --json`; list all three in `checks_run`. The parent re-runs them and stores the output at `audits/HUB-TLG-841-observation.txt` |

**Exit conditions.** Run `py planning/paradigm-convergence/checks/HUB-TLG-841.py --child` (A4 skipped; decision D-ESC-1). Declare `success_predicate` only if that exits 0, the observation is in `checks_run`, AND `deviations` is empty; otherwise declare the condition that stopped the work, or `escalation_trigger` when the work is complete with a FAIL row or a deviation, and say why. End the report with the envelope in a fenced json block. Run Python with `-B`.

## 4. Rollback

The script is copied with sha256 under `planning/paradigm-convergence/baseline-w4/`. Rollback is copying it back, deleting the new test file and recompiling. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | Windows line endings make byte comparisons fail spuriously | LOW | the tests normalize to LF |
| R2 | A registered copy lacks the assets folder | LOW | the compiler copies the whole skill; A1 runs the source path |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-09 | Issued |

## 7. Closure

Filled at `done`.

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | `tests/test_ecosystem_scaffolder.py` (dry-run lists the 12 files; a real run writes them; `--pillars agents`) |
| S2 | test | `tests/test_ecosystem_scaffolder.py` (each output equals its template with `__NAME__` replaced; no `__NAME__` or `../../` leak; a missing template exits 1 and writes nothing) |
| S3 | test | `tests/test_ecosystem_scaffolder.py` (the generated agent >= 90, the generated workflow PASS), run by the full suite in `validate_repo.py`'s neighbourhood: `python -m unittest discover -s tests` |
