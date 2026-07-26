#!/usr/bin/env python3
"""Frame-budget analyzer for Godot 4 performance captures.

Turns a frame capture (CSV or JSON) into a verdict against the project's frame
budget: percentiles, per-category breaches, stutter count, and an optional
before/after comparison. Deterministic, standard-library only, no network and no
LLM calls. ASCII-only output.

Input format
------------
CSV with a header row, or JSON as an array of objects. Recognized columns (all
milliseconds unless noted); unknown columns are ignored:

  frame          optional frame index
  total_ms       total frame time      (required unless categories are present)
  script_ms      script / idle logic
  physics_ms     physics processing
  render_cpu_ms  render CPU (culling, submission)
  other_ms       audio, engine internals
  draw_calls     optional integer
  nodes          optional integer

When total_ms is absent it is computed as the sum of the category columns.

Judgment (see context/performance-budgets.md)
--------------------------------------------
  frame_ms   = 1000 / target_fps                  (16.67 ms at 60 FPS)
  stutter    = a frame >= stutter_factor * frame_ms  (default 2.0 -> 33.3 ms)
  FAIL       if any stutter, or p99 total > frame_ms, or a category p99 over its
             budget, or draw calls over --max-draw-calls
  DEGRADED   if p95 total or any category p95 is above 90 percent of its budget
  PASS       otherwise

A capture is judged on p99 and stutter count, never on the average: the average
hides exactly the frames the player feels.

Exit codes: 0 = PASS (or DEGRADED unless --fail-on degraded), 1 = FAIL,
2 = usage/IO/parse error.
"""

import argparse
import csv
import json
import math
import os
import sys

CATEGORIES = ("script_ms", "physics_ms", "render_cpu_ms", "other_ms")
DEFAULT_BUDGET = "script=4.0,physics=3.0,render_cpu=4.0,other=1.0"
CATEGORY_KEY = {
    "script": "script_ms",
    "physics": "physics_ms",
    "render_cpu": "render_cpu_ms",
    "other": "other_ms",
}


def percentile(values, pct):
    """Nearest-rank percentile on a sorted copy. Deterministic, no interpolation."""
    if not values:
        return 0.0
    ordered = sorted(values)
    if pct <= 0:
        return ordered[0]
    if pct >= 100:
        return ordered[-1]
    rank = int(math.ceil(pct / 100.0 * len(ordered))) - 1
    rank = max(0, min(rank, len(ordered) - 1))
    return ordered[rank]


def parse_budget(text):
    budget = {}
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise ValueError("budget entry '%s' must look like name=milliseconds" % part)
        name, value = part.split("=", 1)
        name = name.strip()
        if name not in CATEGORY_KEY:
            raise ValueError("unknown budget category '%s' (known: %s)" % (name, ", ".join(sorted(CATEGORY_KEY))))
        budget[CATEGORY_KEY[name]] = float(value)
    return budget


def to_float(value):
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def load_samples(path):
    if not os.path.isfile(path):
        raise IOError("capture not found: %s" % path)
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        head = fh.read(1)
        fh.seek(0)
        if head in ("[", "{"):
            data = json.load(fh)
            if isinstance(data, dict):
                data = data.get("frames") or data.get("samples") or []
            if not isinstance(data, list):
                raise ValueError("JSON capture must be an array of frame objects")
            rows = data
        else:
            rows = list(csv.DictReader(fh))

    samples = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        sample = {}
        for key in CATEGORIES + ("total_ms", "draw_calls", "nodes"):
            sample[key] = to_float(row.get(key))
        if sample["total_ms"] is None:
            parts = [sample[c] for c in CATEGORIES if sample[c] is not None]
            sample["total_ms"] = sum(parts) if parts else None
        if sample["total_ms"] is None:
            continue
        samples.append(sample)
    if not samples:
        raise ValueError("no usable frames in %s (need total_ms or category columns)" % path)
    return samples


