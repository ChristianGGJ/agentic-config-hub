# Wave 2 Handoff - upstream-ai-standard (`GPD Pre-Dev` Hub Skills, Agent & Tooling)

| Field | Value |
|---|---|
| Engagement / wave | `upstream-ai-standard` / `W2` |
| State | `AWAITING_FINAL_GATE` (awaiting owner approval and git commits before Wave 3 Manifest) |
| Boundary compliance | `B1`-`B2` Hub development plane only; `0` writes under `ecosystems/**`; `0` agent git writes (`S1`) |
| Dispatch accounting | `8/8` dispatches used (`HUB-AGT-921`, `HUB-AGT-922`, `HUB-PLN-921`, `HUB-TLG-921`, `HUB-TLG-922`, `HUB-SEC-921` c1, `HUB-DSN-921`, `HUB-SEC-921` c2) |
| Security verdict | `VERDICT: PASS_WITH_RISKS` (`HUB-SEC-921` Cycle 2: `0` CRITICAL, `0` HIGH, `0` MEDIUM; `3` LOW deferred to Wave 3) |

---

## 1. Wave 2 Deliverables Summary

1. **`cs-solution-designer` Specialist (`HUB-AGT-921`, area `DSN`):**
   - [`agents/cs-solution-designer.md`](../../agents/cs-solution-designer.md) -- `role: "implementation"`, `limits.max_turns: 30`, no `agent_spawn` tool, `100/100 HARDENED` on `loop_auditor.py --min-score 90` ([`HUB-AGT-921-obs.json`](audits/HUB-AGT-921-obs.json)).
2. **Five Atomic Self-Contained Pre-Dev Skills (`HUB-AGT-921`, `HUB-AGT-922`, `HUB-DSN-921`):**
   - [`skills/brownfield-recon/`](../../skills/brownfield-recon/SKILL.md) -- proportional `path:line` recon, paraphrase-free `L1`/`L#` chain, blocking hot spots, `AML.T0051` untrusted-data isolation, `S2`/`F2`/`S6` guards (`skill_validator` `80.0 GOOD`).
   - [`skills/domain-modeling-blueprint/`](../../skills/domain-modeling-blueprint/SKILL.md) -- EARS, bounded contexts, ubiquitous language, single write-owner invariants, pure business PBIs.
   - [`skills/state-machine-spec/`](../../skills/state-machine-spec/SKILL.md) -- deterministic FSM transitions, guards, negative `PROHIBITED` tests, multi-FSM cascades.
   - [`skills/contract-first-design/`](../../skills/contract-first-design/SKILL.md) -- U4 REST/AsyncAPI/UX contracts, `aggregated_view_readonly`, `design_system_gap` gate (`skill_validator` `80.0 GOOD`).
   - [`skills/exploratory-spike-protocol/`](../../skills/exploratory-spike-protocol/SKILL.md) -- bounded `EXP-PROBE` vs human-gated `EXP-SPIKE`, immutable `OBS-*` ledger, `SPIKE_NOT_DISCARDED`, `AML.T0051`/`S2`/`F2`/`S6`, `S4` OS-temp or spec-granted git-ignored scratch boundary (`skill_validator` `80.0 GOOD`).
3. **`enterprise-erp` Opt-In Blind-Spot Profile (`HUB-PLN-921`):**
   - [`skills/blind-spot-audit/assets/profiles/enterprise-erp.json`](../../skills/blind-spot-audit/assets/profiles/enterprise-erp.json) (`15` ERP triggers, `7` CRITICAL/HIGH/MEDIUM concerns) + updated `SKILL.md` and `README.md`. Confirmed zero false positives on non-ERP `sample_brief.md` / `sample_plan.json` ([`HUB-PLN-921-obs.json`](audits/HUB-PLN-921-obs.json)).
4. **Offline Pre-Dev Friction Benchmark (`HUB-TLG-921`):**
   - [`scripts/predev_bench.py`](../../scripts/predev_bench.py) & [`tests/test_predev_bench.py`](../../tests/test_predev_bench.py) -- offline stdlib analyzer emitting `9` separate Pre-Dev metrics (no composite score, explicit `"n/a"`, optional `--execution-report` link); tested on real engagement files ([`HUB-TLG-921-obs.json`](audits/HUB-TLG-921-obs.json)).
5. **Wave 1 Security Hardening Backlog & Upstream Repo Gate (`HUB-TLG-922`):**
   - [`scripts/design_package_validator.py`](../../scripts/design_package_validator.py) -- `SEC912-02` `\Z` regex ID anchors; `SEC912-03` strict typing for all `10` `REQUIRED_PROFILE_KEYS` (`PROFILE_VIOLATION`) and non-superseded `GlobalCatalog` ADR word-boundary check.
   - [`scripts/design_package_compiler.py`](../../scripts/design_package_compiler.py) -- `SEC912-02` output path traversal/boundary guard (`_validate_rel_output_path`) and explicit `--out agentic/specs` block (`_targets_agentic_specs`).
   - [`scripts/validate_repo.py`](../../scripts/validate_repo.py) -- `SEC912-04` 64-hex `profile_sha256` assertion on invalid fixtures plus mandatory `scripts/predev_bench.py` gate inside `check_upstream_standard`.
   - Regression & hardening unit tests in [`tests/test_design_package_validator.py`](../../tests/test_design_package_validator.py), [`tests/test_design_package_compiler.py`](../../tests/test_design_package_compiler.py), and [`tests/test_validate_repo_gates.py`](../../tests/test_validate_repo_gates.py).
