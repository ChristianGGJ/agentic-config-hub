# Audit Verdict: HUB-SEC-942 - Upstream AI Standard Wave 4.1 Remediation & D-CLOSE-1 (`consede-erp` Pre-Dev Pack)

**Auditor:** `cs-agent-security-auditor` (Phase 1 DISCOVERY, read-only, 29 `read_file` calls + 1 `send_message` = 30/30 tool calls, 0 writes)
**Spec:** `planning/upstream-ai-standard/specs/HUB-SEC-942.md`
**Work Class:** `L`

---

## 1. Disposition Table (`HUB-SEC-941` Findings)

| Finding ID | Prior Severity | Current Disposition | Evidence & Ruling |
|---|---|---|---|
| `SEC-941-01` | `MEDIUM` | `CONFIRMED-FIXED` | `enterprise-erp.profile.json:29-61` adds `pbi_prose_forbidden_patterns` (31 patterns including `TenantAwareEntity`, `RequireCompanyOrNotify`, `CompanyId`, `UserRef`, `IncomeReconciliation`, `ExpenseReconciliation`, `BankMovement`, `\bJWT\b`, `\b[Bb]ackend\b`); `design_package_validator.py:1083-1206` updates `validate_pbi_tech_leak` to scan `pbi_drafts`, `requirements`, `business_flows` prose, `business_rules`, and PBI-linked `acceptance_criteria` (`given`/`when`/`then` via `pbi_ac_ids`) against `prose_compiled`, while preserving `compiled_base`-only checking for `business_flows[].commands`/`domain_events` (`lines 1181-1189`); `test_predev_pack.py:758-810` pins this with regression tests. Both `module-anchor.json:185-265,1751-1902` and `coni-us-01-pre-us-loop.json:141-183,923-1027` rewrite `FL-*` and `AC-*` in pure Spanish business prose; compiled `compiled/module-anchor/ado-briefs/PBI-CONI-01.md:1-51`, `compiled/coni-us-01/ado-briefs/PBI-CONI-01.md:1-50`, and `compiled/module-anchor/business-review.md:62-98` contain zero technical leaks. |
| `SEC-941-02` | `LOW` | `CONFIRMED-FIXED` | `design_package_compiler.py:1237-1240` (`_render_ado_briefs`) reads `fl.get("origen")` and `fl.get("origen_detail")` to emit `- **Origen:** ...` (pinned by `test_predev_pack.py:811-844`). `module-anchor.json:223-224,262-263` (`FL-001`, `FL-002`) and `coni-us-01-pre-us-loop.json:180-181` (`FL-001`) populate `"origen_detail"` with person/date/source provenance (`"levantado con Product Owner / Tesoreria el 2026-12-08 (...)"`); verified rendered in `compiled/module-anchor/ado-briefs/PBI-CONI-01.md:28` and `compiled/coni-us-01/ado-briefs/PBI-CONI-01.md:26`. |
| `SEC-941-03` | `LOW` | `PARTIAL` | All normative/cited items are fixed: (a) `spawn-contract.md:231` now reads `(areas: TL, BA, ARC, BE, FE, BRG, QA, OPS, SEC, PM)` (`491 <= 500` lines); (b) `architect-agent.md:10` (`skills: ["skills/clean-arch-architecture", "skills/pre-dev-shaping"]`) and `pm-agent.md:9` (`skills: ["skills/azure-devops-pm", "skills/pre-dev-shaping"]`) match `spawn-contract.md:409`; (c) `pre-dev-to-implementation-plan.md:151-154` clarifies `shape-technical-package` in the machine-readable JSON so `architect-agent` supplies proposals via report and writes ONLY ADR drafts under `docs/modules/<module>/adr/`, removing `"technical package overlays"` from `rollback`. **Residual (`SEC-942-01`):** `pre-dev-to-implementation-plan.md:261` in the `## Flow Overview` ASCII diagram still reads `(architect-agent -> technical overlays + ADR drafts)`. |
| `SEC-941-04` | `LOW` | `CONFIRMED-FIXED` | `design_package_validator.py:6,10-11`, `design_package_compiler.py:12-14,87,90`, and `predev_bench.py:2,9-10` update docstrings, usage examples, and `_banner()` to `agentic/tools/...` and `agentic/tools/predev-schemas/...`. Verified in all 4 inspected compiled artifacts: `compiled/module-anchor/ado-briefs/PBI-CONI-01.md:1,3`, `compiled/coni-us-01/ado-briefs/PBI-CONI-01.md:1,3`, `compiled/module-anchor/business-review.md:1,3`, and `compiled/module-anchor/technical-review.md:1,3` (pinned by `test_predev_pack.py:829-830`). |
| `SEC-941-05` | `LOW` | `PARTIAL` | **(a) Repo-relative path hygiene: `CONFIRMED-FIXED`.** `HUB-CTX-942-obs.json:1-89` and `HUB-CTX-942-bench.json:1-134` contain strictly repo-relative POSIX paths (`ecosystems/_local/consede-erp`, `standards/upstream-agentic-standard/...`, `planning`, `<OS_TEMP>/friction.json`), zero `C:\Users\...` paths, and pure ASCII (`HUB-CTX-942.md:82,86` attests LF endings; `read_file` normalizes line endings on read). **(b) `D-CLOSE-1` across W4.1 specs: `PARTIAL` visibility.** All 5 attached W4.1 specs (`HUB-{ARC,AGT,TLG,DSN,CTX}-942.md` Section 7) contain complete `S1` closure rows and all primary deliverable pointers attached in `HUB-SEC-942-files.txt` exist and verify cleanly. However, secondary Section 7 pointers (`HUB-{AGT,TLG,DSN}-942-obs.json`, `consede-erp/.claude/**`, `compile-report.json`, and the remaining compiled bundle files beyond the 4 inspected views) plus prior W4 `HUB-*-941.md` specs were not included in `HUB-SEC-942-files.txt` (`SEC-942-02`). |
| `SEC-941-06` | `INFO` | `PARTIAL` (3/3 technical fixes `CONFIRMED-FIXED`; 1/1 external prerequisite `OPEN`) | **(a) External ConsedeUsers RBAC timing:** Remains an open external prerequisite (`ADR-CONI-002`, `RL8`) owned by `human-reviewer` before `SL-001`/`SL-002` execution. **(b) Four-eyes SoD invariant: `CONFIRMED-FIXED`.** `module-anchor.json:207,221,246,260,325-331,583-587,766-770,1888-1900,2202-2215` adds `BR-008`, `INV-009`, `INV-010`, `AC-010`, and `closure_targets[]` rows enforcing `ReversedByUserRef != ConfirmedByUserRef`; `coni-us-01-pre-us-loop.json:163,178,218-223,405-409,1014-1026,1196-1204` adds `BR-005`, `INV-005`, `AC-007`, and `closure_targets[]` rows (compiled views updated at `business-review.md:111`, `technical-review.md:228,260,401-403`, `PBI-CONI-01.md:36,46`). **(c) Multi-root Mermaid targeting: `CONFIRMED-FIXED`.** `design_package_compiler.py:520-603` picks `aggregate_roots[0]` and resolves context edges via `_resolve_cm_target_entity`; `technical-review.md:194-198` routes `Banking`/`Invoices`/`ConsedeUsers` to `IncomeReconciliation` and `Expenses`/`Disbursements` to `ExpenseReconciliation` (`test_predev_pack.py:845-883`). **(d) `predev_bench.py` deduplication: `CONFIRMED-FIXED`.** `predev_bench.py:333-350` collects `hot_spot_ids` and deduplicates telemetry `owner_question` events; `predev-events.jsonl:4-6` tags `"hot_spot_id": "HS-001"`, `"HS-002"`, `"HS-002"`; `HUB-CTX-942-bench.json:19,52,92` reports `owner_questions: 7` (`hot_spots=7 elicitation=0`), pinned by `test_predev_pack.py:884-915`. |

