# HUB-TLG-303 - parent verification evidence

```json
{
 "item": "HUB-TLG-303",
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
 "num_turns": 17,
 "cost_usd": 0.18908560000000002,
 "git_unchanged": true,
 "touched_in_scope": [
  "tests/test_approval_binding.py",
  "tests/test_gate_conformance.py",
  "tests/test_mcp_servers.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-backlog-1/audits/HUB-TLG-303-report.md",
  "planning/hub-backlog-1/audits/HUB-TLG-303-run.jsonl",
  "planning/hub-backlog-1/audits/HUB-TLG-303-run.stderr",
  "planning/hub-backlog-1/audits/HUB-TLG-303-snap-before.json"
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
A1 test_approval_binding PASS - exit 0, new .pyc []
A1 test_gate_conformance PASS - exit 0, new .pyc []
A1 test_mcp_servers PASS - exit 0, new .pyc []
A2 full suite FAIL - exit 1 (FAILED (failures=1)), new files []
HUB-TLG-303: FAIL
```
