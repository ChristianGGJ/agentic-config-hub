# HUB-SEC-813: H4 audit verdict on the final W1 audit (HUB-TLG-812, the HUB-SEC-812 fixes, integration, section 0a)

**Overall: PASS_WITH_RISKS.** Two MEDIUM findings and no CRITICAL or HIGH.
- The parent's acceptance check for HUB-TLG-812 has a row (A4) that cannot fail.
- The new test guards row labels, not what the clauses say.

All seven HUB-SEC-812 findings in scope are confirmed fixed.

**Coverage.**

Read in full:
- `tests/test_stale_rules.py`
- `checks/snap.py`, `recompile.py`, `owner_quotes.py`, `HUB-ARC-811.py`, `HUB-AGT-812.py` and `HUB-TLG-812.py`
- `manifest.md`
- `audits/HUB-SEC-812-verdict.md`
- `audits/W1-integration.txt`
- `specs/HUB-TLG-812.md`, which is not on the Reviewed line, so it has no attached hash

Read in part:
- `context/spawn-contract.md` lines 96-105, plus a grep of lines 92 and 212
- `agents/cs-agentic-system-architect.md` lines 109-111, by grep

Greps:
- `agents/cs-agent-security-auditor.md:165`
- `## Change Log` headings in `context/*.md`, `AGENTS.md`, `CLAUDE.md` and `agents/cs-*.md`
- `S1-S8` across the repo, excluding `planning/` and `ecosystems/`

The diff of the contract against its baseline comes from the parent's attachment; I did not read the baseline copy. I executed nothing: every exit code is the parent's or comes from reading the code. Tool calls used: 17 of 30.

## 1. Disposition table (HUB-SEC-812)

| id | Disposition | Evidence |
|---|---|---|
| N1 | CONFIRMED-FIXED | `spawn-contract.md:105` now says: "A trigger declared in the child's agent file or in its spec belongs to the list too, and when two apply the stricter wins. A residual risk recorded in `open_risks`, or an action proposed under `awaiting_human_order`, at the end of a completed deliverable does not by itself fire this trigger." A LOW wording residual is under C1. |
| N8 | CONFIRMED-FIXED | `spawn-contract.md:92` S9: "is reported in the envelope under `open_risks`". |
| N5 | CONFIRMED-FIXED | `owner_quotes.py:52-55`: a spec whose section 0 holds no quote fails with "<no owner quote in section 0>". `:18-30` reads both the template's form (the `> - ` attribution line is skipped) and the one-line form. Membership is exact set equality (`:57`), so a paraphrase fails closed. The parent's probe agrees. One residual is outside N5: see O1. |
| N6 | CONFIRMED-FIXED | `snap.py:33` runs `git status --porcelain=v1 -uall --ignored -z`. `:40` decodes UTF-8 with surrogateescape. `:42-43` skips the source field of a rename or copy, which is the right handling for `-z`. The parent's probe agrees. |
| N7 | CONFIRMED-FIXED | `recompile.py:48` takes the snapshot before the dry-run ("first, so every later write is observed (N7)"). `:79-80` adds the evidence files and the baseline copies to `own`. The docstring (`:10-11`) says the check compares paths only and that the compiler's `--check` covers content. |
| N9 | CONFIRMED-FIXED | `HUB-ARC-811.py:33` strips HTML comments. A1 and A2 are anchored to their table rows (`:37,40`), A3 to sentences (`:46`), and A4 to the checking-order paragraph (`:50`). `HUB-AGT-812.py:38-39,72` now compares sets of non-ASCII lines. One residual: neither check tests the 1.2.1 sentences (see T1). |
| N2 attachment practice | CONFIRMED-FIXED | The attachment hashes all 11 paths on the spec's Reviewed line, including the integration output. The "baseline copy" named on that line has no hash; I did not read it and relied on the attached diff instead. |
| N2 wording, N3, N4, F8 residual | DEFERRED (W2) | By decision D-SEC812 (`manifest.md:223-224`). |

