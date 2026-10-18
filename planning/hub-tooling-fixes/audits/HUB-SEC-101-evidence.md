# HUB-SEC-101 - parent verification evidence

```json
{
 "item": "HUB-SEC-101",
 "init_tools": [
  "Glob",
  "Grep",
  "Read"
 ],
 "mcp": [],
 "model": "claude-opus-5-5",
 "num_turns": 45,
 "cost_usd": 3.1091051999999992,
 "git_unchanged": true,
 "touched_in_scope": [],
 "touched_attributed_to_parent": [
  "planning/hub-tooling-fixes/audits/HUB-SEC-101-report.md",
  "planning/hub-tooling-fixes/audits/HUB-SEC-101-run.jsonl",
  "planning/hub-tooling-fixes/audits/HUB-SEC-101-run.stderr",
  "planning/hub-tooling-fixes/audits/HUB-SEC-101-snap-before.json",
  "planning/hub-tooling-fixes/manifest.md"
 ],
 "touched_outside_scope": [],
 "envelope_exit": 1,
 "acceptance_exit": 0
}
```

## Envelope validation

```text
ENV004  success_predicate with failing checks: ['parent output read, not run by the auditor: handoff_envelope_validator.py on the HUB-TLG-102 envelope (ENV004, accepted as DV-3)', 'parent output read, not run by the auditor: python -m unittest discover -s tests at W1 close (test_real_tree_has_no_drift)']
VERDICT: FAIL (1 finding(s))
```

## Parent re-run of the acceptance command

```text
no acceptance script: audit item (spawn-contract section 7, audit items)
```
