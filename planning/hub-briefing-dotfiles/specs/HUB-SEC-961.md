# HUB-SEC-961 - Adversarial verdict on is_path_token root dotfiles in the hub skill (HUB-TLG-961)

| Field | Value |
|---|---|
| Work item | `HUB-SEC-961` |
| Engagement / wave | `hub-briefing-dotfiles` / T1 |
| Single owner | `cs-agent-security-auditor` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at gate H-1 on `2026-11-07` |
| Phase authorized | `1` (read-only verdict) |
| Gated files | `none` |
| Depends on | HUB-TLG-961 (delivered and verified by the parent) |
| Ledger state at issue | `assigned`, cycle 1/3, score `-` |
| Budget | 40 tool calls (child); `max_iterations` 1 |

**Path base.** Working directory: the hub root. `<BASE>` = `planning/hub-briefing-dotfiles/baselines/` (the two files
before the change). No shell: the parent's command outputs are attached (`planning/hub-briefing-dotfiles/audits/HUB-SEC-961-attach.txt`).

## 1. Scope

**Files written by the owner:** none.
**Written by someone else:** none (verdict only; the parent stores the report).
**Out of scope:** every write; `ecosystems/**`.

## 2. Content

Audit the change of HUB-TLG-961: `skills/subagent-briefing/scripts/briefing_lib.py` (`is_path_token`) and the new test
methods of `tests/test_subagent_briefing.py`, against `<BASE>`, the request and the discovery facts in
`planning/hub-briefing-dotfiles/manifest.md` sections 1-3, and the report of the child at
`planning/hub-briefing-dotfiles/audits/HUB-TLG-961-report.md`. The same fix was audited in the ESTRATO copy as
HUB-SEC-951 (`planning/godot-briefing-dotfiles/audits/HUB-SEC-951-report.md`, PASS_WITH_RISKS, SEC951-01..05 in
backlog); do not restate those findings, say only whether each one applies to the hub copy and whether the hub copy
adds anything (it has no spaced prefixes and it is also the builder of every product engagement brief).

Priorities: (1) can the new clause grant a path it should not - a secret (`.env`, `.pem`), a protected path (`.claude`,
`.agents`, `.git`, `.github`), or a lane wider than `context/agent-lanes.md` section 2 - through `parse_lanes`,
`path_in_lane` and the other checks of the builder (the scope line, the gated table, `protected_paths`); (2) side
effects on every other caller (`gated_globs`, the lines of `spawn_prompt_auditor.py` that call `is_path_token`); (3)
whether the new tests prove the request (dotfiles True, `.`/`..`/`.*` False, a lane bullet `.gitignore` granted, a lane
without it refused, end to end through the builder) and would fail on the old code; (4) contract (stdlib, 3.8, ASCII).

Every finding: id `SEC961-NN`, severity (HIGH = an out-of-lane, secret or protected path becomes grantable, or a red line
is lost; MEDIUM = a defect with a concrete failure; LOW = wording), file:line or quote, why, the exact fix. Separate what
blocks integration from backlog. Final message: a summary of at most 15 lines, the findings (at most 60 lines), then one
envelope. In `checks_run` list each file you read as
`{"command": "read <path>", "exit_code": 0, "expected_exit_code": 0}`. The verdict word (PASS, PASS_WITH_RISKS or
FAIL) is the first word of your summary.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | Nothing written; git state unchanged | the parent's snapshot diff |
| A2 | One envelope that passes the validator for this item, phase 1 | the parent runs it |
| A3 | A verdict word and findings with ids, severities and fixes | the parent reads the report |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-briefing-dotfiles/checks/snap.py diff planning/hub-briefing-dotfiles/audits/S1-snap-hub-before.json
```

## 4. Rollback

Nothing is written; nothing to roll back.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | A HIGH needs the reserve dispatch (remediation) and a re-audit | MEDIUM | orchestrator |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-11-07 | Issued |
