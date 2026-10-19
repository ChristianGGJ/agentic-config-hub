# HUB-TLG-304 - parent verification evidence

```json
{
 "item": "HUB-TLG-304",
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
 "num_turns": 28,
 "cost_usd": 0.34633639999999993,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/harness_parity_check.py",
  "tests/test_harness_parity_check.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-backlog-1/audits/HUB-TLG-304-report.md",
  "planning/hub-backlog-1/audits/HUB-TLG-304-run.jsonl",
  "planning/hub-backlog-1/audits/HUB-TLG-304-run.stderr",
  "planning/hub-backlog-1/audits/HUB-TLG-304-snap-before.json",
  "planning/hub-backlog-1/manifest.md"
 ],
 "touched_in_concurrent_items_scope": [],
 "touched_outside_scope": [],
 "envelope_exit": 0,
 "acceptance_exit": 0
}
```

## Envelope validation

```text
VERDICT: PASS (0 finding(s))
```

## Parent re-run of the acceptance command

```text
A1 PASS - hub parity: exit 1, P7 failures 0 (expected 0)
A2 PASS - LF compile, CRLF registered copies: P7 failures 0; baseline (raw-hash) report from CRLF files: P7 failures 0; real content edit: parity exit 1, P7 failures 2 (expected a failure)
A3 PASS - parity suite exit 0; tests 37 now / 32 baseline; retargeted {'control': 0, 'baseline': 1}
A4 PASS - script contract --strict exit 0
HUB-TLG-304: PASS
```
