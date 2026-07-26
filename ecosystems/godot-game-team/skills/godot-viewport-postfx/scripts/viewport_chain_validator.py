#!/usr/bin/env python3
"""Viewport / post-processing chain validator for Godot 4 2D.

A post-processing chain is cheap to draw on a whiteboard and expensive to get
wrong: a missing BackBufferCopy makes a screen-reading shader render nothing, an
extra full-screen pass silently doubles bandwidth, and a non-integer scale turns
pixel art into mush. This validates the declared chain before it is built.
Deterministic, standard-library only, no network and no LLM calls. ASCII-only
output.

Input: a chain spec JSON.

  {
    "name": "gameplay_postfx",
    "max_full_screen_passes": 2,
    "base_resolution": [640, 360],
    "window_size": [1280, 720],
    "nodes": [
      {"id": "world_viewport", "type": "SubViewport", "size": [640, 360],
       "update_mode": "always", "children": ["world_root"]},
      {"id": "world_container", "type": "SubViewportContainer",
       "viewport": "world_viewport", "stretch": true},
      {"id": "screen_copy", "type": "BackBufferCopy", "order": 10},
      {"id": "crt", "type": "FullScreenPass", "shader": "crt.gdshader",
       "reads_screen": true, "order": 20}
    ]
  }

Node types: SubViewport, SubViewportContainer, FullScreenPass, BackBufferCopy,
Camera2D.

Rules (id -> what it flags -> severity):

  W1  Malformed spec or node (missing id/type).                          ERROR
  W2  Unknown node type.                                                 ERROR
  W3  SubViewportContainer referencing an unknown viewport.               ERROR
  W4  SubViewport with no declared update_mode, or 'always' on a viewport
      that is not the main world (it re-renders every frame).            WARN
  W5  More full-screen passes than max_full_screen_passes.               ERROR
  W6  A pass with reads_screen=true and no BackBufferCopy earlier in the
      order (in 2D the screen read needs one).                            ERROR
  W7  Two nodes sharing an order value: draw order is then undefined.     WARN
  W8  window_size is not an integer multiple of base_resolution (pixel
      art scaling).                                                       WARN
  W9  SubViewport larger than the window (wasted fill).                    WARN
  W10 SubViewport with neither children nor a camera: renders nothing.     WARN
  W11 SubViewport never referenced by a container or a camera: orphan.     WARN

Exit codes: 0 = PASS, 1 = findings at the fail level, 2 = usage/IO/parse error.
"""

import argparse
import json
import os
import sys

TYPES = ("SubViewport", "SubViewportContainer", "FullScreenPass", "BackBufferCopy", "Camera2D")
UPDATE_MODES = ("always", "once", "when_visible", "when_parent_visible", "disabled")

FIX = {
    "W1": "Give every node an id and a type; the shape is in the tool docstring.",
    "W2": "Use one of: %s." % ", ".join(TYPES),
    "W3": "Point 'viewport' at a declared SubViewport id.",
    "W4": "Declare update_mode; use when_visible for anything that is not the main world view.",
    "W5": "Merge passes into one shader, or drop an effect. Each pass is full-screen bandwidth.",
    "W6": "Add a BackBufferCopy with a lower order than the reading pass.",
    "W7": "Give each node a distinct order; draw order is the semantics of a chain.",
    "W8": "Use an integer scale (base * N) or accept non-pixel-perfect scaling explicitly.",
    "W9": "Size the viewport to what is displayed; extra pixels cost fill for nothing.",
    "W10": "Add the content (children) or a camera, or delete the viewport.",
    "W11": "Attach it to a SubViewportContainer / ViewportTexture consumer, or delete it.",
}


def finding(rule, severity, where, detail):
    return {"rule": rule, "severity": severity, "where": where, "detail": detail, "fix": FIX[rule]}


