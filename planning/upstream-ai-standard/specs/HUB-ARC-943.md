# HUB-ARC-943 - Backport pbi_prose_forbidden_patterns Schema, Profile & Valid Fixture Update

| Field | Value |
|---|---|
| Work item | `HUB-ARC-943` (`profile.schema.json`, `enterprise-erp.json`, `coni-minimal-design-package.json` under `standards/upstream-agentic-standard/conformance/`) |
| Engagement / wave | `upstream-ai-standard` / `W4.2` |
| Single owner | `cs-agentic-system-architect` (`0` dispatches) |
| Work class | `M` (normative schema, generic domain profile, and canonical valid conformance fixture) |
| Delegation reason | lane ownership (`standards/**` belongs to `cs-agentic-system-architect` per `context/agent-lanes.md` section 2) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.2.md` approved at Gate G1 on `2026-12-08` |
| Phase authorized | `4` |
| Gated files | `standards/upstream-agentic-standard/conformance/schemas/profile.schema.json`, `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`, `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json` |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `0` dispatches, single verification pass |

## 0. Original request

> "1"
> - `2026-12-08`, `chat (W4.1 next steps)`

> "ok procede"
> - `2026-12-08`, `gate G1 (W4.2)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "1" | Extend `profile.schema.json` with optional `pbi_prose_forbidden_patterns`, add generic enterprise-ERP `pbi_prose_forbidden_patterns` to `enterprise-erp.json` (no single-client hardcoding), and clean `AC-005.given` (`CompanyId = 0` -> `without an active company`) in `coni-minimal-design-package.json`. |

## 1. Scope

**Files written by the owner:**
- `standards/upstream-agentic-standard/conformance/schemas/profile.schema.json`
- `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`
- `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json`
**Written by someone else:** `none`.
**Out of scope:** `ecosystems/**`, `scripts/`, `tests/`, any git write (`S1`).

## 2. Content

- Update `standards/upstream-agentic-standard/conformance/schemas/profile.schema.json` to include `"pbi_prose_forbidden_patterns": { "type": "array", "items": { "type": "string" } }`.
- Update `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json` with generic `pbi_prose_forbidden_patterns` blocking code/ERP identifiers from business prose & PBI acceptance criteria.
- Clean `AC-005.given` in `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | All 3 JSON files parse cleanly, use pure ASCII LF, and `coni-minimal-design-package.json` passes `design_package_validator.py --profile .../enterprise-erp.json --strict --json` (`0` errors) | JSON + strict validator exit `0` |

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
| R1 | Generic PascalCase regex matches benign capitalized prose | LOW | Match only explicit technical tokens + technical suffixes (`Id`, `Dto`, `Entity`, `Repository`, `Controller`, etc.) and verify `coni-minimal-design-package.json` passes | `cs-agentic-system-architect` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `standards/upstream-agentic-standard/conformance/{schemas/profile.schema.json,profiles/enterprise-erp.json,tests/valid/coni-minimal-design-package.json}` | Documented optional `pbi_prose_forbidden_patterns` in `profile.schema.json`, added generic enterprise-ERP patterns (zero single-client hardcoding) in `enterprise-erp.json`, and cleaned `AC-005.given` (`CompanyId = 0` -> `without an active company`) in `coni-minimal-design-package.json`; strict validation & regex check PASS (`exit 0`, pure ASCII LF) |

- Result: PASS (`done`)
- Dispatches: 0/0 (orchestrator lane)
- Checks: JSON parse + LF + pure ASCII + `pbi_prose_forbidden_patterns` regex scan + `design_package_validator.py --profile .../enterprise-erp.json --strict --json` (`exit 0`)
- Audit: PASS_WITH_RISKS (`HUB-SEC-943`, `planning/upstream-ai-standard/audits/HUB-SEC-943-verdict.md`; F-SEC-03 LOW queued for W4.3+)
- Close reason: Standard schema, generic ERP profile, and valid conformance fixture updated cleanly without breaking existing Hub contracts.
