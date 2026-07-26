#!/usr/bin/env python3
"""Plan DAG validator for the godot-game-team ecosystem.

Validates the machine-readable plan produced from a user's idea: id format, owner
agreement, dependency graph (acyclic, no dangling edges), milestone coverage,
estimate discipline, and acceptance-criterion checkability. Also computes the
critical path so a plan carries a duration instead of a vibe. Deterministic,
standard-library only, no network and no LLM calls. ASCII-only output.

Input: PLAN.md (the FIRST fenced json block is extracted) or a .json file, in the
shape fixed by context/work-item-and-spec-format.md:

  {
    "name": "vertical-slice", "version": "1.0.0",
    "milestones": [{"id": "M1", "title": "...", "exit_criteria": "..."}],
    "tasks": [{
      "id": "GDT-ARC-001", "title": "...", "area": "ARC",
      "owner": "godot-architecture-agent", "milestone": "M1",
      "estimate_days": 2, "depends_on": [], "acceptance": ["..."], "risk": "..."
    }]
  }

Rules (id -> what it flags -> severity):

  D1  Malformed plan or task: missing name / version / milestones / tasks, or a
      task missing id / title / area / owner / milestone / estimate_days /
      acceptance.                                                       ERROR
  D2  Duplicate task id.                                                ERROR
  D3  Id does not match GDT-<AREA>-<NNN>, or the area is unknown.        ERROR
  D4  Area and owner disagree (see the canonical owner map).             ERROR
  D5  depends_on references an id that is not in the plan.               ERROR
  D6  Cycle in the dependency graph (the cycle is printed).              ERROR
  D7  Task references a milestone that is not declared.                  ERROR
  D8  Declared milestone with no tasks.                                  ERROR
  D9  Milestone exit_criteria missing or not testable.                    WARN
  D10 Acceptance criterion that is neither machine-checkable (command, numeric
      threshold, PASS/zero predicate) nor declared manual with a leading
      "MANUAL:" marker.                                                  WARN
  D13 Task whose every acceptance criterion is MANUAL: nothing about it can be
      verified without a human in the loop.                              WARN
  D11 estimate_days outside 1..--max-estimate (default 3): decompose.     WARN
  D12 Milestone exit criterion whose key terms appear in none of its
      tasks (100%-rule proxy: the criterion may be uncovered).           WARN

Exit codes: 0 = PASS, 1 = findings at the fail level, 2 = usage/IO/parse error.
"""

import argparse
import collections
import json
import os
import re
import sys

CANONICAL_OWNERS = {
    "PLN": "godot-tech-lead",
    "ARC": "godot-architecture-agent",
    "GPL": "godot-gameplay-agent",
    "PRF": "godot-performance-agent",
    "GFX": "godot-graphics-agent",
    "SAV": "godot-persistence-agent",
    "TOL": "godot-tooling-agent",
    "QA": "godot-qa-agent",
    "OPS": "godot-devops-agent",
}

RE_ID = re.compile(r"^GDT-([A-Z]{2,3})-(\d{3,})$")
RE_JSON_BLOCK = re.compile(r"```json\s*(.*?)```", re.DOTALL)
RE_CHECKABLE = re.compile(
    r"`[^`]+`"
    r"|\b[\w_]+\.py\b"
    r"|\b(?:godot|dotnet|python|gut)\b"
    r"|[<>=]=?\s*\d"
    r"|\d+(?:\.\d+)?\s*(?:ms|s|fps|%|mb|kb|frames?|days?)\b"
    r"|\b(?:PASS|FAILS?|FAILED|BLOCKING|ADVISORY|non-?zero)\b"
    r"|\bexit\s+code\b"
    r"|\bzero\b|\bexits?\s+0\b|\bno\s+(?:findings|violations|errors|stutters)\b",
    re.IGNORECASE,
)
STOPWORDS = set(
    """a an the and or of for to in on with at by is are be been end level one two all any each
    from into via that this those these it its their our your no not than then when while use used
    using make makes made new full same both more most less least least very over under after before
    playable working done ready green clean""".split()
)

