# HUB-TLG-303 - the test suite leaves no byte-code cache in the tree

| Field | Value |
|---|---|
| Work item | `HUB-TLG-303` |
| Engagement / wave | `hub-backlog-1` / W1 |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `HUB-TLG-301 (serial: it changes the compiler tests the suite runs)` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `tests/test_approval_binding.py`, `tests/test_gate_conformance.py`, `tests/test_mcp_servers.py`.
**Written by someone else:** `planning/hub-backlog-1/**` - the orchestrator.
**Out of scope:** every other test file (including the untracked `tests/test_contract_check.py`, `tests/test_engine_preflight.py` and `tests/test_harness_parity_check.py` of another engagement), every script, every other file. If the fix needs another file, stop and report it in the envelope instead of writing it.

## 2. Content

SEC103-09 (parent's finding, measured 2026-10-18 by running each module alone with a plain environment): a plain
`py -B -m unittest discover -s tests` leaves `.pyc` files in the tree because three modules start Python
subprocesses without `-B` or `PYTHONDONTWRITEBYTECODE`:

- `tests/test_approval_binding.py` and `tests/test_gate_conformance.py` leave `scripts/__pycache__/acceptance_checks`,
  `audit_feedback` and `contract_verifier`;
- `tests/test_mcp_servers.py` leaves `mcp_servers/__pycache__/base_mcp`.

No other module leaves one. Required: every Python subprocess these three modules start runs with `-B` or with
`PYTHONDONTWRITEBYTECODE=1` in its environment (merged into the inherited environment, never replacing it); nothing
else changes. Each module still passes on its own and in the full suite. Script contract C1-C8.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | each of the three modules, run alone with a plain environment, passes and leaves no new `.pyc` | `planning/hub-backlog-1/checks/HUB-TLG-303.py` A1 |
| A2 | a plain full suite run passes and leaves no new file in the tree | same script, A2 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-backlog-1/checks/HUB-TLG-303.py
```

## 4. Rollback

The three files are tracked; rollback is the owner's `git restore` of them (the parent also keeps copies under `planning/hub-backlog-1/baseline/`). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | A subprocess environment is replaced instead of extended and a test loses a variable it needs | LOW | the parent's check (each module passes alone) and HUB-SEC-301 |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
