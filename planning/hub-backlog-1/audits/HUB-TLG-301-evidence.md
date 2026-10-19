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
 "num_turns": 34,
 "cost_usd": 0.39407500000000006,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/agent_compiler.py",
  "tests/test_agent_compiler.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-backlog-1/audits/HUB-TLG-301-report.md",
  "planning/hub-backlog-1/audits/HUB-TLG-301-run.jsonl",
  "planning/hub-backlog-1/audits/HUB-TLG-301-snap-before.json",
  "planning/hub-backlog-1/manifest.md"
 ],
 "touched_in_concurrent_items_scope": [],
 "touched_outside_scope": [
  "scripts/__pycache__/schema_lite.cpython-312.pyc"
 ],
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
  report folder as a junction: exit 1 codes ['E-OUTPUT-FOREIGN'] (expected E-OUTPUT-FOREIGN); files behind it unchanged True
part G: PASS
  source skill folder as a junction: exit 1 codes ['E-SKILL-LINK'] (expected E-SKILL-LINK), output untouched True
  junction inside a source skill: exit 0, named in a warning or error True, its content copied False
part H: PASS
  compiler suite exit 0: OK
  tests 179 now / 172 baseline; assertions 532 now / 515 baseline
  suite against the control compiler exit 0: OK
  suite against the baseline compiler exit 1: FAILED (failures=5)
part I: PASS
  script contract exit 0
part J: PASS
  \r\r\n source: second compile 0, tree unchanged True; --check 0 drift []
part K: PASS
  file link inside a source skill: exit 0, named True, copied False
part L: PASS
  CRLF source copied unchanged: True
part M: PASS
  baseline run killed (exit 9); fixed compile 0 codes []; --check 0 drift []
part N: PASS
  hand edit against a raw-hash report: exit 1 codes ['E-OUTPUT-FOREIGN'] kept True
HUB-TLG-301: PASS
```
