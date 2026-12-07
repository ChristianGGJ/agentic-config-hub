# HUB-PLN-921 - Add enterprise-erp Profile to blind-spot-audit

| Field | Value |
|---|---|
| Work item | `HUB-PLN-921` (`skills/blind-spot-audit/` lane) |
| Engagement / wave | `upstream-ai-standard` / `W2` |
| Single owner | `cs-project-planner` |
| Work class | `M` (domain profile asset extending `blind-spot-audit` with ERP triggers so non-ERP artifacts stay unaffected) |
| Delegation reason | lane ownership (`skills/blind-spot-audit/**` excl. `*.py` belongs to `cs-project-planner`) |
| Issued by | `cs-agentic-system-architect`, from `manifest-w2.md` approved at Gate G1 on `2026-12-07` |
| Phase authorized | `4` |
| Gated files | `none` (`skills/blind-spot-audit/**` non-script files are inside `cs-project-planner` lane) |
| Depends on | `HUB-CTX-921` |
| Ledger state at issue | `assigned`, cycles `0/3`, score `-` |
| Budget | `40` tool calls, `max_iterations` 3, `deadline` single turn |

## 0. Original request

> "Vamos a investigar una base para un estandar de planificacion y diseño para tener una excelente y solida base antes de proseder con el desarrollo ejecutado con agentes IA. Esa parte es lo que no estamos cubriendo en nuestros ecosystemas actuales y en lo que mas se esta sufriendo en ecosistemas como el del Consede ERP que son solo para la ejecucion de tareas de desarrollo y no para planificacion, entonces tenemos que ver como complementar los ecosistemas para planificar, diseñar y modelar antes de usar los sistemas de ejecucion del desarrollo"
> - `2026-12-07`, `chat`

> "(Recommended) 4 olas ordenadas (respetando B1-B2): Ola 1 Estándar normativo + Esquema del Design Package + Compilador/Validadores core; Ola 2 Skills atómicas Pre-Dev (brownfield-recon, domain-modeling-blueprint, state-machine-spec, contract-first-design, spike-protocol, perfil enterprise-erp en blind-spot-audit) + agente cs-solution-designer + predev_bench.py; Ola 3 Workflows Pre-Dev del Hub + plantilla de ecosistema Studio independiente + actualización del ecosystem-standard; Ola 4 Piloto separado en plano de producto sobre consede-erp (pack embebido + business-analyst-agent + 1 módulo/cambio real validado de punta a punta)"
> - `2026-12-07`, `grill-me Q8`

> "aprovado y comits hechos"
> - `2026-12-07`, `gate G1`

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "perfil enterprise-erp en blind-spot-audit" | Create `skills/blind-spot-audit/assets/profiles/enterprise-erp.json` following `assets/profile-template.json` and `references/profile_authoring_guide.md`. |
| S2 | "complementar los ecosistemas para planificar, diseñar y modelar" | Cover ERP blind-spot domains (multi-tenant isolation, fiscal/accounting invariants, RBAC permissions, destructive backfill/migrations, reconciliation idempotency, UX aggregated-view/design-system gaps, audit trail/immutability) gated by profile-level `"triggers"` so non-ERP briefs stay unaffected. |
| S3 | "aprovado y comits hechos" | Update `skills/blind-spot-audit/SKILL.md` and `skills/blind-spot-audit/README.md`, keep all 3 files pure ASCII English with zero cross-skill refs (`F1`), and pass `coverage_gap_scanner.py`. |

## 1. Scope

**Files written by the owner:** `skills/blind-spot-audit/assets/profiles/enterprise-erp.json`, `skills/blind-spot-audit/SKILL.md`, `skills/blind-spot-audit/README.md`.
**Written by someone else:** `none`.
**Out of scope:** `skills/blind-spot-audit/scripts/**`, any `.py` file, any other skill directory, `standards/**`, `context/**`, `ecosystems/**`, and any git write.

## 2. Content

- Read `skills/blind-spot-audit/SKILL.md`, `skills/blind-spot-audit/README.md`, `skills/blind-spot-audit/references/profile_authoring_guide.md`, `skills/blind-spot-audit/assets/profile-template.json`, `skills/blind-spot-audit/assets/profiles/ecommerce.json`, and `skills/blind-spot-audit/assets/sample_brief.md`.
- Create `skills/blind-spot-audit/assets/profiles/enterprise-erp.json`:
  - Top-level `"profile": "enterprise-erp"`, descriptive `"description"`, profile-level `"triggers"` matching ERP context (e.g. `\\bERP\\b`, `multi-?tenant`, `reconciliation`, `fiscal`, `ledger`, `chart of accounts`, `audit trail`, `module anchor`, etc. — verify non-ERP `assets/sample_brief.md` does NOT trigger unrequested findings under default `--profiles`), and `"concerns"` array covering:
    1. Multi-tenant scoping and local vs global route boundaries (`CRITICAL`)
    2. Fiscal, ledger, and double-entry accounting invariants (`CRITICAL`)
    3. Permission and role-based access control on mutations (`CRITICAL`)
    4. Reconciliation idempotency, replay safety, and external gateway matching (`HIGH`)
    5. Destructive backfill, schema migration, and ADR rollback gates (`HIGH`)
    6. UX aggregated-view read-only policy and design-system gap governance (`HIGH`)
    7. Immutable audit trail and approval provenance (`MEDIUM`)
  - Every concern uses valid Python regex indicators, `prerequisite_note` where needed, and non-empty `seed_question`.
