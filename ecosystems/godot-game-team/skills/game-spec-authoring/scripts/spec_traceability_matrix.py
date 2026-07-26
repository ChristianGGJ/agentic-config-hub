#!/usr/bin/env python3
"""Plan -> spec -> test traceability matrix for the godot-game-team ecosystem.

Answers one question mechanically: is every planned task actually specified, and is
every spec actually verified? Builds the matrix, reports the gaps in both
directions, and checks that spec metadata agrees with the plan. Deterministic,
standard-library only, no network and no LLM calls. ASCII-only output.

Inputs
------
  --plan PLAN.md|plan.json   the plan (first fenced json block, or a .json file)
  --specs DIR                directory of GDT-*.md specs
  --tests DIR                optional test directory; a test "covers" an item when
                             the item id appears in its filename or its contents

Rules (id -> what it flags -> severity):

  X1  Plan task with no spec.                                            ERROR
  X2  Spec whose plan_task is not a task in the plan.                    ERROR
  X3  Two or more specs claiming the same plan task.                     ERROR
  X4  Spec with no test referencing its id (ERROR with --require-tests).  WARN
  X5  Test referencing an id that exists in neither plan nor specs.       WARN
  X6  Spec milestone disagrees with the plan task's milestone.            ERROR
  X7  Spec owner disagrees with the plan task's owner.                    ERROR
  X8  Spec marked done while a task it depends on is not done.            WARN

Exit codes: 0 = PASS, 1 = findings at the fail level, 2 = usage/IO/parse error.
"""

import argparse
import json
import os
import re
import sys

