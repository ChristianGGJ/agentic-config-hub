Cycle 2 of HUB-TLG-110 is done: the acceptance command passes (exit 0) and every part A–H is PASS.

**1. Summary.** `scripts/agent_compiler.py` now refuses every link or junction on any target path, with `E-OUTPUT-FOREIGN`. That covers SEC102-01 and SEC102-02, on top of the SEC101-07 and SEC101-08 fixes from cycle 1.
- **`is_link()`:** a new helper that treats a path as linked if `os.path.islink` or `os.path.isjunction` says so, or if its real path differs from its plain path (case-normalised). The last test needs no `isjunction`, so a junction pointing inside the root is caught on Python 3.8–3.11 too.
- **`link_reason()`:** now uses `is_link()` on every folder between the root and the target.
- **Skill folder walk:** `skill_files()` and `list_folder()` never enter a link or junction subfolder. They report it, and `guard_skills` and `plan_orphans` turn that into `E-OUTPUT-FOREIGN`. A link inside a source skill folder is skipped, so nothing behind it is read.
- **Last check in `run()`:** every write and removal target is checked again before anything is committed.
- **Tests:** I added 5 tests to `tests/test_agent_compiler.py` (163 now, against 158 at the cycle-2 baseline; assertions 495, against 477).
  - **Cases covered:** a junction below a skill folder, one removed along with its skill, one pointing inside the root with and without `isjunction`, a link in a source skill folder, and `is_link` itself.
  - **Real junctions:** they use `mklink /J` through the existing `make_link` helper, which skips the test if the link can't be created.

**2. Files written** (sha256 computed with `sha256sum`, not typed by hand)
- `scripts/agent_compiler.py` — `5b1f9cb8b4edc74deac566e0f8f9669bc84f07ea77a0354a9ff18f91b415e757`
- `tests/test_agent_compiler.py` — `9d7805f1edc09a7e5e1ec114e4a9fcb06454b67589701e05367c4ea724fe19bf`

**3. Checks run** (a pass is exit 0)
- `py -B planning/hub-tooling-fixes/checks/HUB-TLG-110.py`: exit 0. I confirmed it with an `&&` guard, since the shell blocked `echo $?`.
- `py -B -m unittest tests.test_agent_compiler`: 163 tests, OK, exit 0 (not captured directly). I did not run the full `unittest` suite, because siblings may have unfinished work.
- `py -B scripts/script_contract_linter.py scripts/agent_compiler.py tests/test_agent_compiler.py --strict`: 0 errors, 0 warnings, RESULT PASS, exit 0 (not captured directly).

**4. Acceptance:** A1 to A8 are all PASS.
- A3 and A8 confirm the defects are real: parts A, B, F and G each fail against their baseline compilers.
- A4 also covers HUB-TLG-102's acceptance, which exits 0.

**5. Deviations:** none. I wrote only the two granted files and never ran the compiler against the hub root.

**6. Open risks**
- LOW, `cs-tooling-engineer`: a link to a single file inside an output folder is skipped when listing and never followed. Writing replaces the link itself, and removal deletes only the link.
- LOW, `cs-tooling-engineer`: the `--report` path can lie outside the root, so the final link check leaves it out. It was never covered by the root-based checks.

**7. Awaiting a human order:** none. I ran no git writes.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-110", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/agent_compiler.py", "sha256": "5b1f9cb8b4edc74deac566e0f8f9669bc84f07ea77a0354a9ff18f91b415e757"}, {"path": "tests/test_agent_compiler.py", "sha256": "9d7805f1edc09a7e5e1ec114e4a9fcb06454b67589701e05367c4ea724fe19bf"}], "checks_run": [{"command": "py -B planning/hub-tooling-fixes/checks/HUB-TLG-110.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B -m unittest tests.test_agent_compiler", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py scripts/agent_compiler.py tests/test_agent_compiler.py --strict", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "A link to a single file inside an output folder is skipped when listing and never followed; writing replaces the link itself and removal deletes only the link", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "A --report path outside the root is not covered by the root-based link checks", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```