- Update `skills/blind-spot-audit/SKILL.md` and `skills/blind-spot-audit/README.md` to list `enterprise-erp` alongside the existing 5 shipped profiles (`6` total) while keeping pure ASCII English and zero cross-skill refs (`F1`).

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | `S1`, `S2` | `coverage_gap_scanner.py` loads `enterprise-erp` cleanly under `--select enterprise-erp --json` on `assets/sample_brief.md` | `py skills/blind-spot-audit/scripts/coverage_gap_scanner.py skills/blind-spot-audit/assets/sample_brief.md --profiles skills/blind-spot-audit/assets/profiles --select enterprise-erp --json` exits `0` |
| A2 | `S2` | Default `--profiles` scan over non-ERP `assets/sample_brief.md` does not trigger false-positive `enterprise-erp` `missing` findings (profile triggers skip or pass cleanly) | Default `--profiles` check exits `0` without spurious `enterprise-erp` missing findings |
| A3 | `S3`, `guard` | All 3 modified/created files are pure ASCII English (`ord(c) <= 127`), valid JSON, and list `enterprise-erp` in `SKILL.md` and `README.md` with zero `F1` cross-skill refs | Python check exits `0` |

**Acceptance command:**

```bash
py skills/blind-spot-audit/scripts/coverage_gap_scanner.py skills/blind-spot-audit/assets/sample_brief.md --profiles skills/blind-spot-audit/assets/profiles --select enterprise-erp --json; if ($LASTEXITCODE -eq 0) { py -c "import json, pathlib, re; p=json.loads(pathlib.Path('skills/blind-spot-audit/assets/profiles/enterprise-erp.json').read_text(encoding='utf-8')); assert p['profile']=='enterprise-erp' and len(p.get('triggers',[]))>=3 and len(p['concerns'])>=6; files=['skills/blind-spot-audit/assets/profiles/enterprise-erp.json','skills/blind-spot-audit/SKILL.md','skills/blind-spot-audit/README.md']; assert not [f for f in files if any(ord(c)>127 for c in pathlib.Path(f).read_text(encoding='utf-8'))]; print('PLN_921_OK')" }
```

## 4. Rollback

Delete `skills/blind-spot-audit/assets/profiles/enterprise-erp.json` and restore `SKILL.md` + `README.md` from `planning/upstream-ai-standard/baseline-w2/`.

## 5. Risks

| id | Risk | Severity | Mitigation | Owner |
|---|---|---|---|---|
| R1 | `enterprise-erp` triggers accidentally match non-ERP `sample_brief.md` or `sample_plan.json` | MEDIUM | Use ERP-specific `"triggers"` and test both `sample_brief.md` and `sample_plan.json` without `--select` before handoff | `cs-project-planner` |
| R2 | Invalid regex pattern in `indicators` or `triggers` | LOW | Verify via `coverage_gap_scanner.py` compilation and JSON run | `cs-project-planner` |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | `2026-12-07` | Issued |

## 7. Closure
<!-- Filled by the parent only after verification, never left blank when closing. -->

| S# | Durable knowledge lives in | Pointer |
|---|---|---|
| S1 | `skills/blind-spot-audit/assets/profiles/enterprise-erp.json` | Valid ERP blind-spot profile (`15` triggers, `7` CRITICAL/HIGH/MEDIUM concerns) |
| S2 | `skills/blind-spot-audit/assets/profiles/enterprise-erp.json`, `planning/upstream-ai-standard/audits/HUB-PLN-921-obs.json` | ERP-triggered activation preserving non-ERP `sample_brief.md` / `sample_plan.json` zero false positives |
| S3 | `skills/blind-spot-audit/SKILL.md`, `skills/blind-spot-audit/README.md` | Updated shipped profile catalogs (`6` profiles), pure ASCII, zero `F1` cross-skill refs |

- Result: PASS (`HUB-PLN-921` verified; pending `HUB-SEC-921` audit)
- Dispatches: 1/3 (`1c469331-6fea-4b3f-9126-941d6ee49377`)
- Checks: `handoff_envelope_validator.py` PASS (0 findings); git snapshot unchanged; all 3 SHA-256 verified; `coverage_gap_scanner.py --select enterprise-erp --json` PASS (`planning/upstream-ai-standard/audits/HUB-PLN-921-obs.json`); non-ERP `sample_brief.md` / `sample_plan.json` zero `enterprise-erp` findings PASS; ASCII/`F1` checks PASS
- Audit: `PASS_WITH_RISKS` (`HUB-SEC-921` Cycle 2 `planning/upstream-ai-standard/audits/HUB-SEC-921-c2-verdict.md`: `enterprise-erp.json` & opt-in isolation verified clean, `0` findings on this item)
- Close reason: Implementation complete and parent-verified; queued for independent audit under `HUB-SEC-921`
