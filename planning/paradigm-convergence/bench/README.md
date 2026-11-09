# Protocol friction baseline (HUB-ARC-821)

First measurement of what the hub's protocol cost in its recorded engagements (blueprint IMP-12).
W3 decides work classes, audit tiers and delegation rules from these numbers, not from another
project's thresholds.

## Run of record

| Field | Value |
|---|---|
| Date | 2026-11-08 |
| Command | `py scripts/friction_bench.py --planning planning --json > planning/paradigm-convergence/bench/baseline.json` (readable table: `baseline.txt`, same run without `--json`) |
| Tool | `scripts/friction_bench.py`, sha256 `bf11b69903e144332c5c1b79f9f5d6e6cee60795fb2718a92886474dac9f7526` (HUB-TLG-821 cycle 2, spec r2) |
| Corpus | 22 engagement folders under `planning/`; exit 0; `skipped` empty |

**Second run (current, 2026-11-08):** `py scripts/friction_bench.py --planning planning --json > planning/paradigm-convergence/bench/baseline-2026-11-08b.json` (table: `baseline-2026-11-08b.txt`); tool sha256 `27b784c40d7eb921f112fd8774759bf181ce8bb7d3124ae77daeb46a3f44e031` (HUB-TLG-821 cycle 3, spec r3); exit 0; `skipped` empty. Use this run. **The `verdicts` column of the first run (`baseline.json`, `baseline.txt`) is invalid** - it lost the verdict lines written in bold or backticks (HUB-SEC-821 SEC821-01); its other columns are unchanged in the second run.

**Append-only.** A later run never overwrites these files: it is stored next to them as
`baseline-<YYYY-MM-DD>.json` with its own command and tool hash in this table, so W3 can compare
before and after.

## What the corpus says (descriptive; no composite score)

- 15 engagements have measured child turns (headless runs); together: 293 dispatches, 14240 child
  turns, about 337 USD and 20 hours of child time.
- 3 engagements have no `audits/` folder (`consede-erp-1325`, `consede-erp-adoption`,
  `harness-native-standards`): their audit-based metrics are `n/a`; `consede-erp-1325` has a manifest,
  so its decisions and escalations read 0, not `n/a` (HUB-SEC-821 SEC821-04).
- Auditor verdicts across the corpus (second run): PASS 8, PASS_WITH_RISKS 49, FAIL 30; unclassified 0; verdict items without a verdict line 1.
- Interactive engagements (this one, `hub-orchestration`, `hub-orchestration-backlog`) have no
  `-run.jsonl`, so turns, cost and duration are `n/a`; their child calls exist only in session
  transcripts, which are not in the repository.

## Validity checks done by the parent

- **Verdict metric, second run:** the acceptance check of HUB-TLG-821 recounts every engagement's
  verdicts with an independent oracle (plain, bold, backtick and quoted lines; verdict file, else
  report) and the tool matches all of them. By hand, one engagement per form: bold
  `consede-erp-improve` 2 PASS + 7 PASS_WITH_RISKS + 7 FAIL + 1 item without a verdict; backticks
  `hub-orchestration-backlog` 1 PASS_WITH_RISKS; plain `hub-backlog-1` 1 PASS + 1 FAIL - all match.
- **The first hand check was not representative:** its three engagements all used plain lines, the
  only form the r2 tool read (HUB-SEC-821 SEC821-02). A validity check must sample every recorded format.
- **An earlier run was discarded before the first run of record.** Spec r1 counted every `VERDICT:` line, which mixed prompt-audit and
  envelope-validator lines into the auditor's verdicts (`hub-backlog-1` showed 21 PASS). Spec r2 fixed
  the definition; the measurement error was the parent's, caught by running the tool on real data.

## Known limits (read before using a number)

- `dispatches` counts brief files; an engagement that dispatched without storing a brief undercounts.
- `remediation_cycles` counts only briefs with a `-cN` suffix; engagements that ran fixes under new item
  ids (for example `godot-amendment-001`, `al-tiket-autonomy`) read 0 although they remediated (SEC821-03).
- Turns, cost and duration sum only run files with a complete result line; a run file without one, or
  missing a field, is left out of all three sums and listed under `skipped`, so the three stay
  comparable.
- `decisions` counts distinct `D-...` ids in the manifests; a manifest that numbers decisions another
  way, or quotes an id from another engagement, skews it.
- `escalations` counts the word `ESCALATED`; engagements that recorded escalations in other words read
  as 0, not `n/a`.
- Formats differ between engagements, so compare an engagement with itself over time before comparing
  engagements with each other.

## Observation row (IMP-14 pilot, decision D-3)

The friction bench was observed running on real input: the full `planning/` corpus, exit 0, 22
engagements, 0 skipped; second run's verdict counts equal the independent oracle on every engagement
and a hand count on one engagement per verdict form.
