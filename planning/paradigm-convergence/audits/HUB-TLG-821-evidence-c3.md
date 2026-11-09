# HUB-TLG-821 - parent evidence

- prompt sent identical to the audited brief: True
- child tool calls (transcript tool_use entries): 11
- envelope validator exit: 0
- git unchanged: True (snap exit 0)
- touched files: planning/paradigm-convergence/audits/HUB-TLG-821-report-c3.md, planning/paradigm-convergence/audits/HUB-TLG-821-snap-before-c3.json, planning/paradigm-convergence/baseline-w2/SHA256SUMS, planning/paradigm-convergence/baseline-w2/agents/cs-tooling-engineer.md, planning/paradigm-convergence/checks/HUB-AGT-821.py, planning/paradigm-convergence/checks/HUB-AGT-822.py, planning/paradigm-convergence/manifest-w2.md, planning/paradigm-convergence/specs/HUB-AGT-821.md, planning/paradigm-convergence/specs/HUB-AGT-822.md, scripts/friction_bench.py, tests/test_friction_bench.py
- touched outside scope: none
- acceptance `py planning/paradigm-convergence/checks/HUB-TLG-821.py` exit: 0
- RESULT: PASS

## Envelope validator

```
VERDICT: PASS (0 finding(s))
```

## Acceptance re-run

```
A1 PASS - scripts/friction_bench.py exists; --help exit 0 and names --json
A2 PASS - known engagement measured exactly, bold/backtick/quote/fallback included (exit 0; got {"child_turns": 15, "cost_usd": 1.5, "decisions": 2, "dispatches": 3, "duration_s": 3.0, "escalations": 1, "items_without_verdict": 1, "remediation_cycles": 1, "verdicts": {"FAIL": 2, "PASS": 2, "PASS_WITH_RISKS": 2}, "verdicts_unclassified": 1})
A3 PASS - an engagement with no artifacts reports every metric n/a, never 0
A4 PASS - no composite score anywhere in the output
A9 PASS - a run file without a result line is listed under skipped (SEC821-03)
A5 PASS - every metric moves up when artifacts are added and down when removed
A10 PASS - a requested engagement that does not exist exits 2 (SEC821-11; got 2)
A6 PASS - real corpus: exit 0, 15 measured, ASCII True, verdict counts equal the independent oracle on every engagement (no mismatch)
A7 PASS - tests green (0); script contract --strict, zero findings (0, 0)
A8 PASS - full suite green (0)
RESULT: PASS
```
