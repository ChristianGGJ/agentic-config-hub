# HUB-TLG-821 - an offline friction benchmark measures what the protocol cost in recorded engagements

| Field | Value |
|---|---|
| Work item | `HUB-TLG-821` |
| Engagement / wave | `paradigm-convergence` / W2 |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-11-08` (`manifest-w2.md`) |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (50 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, chat: "ok procede con W2"
>
> 2026-11-08, gate 2 (W2): "ok aprobado, procede con W2"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | The hub measures what its own protocol costs, so proportionality (W3) is decided from the hub's data, not from another project's thresholds (blueprint IMP-12) |
| S2 | "ok aprobado, procede con W2" | The measurement is honest: a missing value is `n/a`, never a zero, and no composite score hides the parts |

## 1. Scope

**Files written by the owner:** `scripts/friction_bench.py`, `tests/test_friction_bench.py`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator (the baseline run is HUB-ARC-821).
**Out of scope:** every other file, including `scripts/validate_repo.py` (it already lints `scripts/` and runs the suite) and every engagement under `planning/` (read only). Fixtures live in the test's temp folders, not on disk. If the change needs another file, stop and report it.

## 2. Content

1. **CLI.** `py scripts/friction_bench.py --planning <dir> [--engagement NAME ...] [--json]`. Each direct subfolder of `<dir>` is an engagement (or only the named ones). Stdlib only, Python 3.8, deterministic, offline, ASCII output (C1-C8). Without `--json` it prints a readable table; with `--json` exactly one JSON object: `{"tool": "friction_bench", "planning": <dir>, "engagements": [{"name": ..., "metrics": {...}}]}`.
2. **Metrics per engagement** (each is a number or the string `"n/a"`, never 0 for "absent"):
   - `dispatches`: files in `<eng>/audits/` whose name matches `*-brief*.md`; `n/a` when `audits/` does not exist.
   - `remediation_cycles`: those brief files whose name has `-c<digits>` before `.md`; `n/a` as above.
   - `child_turns`, `cost_usd`, `duration_s`: sums of `num_turns`, `total_cost_usd` and `duration_ms / 1000` over the last `"type": "result"` line of each `<eng>/audits/*-run.jsonl`; `n/a` when there is no such file. Round `cost_usd` and `duration_s` to 4 decimals.
   - `verdicts`: counts `{"PASS": n, "PASS_WITH_RISKS": n, "FAIL": n}` of auditor verdicts only: one per verdict item (a file name with `-SEC-<digits>`) and cycle (`-c<digits>` or none). For each item and cycle read `<id>[-cN]-verdict.md`; if it does not exist or has no verdict line, read `<id>[-cN]-report.md`. A verdict line is the first line that, after stripping leading spaces and any leading `*`, backtick and `>` characters, starts with `VERDICT:`; classify it by the first token after `VERDICT:` once surrounding `*`, backticks and trailing punctuation are removed (`PASS_WITH_RISKS` is not `PASS`). The corpus writes verdict lines plain (`VERDICT: X`), in bold (`**VERDICT: X.**`) and in backticks; all three count. Evidence, attachment, brief, remarks and prompt-audit files never count. `n/a` when the engagement has no verdict item with a classified line. (r2 counted only lines starting exactly with `VERDICT:` and lost most bold verdicts - HUB-SEC-821 SEC821-01; r1 counted every `VERDICT:` line.)
   - `verdicts_unclassified`: verdict items whose line's first token is none of the three kinds; `items_without_verdict`: verdict items with no verdict line in either file. Both are numbers when the engagement has at least one verdict item, `n/a` otherwise.
   - `decisions`: distinct ids matching `\bD-[A-Z0-9][A-Z0-9-]*\b` in `<eng>/manifest*.md`; `n/a` when there is no manifest.
   - `escalations`: occurrences of the word `ESCALATED` in `<eng>/manifest*.md` and `<eng>/handoff.md`; `n/a` when there is no manifest.
3. **No composite score.** No field named or meaning a score, total or index across metrics. The docstring states the source of every metric, as above, and that formats differ between engagements, so `n/a` means "not recorded", not "zero".
4. **Malformed or partial input never passes silently.** A broken JSON line, an unreadable file, a `-run.jsonl` with no `"type": "result"` line, a result line missing one of the three fields, and a file read with undecodable bytes are each listed in a top-level `"skipped"` list with the path and the reason; the run continues. A `--engagement` name that does not exist exits 2 with a message naming it.
5. **Tests** in `tests/test_friction_bench.py` (stdlib `unittest`, temp folders): one RED test per metric definition (known values in, exact value out), one test that an empty engagement is all `n/a`, one that malformed input is skipped and reported, one that no composite field appears. No further cases without a stated reason; contract checks and adversarial tests of the tool are always permitted.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | the script exists; `--help` exits 0 and names `--json` | `planning/paradigm-convergence/checks/HUB-TLG-821.py` A1 |
| A2 | S1 | a synthetic engagement with known artifacts (plain, bold, backtick and quoted verdict lines; verdict-to-report fallback; an unclassified token; an item without a verdict) is measured exactly on every metric | same script, A2 |
| A3 | S2 | an engagement with no artifacts reports every metric `n/a` | same script, A3 |
| A4 | S2 | no composite score anywhere in the output | same script, A4 |
| A5 | S1 | every metric moves up when artifacts are added and down when removed | same script, A5 |
| A6 | S1 | on the real `planning/`: exit 0, at least 3 engagements with measured child turns, ASCII output, and every engagement's verdict counts equal an independent recount by the check | same script, A6 |
| A7 | guard | the test module is green; script contract `--strict` on both files with zero errors and warnings | same script, A7 |
| A8 | guard | `python -m unittest discover -s tests` green | same script, A8 |
| A9 | S2 | a run file with no result line is listed under `skipped` | same script, A9 |
| A10 | S2 | a requested engagement that does not exist exits 2 | same script, A10 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-TLG-821.py
```

Proven FAIL before the change on 2026-11-08 (A1-A7 FAIL; A8 guard PASS). Cycle 2: A2 fails on the r1 tool (it counts the evidence, attachment and duplicate report lines). Cycle 3: A2, A3, A5, A6, A9 and A10 fail on the r2 tool (the A6 oracle shows the corpus mismatches).

**Exit conditions.** No row here depends on the registration, so run the full command. Declare `success_predicate` only if it exits 0 AND `deviations` is empty; if a row fails, or anything departs from this spec, declare `escalation_trigger` (or `max_iterations`) and say why. Run Python with `-B` so no byte-code cache is written outside the grant.

## 4. Rollback

Delete `scripts/friction_bench.py` and `tests/test_friction_bench.py` (both new, untracked). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | Heterogeneous engagement formats make metrics incomparable | MEDIUM | `n/a` rule and per-metric sources in the docstring; no composite |
| R2 | A future engagement layout silently stops being counted | LOW | the `skipped` list; HUB-ARC-821 records the corpus it ran on |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |
| r3 | 2026-11-08 | Cycle 3 (the item's last; amendment A-W2-1): verdict lines in bold, backticks and quotes count; verdict-to-report fallback; `verdicts_unclassified`, `items_without_verdict`; partial input listed in `skipped`; missing `--engagement` exits 2 (HUB-SEC-821 SEC821-01, 03, 11) |
| r2 | 2026-11-08 | Cycle 2: `verdicts` counts auditor verdicts only, one per SEC item and cycle (the parent's r1 definition was wrong; baseline run) |

## 7. Closure

Filled at `done`, before the wave's final verdict (HUB-SEC-823), which reads it (standard `standards/spec-lifecycle.md` 1.1.0, decision D-CLOSE-1).

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | test | `tests/test_friction_bench.py` (15 tests: every metric moves up and down on fixtures); the tool itself, `scripts/friction_bench.py`, linted by `validate_repo.py` |
| S2 | test | `tests/test_friction_bench.py` `test_empty_engagement_is_all_na`, `test_no_composite_field` |
