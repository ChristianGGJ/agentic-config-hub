HUB-TLG-107 is done: the acceptance command `py planning/hub-tooling-fixes/checks/HUB-TLG-107.py` exits 0 with parts A to E all PASS. I did not run the full `unittest` suite, because sibling work in `tests/` may be unfinished.

**What changed**
- **C4 (ASCII output):** I replaced the 43 non-ASCII occurrences in `skill_security_auditor.py`, `ai_threat_scanner.py` and `quality_scorer.py`. The edit was byte-level, so line endings are unchanged.
- **Replacements used:**
  - `—` became `-`.
  - `×` became `x`.
  - `→` became `->`.
  - `•` became `*`.
  - Box-drawing characters became `+`, `-` and `|`.
  - Status emoji became `[OK]`, `[WARN]` and `[FAIL]`.
  - Severity emoji were dropped or became `[!]`, `[~]` and `[-]`.
- **One alignment fix:** in `print_report` of `skill_security_auditor.py` I changed the verdict line's padding to `{sym + ' ' + v:<43}`. The new status tags are wider than the old emoji, and without this the box edge would not line up.
- **C1 (`yaml` import):** each of the three files now declares `SCRIPT_CONTRACT_EXEMPT = {"C1": "<reason>"}`. `quality_scorer.py` and `skill_validator.py` fall back to their `_YamlStub`. For `openapi_to_mcp.py`, a YAML input without PyYAML already ended in a one-line error (non-zero exit, no traceback), so I made no code change there. The new test covers it by hiding `yaml` with a blocking `yaml.py` on `PYTHONPATH`.
- **Regression test:** `tests/test_skill_cli_ascii.py` runs the scripts as subprocesses. It does the following:
  - It runs `--help` under cp1252 for all 9 CLI scripts.
  - It checks the audit report and the quality-scorer text report for ASCII output.
  - It runs `openapi_to_mcp.py` on JSON input, and on YAML input without PyYAML.
  - It reads `HUB_SKILLS_DIR`, and every input lives in a fresh temp directory.
  - Against the baseline scripts it fails 5 of 5; against the current ones it passes.
- **Linter results:** the linter reports 0 errors on the scope folders, with 4 C7 warnings left. The test file passes `--strict`.

**Deviations:** none.

**Open risk:** the 4 remaining C7 warnings are low severity. The spec does not require them to reach 0.

**Awaiting a human order:** nothing. I ran no git write.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-107", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/skill-security-auditor/scripts/skill_security_auditor.py", "sha256": "c0cb4db5df0b8c5b195eb81991c218b026e5740333eadb0516427998ddc5a5c0"}, {"path": "skills/ai-security/scripts/ai_threat_scanner.py", "sha256": "4b20e96d3763938a9e70017243426bc39871cae90b80ac76cbf979c4c31cb49d"}, {"path": "skills/skill-tester/scripts/quality_scorer.py", "sha256": "b7a1e4043aaf124308c465363d239b7876220afb162e309308fb8f3060c60247"}, {"path": "skills/skill-tester/scripts/skill_validator.py", "sha256": "3e59fa9dd478600ea43ab1cfad929523088881eb9e2fec1a8c6028beec18c1ee"}, {"path": "skills/mcp-server-builder/scripts/openapi_to_mcp.py", "sha256": "4cd6dd402e8aae15de832f55edeef5c0eb27c0e2ce41d646c26f37b5af846d79"}, {"path": "tests/test_skill_cli_ascii.py", "sha256": "63813d8c52211c24b61b4aad05411b2db5a1e1107d5f7f2414fa8bed6316e549"}], "checks_run": [{"command": "py -B planning/hub-tooling-fixes/checks/HUB-TLG-107.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B tests/test_skill_cli_ascii.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py skills/skill-security-auditor/scripts skills/ai-security/scripts skills/skill-tester/scripts skills/mcp-server-builder/scripts", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py tests/test_skill_cli_ascii.py --strict", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "4 C7 warnings remain in the scope scripts; not required to reach 0 by the spec", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```