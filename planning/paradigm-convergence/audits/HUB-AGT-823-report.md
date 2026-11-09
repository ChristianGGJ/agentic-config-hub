HUB-AGT-823 Phase 4 done. All 3 scope rows edited. `py -B planning/paradigm-convergence/checks/HUB-AGT-823.py --child` exits 0 (A1-A7 PASS, A8 skipped in child mode). The parent must still run the full check after HUB-ARC-825.

Summary of the edits:
- Auditor Output Contract, item 3: the `NOT PROVIDED` sentence now says the parent fills the hash from its before-snapshot in `audits/<item>-evidence.md`, never in the stored verdict, which stays verbatim (D-HASH-1).
- Auditor Output Contract: a new paragraph after item 5 says that in a wave's final verdict the auditor reads section 7 of every spec of the wave and rules on each row. A missing or unsupported row is a finding (D-CLOSE-1).
- Tooling engineer `success_predicate` row: it now says that when the spec names an observation, the child runs it on the real input itself and lists it in `checks_run`. Without that entry it does not declare `success_predicate` (D-OBS-1).
- Template section 7, first sentence: it now reads "Filled at `done` (acceptance passed on the parent's re-run), before the wave's final verdict, which reads it; not at issue." Nothing else in the template changed.

My first A2 wording failed because the check wants section 7, final verdict and D-CLOSE-1 in one sentence. I merged them into one sentence and the check passed.

Files written (sha256):
- agents/cs-agent-security-auditor.md 8ec472794991fea8c1d209506ea6c72017742d3fc4b650fb701ea308f0609968
- agents/cs-tooling-engineer.md c951a6eccc249f2c0b9144396f4e6501ae511d7a2505e4ce2ee5859d8f0f9d41
- templates/work-item-spec.md 95292e942f55f688269e763fba1b2ce47c1a1038a4fcf2f6bb89b6a0cad7df49

Checks run:
- `py -B planning/paradigm-convergence/checks/HUB-AGT-823.py --child`: exit 0, pass is 0. Its A5 runs loop_auditor on both agents (0, 0) and checks frontmatters, non-ASCII lines and the W1/W2 clauses. Its A7 re-runs the HUB-AGT-821 and HUB-AGT-822 checks, both 0.
- The earlier run with the A2 failure exited 1. I counted that as one attempt at that check, then fixed it.

Acceptance: A1-A7 PASS. A8 is NOT_APPLICABLE because the parent runs it after HUB-ARC-825, as the spec says.

Deviations: none. Open risks: none. Nothing is awaiting a human order; I made no git writes.

```json
{"envelope_version": "1.0", "work_item": "HUB-AGT-823", "producer": "cs-agent-designer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "agents/cs-agent-security-auditor.md", "sha256": "8ec472794991fea8c1d209506ea6c72017742d3fc4b650fb701ea308f0609968"}, {"path": "agents/cs-tooling-engineer.md", "sha256": "c951a6eccc249f2c0b9144396f4e6501ae511d7a2505e4ce2ee5859d8f0f9d41"}, {"path": "templates/work-item-spec.md", "sha256": "95292e942f55f688269e763fba1b2ce47c1a1038a4fcf2f6bb89b6a0cad7df49"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-AGT-823.py --child", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "NOT_APPLICABLE", "reason": "parent-only row, run after HUB-ARC-825 recompiles the registration (D-ESC-1)"}], "deviations": [], "open_risks": [], "awaiting_human_order": []}
```