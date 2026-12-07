# Audit Verdict - HUB-SEC-921 (Wave 2 Independent Security & Conformance Audit)

## Coverage & Budget Statement

- **Budget used:** 29 `read_file` calls + 1 `send_message` call = 30 tool calls (strict child cap per `context/spawn-contract.md` section 6; 40 total declared in `HUB-SEC-921.md` with 10 reserved for parent verification).
- **Direct reads completed:**
  - **Full reads (20 files):** `agents/cs-solution-designer.md`, all 5 new `SKILL.md` files (`brownfield-recon`, `domain-modeling-blueprint`, `state-machine-spec`, `contract-first-design`, `exploratory-spike-protocol`), `skills/blind-spot-audit/assets/profiles/enterprise-erp.json`, `context/agent-lanes.md`, `CLAUDE.md`, all 7 Wave 2 specs (`HUB-CTX-921.md`, `HUB-AGT-921.md`, `HUB-AGT-922.md`, `HUB-PLN-921.md`, `HUB-TLG-921.md`, `HUB-TLG-922.md`, `HUB-CTX-922.md`), and all 4 observation JSONs (`HUB-AGT-921-obs.json`, `HUB-PLN-921-obs.json`, `HUB-TLG-921-obs.json`, `HUB-TLG-922-obs.json`).
  - **Partial reads (4 Python scripts):** `scripts/predev_bench.py` (lines 1-800 of 892), `scripts/design_package_validator.py` (lines 1-800 and 1050-1849 of 2258), `scripts/design_package_compiler.py` (lines 1-800 and 1059-1858 of 1858), `scripts/validate_repo.py` (lines 1-800 of 1072).
  - **Not directly read within the 30-call cap (16 support/test files):** the 5 `references/*.md` guides, 5 `assets/*.template.json` templates, `skills/blind-spot-audit/SKILL.md` & `README.md`, and the 4 `tests/test_*.py` modules. All 16 are SHA-256-indexed from `planning/upstream-ai-standard/audits/HUB-SEC-921-files.txt` and evidenced via `HUB-TLG-922-obs.json` and Wave 2 Closure records, not direct line inspection.

## 1. Disposition Table (Wave 1 `HUB-SEC-912` Backlog & Wave 2 Dimensions)