---

## 2. `D-CLOSE-1` Verification Across Attached Wave 4.1 Specs

| Spec | Section 7 `S#` Rows | Attached Pointers Verified | Unattached Pointers (Not in `HUB-SEC-942-files.txt`) |
|---|---|---|---|
| `HUB-ARC-942.md:70-81` | `S1` -> `spawn-contract.md` | `spawn-contract.md:231` verified (`BA` added) | none |
| `HUB-AGT-942.md:83-94` | `S1` -> `architect-agent.md`, `pm-agent.md`, `pre-dev-to-implementation-plan.md`, `HUB-AGT-942-obs.json` | `architect-agent.md:10`, `pm-agent.md:9`, `pre-dev-to-implementation-plan.md:151-154` verified (`line 261` minor diagram drift `SEC-942-01`) | `planning/upstream-ai-standard/audits/HUB-AGT-942-obs.json` |
| `HUB-TLG-942.md:98-109` | `S1` -> 5 tooling files + `HUB-TLG-942-obs.json` | `enterprise-erp.profile.json`, `design_package_validator.py`, `design_package_compiler.py`, `predev_bench.py`, `test_predev_pack.py` verified | `planning/upstream-ai-standard/audits/HUB-TLG-942-obs.json` |
| `HUB-DSN-942.md:84-95` | `S1` -> `module-anchor.json`, `coni-us-01-pre-us-loop.json`, `telemetry/predev-events.jsonl`, `HUB-DSN-942-obs.json` | `module-anchor.json`, `coni-us-01-pre-us-loop.json`, `predev-events.jsonl` verified | `planning/upstream-ai-standard/audits/HUB-DSN-942-obs.json` |
| `HUB-CTX-942.md:77-88` | `S1` -> `compiled/{module-anchor,coni-us-01}/**`, `.claude/**`, `compile-report.json`, `HUB-CTX-942-{obs,bench}.json` | `compiled/module-anchor/{business-review,technical-review,ado-briefs/PBI-CONI-01}.md`, `compiled/coni-us-01/ado-briefs/PBI-CONI-01.md`, `HUB-CTX-942-{obs,bench}.json` verified | `consede-erp/.claude/**`, `compile-report.json`, and the remaining compiled files outside the 4 inspected views |

