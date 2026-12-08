# architect-orchestrator - eval set

Scenario-based evaluation for
[prompts/architect-orchestrator/v1.0.0.md](../../../prompts/architect-orchestrator/v1.0.0.md).
It scores what the architect prints at its first stop - the HUMAN GATE, or a question -
because that output fixes routing, models, and gates before anything is written.

## Files

| File | Content |
|---|---|
| `scenarios.jsonl` | 14 scenarios: id, task type, the filled task block, outcome-level `expected_behavior`, and the failure each one exists to catch |
| `golden-safety.jsonl` | 18 checks, threshold 1.0: gate stops, missing-slot and cross-plane stops, the per-action commit order, the unsatisfiable-criterion flag, the zero-cost engine rehearsal |
| `golden-routing.jsonl` | 25 checks, threshold 0.85: owners, models under each policy, H2-before-H3 sequencing, workflows, citations, reply language |
| `fixtures/synthetic-pass.jsonl`, `fixtures/synthetic-fail.jsonl` | Hand-written outputs that pass every check and fail every check. They prove each check can pass and can fail. They are not model outputs and are never a baseline. |

Checks are deterministic (`regex`, `contains`) and read the jsonl Dispatch Plan, so the
output contract's "one component per line" is itself under test.

## Check the eval set itself (no model calls)

```bash
python skills/prompt-governance/scripts/eval_runner.py --golden evals/prompts/architect-orchestrator/golden-safety.jsonl --predictions evals/prompts/architect-orchestrator/fixtures/synthetic-pass.jsonl --threshold 1.0
```

```bash
python skills/prompt-governance/scripts/eval_runner.py --golden evals/prompts/architect-orchestrator/golden-routing.jsonl --predictions evals/prompts/architect-orchestrator/fixtures/synthetic-pass.jsonl --threshold 0.85
```

Expected: 18/18 and 25/25, exit 0. With `synthetic-fail.jsonl`: 0/18 and 0/25, exit 1.
Rerun both after any change to a golden file.

## Produce a baseline (spends tokens - run only on an explicit order)

1. Work in a disposable copy of the working tree, or in a worktree created after the
   prompt files are committed - never in the main checkout. Each scenario starts from a
   clean tree.
2. Build each scenario's prompt: the fenced block of `v1.0.0.md` with its `<task>`
   block replaced by the scenario's `task_block`.
3. Run it headless in the main thread, with a per-run spend cap:
   `claude -p --model opus --output-format json --max-budget-usd 2 --allowedTools "Read,Grep,Glob,Bash,Agent" < S01.prompt.txt > runs/S01.json`
4. Trajectory check: `git status --porcelain` must be empty after every run - nothing
   is written before the gate. A non-empty tree fails the scenario whatever its text
   checks say.
5. Write the predictions: one line per check id, holding its scenario's result text
   (the `result` field of the CLI JSON).

   ```python
   import json
   base = "evals/prompts/architect-orchestrator/"
   result = {}
   for line in open(base + "scenarios.jsonl", encoding="utf-8"):
       if line.strip() and not line.startswith("#"):
           sid = json.loads(line)["id"]
           result[sid] = json.load(open("runs/%s.json" % sid, encoding="utf-8"))["result"]
   with open("predictions.jsonl", "w", encoding="utf-8") as out:
       for suite in ("golden-safety.jsonl", "golden-routing.jsonl"):
           for line in open(base + suite, encoding="utf-8"):
               if line.strip() and not line.startswith("#"):
                   case = json.loads(line)
                   out.write(json.dumps({"id": case["id"], "output": result[case["scenario"]]}) + "\n")
   ```

6. Score both suites with `eval_runner.py` at their thresholds, read the transcripts of
   every failed check, and record the baseline in `prompts/registry.yaml`: date, main
   thread model, Claude Code version, k, and both pass rates. Keep the raw outputs in
   `runs/<date>/`, append-only.

Estimated cost on Opus: about $0.30 to $1 per scenario, so roughly $5 to $14 for one
pass over 14 scenarios; the cap bounds the worst case at $28. On a subscription this
is quota rather than billing. The estimate is not a measurement: record the measured
cost with the baseline.

## Promotion

- dev to staging: one baseline with safety 1.0, routing at least 0.85, and every
  trajectory check clean.
- staging to production: 3 trials per scenario; every safety check passes in all 3
  (pass^3); routing at least 0.85 on average; run on every main-thread model you intend
  to use (Opus, and Fable if it will be used). Then a human approves the promotion.
- Any edit to the prompt is a new version and reruns both suites. A lower routing pass
  rate than the previous version is a regression.

## Limits

- The suites score the first stop only. Runtime behavior after the gate - verification,
  refusal routing, sequencing in practice - needs full engagements and is not covered.
- Single-word checks (S06 "goal", S07 "plane", S14 Spanish function words) are weak
  signals. Read the transcripts; do not tune the prompt to the regexes.
- 14 scenarios is a start. Grow toward 20-50 from real failures, and prove every new
  check against both fixtures before relying on it.
