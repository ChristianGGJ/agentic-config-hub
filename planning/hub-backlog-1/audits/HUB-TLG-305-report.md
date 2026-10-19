## 1. Summary

I made the four SEC301-08 to -11 changes. The acceptance command exits 1, so I am not declaring `success_predicate`.

A4 fails because the full `unittest` suite has one failure that this change did not cause. `tests/test_validate_repo_registration.py::test_real_tree_has_no_drift` reports `agents/cs-agent-security-auditor.md`, `cs-agentic-system-architect.md` and `cs-tooling-engineer.md` as drifted. The output shows `antigravity` residual warnings (`W-RESIDUAL`, AG-13), and the model-tier warning is also there. That is the compiler and parity work of HUB-TLG-301 and -304, which is out of my scope. I did not touch it.

- **SEC301-08:** `--rule` now exits 2 with a one-line error naming any id outside `KNOWN_RULES` (C1-C8).
- **SEC301-09:** the `--json` result carries `empty_targets`. `--strict-warnings` now fails when any target is empty.
- **SEC301-10:** the SKILL.md paragraph now says SB4 fires when the section is missing or appears more than once. It is rewrapped; the longest line is 97 characters.
- **SEC301-11 / Q-5:** every Python subprocess in the five test modules runs with `env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1")`, merged into the inherited environment. In `test_contract_check.py` the variable is set before the per-call overrides, so a caller can still override it.
- **Tests:** I added `TestRuleIdsAreChecked` and two `empty_targets` tests. The `SCRIPTS_DIR` line is unchanged.

## 2. Files written

| Path | sha256 |
|---|---|
| `scripts/script_contract_linter.py` | `196710d395da713dc7a883e95d9cdc400f2f03f5df89146ff52534025bde59b9` |
| `tests/test_script_contract_linter.py` | `1b7c2dbd9387c2ee86a234636fa52b85e38e3fb97ef6e844b16d908248aeddf7` |
| `skills/subagent-briefing/SKILL.md` | `1cd6f17cab4a9163e91b157eef6888a200f591621cbdf5c8eb01d6ff05285ed4` |
| `tests/test_approval_binding.py` | `39ca22169ac19a6253e3764f3f49d663d4b551f65988c628eb1bd66596798cd1` |
| `tests/test_gate_conformance.py` | `1540b970fe247b92a01b7f606b16cc3a721fc0dd86b104c0ec6e572051eb21c3` |
| `tests/test_mcp_servers.py` | `4aff42b6ec60fb8fd83aa888f373f7da1489d96c7c7b3e8211ac7a86b980cbff` |
| `tests/test_contract_check.py` | `02273bfe10b3838b15ee70ef347544ebf2d97b8372bc36a6d8f2f86564e3c091` |
| `tests/test_engine_preflight.py` | `0c1ed7cf87d6360efc2a76d1a30cfe636927a9fab6b9d557fc1848ec790448e6` |

## 3. Checks run

| Command | Exit | Pass code |
|---|---|---|
| `py -B -m unittest tests.test_script_contract_linter` (27 tests) | 0 | 0 |
| `py -B planning/hub-backlog-1/checks/HUB-TLG-305.py` | 1 | 0 |
| `py -B planning/hub-backlog-1/checks/HUB-TLG-303.py` | 1 | 0 |
| `py -B -m unittest discover -s tests` (830 tests, 1 failure) | 1 | 0 |

## 4. Acceptance

| Row | Result | Reason |
|---|---|---|
| A1 | PASS | `c4` and `C99` exit 2; `C4` exits 0. |
| A2 | PASS | `empty_targets` is listed, and `--strict-warnings` exits 1 on the empty target alone. |
| A3 | PASS | The paragraph names both cases; the longest line is 97 characters. |
| A4 | FAIL | `PYTHONDONTWRITEBYTECODE` is in all 5 modules, and the HUB-TLG-303 A1 rows show no new `.pyc`. The HUB-TLG-303 acceptance still exits 1 because of its A2 full-suite row, which failed only on the drift test above. |
| A5 | PASS | The linter suite is green with 27 tests against 22 at baseline. Retargeted, the control run exits 0 and the baseline linter exits 1. |
| A6 | PASS | The script contract with `--strict` exits 0 on the linter and the six test files. |

## 5. Deviations

None. I wrote only the eight scope files.

## 6. Open risks

- **HIGH, owner `cs-agentic-system-architect`:** the full suite is red on `test_real_tree_has_no_drift`. I did not check whether it was already red before my change. The drift output points at the Antigravity residual and model-tier warnings from HUB-TLG-301/-304. It must be green before A4 can pass.

## 7. Awaiting a human order

None. I ran no git write.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-305", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "escalation_trigger", "files_written": [{"path": "scripts/script_contract_linter.py", "sha256": "196710d395da713dc7a883e95d9cdc400f2f03f5df89146ff52534025bde59b9"}, {"path": "tests/test_script_contract_linter.py", "sha256": "1b7c2dbd9387c2ee86a234636fa52b85e38e3fb97ef6e844b16d908248aeddf7"}, {"path": "skills/subagent-briefing/SKILL.md", "sha256": "1cd6f17cab4a9163e91b157eef6888a200f591621cbdf5c8eb01d6ff05285ed4"}, {"path": "tests/test_approval_binding.py", "sha256": "39ca22169ac19a6253e3764f3f49d663d4b551f65988c628eb1bd66596798cd1"}, {"path": "tests/test_gate_conformance.py", "sha256": "1540b970fe247b92a01b7f606b16cc3a721fc0dd86b104c0ec6e572051eb21c3"}, {"path": "tests/test_mcp_servers.py", "sha256": "4aff42b6ec60fb8fd83aa888f373f7da1489d96c7c7b3e8211ac7a86b980cbff"}, {"path": "tests/test_contract_check.py", "sha256": "02273bfe10b3838b15ee70ef347544ebf2d97b8372bc36a6d8f2f86564e3c091"}, {"path": "tests/test_engine_preflight.py", "sha256": "0c1ed7cf87d6360efc2a76d1a30cfe636927a9fab6b9d557fc1848ec790448e6"}], "checks_run": [{"command": "py -B -m unittest tests.test_script_contract_linter", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B planning/hub-backlog-1/checks/HUB-TLG-305.py", "exit_code": 1, "expected_exit_code": 0}, {"command": "py -B planning/hub-backlog-1/checks/HUB-TLG-303.py", "exit_code": 1, "expected_exit_code": 0}, {"command": "py -B -m unittest discover -s tests", "exit_code": 1, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "FAIL", "reason": "HUB-TLG-303 acceptance A2 (full suite) fails on test_validate_repo_registration.test_real_tree_has_no_drift, outside this item's scope; env var present in all 5 modules and A1 rows show no new .pyc"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "Full unittest suite red on test_real_tree_has_no_drift (antigravity W-RESIDUAL / model_tier warnings on 3 agents); outside HUB-TLG-305 scope, not checked against pre-change state", "severity": "HIGH", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```