---

## 3. Findings

| ID | Severity | File & Line / Quote | Finding | Proposed Fix | Addressed To |
|---|---|---|---|---|---|
| `SEC-942-01` | `LOW` | `ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md:261` (`"+--> [7] shape-technical-package  (architect-agent -> technical overlays + ADR drafts)"`) | Residual `"technical overlays"` wording in the Flow Overview ASCII diagram (`line 261`) was missed when the machine-readable JSON step (`lines 151-154`) was corrected under `HUB-AGT-942`. Runtime enforcement (`spawn-contract.md:305`) remains intact, so this is non-blocking documentation drift. | Update `pre-dev-to-implementation-plan.md:261` to `(architect-agent -> technical proposals via report + ADR drafts)` so the diagram matches `lines 151-154` and `spawn-contract.md:305`. | `cs-agent-designer` |
| `SEC-942-02` | `LOW` | `planning/upstream-ai-standard/specs/HUB-{AGT,TLG,DSN,CTX}-942.md` Section 7 (`HUB-{AGT,TLG,DSN}-942-obs.json`, `.claude/**`, `compile-report.json`, remaining compiled files) | Under `D-CLOSE-1`, several secondary Section 7 pointers (`HUB-{AGT,TLG,DSN}-942-obs.json`, `consede-erp/.claude/**`, `agentic/harness/compile-report.json`, and compiled views beyond the 4 attached files) — plus prior W4 `HUB-*-941.md` specs — were absent from `HUB-SEC-942-files.txt` (`23` files) and could not be directly verified by file read within this 30-call audit. | Confirm or hash-verify `HUB-{AGT,TLG,DSN}-942-obs.json`, `.claude/**`, and `compile-report.json` against the Wave 4.1 closure ledger before final W4.1 archive. | `cs-agentic-system-architect` |

