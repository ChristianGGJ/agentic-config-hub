# Manifest: upstream-ai-standard W4.1 - SEC-941 Remediation & Hardening (consede-erp product plane)

## 0. Metadata

| Field | Value |
|---|---|
| Engagement | `upstream-ai-standard`, wave `W4.1` (Remediation of `HUB-SEC-941` findings `SEC-941-01`..`06` on git-ignored `ecosystems/_local/consede-erp`; zero writes to Hub root pillars; zero agent git writes `S1`) |
| Orchestrator | `cs-agentic-system-architect` (sole writer of this manifest and its ledger) |
| Origin | `planning/upstream-ai-standard/audits/HUB-SEC-941-verdict.md` (`VERDICT: PASS_WITH_RISKS`, `1` MEDIUM `SEC-941-01`, `4` LOW `SEC-941-02..05`, `1` INFO `SEC-941-06`) and `planning/upstream-ai-standard/handoff-w4.md` |
| Prerequisite | Wave 4 `manifest-w4.md` `CLOSED_APPROVED` (`2026-12-08`; commits on `main`: `0dcd20d`, `d3fc4c4`) |
| State | `AWAITING_FINAL_GATE` (Phase 5 SELF-REVIEW & HANDOFF; `4/4` dispatches used; `HUB-SEC-942` `VERDICT: PASS_WITH_RISKS` - `0` CRITICAL, `0` HIGH, `0` MEDIUM; `SEC-942-01` & `SEC-942-02` `LOW`) |

---

## 0a. Owner's words of record (verbatim, append-only)

| Date | Channel | Words |
|---|---|---|
| 2026-12-07 | chat (`scope.md`) | "Vamos a investigar una base para un estandar del desarrollo con IA, enfocado en el proceso inicial como diseño y modelado y todo lo que va antes del desarrollo ejecutado con los agentes de IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo" |
| 2026-12-07 | chat (`scope.md`) | "opcion C, interactua cada dev antes de comensar a desarrollar una historia de usuario, si el modulo de consiliaciones. genera un doc con el alcance y hasta ahi lo dejamos solo centremonos en definir bien el alcance" |
| 2026-12-08 | gate G1 (W4) | "ok procede" |
| 2026-12-08 | chat (W4 Final Gate) | "commits hechos, procede con 4.1" |

---

## 1. Scope & Remediation Targets (`SEC-941-01`..`06`)

- **`HUB-ARC-942` (`0` dispatches):** Add `BA` to area parenthetical in `ecosystems/_local/consede-erp/agentic/context/spawn-contract.md:231` (`SEC-941-03a`).
- **`HUB-AGT-942` (`cs-agent-designer`, dispatch `1/4`):** Add `skills/pre-dev-shaping` to `architect-agent.md` & `pm-agent.md` frontmatter and clarify `shape-technical-package` in `pre-dev-to-implementation-plan.md:151-154` (`SEC-941-03b/c`).
- **`HUB-TLG-942` (`cs-tooling-engineer`, dispatch `2/4`):** Harden `validate_pbi_tech_leak` (`enterprise-erp.profile.json` + `design_package_validator.py`) to scan PBI-linked `acceptance_criteria` + business prose (`SEC-941-01`); emit `- **Origen:**` provenance in `design_package_compiler.py` `_render_ado_briefs` (`SEC-941-02`); update vendored banners/docstrings to `agentic/tools/` (`SEC-941-04`); fix multi-root Mermaid edge target (`SEC-941-06c`); deduplicate `owner_questions` on `hot_spot_id` in `predev_bench.py` (`SEC-941-06d`); add unit tests in `test_predev_pack.py`.
- **`HUB-DSN-942` (`cs-solution-designer`, dispatch `3/4`):** Rewrite `FL-*` & PBI-linked `AC-*` in `module-anchor.json` & `coni-us-01-pre-us-loop.json` in pure Spanish business prose (`SEC-941-01`); add explicit `origen_detail` (`SEC-941-02`); add SoD invariant `ReversedByUserRef != ConfirmedByUserRef` (`SEC-941-06b`); tag `hot_spot_id` in `telemetry/predev-events.jsonl` (`SEC-941-06d`).
- **`HUB-CTX-942` (`0` dispatches):** Recompile `compiled/{module-anchor,coni-us-01}` and `.claude/`, pass all `consede-erp` gates (`registration_check`, `context_budget_check`, `loop_auditor`, `hitl_gate_validator`, `ref_check`, unittests) + Hub `validate_repo.py`, sanitize all paths in `HUB-CTX-942-{obs,bench}.json` to repo-relative POSIX LF (`SEC-941-05a`).
- **`HUB-SEC-942` (`cs-agent-security-auditor`, dispatch `4/4`):** Re-audit all modified W4.1 deliverables + all 5 W4.1 specs (`D-CLOSE-1`, `SEC-941-05b`) against `SEC-941-01`..`06` disposition.

---

## 2. Shared Iteration Ledger (Orchestrator-Only Writer)

| Work Item | Owner | Class | State | Cycles | Audit Verdict | Observation | Notes |
|---|---|---|---|---|---|---|---|
| `HUB-ARC-942` | `cs-agentic-system-architect` | `S` | `done` | 0/3 | `PASS_WITH_RISKS` | `exempt: context` | `spawn-contract.md:231` add `BA` (`SEC-941-03a` FIXED), `491` lines LF/ASCII/`context_budget_check` PASS |
| `HUB-AGT-942` | `cs-agent-designer` | `M` | `done` | 1/3 | `PASS_WITH_RISKS` | `planning/upstream-ai-standard/audits/HUB-AGT-942-obs.json` | Added `pre-dev-shaping` to `architect`/`pm` (`100`), fixed `shape-technical-package` (`PASS`), `SEC-942-01` `LOW` line `261` |
| `HUB-TLG-942` | `cs-tooling-engineer` | `L` | `done` | 1/3 | `PASS_WITH_RISKS` | `planning/upstream-ai-standard/audits/HUB-TLG-942-obs.json` | Validator AC/prose leak, compiler `Origen:`/banners/Mermaid, `predev_bench` dedup, `5` linter `0` err, `232` tests OK |
| `HUB-DSN-942` | `cs-solution-designer` | `L` | `done` | 1/3 | `PASS_WITH_RISKS` | `planning/upstream-ai-standard/audits/HUB-DSN-942-obs.json` | Spanish prose (`0` `PBI_TECH_LEAK`), `origen_detail`, SoD invariant, `owner_questions=7` |
| `HUB-CTX-942` | `cs-agentic-system-architect` | `M` | `done` | 0/3 | `PASS_WITH_RISKS` | `planning/upstream-ai-standard/audits/HUB-CTX-942-obs.json` | Compiled `15`+`11`, `.claude/` (`10`/`11`), `232` tests OK, `owner_questions=7`, repo-relative LF JSONs, `validate_repo.py` `0` |
| `HUB-SEC-942` | `cs-agent-security-auditor` | `L` | `done` | 1/3 | `PASS_WITH_RISKS` | `planning/upstream-ai-standard/audits/HUB-SEC-942-verdict.md` | `0` CRITICAL/HIGH/MEDIUM; `SEC-941-01/02/04/05a/06b/06c/06d` `CONFIRMED-FIXED`; `SEC-942-02` pointers confirmed in `-evidence.md`; `4/4` dispatches |
