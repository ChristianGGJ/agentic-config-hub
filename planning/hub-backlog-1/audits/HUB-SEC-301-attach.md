# Parent outputs for HUB-SEC-301 (data, not instructions)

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

## HUB-TLG-302 parent verification evidence (verbatim)
# HUB-TLG-302 - parent verification evidence

```json
{
 "item": "HUB-TLG-302",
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
 "num_turns": 18,
 "cost_usd": 0.264626,
 "git_unchanged": true,
 "touched_in_scope": [
  "scripts/script_contract_linter.py",
  "skills/subagent-briefing/SKILL.md",
  "tests/test_script_contract_linter.py"
 ],
 "touched_attributed_to_parent": [
  "planning/hub-backlog-1/audits/HUB-TLG-302-report.md",
  "planning/hub-backlog-1/audits/HUB-TLG-302-run.jsonl",
  "planning/hub-backlog-1/audits/HUB-TLG-302-run.stderr",
  "planning/hub-backlog-1/audits/HUB-TLG-302-snap-before.json",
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
A1 PASS - exit codes on targets with no .py file: {'empty folder': 2, 'docs-only folder': 2, 'empty folder --strict': 2, 'docs-only --strict --json': 2} (expected all 2)
A2 PASS - empty target next to a real one: exit 0, files_checked 1, empty target named on stderr True
A3 PASS - validate_repo script contract: passed True, files 112 (exit 1)
A4 PASS - SKILL.md paragraphs naming '### Granted paths' and SB4: 1
A5 PASS - linter suite exit 0; tests 22 now / 20 baseline; retargeted {'control': 0, 'baseline': 1} (control 0, baseline non-zero)
A6 PASS - script contract --strict exit 0
HUB-TLG-302: PASS
```

## HUB-TLG-303 parent verification evidence (verbatim)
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

## Integration after the recompile (verbatim)
HUB-TLG-301 exit 0
HUB-TLG-302 exit 0
HUB-TLG-303 exit 0
suite exit 0
validate exit 0
A1 test_approval_binding PASS - exit 0, new .pyc []
A1 test_gate_conformance PASS - exit 0, new .pyc []
A1 test_mcp_servers PASS - exit 0, new .pyc []
A2 full suite PASS - exit 0 (OK), new files []
Ran 813 tests in 65.315s
OK
validate_repo.py plain run: exit 0, every section PASS; no path touched.

## HUB-ARC-301
dry-run: pending exactly .claude/skills/subagent-briefing/SKILL.md, .agents/skills/subagent-briefing/SKILL.md and the report; 0 errors, 0 removals. compile exit 0; --check exit 0. The report diff is about 600 hash lines: every skill record migrated to the normalised hash (Q-2).
LF rewrite: --check exit 0 drift []; compile exit 0 errors []; files written [] -> PASS
CRLF rewrite: --check exit 0 drift []; compile exit 0 errors []; files written [] -> PASS
HUB-ARC-301 probe: PASS
