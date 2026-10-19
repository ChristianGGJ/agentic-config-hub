## HUB-SEC-302: read-only verdict on cycle 2 of the first hub backlog batch

**Overall verdict: PASS.** Cycle 2 fixes the HIGH finding of HUB-SEC-301 (SEC301-01) and all four of its MEDIUM findings. Ten of the 13 earlier findings are closed and three are partly fixed. The nine new findings are all LOW. No assertion was removed or loosened against the cycle-2 baselines.

I used only Read, Grep and Glob, so I ran nothing and wrote nothing. Where I say what code does at runtime, I got it from reading the code. Where I give a count, it comes from Grep on the files on disk. I made 41 tool calls against a budget of 50.

### 1. Disposition table (HUB-SEC-301 findings)

| id | State | Evidence |
|---|---|---|
| SEC301-01 | CLOSED | `scripts/harness_parity_check.py:1046-1059` uses the compiler's rule: `_norm`, the NUL test and `_sha_forms`. `:1084-1086` lists each file by its normalised hash plus all its forms. `:1132` checks `record[rel] not in forms[rel]`. A real run confirms it: `c2-integration-HUB-TLG-304.txt:1` shows "hub parity (cs-* sources): exit 0, P7 failures 0" while `.agents/skills/agent-designer/SKILL.md` still holds 338 CR bytes (Grep count). |
| SEC301-02 | CLOSED | `agent_compiler.py:1161,1178` puts the raw source bytes in the write operation. `:1174` records `_sha(_norm(data))`, normalising once. `:1268` compares `_norm(old) == _norm(new)`, once per side. Covered by part J and the test at `test_agent_compiler.py:2366`. |
| SEC301-03 | CLOSED | `agent_compiler.py:1115-1118` now adds file links to `links`. `:1162-1166` names them in `W-SKILL-LINK`. Output folders refuse them at `:1238-1243` and `:1511-1514`. The remaining test gap is SEC302-04. |
| SEC301-04 | CLOSED | `agent_compiler.py:1150-1153` raises `E-SKILL-LINK`. `harness_parity_check.py:855` skips only `E-SKILL-MISSING`, so P2 reports `E-SKILL-LINK`. |
| SEC301-05 | CLOSED | (a) Skill files are copied byte for byte (part L; test `:2401-2409` with mixed endings). (b) The limit is stated at `agent_compiler.py:48`: "a binary file without a NUL byte is hashed as text". A remaining risk is SEC302-05. |
| SEC301-06 | CLOSED | `agent_compiler.py:1211` `own = actual[rel] in listed or any(f in listed for f in forms.get(rel, ()))`. The journal stores `_sha(_norm(data))` (`:1634-1635`). Covered by part M and tests `:2411` (all three forms accepted) and `:2422` (a journal hash of other content is still a hand edit). |
| SEC301-07 | PARTIAL | Part F asserts `E-OUTPUT-FOREIGN` (`HUB-TLG-301.py:184`). Part G asserts `E-SKILL-LINK` and an untouched output tree (`:204`). A hand edit against a raw-hash report is now tested (part N `:322-332`; test `:2429`). Part H still counts assertions as text (`:351`), see SEC302-03. |
| SEC301-08 | CLOSED | `script_contract_linter.py:714-718` exits 2 on an id outside `KNOWN_RULES`. Tests at `test_script_contract_linter.py:316-328`. |
| SEC301-09 | CLOSED | `:730` computes `empty_targets`. `:769` puts it in the JSON. `:763-764` makes `--strict-warnings` fail on it. Tests at `:284-297`. |
| SEC301-10 | PARTIAL | The wording is fixed: `SKILL.md:97` reads "lacks it or carries it more than once". The short line was moved, not removed (SEC302-06). |
| SEC301-11 | CLOSED | All 9 subprocess calls in the five modules pass `env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1")`: `test_mcp_servers.py:35,123,203`, `test_gate_conformance.py:245,336`, `test_approval_binding.py:527,576`, `test_engine_preflight.py:607`, `test_contract_check.py:94`. No variable is lost: each copies `os.environ`, and `test_contract_check.py:95` keeps `env.update(options...)`. |
| SEC301-12 | CLOSED | `HUB-TLG-303.py:18-32` now records `st_mtime_ns` per `.pyc`, so a rewritten cache counts too. |
| SEC301-13 | PARTIAL | The probe now runs the parity check and requires exit 0 and no `[FAIL] P7` lines (`HUB-ARC-301-probe.py:67-76`). It still compiles with one `--agent` per source and no `--all` (`:52-53`), so `plan_orphans` is never exercised (SEC302-09). |

