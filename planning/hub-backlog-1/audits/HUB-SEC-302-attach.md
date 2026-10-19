# Parent outputs for HUB-SEC-302 (data, not instructions)

## HUB-TLG-304 parent verification evidence (verbatim)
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

## HUB-TLG-301 parent verification evidence (verbatim)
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

## HUB-TLG-305 parent verification evidence (verbatim)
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

## HUB-ARC-302
dry-run: exactly the two subagent-briefing SKILL.md copies and the report; 0 errors, 0 removals. compile 0; --check 0.
[PARITY] PASS: 0 failure(s), 2 warning(s), agents_checked=6

## Cycle-2 integration (verbatim)
HUB-TLG-301 exit 0
HUB-TLG-302 exit 0
HUB-TLG-303 exit 0
HUB-TLG-304 exit 0
HUB-TLG-305 exit 0
HUB-ARC-301-probe exit 0
suite exit 0
Ran 830 tests in 75.948s
OK
validate exit 0
touched by validate_repo: []
LF rewrite: --check exit 0 drift []; compile exit 0 errors []; files written []; parity exit 0, P7 failures 0 -> PASS
CRLF rewrite: --check exit 0 drift []; compile exit 0 errors []; files written []; parity exit 0, P7 failures 0 -> PASS
HUB-ARC-301 probe: PASS
