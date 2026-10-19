# Handoff (H5) - hub-backlog-1, 2026-10-18

The full record (gates D-1..D-3, deviations DV-1..DV-2, every finding and its disposition) is in `manifest.md`.

## 1. Summary

The agent compiler no longer depends on how a repository was checked out: text skill files are hashed and compared
with line endings normalised (once per side), binary files byte for byte, files are copied unchanged, old reports and
journals migrate without a human step, and a real hand edit is still refused. The report, the journal and every source
skill folder pass the link check (the compiler had written the report outside the root through a junction). The
parity check P7 applies the same rule. The contract linter refuses a run that checked nothing and unknown rule ids and
reports empty targets in its JSON. The test suite leaves no byte-code cache in the tree. The hub SKILL.md of
subagent-briefing documents the mandatory empty grant section and both SB4 cases.

## 2. Gate status

| Gate | Owner's words | Record |
|---|---|---|
| 1 | "ok procede con las recomendaciones" | D-1 (Q-1 scope, Q-2 migration rule, Q-3 budget) |
| 2 | "ok procede" | D-2 (cycle 2; Q-4: fix the untracked parity check here, left uncommitted) |
| Q-5 | "ok procede" | D-3 (two more untracked test files, left uncommitted) |

## 3. Verification results

| Check | Result |
|---|---|
| The five acceptance scripts (301 with parts A-N, 302, 303, 304, 305) | all exit 0 |
| Probe on the hub's real registration: LF and CRLF rewrites | `--check` clean, compile writes nothing, parity 0 P7 failures, each way |
| Full suite (830 tests) | OK; a plain run leaves no file in the tree |
| `validate_repo.py`, plain run | exit 0, every section PASS, no path touched |
| Hub registration | recompiled twice after a read dry-run (0 removals); parity PASS |
| Audits | HUB-SEC-301 FAIL (SEC301-01 HIGH, confirmed: 768 P7 failures); HUB-SEC-302 PASS |

## 4. Open items

| Item | Severity | Owner |
|---|---|---|
| Recompile `unknow` with the fixed compiler (product plane; its report migrates to normalised hashes and its parity P2 passes again) | follow-up | next product item |
| SEC302-01..09 (P7 folder walk rule, test and check strength, a stale `--help` string, a short wrapped line, the probe without `--all`) | LOW | hub backlog |
| `scripts/harness_parity_check.py`, `tests/test_harness_parity_check.py`, `tests/test_contract_check.py`, `tests/test_engine_preflight.py`: fixed here, still untracked (engagement `harness-native-standards`); committing them needs their fixtures and that engagement's other files | decision | owner |

## 5. Proposed commits for the hub (NOT executed - each awaits a per-action order)

```bash
# 1. the compiler (HUB-TLG-301 r1-r2)
git add -- scripts/agent_compiler.py tests/test_agent_compiler.py
git commit -m "fix(scripts): make the agent compiler independent of line endings and check links on every path"

# 2. the contract linter (HUB-TLG-302, -305)
git add -- scripts/script_contract_linter.py tests/test_script_contract_linter.py
git commit -m "fix(scripts): refuse empty runs and unknown rule ids in the contract linter"

# 3. test hygiene (HUB-TLG-303, -305)
git add -- tests/test_approval_binding.py tests/test_gate_conformance.py tests/test_mcp_servers.py
git commit -m "test: keep byte-code caches out of the tree in subprocess tests"

# 4. the skill sentence and the registration (HUB-TLG-302, -305, HUB-ARC-301, -302)
git add -- skills/subagent-briefing/SKILL.md .claude/skills/subagent-briefing/SKILL.md .agents/skills/subagent-briefing/SKILL.md planning/hub-orchestration/compile-report.json
git commit -m "docs(skills): document the mandatory grant section and recompile the hub registration"

# 5. this engagement's record (raw transcripts, .stderr and snapshots stay out)
git add -- <planning/hub-backlog-1, explicit list generated and shown before the order>
git commit -m "docs(planning): record the hub-backlog-1 engagement"
```

Each commit ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Nothing is pushed.