FIX = {
    "D1": "Fill the missing field. The shape is fixed in context/work-item-and-spec-format.md.",
    "D2": "Ids are unique and never reused, including for dropped work.",
    "D3": "Use GDT-<AREA>-<NNN> with a declared area code.",
    "D4": "One area, one owner. Split the task if two roles are really needed.",
    "D5": "Fix the reference, or add the missing task.",
    "D6": "Break the cycle: one direction must win, or an intermediate task is missing.",
    "D7": "Declare the milestone, or point the task at an existing one.",
    "D8": "Give the milestone tasks, or delete it.",
    "D9": "State a testable exit criterion (a command, a threshold, or an observable state).",
    "D10": "Rewrite as a command, a numeric threshold, or a validator verdict.",
    "D11": "Decompose into tasks of at most the cap; large estimates hide unknowns.",
    "D12": "Add the task that covers this criterion, or narrow the criterion.",
    "D13": "Add at least one automated criterion, or accept that this task can only be signed off by hand.",
}

RE_MANUAL = re.compile(r"^\s*MANUAL\s*:", re.IGNORECASE)
SUFFIXES = ("ations", "ation", "ements", "ement", "ables", "able", "ible", "ings", "ing", "eds", "ed", "es", "s")


def stem(word):
    """Light suffix stripper so 'saveable' matches 'save' and 'exported' matches 'export'."""
    low = word.lower()
    for suffix in SUFFIXES:
        if len(low) > len(suffix) + 3 and low.endswith(suffix):
            return low[: -len(suffix)]
    return low


def finding(rule, severity, where, detail):
    return {"rule": rule, "severity": severity, "where": where, "detail": detail, "fix": FIX[rule]}


def load_plan(path):
    if not os.path.isfile(path):
        raise IOError("plan not found: %s" % path)
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    if path.lower().endswith(".json"):
        return json.loads(text)
    match = RE_JSON_BLOCK.search(text)
    if not match:
        raise ValueError("no fenced ```json block found in %s" % path)
    return json.loads(match.group(1))


def key_terms(text):
    """Stemmed content words, used for the milestone-coverage proxy (rule D12)."""
    terms = set()
    for token in re.findall(r"[A-Za-z][A-Za-z0-9_\-]{3,}", text or ""):
        low = token.lower()
        if low in STOPWORDS:
            continue
        s = stem(low)
        if s in STOPWORDS:
            continue
        terms.add(s)
        # Split identifiers like lfs_attributes_auditor / coupling_scanner into parts.
        for part in re.split(r"[_\-]", low):
            if len(part) > 3 and part not in STOPWORDS:
                terms.add(stem(part))
    return terms


