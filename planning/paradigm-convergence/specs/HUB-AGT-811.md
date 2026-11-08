# HUB-AGT-811 - the work-item spec carries the owner's request verbatim, S# requirements, a Proves column and a testing-cardinality rule

| Field | Value |
|---|---|
| Work item | `HUB-AGT-811` |
| Engagement / wave | `paradigm-convergence` / W1 |
| Single owner | `cs-agent-designer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-11-08` |
| Phase authorized | `4` |
| Gated files | `none` |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 40 tool calls (30 child + 10 parent verification); `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Vamos a analizar el cambiar el paradicma del ecosistema, lanza a dos agentes a buscar informacion del ODD para compararlo con SDD y comparar para mejorar los estandares de ecosistemas con esto"
>
> 2026-11-08, chat: "ok escribe el blueprint desde las mejoras a extraer de los demas paradicmas revisados hasta lo extraido de Gentle-AI."
>
> 2026-11-08, gate 1: "ok aprobado, procede con W1"
>
> 2026-11-08, disposition D-SEC811 (appended for audit cycle 2): "ok procede con las recomendaciones"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mejorar los estandares de ecosistemas" | The spec template, which every hub and ecosystem engagement copies, keeps the owner's words intact from request to verdict (blueprint IMP-01, IMP-02) |
| S2 | "las mejoras a extraer de los demas paradicmas revisados hasta lo extraido de Gentle-AI" | Acceptance rows trace to the requirement they prove, and tests are sized by rule, not by habit (blueprint IMP-02, IMP-08) |

## 1. Scope

**Files written by the owner:** `templates/work-item-spec.md`, `skills/spec-driven-workflow/SKILL.md`.
**Written by someone else:** `planning/paradigm-convergence/**` - the orchestrator.
**Out of scope:** every other file, in particular `skills/subagent-briefing/**` (the briefing tooling that will quote the new section is HUB-TLG-811, after this item), `context/**`, `agents/**`, and cleaning the skill's pre-existing non-ASCII characters (leave them; add none). If the change needs another file, stop and report it in the envelope instead of writing it.

## 2. Content

Write every rule in the hub's own words. Do not copy text from Gentle-AI or any external source (manifest risk R6).

1. **`templates/work-item-spec.md` - new section `## 0. Original request`,** placed after the field table and before `## 1. Scope`. It instructs the orchestrator to:
   - paste the owner's request, order or gate answer **verbatim**, in the owner's language, as a quote block with date and channel (chat, gate, ticket), one quote per order;
   - treat the quote as **immutable** after issue: a changed order is appended as a new dated quote, never edited into the old one;
   - follow it with an S# table whose header is exactly `| S# | Owner's words (verbatim quote) | Requirement derived for this item |`; each S# quotes the fragment of the owner's words it derives from;
   - resolve a conflict between section 0 and section 2 in favor of section 0, by escalating to the owner rather than choosing.
   Keep the instructions inside the template's existing guidance style (the top comment or short prose in the section); the filled example rows use placeholders like the rest of the template.
2. **`templates/work-item-spec.md` - acceptance table.** The header of the section 3 table becomes exactly `| # | Proves | Criterion (machine-checkable) | Check |`. `Proves` names the S# ids the row proves; a row that proves no S# (a regression guard, a contract check) says `guard`. Update the placeholder rows to the new column count.
3. **Testing-cardinality rule,** stated in both files in the hub's words and containing these exact phrases (any case): `one RED test per requested rule`, `one regression test per touched option`, `no other cases`. Meaning: one failing-first test for each rule the owner asked for, covering the cases that rule names; one test proving the previous behavior still holds for each existing command, option or interface the change touches; nothing else, so the test set is sized by the request, not by habit. In the template, put it in the guidance of section 3. In `skills/spec-driven-workflow/SKILL.md`, put it in "Phase 4: Generate Tests".
4. **Unchanged:** the field-table rows and their labels, the headings `## 1. Scope` to `## 6. Revisions` and their order, the `**Files written by the owner:**` label (the briefing builder parses it), and the acceptance-command block. The skill stays self-contained: no new reference to `templates/`, `../` or any hub path in `SKILL.md`.
5. Add a revision note to the template only if it already carries a change log (it does not today; then add none).

**Cycle 2 (audit HUB-SEC-811, decision D-SEC811).** Rewrite in the hub's words:

6. **F3 - the cardinality rule must not forbid tests it names.** In both files replace `no other cases` with the phrase `no further cases without a stated reason`, and add the sentence-fragment `contract checks and adversarial tests of a gate tool are always permitted`. In the skill, rule 4 of "Phase 4: Generate Tests" says `All RED tests MUST fail initially` (not all tests), and the exit criteria say that `regression tests pass` from the start while every RED test fails.
7. **F2, option (b).** In section 0 of the template add one sentence: when the owner's words contain a command the briefing auditor forbids (a literal git or `gh` write), the orchestrator must `escalate` to the owner and `never paraphrase` the quote. One sentence containing the word `command`, `escalate` and `never paraphrase`.

## 3. Acceptance

| # | Proves | Criterion (machine-checkable) | Check |
|---|---|---|---|
| A1 | S1 | headings `## 0. Original request` to `## 6. Revisions` present, in order | `planning/paradigm-convergence/checks/HUB-AGT-811.py` A1 |
| A2 | S1 | section 0 requires a verbatim, immutable quote | same script, A2 |
| A3 | S1 | an S# table header naming a verbatim quote, before Acceptance | same script, A3 |
| A4 | S2 | acceptance header is `\| # \| Proves \| Criterion (machine-checkable) \| Check \|` | same script, A4 |
| A5 | S2 | the three cardinality phrases in both files | same script, A5 |
| A6 | guard | template ASCII; SKILL.md gains no non-ASCII line | same script, A6 |
| A7 | guard | field rows intact; SKILL.md gains no hub-path reference | same script, A7 |
| A8 | guard | `python scripts/validate_repo.py` exit 0 (parent only, after the recompile; skipped with `--child`) | same script, A8 |
| A9 | S1 | section 0: an order carrying a forbidden command is escalated, never paraphrased | same script, A9 |
| A10 | S2 | skill rule 4 applies to RED tests only | same script, A10 |
| A11 | S2 | skill exit criteria let regression tests pass | same script, A11 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/paradigm-convergence/checks/HUB-AGT-811.py
```

Proven FAIL before the change on 2026-11-08 (A1-A5 FAIL; A6-A8 guards PASS). Cycle 2 rows proven FAIL on the cycle-1 files (A5 new wording, A9-A11).

**The child runs `py planning/paradigm-convergence/checks/HUB-AGT-811.py --child`** (A8 skipped: it depends on the registration the parent recompiles, decision D-ESC-1) and declares `success_predicate` only if that exits 0. The parent re-runs the full command after the recompile. HTML comments are stripped before any phrase is searched.

## 4. Rollback

Both files are tracked; baseline copies with sha256 under `planning/paradigm-convergence/baseline/` (`SHA256SUMS`). Rollback is copying them back (or the owner's `git restore templates/work-item-spec.md skills/spec-driven-workflow/SKILL.md`). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The new section breaks the briefing builder before HUB-TLG-811 lands | LOW | orchestrator: the builder reads only its configured sections (1-3) and the field rows, both unchanged (A1, A7) |
| R2 | A verbatim quote in another language conflicts with the English-only rule | LOW | the template states the quote stays in the owner's language; it is evidence, not prose of the repo |
| R3 | The cardinality rule is read as a ban on necessary edge-case tests | MEDIUM | the rule covers "the cases that rule names"; HUB-SEC-811 reviews the wording |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-08 | Issued |
| r2 | 2026-11-08 | Cycle 2 after HUB-SEC-811: F3, F2 (b); A5 reworded, A9-A11 added; `--child` mode (D-ESC-1, D-SEC811) |
