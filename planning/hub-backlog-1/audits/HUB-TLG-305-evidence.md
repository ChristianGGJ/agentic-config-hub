# HUB-TLG-305 - parent verification evidence

```json
{
 "item": "HUB-TLG-305",
 "init_tools": [
  "Bash",
  "Edit",
  "Glob",
  "Grep",
  "NotebookEdit",
  "Read",
  "Write"
 ],
 "mcp": [],
 "model": "claude-sonnet-5-5",
 "num_turns": 46,
 "cost_usd": 0.4990094999999999,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/script_contract_linter.py",
  "skills/subagent-briefing/SKILL.md",
  "tests/test_approval_binding.py",
  "tests/test_contract_check.py",
  "tests/test_engine_preflight.py",
  "tests/test_gate_conformance.py",
  "tests/test_mcp_servers.py",
  "tests/test_script_contract_linter.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-backlog-1/audits/HUB-TLG-305-report.md",
  "planning/hub-backlog-1/audits/HUB-TLG-305-run.jsonl",
  "planning/hub-backlog-1/audits/HUB-TLG-305-run.stderr",
  "planning/hub-backlog-1/audits/HUB-TLG-305-snap-before.json"
 ],
 "touched_in_concurrent_items_scope": [],
 "touched_outside_scope": [],
 "envelope_exit": 0,
 "acceptance_exit": 1
}
```

## Envelope validation

```text
VERDICT: PASS (0 finding(s))
```

## Parent re-run of the acceptance command

```text
A1 PASS - exit codes for --rule c4 / C99 / C4: {'c4': 2, 'C99': 2, 'C4': 0} (expected 2, 2, 0 or 1)
A2 PASS - empty_targets ['C:\\Users\\Chris\\AppData\\Local\\Temp\\hub-tlg-305-kl9a9qe8\\empty']; --strict-warnings exit 1 with the empty target, 0 without (expected non-zero, 0)
A3 PASS - paragraphs 1, names the duplicated case True, longest line 97 (expected <= 115)
A4 FAIL - PYTHONDONTWRITEBYTECODE in {'test_approval_binding.py': True, 'test_gate_conformance.py': True, 'test_mcp_servers.py': True, 'test_contract_check.py': True, 'test_engine_preflight.py': True}; HUB-TLG-303 acceptance exit 1
A5 PASS - linter suite exit 0; tests 27 now / 22 at the cycle-2 baseline; retargeted {'control': 0, 'baseline': 1}
A6 PASS - script contract --strict exit 0
HUB-TLG-305: FAIL
```
