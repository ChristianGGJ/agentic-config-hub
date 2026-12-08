# Audit Verdict - HUB-SEC-943 (Wave 4.2 Hub Backport & D-CLOSE-1)

- **Auditor:** `cs-agent-security-auditor`
- **Work item:** `HUB-SEC-943` (`planning/upstream-ai-standard/specs/HUB-SEC-943.md`)
- **Work class:** `L` (Phase 1 DISCOVERY, read-only, zero writes)
- **Tool calls used:** `30 / 30` (read-only `read_file` + final `send_message`)

## Coverage & Scope Verification

- **Files read in full (100% line coverage):**
  - All `12` attached files in `planning/upstream-ai-standard/audits/HUB-SEC-943-files.txt`:
    - `standards/upstream-agentic-standard/conformance/schemas/profile.schema.json` (`1-31`)
    - `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json` (`1-44`)
    - `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json` (`1-419`)
    - `scripts/design_package_validator.py` (`1-2308`)
    - `scripts/design_package_compiler.py` (`1-2069`)
    - `scripts/predev_bench.py` (`1-930`)
    - `tests/test_design_package_validator.py` (`1-754`)
    - `tests/test_design_package_compiler.py` (`1-904`)
    - `tests/test_predev_bench.py` (`1-433`)
    - `planning/upstream-ai-standard/specs/HUB-ARC-943.md` (`1-87`)
    - `planning/upstream-ai-standard/specs/HUB-TLG-943.md` (`1-111`)
    - `planning/upstream-ai-standard/audits/HUB-TLG-943-obs.json` (`1-50`)
  - Ground-truth/contract files also read in full: `HUB-SEC-943.md` (`1-90`), `HUB-SEC-943-files.txt` (`1-13`), `planning/upstream-ai-standard/manifest-w4.2.md` (`1-83`), `standards/upstream-agentic-standard/conformance/README.md` (`1-47`), `standards/upstream-agentic-standard/conformance/schemas/design-package.schema.json` (`1-314`), `standards/upstream-agentic-standard/conformance/schemas/domain-data-model.schema.json` (`1-109`), and `.agents/skills/adversarial-reviewer/SKILL.md` (`1-393`).
- **Execution note:** Under Defensive Isolation, this agent executed no scripts or git commands; deterministic tool results are evaluated from `HUB-TLG-943-obs.json` and parent-attached SHA-256 digests.

## 5-Dimension Summary

1. **Generic Hub conformance neutrality:** `profile.schema.json:29` validly defines optional `pbi_prose_forbidden_patterns`. `enterprise-erp.json:29-43` adds generic Clean Architecture / DDD / RBAC patterns with zero `"consede"` client literals inside `pbi_prose_forbidden_patterns` (pre-existing `description` line 4 and `/cnd/` route prefix lines 9, 27 remain). `coni-minimal-design-package.json:357-364` cleaned `AC-005.given` to `"without an active company"` and is clean under `pbi_prose_forbidden_patterns`. However, `scripts/design_package_compiler.py:535-547` retains pilot-specific CONI/CONE entity & keyword hardcoding (`F-SEC-01`), and `enterprise-erp.json:42` encodes CONI-derived PascalCase suffixes (`F-SEC-03`).
2. **Script safety & contract (`C1`-`C8`, `F1`, `F2`, `F7`):** All 3 scripts use Python 3.8+ stdlib only, pure ASCII, LF newlines, preserve Hub module docstrings/`_banner()` (`design_package_compiler.py:84-93`), and have zero LLM calls, network calls, `eval`/`exec`, or `subprocess` calls. Compiler traversal, `agentic/specs` / `planning/*/specs` block (`_targets_agentic_specs`), and symlink/NTFS-junction containment (`_validate_rel_output_path`, `write_compiled_outputs`, `check_compiled_outputs`) are intact. Validator handles `profile=None` and non-list/invalid-regex `pbi_prose_forbidden_patterns` cleanly (`design_package_validator.py:1087-1124`).
3. **Test rigor:** `test_design_package_validator.py:635-751` verifies `PBI_TECH_LEAK` across PBI ACs (`given`/`when`/`then`), `business_flows` prose (`main_steps`/`alternate_flows`), and `pbi_drafts.why` while allowing PascalCase `commands`/`domain_events` (unless caught by base `pbi_forbidden_patterns`), plus `profile=None`, missing `pbi_prose_forbidden_patterns`, and `PROFILE_VIOLATION` on invalid values. `test_design_package_compiler.py:544-685` proves `- **Origen:**`, Hub banner parity, multi-root ER Mermaid context routing, and `--check` parity. `test_predev_bench.py:385-430` proves case-insensitive `hot_spot_id`/`hs_id` deduplication scoped by `package_id` and unscoped fallback.
4. **Cross-plane isolation:** `HUB-TLG-943-obs.json` records `ecosystems_files_unchanged: 3516`, `script_contract_linter` (`Files: 6, Errors: 0, Warnings: 0, RESULT: PASS`), `unittest_summary` (`Ran 77 tests in 18.169s, OK`), `validate_repo_exit: 0` (`OVERALL (incl. script contract): PASS`), and all 6 SHA-256 digests in `HUB-TLG-943-obs.json:4-27` match `HUB-SEC-943-files.txt:5-10` byte-for-byte.
5. **D-CLOSE-1:** Section 7 `S1` closure pointers in `HUB-ARC-943.md:79-81` (`3` conformance files) and `HUB-TLG-943.md:103-105` (`3` scripts, `3` test files, `1` observation JSON) all exist and match `HUB-SEC-943-files.txt`. Minor parenthetical overclaim in `HUB-TLG-943.md:105` (`"985 full suite OK"` not evidenced in `HUB-TLG-943-obs.json`) is logged as `F-SEC-06`.

