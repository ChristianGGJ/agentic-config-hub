#!/usr/bin/env python3
"""FSM / Behavior-Tree specification validator for Godot 4 projects.

Validates a declarative JSON spec BEFORE it is implemented as nodes and scripts,
so unreachable states, dead ends, and nondeterministic transitions are found on
paper instead of in playtesting. Deterministic, standard-library only, no network
and no LLM calls. ASCII-only output.

Two spec kinds, selected by the top-level "type" field:

  type "fsm"  -- finite state machine
    {
      "type": "fsm", "name": "player", "initial": "idle",
      "states": [
        {"id": "idle", "on_enter": "_enter_idle", "on_exit": "",
         "transitions": [{"to": "walk", "trigger": "move_input", "guard": ""}]},
        {"id": "dead", "terminal": true, "transitions": []}
      ]
    }

  type "bt"   -- behavior tree
    {
      "type": "bt", "name": "goblin", "root": "root_selector",
      "nodes": [
        {"id": "root_selector", "kind": "selector", "children": ["chase", "patrol"]},
        {"id": "chase", "kind": "action"},
        {"id": "patrol", "kind": "action"}
      ]
    }

FSM rules (id -> what it flags -> severity):
  F1  malformed spec: missing name / initial / states, or a state without an id   ERROR
  F2  duplicate state id                                                          ERROR
  F3  "initial" is not a declared state                                           ERROR
  F4  transition targets an unknown state                                         ERROR
  F5  state unreachable from "initial"                                            ERROR
  F6  dead end: no outgoing transitions and not marked "terminal": true           ERROR
  F7  nondeterminism: two transitions share a trigger with no distinguishing guard ERROR
  F8  trap: the initial state is not reachable again, and the state is not terminal WARN
  F9  no on_enter and no on_exit hook declared                                     WARN
  F10 self-transition without a guard                                             WARN
  F11 state count above --max-states (default 12): split into a hierarchy          WARN

BT rules:
  B1  unknown node kind (selector|sequence|parallel|inverter|repeater|succeeder|
      condition|action)                                                           ERROR
  B2  composite (selector/sequence/parallel) with no children                      ERROR
  B3  leaf (condition/action) with children                                        ERROR
  B4  decorator (inverter/repeater/succeeder) without exactly one child            ERROR
  B5  child id not declared                                                        ERROR
  B6  duplicate node id                                                            ERROR
  B7  missing or unknown "root"                                                    ERROR
  B8  node unreachable from the root                                               ERROR
  B9  cycle or shared child (a tree node reached twice)                            ERROR
  B10 depth above --max-depth (default 6)                                          WARN
  B11 composite with a single child (pointless indirection)                         WARN

Exit codes: 0 = PASS, 1 = findings at the fail level, 2 = usage/IO/parse error.
"""

import argparse
import collections
import json
import os
import sys

COMPOSITES = ("selector", "sequence", "parallel")
DECORATORS = ("inverter", "repeater", "succeeder")
LEAVES = ("condition", "action")
BT_KINDS = COMPOSITES + DECORATORS + LEAVES

FIX = {
    "F1": "Add the missing field. A spec needs name, initial, and a states array with ids.",
    "F2": "State ids are unique; rename or merge the duplicate.",
    "F3": "Point 'initial' at a declared state id.",
    "F4": "Fix the target id, or declare the missing state.",
    "F5": "Add a transition that reaches this state, or delete it.",
    "F6": "Add an outgoing transition, or mark the state 'terminal': true.",
    "F7": "Give the competing transitions distinct guards, or distinct triggers.",
    "F8": "Add a path back to the initial state, or mark this state terminal.",
    "F9": "Declare on_enter / on_exit so entry and exit effects are explicit.",
    "F10": "Add a guard, or remove the self-transition (it re-enters the state every tick).",
    "F11": "Split into a hierarchical FSM: group related states under a parent state.",
    "B1": "Use one of: %s." % ", ".join(BT_KINDS),
    "B2": "Give the composite children, or make it a leaf.",
    "B3": "Leaves have no children; convert to a composite or drop the children.",
    "B4": "A decorator wraps exactly one child.",
    "B5": "Declare the child node, or fix the id.",
    "B6": "Node ids are unique; rename the duplicate.",
    "B7": "Set 'root' to a declared node id.",
    "B8": "Attach the node under the root, or delete it.",
    "B9": "A behavior tree is a tree: each node has exactly one parent and no cycles.",
    "B10": "Flatten the tree or extract a subtree into its own behavior.",
    "B11": "Remove the composite and use its child directly.",
}


