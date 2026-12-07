# Exploratory Spike Protocol & Hypothesis Ledger Guide (SPEC-UP-01)

This reference defines the operational discipline for **Bounded Exploratory Spikes
(`EXP-* -> OBS-*`)** under `SPEC-UP-01` sections 4.2, 4.5, and 4.6 before freezing upstream
Design Packages.

---

## 1. Decision Tree: Recon vs Probe vs Throwaway Spike vs Hot Spot

Before opening an `EXP-*` record, classify the unknown correctly:

| Unknown Type | Correct Mechanism | Rationale |
|---|---|---|
| Existing class, route, schema, or RBAC guard in repository | Bounded static recon (`as_is_inventory`) | Static reading suffices; no experiment needed |
| Business policy, accounting threshold, or actor authorization rule | `hot_spots[]` (`POR_DEFINIR`) + Lossless Blocking Prompt | Policy comes from the owner (`I-UP-01`), not experimentation |
| Observable runtime/config/DB fact verifiable without writing code | `read_only_probe` (`EXP-PROBE`) | Zero code writes; bounded within evidence budget |
| Algorithmic, serialization, SDK, or concurrency behavior unknowable by reading | `throwaway_code_spike` (`EXP-SPIKE`) | Requires minimal isolated execution behind human gate + discard |

---

## 2. Mode A: `read_only_probe` (`EXP-PROBE`)

Use `read_only_probe` whenever read-only inspection answers the technical question:
- Inspecting schema metadata, lockfile/dependency versions, read-only local endpoints, or sample
  fixture queries without modifying repository files or external state.
- **Budget:** Declare explicit batch limits in `budget` (for example, `"6 read-only queries /
  10 min"`).
- **Gate:** No separate human gate is needed when strictly read-only within the evidence budget; set
  `"gate_ref": null` and `"code_discarded": true`.
- **Rule `S9` Containment:** If a read-only probe surfaces unrelated bugs or legacy schema defects,
  record them as `NON_BLOCKING` `hot_spots[]` or follow-up notes with `path:line` citations; never
  expand the probe's question or authorized scope.

---

## 3. Mode B: `throwaway_code_spike` (`EXP-SPIKE`)

Use `throwaway_code_spike` ONLY when static inspection and `read_only_probe` cannot verify
feasibility or numerical/runtime behavior.

### 3.1 Human Approval Gate (`gate_ref` Required)

Under `spike-record.schema.json`, any record with `"mode": "throwaway_code_spike"` MUST provide a
non-empty `"gate_ref"`. Before executing any throwaway spike code, present a concise gate request
containing:
1. `exp_id` and the single falsifiable `question`
2. Explicit turn + wall-clock `budget` (for example, `"15 turns / 30 min"`)
3. Exact isolated git-ignored scratch path (for example, `.scratch/exp-001/`)
4. Stop/falsification criteria and mandatory cleanup confirmation

Do NOT write spike files until the owner grants approval (`gate_ref`).

### 3.2 Isolation & Child Rule `S1` (No Agent Git Writes)

- Execute throwaway spikes strictly inside a **git-ignored scratch directory** (such as
  `.scratch/exp-*/` verified ignored by `.gitignore`) or OS temp workspace outside tracked source
  directories.
- **Prohibition on Agent Git Worktrees (`S1` / `I3`):** An agent MUST NEVER execute
  `git worktree add`, `git worktree remove`, `git branch`, `git checkout`, or `git reset`. If the
  team elects to use a separate git worktree for isolation, the **human owner** creates and removes
  the worktree on explicit per-action orders; the agent works inside that already-provisioned path
  without issuing git write commands.

### 3.3 Hard Stopping Conditions

Exit the spike immediately when any of these triggers fires:
1. **Question answered or falsified:** The experiment yields an objective observation.
2. **Budget exhausted:** Turn cap or wall-clock timebox expires.
3. **No progress / oscillation:** Two consecutive iterations produce identical failure output or
   alternating hypotheses without new evidence.

If stopped by budget or `no_progress`, record the inconclusive result factually in `finding` and
escalate whether to revise the design approach or log a `BLOCKING` `hot_spots[]` entry.

---

## 4. Immutable `EXP-* -> OBS-*` Ledger & `DESIGN-LOG.md`