## 1. Disposition Table

| Finding ID | Prior Status | Disposition | Evidence |
|---|---|---|---|
| `N/A` | `initial` | `N/A` | Initial Phase 1 audit for `HUB-SEC-943` (0 prior `HUB-SEC-943` findings). |

## 2. Findings

| ID | Severity | File & Line / Quote | Finding | Proposed Fix | Addressed To |
|---|---|---|---|---|---|
| `F-SEC-01` | `MEDIUM` | `scripts/design_package_compiler.py:535-547` (`if "income" in blob or "invoice" in blob: if "IncomeReconciliation" in all_entity_names: ... if "expense" in blob or "disbursement" in blob: if "ExpenseReconciliation" in all_entity_names:`) | **Pilot-specific CONI/CONE coupling in Hub compiler:** `_resolve_cm_target_entity()` hardcodes Consede ERP pilot entity names (`IncomeReconciliation`, `ExpenseReconciliation`) and keywords (`income`, `invoice`, `expense`, `disbursement`), and lines `537`/`543` match `all_entity_names` even if the entity is not an `AggregateRoot`. Multi-root packages in other domains silently fall back to `aggregate_roots[0]` unless `target_entity` is manually set. (Saboteur + New Hire consensus.) | Replace hardcoded CONI/CONE literals with generic token matching comparing `context`/`relationship` words against `aggregate_roots` names (and entity `write_owner`), requiring `target_entity` only when ambiguous. | `W4.3+` / `cs-tooling-engineer` |
| `F-SEC-02` | `MEDIUM` | `scripts/design_package_compiler.py:525-533, 1238-1248`; `scripts/design_package_validator.py:408-426, 482-496, 1160-1190`; `design-package.schema.json:146-164`; `domain-data-model.schema.json:20-32` | **Unvalidated optional compiler inputs bypass `PBI_TECH_LEAK` and `ORPHAN_REFERENCE` gates:** (a) `business_flows[].origen_detail` is rendered directly into `ado-briefs/PBI-*.md` (`design_package_compiler.py:1240, 1248`) but is absent from `design-package.schema.json`, `validate_schema()`, and `validate_pbi_tech_leak()`, allowing technical tokens or embedded newlines to enter PBI briefs undetected. (b) `context_map[].target_entity` is consumed by `_resolve_cm_target_entity()` without schema definition or `ORPHAN_REFERENCE` validation, and lines `531-533` have a dead branch (`if sanitized in all_entity_names: return sanitized; return sanitized`) that emits phantom Mermaid nodes for typoed IDs. (Security Auditor + Saboteur consensus.) | Document optional `origen_detail` and `target_entity` in schemas; scan `origen_detail` (single-line) in `validate_pbi_tech_leak()`; validate `target_entity` against `entity_ids` / entity names (`ORPHAN_REFERENCE`) and remove the dead branch in `_resolve_cm_target_entity()`. | `W4.3+` / `cs-tooling-engineer` + `cs-agentic-system-architect` |
| `F-SEC-03` | `LOW` | `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json:42` (`"(?:Id\|Dto\|Entity\|Repository\|Controller\|Reconciliation\|Movement\|Confirmed\|Reversed)"`) | **CONI-shaped suffix list in generic `enterprise-erp` profile:** While `pbi_prose_forbidden_patterns` contains zero single-client literals (`consede`), the four domain suffixes `Reconciliation\|Movement\|Confirmed\|Reversed` mirror CONI's specific entities/events (`IncomeReconciliation`, `BankMovement`, `*Confirmed`, `*Reversed`) while omitting common generic ERP/C# suffixes (`Command`, `Event`, `Handler`, `Service`, `Order`, `Invoice`, `Created`, `Updated`). | Broaden or split technical vs generic-domain PascalCase suffixes in a future profile revision while verifying existing valid fixtures remain clean. | `W4.3+` / `cs-agentic-system-architect` |
| `F-SEC-04` | `LOW` | `scripts/predev_bench.py:333-371` (`dedup_key = (pkg_key, norm_hs_id)` and `hot_spot_count += len(hs)`) | **Mixed-scope telemetry deduplication edge case:** If `predev-events.jsonl` emits two events for the same `HS-*` not present in `hot_spots` — one with `package_id` and one omitting `package_id` — `seen_telemetry_hs` tracks `(pkg_key, norm_hs_id)` and `("", norm_hs_id)` separately, double-counting the question. Also, `hot_spot_count += len(hs)` does not guard against non-dict entries or duplicate `HS-*` across multiple package JSON files sharing a `package_id`. | Normalize deduplication when `pkg_key == ""` against already-seen `norm_hs_id` entries (or track `seen_unscoped_telemetry_hs`), and count valid dict `hot_spots` consistently. | `W4.3+` / `cs-tooling-engineer` |
| `F-SEC-05` | `LOW` | `scripts/design_package_validator.py:1104-1122, 1945-1999`; `tests/test_design_package_compiler.py:199` | **Early return on invalid `pbi_prose_forbidden_patterns` & test-assertion gap:** (a) Invalid `pbi_prose_forbidden_patterns` causes `validate_pbi_tech_leak()` (`1112, 1122`) to `return` early, suppressing `PBI_TECH_LEAK` diagnostics on that run, and `validate_profile_rules()` (`1945-1999`) does not validate `pbi_prose_forbidden_patterns` when called directly. (b) `test_design_package_compiler.py:199` scans compiled `ado-briefs/PBI-CONI-01.md` only with `pbi_forbidden_patterns`, not `pbi_prose_forbidden_patterns`. | Validate `pbi_prose_forbidden_patterns` in `validate_profile_rules()` as well as `validate_pbi_tech_leak()` (falling back to `compiled_base` instead of skipping `PBI_TECH_LEAK`), and also assert `pbi_prose_forbidden_patterns` on compiled `PBI-*.md` in `test_design_package_compiler.py`. | `W4.3+` / `cs-tooling-engineer` |
| `F-SEC-06` | `LOW` | `planning/upstream-ai-standard/specs/HUB-TLG-943.md:105` (`"77 target tests & 985 full suite OK"`) vs `planning/upstream-ai-standard/audits/HUB-TLG-943-obs.json:36-40` | **D-CLOSE-1 minor evidence discrepancy:** All Section 7 closure file pointers in `HUB-ARC-943.md:79-81` (`3` files) and `HUB-TLG-943.md:103-105` (`7` files) exist and match `HUB-SEC-943-files.txt`, and `HUB-TLG-943-obs.json` verifies `77` tests, `script_contract_linter` (`0` errors), `validate_repo_exit: 0`, and `3516` `ecosystems/**` files untouched. However, `HUB-TLG-943.md:105` also cites `"985 full suite OK"`, which is not recorded in `HUB-TLG-943-obs.json`. (Also `conformance/README.md:25` does not yet mention `acceptance_criteria` under `PBI_TECH_LEAK`.) | Either drop the unstored `"985 full suite"` parenthetical from `HUB-TLG-943.md:105` or attach the full-suite observation output before W4.2 final gate; update `conformance/README.md:25` in a future doc pass. | `W4.2` / `cs-agentic-system-architect` |