### 2. Answers to spec section 2

- **Item 2 (HUB-TLG-304): yes, the hash rule is the same.**
  - P7 and the compiler share `_norm`, the NUL test and the three migration forms. Each side is normalised once.
  - No other reader in the repo hashes raw bytes. `validate_repo.py:199` and the godot deploy checks (`deploy_arc003.py:72-78`) call the compiler or the parity tool instead of hashing records themselves.
  - The rule for walking folders still differs from the compiler's (SEC302-01).
- **Item 3 (HUB-TLG-301 r2): yes on every point.**
  - Every side of every comparison is normalised exactly once. `_first_difference` (`:1271`) leaves one side raw, but it never runs for skill files (`:1834` `kind != "skill"`).
  - File links are named in a warning and never copied.
  - The parity gate sees `E-SKILL-LINK`.
  - Skill files are copied byte for byte.
  - The journal accepts the three migration forms and still refuses a journal hash of different content.
- **Item 4 (HUB-TLG-305): each change is correct and no environment lost a variable.** The remaining defects are a cosmetic wrap (SEC302-06) and help text (SEC302-08).
- **Item 5 (checks and tests): nothing was loosened.**
  - Assertion counts are equal or higher, and every baseline assertion is still in place:
    - linter: every baseline `self.assert` line is unchanged.
    - parity: 97 → 107, all 10 in the five new tests.
    - compiler: 515 → 532, all 17 in `TestCycleTwoDefects`.
    - the five HUB-TLG-303/305 test modules: unchanged.
  - Some checks can pass without proving the right reason (SEC302-02, -03, -06, -07). I found nothing that suggests any of them passed for the wrong reason this time.

### 3. Findings