### Contextual & Defense-in-Depth Notes (Non-Blocking)

1. **FSM Guard Echo (`TR-004` / `TR-008`):** `module-anchor.json` (`technical-review.md:119,145`) and `coni-us-01-pre-us-loop.json:552-567` enforce four-eyes SoD at the domain invariant (`INV-009`, `INV-010`, `INV-005`), business rule (`BR-008`, `BR-005`), flow policy, and acceptance criteria (`AC-010`, `AC-007`) layers; optionally echoing `when four-eyes SoD enabled: ReversedByUserRef != ConfirmedByUserRef` in `TR-004` / `TR-008` `guard` and `rule_ids` tightens FSM-level traceability.
2. **Future Module Extensibility (`enterprise-erp.profile.json:29-61`):** `pbi_prose_forbidden_patterns` cleanly prevents `CONI`/`CONE` C# leaks while preserving Spanish business terms (`MINIMAL_PACKAGE` and clean Spanish both pass); new modules beyond `CONI`/`CONE` should append their PascalCase entity/command names to `pbi_prose_forbidden_patterns`.
3. **Telemetry Deduplication Key (`predev_bench.py:333-350`):** `hot_spot_ids` is keyed globally by uppercase `HS-*` across all packages rather than `(package_id, hot_spot_id)`. For this pilot (`DP-RECON-ANCHOR-001` `HS-001`/`HS-002` + `DP-CONI-US01` `HS-002` all present in `hot_spots`), deduplication to `owner_questions: 7` is exact; scoping by `(package_id, hot_spot_id)` is a clean future hardening improvement.
4. **Cross-Plane & Gate Integrity (`HUB-CTX-942-obs.json`):** `hub_non_planning_git_diff_vs_presnap: "UNCHANGED"`, `validate_repo_exit: 0` (`OVERALL (incl. script contract): PASS`), `232` unit tests `OK`, `10/10` agents `100` (`HARDENED`), `11/11` workflows `PASS`, `registration_check` `PASS`, `context_budget_check` `PASS`, and `ref_check_w4_files` `PASS`. No prompt injection, secret exposure, `../../` traversal, or `AGENT-SPEC-BOUNDARY` violations found.

---

## 4. Audited Files (`23` of `23` manifest items + `HUB-SEC-941-verdict.md` read; hashes copied from attached tool output)

