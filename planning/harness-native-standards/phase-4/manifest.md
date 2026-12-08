# Phase 4 Manifest: Repository Tools and the Al-Tiket Pilot

## 0. Metadata

- Plan: harness-native-standards, Phase 4, task t-2-1-1. Writer: the planner main thread. Status:
  approved at the Phase 4 human gate (t-2-1-2) on 2026-10-09 (D-42, D-43). Written on 2026-10-09.
- Inputs: `../phase-2/design-toolchain.md` sections 1 to 8 (as corrected through W4 pass 2), the two
  profiles, `../phase-2/design-core.md` sections 6 and 7, and D-25, D-27, D-31, D-32, D-38, D-40, D-41;
  plan tasks t-2-1-1 to t-2-4-5.
- Phase 3 closed without the probes (D-40): every binding stays at its documented level and nothing is
  claimed ENFORCED. Engines: CLI 2.1.296, desktop 2.1.295, app 2.21.1, agy 1.3.3 (D-38).

## 1. Objective and exit condition

- Objective: build the repository tools to their test ids, then, under a separate pilot manifest and
  gate, compile and register the nine Al-Tiket agents on both harnesses and close P-DEPLOY.
- Success predicate: every build passes its test ids, the script contract, `validate_repo.py` and
  `python -m unittest discover -s tests`; the opus review leaves no CRITICAL or HIGH finding open; the
  pilot re-assesses the six priority rows on evidence and closes P-DEPLOY, or the Phase 4 exit fails and
  goes to the owner at the Phase 5 gate (t-3-1-2).
- Loop controls: at most two builder attempts per build before it goes to the owner; at most two
  correction passes per file after the review (t-2-3-2); a test that cannot pass as designed is a design
  change, and design changes go to the owner (escalation); the budget of section 7 alerts at 80 percent.

## 2. Builds, in the order of design-toolchain.md section 8

| task | build | files | acceptance |
|---|---|---|---|
| t-2-2-1 | `schema_lite.py`, `contract_check.py`, the contract schemas and their fixtures | `scripts/schema_lite.py`, `scripts/contract_check.py`, `scripts/harness/schemas/`, `tests/fixtures/contracts/`, a unittest module | TK-01 to TK-08; seven valid samples pass and mutated ones fail with their path; `lint-schemas` passes |
| t-2-2-2 and t-2-2-5 | `agent_compiler.py` v2: the bounded-frontmatter parser (D-25), both emitters, `compile-report.json`, skill registration (OI-16, OI-14), scoped to declared canonical sources (D-32) | `scripts/agent_compiler.py` (v1 replaced), `scripts/harness/` tables, a unittest module | TA-01 to TA-12; the nine Al-Tiket agents, converted to canonical sources in a scratch directory (read-only from `ecosystems/`), compile for both harnesses into that directory with their skills in both folders; `--check` is clean; the JSON catalog path is gone |
| t-2-2-3 | `harness_parity_check.py`, rules P1 to P11, with the committed fixture set | `scripts/harness_parity_check.py`, `tests/fixtures/harness/`, a unittest module | TP-01 to TP-11; the fixture set passes with `agents_checked` above 0; an empty declared set fails; each deliberate defect fails the rule it targets |
| t-2-2-4 | `engine_preflight.py` | `scripts/engine_preflight.py`, a unittest module | TE-01 to TE-09 on fixture readings, never on this machine's engines |

Absorbed from the Phase 2 closure (D-30): the compiler and the parity check take a `--root` option, so
the fixture set compiles inside its own folder and never lands in the hub's discovery folders
(re-audit A R-01); the preflight verdict `below-documented-range` gets one definition in code and tests
(re-audit A N-06). OI-21 (the suite on Python 3.8) runs only if a 3.8 interpreter is installed; if none
is, it is recorded as not run, and installing one is the owner's call.

## 3. How the builds run

- One sonnet builder subagent per build, in the order of section 2; one writer per file; each builder
  reads the toolchain section of its build and the existing script it replaces, if any.
- Then one opus adversarial review of the four tools against their test ids and the script contract
  C1 to C8 (t-2-3-1), and at most two correction passes per file by each file's builder (t-2-3-2),
  ending with `validate_repo.py` and the unittest suite green.
- The pilot follows only after the review: its own manifest for `ecosystems/_local/al-tiket` (t-2-4-1:
  the P-DEPLOY scope, a restore-tested backup as the rollback point, the incident procedure, the six
  priority rows, a gate checklist) and its own gate (t-2-4-2).

## 4. Owner actions in Phase 4

- The order to delete `.gemini/compiled_subagents.json` (tracked by git, so recoverable from history),
  given when t-2-2-3 is ready.
- Every commit and push; at the first commit order the planner creates a feature branch from main.
- Optional now that every Claude Code surface is at or above 2.1.292 (S-L14, S-L15): add
  `"requiredMinimumVersion": "2.1.292"` to the installed managed file, after validating it with
  `../phase-3/validate_managed_settings.py` (the real floor, without the omitted re-probes).
- Before the pilot runs Antigravity sessions (t-2-4-4): apply the Antigravity user-level rules of
  `../phase-3/antigravity-user-rules.draft.md` (the probe plugin is no longer needed).

## 5. Files this phase writes, and nothing else

- `scripts/`: the four tools of section 2; `agent_compiler.py` v2 overwrites v1.
- `scripts/harness/`: schemas and tables (`version-floors.json` exists since Phase 3).
- `tests/`: the unittest modules, `tests/fixtures/contracts/` and `tests/fixtures/harness/`.
- A scratch directory in the session scratchpad for the compile and parity runs over the nine Al-Tiket
  agents; nothing is written in `ecosystems/` before the pilot gate (t-2-4-2).
- `planning/harness-native-standards/phase-4/`: this manifest, the review report and the records.
- Not written: `context/`, the hub's `.claude/agents/` (the five hand-written agents stay outside,
  D-32), any system path. Deleted: `.gemini/compiled_subagents.json`, only on the owner's order.

## 6. Gate checklist (t-2-1-2): the owner answers each item

1. Scope: the builds, their acceptance and their files (sections 2 and 5).
2. `scripts/agent_compiler.py` v1 is overwritten by v2.
3. The way the builds run: sonnet builders, one opus review, at most two correction passes per file.
4. The catalog deletion waits for your explicit order at t-2-2-3; nothing is committed or pushed without
   your order; nothing is written in `ecosystems/` before the pilot gate.
5. The optional owner actions of section 4.
6. The budget of section 7.

## 7. Budget and dates

- Planner main thread: 150 tool calls; subagent dispatches: 8 (four builders, one review, the pilot
  work, reserve); continuations counted apart; alert at 80 percent.
- Baseline dates (one working day = 5 attended hours, D-11), counted from a gate passed on
  2026-10-12: builds, review and pilot 2026-10-12 to 2026-12-18 (50 working days); Phase 5 2026-12-21 to
  2027-01-26 (25 working days). Subagent builds may finish sooner; the gates set the pace.
