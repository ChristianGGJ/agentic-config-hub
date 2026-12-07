# HUB-ARC-911 - Normative upstream-agentic-standard specs, schemas, profile, and fixtures

| Field | Value |
|---|---|
| Work item | `HUB-ARC-911` (`standards/**` lane) |
| Engagement / wave | `upstream-ai-standard` / `W1` |
| Single owner | `cs-agentic-system-architect` |
| Work class | `L` (orchestrator-owned; covers contracts others consume and gated standards; never Class S) |
| Delegation reason | lane ownership (`standards/**` belongs to `cs-agentic-system-architect`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w1.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `none` (`standards/**` is inside `cs-agentic-system-architect` lane; `HUB-SEC-911` provides independent audit) |
| Depends on | `Gate G1` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | Orchestrator lane execution; `max_iterations` 3 |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "Hay que agregar tambien el paradicma ampliado de Organic-Driven Development"
> - `2026-12-07`, `chat`

> "ok procede con las recomendaciones"
> - `2026-12-07`, `gate G1`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo" | Author normative specs `spec-up-01`..`spec-up-06`, conformance schemas, and traceability matrix covering pre-development discovery, modeling, FSMs, contracts, UX, slicing, and AI-DoR. |
| S2 | "agregar tambien el paradicma ampliado de Organic-Driven Development" | Embed the 8 Expanded ODD / GPD mechanisms (proportionality `S/M/L/IRREVERSIBLE`, evidence budget/S9, verbatim intent chain, lossless blocking prompts, `DESIGN-LOG.md`, `EXP->OBS` spikes, tiered audit + Operating Envelope, predev benchmarking & closure) in `spec-up-01`..`spec-up-06` and `wave1_sources_catalog.md`. |
| S3 | "ok procede con las recomendaciones" | Ship `standards/upstream-agentic-standard/` (including `enterprise-erp` profile and 1 valid + 5 invalid conformance fixtures) and register it in `standards/CLAUDE.md` (count `7 -> 8`, `<= 200` lines). |

## 1. Scope

**Files written by the owner:** `standards/upstream-agentic-standard/context/wave1_sources_catalog.md`, `standards/upstream-agentic-standard/spec/spec-up-01-proportional-discovery-brownfield.md`, `standards/upstream-agentic-standard/spec/spec-up-02-business-flows-domain-modeling.md`, `standards/upstream-agentic-standard/spec/spec-up-03-state-machines-data-model.md`, `standards/upstream-agentic-standard/spec/spec-up-04-ux-contracts-traceability.md`, `standards/upstream-agentic-standard/spec/spec-up-05-slicing-handoff-aidor.md`, `standards/upstream-agentic-standard/spec/spec-up-06-profiles-compilation-conformance.md`, `standards/upstream-agentic-standard/conformance/README.md`, `standards/upstream-agentic-standard/conformance/traceability_matrix.md`, `standards/upstream-agentic-standard/conformance/schemas/design-package.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/state-machine.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/domain-data-model.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/contracts-ui.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/aidor-report.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/profile.schema.json`, `standards/upstream-agentic-standard/conformance/schemas/spike-record.schema.json`, `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`, `standards/upstream-agentic-standard/conformance/tests/valid/coni-minimal-design-package.json`, `standards/upstream-agentic-standard/conformance/tests/invalid/pbi-tech-leak.json`, `standards/upstream-agentic-standard/conformance/tests/invalid/fsm-deadend-and-missing-guard.json`, `standards/upstream-agentic-standard/conformance/tests/invalid/ownership-collision-r44.json`, `standards/upstream-agentic-standard/conformance/tests/invalid/pdf-rule-contradiction.json`, `standards/upstream-agentic-standard/conformance/tests/invalid/blocking-open-question.json`, `standards/CLAUDE.md`.
**Written by someone else:** `none`.
**Out of scope:** any Python scripts (`scripts/`), tests (`tests/`), skills (`skills/`), agents (`agents/`), `context/`, `ecosystems/`, and any git write.

## 2. Content

- All 24 files must be written in English and pure ASCII (`ord(c) <= 127`).
- `wave1_sources_catalog.md` records URLs and publication/access dates for every external source cited (`Spec Kit`, `Kiro EARS`, `OpenSpec`, `Boeckeler/Fowler`, `Gentle-AI ODD`, `Majors ODD`, `Grimm ODD`, `ISO 34503`, `Brandolini`, `Evans`, `Brown C4`, `arc42`, `Nygard ADR`, `OpenAPI/AsyncAPI`) plus internal repo evidence (`blueprint.md`, `purchase-order-redesign.md`, `scope.md`).
- `spec-up-01`..`spec-up-06` use RFC 2119 normative keywords (`MUST`, `MUST NOT`, `SHOULD`, `MAY`), preserve `I1`-`I8` and `I-UP-01..05`, and formalize layers `U1`-`U6`, Two-Scale model, 8 Expanded ODD mechanisms, canonical JSON + deterministic compiler, `enterprise-erp` profile, and `predev_bench.py` contract.
- All 7 JSON schemas conform to Draft 2020-12 and align field names consistently with `enterprise-erp.json` and the 6 conformance fixtures (`valid/coni-minimal-design-package.json` + 5 `invalid/*.json` fixtures).
- `standards/CLAUDE.md` adds `8. **upstream-agentic-standard/**` with count updated `7 -> 8` and total lines `<= 200`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1`, `S2` | All 24 scope files exist on disk | `py` file-existence check exits `0` |
| A2 | `S1`, `S3` | All 14 `.json` files (7 schemas, 1 profile, 6 fixtures) parse cleanly with `json.load` | `py` JSON parse check exits `0` |
| A3 | `guard` | All 24 scope files are 100% pure ASCII (`ord(c) <= 127`) | `py` ASCII check exits `0` |
| A4 | `S3` | `standards/CLAUDE.md` lists `upstream-agentic-standard/`, says `8 standards`, and has `<= 200` lines | `py` check exits `0` |
| A5 | `guard` | Repo quality gate stays green | `py scripts/validate_repo.py` exits `0` |

| Observation | Value |
|---|---|
| Observation | `exempt: standard` (normative documents, schemas, and fixtures; verified downstream by `HUB-SEC-911` and `HUB-TLG-911`..`913`) |

**Acceptance command:**

```bash
py -c "import json, pathlib; files=[...]; assert all(pathlib.Path(f).is_file() for f in files); [json.loads(pathlib.Path(f).read_text(encoding='utf-8')) for f in files if f.endswith('.json')]; assert all(ord(c)<=127 for f in files for c in pathlib.Path(f).read_text(encoding='utf-8')); cl=pathlib.Path('standards/CLAUDE.md').read_text(encoding='utf-8'); assert 'upstream-agentic-standard/' in cl and '8 standards' in cl and len(cl.splitlines())<=200" && py scripts/validate_repo.py
```

## 4. Rollback

Delete `standards/upstream-agentic-standard/` and copy `planning/upstream-ai-standard/baseline-w1/standards__CLAUDE.md` back to `standards/CLAUDE.md`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | Orchestrator writes `standards/**` without peer production | HIGH | Independent `HUB-SEC-911` verdict bound to `sha256` before `HUB-TLG-911` | `cs-agent-security-auditor` |
| R2 | Schema keys drift from fixture or validator expectations | MEDIUM | Author schemas and all 6 fixtures in the same atomic item and cross-check every key before `HUB-SEC-911` | `cs-agentic-system-architect` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |
| r2 | `2026-12-07` | Remediated `SEC911-01`..`SEC911-10` from `HUB-SEC-911` c1 |
| r3 | `2026-12-07` | Micro-patch: added missing `BR-*`/`INV-*` `closure_targets[]` rows in 5 invalid fixtures (`SEC911-05`), `none` justification guard in `design-package.schema.json` (`SEC911-10(1)`), and README clarifications (`SEC911-11`) |

## 7. Closure

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `standards/upstream-agentic-standard/spec/spec-up-01..06.md`, `standards/upstream-agentic-standard/conformance/` | Normative specs, schemas, and traceability matrix (`SPEC-UP-01`..`06`) |
| S2 | `standards/upstream-agentic-standard/spec/spec-up-01-proportional-discovery-brownfield.md`, `standards/upstream-agentic-standard/context/wave1_sources_catalog.md` | Expanded ODD / GPD mechanisms and verified source catalog |
| S3 | `standards/CLAUDE.md`, `standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json`, `standards/upstream-agentic-standard/conformance/tests/` | Updated standards index (`8 standards`, 184 lines), profile, and 6 fixtures |

- Result: PASS (`HUB-SEC-912` `PASS_WITH_RISKS`; `SEC911-05`, `SEC911-10(1)`, `SEC911-11` `CONFIRMED-FIXED`; closed awaiting Wave 1 Final Gate)
- Dispatches: 2/3 (`HUB-SEC-911` c1 `17001778-58b5-4d96-8623-6a96acade2a2`, c2 `b3458224-dab8-4e99-8b3e-823385cb77f7`; `r3` verified in `HUB-SEC-912`)
- Checks: 24/24 files exist and pure ASCII (`0` non-ASCII); 14/14 `.json` parse; `standards/CLAUDE.md` lists `8 standards` (184 lines); `py scripts/validate_repo.py` PASS
- Audit: `HUB-SEC-911` c1 `FAIL` (`audits/HUB-SEC-911-verdict.md`) -> `r2` -> `HUB-SEC-911` c2 `PASS_WITH_RISKS` (`audits/HUB-SEC-911-c2-verdict.md`) -> `r3` verified `CONFIRMED-FIXED` in `HUB-SEC-912` (`audits/HUB-SEC-912-verdict.md`)
- Close reason: Normative standard, schemas, profile, and conformance fixtures complete (`r3`) and independently verified (`HUB-SEC-912`); awaiting Wave 1 Final Gate
