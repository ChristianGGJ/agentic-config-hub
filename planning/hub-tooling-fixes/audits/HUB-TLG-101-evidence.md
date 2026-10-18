# HUB-TLG-101 - parent verification evidence

```json
{
 "item": "HUB-TLG-101",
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
 "num_turns": 21,
 "cost_usd": 0.3350986,
 "git_unchanged": true,
 "touched_in_scope": [
  "skills/subagent-briefing/scripts/spawn_brief_builder.py",
  "skills/subagent-briefing/scripts/spawn_prompt_auditor.py",
  "tests/test_subagent_briefing.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-tooling-fixes/audits/HUB-TLG-101-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-101-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-101-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-101-snap-before.json",
  "planning/hub-tooling-fixes/baseline/HUB-TLG-102/agent_compiler.py",
  "planning/hub-tooling-fixes/baseline/HUB-TLG-102/test_agent_compiler.py",
  "planning/hub-tooling-fixes/checks/HUB-TLG-102.py"
 ],
 "touched_outside_scope": [
  "skills/subagent-briefing/scripts/__pycache__/handoff_envelope_validator.cpython-312.pyc",
  "skills/subagent-briefing/scripts/__pycache__/spawn_brief_builder.cpython-312.pyc",
  "skills/subagent-briefing/scripts/__pycache__/spawn_prompt_auditor.cpython-312.pyc",
  "tests/__pycache__/test_subagent_briefing.cpython-312.pyc"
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
  repro 'The producer will create: `scripts/new_t' -> findings [] (expected none)
  repro 'Rows:\n\n- create: `scripts/new_tool.py`\n-' -> findings [] (expected none)
part B: PASS
  clean briefing -> [] (expected none)
  grant injected under the section -> ['SB11', 'SB12'] (expected SB12)
  section deleted -> ['SB4'] (expected SB4)
part C: PASS
  quoted '### Granted paths' heading -> [] (expected neither SB11 nor SB12)
part D: PASS
  current suite exit 0: OK
  tests: 33 now, 32 at baseline
  assertions: 83 now, 78 at baseline
  new tests against the control scripts exit 0: OK
  new tests against the baseline scripts exit 1: FAILED (failures=2)
part E: PASS
  script contract exit 0: RESULT: PASS
HUB-TLG-101: PASS
```