## 3. Audited Files

Hashes for the `12` attached files are copied verbatim from `planning/upstream-ai-standard/audits/HUB-SEC-943-files.txt` as read. The additional ground-truth schema/spec/manifest files read and ruled on without attached hashes in `HUB-SEC-943-files.txt` are listed with `NOT PROVIDED` per `D-HASH-1`.

| Path | sha256 |
|---|---|
| `standards/upstream-agentic-standard/conformance/schemas/profile.schema.json` | `dc7d6c9aa5ae6e771c53bea0ae75f8268082d3c41fe9ad6b08bd325d147c9e5c` |
| `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json` | `d21184fa178261424783f78e878bbe3efb670fafd49163d4cd452b558891e547` |
| `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json` | `c59e5db5d2ad85be41969027417edeb7b28ea0a64e56ffd3d207a134c5d4edb1` |
| `scripts/design_package_validator.py` | `6080c827b6aacce6b9a2a7716db0ce260db9211ac3b33e0ebe5050ed36817522` |
| `scripts/design_package_compiler.py` | `5e0113b71173fa709a7c4017843cea2ba8086d137713c7c79593d9df31a2053e` |
| `scripts/predev_bench.py` | `c4cbef39f3c845203cc9f014521f074fd663fb3e0e390b68b140ba361aa37a5e` |
| `tests/test_design_package_validator.py` | `5224b1e8758ad905d8e4c4f98dc5c29016a47bf1844f872e6787f16aad580e9c` |
| `tests/test_design_package_compiler.py` | `f935be7e49531a3830ac5e35f8833deb44b31414d7c87f6ef0117b2594e6269d` |
| `tests/test_predev_bench.py` | `1e01c15d63a8764e43c23af964d408db3908c155935227ea2bea309a9263d512` |
| `planning/upstream-ai-standard/specs/HUB-ARC-943.md` | `dd0f61c1262eef1ef69f45b9c4355e01cff4d29fb45823f03bc39c5faf099e5e` |
| `planning/upstream-ai-standard/specs/HUB-TLG-943.md` | `bfd82dd60e11324362ec04cd667289b9e558f1ea2fa6e17a336abc405da42738` |
| `planning/upstream-ai-standard/audits/HUB-TLG-943-obs.json` | `9f9a1921ed43bd8c7635b41887a1ca98db1d6224c4a34c8fb7ead2d2ba24daa0` |
| `standards/upstream-agentic-standard/conformance/schemas/design-package.schema.json` | `NOT PROVIDED` |
| `standards/upstream-agentic-standard/conformance/schemas/domain-data-model.schema.json` | `NOT PROVIDED` |
| `standards/upstream-agentic-standard/conformance/README.md` | `NOT PROVIDED` |
| `planning/upstream-ai-standard/manifest-w4.2.md` | `NOT PROVIDED` |