def analyze(samples, target_fps, budget, stutter_factor, max_draw_calls):
    frame_ms = 1000.0 / float(target_fps)
    stutter_ms = frame_ms * stutter_factor
    totals = [s["total_ms"] for s in samples]

    stutters = []
    for idx, s in enumerate(samples):
        if s["total_ms"] >= stutter_ms:
            stutters.append({"index": idx, "total_ms": round(s["total_ms"], 3)})

    cats = {}
    for key in CATEGORIES:
        values = [s[key] for s in samples if s[key] is not None]
        if not values:
            continue
        limit = budget.get(key)
        over = [v for v in values if limit is not None and v > limit] if limit is not None else []
        cats[key] = {
            "budget_ms": limit,
            "p50": round(percentile(values, 50), 3),
            "p95": round(percentile(values, 95), 3),
            "p99": round(percentile(values, 99), 3),
            "max": round(max(values), 3),
            "frames_over_budget": len(over),
            "pct_over_budget": round(100.0 * len(over) / len(values), 2),
        }

    draw_values = [s["draw_calls"] for s in samples if s["draw_calls"] is not None]
    node_values = [s["nodes"] for s in samples if s["nodes"] is not None]

    reasons = []
    degraded_reasons = []
    if stutters:
        reasons.append("%d stutter frame(s) >= %.2f ms" % (len(stutters), stutter_ms))
    p99_total = percentile(totals, 99)
    p95_total = percentile(totals, 95)
    if p99_total > frame_ms:
        reasons.append("p99 total %.2f ms over the %.2f ms frame budget" % (p99_total, frame_ms))
    elif p95_total > frame_ms * 0.9:
        degraded_reasons.append("p95 total %.2f ms within 10 percent of the frame budget" % p95_total)
    for key, stats in sorted(cats.items()):
        limit = stats["budget_ms"]
        if limit is None:
            continue
        if stats["p99"] > limit:
            reasons.append("%s p99 %.2f ms over budget %.2f ms" % (key, stats["p99"], limit))
        elif stats["p95"] > limit * 0.9:
            degraded_reasons.append("%s p95 %.2f ms within 10 percent of budget %.2f ms" % (key, stats["p95"], limit))
    if draw_values and max_draw_calls > 0 and max(draw_values) > max_draw_calls:
        reasons.append("draw calls peak %d over ceiling %d" % (int(max(draw_values)), max_draw_calls))

    verdict = "FAIL" if reasons else ("DEGRADED" if degraded_reasons else "PASS")
    return {
        "frames": len(samples),
        "target_fps": target_fps,
        "frame_budget_ms": round(frame_ms, 3),
        "stutter_threshold_ms": round(stutter_ms, 3),
        "total": {
            "p50": round(percentile(totals, 50), 3),
            "p95": round(p95_total, 3),
            "p99": round(p99_total, 3),
            "max": round(max(totals), 3),
            "mean": round(sum(totals) / len(totals), 3),
            "effective_fps_p99": round(1000.0 / p99_total, 1) if p99_total > 0 else 0.0,
        },
        "categories": cats,
        "stutters": {"count": len(stutters), "worst": sorted(stutters, key=lambda s: -s["total_ms"])[:5]},
        "draw_calls": {
            "max": int(max(draw_values)) if draw_values else None,
            "mean": round(sum(draw_values) / len(draw_values), 1) if draw_values else None,
            "ceiling": max_draw_calls if max_draw_calls > 0 else None,
        },
        "nodes": {
            "max": int(max(node_values)) if node_values else None,
            "min": int(min(node_values)) if node_values else None,
        },
        "verdict": verdict,
        "fail_reasons": reasons,
        "degraded_reasons": degraded_reasons,
    }


def compare(current, baseline):
    delta_p99 = round(current["total"]["p99"] - baseline["total"]["p99"], 3)
    delta_stutter = current["stutters"]["count"] - baseline["stutters"]["count"]
    if delta_p99 <= -0.1 and delta_stutter <= 0:
        outcome = "IMPROVED"
    elif delta_p99 >= 0.1 or delta_stutter > 0:
        outcome = "REGRESSED"
    else:
        outcome = "UNCHANGED"
    return {
        "baseline_p99": baseline["total"]["p99"],
        "current_p99": current["total"]["p99"],
        "delta_p99_ms": delta_p99,
        "baseline_stutters": baseline["stutters"]["count"],
        "current_stutters": current["stutters"]["count"],
        "delta_stutters": delta_stutter,
        "outcome": outcome,
    }


