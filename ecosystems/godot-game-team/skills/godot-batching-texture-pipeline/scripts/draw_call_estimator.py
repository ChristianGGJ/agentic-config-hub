#!/usr/bin/env python3
"""Draw-call estimator for Godot 4 2D scenes.

Estimates how many draw calls a 2D scene submits by walking its items in draw
order and counting state changes that break a batch: a different texture,
material, blend mode, canvas layer, or a 2D light. Then it names the breakers and
suggests which textures belong in the same atlas. Deterministic,
standard-library only, no network and no LLM calls. ASCII-only output.

Input: a scene inventory JSON. Items are listed in DRAW ORDER within each z band
(tree order), which is what makes the estimate meaningful:

  {
    "name": "arena_02",
    "ceiling_draw_calls": 300,
    "items": [
      {"id": "floor",  "count": 1,  "texture": "atlas_env",    "material": "default",
       "z_index": -10, "canvas_layer": 0, "blend": "mix", "light": false},
      {"id": "player", "count": 1,  "texture": "atlas_actors", "material": "default",
       "z_index": 0,   "canvas_layer": 0, "blend": "mix", "light": true},
      {"id": "bullets","count": 40, "texture": "atlas_fx",     "material": "additive_mat",
       "z_index": 5,   "canvas_layer": 0, "blend": "add",  "light": false,
       "clip_children": false}
    ]
  }

Defaults: count 1, material "default", z_index 0, canvas_layer 0, blend "mix",
light false, clip_children false.

Rules (id -> what it reports -> severity):

  E1  Draw calls above ceiling_draw_calls (or --ceiling).               ERROR
  E2  Batch broken by a texture change between adjacent items: the two
      textures are atlas candidates.                                    WARN
  E3  Interleaved textures (A, B, A) inside one z band: reordering or
      atlasing removes the extra calls.                                 WARN
  E4  Distinct materials above --max-materials.                          WARN
  E5  Items affected by 2D light above --max-lit-items (each costs extra
      passes).                                                          WARN
  E6  clip_children / canvas_group item: forces an intermediate buffer.  WARN
  E7  Item with count > 1 and a unique material instance: per-instance
      materials cannot batch.                                           WARN

Exit codes: 0 = PASS, 1 = findings at the fail level, 2 = usage/IO/parse error.
"""

import argparse
import collections
import json
import os
import sys

FIX = {
    "E1": "Atlas the textures drawn together, share materials, and group by texture inside each z band.",
    "E2": "Put these two textures in the same atlas so the pair draws in one call.",
    "E3": "Reorder within the z band so each texture is contiguous, or atlas the interleaved textures.",
    "E4": "Reuse one ShaderMaterial instance and vary values with instance uniforms.",
    "E5": "Reduce Light2D count or the number of lit items; unlit items batch freely.",
    "E6": "Remove clip_children where a mask is not required; each one costs an intermediate buffer.",
    "E7": "Share one material across the instances; use instance uniforms for variation.",
}


def norm(item, index):
    return {
        "id": item.get("id") or "item[%d]" % index,
        "count": int(item.get("count", 1) or 1),
        "texture": item.get("texture") or "<none>",
        "material": item.get("material") or "default",
        "z_index": int(item.get("z_index", 0) or 0),
        "canvas_layer": int(item.get("canvas_layer", 0) or 0),
        "blend": item.get("blend") or "mix",
        "light": bool(item.get("light", False)),
        "clip_children": bool(item.get("clip_children", False)),
        "unique_material": bool(item.get("unique_material", False)),
    }


def state_of(item):
    return (item["canvas_layer"], item["texture"], item["material"], item["blend"], item["light"])