def finding(rule, severity, where, detail):
    return {
        "rule": rule,
        "severity": severity,
        "where": where,
        "detail": detail,
        "fix": FIX.get(rule, ""),
    }


# --- FSM --------------------------------------------------------------------


def validate_fsm(spec, max_states):
    findings = []
    name = spec.get("name")
    initial = spec.get("initial")
    states = spec.get("states")

    if not isinstance(name, str) or not name:
        findings.append(finding("F1", "ERROR", "<spec>", "missing 'name'"))
    if not isinstance(states, list) or not states:
        findings.append(finding("F1", "ERROR", "<spec>", "missing or empty 'states'"))
        return findings, {}
    if not isinstance(initial, str) or not initial:
        findings.append(finding("F1", "ERROR", "<spec>", "missing 'initial'"))

    ids = []
    by_id = {}
    for i, st in enumerate(states):
        if not isinstance(st, dict) or not isinstance(st.get("id"), str) or not st.get("id"):
            findings.append(finding("F1", "ERROR", "states[%d]" % i, "state without a string 'id'"))
            continue
        sid = st["id"]
        if sid in by_id:
            findings.append(finding("F2", "ERROR", sid, "duplicate state id"))
            continue
        ids.append(sid)
        by_id[sid] = st

    if initial and initial not in by_id:
        findings.append(finding("F3", "ERROR", str(initial), "'initial' is not a declared state"))

    # edges + per-state checks
    edges = collections.defaultdict(list)
    for sid in ids:
        st = by_id[sid]
        transitions = st.get("transitions") or []
        terminal = bool(st.get("terminal"))
        if not isinstance(transitions, list):
            findings.append(finding("F1", "ERROR", sid, "'transitions' must be an array"))
            transitions = []

        seen_trigger = {}
        for j, tr in enumerate(transitions):
            where = "%s.transitions[%d]" % (sid, j)
            if not isinstance(tr, dict):
                findings.append(finding("F1", "ERROR", where, "transition must be an object"))
                continue
            to = tr.get("to")
            trigger = tr.get("trigger") or ""
            guard = (tr.get("guard") or "").strip()
            if not isinstance(to, str) or not to:
                findings.append(finding("F1", "ERROR", where, "transition without 'to'"))
                continue
            if to not in by_id:
                findings.append(finding("F4", "ERROR", where, "unknown target state '%s'" % to))
                continue
            edges[sid].append((to, trigger, guard))

            key = trigger
            if key in seen_trigger:
                prev_guard = seen_trigger[key]
                if not guard or not prev_guard or guard == prev_guard:
                    findings.append(
                        finding(
                            "F7",
                            "ERROR",
                            where,
                            "trigger '%s' already leaves '%s' with an indistinguishable guard" % (trigger or "<none>", sid),
                        )
                    )
            else:
                seen_trigger[key] = guard

            if to == sid and not guard:
                findings.append(finding("F10", "WARN", where, "self-transition without a guard"))

        if not transitions and not terminal:
            findings.append(finding("F6", "ERROR", sid, "dead end: no outgoing transitions and not terminal"))

        if not (st.get("on_enter") or st.get("on_exit")):
            findings.append(finding("F9", "WARN", sid, "no on_enter and no on_exit declared"))

    # reachability from initial
    reachable = set()
    if initial in by_id:
        queue = collections.deque([initial])
        reachable.add(initial)
        while queue:
            cur = queue.popleft()
            for to, _t, _g in edges[cur]:
                if to not in reachable:
                    reachable.add(to)
                    queue.append(to)
        for sid in ids:
            if sid not in reachable:
                findings.append(finding("F5", "ERROR", sid, "unreachable from initial state '%s'" % initial))

        # trap detection: can we get back to initial?
        for sid in ids:
            if sid == initial or sid not in reachable:
                continue
            if bool(by_id[sid].get("terminal")):
                continue
            seen = set([sid])
            queue = collections.deque([sid])
            found = False
            while queue and not found:
                cur = queue.popleft()
                for to, _t, _g in edges[cur]:
                    if to == initial:
                        found = True
                        break
                    if to not in seen:
                        seen.add(to)
                        queue.append(to)
            if not found:
                findings.append(finding("F8", "WARN", sid, "no path back to '%s' and not terminal" % initial))

    if len(ids) > max_states:
        findings.append(
            finding("F11", "WARN", "<spec>", "%d states exceeds --max-states %d" % (len(ids), max_states))
        )

    summary = {
        "kind": "fsm",
        "name": name,
        "initial": initial,
        "state_count": len(ids),
        "transition_count": sum(len(v) for v in edges.values()),
        "states": ids,
        "table": [
            {"from": sid, "to": to, "trigger": tr or None, "guard": g or None}
            for sid in ids
            for (to, tr, g) in edges[sid]
        ],
    }
    return findings, summary