def print_report(report):
    r = report["analysis"]
    print("=" * 74)
    print("FRAME BUDGET ANALYZER")
    print("=" * 74)
    print("Capture        : %s" % report["capture"])
    if report.get("label"):
        print("Label          : %s" % report["label"])
    print("Frames         : %d" % r["frames"])
    print("Target         : %d FPS (%.2f ms/frame), stutter >= %.2f ms" % (r["target_fps"], r["frame_budget_ms"], r["stutter_threshold_ms"]))
    print("")
    t = r["total"]
    print("Total frame time")
    print("-" * 74)
    print("  p50 %7.2f ms | p95 %7.2f ms | p99 %7.2f ms | max %7.2f ms | mean %7.2f ms" % (t["p50"], t["p95"], t["p99"], t["max"], t["mean"]))
    print("  effective FPS at p99: %.1f" % t["effective_fps_p99"])
    print("")
    if r["categories"]:
        print("Per category")
        print("-" * 74)
        print("%-14s %8s %8s %8s %8s %10s %8s" % ("category", "budget", "p50", "p95", "p99", "over(n)", "over(%)"))
        for key in CATEGORIES:
            stats = r["categories"].get(key)
            if not stats:
                continue
            budget_text = "%.2f" % stats["budget_ms"] if stats["budget_ms"] is not None else "-"
            print(
                "%-14s %8s %8.2f %8.2f %8.2f %10d %7.1f%%"
                % (key, budget_text, stats["p50"], stats["p95"], stats["p99"], stats["frames_over_budget"], stats["pct_over_budget"])
            )
        print("")
    print("Stutters       : %d" % r["stutters"]["count"])
    for s in r["stutters"]["worst"]:
        print("  frame index %-8d %.2f ms" % (s["index"], s["total_ms"]))
    if r["draw_calls"]["max"] is not None:
        print("Draw calls     : max %d, mean %.1f, ceiling %s" % (r["draw_calls"]["max"], r["draw_calls"]["mean"], r["draw_calls"]["ceiling"]))
    if r["nodes"]["max"] is not None:
        print("Nodes          : min %d, max %d" % (r["nodes"]["min"], r["nodes"]["max"]))
    print("")
    if report.get("comparison"):
        c = report["comparison"]
        print("Comparison vs baseline")
        print("-" * 74)
        print("  p99      : %.2f -> %.2f ms (delta %+.2f)" % (c["baseline_p99"], c["current_p99"], c["delta_p99_ms"]))
        print("  stutters : %d -> %d (delta %+d)" % (c["baseline_stutters"], c["current_stutters"], c["delta_stutters"]))
        print("  outcome  : %s" % c["outcome"])
        print("")
    if r["fail_reasons"]:
        print("FAIL reasons")
        print("-" * 74)
        for reason in r["fail_reasons"]:
            print("  - %s" % reason)
        print("")
    elif r["degraded_reasons"]:
        print("DEGRADED reasons (headroom below 10 percent)")
        print("-" * 74)
        for reason in r["degraded_reasons"]:
            print("  - %s" % reason)
        print("")
    print("=" * 74)
    print("VERDICT: %s" % r["verdict"])
    print("=" * 74)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Analyze a Godot frame capture against the project frame budget.",
        epilog='Example: frame_budget_analyzer.py capture.csv --target-fps 60 --budget "script=4.0,physics=3.0"',
    )
    parser.add_argument("capture", help="Capture file (CSV with header, or JSON array of frame objects).")
    parser.add_argument("--target-fps", type=int, default=60, help="Target frame rate (default: 60).")
    parser.add_argument("--budget", default=DEFAULT_BUDGET, help="Per-category budget in ms (default: %s)." % DEFAULT_BUDGET)
    parser.add_argument("--stutter-factor", type=float, default=2.0, help="Stutter threshold as a multiple of the frame budget (default: 2.0).")
    parser.add_argument("--max-draw-calls", type=int, default=300, help="Draw-call ceiling; 0 disables the check (default: 300).")
    parser.add_argument("--baseline", help="Optional baseline capture for a before/after comparison.")
    parser.add_argument("--label", help="Optional label recorded in the report (e.g. the work-item id).")
    parser.add_argument("--fail-on", choices=("fail", "degraded"), default="fail", help="Exit 1 at this verdict level (default: fail).")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    try:
        budget = parse_budget(args.budget)
        samples = load_samples(args.capture)
        analysis = analyze(samples, args.target_fps, budget, args.stutter_factor, args.max_draw_calls)
        comparison = None
        if args.baseline:
            base_samples = load_samples(args.baseline)
            base_analysis = analyze(base_samples, args.target_fps, budget, args.stutter_factor, args.max_draw_calls)
            comparison = compare(analysis, base_analysis)
    except (IOError, ValueError) as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    report = {
        "tool": "frame_budget_analyzer",
        "version": "1.0.0",
        "capture": args.capture.replace("\\", "/"),
        "baseline": args.baseline.replace("\\", "/") if args.baseline else None,
        "label": args.label,
        "analysis": analysis,
        "comparison": comparison,
    }

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print_report(report)

    verdict = analysis["verdict"]
    if verdict == "FAIL":
        return 1
    if verdict == "DEGRADED" and args.fail_on == "degraded":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
