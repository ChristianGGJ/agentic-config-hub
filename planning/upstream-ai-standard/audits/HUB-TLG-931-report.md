# HUB-TLG-931 Phase 4 Handoff Report (`cs-tooling-engineer`)

## 1. Summary

Completed Phase 4 implementation for `HUB-TLG-931` across the four granted files only:

- **`skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`**: Added `--mode` with choices `("standard", "pre-dev-studio", "pre-dev-pack")` (default `"standard"`). Preserved 100% backwards-compatibility for `"standard"` (12 files; `--json` continues emitting `created`, `root`, `dry_run` and now adds `mode`). Added `PREDEV_MODE_ASSETS` rendering the 5 Pre-Dev asset templates (`predev-charter-template.md`, `predev-solution-designer-template.md`, `predev-business-analyst-template.md`, `predev-workflow-template.md`, `predev-design-readme-template.md`) into `context/predev-charter.md`, `design/README.md`, `agents/solution-designer.md` + `workflows/idea-to-design-package.md` (`pre-dev-studio`), and `agents/business-analyst-agent.md` + `workflows/pre-us-design-loop.md` (`pre-dev-pack`). Extended `--pillars` cleanly with `design` in Pre-Dev modes while keeping `standard` pillar validation strict, kept `--force` byte-for-byte preservation for `MANIFEST.md`/`HANDOFF.md`, and updated docstrings and `--help` in pure stdlib / pure ASCII.
- **`scripts/design_package_compiler.py`** (`SEC921-02`): Added `_is_symlink_or_junction` (checking `os.path.islink`, `stat.S_ISLNK`, and Windows `st_reparse_tag` for `IO_REPARSE_TAG_MOUNT_POINT` / `IO_REPARSE_TAG_SYMLINK`) and updated `_validate_rel_output_path`, `write_compiled_outputs`, and `check_compiled_outputs` to resolve `out_dir` (`os.path.realpath`) alongside `os.path.commonpath` and reject symlinks, Windows NTFS junctions, or `realpath` mismatches on segments inside `out_dir` while tolerating symlinks/junctions above `out_dir`. Added clean `ValueError` handling (`E-OUTPUT-UNSAFE`, exit `2`) in `main()`. Extended `_targets_agentic_specs` to also check `os.path.realpath(out_dir)` and reject explicit `--out` targeting `planning/<engagement>/specs` (`planning`, `<any>`, `specs`) alongside `agentic/specs` with `AGENT-SPEC-BOUNDARY` and exit `2`.
- **`tests/test_ecosystem_scaffolder.py`**: Added unit tests covering `--mode` (`standard`, `pre-dev-studio`, `pre-dev-pack`, invalid mode exit `1`), `--dry-run --json`, real temp scaffolds, template parity, pure ASCII, zero `../../` or legacy path leaks, `loop_auditor.py >= 90` on both Pre-Dev agents, `hitl_gate_validator.py` `PASS` on both Pre-Dev workflows, `--pillars` filtering, and `--force` owner-file preservation.
- **`tests/test_design_package_compiler.py`**: Added `SEC921-02` unit tests covering `--out planning/<engagement>/specs` exit `2` (`AGENT-SPEC-BOUNDARY`) vs safe `planning/<engagement>/design-packages/DP-1`, symlink/Windows junction rejection inside `out_dir` (both external and internal link targets) in `write_compiled_outputs`, `check_compiled_outputs`, and CLI `--check`/`compile` without writing bytes, and allowing symlinks/junctions above `out_dir`.

## 2. Files written

- `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py` (`sha256`: `01d067d49415f144bb0f50364db6ed133d1f5347d8086c14eadb76e4927e2b8a`)
- `scripts/design_package_compiler.py` (`sha256`: `5879e6c8377f7f1d9c9c8f2eb55f8b588a9078f15df3610e2971a966cb94a98a`)
- `tests/test_ecosystem_scaffolder.py` (`sha256`: `b9d04aa7b8a5e5c75a969e70dd33842d89f4e57462c55ada5bf1f0bf8e39cb5c`)
- `tests/test_design_package_compiler.py` (`sha256`: `4087fae96da3caefd1de42528757307fbfa49705e76b38151dc1eee0d657fb03`)