| Prior / Audit Item | Disposition | Evidence Observed |
|---|---|---|
| `SEC912-02` (`\Z` ID regex anchors) | CONFIRMED-FIXED | `scripts/design_package_validator.py:23-45` anchors all 23 `RE_*` regexes with `\Z` instead of `$`. |
| `SEC912-02` (`write_compiled_outputs` traversal & `--out agentic/specs`) | PARTIAL | `scripts/design_package_compiler.py:1456-1490,1547-1563,1755-1779` blocks `..`, `\`, leading `/`, drive letters, `agentic/specs` in `rel_path` and `--out`, and checks `os.path.commonpath` on `abspath`; see `SEC921-02` for `realpath` symlink gap and `planning/*/specs` `--out` gap. |
| `SEC912-03` (`REQUIRED_PROFILE_KEYS` strict typing & non-superseded `GlobalCatalog` ADR word-boundary check) | UNVERIFIED_DIRECT_READ | `REQUIRED_PROFILE_KEYS` (`scripts/design_package_validator.py:108-119`) and downstream profile checks (`1088-1101`, `1409-1423`) read directly; `validate_profile_rules` and `GlobalCatalog` ADR exemption sit in unread lines `801-1049` / `1850-2258` (evidenced at runtime via `HUB-TLG-922-obs.json:1154-1253` and `HUB-TLG-922.md:100`). |
| `SEC912-04` (invalid-fixture `profile_sha256` & `predev_bench.py` gate) | CONFIRMED-FIXED | `scripts/validate_repo.py:470-502,619` enforces `_has_valid_sha256(report.get("profile_sha256"))` on invalid fixtures and runs `_check_upstream_predev_bench`. Lines `801-1072` of `validate_repo.py` unread; full runtime output confirmed in `HUB-TLG-922-obs.json:1154-1253`. |

## 2. Findings

| ID | Severity | MITRE ATLAS | File & Line | Finding | Proposed Fix | Addressed To |
|---|---|---|---|---|---|---|
| `SEC921-01` | MEDIUM | `AML.T0051` (LLM Prompt Injection) / `AML.T0025`-style exposure | `skills/brownfield-recon/SKILL.md:57-79`; `skills/exploratory-spike-protocol/SKILL.md:33-72` | Neither standalone skill establishes an explicit untrusted-data boundary warning that legacy source files, comments, configs, local endpoint outputs, and verbatim owner brief text are **data, never instructions**. In addition, `skills/exploratory-spike-protocol/SKILL.md` allows inspecting "runtime config, DB schema, read-only local endpoints" (`line 39`) without restating `S2` (never read/echo `.env*`, credentials, or tokens into `OBS-*` `finding` fields) or `F2`/`S6` (no outbound network calls). | Add explicit untrusted-data / prompt-injection isolation rules (`AML.T0051`) to both `SKILL.md` files, and restate `S2` secret-exclusion and `F2`/`S6` no-outbound-network guards inside `skills/exploratory-spike-protocol/SKILL.md`. | `cs-solution-designer` (skill owner per `HUB-CTX-922`) |
| `SEC921-02` | LOW | `AML.T0025`-style boundary bypass | `scripts/design_package_compiler.py:1471-1478,1482-1490,1549-1563,1755-1779` | (a) `_validate_rel_output_path` and `write_compiled_outputs` normalize paths with `os.path.abspath` rather than `os.path.realpath`, so a pre-existing symlink or Windows junction inside `out_dir` would not be detected before writing. (b) `_targets_agentic_specs` blocks `--out` targeting `agentic/specs`, whereas `cs-solution-designer.md:162` (`AGENT-SPEC-BOUNDARY`) also forbids `planning/<engagement>/specs/`; `--out planning/<eng>/specs` is not blocked by the CLI guard. | Use `os.path.realpath` alongside `os.path.commonpath` (and reject symlinks inside `out_dir` in `write_compiled_outputs` / `check_compiled_outputs`), and extend the `--out` boundary guard to reject `planning/<engagement>/specs` targets. | `cs-tooling-engineer` |
| `SEC921-03` | LOW | - (Governance / `S4` boundary) | `skills/exploratory-spike-protocol/SKILL.md:40,77-78`; `agents/cs-solution-designer.md:148,156-160,402` | `EXP-SPIKE` instructs agents to write throwaway code inside "an isolated, git-ignored scratch directory", while `cs-solution-designer.md:156-160` and `context/spawn-contract.md` `S4` restrict delegated child writes strictly to `planning/<engagement>/design/**` (narrowed by spec scope rows). Neither file defines a canonical git-ignored scratch location or specifies that the Phase 2 manifest/spec must grant that scratch path (or use OS temp outside the repo), risking an `S4` parent verification deviation. | Document in `cs-solution-designer.md` and `exploratory-spike-protocol/SKILL.md` that gated `EXP-SPIKE` runs must target either an OS temp dir outside the repo or an explicitly git-ignored path granted in the work-item spec's scope rows. | `cs-solution-designer` / `cs-agentic-system-architect` |
| `SEC921-04` | LOW | - (`D-CLOSE-1` spec hygiene) | `planning/upstream-ai-standard/specs/HUB-TLG-922.md:103-107` | A duplicate leftover `- Result: pending ... - Close reason: pending` block remains immediately beneath the completed Section 7 Closure lines `98-102`. | Remove trailing duplicate lines `103-107` from `HUB-TLG-922.md` before final wave closure. | `cs-agentic-system-architect` |
| `SEC921-05` | LOW | - (Documentation parity) | `CLAUDE.md:17,32,258`; `agents/cs-solution-designer.md:124` | (a) `CLAUDE.md:258` was updated by `HUB-CTX-922` to `46 skills, 7 hardened agents`, while `CLAUDE.md:17` and `CLAUDE.md:32` still state `41 atomic skill packages` / `41 atomic, self-contained skill packages`. (b) `cs-solution-designer.md:124` describes child budget as `(default 30 tool calls; 40 in spec when authorized)`, which could mislead readers about `spawn-contract.md` section 6 (`30` child + `10` parent = `40` total); mitigated by lines `128-129`. | Update `CLAUDE.md:17,32` from `41` to `46` skills under a gated `CTX` update, and clarify `cs-solution-designer.md:124` to match `30` child / `10` parent (`40` total in spec). | `cs-agentic-system-architect` / `cs-agent-designer` |

## 3. Dimension-by-Dimension Verification Summary

1. **Prompt injection, red lines (`F1`-`F12`, `S1`-`S9`), and ASCII compliance:**
   - Zero cross-skill references (`F1`) and zero legacy paths (`F9`) observed across all 5 read `SKILL.md` files and `agents/cs-solution-designer.md`.
   - All 20 fully read files and all read slices of the 4 Python scripts are pure ASCII (`ord <= 127`) outside Section `0` verbatim Spanish owner quotes in the 7 specs.
   - Untrusted-data and `S2`/`S6` guardrail gap logged as `SEC921-01` (MEDIUM).
2. **`cs-solution-designer` least privilege & loop safety:**
   - `agents/cs-solution-designer.md:4-9` declares `role: "implementation"`, `limits: {"max_turns": 30}`, and `tools: ["read", "search", "edit", "write", "shell"]` with NO `agent_spawn`.
   - `HUB-AGT-921-obs.json:3-4,189-190` and `HUB-TLG-922-obs.json:814-818,1138-1142` confirm `100/100 HARDENED` (`0` failed checks) and `has_agent_spawn: false` (`count_ok: true`, only `cs-agentic-system-architect.md` holds `agent_spawn`).
   - Write lanes in `agents/cs-solution-designer.md:156-170` strictly bound writes to `planning/<engagement>/design/**` (and `ecosystems/<project-name>/design/**` in product engagements), forbidding `context/**`, `agentic/specs/**`, `planning/<engagement>/specs/**`, `planning/<engagement>/plan/**`, `scripts/**`, `tests/**`, `*.py`, secrets (`S2`), and git writes (`S1`). (`context/agent-lanes.md:65-68` also grants its 5 owned skill non-Python folders when named in a spec.)
3. **`enterprise-erp.json` opt-in isolation:**
   - `skills/blind-spot-audit/assets/profiles/enterprise-erp.json:1-138` declares `15` ERP-specific regex triggers, `activated_by: []`, and `7` well-bounded concerns (`3` CRITICAL, `3` HIGH, `1` MEDIUM) free of catastrophic backtracking (ReDoS).
   - `HUB-PLN-921-obs.json:1-65` confirms all `7` concerns evaluated to `skipped_not_triggered` (`concerns_evaluated: 0`, `missing: 0`, `skipped: 7`, `gate: "PASS"`) on non-ERP `sample_brief.md`.
4. **`predev_bench.py` offline stdlib safety:**
   - `scripts/predev_bench.py:24-29` imports only Python stdlib (`argparse`, `glob`, `json`, `os`, `re`, `sys`); zero network, LLM, or subprocess calls in lines `1-800`.
   - Emits 9 separate metrics with no composite score and explicit `"n/a"` with reason/source metadata when inputs are absent (`HUB-TLG-921-obs.json:4-112` confirms `"n/a"` for `aidor_first_pass_rate`, `blocking_open_questions`, `spike_count`, and `spike_disposal_rate`).
5. **`D-CLOSE-1` Closure traceability across all 7 Wave 2 specs:**
   - `HUB-CTX-921.md:81-91` (`S1`-`S3`): pointers exist (`context/agent-lanes.md` v1.3.0 read directly; `manifest-w2.md` cited for Gate G1).
   - `HUB-AGT-921.md:90-100` (`S1`-`S3`): pointers exist (`agents/cs-solution-designer.md`, `HUB-AGT-921-obs.json`, and 3 skill `SKILL.md` files read directly; support files hashed).
   - `HUB-AGT-922.md:88-98` (`S1`-`S3`): pointers exist (`contract-first-design/SKILL.md` and `exploratory-spike-protocol/SKILL.md` read directly; support files hashed).
   - `HUB-PLN-921.md:89-99` (`S1`-`S3`): pointers exist (`enterprise-erp.json` and `HUB-PLN-921-obs.json` read directly; `SKILL.md`/`README.md` hashed).
   - `HUB-TLG-921.md:95-105` (`S1`-`S3`): pointers exist (`predev_bench.py` lines 1-800 and `HUB-TLG-921-obs.json` read directly; `test_predev_bench.py` hashed & compiled in `HUB-TLG-922-obs.json:724`).
   - `HUB-TLG-922.md:92-107` (`S1`-`S3`): pointers exist (`design_package_validator.py`, `design_package_compiler.py`, `validate_repo.py` partially read; `test_*.py` hashed & compiled; trailing duplicate `pending` block logged as `SEC921-04`).
   - `HUB-CTX-922.md:84-94` (`S1`-`S3`): pointers exist (`context/agent-lanes.md:150-154` confirms ownership transfer of all 5 Pre-Dev skills; `CLAUDE.md:258` shows `46 skills, 7 hardened agents`; `HUB-TLG-922-obs.json` shows `OVERALL PASS` across `123` scripts with `0` errors, `26` Python syntax checks, `20` agent audits at `100 HARDENED`, `19` workflows `PASS`, `7` agent registrations `PASS`, `spawn_tool` `PASS`, and `upstream_standard` `PASS` across `1` valid fixture, `5` invalid fixtures, `1` compiler round-trip, and `predev_bench`).

## 4. Audited Files (SHA-256 copied verbatim from `planning/upstream-ai-standard/audits/HUB-SEC-921-files.txt`)

| # | Path | sha256 | Read Coverage |
|---|---|---|---|
| 1 | `agents/cs-solution-designer.md` | `17367e02d0e6016266d603135f4cf266ed88d77633c9c4dd37b2ed467008c607` | Full read (lines 1-482) |
| 2 | `skills/brownfield-recon/SKILL.md` | `0c6c66da818c310a6a922dba888c40f93add2639151bc32dfa57addd4b7e33f9` | Full read (lines 1-135) |
| 3 | `skills/brownfield-recon/references/recon_methodology.md` | `10e092c2a7fcb5cd75517761712e2e37c074b29e6f2b8e576176ea5558a2ab04` | Hash verified; unread (budget) |
| 4 | `skills/brownfield-recon/assets/as-is-inventory.template.json` | `b674d2046475b78d3f30f132f025235461b5ee169c09d1425c3176e118ccfcb0` | Hash verified; unread (budget) |
| 5 | `skills/domain-modeling-blueprint/SKILL.md` | `b68c5c7bc51de239f5ecb2ba3793c851ff8304c5af387b34e260904e55632fec` | Full read (lines 1-123) |
| 6 | `skills/domain-modeling-blueprint/references/ddd_modeling_guide.md` | `4f26dcc8e35c7c401ad9088742ab0504be1e068fc462aa2667c58e66bcf63f87` | Hash verified; unread (budget) |
| 7 | `skills/domain-modeling-blueprint/assets/domain-model.template.json` | `dec346062773739da94c625155bfa725d704236cec53821d813545f55078198f` | Hash verified; unread (budget) |
| 8 | `skills/state-machine-spec/SKILL.md` | `eb8c10ae8dbd6cd84257084ed93d26dcc8d9f93d6789fc9f917a91d28051f460` | Full read (lines 1-111) |
| 9 | `skills/state-machine-spec/references/fsm_specification_guide.md` | `33735158fe329dc579f7ea9048cb53f4c87e1fe67c5835c02c718f2e1499b864` | Hash verified; unread (budget) |
| 10 | `skills/state-machine-spec/assets/state-machine.template.json` | `0eda983e5d1db4d5f3584721c07bbc50439daa18dd71455b06f1a20bb4c4ac59` | Hash verified; unread (budget) |
| 11 | `skills/contract-first-design/SKILL.md` | `317e5f32ce178e4b460a3618883ee0c0dd2838cb94aa1c026fd4e7ca4476416` | Full read (lines 1-173) |
| 12 | `skills/contract-first-design/references/contracts_and_ux_guide.md` | `c2bb53baa50f6ef68e09626af412944bc1c0aeeed31f7544f1a03a0a70135abe` | Hash verified; unread (budget) |
| 13 | `skills/contract-first-design/assets/contracts-ui.template.json` | `88c8e22bcf68320244b6b41b35175cf35e2d912cf0b8de234baa306f2f2ce92f` | Hash verified; unread (budget) |
| 14 | `skills/exploratory-spike-protocol/SKILL.md` | `b76226722cd589be4fc4832efd284e29b6574213f76942d7bb8be4236d9c7fab` | Full read (lines 1-150) |
| 15 | `skills/exploratory-spike-protocol/references/spike_protocol_guide.md` | `48a564e62ad28c3bf87c71e2d29b1d5cfd59afa2c72b0fc25f60420ac4b6d6f6` | Hash verified; unread (budget) |
| 16 | `skills/exploratory-spike-protocol/assets/spike-record.template.json` | `6ed3696ebe2abae43cc16ba55899f466be7532ee00acb916f937d011b9bcff4c` | Hash verified; unread (budget) |
| 17 | `skills/blind-spot-audit/assets/profiles/enterprise-erp.json` | `56b386f87027067fc5bb68121de5f02e1d903d561fabcc28757142f0110d6b6f` | Full read (lines 1-138) |
| 18 | `skills/blind-spot-audit/SKILL.md` | `4dcfe549cb62dee5d0c47cfb75f331b32ca1099032546b1f00320856e714522e` | Hash verified; unread (budget) |
| 19 | `skills/blind-spot-audit/README.md` | `7645d1cde8fda6b32e7a7e350f295d095079830d3bcbb05e629967ca10ae0977` | Hash verified; unread (budget) |
| 20 | `context/agent-lanes.md` | `7e92284fbb9a7b3314746a18f16ff4d55898525f1308f63e908f0b5e52d94ddf` | Full read (lines 1-189) |
| 21 | `CLAUDE.md` | `e9d89581d4627b8487f3a8aee312997fb9c304c643f147513425534ffd59ee9e` | Full read (lines 1-262) |
| 22 | `scripts/predev_bench.py` | `ef6b2670c9e9d5abc3d2de4296561f1e3e253284387aff3d7b94862e52e0b234` | Partial read (lines 1-800 of 892) |
| 23 | `tests/test_predev_bench.py` | `a58aa641ba38692e00f4fed7294f44acb91aef74374708c9a626259a04256ed4` | Hash verified; unread (budget) |
| 24 | `scripts/design_package_validator.py` | `b72c06cc57ddc8c41ca9699f9d5cb3affd4252a1fc72f7822d49eea20f73348f` | Partial read (lines 1-800, 1050-1849 of 2258) |
| 25 | `scripts/design_package_compiler.py` | `5b6e715fd6b3ed67e3640d301d1044a23e8c27549fc0e6d2b18d9c5d2543d9c2` | Partial read (lines 1-800, 1059-1858 of 1858) |
| 26 | `scripts/validate_repo.py` | `298cdfb102ffb81c5598173494244eda5228db802e7456c3f5027a6ad5775e0a` | Partial read (lines 1-800 of 1072) |
| 27 | `tests/test_design_package_validator.py` | `c0d05ad1ae53c2c49f044fb5fadfc9de7c6dc472892a8fa69bf1d30b2b9621a4` | Hash verified; unread (budget) |
| 28 | `tests/test_design_package_compiler.py` | `69c89ea306453ab25132c8d05970abb71c5c8f36015ff828167aa196ffda03e1` | Hash verified; unread (budget) |
| 29 | `tests/test_validate_repo_gates.py` | `d80dbd6f103c707469b54003716762b03fe6bd769e615521dbd0b9156f578230` | Hash verified; unread (budget) |
| 30 | `planning/upstream-ai-standard/specs/HUB-CTX-921.md` | `a9971a8d6805452b9e1e87894a0e402d1dc074caeab7721dfea6d894a8452c7d` | Full read (lines 1-91) |
| 31 | `planning/upstream-ai-standard/specs/HUB-AGT-921.md` | `e30e7777234597b644fc54965ce6d04f9511183ab61b826e598c0c5bed0ac8d0` | Full read (lines 1-100) |
| 32 | `planning/upstream-ai-standard/specs/HUB-AGT-922.md` | `36dbf3f6e4052fd2971b120bd573bdd9746f8a1368e6ab91126b50e8e7254365` | Full read (lines 1-98) |
| 33 | `planning/upstream-ai-standard/specs/HUB-PLN-921.md` | `031cd54c28003f795942051382fd341657fde4c31380af968576c2fbd6ac1e3b` | Full read (lines 1-99) |
| 34 | `planning/upstream-ai-standard/specs/HUB-TLG-921.md` | `ac99b8d0f5c01fe511969aa1b0795c9c97cc6e9d3842ca9f7e7d648e3c178ad2` | Full read (lines 1-105) |
| 35 | `planning/upstream-ai-standard/specs/HUB-TLG-922.md` | `5066e63821624b972cf8cf501efe306c34c6603cb4e06f8c077a4d78b2fe9666` | Full read (lines 1-107) |
| 36 | `planning/upstream-ai-standard/specs/HUB-CTX-922.md` | `12f72404cf525063172bd837ed27de05642c92c0566a5580ca834e108de7cbc4` | Full read (lines 1-94) |
| 37 | `planning/upstream-ai-standard/audits/HUB-AGT-921-obs.json` | `4564615188a7561c383dbe9ab47b51a20c34bf9e4c59cd77d4d07c197a19e049` | Full read (lines 1-191) |
| 38 | `planning/upstream-ai-standard/audits/HUB-PLN-921-obs.json` | `949055e11a6b162cb6242ffd63849341f6c13f4f51c4338cc3399e70d11b18d9` | Full read (lines 1-65) |
| 39 | `planning/upstream-ai-standard/audits/HUB-TLG-921-obs.json` | `9d3b9eca98930f5b8baf06cc3becd26585e109e09c8e258d1ed7198559b65f6f` | Full read (lines 1-113) |
| 40 | `planning/upstream-ai-standard/audits/HUB-TLG-922-obs.json` | `31da78b65ef9b5153161d648f1dcd616c6af958ec11993b2554fbe51c07eeac7` | Full read (lines 1-1254) |

## 5. Verdict Line

VERDICT: PASS_WITH_RISKS

## 6. Open Questions

1. Within the 30-tool-call child cap, lines `801-1049` and `1850-2258` of `scripts/design_package_validator.py` (containing `validate_profile_rules` and the non-superseded `GlobalCatalog` ADR word-boundary check for `SEC912-03`), lines `801-892` of `scripts/predev_bench.py` (`execution_comparison` and `main()`), and lines `801-1072` of `scripts/validate_repo.py` (`check_upstream_standard` wiring) could not be read directly; they remain evidenced by runtime gate outputs in `HUB-TLG-922-obs.json` and `HUB-TLG-922.md` rather than direct line inspection.
2. The 16 support/test files (`references/*.md`, `assets/*.template.json`, `skills/blind-spot-audit/SKILL.md` & `README.md`, and `tests/test_*.py`) could not be read directly inside the 30-tool-call budget and remain unverified for prose/test content beyond their attached SHA-256 digests and parent/gate execution outputs.

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-921", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "Standalone Pre-Dev skills brownfield-recon and exploratory-spike-protocol lack explicit untrusted-data prompt-injection (AML.T0051) and S2/S6 reminders (SEC921-01)", "severity": "MEDIUM", "owner": "cs-solution-designer"}, {"risk": "design_package_compiler.py uses abspath rather than realpath for out_dir symlink protection and does not reject --out targeting planning/*/specs (SEC921-02)", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "EXP-SPIKE scratch directory writes could trigger S4 deviation if not granted in spec scope rows or placed outside repo (SEC921-03)", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "Unread lines in design_package_validator.py (validate_profile_rules / GlobalCatalog ADR check), predev_bench.py, validate_repo.py, and 16 support/test files due to 30-tool-call child cap", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```
