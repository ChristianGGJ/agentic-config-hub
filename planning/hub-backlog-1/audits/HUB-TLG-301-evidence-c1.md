# HUB-TLG-301 - parent verification evidence

```json
{
 "item": "HUB-TLG-301",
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
 "num_turns": 38,
 "cost_usd": 0.635921,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/agent_compiler.py",
  "tests/test_agent_compiler.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-backlog-1/audits/HUB-TLG-301-report.md",
  "planning/hub-backlog-1/audits/HUB-TLG-301-run.jsonl",
  "planning/hub-backlog-1/audits/HUB-TLG-301-run.stderr",
  "planning/hub-backlog-1/audits/HUB-TLG-301-snap-before.json",
  "planning/hub-backlog-1/baseline/test_approval_binding.py",
  "planning/hub-backlog-1/baseline/test_gate_conformance.py",
  "planning/hub-backlog-1/baseline/test_mcp_servers.py",
  "planning/hub-backlog-1/checks/HUB-TLG-302.py",
  "planning/hub-backlog-1/checks/HUB-TLG-303.py",
  "planning/hub-backlog-1/specs/HUB-TLG-302.md",
  "planning/hub-backlog-1/specs/HUB-TLG-303.md"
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
part A: PASS
  lf -> crlf checkout: first compile 0; --check 0 drift []; compile 0 codes [], tree unchanged True
part B: PASS
  crlf -> lf checkout: first compile 0; --check 0 drift []; compile 0 codes [], tree unchanged True
part C: PASS
  baseline-compiled (raw hashes), same checkout: baseline compile 0; fixed compile 0 codes []; --check 0 drift []
  baseline-compiled (raw hashes), after an LF checkout: baseline compile 0; fixed compile 0 codes []; --check 0 drift []
part D: PASS
  binary asset copied byte for byte: True; --check after a CRLF checkout 0 drift []
part E: PASS
  hand edit: exit 1 codes ['E-OUTPUT-FOREIGN'] kept True
part F: PASS
  report folder as a junction: exit 1 codes ['E-OUTPUT-FOREIGN']; files behind it unchanged True
part G: PASS
  source skill folder as a junction: exit 1 codes ['E-SKILL-MISSING'] (expected a refusal)
  junction inside a source skill: exit 0, named in a warning or error True, its content copied False
part H: PASS
  compiler suite exit 0: OK
  tests 172 now / 163 baseline; assertions 515 now / 495 baseline
  suite against the control compiler exit 0: OK
  suite against the baseline compiler exit 1: FAILED (failures=7)
part I: PASS
  script contract exit 0
HUB-TLG-301: PASS
```
