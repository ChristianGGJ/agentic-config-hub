# HUB-TLG-107 - security, tester and MCP-builder scripts meet the script contract (C4, C1)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-107` |
| Engagement / wave | `hub-tooling-fixes` / `W2` (gate 2, decision D-2) |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at gate 2 on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `none` (skill scripts and tests are the owner's lane; no gate tool is touched) |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 80 tool calls (65 child + 15 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `skills/skill-security-auditor/scripts/skill_security_auditor.py`, `skills/ai-security/scripts/ai_threat_scanner.py`, `skills/skill-tester/scripts/quality_scorer.py`, `skills/skill-tester/scripts/skill_validator.py`, `skills/mcp-server-builder/scripts/openapi_to_mcp.py`, `tests/test_skill_cli_ascii.py`.
**Written by someone else:** `planning/hub-tooling-fixes/**` - the orchestrator.
**Out of scope:** every other file of these skills (their `SKILL.md`, `references/` and `assets/` belong to the skill owner), every other skill, `scripts/`, every other test file. If the fix needs one of them, stop and report it in the envelope instead of writing it.

## 2. Content

Q-1 findings of manifest section 8, in `skills/skill-security-auditor/scripts/`, `skills/ai-security/scripts/`, `skills/skill-tester/scripts/`, `skills/mcp-server-builder/scripts/`: 46 errors in 5 files: C4 x43 (35 in `skill_security_auditor.py`, 5 in `ai_threat_scanner.py`, 3 in `quality_scorer.py`) and C1 x3 (`yaml`). Under a cp1252 stdout `--help` of the first three prints non-ASCII today (the parent's check, part B). The other scripts of these skills have no finding and are not in scope.

1. **Script contract.** Every script of the scope has 0 script-contract errors
   (`py -B scripts/script_contract_linter.py <file> --json`, field `errors`). C7/C8 warnings are not required to reach 0.
2. **C4, ASCII output.** Replace every non-ASCII character that reaches stdout, stderr or `--help` with an ASCII
   equivalent of the same meaning ("-" for an em dash, `+--`, `|` and `` ` `` for box drawing, `[OK]` / `[FAIL]` / `[WARN]`
   for check marks, `^2` for a superscript). ANSI colour escapes are ASCII and may stay. No other change to what the
   tools print: same lines, same order, same fields.
3. **The regression test file** `tests/test_skill_cli_ascii.py` (stdlib `unittest` only, runnable as `py -B tests/test_skill_cli_ascii.py`):
   - reads the skills root from the environment variable `HUB_SKILLS_DIR`, defaulting to `<repository>/skills`, and
     never imports the scripts: it runs them as subprocesses with `sys.executable`;
   - runs every CLI script of the scope with `--help` under `PYTHONIOENCODING=cp1252` and asserts exit 0 and pure
     ASCII output;
   - runs every subprocess with `PYTHONDONTWRITEBYTECODE=1`, with a fresh `tempfile` directory as the working
     directory, and with every input it needs created inside that directory; it never runs `git`, never creates a
     branch, a worktree or a session outside that directory, and never writes inside the repository;
   - fails on today's scripts (the parent's check runs it against the baseline copies through `HUB_SKILLS_DIR`).
4. Exit codes and the existing flags keep their meaning; only additions.
5. **C1, `yaml`.** The three `yaml` imports are optional with a standard-library path. Resolve each with a
   declared exemption at module level, `SCRIPT_CONTRACT_EXEMPT = {"C1": "<reason of at least 20 characters>"}`,
   stating why the import is optional and what the stdlib path is (CLAUDE.md: declared exemptions over linter special
   cases). Confirm by reading the code that the stdlib path works without `pyyaml` installed: `skill-tester` falls back
   to its `_YamlStub`; for `openapi_to_mcp.py` a YAML input without `pyyaml` must end with a clear one-line error and a
   non-zero exit, never a traceback (fix it if it does not). The test file covers that path by running the tool on a
   JSON input. Never add `pyyaml` as a dependency. C1 files: `skills/mcp-server-builder/scripts/openapi_to_mcp.py`, `skills/skill-tester/scripts/quality_scorer.py`, `skills/skill-tester/scripts/skill_validator.py`.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | 0 script-contract errors on every script of the scope folders | `planning/hub-tooling-fixes/checks/HUB-TLG-107.py` part A |
| A2 | every CLI tool answers `--help` with exit 0 and ASCII output under cp1252 | same script, part B |
| A3 | the regression test file passes, names every C3 tool, reads `HUB_SKILLS_DIR`, and leaves the repository unchanged | same script, part C |
| A4 | the same test file fails against the baseline scripts and passes against a copy of the current ones | same script, part D |
| A5 | each of the three C1 files declares `SCRIPT_CONTRACT_EXEMPT` with a `C1` reason of at least 20 characters | same script, part E |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-tooling-fixes/checks/HUB-TLG-107.py
```

## 4. Rollback

The scope scripts are tracked in git and unchanged since HEAD b7f51ff; the parent keeps baseline copies under `planning/hub-tooling-fixes/baseline/HUB-TLG-107/`. Rollback is copying them back and deleting the new test file (or the owner's `git restore` / `git clean` of the listed paths). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | An ASCII replacement changes what a user or a parser of the text output relies on | LOW | cs-agent-security-auditor (HUB-SEC-102 compares outputs with the baseline) |
| R2 | A test runs a tool mode with side effects (git, branches, files outside the temporary directory) | MEDIUM | the parent's check (part C snapshot) and HUB-SEC-102 |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