def estimate(scene, light_passes, max_materials, max_lit_items, ceiling):
    findings = []
    raw_items = scene.get("items")
    if not isinstance(raw_items, list) or not raw_items:
        return [{"rule": "E1", "severity": "ERROR", "where": "<scene>", "detail": "no 'items' array", "fix": FIX["E1"]}], {}

    items = [norm(it, i) for i, it in enumerate(raw_items) if isinstance(it, dict)]
    # Draw order: canvas layer, then z_index, then declared (tree) order.
    ordered = sorted(range(len(items)), key=lambda i: (items[i]["canvas_layer"], items[i]["z_index"], i))
    ordered_items = [items[i] for i in ordered]

    draw_calls = 0
    batches = []
    previous = None
    for item in ordered_items:
        if previous is None or state_of(item) != state_of(previous):
            draw_calls += 1
            batches.append({"state": state_of(item), "items": [item["id"]], "sprites": item["count"]})
            if previous is not None and item["texture"] != previous["texture"] and item["material"] == previous["material"]:
                findings.append(
                    {
                        "rule": "E2",
                        "severity": "WARN",
                        "where": "%s -> %s" % (previous["id"], item["id"]),
                        "detail": "texture change '%s' -> '%s' breaks the batch" % (previous["texture"], item["texture"]),
                        "fix": FIX["E2"],
                    }
                )
        else:
            batches[-1]["items"].append(item["id"])
            batches[-1]["sprites"] += item["count"]
        if item["light"]:
            draw_calls += max(0, light_passes - 1)
        if item["clip_children"]:
            draw_calls += 1
            findings.append(
                {
                    "rule": "E6",
                    "severity": "WARN",
                    "where": item["id"],
                    "detail": "clip_children/canvas_group forces an intermediate buffer",
                    "fix": FIX["E6"],
                }
            )
        if item["count"] > 1 and item["unique_material"]:
            findings.append(
                {
                    "rule": "E7",
                    "severity": "WARN",
                    "where": item["id"],
                    "detail": "%d instances with a unique material instance cannot batch" % item["count"],
                    "fix": FIX["E7"],
                }
            )
        previous = item

    # E3: interleaving inside a z band (same layer + z_index)
    bands = collections.OrderedDict()
    for item in ordered_items:
        bands.setdefault((item["canvas_layer"], item["z_index"]), []).append(item)
    for (layer, z), band_items in bands.items():
        seen_runs = []
        for item in band_items:
            if not seen_runs or seen_runs[-1] != item["texture"]:
                seen_runs.append(item["texture"])
        counts = collections.Counter(seen_runs)
        repeated = sorted(t for t, n in counts.items() if n > 1)
        if repeated:
            findings.append(
                {
                    "rule": "E3",
                    "severity": "WARN",
                    "where": "layer %d z %d" % (layer, z),
                    "detail": "textures interleaved in this band: %s" % ", ".join(repeated),
                    "fix": FIX["E3"],
                }
            )

    materials = sorted(set(i["material"] for i in items))
    if len(materials) > max_materials:
        findings.append(
            {
                "rule": "E4",
                "severity": "WARN",
                "where": "<scene>",
                "detail": "%d distinct materials exceed --max-materials %d" % (len(materials), max_materials),
                "fix": FIX["E4"],
            }
        )

    lit = [i["id"] for i in items if i["light"]]
    if len(lit) > max_lit_items:
        findings.append(
            {
                "rule": "E5",
                "severity": "WARN",
                "where": "<scene>",
                "detail": "%d lit items exceed --max-lit-items %d" % (len(lit), max_lit_items),
                "fix": FIX["E5"],
            }
        )

    limit = ceiling if ceiling is not None else scene.get("ceiling_draw_calls")
    if limit is not None and draw_calls > int(limit):
        findings.append(
            {
                "rule": "E1",
                "severity": "ERROR",
                "where": "<scene>",
                "detail": "estimated %d draw calls over the ceiling %d" % (draw_calls, int(limit)),
                "fix": FIX["E1"],
            }
        )

    # Atlas suggestions: textures that break batches against each other.
    pair_counts = collections.Counter()
    for a, b in zip(ordered_items, ordered_items[1:]):
        if a["texture"] != b["texture"]:
            pair_counts[tuple(sorted((a["texture"], b["texture"])))] += 1
    suggestions = [
        {"textures": list(pair), "breaks": n}
        for pair, n in pair_counts.most_common(5)
        if n >= 1 and "<none>" not in pair
    ]

    per_texture = collections.Counter()
    for item in items:
        per_texture[item["texture"]] += item["count"]

    summary = {
        "scene": scene.get("name"),
        "items": len(items),
        "sprites": sum(i["count"] for i in items),
        "estimated_draw_calls": draw_calls,
        "ceiling": int(limit) if limit is not None else None,
        "batches": len(batches),
        "materials": materials,
        "lit_items": lit,
        "textures": dict(per_texture),
        "atlas_suggestions": suggestions,
        "bands": len(bands),
    }
    return findings, summary