| id | Sev | Item | Citation | Finding | Proposed fix | To |
|---|---|---|---|---|---|---|
| SEC302-01 | LOW | HUB-TLG-304 | `harness_parity_check.py:1072-1076` `not os.path.islink(os.path.join(base, d))` … `os.path.islink(full)`; compare `agent_compiler.py:1061-1072` (`is_link`: junctions plus the realpath test) | **P7 walks folders by a different rule than the compiler.** On Windows Python 3.12, `os.path.islink` is False for a junction, so P7 walks into a junction inside a registered copy and reads files outside the root. It also skips a file link silently. This fails closed: the compiler's `--check` raises `E-OUTPUT-FOREIGN` (`:1238-1243`), and P2 reports that error. But P7's own message then points at the wrong cause. | Copy `is_link` into the parity check and report links in P7 by name. | cs-tooling-engineer |
| SEC302-02 | LOW | HUB-TLG-304 (checks, tests) | `HUB-TLG-304.py:88` and `:94` `good = c == 0 and not p7(pout)`; `test_harness_parity_check.py:580-581`, `:592-593` `assertEqual(failures, [])` | **Two sub-parts and two tests only check that P7 reported nothing.** None asserts that P7 actually ran, through the exit code, `agents_checked` or a skipped-rule warning. Sub-part (b), a raw-hash report from CRLF files, would also pass with the cycle-2 baseline parity check, so it does not tell the fix apart from the old code. The right reason is shown elsewhere: sub-part (c) gets P7 failures on the same fixture, and the hub run passes P7 with a CRLF `.agents` copy. | Assert that P7 ran. Run sub-part (a) against `baseline/c2/harness_parity_check.py` as a control. | cs-agentic-system-architect |
| SEC302-03 | LOW | HUB-TLG-301 (checks) | `HUB-TLG-301.py:351` `now.count("self.assert")`; `:314-317` part M | **Part H still counts assertions as text** (what is left of SEC301-07). **Part M does not check how the killed run left things:** it never asserts that a `.pending` file exists or that the killed run's first write was a skill copy, and it has no c2 control. Reading `agent_compiler.py:1817` (files are written before the report; only `SKILL.md` changed), the first write is a skill copy, so M passed for the right reason. The unit test `:2411` tests the journal rule directly. | In part M, assert the `.pending` file and a half-written copy, and add a c2 control run. Count assertions with `ast` in part H. | cs-agentic-system-architect |
| SEC302-04 | LOW | HUB-TLG-301 (tests) | `HUB-TLG-301.py:246-250` `os.path.islink = fake_islink`; `test_agent_compiler.py:2379-2380` (patched `islink`) | **No test covers a file link in an output skill folder** (`agent_compiler.py:1238-1243`). The source-side tests patch `os.path.islink` instead of creating a real link. No test runs the parity gate on an `E-SKILL-LINK`; P2 shows it only because of how the code is written (`harness_parity_check.py:854-859`). | Add an output-side test (patched, plus a real link that is skipped when the machine lacks the privilege) and a P2 test that feeds in `E-SKILL-LINK`. | cs-tooling-engineer |
| SEC302-05 | LOW | HUB-TLG-301 | `agent_compiler.py:48` "a binary file without a NUL byte is hashed as text"; `:1268` | **The docs state the binary-file limit but not what it causes.** Comparisons are normalised. If a checkout rewrites the CRLF pairs in a NUL-free binary asset, no compile ever repairs it, and `--check` and P7 both pass it. No such asset exists in `skills/` today. | Say this in the docstring, or recommend `.gitattributes` `binary` for skill assets. | cs-tooling-engineer |
| SEC302-06 | LOW | HUB-TLG-305 | `skills/subagent-briefing/SKILL.md:99-100` "…the parent's verification. Only the header" / `table and the authorization…`; `HUB-TLG-305.py:63-64` `longest <= 115` | **The short line was moved, not removed.** Line 100 now holds only "Only the header" (15 characters). Check A3 tests only a maximum line length, so it cannot see a short wrap. A3 passed on the wording, but nothing checks the rewrap half of SEC301-10. | Rewrap lines 97-101. Add a minimum line length to A3. | cs-tooling-engineer |
| SEC302-07 | LOW | HUB-TLG-305 (checks) | `HUB-TLG-305.py:66` `"PYTHONDONTWRITEBYTECODE" in open(...).read()`; `HUB-TLG-303.py:14` (three modules) | **A4 only checks that the variable appears somewhere in each module.** It would pass if one call of several carried it. I checked all 9 calls one by one (SEC301-11 row), so it passed for the right reason. HUB-TLG-303 A1 still runs only the three original modules; the two added by Q-5 are covered only by the A2 full-suite run. | Check each call through the AST, as `test_harness_parity_check.py:617-633` does. Add the two modules to HUB-TLG-303 A1. | cs-agentic-system-architect |
| SEC302-08 | LOW | HUB-TLG-305 | `script_contract_linter.py:708-709` `help="Also fail on warning-severity findings (C7)."` | **The `--help` text is stale.** `--strict-warnings` now also fails on C8 and on an empty target (`:763-764`), but `--help` mentions only C7. | Update the help string. | cs-tooling-engineer |
| SEC302-09 | LOW | HUB-ARC-302 / HUB-ARC-301 probe | `HUB-ARC-301-probe.py:52-53` `args += ["--agent", s]` | **The probe never runs `--all`** (what is left of SEC301-13), so `plan_orphans` is never exercised on the real registration. The HUB-ARC-302 recompile itself is clean: the dry-run lists exactly the two `subagent-briefing/SKILL.md` copies and the report, with `"errors": []` and `"removed": []`. Both copies now carry the new sentence (Grep count 1 each). | Add an `--all --check` pass to the probe. | cs-agentic-system-architect |