def validate(plan, max_estimate, owner_map):
    findings = []
    if not isinstance(plan, dict):
        return [finding("D1", "ERROR", "<plan>", "plan root must be a JSON object")], {}

    for field in ("name", "version"):
        if not isinstance(plan.get(field), str) or not plan.get(field):
            findings.append(finding("D1", "ERROR", "<plan>", "missing '%s'" % field))

    milestones = plan.get("milestones")
    tasks = plan.get("tasks")
    if not isinstance(milestones, list) or not milestones:
        findings.append(finding("D1", "ERROR", "<plan>", "missing or empty 'milestones'"))
        milestones = []
    if not isinstance(tasks, list) or not tasks:
        findings.append(finding("D1", "ERROR", "<plan>", "missing or empty 'tasks'"))
        return findings, {}

    ms_by_id = {}
    for i, ms in enumerate(milestones):
        if not isinstance(ms, dict) or not isinstance(ms.get("id"), str) or not ms.get("id"):
            findings.append(finding("D1", "ERROR", "milestones[%d]" % i, "milestone without an 'id'"))
            continue
        ms_by_id[ms["id"]] = ms
        criteria = ms.get("exit_criteria")
        if not isinstance(criteria, str) or len(criteria.strip()) < 10:
            findings.append(finding("D9", "WARN", ms["id"], "exit_criteria missing or too vague to test"))

    by_id = {}
    for i, task in enumerate(tasks):
        where = "tasks[%d]" % i
        if not isinstance(task, dict):
            findings.append(finding("D1", "ERROR", where, "task must be an object"))
            continue
        tid = task.get("id")
        if not isinstance(tid, str) or not tid:
            findings.append(finding("D1", "ERROR", where, "task without an 'id'"))
            continue
        if tid in by_id:
            findings.append(finding("D2", "ERROR", tid, "duplicate task id"))
            continue
        by_id[tid] = task

        m = RE_ID.match(tid)
        if not m:
            findings.append(finding("D3", "ERROR", tid, "id does not match GDT-<AREA>-<NNN>"))
        else:
            area_from_id = m.group(1)
            if area_from_id not in owner_map:
                findings.append(finding("D3", "ERROR", tid, "unknown area code '%s'" % area_from_id))
            declared_area = task.get("area")
            if declared_area and declared_area != area_from_id:
                findings.append(
                    finding("D3", "ERROR", tid, "declared area '%s' differs from the id area '%s'" % (declared_area, area_from_id))
                )
            owner = task.get("owner")
            expected = owner_map.get(area_from_id)
            if not owner:
                findings.append(finding("D1", "ERROR", tid, "task without an 'owner'"))
            elif expected and owner != expected:
                findings.append(
                    finding("D4", "ERROR", tid, "owner '%s' is not the canonical owner for %s ('%s')" % (owner, area_from_id, expected))
                )

        if not isinstance(task.get("title"), str) or not task.get("title"):
            findings.append(finding("D1", "ERROR", tid, "task without a 'title'"))

        milestone = task.get("milestone")
        if not milestone:
            findings.append(finding("D1", "ERROR", tid, "task without a 'milestone'"))
        elif milestone not in ms_by_id:
            findings.append(finding("D7", "ERROR", tid, "unknown milestone '%s'" % milestone))

        estimate = task.get("estimate_days")
        if not isinstance(estimate, int) or isinstance(estimate, bool):
            findings.append(finding("D1", "ERROR", tid, "estimate_days must be an integer"))
        elif estimate < 1 or estimate > max_estimate:
            findings.append(
                finding("D11", "WARN", tid, "estimate_days %d outside 1..%d" % (estimate, max_estimate))
            )

        acceptance = task.get("acceptance")
        if not isinstance(acceptance, list) or not acceptance:
            findings.append(finding("D1", "ERROR", tid, "task without at least one acceptance criterion"))
        else:
            manual_count = 0
            for j, criterion in enumerate(acceptance):
                if not isinstance(criterion, str) or not criterion.strip():
                    findings.append(finding("D1", "ERROR", "%s.acceptance[%d]" % (tid, j), "empty acceptance criterion"))
                elif RE_MANUAL.match(criterion):
                    manual_count += 1
                elif not RE_CHECKABLE.search(criterion):
                    findings.append(
                        finding(
                            "D10",
                            "WARN",
                            "%s.acceptance[%d]" % (tid, j),
                            "neither checkable nor declared MANUAL: %r" % criterion[:70],
                        )
                    )
            if manual_count and manual_count == len(acceptance):
                findings.append(
                    finding("D13", "WARN", tid, "every acceptance criterion is MANUAL: nothing is automated")
                )

    # Edges
    edges = collections.defaultdict(list)
    indegree = dict((tid, 0) for tid in by_id)
    for tid, task in by_id.items():
        deps = task.get("depends_on") or []
        if not isinstance(deps, list):
            findings.append(finding("D1", "ERROR", tid, "'depends_on' must be an array"))
            continue
        for dep in deps:
            if dep not in by_id:
                findings.append(finding("D5", "ERROR", tid, "depends_on references unknown task '%s'" % dep))
                continue
            edges[dep].append(tid)
            indegree[tid] += 1

    # Topological order + cycle detection
    queue = collections.deque(sorted(t for t, d in indegree.items() if d == 0))
    order = []
    remaining = dict(indegree)
    while queue:
        cur = queue.popleft()
        order.append(cur)
        for nxt in sorted(edges[cur]):
            remaining[nxt] -= 1
            if remaining[nxt] == 0:
                queue.append(nxt)
    if len(order) < len(by_id):
        stuck = sorted(t for t in by_id if t not in order)
        findings.append(finding("D6", "ERROR", ", ".join(stuck[:6]), "cycle detected among %d task(s)" % len(stuck)))

    # Milestone coverage
    tasks_by_ms = collections.defaultdict(list)
    for tid, task in by_id.items():
        if task.get("milestone"):
            tasks_by_ms[task["milestone"]].append(tid)
    for ms_id, ms in sorted(ms_by_id.items()):
        if not tasks_by_ms.get(ms_id):
            findings.append(finding("D8", "ERROR", ms_id, "milestone has no tasks"))
            continue
        criteria_terms = key_terms(ms.get("exit_criteria", ""))
        covered = set()
        for tid in tasks_by_ms[ms_id]:
            task = by_id[tid]
            covered |= key_terms(task.get("title", ""))
            for criterion in task.get("acceptance") or []:
                if isinstance(criterion, str):
                    covered |= key_terms(criterion)
        uncovered = sorted(criteria_terms - covered)
        if criteria_terms and len(uncovered) >= max(2, len(criteria_terms) // 2):
            findings.append(
                finding("D12", "WARN", ms_id, "exit criterion terms not covered by any task: %s" % ", ".join(uncovered[:6]))
            )

    # Critical path (longest chain by estimate_days)
    longest = {}
    path_from = {}
    for tid in order:
        est = by_id[tid].get("estimate_days")
        est = est if isinstance(est, int) and not isinstance(est, bool) else 0
        deps = [d for d in (by_id[tid].get("depends_on") or []) if d in by_id]
        best_dep = None
        best_len = 0
        for dep in deps:
            if longest.get(dep, 0) > best_len:
                best_len = longest[dep]
                best_dep = dep
        longest[tid] = best_len + est
        path_from[tid] = best_dep
    critical_end = max(longest, key=lambda t: longest[t]) if longest else None
    critical_path = []
    node = critical_end
    while node:
        critical_path.append(node)
        node = path_from.get(node)
    critical_path.reverse()

    summary = {
        "name": plan.get("name"),
        "version": plan.get("version"),
        "task_count": len(by_id),
        "milestone_count": len(ms_by_id),
        "total_estimate_days": sum(
            t.get("estimate_days", 0) for t in by_id.values() if isinstance(t.get("estimate_days"), int)
        ),
        "critical_path": critical_path,
        "critical_path_days": longest.get(critical_end, 0) if critical_end else 0,
        "topological_order": order,
        "tasks_per_milestone": dict((k, len(v)) for k, v in sorted(tasks_by_ms.items())),
        "ready_now": sorted(t for t, d in indegree.items() if d == 0),
    }
    return findings, summary


def print_report(report):
    s = report["summary"]
    print("=" * 74)
    print("PLAN DAG VALIDATOR")
    print("=" * 74)
    print("Plan        : %s" % report["plan"])
    if s:
        print("Name        : %s (version %s)" % (s.get("name"), s.get("version")))
        print("Size        : %d tasks across %d milestones" % (s.get("task_count", 0), s.get("milestone_count", 0)))
        print("Effort      : %d ideal days total" % s.get("total_estimate_days", 0))
        print("Critical    : %d days -> %s" % (s.get("critical_path_days", 0), " -> ".join(s.get("critical_path", []))))
        print("Ready now   : %s" % (", ".join(s.get("ready_now", [])) or "-"))
        if s.get("tasks_per_milestone"):
            print("Per milestone: %s" % ", ".join("%s=%d" % (k, v) for k, v in s["tasks_per_milestone"].items()))
    c = report["counts"]
    print("Findings    : %d ERROR / %d WARN" % (c["error"], c["warn"]))
    print("")
    for sev in ("ERROR", "WARN"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 74)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 74)
        for f in group:
            print("[%s] %s" % (f["rule"], f["where"]))
            print("      %s" % f["detail"])
            print("      fix : %s" % f["fix"])
        print("")
    if c["total"] == 0:
        print("Plan is structurally sound: acyclic, owned, estimated, and checkable.")
        print("")
    print("=" * 74)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 74)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate a plan's task DAG, ids, owners, milestones, and acceptance criteria (rules D1-D12).",
        epilog="Example: plan_dag_validator.py PLAN.md --max-estimate 3 --json",
    )
    parser.add_argument("plan", help="PLAN.md (first fenced json block) or a .json plan file.")
    parser.add_argument("--max-estimate", type=int, default=3, help="Decomposition cap in ideal days (default: 3).")
    parser.add_argument(
        "--owner",
        action="append",
        default=[],
        metavar="AREA=agent",
        help="Override the canonical owner for an area (repeatable).",
    )
    parser.add_argument(
        "--fail-on",
        choices=("error", "any", "never"),
        default="error",
        help="Exit 1 when findings reach this level (default: error).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    owner_map = dict(CANONICAL_OWNERS)
    for override in args.owner:
        if "=" not in override:
            sys.stderr.write("error: --owner expects AREA=agent, got %r\n" % override)
            return 2
        area, agent = override.split("=", 1)
        owner_map[area.strip().upper()] = agent.strip()

    try:
        plan = load_plan(args.plan)
    except (IOError, ValueError) as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    findings, summary = validate(plan, args.max_estimate, owner_map)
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
        "tool": "plan_dag_validator",
        "version": "1.0.0",
        "plan": args.plan.replace("\\", "/"),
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