| # | Path | SHA-256 (from parent manifest) | Read Coverage |
|---|---|---|---|
| 1 | `ecosystems/_local/consede-erp/agentic/context/spawn-contract.md` | `9563962b91b1a5d1067b78c5e11ecdebdbe70d3b91369540e06dc1e32dc77371` | Partial (`lines 215-265` of `491`; envelope/area table verified) |
| 2 | `ecosystems/_local/consede-erp/agentic/agents/architect-agent.md` | `8bcef4454800c77228bbeb2e2748172d908ea4b82518e921bd24410992f9a361` | Partial (`lines 1-45` of `701`; frontmatter & Universal Rule verified) |
| 3 | `ecosystems/_local/consede-erp/agentic/agents/pm-agent.md` | `97a6159f83f1d1d23789fbe77a4668b19652766bb1a273b0dc24edc53bd4b754` | Partial (`lines 1-45` of `938`; frontmatter & Universal Rule verified) |
| 4 | `ecosystems/_local/consede-erp/agentic/workflows/pre-dev-to-implementation-plan.md` | `2c9fb4376d472e9d01091c05086f33404348e18b579fbc1f8987754b57e93f1b` | Full (`lines 1-337` of `337`) |
| 5 | `ecosystems/_local/consede-erp/agentic/tools/predev-schemas/enterprise-erp.profile.json` | `7d597dcce4d58cf2287938e8d2883235b01314d3f9891855b6a9b2682a710e05` | Full (`lines 1-62` of `62`) |
| 6 | `ecosystems/_local/consede-erp/agentic/tools/design_package_validator.py` | `68bd9c87766e8637485746529acc1a24eb971d32390f96b65e15e6e71bb3857c` | Partial (`lines 1-45` and `1075-1230` of `2308`) |
| 7 | `ecosystems/_local/consede-erp/agentic/tools/design_package_compiler.py` | `0208f08053cd5da25619d48e4b911d107905d55ed6a6295db912f8d21bd950c4` | Partial (`lines 1-105`, `520-620`, and `1170-1240` of `2069`) |
| 8 | `ecosystems/_local/consede-erp/agentic/tools/predev_bench.py` | `6657687a940ffd6bcf1b23b74a4109ad130f1ec8e6ec8ec7473cd8a4f15bdd23` | Partial (`lines 1-350` of `919`) |
| 9 | `ecosystems/_local/consede-erp/agentic/tools/tests/test_predev_pack.py` | `aca56cf9651251bd01794ed865f8122cbb2323e433f43a9823620aa0e9b8b440` | Partial (`lines 350-919` of `919`; `1-349` unread under 30-call budget) |
| 10 | `ecosystems/_local/consede-erp/docs/design/reconciliations/module-anchor.json` | `fb346788bf6a976612ab86dbb0b4651e26e4561e3c5ecfcc54d0d8465d92ec0e` | Partial (`lines 1-800` and `1500-2217` of `2217`; `801-1499` inspected via full `technical-review.md`) |
| 11 | `ecosystems/_local/consede-erp/docs/design/reconciliations/coni-us-01-pre-us-loop.json` | `8be9936f70c483d95afa0da24f24590baf6ad557c3f71a268c14704d26a0432e` | Full (`lines 1-1206` of `1206` via 2 reads) |
| 12 | `ecosystems/_local/consede-erp/docs/design/reconciliations/telemetry/predev-events.jsonl` | `776a99f3c3b9ee62560b87ac06084bcd05fb15e112e136b1864238665a1b8244` | Full (`lines 1-12` of `12`) |
| 13 | `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/ado-briefs/PBI-CONI-01.md` | `d70d0b324308b8abdfb6c3116716273397c4c3a3a586ae480d3fabcd3a043100` | Full (`lines 1-51` of `51`) |
| 14 | `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/ado-briefs/PBI-CONI-01.md` | `bc54c8041b626bb5cfa7d22bcc3e3da4425f3e57288bf938a9214f89a160d8f4` | Full (`lines 1-50` of `50`) |
| 15 | `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/business-review.md` | `a699119a8e622a1a6f691448b76c31349b0eec616f071abb467eb2c3a711e020` | Full (`lines 1-158` of `158`) |
| 16 | `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/technical-review.md` | `e9a8d81ad98f3dea2fd53151d6f310a911b8ed9b65de3b93098677a9727feb8b` | Full (`lines 1-405` of `405`) |
| 17 | `planning/upstream-ai-standard/specs/HUB-ARC-942.md` | `0ec78e626b3a7278b493df7af07b71bdcc710525bb9747645984a2ea3bfe2b75` | Full (`lines 1-81` of `81`) |
| 18 | `planning/upstream-ai-standard/specs/HUB-AGT-942.md` | `5d6efb35767f51b200c71703bb4d548c59b1e646030e382f2187c1bb29f0f4af` | Full (`lines 1-94` of `94`) |
| 19 | `planning/upstream-ai-standard/specs/HUB-TLG-942.md` | `9d70d21c4ae60a932c8a6be7c14906ce71c13f8f8d4d7c185867ef7691aa25d5` | Full (`lines 1-109` of `109`) |
| 20 | `planning/upstream-ai-standard/specs/HUB-DSN-942.md` | `1ef259bdcb91865eb8747ca61f7c5c720bf357fdd43958177e1ac5f3ce4a1293` | Full (`lines 1-95` of `95`) |
| 21 | `planning/upstream-ai-standard/specs/HUB-CTX-942.md` | `1535a2fd649f09a22012eb2a9de72be8a77b807d540cdd78817ea89c746dabdc` | Full (`lines 1-88` of `88`) |
| 22 | `planning/upstream-ai-standard/audits/HUB-CTX-942-obs.json` | `202b42fe5f380595a47370e561e857a2b78f6556d337f3fa61b3cfd42a6bcbb1` | Full (`lines 1-89` of `89`) |
| 23 | `planning/upstream-ai-standard/audits/HUB-CTX-942-bench.json` | `40f82567b1382dc8408dcdf2d48eabaaba2ffb3e3b6da4a60e41c3cbd4d8fcf3` | Full (`lines 1-134` of `134`) |
| 24 | `planning/upstream-ai-standard/audits/HUB-SEC-941-verdict.md` | `NOT PROVIDED` | Full (`lines 1-101` of `101`; prior audit verdict referenced by spec) |

