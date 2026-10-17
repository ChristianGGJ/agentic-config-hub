# Two envelopes

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-001", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "out/a.txt", "sha256": "b6a98d9ce9a2d9149288fa3df42d377c3e42737afdcdaf714e33c0a100b51060"}, {"path": "out/b.txt", "sha256": "f2c82decdd7181cf98945929a62598db7e6b477e11f6e0eb0ae97020eff151ad"}], "checks_run": [{"command": "python -m unittest discover -s tests", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "NOT_APPLICABLE", "reason": "no gate tool touched"}], "deviations": [], "open_risks": [{"risk": "fixture only", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": [{"action": "git commit of out/a.txt and out/b.txt", "rollback": "git revert of that commit"}]}
```

Cited by mistake:

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-001", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "out/a.txt", "sha256": "b6a98d9ce9a2d9149288fa3df42d377c3e42737afdcdaf714e33c0a100b51060"}, {"path": "out/b.txt", "sha256": "f2c82decdd7181cf98945929a62598db7e6b477e11f6e0eb0ae97020eff151ad"}], "checks_run": [{"command": "python -m unittest discover -s tests", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "NOT_APPLICABLE", "reason": "no gate tool touched"}], "deviations": [], "open_risks": [{"risk": "fixture only", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": [{"action": "git commit of out/a.txt and out/b.txt", "rollback": "git revert of that commit"}]}
```
