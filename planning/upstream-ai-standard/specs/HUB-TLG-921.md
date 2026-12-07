# HUB-TLG-921 - Offline Pre-Dev Friction Benchmark (scripts/predev_bench.py)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-921` (`scripts/`, `tests/` lane) |
| Engagement / wave | `upstream-ai-standard` / `W2` |
| Single owner | `cs-tooling-engineer` |
| Work class | `L` (deterministic offline Pre-Dev friction benchmark + engagement-linked correlation with `friction_bench.py`) |
| Delegation reason | lane ownership (`scripts/` and `tests/` belong to `cs-tooling-engineer`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w2.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `none` (`scripts/predev_bench.py` and `tests/test_predev_bench.py` are new files in `cs-tooling-engineer` lane) |
| Depends on | `Wave 2 Gate G1` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls, `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "(Recommended) Crear un módulo/script hermano offline (predev_bench.py) con el mismo contrato que friction_bench.py (sin puntaje compuesto, métricas separadas y n/a explícito) que mida: preguntas al dueño, rondas de revisión por gate, ítems POR DEFINIR bloqueantes, tasa de escalación S->M->L, defectos de diseño escapados a ejecución (post-handoff) y desviaciones de alcance — y enlazar ambos reportes para comparar Pre-Dev vs Ejecución en un mismo engagement"
> - `2026-12-07`, `grill-me Q7`

> "aprovado y comits hechos"
> - `2026-12-07`, `gate G1`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "módulo/script hermano offline (predev_bench.py) con el mismo contrato que friction_bench.py" | Build `scripts/predev_bench.py` in Python 3.8+ stdlib (`C1`-`C8`, `--help`, `--json`, no composite score, explicit `"n/a"` when a metric cannot be observed). |
| S2 | "enlazar ambos reportes para comparar Pre-Dev vs Ejecución en un mismo engagement" | Measure Pre-Dev metrics per `SPEC-UP-06` section 4 (`owner_questions`, `gate_review_rounds`, `blocking_open_questions`, `class_escalation_rate`, `aidor_first_pass_rate`, `spike_count`, `spike_disposal_rate`, `post_handoff_design_defects`, `scope_deviations`) and optionally link a `friction_bench.py` JSON report (`--execution-report`) by engagement ID. |
| S3 | "aprovado y comits hechos" | Ship comprehensive offline `unittest` coverage in `tests/test_predev_bench.py` and pass `script_contract_linter.py --strict` with 0 errors and 0 warnings. |

## 1. Scope

**Files written by the owner:** `scripts/predev_bench.py`, `tests/test_predev_bench.py`.
**Written by someone else:** `none`.
**Out of scope:** `scripts/friction_bench.py`, `scripts/validate_repo.py`, `standards/**`, `context/**`, `skills/**`, `agents/**`, `ecosystems/**`, and any git write.

## 2. Content

- Read `scripts/friction_bench.py`, `tests/test_friction_bench.py`, and `standards/upstream-agentic-standard/spec/spec-up-06-profiles-compilation-conformance.md` (section 4).
- Adhere strictly to repository Script Contract `C1`-`C8`: Python 3.8+ standard library only, `--help` and `--json`, pure ASCII stdout/stderr (`C4`), English-only prose/identifiers (`C7`/`C8`), zero errors and zero warnings on `scripts/script_contract_linter.py --strict`.
- Implement `scripts/predev_bench.py`:
  - Positional `engagement_dir` (and optional `--design-report <aidor.json>`, `--execution-report <friction_bench.json>`, `--json`, `--help`).
  - Follow the `friction_bench.py` no-composite-score design: report separate deterministic metrics, reporting explicit `"n/a"` (plus reason/source) whenever an input artifact is absent rather than guessing zeroes.
  - Measure:
    1. `owner_questions` (from design packages / specs / `manifest*.md` / elicitation logs)
    2. `gate_review_rounds` (audit/gate rounds observed across `manifest*.md` / `audits/*-verdict.md`)
    3. `blocking_open_questions` (`status != "RESOLVED"` `BLOCKING` hot spots / `POR_DEFINIR` counts from design packages or `n/a` when none supplied)
    4. `class_escalation_rate` (`S->M->L` work class changes across `specs/*.md` / `manifest*.md`)
    5. `aidor_first_pass_rate` (pass vs failure rounds from supplied AI-DoR / design reports, or `n/a`)
    6. `spike_count` & `spike_disposal_rate` (ratio of `code_discarded: true` across `throwaway_code_spike` records, or `n/a` when zero throwaway spikes)
    7. `post_handoff_design_defects` (from `handoff*.md` / `audits/` or linked execution report)
    8. `scope_deviations` (from `audits/*-report.md` envelopes or `handoff*.md`)
  - When `--execution-report <json>` is given, validate JSON and emit an `execution_comparison` section keyed by `engagement_id` comparing Pre-Dev vs execution metrics side by side without collapsing into a composite score.
- Implement `tests/test_predev_bench.py`:
  - Declare `SCRIPT_CONTRACT_EXEMPT = {"C2": "unittest module, not a CLI tool", "C3": "unittest module, not a CLI tool"}`.
  - Test `--help`, missing directory non-zero exit, real input `planning/upstream-ai-standard --json`, `"n/a"` reporting on empty/partial engagement directories, full synthetic engagement with design package + spikes + `--execution-report` correlation, and deterministic output parity.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1`, `S3` | `tests/test_predev_bench.py` passes all tests covering `--help`, `--json`, `"n/a"`, metrics, and execution linkage | `py -m unittest tests.test_predev_bench` exits `0` |
| A2 | `S1`, `S2` | `scripts/predev_bench.py planning/upstream-ai-standard --json` exits `0` and emits deterministic JSON metrics | Real-input run exits `0` |
| A3 | `guard` | Strict Script Contract linter passes with 0 errors and 0 warnings | `py scripts/script_contract_linter.py scripts/predev_bench.py tests/test_predev_bench.py --strict` exits `0` |

**Acceptance command:**

```bash
py -m unittest tests.test_predev_bench; if ($LASTEXITCODE -eq 0) { py scripts/predev_bench.py planning/upstream-ai-standard --json }; if ($LASTEXITCODE -eq 0) { py scripts/script_contract_linter.py scripts/predev_bench.py tests/test_predev_bench.py --strict }
```

## 4. Rollback

Remove `scripts/predev_bench.py` and `tests/test_predev_bench.py`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Missing artifacts reported as `0` instead of explicit `"n/a"` | MEDIUM | Default unobserved metrics explicitly to `"n/a"` with reason string unless concrete evidence is parsed | `cs-tooling-engineer` |
| R2 | Spanish domain strings trigger linter `C7`/`C8` warnings | LOW | Normalize/skip non-ASCII strings cleanly and keep all source/output text pure ASCII English | `cs-tooling-engineer` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `scripts/predev_bench.py` | Offline stdlib Pre-Dev benchmark (`--help`, `--json`, no composite score, explicit `"n/a"`) |
| S2 | `scripts/predev_bench.py`, `planning/upstream-ai-standard/audits/HUB-TLG-921-obs.json` | 9 separate Pre-Dev metrics + optional `--execution-report` (`friction_bench.py`) engagement correlation |
| S3 | `tests/test_predev_bench.py` | 11/11 `unittest` suite (`SCRIPT_CONTRACT_EXEMPT` for `C2`/`C3`), linter `--strict` 0 errors/0 warnings |

- Result: PASS (`HUB-TLG-921` verified; pending `HUB-SEC-921` audit)
- Dispatches: 1/3 (`15b57044-0342-4e3d-ac92-bdf89c681349`)
- Checks: `handoff_envelope_validator.py` flagged `ENV004` only on two extra repo-wide runs (`validate_repo.py` and `unittest discover -s tests`) due solely to expected pre-compile `REGISTRATION` drift awaiting `HUB-CTX-922` (accepted per W2 plan; all spec checks `A1`-`A3` pass); git snapshot unchanged; SHA-256 verified (`ef6b2670...` & `a58aa641...`); `py -m unittest tests.test_predev_bench` PASS (11 tests); `py scripts/predev_bench.py planning/upstream-ai-standard --json` PASS (`planning/upstream-ai-standard/audits/HUB-TLG-921-obs.json`); `py scripts/script_contract_linter.py ... --strict` PASS (0 errors, 0 warnings)
- Audit: `PASS_WITH_RISKS` (`HUB-SEC-921` Cycle 2 `planning/upstream-ai-standard/audits/HUB-SEC-921-c2-verdict.md`: `predev_bench.py` full lines `1-892` directly verified clean, `0` findings on this item)
- Close reason: Implementation complete and parent-verified; queued for independent audit under `HUB-SEC-921`