## 4. Verdict

VERDICT: PASS_WITH_RISKS

## 5. Open Questions

1. Was the `"985 full suite OK"` run cited in `HUB-TLG-943.md:105` observed separately by the orchestrator (outside `HUB-TLG-943-obs.json`), and should `HUB-TLG-943.md:105` be aligned or supplemented before W4.2 final gate?
2. Should `F-SEC-01` (generalizing `_resolve_cm_target_entity()`) and `F-SEC-02` (schema/validator coverage for `origen_detail` and `target_entity`) be queued as a follow-up Hub maintenance item before reusing `design_package_compiler.py` on a non-reconciliation multi-root domain package?

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-943", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [], "dod_rows": [{"row": "A1", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "Pilot-specific CONI/CONE entity/keyword hardcoding in Hub scripts/design_package_compiler.py _resolve_cm_target_entity() (F-SEC-01)", "severity": "MEDIUM", "owner": "cs-tooling-engineer"}, {"risk": "Optional compiler fields origen_detail and target_entity lack schema, PBI_TECH_LEAK, and ORPHAN_REFERENCE enforcement (F-SEC-02)", "severity": "MEDIUM", "owner": "cs-tooling-engineer"}, {"risk": "CONI-shaped PascalCase suffixes in enterprise-erp.json pbi_prose_forbidden_patterns (F-SEC-03)", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "Mixed package-scoped vs unscoped telemetry hot_spot_id edge case in scripts/predev_bench.py (F-SEC-04)", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "Early return on invalid pbi_prose_forbidden_patterns in validator and missing prose-pattern check in test_design_package_compiler.py (F-SEC-05)", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "HUB-TLG-943.md:105 cites 985 full-suite tests not present in HUB-TLG-943-obs.json (F-SEC-06)", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```