### 4.1 Schema Contract (`spike-record.schema.json`)

Every `spikes[]` entry requires:
- `exp_id`: `^EXP-[0-9]+$`
- `obs_id`: `^OBS-[0-9]+$`
- `mode`: `"read_only_probe"` | `"throwaway_code_spike"`
- `question`: exact falsifiable question tested
- `budget`: declared turn/query/time limit
- `finding`: concise, factual outcome observed (never invent unexecuted claims per `I-UP-01`)
- `code_discarded`: boolean (`true` mandatory before passing `AI-DoR`)
- `gate_ref`: non-empty string when `mode == "throwaway_code_spike"`, else `null`

### 4.2 Immutability & `DESIGN-LOG.md` Append Rule

- Append each `EXP-* -> OBS-*` outcome chronologically to `DESIGN-LOG.md` alongside the date,
  mode, `gate_ref`, and observed result.
- Treat `OBS-*` entries as append-only historical evidence. Never retroactively alter an earlier
  observation to match a later design preference; issue a new `EXP-* -> OBS-*` pair instead.

---

## 5. Mandatory Discard Gate (`SPIKE_NOT_DISCARDED`) & Promotion Criteria

### 5.1 Unconditional Discard Enforcement

Per `SPEC-UP-01` section 4.6 and `SPEC-UP-06` section 3.1, `SPIKE_NOT_DISCARDED` is an
**unconditional core invariant** that no domain profile can disable:
1. Remove all scratch files created under the spike directory.
2. Verify via read-only directory/status check that zero throwaway code artifacts remain in the
   workspace.
3. Set `"code_discarded": true` in the `spike-record` JSON only AFTER deletion is verified.

### 5.2 Promoting `OBS-*` Findings (Never Code)

Throwaway code is written for learning, not production quality (it lacks full invariants, tenancy
guards, and regression tests). Promote findings solely through normative design artifacts:
- **`adrs[]`**: Cite `OBS-*` in `context` and `alternatives[]` to justify why one design option was
  selected and another rejected.
- **`operating_envelope`**: Record measured limits, latencies, or error conditions discovered by
  `OBS-*` under `design_assumptions[]` and `out_of_envelope_signals[]`.
- **Contracts & FSMs (`contracts_and_ui`, `state_machines`)**: Tighten payload fields, tolerances,
  error codes, or guard expressions based on `OBS-*`, then implement cleanly via TDD slices.

---

## 6. Normative Failure Modes & Anti-Patterns

| Anti-Pattern / Error Code | Cause | Required Fix |
|---|---|---|
| `SPIKE_NOT_DISCARDED` | `throwaway_code_spike` still has `code_discarded: false` | Delete scratch spike files, verify removal, and set `code_discarded: true` |
| Schema validation error on `gate_ref` | `throwaway_code_spike` has `gate_ref: null` or empty string | Obtain explicit owner gate approval and record non-empty `gate_ref` before running |
| `S1` Git Write Violation | Agent executes `git worktree`, `git branch`, or `git stash` for a spike | Use a git-ignored scratch folder or request human-executed worktree creation |
| Code Promotion Leak | Moving spike files directly into `src/` instead of discarding | Delete spike files (`code_discarded: true`) and implement clean TDD slices from `OBS-*` |
| `S9` / `I-UP-01` Violation | Refactoring unrelated modules during a spike or inventing unmeasured observations | Log unrelated issues as non-blocking `HS-*`; cite only verified run observations |

---

## 7. Pre-Handoff Spike Audit Checklist

- [ ] `exp_id` matches `^EXP-[0-9]+$` and `obs_id` matches `^OBS-[0-9]+$`.
- [ ] `mode` is `"read_only_probe"` or `"throwaway_code_spike"`, with explicit `budget` declared.
- [ ] Every `"throwaway_code_spike"` carries a non-empty `"gate_ref"`.
- [ ] Zero git write commands (`git worktree`, `git branch`, `git commit`) were executed by agents.
- [ ] Scratch code is completely deleted and `"code_discarded"` is `true` (`SPIKE_NOT_DISCARDED`).
- [ ] `finding` states strictly verified runtime/probe observations, and `OBS-*` promotes into
      `adrs[]`, `operating_envelope`, or normative contracts without keeping spike code.