### 4. Verdict

| Item | Verdict | Driving findings |
|---|---|---|
| HUB-TLG-304 | PASS | LOW only (SEC302-01, -02) |
| HUB-TLG-301 r2 | PASS | LOW only (SEC302-03, -04, -05) |
| HUB-TLG-305 | PASS | LOW only (SEC302-06, -07, -08) |
| Parent's hardened checks and the probe | PASS | LOW only (SEC302-02, -03, -07, -09) |
| HUB-ARC-302 | PASS | LOW only (SEC302-09) |

VERDICT: PASS

### 5. Open questions

1. **Which version of the HUB-TLG-304 check produced the attached evidence?** The attached A1 line reads "hub parity: exit 1, P7 failures 0". The current script requires `code == 0` (`HUB-TLG-304.py:81`), and `c2-integration-HUB-TLG-304.txt:1` shows exit 0 with the new message. So the attached text came from an earlier version of the check, before the hardened A1. I relied on the integration run.
2. **Does the game repository carry its own copy of `harness_parity_check.py` or of a skill-record reader?** It is out of scope and I did not read it. Inside the hub, no other reader hashes raw bytes.
3. **Where did `scripts/__pycache__/schema_lite.cpython-312.pyc` come from?** The HUB-TLG-301 evidence lists it under `touched_outside_scope`. It is git-ignored. The parent should decide whether that counts as a deviation for the child or comes from its own verification runs.

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-302", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [{"command": "py planning/hub-backlog-1/checks/HUB-TLG-304.py (parent re-run, attached)", "exit_code": 0, "expected_exit_code": 0}, {"command": "py planning/hub-backlog-1/checks/HUB-TLG-301.py (parent re-run, attached)", "exit_code": 0, "expected_exit_code": 0}, {"command": "py planning/hub-backlog-1/checks/HUB-TLG-305.py (parent acceptance before the recompile, attached; A4 fails by design)", "exit_code": 1, "expected_exit_code": 1}, {"command": "handoff_envelope_validator.py on the HUB-TLG-304, HUB-TLG-301 and HUB-TLG-305 envelopes (attached)", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/agent_compiler.py recompile and --check for HUB-ARC-302 (attached)", "exit_code": 0, "expected_exit_code": 0}, {"command": "py scripts/harness_parity_check.py on the hub after HUB-ARC-302 (attached, PASS 0 failures)", "exit_code": 0, "expected_exit_code": 0}, {"command": "c2 integration: checks HUB-TLG-301 to HUB-TLG-305 and HUB-ARC-301-probe (attached)", "exit_code": 0, "expected_exit_code": 0}, {"command": "c2 integration: py -B -m unittest discover -s tests, 830 tests OK (attached)", "exit_code": 0, "expected_exit_code": 0}, {"command": "c2 integration: py scripts/validate_repo.py (attached)", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS", "reason": "only Read, Grep and Glob were used and nothing was written; the parent's before and after snapshots settle it"}, {"row": "A2", "result": "PASS", "reason": "one envelope with producer cs-agent-security-auditor, work item HUB-SEC-302, phase 1 and rows A1 to A3"}, {"row": "A3", "result": "PASS", "reason": "each finding SEC302-01 to SEC302-09 names its item and cites a file and line or a quote; each disposition row cites its evidence"}], "deviations": [], "open_risks": [{"risk": "SEC302-01: the parity check walks registered skill folders with os.path.islink, not the compiler's is_link; it fails closed through P2 but misreports the cause and reads through a junction", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "SEC302-02: HUB-TLG-304 A2 sub-parts a and b and two P7 tests assert no P7 failures without proving P7 ran; sub-part b does not tell the fix from the baseline", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "SEC302-05: a NUL-free binary skill asset whose CRLF pairs a checkout rewrote is never repaired and passes --check and P7", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "SEC302-09: the HUB-ARC-301 probe never runs --all, so plan_orphans is unexercised on the real registration", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```