# --- BT ---------------------------------------------------------------------


def validate_bt(spec, max_depth):
    findings = []
    name = spec.get("name")
    root = spec.get("root")
    nodes = spec.get("nodes")

    if not isinstance(nodes, list) or not nodes:
        findings.append(finding("B7", "ERROR", "<spec>", "missing or empty 'nodes'"))
        return findings, {}

    by_id = {}
    for i, nd in enumerate(nodes):
        if not isinstance(nd, dict) or not isinstance(nd.get("id"), str) or not nd.get("id"):
            findings.append(finding("B6", "ERROR", "nodes[%d]" % i, "node without a string 'id'"))
            continue
        nid = nd["id"]
        if nid in by_id:
            findings.append(finding("B6", "ERROR", nid, "duplicate node id"))
            continue
        by_id[nid] = nd

    if not isinstance(root, str) or root not in by_id:
        findings.append(finding("B7", "ERROR", str(root), "missing or unknown 'root'"))

    for nid, nd in sorted(by_id.items()):
        kind = nd.get("kind")
        children = nd.get("children") or []
        if kind not in BT_KINDS:
            findings.append(finding("B1", "ERROR", nid, "unknown kind '%s'" % kind))
            continue
        if not isinstance(children, list):
            findings.append(finding("B1", "ERROR", nid, "'children' must be an array"))
            children = []
        for ch in children:
            if ch not in by_id:
                findings.append(finding("B5", "ERROR", nid, "unknown child '%s'" % ch))
        if kind in COMPOSITES:
            if not children:
                findings.append(finding("B2", "ERROR", nid, "composite '%s' has no children" % kind))
            elif len(children) == 1:
                findings.append(finding("B11", "WARN", nid, "composite '%s' with a single child" % kind))
        elif kind in DECORATORS:
            if len(children) != 1:
                findings.append(
                    finding("B4", "ERROR", nid, "decorator '%s' has %d children (expected 1)" % (kind, len(children)))
                )
        else:
            if children:
                findings.append(finding("B3", "ERROR", nid, "leaf '%s' must not have children" % kind))

    # traversal: reachability, cycles/shared children, depth
    depth_of = {}
    if isinstance(root, str) and root in by_id:
        visited = set()
        stack = [(root, 1, (root,))]
        while stack:
            nid, depth, path = stack.pop()
            depth_of[nid] = max(depth_of.get(nid, 0), depth)
            if nid in visited:
                findings.append(finding("B9", "ERROR", nid, "reached twice (cycle or shared child)"))
                continue
            visited.add(nid)
            if depth > max_depth:
                findings.append(finding("B10", "WARN", nid, "depth %d exceeds --max-depth %d" % (depth, max_depth)))
            for ch in (by_id[nid].get("children") or []):
                if ch not in by_id:
                    continue
                if ch in path:
                    findings.append(finding("B9", "ERROR", ch, "cycle: '%s' is its own ancestor" % ch))
                    continue
                stack.append((ch, depth + 1, path + (ch,)))
        for nid in sorted(by_id):
            if nid not in visited:
                findings.append(finding("B8", "ERROR", nid, "unreachable from root '%s'" % root))

    summary = {
        "kind": "bt",
        "name": name,
        "root": root,
        "node_count": len(by_id),
        "max_depth": max(depth_of.values()) if depth_of else 0,
        "leaves": sorted(nid for nid, nd in by_id.items() if nd.get("kind") in LEAVES),
    }
    return findings, summary


