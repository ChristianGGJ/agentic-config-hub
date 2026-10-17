# HUB-TLG-001 - validate_repo.py examines the agent registration and the spawn tool

| Field | Value |
|---|---|
| Work item | `HUB-TLG-001` |
| Engagement / wave | `hub-orchestration` / `W4` |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the W4 plan approved at the gate on 2026-10-16 |
| Phase authorized | 4 (implementation) |
| Gated files | `scripts/validate_repo.py` (a gate tool, context/agent-lanes.md section 3; named in the approved W4 row) |
| Depends on | HUB-ARC-003 (the registration compiled with no drift) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (control plane: 50 child turns headless + 10 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/validate_repo.py`, `tests/test_validate_repo_registration.py`.
**Written by someone else:** none.
**Out of scope:** every other file, in particular `scripts/agent_compiler.py`, `skills/**`, `agents/**`, `.claude/**`, `.agents/**`, `context/**`.

## 2. Content

`scripts/validate_repo.py` gains two checks, each with its own report section and its own PASS/FAIL,
both counted in the OVERALL result and in `--json`:

1. **Registration drift.** Runs the compiler's drift check over every `agents/cs-*.md` source:
   `scripts/agent_compiler.py --agent <each source> --target all --check --report <a temporary file>`.
   The temporary report keeps the check read-only on the tree. PASS only when the compiler exits 0.
   The output names each agent it compiled, so a reader sees what was examined.
2. **Spawn tool.** Reads the frontmatter of every `agents/cs-*.md` (one `key: <json>` per line) and
   fails when an agent whose `role` is not `orchestrator` lists `agent_spawn` in `tools`, or when the
   number of agents listing `agent_spawn` is not exactly one. The output names the agent that holds it.

The existing checks keep their behavior. Python 3.8+ standard library only, ASCII output, the
existing `--help` and `--json` kept (script contract C1-C8).

`tests/test_validate_repo_registration.py` (stdlib `unittest`) proves both checks can fail and pass:
the spawn-tool check against a temporary folder holding agent sources with zero, one and two
spawners and a non-orchestrator spawner; the drift check against the real tree (PASS). The checks are
importable functions so the test calls them directly.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | The repository gate passes with the new checks | `py scripts/validate_repo.py` exits 0 and its output contains `REGISTRATION` and `SPAWN TOOL` |
| A2 | The new tests pass and can fail | `py -m unittest tests.test_validate_repo_registration` exits 0 |
| A3 | The script contract holds | `py scripts/script_contract_linter.py scripts/validate_repo.py tests/test_validate_repo_registration.py --strict` exits 0 |
| A4 | Nothing else regressed | `py -m unittest discover -s tests` exits 0 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-orchestration/checks/HUB-TLG-001.py
```

## 4. Rollback

`scripts/validate_repo.py` is tracked by git: `git checkout -- scripts/validate_repo.py`, run by the
owner; it is also in `.rollback/hub-orchestration-pre-2026-10-16.tar.gz`. The new test file is
removed by deleting it.

## 5. Risks

| id | Risk | Severity (CRITICAL / HIGH / MEDIUM / LOW) | Owner |
|---|---|---|---|
| R1 | The drift check writes a report into the tree | MEDIUM | cs-tooling-engineer (temporary report) |
| R2 | A weakened existing check | HIGH | cs-agent-security-auditor (verdict) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-16 | Issued |
