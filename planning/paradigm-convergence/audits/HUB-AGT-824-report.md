HUB-AGT-824: both scope rows are written, but A4 fails, so I declared escalation_trigger rather than success_predicate.

Changes:
- templates/work-item-spec.md, section 3 Observation row: names its runner, `child` or `parent (dispatch)`, with `exempt:` kept. sha256 882c280c4f157e0595cff6b95242d0915789c3913e2f141222009c5bc21257bd.
- agents/cs-tooling-engineer.md, success_predicate row: now says "when the spec assigns the observation to the child". It keeps checks_run and D-OBS-1, drops the old wording, and adds that a parent (dispatch) observation does not wait on the child. sha256 f4baecea06c03e0271f357b0ac4caa6b2563b46c93742bec373cd153eca7abab.

Check: `py -B planning/paradigm-convergence/checks/HUB-AGT-824.py --child` exited 1 (pass is 0).
- A1 PASS, A2 PASS, A3 PASS.
- A4 FAIL: HUB-AGT-821 exits 0, HUB-AGT-822 exits 0, HUB-AGT-823 exits 1.
- A5 skipped in --child mode (D-ESC-1).

Cause of the A4 failure: `HUB-AGT-823.py --child` fails two of its own rows, both because of this spec.
- Its A4 compares template sections 0-6 byte for byte, and section 3 is inside that range.
- Its A6 (SEC822-06) rejects `child` and `parent (dispatch)` as backticked ordinary words, while this spec's A1 requires exactly those two backticked tokens.

I did not edit the check scripts or the baseline, because they are outside my scope rows. The 823 baseline or the 823 A4/A6 rules need updating to allow the new row. Deviations: none. No git writes.

Envelope:
{"envelope_version": "1.0", "work_item": "HUB-AGT-824", "producer": "cs-agent-designer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "escalation_trigger", "files_written": [{"path": "templates/work-item-spec.md", "sha256": "882c280c4f157e0595cff6b95242d0915789c3913e2f141222009c5bc21257bd"}, {"path": "agents/cs-tooling-engineer.md", "sha256": "f4baecea06c03e0271f357b0ac4caa6b2563b46c93742bec373cd153eca7abab"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-AGT-824.py --child", "exit_code": 1, "expected_exit_code": 0}, {"command": "py -B planning/paradigm-convergence/checks/HUB-AGT-823.py --child", "exit_code": 1, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "FAIL", "reason": "HUB-AGT-823 --child exits 1: its A4 (template sections 0-6 byte for byte) and A6 (backticked ordinary words child, parent (dispatch)) conflict with this spec's required section 3 row"}, {"row": "A5", "result": "NOT_APPLICABLE", "reason": "parent only, after HUB-ARC-827; --child skips it (D-ESC-1)"}], "deviations": [], "open_risks": [{"risk": "HUB-AGT-823 check rows A4 and A6 contradict HUB-AGT-824 A1; the baseline or the 823 check needs updating", "severity": "HIGH", "owner": "cs-agentic-system-architect"}, {"risk": "tooling engineer row not yet observed in a dispatch", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}