## 2. Findings

| id | Sev | Item | Evidence | Finding | Proposed fix | To |
|---|---|---|---|---|---|---|
| K1 | MEDIUM | checks (`HUB-TLG-812.py`) | `HUB-TLG-812.py:40-44` `mirror()` copies only the files in the check's own lists. Those lists have no `CLAUDE.md` and no `skills/spec-driven-workflow/SKILL.md`. `test_stale_rules.py:74-75` reports any missing non-glob FORBIDDEN file. `HUB-TLG-812.py:72` reads `if not mod.scan(tmp): probes_ok = False` | **A4 cannot fail.** In the check's mirror, `scan(tmp)` always returns at least two "missing file (forbidden literal ...)" findings: one for `CLAUDE.md` and one for `skills/spec-driven-workflow/SKILL.md`. That happens before any literal is injected or removed. So every probe passes whether or not `scan` detects the mutation. The ledger's "full acceptance PASS 7/7" includes a row that proves nothing. The module's own tests (`test_stale_rules.py:113-121`) do assert the specific literal, using a complete mirror, and by reading `scan` I confirm that detection works today. So nothing is hidden now; the acceptance evidence is vacuous. | Mirror with the module's own `_mirror()`. First assert that `scan(tmp) == []` on the unmodified mirror. Then assert that the injected or removed literal appears in the findings, as the unittest does. Prove that it FAILS by breaking `scan`. | orchestrator (W2) |
| T1 | MEDIUM | HUB-TLG-812 | `test_stale_rules.py:21` `("context/spawn-contract.md", "\| S9 \|")`; `:29` `"Audited files"`. Docstring `:4-5`: "it guards the presence of the clauses". Spec `HUB-TLG-812.md:40` fixed these literals | **Most REQUIRED literals are labels, not clauses, and the 1.2.1 additions have no guard.** `\| S9 \|` still matches if S9's text is inverted (for example "a finding may widen a grant"). `Audited files` still matches if the "malformed" sentence goes. "The list is closed" still matches if the 1.2.1 sentences about agent-file triggers and the `open_risks` exemption are deleted. `HUB-ARC-811.py` A1 and A2 test the S9 row and the eleven triggers, but not 1.2.1. That check is an engagement check: neither the suite nor `validate_repo.py` runs it. After W1 closes, `test_stale_rules.py` is the only lasting guard, and its docstring says it guards "the clauses". The test still proves text, but less text than it claims. The literals came from the parent's spec; the child delivered them exactly. | Add the clause text as REQUIRED literals: "A finding never widens a grant", "under `open_risks`", "belongs to the list too", "the stricter wins", and "A verdict without this table is malformed". Or reword the docstring to "guards marker literals of the clauses". | orchestrator (spec) -> cs-tooling-engineer (W2) |
| T2 | LOW | HUB-TLG-812 | `test_stale_rules.py:69` (REQUIRED: whole-file substring); `:50-59` (exemption runs from `## Change Log` to the next `## ` line); `spawn-contract.md:208` (the Change Log is the last section) | **The REQUIRED and FORBIDDEN rules are asymmetric, and the exemption is wider than "Change Log rows".** A REQUIRED literal passes when it sits in an HTML comment, a Change Log row or an unrelated section; comments are not stripped, unlike in `HUB-AGT-812.py`. The FORBIDDEN exemption covers every line up to the next level-2 heading, not only table rows. In files whose Change Log is last, that runs to the end of the file, so a live stale rule appended after the log table, or under a `### ` subheading inside it, is exempt. Heading detection also ignores code fences. No test proves where the exemption ends. Answers to Q2: `scan` fails closed. A missing file is a finding. An unreadable or non-UTF-8 file raises out of `scan`, which fails the suite and the check: fail-closed by error, as the spec allows (it required findings only for missing files). | Strip HTML comments and apply the Change Log exclusion to REQUIRED too. Limit the exemption to `\|`-table rows inside the log. Add one test with a stale line placed after the log table. | cs-tooling-engineer (W2) |
| T3 | LOW | HUB-TLG-812 | `test_stale_rules.py:34` FORBIDDEN globs; `:74` | **FORBIDDEN coverage is narrower than R3's concern ("survives somewhere unsearched"),** and a glob that matches nothing passes silently. `skills/**` (for example the subagent-briefing references and config) and `workflows/**` are not scanned for `S1-S8`. Today my repo-wide grep finds `S1-S8` only in `planning/**`, `ecosystems/**` and the test itself, so nothing is live. | Add `skills/**/*.md`, `skills/**/*.json` and `workflows/*.md` to the `S1-S8` row. Report a glob with zero matches. | cs-tooling-engineer (W2) |
| C1 | LOW | spawn-contract 1.2.1 | `spawn-contract.md:105` "when two apply the stricter wins"; "at the end of a completed deliverable" | **Two terms are undefined, but the reading holds.** Triggers combine as a union: any one fires. "by itself" keeps an independently applicable agent-file trigger live (for example `cs-project-planner`'s unresolved CRITICAL). So "stricter" bites only when two sources set different thresholds for the same condition, which matches `:96`. Answer to Q3: the exemption does not reopen the HUB-TLG-811 false-success pattern. ENV002-ENV004 still block `success_predicate` when there is a FAIL row, a deviation or a failing check. The one remaining route is a failing row marked NOT_APPLICABLE "see open_risks". That route existed before 1.2.1, and the parent's own re-run (section 7 step 4) closes it, not the wording. "completed deliverable" is not tied to `success_predicate`, so a child could read "completed" as "I stopped". | Replace "a completed deliverable" with "a deliverable for which `success_predicate` fired (`:104`)". Replace "the stricter wins" with "the threshold that fires first wins". | orchestrator (context, gated row; W2) |
| I1 | LOW | integration | `W1-integration.txt:42` "fixed after this run with chr(), re-lint: 0 warnings"; `spawn-contract.md` section 7, "any check that runs after verification must leave every byte unchanged" | **A file changed after the integration run verified it.** `checks/HUB-TLG-811.py` was edited after the integration run. The run's "HUB-TLG-811 exit=0" (`:48`) therefore checked the old bytes. The re-lint output is not attached, and the file is not hashed, so the claim is unattested. The file is a planning check, outside `validate_repo.py`'s lint scope, so no repo gate is affected. | Before the final gate, re-run `HUB-TLG-811.py` (full mode) and the linter `--strict` on it, and attach both outputs and its sha256. | orchestrator |
| Q1 | LOW | manifest section 0a | `manifest.md:27-32` "si", "A", "ok procede", "a"; set against `:208` (8d: dispatch cap "from 9 to 12") and `:212` (8e: accept, close, IMP-24) | **Section 0a contains no paraphrase, but four entries have no meaning without the question they answered.** Every Words cell reads as the owner's own typing: informal Spanish, unaccented, with the owner's spelling ("paradicma"). Nothing reads as the orchestrator's prose. But "si", "A", "a" and "ok procede" mean only what sections 8a-8f say they answered, and that text is the orchestrator's. The final-gate comparison (D-SEC812 F4) can confirm the words, not what each was taken to approve. The Gate 1 gloss at `:11` "(Q-1 to Q-6 as proposed: ...)" is the orchestrator's reading of a five-word approval. It sits outside 0a. | At the final gate, show next to each short answer the verbatim question or option list it answered. This ties to deferred N3. | orchestrator (final gate) |
| O1 | LOW | checks (`owner_quotes.py`) | `owner_quotes.py:22-29` reads only `> ` lines. Spec S# column "Owner's words (verbatim quote)", for example `HUB-TLG-812.md:28` "lo extraido de Gentle-AI" | **The S# table's "verbatim quote" column is never checked against the record.** Today both S# quotes I read are substrings of entries on record. | Check each S# quote as a substring of an entry on record. This belongs with IMP-23. | orchestrator (W2) |

**Questions with no defect found:**
- **Q4, integration.** `validate_repo.py` exited 0. The suite ran 849 tests, OK. `loop_auditor --min-score 90` exited 0 for all 6 agents. `hitl_gate_validator` exited 0 for all 7 files. Registration `--check` exited 0 for all 6 agents. The script contract had 0 errors. All of this is per the attachment.
- **No W1 change weakened a gate**, from the attached diff:
  - The four original triggers survive verbatim.
  - S1-S8 are unchanged.
  - No numeric threshold was loosened.
  - The `--child` skips (D-ESC-1) move rows to the parent; they do not drop them.
  - The 1.2.1 exemption narrows when the trigger fires, by the owner's decision D-SEC812; it removes no trigger.
- **HUB-TLG-812 delivered its spec exactly:**
  - the REQUIRED and FORBIDDEN tables match `HUB-TLG-812.md:40-41`
  - the test set matches `:44`
  - the docstring has "proves text, not compliance" (`test_stale_rules.py:4`)

## 3. Audited files

The hashes are copied from the parent's attachment; I did not compute them.

| path | sha256 |
|---|---|
| tests/test_stale_rules.py | b7dcd6384d808e54d9c3a42319690178da0b88e943a8dd5b922eb4d3245f4a4d |
| context/spawn-contract.md | a47222fbdb028d97e39768b4f8a46b97d51a34b8b923928439a4398431c25f08 |
| planning/paradigm-convergence/checks/snap.py | 82a47024604d8bf1c204729d14eb30b37317441f76d2efc926f2de1abfd9e926 |
| planning/paradigm-convergence/checks/recompile.py | a8f38560d01e8373a3d7673200a5d2fc71430bad5dc5779f4f3ecf18e81518f7 |
| planning/paradigm-convergence/checks/owner_quotes.py | 98be215c2a1724ab32b59f8319470e40773f4269edb5001ce2d129e6c4c23608 |
| planning/paradigm-convergence/checks/HUB-ARC-811.py | 6302b390c300dd4430feb8ead11007f051e4221a906b4207bd0b27e4c18c89d6 |
| planning/paradigm-convergence/checks/HUB-AGT-812.py | ec134e7b48ec436c49fa174113fe5c1f96b21ab60fb72bc0fae5d44c1c08e288 |
| planning/paradigm-convergence/checks/HUB-TLG-812.py | d1afc04bbd4430e2f52d87d8161cf8d9a8957bd8b470b7ffbdfed77c0288efbd |
| planning/paradigm-convergence/manifest.md | 201e7f7e66dd8919b1dfac0e7550721d447d986a8e74b5ab77b7f2977aca3a67 |
| planning/paradigm-convergence/audits/HUB-SEC-812-verdict.md | d41dd3eeaa0dc5f228f3d098ba2c1e647f6afefdb412b7b333320ed62a5f1727 |
| planning/paradigm-convergence/audits/W1-integration.txt | 3ebf4e64dc2c06d71e967fec19e9f54f68e9b5a09cc569c4f3fa7d02f175aefb |
| planning/paradigm-convergence/specs/HUB-TLG-812.md | NOT PROVIDED (read in full; source of T1 and O1) |
| agents/cs-agentic-system-architect.md | NOT PROVIDED (grep, lines 109-111) |
| agents/cs-agent-security-auditor.md | NOT PROVIDED (grep, line 165) |
| planning/paradigm-convergence/checks/HUB-TLG-811.py | NOT PROVIDED (not read; ruled on only through the attachment, see I1) |

The parent fills the NOT PROVIDED rows from its before-snapshot. The `context/*.md` and repo-wide greps support T2 and T3 only as observations about coverage.

## 4. Verdict

Item verdicts, under the spec's verdict rule:
- **HUB-TLG-812** (`tests/test_stale_rules.py`): PASS_WITH_RISKS (T1; T2 and T3 are LOW)
- **HUB-SEC-812 fixes, checks** (`snap.py`, `recompile.py`, `owner_quotes.py`, `HUB-ARC-811.py`, `HUB-AGT-812.py`, `HUB-TLG-812.py`): PASS_WITH_RISKS (K1; O1 is LOW)
- **HUB-SEC-812 fixes, `spawn-contract.md` 1.2.1**: PASS (C1 is LOW)
- **Integration**: PASS (I1 is LOW)
- **Manifest section 0a**: PASS (Q1 is LOW)

VERDICT: PASS_WITH_RISKS

## 5. Open questions

1. Did the integration run (23:26Z) take place after revision 1.2.1 and the N5, N6, N7 and N9 check fixes? The run records no hash of what it ran on. The `HUB-SEC-812` and `HUB-TLG-812` ledger rows (`manifest.md:236,239`) suggest it did, but the files cannot settle it.
2. Is section 0a complete? Did every owner message of this engagement get recorded? Only the owner can say. "Appended, never edited" has no mechanism behind it beyond the manifest hash attached here.
3. `hitl_gate_validator` exited 0 on `workflows/README.md`, which is not a workflow. Does the validator return 0 for a file with no `json` block? If it does, "every workflow" includes a vacuous green. This predates W1, and I did not check it.

```json
{"envelope_version": "1.0", "work_item": "HUB-SEC-813", "producer": "cs-agent-security-auditor", "recipient": "cs-agentic-system-architect", "phase_reached": 1, "exit_condition_fired": "success_predicate", "files_written": [], "checks_run": [{"command": "read tests/test_stale_rules.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "read planning/paradigm-convergence/checks/snap.py recompile.py owner_quotes.py HUB-ARC-811.py HUB-AGT-812.py HUB-TLG-812.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "read planning/paradigm-convergence/manifest.md, audits/HUB-SEC-812-verdict.md, audits/W1-integration.txt, specs/HUB-TLG-812.md", "exit_code": 0, "expected_exit_code": 0}, {"command": "read context/spawn-contract.md lines 96-105; grep lines 92, 212", "exit_code": 0, "expected_exit_code": 0}, {"command": "grep S1-S8 repo-wide excluding planning and ecosystems; grep Change Log headings and REQUIRED literals in agents, context, AGENTS.md, CLAUDE.md", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS", "reason": "Read, Grep and Glob only; the parent's before/after snapshots are the proof"}, {"row": "A2", "result": "PASS", "reason": "one envelope; producer, work item and phase 1 as briefed; dod rows A1-A3"}, {"row": "A3", "result": "PASS", "reason": "every finding K1, T1-T3, C1, I1, Q1, O1 and every disposition cites a file and line or a quote and names its item; audited-files table copies the 11 attached sha256 and lists unattached files as NOT PROVIDED"}], "deviations": [], "open_risks": [{"risk": "K1 checks/HUB-TLG-812.py A4 is vacuous: the partial mirror always yields missing-file findings, so the probes cannot fail", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}, {"risk": "T1 test_stale_rules REQUIRED literals are labels; S9 text, the auditor's malformed rule and the 1.2.1 sentences can be weakened with the suite green", "severity": "MEDIUM", "owner": "cs-tooling-engineer"}, {"risk": "T2/T3 REQUIRED matches inside comments or Change Log; the exemption runs to EOF when the log is last; FORBIDDEN omits skills/** and workflows/**", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "C1 'stricter' and 'completed deliverable' undefined in spawn-contract section 6", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "I1 checks/HUB-TLG-811.py edited after the integration run; re-run and re-lint not attested", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "Q1 short owner answers in section 0a carry only the orchestrator's reading of what they approved", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "O1 S# verbatim-quote column of specs is not checked against the words of record", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```