## 3. Checks run

1. Acceptance command (`py -m unittest tests.test_ecosystem_scaffolder tests.test_design_package_compiler; if ($LASTEXITCODE -eq 0) { py scripts/script_contract_linter.py skills/agentic-system-architect/scripts/ecosystem_scaffolder.py scripts/design_package_compiler.py tests/test_ecosystem_scaffolder.py tests/test_design_package_compiler.py --strict }`):
   - `unittest`: `Ran 32 tests in 6.790s` -> `OK` (exit `0`, expected `0`).
   - `script_contract_linter.py --strict` on the 4 scope files: `Files: 4   Errors: 0   Warnings: 0   RESULT: PASS` (exit `0`, expected `0`).
2. Real OS-temp scratch observation (`pre-dev-studio` and `pre-dev-pack` scaffolded in `C:\Users\Chris\AppData\Local\Temp\hub-tlg-931-obs-kkmwxl6b`, audited with `loop_auditor.py --min-score 90 --json` and `hitl_gate_validator.py --json`, then deleted):
   - Exit `0` (expected `0`), `temp_cleaned: true`.
   - `pre-dev-studio`: `scaffolder_exit: 0` (16 files), `agents/solution-designer.md` -> `loop_auditor_exit: 0`, `score: 100`, `grade: "HARDENED"`, `failed_checks: 0`; `workflows/idea-to-design-package.md` -> `hitl_gate_validator_exit: 0`, `steps: 11`, `result: "PASS"`, `violations: []`.
   - `pre-dev-pack`: `scaffolder_exit: 0` (16 files), `agents/business-analyst-agent.md` -> `loop_auditor_exit: 0`, `score: 100`, `grade: "HARDENED"`, `failed_checks: 0`; `workflows/pre-us-design-loop.md` -> `hitl_gate_validator_exit: 0`, `steps: 11`, `result: "PASS"`, `violations: []`.

Observation summary record (for parent storage at `planning/upstream-ai-standard/audits/HUB-TLG-931-obs.json`):

```text
{
  "temp_root": "C:\\Users\\Chris\\AppData\\Local\\Temp\\hub-tlg-931-obs-kkmwxl6b",
  "temp_cleaned": true,
  "runs": {
    "pre-dev-studio": {
      "scaffolder_exit": 0,
      "mode": "pre-dev-studio",
      "created_count": 16,
      "created": [
        "README.md", "MANIFEST.md", "HANDOFF.md",
        "context/README.md", "context/architecture.md", "context/boundaries.md", "context/glossary.md",
        "skills/example-skill/SKILL.md", "agents/example-agent.md", "workflows/example-workflow.md",
        "context/operating-envelope.md", "context/work-classes.md",
        "context/predev-charter.md", "agents/solution-designer.md",
        "workflows/idea-to-design-package.md", "design/README.md"
      ],
      "loop_auditor_exit": 0,
      "loop_auditor_summary": {"agent": "agents/solution-designer.md", "score": 100, "grade": "HARDENED", "failed_checks": 0},
      "hitl_gate_validator_exit": 0,
      "hitl_gate_validator": {"workflow": "obs-pre-dev-studio-predev-workflow", "steps": 11, "result": "PASS", "violations": []}
    },
    "pre-dev-pack": {
      "scaffolder_exit": 0,
      "mode": "pre-dev-pack",
      "created_count": 16,
      "created": [
        "README.md", "MANIFEST.md", "HANDOFF.md",
        "context/README.md", "context/architecture.md", "context/boundaries.md", "context/glossary.md",
        "skills/example-skill/SKILL.md", "agents/example-agent.md", "workflows/example-workflow.md",
        "context/operating-envelope.md", "context/work-classes.md",
        "context/predev-charter.md", "agents/business-analyst-agent.md",
        "workflows/pre-us-design-loop.md", "design/README.md"
      ],
      "loop_auditor_exit": 0,
      "loop_auditor_summary": {"agent": "agents/business-analyst-agent.md", "score": 100, "grade": "HARDENED", "failed_checks": 0},
      "hitl_gate_validator_exit": 0,
      "hitl_gate_validator": {"workflow": "obs-pre-dev-pack-predev-workflow", "steps": 11, "result": "PASS", "violations": []}
    }
  }
}
```