def validate(spec, max_passes_override):
    findings = []
    nodes = spec.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        return [finding("W1", "ERROR", "<spec>", "missing or empty 'nodes'")], {}

    by_id = {}
    for i, node in enumerate(nodes):
        if not isinstance(node, dict) or not node.get("id") or not node.get("type"):
            findings.append(finding("W1", "ERROR", "nodes[%d]" % i, "node without an id or a type"))
            continue
        if node["id"] in by_id:
            findings.append(finding("W1", "ERROR", node["id"], "duplicate node id"))
            continue
        if node["type"] not in TYPES:
            findings.append(finding("W2", "ERROR", node["id"], "unknown type '%s'" % node["type"]))
            continue
        by_id[node["id"]] = node

    window = spec.get("window_size") or []
    base = spec.get("base_resolution") or []
    if len(window) == 2 and len(base) == 2 and base[0] and base[1]:
        sx = window[0] / float(base[0])
        sy = window[1] / float(base[1])
        if abs(sx - round(sx)) > 1e-6 or abs(sy - round(sy)) > 1e-6 or abs(sx - sy) > 1e-6:
            findings.append(
                finding(
                    "W8",
                    "WARN",
                    "<spec>",
                    "window %dx%d is not an integer uniform multiple of base %dx%d (scale %.3f x %.3f)"
                    % (window[0], window[1], base[0], base[1], sx, sy),
                )
            )
        scale = round(sx, 3)
    else:
        scale = None

    referenced_viewports = set()
    for node in by_id.values():
        if node["type"] == "SubViewportContainer":
            target = node.get("viewport")
            if not target or target not in by_id or by_id[target]["type"] != "SubViewport":
                findings.append(finding("W3", "ERROR", node["id"], "viewport '%s' is not a declared SubViewport" % target))
            else:
                referenced_viewports.add(target)
        if node.get("renders_to"):
            referenced_viewports.add(node["renders_to"])

    for node in by_id.values():
        if node["type"] != "SubViewport":
            continue
        mode = node.get("update_mode")
        if mode is None:
            findings.append(finding("W4", "WARN", node["id"], "no update_mode declared"))
        elif mode not in UPDATE_MODES:
            findings.append(finding("W4", "WARN", node["id"], "unknown update_mode '%s'" % mode))
        elif mode == "always" and not node.get("main_world", False):
            findings.append(finding("W4", "WARN", node["id"], "update_mode 'always' on a secondary viewport"))
        if not node.get("children") and not node.get("camera"):
            findings.append(finding("W10", "WARN", node["id"], "no children and no camera"))
        size = node.get("size") or []
        if len(size) == 2 and len(window) == 2 and (size[0] > window[0] or size[1] > window[1]):
            findings.append(
                finding("W9", "WARN", node["id"], "viewport %dx%d is larger than the window %dx%d" % (size[0], size[1], window[0], window[1]))
            )
        if node["id"] not in referenced_viewports:
            findings.append(finding("W11", "WARN", node["id"], "never referenced by a container or a consumer"))

    ordered = sorted(
        (n for n in by_id.values() if n.get("order") is not None),
        key=lambda n: (n.get("order"), n["id"]),
    )
    seen_orders = {}
    for node in ordered:
        seen_orders.setdefault(node["order"], []).append(node["id"])
    for order_value, ids in sorted(seen_orders.items()):
        if len(ids) > 1:
            findings.append(finding("W7", "WARN", ", ".join(ids), "share order value %s" % order_value))

    passes = [n for n in by_id.values() if n["type"] == "FullScreenPass"]
    limit = max_passes_override if max_passes_override is not None else spec.get("max_full_screen_passes", 2)
    if len(passes) > int(limit):
        findings.append(
            finding("W5", "ERROR", "<spec>", "%d full-screen passes exceed the ceiling %d" % (len(passes), int(limit)))
        )

    copies = [n for n in by_id.values() if n["type"] == "BackBufferCopy"]
    for node in passes:
        if not node.get("reads_screen"):
            continue
        node_order = node.get("order")
        earlier = [
            c
            for c in copies
            if c.get("order") is not None and node_order is not None and c["order"] < node_order
        ]
        if not earlier:
            findings.append(
                finding("W6", "ERROR", node["id"], "reads the screen but no BackBufferCopy has a lower order")
            )

    pixels = window[0] * window[1] if len(window) == 2 else 0
    summary = {
        "name": spec.get("name"),
        "nodes": len(by_id),
        "viewports": [n["id"] for n in by_id.values() if n["type"] == "SubViewport"],
        "full_screen_passes": [n["id"] for n in passes],
        "screen_reads": [n["id"] for n in passes if n.get("reads_screen")],
        "back_buffer_copies": [n["id"] for n in copies],
        "max_full_screen_passes": int(limit),
        "scale": scale,
        "window_pixels": pixels,
        "extra_full_screen_pixels": pixels * len(passes),
        "draw_order": [n["id"] for n in ordered],
    }
    return findings, summary


def print_report(report):
    s = report["summary"]
    print("=" * 76)
    print("VIEWPORT / POST-FX CHAIN VALIDATOR - Godot 4 2D")
    print("=" * 76)
    print("Chain         : %s" % (s.get("name") or report["input"]))
    print("Nodes         : %d (%d viewports, %d full-screen passes, ceiling %s)" % (
        s.get("nodes", 0), len(s.get("viewports", [])), len(s.get("full_screen_passes", [])), s.get("max_full_screen_passes")))
    if s.get("scale") is not None:
        print("Scale         : %s x base resolution" % s["scale"])
    if s.get("window_pixels"):
        print("Bandwidth     : %d window pixels, %d extra full-screen pixels per frame" % (s["window_pixels"], s["extra_full_screen_pixels"]))
    if s.get("draw_order"):
        print("Draw order    : %s" % " -> ".join(s["draw_order"]))
    if s.get("screen_reads"):
        print("Screen reads  : %s (BackBufferCopy: %s)" % (", ".join(s["screen_reads"]), ", ".join(s.get("back_buffer_copies", [])) or "none"))
    c = report["counts"]
    print("Findings      : %d ERROR / %d WARN" % (c["error"], c["warn"]))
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
    if c["total"] == 0:
        print("Chain is sound: passes within budget, screen reads backed, order defined.")
        print("")
    print("=" * 76)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 76)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate a Godot 4 2D viewport / post-processing chain spec (rules W1-W11).",
        epilog="Example: viewport_chain_validator.py postfx_chain.json --max-passes 2 --json",
    )
    parser.add_argument("chain", help="Chain spec JSON file.")
    parser.add_argument("--max-passes", type=int, help="Full-screen pass ceiling (overrides the spec).")
    parser.add_argument(
        "--fail-on",
        choices=("error", "any", "never"),
        default="error",
        help="Exit 1 when findings reach this level (default: error).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.chain):
        sys.stderr.write("error: chain spec not found: %s\n" % args.chain)
        return 2
    try:
        with open(args.chain, "r", encoding="utf-8") as fh:
            spec = json.load(fh)
    except (IOError, ValueError) as exc:
        sys.stderr.write("error: cannot parse %s (%s)\n" % (args.chain, exc))
        return 2
    if not isinstance(spec, dict):
        sys.stderr.write("error: spec root must be a JSON object\n")
        return 2

    findings, summary = validate(spec, args.max_passes)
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
        "tool": "viewport_chain_validator",
        "version": "1.0.0",
        "input": args.chain.replace("\\", "/"),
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
