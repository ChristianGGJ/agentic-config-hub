# HUB-TLG-002 - Decouple test_ta12 from the live agent registration

| Field | Value |
|---|---|
| Work item | `HUB-TLG-002` |
| Engagement / wave | `hub-orchestration` / `W4` |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the W4 gate approval of 2026-10-16 (deviation DV-8) |
| Phase authorized | 4 (implementation) |
| Gated files | none |
| Depends on | HUB-ARC-002 and HUB-ARC-003 (the live `.claude/agents/` now holds compiled copies with a provenance comment) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child turns headless + 10 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `tests/test_agent_compiler.py`.
**Written by someone else:** none.
**Out of scope:** every other file, in particular `scripts/agent_compiler.py` and `.claude/**`.

## 2. Content

`test_ta12_a_source_that_would_overwrite_a_hand_written_agent_is_refused` reads its example of a
hand-written agent from the live `.claude/agents/cs-agent-designer.md` (the `HUB_AGENTS` constant).
Since the W4 compile that file is a compiler output with a provenance comment, so the compiler
overwrites it and the test sees exit 0. Make the test write its own hand-written bytes: a small agent
file with a frontmatter and no provenance comment, created inside the test's scratch folder. The
assertions stay as they are (exit 1, E-OUTPUT-FOREIGN, bytes unchanged). Any other use of the live
registration in the file that depends on it being hand-written is fixed the same way; uses that only
need a file to exist stay. No assertion is weakened. Stdlib `unittest` only, ASCII.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | The compiler tests pass | `py -m unittest tests.test_agent_compiler` exits 0 |
| A2 | Nothing else regressed | `py -m unittest discover -s tests` exits 0 |
| A3 | The script contract holds | `py scripts/script_contract_linter.py tests/test_agent_compiler.py --strict` exits 0 |
| A4 | The test no longer reads the live registration for its hand-written example | the acceptance command finds no `read_bytes(os.path.join(HUB_AGENTS` in the test file |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-orchestration/checks/HUB-TLG-002.py
```

## 4. Rollback

`tests/test_agent_compiler.py` is untracked prior work of this tree; its pre-item bytes are saved by
the parent at `.rollback/HUB-TLG-002-test_agent_compiler.py.bak` before the dispatch.

## 5. Risks

| id | Risk | Severity (CRITICAL / HIGH / MEDIUM / LOW) | Owner |
|---|---|---|---|
| R1 | An assertion weakened to make the test pass | HIGH | cs-agent-security-auditor (verdict) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-16 | Issued |