3. Additional repository-wide checks run:
   - `py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict`: `Files: 58   Errors: 0   Warnings: 0   RESULT: PASS` (exit `0`, expected `0`).
   - `py scripts/script_contract_linter.py skills/agentic-system-architect/scripts/ecosystem_scaffolder.py --strict`: `Files: 1   Errors: 0   Warnings: 0   RESULT: PASS` (exit `0`, expected `0`).
   - `py -m unittest discover -s tests`: `Ran 980 tests in 113.157s` -> `FAILED (failures=1)` (exit `1`; expected `0`). 979 tests passed; the sole failure was pre-existing `test_validate_repo_registration.RegistrationTests.test_real_tree_has_no_drift` due to `antigravity` `model_tier` collapse / `W-RESIDUAL` registration drift on untouched `agents/cs-agent-designer.md`, `agents/cs-agent-security-auditor.md`, `agents/cs-agentic-system-architect.md`, and `agents/cs-solution-designer.md` (`agents/cs-tooling-engineer.md` passed).
   - `py scripts/validate_repo.py`: exit `1` (expected `0`). Python Script Compilation (`PASS`), Agent Loop Safety Audits (`PASS`), Workflow HITL Gate Validation (`PASS`), Script Contract (`Files: 123 Errors: 0 Warnings: 57 [PASS]`), Spawn Tool (`PASS`), and Upstream Standard (`PASS` including `predev_bench`) all passed; `REGISTRATION (agent_compiler.py --check, no drift)` failed only on the same 4 untouched `agents/*.md` files.

## 4. Acceptance

- **A1**: **PASS** - `py -m unittest tests.test_ecosystem_scaffolder tests.test_design_package_compiler` exited `0` (32 tests passed, covering `--mode` and `SEC921-02`).
- **A2**: **PASS** - Real OS-temp scratch scaffold (`pre-dev-studio` & `pre-dev-pack`) exited `0` with `loop_auditor` score `100` (`HARDENED`) on both agents, `hitl_gate_validator` `PASS` on both workflows, and `temp_cleaned: true`.
- **A3**: **PASS** - `py scripts/script_contract_linter.py skills/agentic-system-architect/scripts/ecosystem_scaffolder.py scripts/design_package_compiler.py tests/test_ecosystem_scaffolder.py tests/test_design_package_compiler.py --strict` exited `0` with `0` errors and `0` warnings.

## 5. Deviations

None. Only the four granted paths in Section 3 were written.

## 6. Open risks

- **Pre-existing registration drift (`LOW`, owner: `cs-agentic-system-architect`)**: `py scripts/validate_repo.py` and `test_validate_repo_registration.RegistrationTests.test_real_tree_has_no_drift` fail on `agent_compiler.py --check` for four out-of-scope agent files (`agents/cs-agent-designer.md`, `agents/cs-agent-security-auditor.md`, `agents/cs-agentic-system-architect.md`, `agents/cs-solution-designer.md`) due to `antigravity` `model_tier` mapping / `W-RESIDUAL` drift. None of those files are in the `HUB-TLG-931` grant.
- **File symlink vs. directory junction on Windows without Developer Mode (`LOW`, owner: `cs-tooling-engineer`)**: On Windows, `tests/test_design_package_compiler.py` exercises real NTFS directory junctions (`mklink /J`) inside and above `out_dir` without requiring elevated privileges; real file symlinks (`os.symlink`) share the same `_is_symlink_or_junction` / `os.path.realpath` guard in `_validate_rel_output_path` and `check_compiled_outputs` and run via `os.symlink` on POSIX hosts.

## 7. Awaiting a human order

