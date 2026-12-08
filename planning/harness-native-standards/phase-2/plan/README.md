# Executable Plan for Phases 3 to 5

## 0. Metadata

- Plan: harness-native-standards, Phase 2 deliverable (W3, corrected after the W4 audits, passes 1 and 2).
  Writer: the planner main thread. Status: for the closure gate. Validated on 2026-10-06.
- Task sources: `../observation-plan.md` (Phase 3), `../design-toolchain.md` section 8 (Phases 4 and
  5), the roadmap of `../../plan-proposal.md` section 9, and D-07, D-11, D-21 to D-29.
- Every gate task carries `requires_approval: true` and `milestone: true`. t-2-2-3 also carries
  `requires_approval: true`, because its deletion needs the owner's explicit order. t-2-4-5 (the
  Phase 4 exit report) is a milestone without a gate: the Phase 5 entry gate (t-3-1-2) accepts it.

## 1. Files

| file | content | produced by |
|---|---|---|
| `wbs.json` | 3 phases, 12 work packages, 42 leaves of 8 to 80 hours | planner |
| `plan.json` | 42 tasks with owner, estimate, basis, acceptance, `depends_on`, `duration_days`, milestone and gate flags | `wbs_validator.py --emit-tasks`, then the scheduling rule of section 2 |
| `calendar.json` | start 2026-10-12, Monday to Friday, rest days 2026-12-25 and 2027-01-01 | planner |
| `schedule.json` | the CPM schedule | `cpm_scheduler.py --json` |
| `assumptions.json` | 15 assumptions, each with an evidence source, an invalidation test and an owner | planner |
| `plan-audit-report.json` | the plan critique | `plan_audit.py --json` |
| `premortem-axes.json`, `scenario-matrix.json` | 3 stressor axes and their 8 combinations | planner; `scenario_matrix_expander.py` |
| `premortem-register.json` | 13 scenarios (4 from the matrix, the rest specific) | planner |
| `premortem-validation.json` | rules V0 to V11 | `premortem_register_validator.py --json` |
| `profiles/agentic-harness.json` | custom domain profile of 15 concerns | planner |
| `blind-spot-report.json`, `blind-spot-report-operations.json` | the two coverage scans | `coverage_gap_scanner.py` |

## 2. Scheduling rule

- One working day is 5 attended hours (25 h/week, D-11), and `duration_days` is the estimate divided by
  5, rounded up. The estimates total 540 hours; the 124 working days hold 620 hours, so the
  only slack is the rounding (80 hours) and the re-verification buffer t-1-5-1.
- The tasks form one chain. The owner is the only person on the plan, and the planner, builder and
  auditor roles are agent sessions that the owner runs and supervises (D-21 puts the person at every
  gate), so two tasks never run at once. CPM puts every task on the critical path: float is zero by
  construction, and a slip moves the finish one for one.
- Owners by role: auditor 5, builder 9, owner 20, planner 8. The owner holds 48 percent of the tasks, under the 50 percent at which
  plan critique check PC6 fires, but the real bus factor is one (premortem PM-108).

## 3. Phases and dates (from `schedule.json`)

| phase | tasks | hours | working days | start | finish |
|---|---|---|---|---|---|
| 3 Observation | t-1-1-1 to t-1-5-4 (19) | 198 | 45 | 2026-10-12 | 2026-12-11 |
| 4 Tools and pilot | t-2-1-1 to t-2-4-5 (14) | 238 | 54 | 2026-12-14 | 2027-03-01 |
| 5 Adoption | t-3-1-1 to t-3-3-4 (9) | 104 | 25 | 2027-03-02 | 2027-04-05 |

## 4. Validator results (2026-10-06, after W4 correction pass 2)

Commands run from the repository root; `P` is this folder and `S` is `skills/`.