def print_report(report):
    s = report["summary"]
    print("=" * 76)
    print("DRAW CALL ESTIMATOR - Godot 4 2D")
    print("=" * 76)
    print("Scene         : %s" % (s.get("scene") or report["input"]))
    print("Inventory     : %d items, %d sprites, %d z bands" % (s.get("items", 0), s.get("sprites", 0), s.get("bands", 0)))
    print("Estimate      : %d draw calls (ceiling %s)" % (s.get("estimated_draw_calls", 0), s.get("ceiling")))
    print("Materials     : %d (%s)" % (len(s.get("materials", [])), ", ".join(s.get("materials", []))[:40]))
    print("Lit items     : %d" % len(s.get("lit_items", [])))
    c = report["counts"]
    print("Findings      : %d ERROR / %d WARN" % (c["error"], c["warn"]))
    print("")
    if s.get("textures"):
        print("Sprites per texture")
        print("-" * 76)
        for tex, n in sorted(s["textures"].items(), key=lambda kv: -kv[1]):
            print("  %-32s %5d" % (tex[:32], n))
        print("")
    if s.get("atlas_suggestions"):
        print("Atlas candidates (textures that break batches against each other)")
        print("-" * 76)
        for sug in s["atlas_suggestions"]:
            print("  %-46s breaks: %d" % (" + ".join(sug["textures"])[:46], sug["breaks"]))
        print("")
    for sev in ("ERROR", "WARN"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 76)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 76)
        for f in group:
            print("[%s] %s" % (f["rule"], f["where"]))
            print("      %s" % f["detail"])
            print("      fix : %s" % f["fix"])
        print("")
    print("NOTE: this is a static estimate from the declared inventory. The authority is a")
    print("real capture (see the profiling skill); use this to plan atlases before authoring.")
    print("")
    print("=" * 76)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 76)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Estimate 2D draw calls from a scene inventory and suggest atlas grouping (rules E1-E7).",
        epilog="Example: draw_call_estimator.py scene_inventory.json --ceiling 300 --json",
    )
    parser.add_argument("inventory", help="Scene inventory JSON file.")
    parser.add_argument("--ceiling", type=int, help="Draw-call ceiling (overrides ceiling_draw_calls in the file).")
    parser.add_argument("--light-passes", type=int, default=2, help="Passes for a lit item (default: 2).")
    parser.add_argument("--max-materials", type=int, default=25, help="Distinct-material warning threshold (default: 25).")
    parser.add_argument("--max-lit-items", type=int, default=8, help="Lit-item warning threshold (default: 8).")
    parser.add_argument(
        "--fail-on",
        choices=("error", "any", "never"),
        default="error",
        help="Exit 1 when findings reach this level (default: error).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.inventory):
        sys.stderr.write("error: inventory not found: %s\n" % args.inventory)
        return 2
    try:
        with open(args.inventory, "r", encoding="utf-8") as fh:
            scene = json.load(fh)
    except (IOError, ValueError) as exc:
        sys.stderr.write("error: cannot parse %s (%s)\n" % (args.inventory, exc))
        return 2
    if not isinstance(scene, dict):
        sys.stderr.write("error: inventory root must be a JSON object\n")
        return 2

    findings, summary = estimate(scene, args.light_passes, args.max_materials, args.max_lit_items, args.ceiling)
    errors = [f for f in findings if f["severity"] == "ERROR"]
    warns = [f for f in findings if f["severity"] == "WARN"]
    if args.fail_on == "never":
        verdict = "PASS"
    elif args.fail_on == "any":
        verdict = "FAIL" if findings else "PASS"
    else:
        verdict = "FAIL" if errors else "PASS"

    order = {"ERROR": 0, "WARN": 1}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"], f["where"]))
    report = {
        "tool": "draw_call_estimator",
        "version": "1.0.0",
        "input": args.inventory.replace("\\", "/"),
        "summary": summary,
        "counts": {"error": len(errors), "warn": len(warns), "total": len(findings)},
        "verdict": verdict,
        "fail_on": args.fail_on,
        "findings": findings,
    }
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print_report(report)
    return 1 if verdict == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
