# HUB-TLG-104 - parent verification evidence

```json
{
 "item": "HUB-TLG-104",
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
 "cost_usd": 0.2663126,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/script_contract_linter.py",
  "scripts/validate_repo.py",
  "tests/test_script_contract_linter.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-report.md",
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-TLG-104-snap-before.json",
  "planning/hub-tooling-fixes/manifest.md"
 ],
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
  neg_never_instantiated.py -> ['C2'] (C2 expected: True) ok
  neg_plain_class.py -> ['C2'] (C2 expected: True) ok
  sub_dotted.py -> [] (C2 expected: False) ok
  sub_from_import.py -> [] (C2 expected: False) ok
  sub_nested.py -> [] (C2 expected: False) ok
  sub_two_levels.py -> [] (C2 expected: False) ok
part B: PASS
  C2 findings over 34 skill script folders: 0 (expected 0; 14 at baseline, all subclasses)
  the three gate tools of agentic-system-architect lint exit 0 errors 0 (expected 0 errors)
part C: PASS
  validate_repo script contract: 108 files, 97 errors
  direct linter over scripts, mcp_servers, tests and 34 skill script folders: 108 files, 97 errors
  validate_repo exit 1 (a FAIL is expected while the Q-1 findings stand)
part D: PASS
  linter suite exit 0: OK
  tests 17 now / 11 baseline; assertions 17 now / 11 baseline
  suite against the control linter exit 0: OK
  suite against the baseline linter exit 1: FAILED (failures=4)
part E: PASS
  script contract of the linter and validate_repo exit 0 errors 0 (expected 0 errors)
HUB-TLG-104: PASS
```
