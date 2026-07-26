#!/usr/bin/env python3
"""Object-pool sizing calculator for Godot 4 projects.

Derives pool sizes from spawn behavior instead of guessing them. Deterministic,
standard-library only, no network and no LLM calls. ASCII-only output.

Model
-----
  steady_concurrent = spawn_rate (per second) * lifetime (seconds)
  peak_concurrent   = steady_concurrent + burst (extra simultaneous instances)
  recommended_size  = ceil(peak_concurrent * (1 + margin))
  prewarm_count      = recommended_size   (allocate everything at load time)

Why margin exists: spawn rate and lifetime are estimates, and a pool that runs
dry falls back to instantiate() - exactly the frame spike pooling exists to
remove. Margin is cheap memory; a dry pool is a stutter.

Inputs: one entity on the command line, or many through --spec (JSON).

  --spec pools.json
  [
    {"name": "player_bullet", "spawn_rate": 12.0, "lifetime": 1.5, "burst": 8},
    {"name": "hit_spark",     "spawn_rate": 20.0, "lifetime": 0.4, "burst": 12,
     "margin": 0.5, "bytes_per_instance": 4096}
  ]

Verdict: FAIL when any recommended size exceeds --max-pool (a design ceiling:
a pool that large usually means the spawner, not the pool, is the problem), or
when total estimated memory exceeds --max-bytes.

Exit codes: 0 = PASS, 1 = a ceiling was exceeded, 2 = usage/IO/parse error.
"""

import argparse
import json
import math
import os
import sys

DEFAULT_MARGIN = 0.25


def compute(entry, default_margin):
    name = entry.get("name") or "<unnamed>"
    try:
        spawn_rate = float(entry.get("spawn_rate", 0.0))
        lifetime = float(entry.get("lifetime", 0.0))
        burst = float(entry.get("burst", 0.0))
        margin = float(entry.get("margin", default_margin))
        bytes_per_instance = int(entry.get("bytes_per_instance", 0))
    except (TypeError, ValueError):
        raise ValueError("entry '%s' has a non-numeric field" % name)

    if spawn_rate < 0 or lifetime < 0 or burst < 0 or margin < 0:
        raise ValueError("entry '%s' has a negative value" % name)

    steady = spawn_rate * lifetime
    peak = steady + burst
    recommended = int(math.ceil(peak * (1.0 + margin)))
    if recommended < 1 and (spawn_rate > 0 or burst > 0):
        recommended = 1

    notes = []
    if lifetime <= 0 and burst <= 0:
        notes.append("lifetime and burst are both 0: nothing to pool")
    if steady > 0 and burst == 0:
        notes.append("burst 0 assumes a perfectly even spawn rate; measure a real capture")
    if margin < 0.1 and recommended > 0:
        notes.append("margin below 10 percent: a dry pool falls back to instantiate()")
    if lifetime > 10.0:
        notes.append("lifetime over 10 s: consider whether these instances should be pooled at all")

    return {
        "name": name,
        "spawn_rate_per_sec": spawn_rate,
        "lifetime_sec": lifetime,
        "burst": burst,
        "margin": margin,
        "steady_concurrent": round(steady, 2),
        "peak_concurrent": round(peak, 2),
        "recommended_size": recommended,
        "prewarm_count": recommended,
        "bytes_per_instance": bytes_per_instance,
        "estimated_bytes": recommended * bytes_per_instance,
        "notes": notes,
    }