RE_ID = re.compile(r"GDT-[A-Z]{2,3}-\d{3,}")
RE_JSON_BLOCK = re.compile(r"```json\s*(.*?)```", re.DOTALL)
RE_FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
RE_KEY = re.compile(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$")

FIX = {
    "X1": "Author the spec, or drop the task from the plan. Untracked work is work nobody owns.",
    "X2": "Point plan_task at a real task id, or add the task to the plan first.",
    "X3": "One task, one spec. Merge them, or split the plan task in two.",
    "X4": "Add a test that names the item id, or record in the spec why it cannot be tested.",
    "X5": "Fix the id in the test, or add the missing plan task and spec.",
    "X6": "Align the spec's milestone with the plan, or move the task in the plan.",
    "X7": "One area, one owner. Fix whichever side is wrong.",
    "X8": "Finish the dependency first, or correct the states. Done means verified, not written.",
}


def finding(rule, severity, where, detail):
    return {"rule": rule, "severity": severity, "where": where, "detail": detail, "fix": FIX[rule]}


def load_plan(path):
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    if path.lower().endswith(".json"):
        return json.loads(text)
    m = RE_JSON_BLOCK.search(text)
    if not m:
        raise ValueError("no fenced ```json block found in %s" % path)
    return json.loads(m.group(1))


def parse_frontmatter(text):
    m = RE_FRONTMATTER.match(text)
    if not m:
        return {}
    data = {}
    for line in m.group(1).splitlines():
        km = RE_KEY.match(line.rstrip())
        if km:
            data[km.group(1).strip()] = km.group(2).strip().strip('"').strip("'")
    return data


def collect_specs(spec_dir):
    specs = []
    for root, dirs, files in os.walk(spec_dir):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in sorted(files):
            if not f.endswith(".md") or not f.upper().startswith("GDT-"):
                continue
            path = os.path.join(root, f)
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                front = parse_frontmatter(fh.read())
            specs.append(
                {
                    "path": path.replace("\\", "/"),
                    "id": front.get("id", ""),
                    "plan_task": front.get("plan_task", ""),
                    "milestone": front.get("milestone", ""),
                    "owner": front.get("owner", ""),
                    "state": front.get("state", ""),
                }
            )
    return specs


def collect_tests(test_dir):
    """Map item id -> [test files]."""
    coverage = {}
    for root, dirs, files in os.walk(test_dir):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in sorted(files):
            if not f.endswith((".gd", ".cs")):
                continue
            path = os.path.join(root, f)
            ids = set(RE_ID.findall(f))
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as fh:
                    ids |= set(RE_ID.findall(fh.read()))
            except IOError:
                continue
            for item_id in ids:
                coverage.setdefault(item_id, []).append(path.replace("\\", "/"))
    return coverage


def build(plan, specs, test_coverage, require_tests):
    findings = []
    tasks = {}
    for task in plan.get("tasks") or []:
        if isinstance(task, dict) and task.get("id"):
            tasks[task["id"]] = task

    specs_by_task = {}
    for spec in specs:
        key = spec["plan_task"] or spec["id"]
        specs_by_task.setdefault(key, []).append(spec)

    for task_id in sorted(specs_by_task):
        group = specs_by_task[task_id]
        if len(group) > 1:
            findings.append(
                finding("X3", "ERROR", task_id, "%d specs claim this task: %s" % (len(group), ", ".join(s["path"] for s in group)))
            )
        if task_id not in tasks:
            for spec in group:
                findings.append(finding("X2", "ERROR", spec["id"] or spec["path"], "plan_task '%s' is not in the plan" % task_id))

    rows = []
    for task_id in sorted(tasks):
        task = tasks[task_id]
        group = specs_by_task.get(task_id, [])
        spec = group[0] if group else None
        tests = test_coverage.get(task_id, [])
        if spec:
            tests = sorted(set(tests) | set(test_coverage.get(spec["id"], [])))

        if not spec:
            findings.append(finding("X1", "ERROR", task_id, "planned task has no spec"))
        else:
            if spec["milestone"] and task.get("milestone") and spec["milestone"] != task["milestone"]:
                findings.append(
                    finding("X6", "ERROR", spec["id"], "spec milestone '%s' != plan milestone '%s'" % (spec["milestone"], task["milestone"]))
                )
            if spec["owner"] and task.get("owner") and spec["owner"] != task["owner"]:
                findings.append(
                    finding("X7", "ERROR", spec["id"], "spec owner '%s' != plan owner '%s'" % (spec["owner"], task["owner"]))
                )
            if not tests:
                findings.append(
                    finding("X4", "ERROR" if require_tests else "WARN", spec["id"], "no test references this item id")
                )

        rows.append(
            {
                "task": task_id,
                "title": task.get("title", ""),
                "owner": task.get("owner", ""),
                "milestone": task.get("milestone", ""),
                "spec": spec["path"] if spec else None,
                "state": spec["state"] if spec else None,
                "tests": tests,
            }
        )

    # X8: done spec with an unfinished dependency
    state_by_task = dict((r["task"], r["state"]) for r in rows)
    for task_id, task in sorted(tasks.items()):
        if state_by_task.get(task_id) != "done":
            continue
        for dep in task.get("depends_on") or []:
            dep_state = state_by_task.get(dep)
            if dep_state != "done":
                findings.append(
                    finding("X8", "WARN", task_id, "marked done while dependency %s is '%s'" % (dep, dep_state or "unknown"))
                )

    # X5: tests referencing unknown ids
    known = set(tasks) | set(s["id"] for s in specs if s["id"])
    for item_id, files in sorted(test_coverage.items()):
        if item_id not in known:
            findings.append(finding("X5", "WARN", item_id, "referenced by %s but unknown to plan and specs" % ", ".join(files[:3])))

    specced = len([r for r in rows if r["spec"]])
    tested = len([r for r in rows if r["tests"]])
    summary = {
        "plan_tasks": len(tasks),
        "specs_found": len(specs),
        "tasks_with_spec": specced,
        "tasks_with_test": tested,
        "spec_coverage_pct": round(100.0 * specced / len(tasks), 1) if tasks else 0.0,
        "test_coverage_pct": round(100.0 * tested / len(tasks), 1) if tasks else 0.0,
        "states": dict(
            (state, len([r for r in rows if r["state"] == state]))
            for state in sorted(set(r["state"] for r in rows if r["state"]))
        ),
    }
    return findings, rows, summary


def print_report(report):
    s = report["summary"]
    print("=" * 84)
    print("SPEC TRACEABILITY MATRIX")
    print("=" * 84)
    print("Plan          : %s" % report["plan"])
    print("Specs dir     : %s" % report["specs_dir"])
    print("Tests dir     : %s" % (report["tests_dir"] or "(not provided)"))
    print("Coverage      : %d/%d tasks specced (%.1f%%), %d/%d tested (%.1f%%)" % (
        s["tasks_with_spec"], s["plan_tasks"], s["spec_coverage_pct"], s["tasks_with_test"], s["plan_tasks"], s["test_coverage_pct"]))
    if s["states"]:
        print("States        : %s" % ", ".join("%s=%d" % kv for kv in sorted(s["states"].items())))
    c = report["counts"]
    print("Findings      : %d ERROR / %d WARN" % (c["error"], c["warn"]))
    print("")
    print("%-16s %-10s %-26s %-9s %s" % ("task", "milestone", "spec", "state", "tests"))
    print("-" * 84)
    for row in report["rows"]:
        spec = os.path.basename(row["spec"]) if row["spec"] else "-- MISSING --"
        tests = ", ".join(os.path.basename(t) for t in row["tests"]) or "-"
        print("%-16s %-10s %-26s %-9s %s" % (row["task"], row["milestone"] or "-", spec[:26], row["state"] or "-", tests[:24]))
    print("")
    for sev in ("ERROR", "WARN"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 84)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 84)
        for f in group:
            print("[%s] %s" % (f["rule"], f["where"]))
            print("      %s" % f["detail"])
            print("      fix : %s" % f["fix"])
        print("")
    if c["total"] == 0:
        print("Full traceability: every task specced, every spec verified, metadata in agreement.")
        print("")
    print("=" * 84)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 84)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Build the plan -> spec -> test matrix and report gaps (rules X1-X8).",
        epilog="Example: spec_traceability_matrix.py --plan PLAN.md --specs specs/ --tests tests/ --json",
    )
    parser.add_argument("--plan", required=True, help="PLAN.md or plan .json.")
    parser.add_argument("--specs", required=True, help="Directory containing GDT-*.md specs.")
    parser.add_argument("--tests", help="Optional directory containing tests (.gd/.cs).")
    parser.add_argument("--require-tests", action="store_true", help="Treat a spec without a test as an ERROR.")
    parser.add_argument(
        "--fail-on",
        choices=("error", "any", "never"),
        default="error",
        help="Exit 1 when findings reach this level (default: error).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.plan):
        sys.stderr.write("error: plan not found: %s\n" % args.plan)
        return 2
    if not os.path.isdir(args.specs):
        sys.stderr.write("error: specs directory not found: %s\n" % args.specs)
        return 2
    if args.tests and not os.path.isdir(args.tests):
        sys.stderr.write("error: tests directory not found: %s\n" % args.tests)
        return 2

    try:
        plan = load_plan(args.plan)
    except (IOError, ValueError) as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    specs = collect_specs(args.specs)
    test_coverage = collect_tests(args.tests) if args.tests else {}
    findings, rows, summary = build(plan, specs, test_coverage, args.require_tests)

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
        "tool": "spec_traceability_matrix",
        "version": "1.0.0",
        "plan": args.plan.replace("\\", "/"),
        "specs_dir": args.specs.replace("\\", "/"),
        "tests_dir": args.tests.replace("\\", "/") if args.tests else None,
        "summary": summary,
        "rows": rows,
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