| command | result |
|---|---|
| `python S/wbs-decomposition/scripts/wbs_validator.py P/wbs.json --check-estimates` | exit 0; RESULT: PASS (0 FAIL / 0 WARN) |
| `python S/critical-path-scheduler/scripts/cpm_scheduler.py --plan P/plan.json --calendar P/calendar.json` | status PASS; 124 working days, finish 2027-04-05 |
| `python S/plan-critique/scripts/plan_audit.py P/plan.json --assumptions P/assumptions.json --as-of 2026-10-06 --fail-on medium --min-score 70` | exit 0; SCORE:   100/100; VERDICT: CLEAN (proceed to the Phase-3 HUMAN GATE); GATE:    PASS (--fail-on medium, --min-score 70) |
| `python S/plan-premortem/scripts/premortem_register_validator.py P/premortem-register.json --plan P/plan.json --strict` | exit 0; RESULT: PASS (0 errors, 0 warnings) |
| `python S/blind-spot-audit/scripts/coverage_gap_scanner.py P/plan.json --plan --profiles P/profiles --select agentic-harness` | exit 0; SUMMARY: 15 concern(s) evaluated - 14 covered, 0 partial, 1 missing; 0 skipped; GATE: PASS (0 missing finding(s) at or above severity 'critical') |
| `python S/blind-spot-audit/scripts/coverage_gap_scanner.py P/plan.json --plan --profiles S/blind-spot-audit/assets/profiles --select operations-support` | exit 0; SUMMARY: 6 concern(s) evaluated - 1 covered, 2 partial, 3 missing; 0 skipped; GATE: PASS (0 missing finding(s) at or above severity 'critical') |

The tools check structure and keywords. A clean plan critique says no structural defect was found, never
that the plan is realistic; the re-audit and the owner's gate judge the content.

## 5. Semantic pass on the blind-spot concerns

The agentic-harness profile was written by the planner, so its scan is not independent of the plan; the
operations-support profile ships with the blind-spot-audit skill and is the independent check. W4 B-14
found that some earlier dispositions rested on keywords alone; the acceptances now require the restore
tests and the answered gate checklists, and the preflight is no longer called a monitor.

| concern (severity) | status now | disposition |
|---|---|---|
| operations-support.backup-recovery (CRITICAL) | covered | a backup precedes each configuration change and is restore-tested (t-1-2-3, t-1-2-4, t-2-4-1) |
| operations-support.incident-response (HIGH) | partial | the incident procedure for a crossed red line (t-2-4-1, t-3-3-1) |
| operations-support.monitoring-alerting (HIGH) | missing | no runtime monitor exists, by design (D-27): engine_preflight is a check the person runs at session start (t-2-2-4), and the currency check runs before promotion (t-3-2-3) |
| operations-support.maintenance-lifecycle (MEDIUM) | partial | the maintenance procedure that re-verifies on engine updates (t-3-3-1) and the currency check (t-3-2-3) |
| operations-support.customer-support (HIGH) | missing | the hub adopters raise questions through the repository; no staffed support is planned; listed for the owner at the Phase 2 closure gate (W4 B-25) |
| operations-support.staff-training (MEDIUM) | missing | the one operator designed the standard; the knowledge-transfer note (t-3-3-4) serves later operators and adopters |
| agentic-harness.bus-factor (MEDIUM) | missing | open for the owner: one person runs everything; PM-108 holds the risk and its mitigation |
| agentic-harness.install-integrity (HIGH) | covered | integrity checks where the vendor publishes a checksum or signature (t-1-2-3, t-1-2-4) |
| agentic-harness.outbound-network (MEDIUM) | covered | network writes target a 127.0.0.1 listener (t-1-3-3; observation plan 1.1) |

## 6. Premortem