6. **Context, Counts, Compiled Outputs & Generated Docs (`HUB-CTX-921`, `HUB-CTX-922`):**
   - [`context/agent-lanes.md`](../../context/agent-lanes.md) (`v1.3.0`) -- `cs-solution-designer` (`DSN`) registered across sections `1`, `2`, `4`, `5` as permanent owner of the `5` Pre-Dev skills.
   - [`CLAUDE.md`](../../CLAUDE.md) -- skill and agent counts aligned (`46` skills on lines `17`, `32`, `258`; `7 hardened agents`).
   - Compiled mirrors under `.claude/` (`19` files), `.agents/` (`19` files), `planning/hub-orchestration/compile-report.json`, and generated docs under `docs/` (`67` modified pages, `59` total generated doc pages).

---

## 2. Verification Summary

| Check | Scope / Result | Evidence |
|---|---|---|
| `py scripts/validate_repo.py` | Exit `0` -- `OVERALL (incl. script contract): PASS` across all `7` gates (`script_contract`, `python_compilation`, `agent_audits`, `workflow_validation`, `registration`, `spawn_tool`, `upstream_standard`) | [`HUB-TLG-922-obs.json`](audits/HUB-TLG-922-obs.json) |
| `py scripts/agent_compiler.py ... --check` | Exit `0` -- `7` canonical `cs-*.md` agents, `0` errors, `0` drift | `HUB-CTX-922` |
| `py scripts/generate-docs.py --json` | Exit `0` -- `skill_pages: 46`, `agent_pages: 7`, `command_pages: 6`, `total_pages: 59` | `HUB-CTX-922` |
| `py scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ skills/*/scripts/ --strict` | Exit `0` -- `123` files, `0` errors (`0` warnings on all W1/W2 files) | `HUB-CTX-922` / `HUB-TLG-922` |
| `py -m unittest discover -s tests` | Exit `0` -- `Ran 972 tests in 105.689s OK` (ran prior to `HUB-DSN-921` doc-only skill edits) | `HUB-CTX-922` |
| `py -m unittest tests.test_validate_repo_registration tests.test_validate_repo_gates` | Exit `0` -- `Ran 44 tests in 6.641s OK` (ran after `HUB-DSN-921` and r2 recompile) | `HUB-CTX-922` r2 |
| `py skills/skill-tester/scripts/skill_validator.py ... --json` | Exit `0` -- `80.0 GOOD` (`errors: []`) on `brownfield-recon`, `contract-first-design`, `exploratory-spike-protocol` | `HUB-AGT-922` / `HUB-DSN-921` |
| `py skills/agentic-system-architect/scripts/loop_auditor.py agents/cs-solution-designer.md --min-score 90 --json` | Exit `0` -- `100/100 HARDENED` (`0` failed checks) | [`HUB-AGT-921-obs.json`](audits/HUB-AGT-921-obs.json) |
| Non-spec SHA-256 invariance after Cycle 2 verdict | `33/33` non-spec W2 artifacts match `HUB-SEC-921-c2-files.txt` (`D-HASH-1`) | Post-audit verification |

---

## 3. Audit & Carried Low-Severity Backlog (`HUB-SEC-921`)

- **Cycle 1 (`214adf04`):** [`HUB-SEC-921-verdict.md`](audits/HUB-SEC-921-verdict.md) -- `PASS_WITH_RISKS` (`1` MEDIUM `SEC921-01`, `4` LOW `SEC921-02..05`).
- **Remediations executed (`HUB-DSN-921` + `HUB-CTX-922` r2):**
  - `SEC921-01` (MEDIUM `AML.T0051`/`S2`/`F2`/`S6`): **CONFIRMED-FIXED**.
  - `SEC921-03a` (LOW `S4` scratch boundary in `exploratory-spike-protocol/SKILL.md`): **CONFIRMED-FIXED**.
  - `SEC921-04` (LOW `HUB-TLG-922.md` trailing `pending` duplicate): **CONFIRMED-FIXED**.
  - `SEC921-05a` (LOW `CLAUDE.md:17,32` count parity `41 -> 46`): **CONFIRMED-FIXED**.
  - `SEC912-03` & `SEC912-04` (Wave 1 backlog): **CONFIRMED-FIXED** on direct inspection of `design_package_validator.py`, `predev_bench.py`, and `validate_repo.py`.
