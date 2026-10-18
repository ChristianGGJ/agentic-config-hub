# HUB-TLG-106 - autoresearch-agent and rag-architect scripts meet the script contract (C3, C4)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-106` |
| Engagement / wave | `hub-tooling-fixes` / `W2` (gate 2, decision D-2) |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at gate 2 on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `none` (skill scripts and tests are the owner's lane; no gate tool is touched) |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 80 tool calls (65 child + 15 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `skills/autoresearch-agent/scripts/log_results.py`, `skills/autoresearch-agent/scripts/run_experiment.py`, `skills/autoresearch-agent/scripts/setup_experiment.py`, `skills/rag-architect/scripts/chunking_optimizer.py`, `skills/rag-architect/scripts/rag_pipeline_designer.py`, `skills/rag-architect/scripts/retrieval_evaluator.py`, `tests/test_skill_cli_research_rag.py`.
**Written by someone else:** `planning/hub-tooling-fixes/**` - the orchestrator.
**Out of scope:** every other file of these skills (their `SKILL.md`, `references/` and `assets/` belong to the skill owner), every other skill, `scripts/`, every other test file. If the fix needs one of them, stop and report it in the envelope instead of writing it.

## 2. Content

Q-1 findings of manifest section 8, in `skills/autoresearch-agent/scripts/`, `skills/rag-architect/scripts/`: 18 errors in 6 files: C3 x6 and C4 x12. `setup_experiment.py` opens a new version-control branch unless `--skip-branch`, and `run_experiment.py` runs an evaluation command: the test uses `--skip-branch`, `--dry-run` and `--path` pointing at the temporary directory, with a minimal experiment fixture created there. The rag-architect tools take a documents folder or JSON files: the test creates small fixtures in the temporary directory. `calibrate_noise.py` (same skill) has no finding and is not in scope.

1. **Script contract.** Every script of the scope has 0 script-contract errors
   (`py -B scripts/script_contract_linter.py <file> --json`, field `errors`). C7/C8 warnings are not required to reach 0.
2. **C4, ASCII output.** Replace every non-ASCII character that reaches stdout, stderr or `--help` with an ASCII
   equivalent of the same meaning ("-" for an em dash, `+--`, `|` and `` ` `` for box drawing, `[OK]` / `[FAIL]` / `[WARN]`
   for check marks, `^2` for a superscript). ANSI colour escapes are ASCII and may stay. No other change to what the
   tools print: same lines, same order, same fields.
3. **The regression test file** `tests/test_skill_cli_research_rag.py` (stdlib `unittest` only, runnable as `py -B tests/test_skill_cli_research_rag.py`):
   - reads the skills root from the environment variable `HUB_SKILLS_DIR`, defaulting to `<repository>/skills`, and
     never imports the scripts: it runs them as subprocesses with `sys.executable`;
   - runs every CLI script of the scope with `--help` under `PYTHONIOENCODING=cp1252` and asserts exit 0 and pure
     ASCII output;
   - names and runs every tool of the C3 list with `--json` (using a `--demo`, `--dry-run` or fixture input
     created in the temporary directory) and asserts that stdout is exactly one JSON value (`json.loads` succeeds)
     and that the exit code is the documented one;
   - runs every subprocess with `PYTHONDONTWRITEBYTECODE=1`, with a fresh `tempfile` directory as the working
     directory, and with every input it needs created inside that directory; it never runs `git`, never creates a
     branch, a worktree or a session outside that directory, and never writes inside the repository;
   - fails on today's scripts (the parent's check runs it against the baseline copies through `HUB_SKILLS_DIR`).
4. Exit codes and the existing flags keep their meaning; only additions.
5. **C3, `--json`.** Each tool of the C3 list gains a `--json` flag. Where the tool already has `--format json`,
   `--json` is an alias that produces the same output as `--format json`. Elsewhere `--json` prints one JSON object
   on stdout: the tool's result, or `{"error": "<message>"}` on a failure, with the same exit code as the text mode.
   C3 list: the six scripts above.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | 0 script-contract errors on every script of the scope folders | `planning/hub-tooling-fixes/checks/HUB-TLG-106.py` part A |
| A2 | every CLI tool answers `--help` with exit 0 and ASCII output under cp1252, and every C3 tool lists `--json` | same script, part B |
| A3 | the regression test file passes, names every C3 tool, reads `HUB_SKILLS_DIR`, and leaves the repository unchanged | same script, part C |
| A4 | the same test file fails against the baseline scripts and passes against a copy of the current ones | same script, part D |
| A5 | no C1 finding in this item (part E passes trivially) | same script, part E |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-tooling-fixes/checks/HUB-TLG-106.py
```

## 4. Rollback

The scope scripts are tracked in git and unchanged since HEAD b7f51ff; the parent keeps baseline copies under `planning/hub-tooling-fixes/baseline/HUB-TLG-106/`. Rollback is copying them back and deleting the new test file (or the owner's `git restore` / `git clean` of the listed paths). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | An ASCII replacement changes what a user or a parser of the text output relies on | LOW | cs-agent-security-auditor (HUB-SEC-102 compares outputs with the baseline) |
| R2 | A test runs a tool mode with side effects (git, branches, files outside the temporary directory) | MEDIUM | the parent's check (part C snapshot) and HUB-SEC-102 |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
