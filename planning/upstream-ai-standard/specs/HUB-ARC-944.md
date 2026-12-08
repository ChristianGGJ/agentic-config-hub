# HUB-ARC-944 - Remediate Schemas, Generic ERP Profile Suffixes & Conformance Docs

| Field | Value |
|---|---|
| Work item | `HUB-ARC-944` (`design-package.schema.json`, `domain-data-model.schema.json`, `enterprise-erp.json`, `conformance/README.md`) |
| Engagement / wave | `upstream-ai-standard` / `W4.3` |
| Single owner | `cs-agentic-system-architect` (`0` dispatches) |
| Work class | `M` (normative schemas, generic ERP profile, and conformance spec documentation) |
| Delegation reason | lane ownership (`standards/**` belongs to `cs-agentic-system-architect` per `context/agent-lanes.md` section 2) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.3.md` approved at Gate G1 on `2026-12-08` |
| Phase authorized | `4` |
| Gated files | `standards/upstream-agentic-standard/conformance/schemas/design-package.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/domain-data-model.schema.json`, `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`, `standards/upstream-agentic-standard/conformance/README.md` |
| Depends on | `none` |
| Ledger state at issue | `in_progress`, cycles `0/3`, score `-` |
| Budget | `0` dispatches, single verification pass |

## 0. Original request

> "ok vamos con 4.3"
> - `2026-12-08`, `chat (W4.2 Final Gate -> W4.3)`

> "ok procede"
> - `2026-12-08`, `gate G1 (W4.3)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "ok vamos con 4.3" | Document optional `origen_detail` (`design-package.schema.json`) and `target_entity` (`domain-data-model.schema.json`) (`F-SEC-02`), broaden PascalCase suffixes in `enterprise-erp.json` beyond CONI terms (`F-SEC-03`), and update `PBI_TECH_LEAK` docs in `conformance/README.md` (`F-SEC-06` follow-up). |

## 1. Scope

**Files written by the owner:**
- `standards/upstream-agentic-standard/conformance/schemas/design-package.schema.json`
- `standards/upstream-agentic-standard/conformance/schemas/domain-data-model.schema.json`
- `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`
- `standards/upstream-agentic-standard/conformance/README.md`
**Written by someone else:** `none`.
**Out of scope:** `ecosystems/**`, `scripts/`, `tests/`, any git write (`S1`).

## 2. Content

- Add `"origen_detail": { "type": "string", "minLength": 1 }` on `business_flows.items.properties` in `design-package.schema.json` (`F-SEC-02`).
- Add `"target_entity": { "type": "string", "minLength": 1 }` on `context_map.items.properties` in `domain-data-model.schema.json` (`F-SEC-02`).
- Broaden the PascalCase suffix alternation in `enterprise-erp.json` `pbi_prose_forbidden_patterns` to include generic ERP / Clean Architecture suffixes (`Service|Handler|Command|Event|Query|Order|Invoice|Payment|Created|Updated|Deleted`) alongside existing terms (`F-SEC-03`).
- Update `conformance/README.md` line 25 (`PBI_TECH_LEAK` row) to mention `pbi_prose_forbidden_patterns`, `business_flows[].origen_detail`, and PBI-linked `acceptance_criteria` (`F-SEC-06` doc follow-up).

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | All 4 files use pure ASCII LF, all JSON files parse cleanly, all profile regexes compile, and `coni-minimal-design-package.json` exits `0` under `--profile .../enterprise-erp.json --strict` | JSON + regex + strict validator exit `0` |

| Observation | Value |
|---|---|
| Observation | `exempt: context` |

**Acceptance command:**

```bash
py -B scripts/design_package_validator.py standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json --profile standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json --strict --json
```

## 4. Rollback

`git checkout -- standards/upstream-agentic-standard/conformance/`

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Broader PascalCase suffixes match legitimate prose in `coni-minimal-design-package.json` | LOW | Ran `--strict` validator immediately after edit (`errors: []`) | `cs-agentic-system-architect` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued & closed (`done_pending_sec944`) |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `standards/upstream-agentic-standard/conformance/{schemas/design-package.schema.json,schemas/domain-data-model.schema.json,profiles/enterprise-erp.json,README.md}` | Added `origen_detail` (`design-package.schema.json`) & `target_entity` (`domain-data-model.schema.json`), broadened `enterprise-erp.json` `pbi_prose_forbidden_patterns` suffixes, and updated `conformance/README.md` `PBI_TECH_LEAK` row (`F-SEC-02`, `F-SEC-03`, `F-SEC-06` doc note); pure ASCII LF, `16 + 13` patterns compiled, `--strict` `passed: true` (`exit 0`) |

- Result: PASS (`done`)
- Dispatches: 0/0 (orchestrator lane)
- Checks: JSON parse + regex compile (`16 + 13`) + pure ASCII LF + `design_package_validator.py --profile .../enterprise-erp.json --strict --json` (`passed: true`, `errors: []`, `exit 0`)
- Audit: PASS (`HUB-SEC-944`, `planning/upstream-ai-standard/audits/HUB-SEC-944-verdict.md`; `F-SEC-02`/`F-SEC-03`/`F-SEC-06` `CONFIRMED-FIXED`)
- Close reason: Standard schemas, generic ERP profile, and conformance specification updated cleanly without regressions.
