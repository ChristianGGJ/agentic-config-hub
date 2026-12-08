# HUB-CTX-942 - Recompile Bundles, Regenerate .claude/, Run Full Gates & Produce Repo-Relative LF Bench/Obs JSONs

| Field | Value |
|---|---|
| Work item | `HUB-CTX-942` (`compiled/{module-anchor,coni-us-01}/**`, `.claude/**`, `compile-report.json`, `planning/upstream-ai-standard/audits/HUB-CTX-942-*.json`) |
| Engagement / wave | `upstream-ai-standard` / `W4.1` |
| Single owner | `cs-agentic-system-architect` (`0` dispatches) |
| Work class | `M` (deterministic compilation, `.claude/` sync, gate suite, sanitized repo-relative LF JSONs resolving `SEC-941-05a`) |
| Delegation reason | lane ownership (`consede-erp/.claude/**`, `compile-report.json`, and `planning/upstream-ai-standard/audits/` belong to `cs-agentic-system-architect` per `planning/upstream-ai-standard/lanes-w4-product.md`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w4.1.md` (`"commits hechos, procede con 4.1"`, `2026-12-08`) |
| Phase authorized | `4` |
| Gated files | `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/**`, `ecosystems/_local/consede-erp/.claude/**`, `ecosystems/_local/consede-erp/agentic/harness/compile-report.json`, `planning/upstream-ai-standard/audits/HUB-CTX-942-bench.json`, `planning/upstream-ai-standard/audits/HUB-CTX-942-obs.json` |
| Depends on | `HUB-ARC-942`, `HUB-AGT-942`, `HUB-TLG-942`, `HUB-DSN-942` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `0` dispatches, single verification pass |

## 0. Original request

> "commits hechos, procede con 4.1"
> - `2026-12-08`, `chat (W4 Final Gate)`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "commits hechos, procede con 4.1" | Recompile both pilot Design Packages (`compiled/module-anchor`, `compiled/coni-us-01`) and `consede-erp` `.claude/` target, pass all `consede-erp` + Hub gates cleanly (`py -B`, zero `__pycache__`), and store `HUB-CTX-942-bench.json` + `HUB-CTX-942-obs.json` using strictly repo-relative POSIX paths and LF endings (`SEC-941-05a`). |

## 1. Scope

**Files written by the owner:**
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/module-anchor/**`
- `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/coni-us-01/**`
- `ecosystems/_local/consede-erp/.claude/{agents,skills}/**`
- `ecosystems/_local/consede-erp/agentic/harness/compile-report.json`
- `planning/upstream-ai-standard/audits/HUB-CTX-942-bench.json`
- `planning/upstream-ai-standard/audits/HUB-CTX-942-obs.json`
**Written by someone else:** `none`.
**Out of scope:** Hub root pillars, `consede-erp/agentic/specs/**`, any git write (`S1`).

## 2. Content

- Recompile `module-anchor.json` -> `compiled/module-anchor` (`15` files) and `coni-us-01-pre-us-loop.json` -> `compiled/coni-us-01` (`11` files), normalize LF, and verify `--check --json` (`0` mismatches).
- Recompile `consede-erp` `.claude/` via `py -B scripts/agent_compiler.py` (`10` agents / `11` skills, `0` drift), normalize LF, clean any `__pycache__`.
- Run `registration_check.py`, `context_budget_check.py`, `loop_auditor.py` (`10/10` = `100`), `hitl_gate_validator.py` (`11/11` = `PASS`), `ref_check.py`, `py -B -m unittest` (all `4` suites = `232` tests `OK`), comparative `predev_bench.py` vs `scripts/friction_bench.py`, and Hub `py -B scripts/validate_repo.py` (`exit 0`, zero writes to Hub root pillars).
- Normalize all absolute paths inside `HUB-CTX-942-bench.json` and `HUB-CTX-942-obs.json` to repo-relative POSIX strings (`C:\Users\...` and Temp paths scrubbed/relativized) and LF newlines (`SEC-941-05a`).

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1` | Both compiled bundles (`15`+`11`), `.claude/` (`10` agents/`11` skills), `232` tests, all `consede-erp` gates, and Hub `validate_repo.py` exit `0`, zero `__pycache__`, zero Hub root pillar changes, and `HUB-CTX-942-{bench,obs}.json` are pure ASCII LF with zero `C:\` or `Users` absolute paths | Gate runner exits `0` |

| Observation | Value |
|---|---|
| Observation | `planning/upstream-ai-standard/audits/HUB-CTX-942-obs.json` (`exempt: context` + captured gate/bench outputs) |

**Acceptance command:**

```bash
py -B scripts/validate_repo.py
```

## 4. Rollback

Re-run prior W4 compilation or restore from `.rollback/consede-erp-w4/`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Windows temp/repo absolute paths appear in `predev_bench.py` JSON output | LOW | Post-process paths in `HUB-CTX-942-bench.json` / `obs.json` to repo-relative POSIX (`<OS_TEMP>/friction.json`) before writing with LF | `cs-agentic-system-architect` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-08` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `ecosystems/_local/consede-erp/docs/design/reconciliations/compiled/{module-anchor,coni-us-01}/**`, `.claude/**`, `agentic/harness/compile-report.json`, `planning/upstream-ai-standard/audits/HUB-CTX-942-{obs,bench}.json` | Recompiled `15`+`11` bundle views (`--check` `0` mismatches) and `.claude/` (`10` agents/`11` skills, `0` drift), passed all gates + `232` unit tests (`OK`, `0` `__pycache__`) + `validate_repo.py` (`0`), exported strictly repo-relative LF `obs`/`bench` JSONs (`SEC-941-05a`) |

- Result: PASS (`done_pending_sec942`)
- Dispatches: 0/0 (orchestrator context/registration/compilation lane)
- Checks: `design_package_compiler.py --check` (`15`+`11` LF files, `0` mismatches); `agent_compiler.py` (`10` agents, `11` skills, `0` drift); `registration_check.py` (`PASS`); `context_budget_check.py` (`PASS`); `loop_auditor.py` (`10/10`=`100`); `hitl_gate_validator.py` (`11/11`=`PASS`); `ref_check.py` (`0` findings); `py -B -m unittest` (`Ran 232 tests in 31.420s OK`); `predev_bench.py` (`owner_questions=7`) vs `friction_bench.py` -> repo-relative LF `HUB-CTX-942-bench.json`; Hub `validate_repo.py` (`exit 0`, zero Hub pillar diff)
- Audit: PASS_WITH_RISKS (`planning/upstream-ai-standard/audits/HUB-SEC-942-verdict.md`; `0` CRITICAL/HIGH/MEDIUM, `SEC-941-05a` `CONFIRMED-FIXED`, `SEC-942-02` secondary pointers confirmed in `HUB-SEC-942-evidence.md`)
- Close reason: All compiled views, harness registrations, comparative benchmark, and full gate suites pass cleanly with repo-relative LF audit evidence.