- **Action:** `git add` and `git commit` of `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`, `scripts/design_package_compiler.py`, `tests/test_ecosystem_scaffolder.py`, and `tests/test_design_package_compiler.py` (never executed by this agent).
  **Rollback:** `git revert <commit>` (or before commit, `git checkout -- skills/agentic-system-architect/scripts/ecosystem_scaffolder.py scripts/design_package_compiler.py tests/test_ecosystem_scaffolder.py tests/test_design_package_compiler.py`).

```json
{
  "envelope_version": "1.0",
  "work_item": "HUB-TLG-931",
  "producer": "cs-tooling-engineer",
  "recipient": "cs-agentic-system-architect",
  "phase_reached": 4,
  "exit_condition_fired": "success_predicate",
  "files_written": [
    {
      "path": "skills/agentic-system-architect/scripts/ecosystem_scaffolder.py",
      "sha256": "01d067d49415f144bb0f50364db6ed133d1f5347d8086c14eadb76e4927e2b8a"
    },
    {
      "path": "scripts/design_package_compiler.py",
      "sha256": "5879e6c8377f7f1d9c9c8f2eb55f8b588a9078f15df3610e2971a966cb94a98a"
    },
    {
      "path": "tests/test_ecosystem_scaffolder.py",
      "sha256": "b9d04aa7b8a5e5c75a969e70dd33842d89f4e57462c55ada5bf1f0bf8e39cb5c"
    },
    {
      "path": "tests/test_design_package_compiler.py",
      "sha256": "4087fae96da3caefd1de42528757307fbfa49705e76b38151dc1eee0d657fb03"
    }
  ],
  "checks_run": [
    {
      "command": "py -m unittest tests.test_ecosystem_scaffolder tests.test_design_package_compiler",
      "exit_code": 0,
      "expected_exit_code": 0
    },
    {
      "command": "py scripts/script_contract_linter.py skills/agentic-system-architect/scripts/ecosystem_scaffolder.py scripts/design_package_compiler.py tests/test_ecosystem_scaffolder.py tests/test_design_package_compiler.py --strict",
      "exit_code": 0,
      "expected_exit_code": 0
    },
    {
      "command": "py -c \"...\" (real OS-temp scratch scaffold pre-dev-studio & pre-dev-pack + loop_auditor --min-score 90 --json + hitl_gate_validator --json + rmtree)",
      "exit_code": 0,
      "expected_exit_code": 0
    },
    {
      "command": "py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict",
      "exit_code": 0,
      "expected_exit_code": 0
    },
    {
      "command": "py scripts/script_contract_linter.py skills/agentic-system-architect/scripts/ecosystem_scaffolder.py --strict",
      "exit_code": 0,
      "expected_exit_code": 0
    }
  ],
  "dod_rows": [
    {
      "row": "A1",
      "result": "PASS"
    },
    {
      "row": "A2",
      "result": "PASS"
    },
    {
      "row": "A3",
      "result": "PASS"
    }
  ],
  "deviations": [],
  "open_risks": [
    {
      "risk": "Pre-existing registration drift in agent_compiler.py --check causes test_validate_repo_registration.RegistrationTests.test_real_tree_has_no_drift (1 of 980 tests) and validate_repo.py REGISTRATION gate to exit 1 on four untouched agents/*.md files (cs-agent-designer, cs-agent-security-auditor, cs-agentic-system-architect, cs-solution-designer); cs-tooling-engineer and all HUB-TLG-931 gates passed.",
      "severity": "LOW",
      "owner": "cs-agentic-system-architect"
    },
    {
      "risk": "Windows tests exercise real NTFS directory junctions (mklink /J) without requiring elevated symlink permissions; POSIX/symlinked file coverage uses the shared _is_symlink_or_junction and os.path.realpath guards.",
      "severity": "LOW",
      "owner": "cs-tooling-engineer"
    }
  ],
  "awaiting_human_order": [
    {
      "action": "git add and git commit of skills/agentic-system-architect/scripts/ecosystem_scaffolder.py, scripts/design_package_compiler.py, tests/test_ecosystem_scaffolder.py, and tests/test_design_package_compiler.py",
      "rollback": "git revert <commit>"
    }
  ]
}
```