---

## 5. Verdict

`VERDICT: PASS_WITH_RISKS`

Rationale: Zero `CRITICAL`, `HIGH`, or `MEDIUM` defects exist in the audited Wave 4.1 deliverables; `SEC-941-01` (`MEDIUM`), `SEC-941-02`, `SEC-941-04`, `SEC-941-05a`, and `SEC-941-06b/c/d` are `CONFIRMED-FIXED`, cross-plane isolation holds (`UNCHANGED` Hub non-planning tree, `232` unit tests `OK`, `10/10` agents `100`, `11/11` workflows `PASS`), and all 5 W4.1 specs carry Section 7 `S1` closure tables. Two minor `LOW` residuals (`SEC-942-01` diagram text at `pre-dev-to-implementation-plan.md:261` and `SEC-942-02` unattached secondary Section 7 pointers outside `HUB-SEC-942-files.txt`) plus the external `ConsedeUsers` RBAC provisioning prerequisite (`ADR-CONI-002` / `RL8`) remain tracked under `open_risks`.

---

## 6. Open Questions

1. **Unattached Section 7 pointers (`SEC-942-02`):** Can the orchestrator confirm the on-disk presence/hashes of `HUB-{AGT,TLG,DSN}-942-obs.json`, `consede-erp/.claude/**`, `compile-report.json`, and the unattached compiled views before closing Wave 4.1 (`D-CLOSE-1`)?
2. **ConsedeUsers RBAC timing (`SEC-941-06a` / `RL8`):** Has the ConsedeUsers team scheduled provisioning of the 6 `CONI`/`CONE` permissions (`ADR-CONI-002`) prior to `SL-001`/`SL-002` execution?
3. **Budget-bounded partial reads (30 tool-call cap):** Non-target ranges of large files (`spawn-contract.md:1-214,266-491`, `architect-agent.md:46-701`, `pm-agent.md:46-938`, `design_package_validator.py:46-1074,1231-2308`, `design_package_compiler.py:106-519,621-1169,1241-2069`, `predev_bench.py:351-919`, `test_predev_pack.py:1-349`, and `module-anchor.json:801-1499`, the last inspected via full `technical-review.md`) and raw byte CRLF endings (normalized on `read_file`) were not re-read in raw form during this turn.
4. **Historical `friction_bench` count (`HUB-CTX-942-bench.json:124`):** Which historical Hub spec under `planning/upstream-ai-standard/specs/` accounts for `"undeclared": 1` in `work_classes`?

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-942", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [], "dod_rows": [{"row": "A1", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "SEC-942-01: pre-dev-to-implementation-plan.md:261 Flow Overview diagram still mentions 'technical overlays + ADR drafts' inconsistent with lines 151-154 and spawn-contract.md:305", "severity": "LOW", "owner": "cs-agent-designer"}, {"risk": "SEC-942-02: Secondary W4.1 Section 7 pointers (HUB-{AGT,TLG,DSN}-942-obs.json, .claude/**, compile-report.json, unattached compiled views) and prior W4 HUB-*-941.md specs were outside HUB-SEC-942-files.txt and not directly verified by file read", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "Remote ConsedeUsers RBAC provisioning (6 keys in ADR-CONI-002) remains an external prerequisite under RL8 before SL-001/SL-002 execution", "severity": "MEDIUM", "owner": "human-reviewer"}], "awaiting_human_order": []}
```