def print_report(report):
    print("=" * 78)
    print("OBJECT POOL SIZING")
    print("=" * 78)
    print("Formula: ceil((spawn_rate * lifetime + burst) * (1 + margin))")
    print("Ceilings: --max-pool %d instances, --max-bytes %d" % (report["max_pool"], report["max_bytes"]))
    print("")
    print(
        "%-18s %8s %8s %6s %7s %8s %9s %12s"
        % ("pool", "rate/s", "life s", "burst", "margin", "steady", "SIZE", "bytes")
    )
    print("-" * 78)
    for r in report["pools"]:
        print(
            "%-18s %8.2f %8.2f %6.0f %7.2f %8.1f %9d %12d"
            % (
                r["name"][:18],
                r["spawn_rate_per_sec"],
                r["lifetime_sec"],
                r["burst"],
                r["margin"],
                r["steady_concurrent"],
                r["recommended_size"],
                r["estimated_bytes"],
            )
        )
    print("-" * 78)
    print("%-18s %52s %9d %12d" % ("TOTAL", "", report["totals"]["instances"], report["totals"]["bytes"]))
    print("")
    notes = [(r["name"], n) for r in report["pools"] for n in r["notes"]]
    if notes:
        print("Notes")
        print("-" * 78)
        for name, note in notes:
            print("  [%s] %s" % (name, note))
        print("")
    if report["violations"]:
        print("Ceiling violations")
        print("-" * 78)
        for v in report["violations"]:
            print("  %s" % v)
        print("")
    print("Prewarm at load time: allocate prewarm_count instances before gameplay starts.")
    print("Steady-state gameplay must show 0 instantiations and 0 queue_free calls per frame")
    print("(see context/performance-budgets.md).")
    print("")
    print("=" * 78)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 78)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Derive Godot object-pool sizes from spawn rate, lifetime, and burst.",
        epilog='Example: pool_sizing_calculator.py --name player_bullet --spawn-rate 12 --lifetime 1.5 --burst 8',
    )
    parser.add_argument("--spec", help="JSON file with an array of pool entries.")
    parser.add_argument("--name", default="pool", help="Pool name (single-entity mode).")
    parser.add_argument("--spawn-rate", type=float, default=0.0, help="Spawns per second (single-entity mode).")
    parser.add_argument("--lifetime", type=float, default=0.0, help="Seconds an instance stays active.")
    parser.add_argument("--burst", type=float, default=0.0, help="Extra simultaneous instances in a burst.")
    parser.add_argument(
        "--margin", type=float, default=DEFAULT_MARGIN, help="Safety margin fraction (default: %.2f)." % DEFAULT_MARGIN
    )
    parser.add_argument("--bytes-per-instance", type=int, default=0, help="Optional memory estimate per instance.")
    parser.add_argument("--max-pool", type=int, default=512, help="Design ceiling per pool (default: 512).")
    parser.add_argument("--max-bytes", type=int, default=64 * 1024 * 1024, help="Total memory ceiling (default: 64 MiB).")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    entries = []
    if args.spec:
        if not os.path.isfile(args.spec):
            sys.stderr.write("error: spec not found: %s\n" % args.spec)
            return 2
        try:
            with open(args.spec, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (IOError, ValueError) as exc:
            sys.stderr.write("error: cannot parse %s (%s)\n" % (args.spec, exc))
            return 2
        if not isinstance(data, list) or not data:
            sys.stderr.write("error: spec must be a non-empty JSON array of pool entries\n")
            return 2
        entries = data
    else:
        if args.spawn_rate <= 0 and args.burst <= 0:
            sys.stderr.write("error: provide --spawn-rate/--lifetime (or --burst), or use --spec\n")
            return 2
        entries = [
            {
                "name": args.name,
                "spawn_rate": args.spawn_rate,
                "lifetime": args.lifetime,
                "burst": args.burst,
                "margin": args.margin,
                "bytes_per_instance": args.bytes_per_instance,
            }
        ]

    pools = []
    try:
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError("every spec entry must be a JSON object")
            pools.append(compute(entry, args.margin))
    except ValueError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    total_instances = sum(p["recommended_size"] for p in pools)
    total_bytes = sum(p["estimated_bytes"] for p in pools)
    violations = []
    for p in pools:
        if p["recommended_size"] > args.max_pool:
            violations.append(
                "pool '%s' needs %d instances, over --max-pool %d: reduce spawn rate or lifetime"
                % (p["name"], p["recommended_size"], args.max_pool)
            )
    if total_bytes > args.max_bytes:
        violations.append(
            "total estimated memory %d bytes exceeds --max-bytes %d" % (total_bytes, args.max_bytes)
        )

    report = {
        "tool": "pool_sizing_calculator",
        "version": "1.0.0",
        "max_pool": args.max_pool,
        "max_bytes": args.max_bytes,
        "pools": pools,
        "totals": {"instances": total_instances, "bytes": total_bytes},
        "violations": violations,
        "verdict": "FAIL" if violations else "PASS",
    }

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print_report(report)
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