- **Cycle 2 (`bf094a13`):** [`HUB-SEC-921-c2-verdict.md`](audits/HUB-SEC-921-c2-verdict.md) -- `PASS_WITH_RISKS` (`0` CRITICAL, `0` HIGH, `0` MEDIUM, `0` `D-CLOSE-1` gaps across all `8` Wave 2 specs).
- **Deferred `LOW` Backlog Carried to Wave 3 Manifest:**
  1. `SEC921-02` (`scripts/design_package_compiler.py`): replace `os.path.abspath` with `os.path.realpath` + symlink rejection inside `out_dir`, and block `--out planning/*/specs` alongside `agentic/specs`.
  2. `SEC921-03b` (`agents/cs-solution-designer.md:148,402`): align agent wording on `EXP-SPIKE` scratch writes with OS temp outside repo or spec-granted git-ignored scope rows (`S4`).
  3. `SEC921-05b` (`agents/cs-solution-designer.md:124`): clarify `(30 child tool calls; 40 total in spec incl. 10 parent verification)` before Wave 3 recompile.

---

## 4. Owner Git Commit Commands (No Agent Git Writes Executed, `S1`)

Run these PowerShell commands from repository root to commit only Wave 2 files while keeping pre-existing unrelated dirty/untracked work (`scripts/engine_preflight.py`, `scripts/harness_parity_check.py`, `planning/consede-erp-*`, `.gemini/compiled_subagents.json`, etc.) untouched:

```powershell
# Commit 1: Specialist agent, Pre-Dev skills, blind-spot profile, context & CLAUDE.md
git reset
git add `
  CLAUDE.md `
  context/agent-lanes.md `
  agents/cs-solution-designer.md `
  skills/brownfield-recon `
  skills/domain-modeling-blueprint `
  skills/state-machine-spec `
  skills/contract-first-design `
  skills/exploratory-spike-protocol `
  skills/blind-spot-audit/SKILL.md `
  skills/blind-spot-audit/README.md `
  skills/blind-spot-audit/assets/profiles/enterprise-erp.json
git commit -m "feat(pre-dev): add cs-solution-designer, 5 Pre-Dev skills, and enterprise-erp blind-spot profile"

# Commit 2: Offline benchmark, SEC912 hardening, and repo gate updates
git add `
  scripts/predev_bench.py `
  tests/test_predev_bench.py `
  scripts/design_package_validator.py `
  scripts/design_package_compiler.py `
  scripts/validate_repo.py `
  tests/test_design_package_validator.py `
  tests/test_design_package_compiler.py `
  tests/test_validate_repo_gates.py
git commit -m "feat(pre-dev): add predev_bench CLI and harden design package gates"

# Commit 3: Compiled agent/skill outputs, generated docs, and Wave 2 governance records
git add `
  .claude `
  .agents `
  planning/hub-orchestration/compile-report.json `
  docs `
  planning/upstream-ai-standard/manifest-w2.md `
  planning/upstream-ai-standard/handoff-w2.md `
  planning/upstream-ai-standard/baseline-w2 `
  planning/upstream-ai-standard/specs/HUB-CTX-921.md `
  planning/upstream-ai-standard/specs/HUB-AGT-921.md `
  planning/upstream-ai-standard/specs/HUB-AGT-922.md `
  planning/upstream-ai-standard/specs/HUB-PLN-921.md `
  planning/upstream-ai-standard/specs/HUB-TLG-921.md `
  planning/upstream-ai-standard/specs/HUB-TLG-922.md `
  planning/upstream-ai-standard/specs/HUB-CTX-922.md `
  planning/upstream-ai-standard/specs/HUB-DSN-921.md `
  planning/upstream-ai-standard/specs/HUB-SEC-921.md `
  planning/upstream-ai-standard/audits/HUB-AGT-921-* `
  planning/upstream-ai-standard/audits/HUB-AGT-922-* `
  planning/upstream-ai-standard/audits/HUB-PLN-921-* `
  planning/upstream-ai-standard/audits/HUB-TLG-921-* `
  planning/upstream-ai-standard/audits/HUB-TLG-922-* `
  planning/upstream-ai-standard/audits/HUB-DSN-921-* `
  planning/upstream-ai-standard/audits/HUB-SEC-921-*
git commit -m "docs(upstream-standard): compile W2 agents, regenerate docs, and record W2 audits"
```

Verify post-commit state:

```powershell
py scripts/validate_repo.py
```

---

## 5. Wave 3 Readiness Check

Wave 2 prerequisites for **Wave 3 (`workflows/idea-to-design-package.md`, `standards/ecosystem-standard.md`, `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`, and deferred LOW fixes `SEC921-02`/`03b`/`05b`)** are satisfied:

1. `cs-solution-designer` (`100/100 HARDENED`), compiled mirrors, and all `5` Pre-Dev skills exist in `context/agent-lanes.md` and `skills/*/`.
2. `enterprise-erp` blind-spot profile is opt-in safe inside `skills/blind-spot-audit/`.
3. `predev_bench.py`, `design_package_validator.py`, `design_package_compiler.py`, and `validate_repo.py` (`check_upstream_standard`) pass end-to-end.
4. Once the owner approves Wave 2 Final Gate and executes the commits above, the orchestrator can enter **Wave 3 Discovery -> Manifest -> Gate G1**.