# --- reporting --------------------------------------------------------------


def print_report(report):
    print("=" * 72)
    print("FSM / BT SPEC VALIDATOR")
    print("=" * 72)
    s = report["summary"]
    print("Spec file : %s" % report["spec"])
    if s:
        if s.get("kind") == "fsm":
            print("Kind      : FSM '%s' (initial: %s)" % (s.get("name"), s.get("initial")))
            print("Size      : %d states / %d transitions" % (s.get("state_count", 0), s.get("transition_count", 0)))
        else:
            print("Kind      : BT '%s' (root: %s)" % (s.get("name"), s.get("root")))
            print("Size      : %d nodes / max depth %d" % (s.get("node_count", 0), s.get("max_depth", 0)))
    c = report["counts"]
    print("Findings  : %d ERROR / %d WARN" % (c["error"], c["warn"]))
    print("")
    for sev in ("ERROR", "WARN"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 72)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 72)
        for f in group:
            print("[%s] %s" % (f["rule"], f["where"]))
            print("      %s" % f["detail"])
            print("      fix : %s" % f["fix"])
        print("")
    if s and s.get("kind") == "fsm" and s.get("table"):
        print("-" * 72)
        print("TRANSITION TABLE")
        print("-" * 72)
        print("%-16s %-16s %-18s %s" % ("from", "to", "trigger", "guard"))
        for row in s["table"]:
            print(
                "%-16s %-16s %-18s %s"
                % (row["from"], row["to"], row["trigger"] or "-", row["guard"] or "-")
            )
        print("")
    if c["error"] == 0 and c["warn"] == 0:
        print("Spec is clean: reachable, deterministic, no dead ends.")
        print("")
    print("=" * 72)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 72)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate an FSM or behavior-tree JSON spec (rules F1-F11 / B1-B11) before implementing it.",
        epilog="Example: fsm_spec_validator.py specs/fsm/player.json --max-states 10 --json",
    )
    parser.add_argument("spec", help="Path to the JSON spec file.")
    parser.add_argument("--max-states", type=int, default=12, help="FSM state-count warning threshold (default: 12).")
    parser.add_argument("--max-depth", type=int, default=6, help="BT depth warning threshold (default: 6).")
    parser.add_argument(
        "--fail-on",
        choices=("error", "any", "never"),
        default="error",
        help="Exit 1 when findings reach this level (default: error).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.spec):
        sys.stderr.write("error: spec not found: %s\n" % args.spec)
        return 2
    try:
        with open(args.spec, "r", encoding="utf-8") as fh:
            spec = json.load(fh)
    except (IOError, ValueError) as exc:
        sys.stderr.write("error: cannot parse %s (%s)\n" % (args.spec, exc))
        return 2
    if not isinstance(spec, dict):
        sys.stderr.write("error: spec root must be a JSON object\n")
        return 2

    kind = (spec.get("type") or "").lower()
    if kind == "fsm":
        findings, summary = validate_fsm(spec, args.max_states)
    elif kind == "bt":
        findings, summary = validate_bt(spec, args.max_depth)
    else:
        sys.stderr.write("error: top-level 'type' must be 'fsm' or 'bt' (got %r)\n" % spec.get("type"))
        return 2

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
        "tool": "fsm_spec_validator",
        "version": "1.0.0",
        "spec": args.spec.replace("\\", "/"),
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