| id | failure | likelihood | impact | contingency trigger |
|---|---|---|---|---|
| PM-002 | owner capacity halves | medium | high | t-1-3-1 |
| PM-003 | a red line has no native carrier | medium | high | t-1-5-2 |
| PM-005 | weekly engine releases | high | high | t-1-5-1 |
| PM-008 | all three stressors at once | low | critical | t-1-5-4 |
| PM-101 | the floor locks out the desktop | medium | high | t-1-3-6 |
| PM-102 | the Windows app ignores file rules | medium | high | t-1-4-1 |
| PM-103 | the compiler overruns | medium | medium | t-2-2-2 |
| PM-104 | the Al-Tiket ecosystem drifted | medium | high | t-2-4-1 |
| PM-105 | a gate passed without reading | low | critical | t-2-4-2 |
| PM-106 | compliance blocks the release | low | medium | t-3-3-2 |
| PM-107 | agy cannot be installed | low | medium | t-1-2-4 |
| PM-108 | the owner is unavailable | low | high | t-2-4-2 |
| PM-109 | the Windows app changes its permission system | medium | high | t-1-5-1 |

Every scenario at impact high or critical carries a mitigation that is a task in the plan or a decision
at a named gate. No scenario carries an acceptance, because only the owner can accept a risk.

## 7. W4 findings applied to the plan files

| finding | change |
|---|---|
| A-06 | t-2-2-5 registers skills (OI-16, OI-14) and runs the suite on Python 3.8 (OI-21); the builds and the gate extension apply to declared canonical sources only |
| B-04 | tool data in `scripts/harness/` (t-1-2-2, t-2-1-1, t-2-2-1); nothing under `standards/` before t-3-1-2 |
| B-05, B-11 | the re-verification buffer t-1-5-1 (at most two batches, then the owner) and the currency check t-3-2-3 before promotion |
| B-10, B-02 | t-1-2-3 installs the managed file without the floor; OB-CC-09 uses a temporary probe floor (t-1-3-2); t-1-3-6 adds the real floor and re-probes |
| B-03 | t-1-3-1, t-1-3-3, t-1-3-5 and t-1-4-3 carry OB-CC-13 to OB-CC-16 and OB-AG-07 to OB-AG-09 |
| B-12 | OI-08 and OI-13 are read in t-1-2-4 before the Antigravity probes; t-1-5-2 records only the open items Phase 3 observes |
| B-13 | PM-003 and PM-008 route unobserved or NOT BLOCKING mechanisms to the owner |
| B-14 | gate checklists in every manifest and gate acceptance; restore tests in t-1-2-3, t-1-2-4 and t-2-4-1 |
| B-15 | t-2-4-5 requires P-DEPLOY closed; t-3-3-4 guards the commit of the promoted files; t-2-2-3 carries the gate flag |
| B-19, B-24, B-25, B-26 | README commands and titles; lint-schemas and catalog acceptances; the customer-support disposition; PM-109 |
| re-audit A N-03 (pass 2) | t-3-2-1: the parity check fails over zero agents, and CI runs it on committed fixtures |
| re-audit B N-01, N-02 (pass 2) | t-2-4-3 checks that the compiled `.agents/agents/` files load (CTL-20); t-1-1-2 accepts the machine-wide effect of the Antigravity denies |
| re-audit B N-04 (pass 2) | the acceptances cite TA-12, TP-10 and TE-09 |
| re-audit B N-06, N-08, N-10, B-27 (pass 2) | t-1-3-4 acceptance and hours; t-1-5-2 lists the unprobed targets; t-3-2-3 bounded; t-1-2-1 kept to Phase 5; t-1-2-2 re-reads AG-66 to AG-72 |

## 8. Limits

- The estimates are judgment anchored on analogues, with no hour actuals (ASM-02); the first two Phase 3
  tasks are the calibration point.
- The finish date presumes that Phase 2 closes by 2026-10-09 (ASM-13) and that the owner gives 25 hours
  a week (ASM-01); premortem PM-002 shows a 12-hour week roughly doubling every date.
- Phase 4 starts on the Phase 3 decisions: an owner request for a control at t-1-5-4 re-plans Phase 4
  from t-2-1-1 (ASM-11).
