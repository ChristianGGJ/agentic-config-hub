#!/usr/bin/env python3
"""Spec validator for the godot-game-team ecosystem.

A spec is the contract an agent executes against. This tool rejects a spec that an
agent could interpret two ways: missing frontmatter fields, wrong id or owner,
missing sections, acceptance criteria that no machine can check, an empty
"Scope: Out", no affected paths, or no verification commands. Deterministic,
standard-library only, no network and no LLM calls. ASCII-only output.

Shape fixed by context/work-item-and-spec-format.md: YAML-ish frontmatter plus
nine sections, in this order:

  Goal / Context to read / Scope / Acceptance criteria / Affected paths /
  Verification commands / Exit conditions / Risks and rollback / Handoff

Rules (id -> what it flags -> severity):

  V1  No frontmatter block, or it cannot be parsed.                     ERROR
  V2  Frontmatter missing a required key (id, title, area, owner,
      plan_task, milestone, estimate_days, state).                      ERROR
  V3  id malformed, area disagrees with the id, or the filename does not
      match the id.                                                     ERROR
  V4  state outside the vocabulary (proposed / approved / in-progress /
      in-audit / remediation / done / dropped).                         ERROR
  V5  owner is not the canonical agent for the area.                    ERROR
  V6  A required section is missing.                                    ERROR
  V7  Sections present but out of the canonical order.                   WARN
  V8  Acceptance criteria section has no numbered items.                 ERROR
  V9  Acceptance criterion neither machine-checkable nor declared with a
      leading "MANUAL:".                                                ERROR
  V10 "Scope" does not declare what is OUT (or declares it empty).       ERROR
  V11 "Affected paths" has no create:/modify:/delete: entry.             ERROR
  V12 "Verification commands" contains no fenced code block.            ERROR
  V13 "Exit conditions" does not name max_iterations, budget,
      success_predicate, and an escalation target.                       WARN
  V14 A file listed under "Context to read" does not exist (only checked
      when --project-root is given).                                     WARN

Exit codes: 0 = PASS, 1 = findings at the fail level, 2 = usage/IO error.
"""

import argparse
import json
import os
import re
import sys

REQUIRED_KEYS = ("id", "title", "area", "owner", "plan_task", "milestone", "estimate_days", "state")
STATES = ("proposed", "approved", "in-progress", "in-audit", "remediation", "done", "dropped")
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
SECTIONS = (
    "goal",
    "context to read",
    "scope",
    "acceptance criteria",
    "affected paths",
    "verification commands",
    "exit conditions",
    "risks and rollback",
    "handoff",
)

RE_ID = re.compile(r"^GDT-([A-Z]{2,3})-(\d{3,})$")
RE_FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
RE_KEY = re.compile(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$")
RE_HEADING = re.compile(r"^\s{0,3}#{2,4}\s+(.+?)\s*$")
RE_NUMBERED = re.compile(r"^\s*(?:\d+[.)]|[-*])\s+(\S.*)$")
RE_MANUAL = re.compile(r"^\s*MANUAL\s*:", re.IGNORECASE)
RE_CHECKABLE = re.compile(
    r"`[^`]+`"
    r"|\b[\w_]+\.py\b"
    r"|\b(?:godot|dotnet|python|gut)\b"
    r"|[<>=]=?\s*\d"
    r"|\d+(?:\.\d+)?\s*(?:ms|s|fps|%|mb|kb|frames?|days?)\b"
    r"|\b(?:PASS|FAILS?|FAILED|BLOCKING|ADVISORY|non-?zero)\b"
    r"|\bexit\s+code\b|\bexits?\s+0\b|\bzero\b"
    r"|\bno\s+(?:findings|violations|errors|stutters)\b",
    re.IGNORECASE,
)
RE_PATH_ENTRY = re.compile(r"^\s*(?:[-*]\s*)?(create|modify|delete|rename)\s*:", re.IGNORECASE)
RE_FENCE = re.compile(r"^\s*```")
RE_SCOPE_OUT = re.compile(r"\*\*out:?\*\*\s*(.*)|^\s*out\s*:\s*(.*)", re.IGNORECASE)

FIX = {
    "V1": "Add the frontmatter block delimited by --- lines.",
    "V2": "Add the missing key. The full list is in context/work-item-and-spec-format.md.",
    "V3": "Use GDT-<AREA>-<NNN>, keep area in sync, and name the file after the id.",
    "V4": "Use one of: %s." % ", ".join(STATES),
    "V5": "One area, one owner. Reassign, or split the work item.",
    "V6": "Add the section. All nine are mandatory, in order.",
    "V7": "Reorder the sections to the canonical order so specs are skimmable.",
    "V8": "List at least one numbered acceptance criterion.",
    "V9": "Rewrite as a command, threshold, or validator verdict - or prefix it with MANUAL:.",
    "V10": "State what this item does NOT do. An empty Out is how scope creep enters.",
    "V11": "List every path as create:/modify:/delete:. Anything unlisted is out of scope.",
    "V12": "Add the exact commands in a fenced block so the agent and CI run the same thing.",
    "V13": "Name max_iterations, budget, success_predicate, and who is escalated to.",
    "V14": "Fix the path, or drop the reference. An agent cannot read a file that is not there.",
}


def finding(rule, severity, where, detail):
    return {"rule": rule, "severity": severity, "where": where, "detail": detail, "fix": FIX[rule]}


def parse_frontmatter(text):
    m = RE_FRONTMATTER.match(text)
    if not m:
        return None, text
    data = {}
    for line in m.group(1).splitlines():
        line = line.rstrip()
        if not line.strip() or line.strip().startswith("#"):
            continue
        km = RE_KEY.match(line)
        if km:
            value = km.group(2).strip().strip('"').strip("'")
            data[km.group(1).strip()] = value
    return data, text[m.end():]


def split_sections(body):
    """Return [(normalized_heading, [lines])] in document order."""
    sections = []
    current = None
    for line in body.splitlines():
        hm = RE_HEADING.match(line)
        if hm:
            title = hm.group(1).strip().lower()
            title = re.sub(r"\(.*?\)", "", title).strip()
            title = re.sub(r"[^a-z ]", "", title).strip()
            current = (title, [])
            sections.append(current)
        elif current is not None:
            current[1].append(line)
    return sections


def validate_spec(path, text):
    findings = []
    rel = path.replace("\\", "/")
    base = os.path.basename(path)

    front, body = parse_frontmatter(text)
    if front is None:
        findings.append(finding("V1", "ERROR", rel, "no frontmatter block found"))
        front = {}

    for key in REQUIRED_KEYS:
        if key not in front or not front[key]:
            findings.append(finding("V2", "ERROR", rel, "frontmatter missing '%s'" % key))

    spec_id = front.get("id", "")
    area_from_id = None
    if spec_id:
        m = RE_ID.match(spec_id)
        if not m:
            findings.append(finding("V3", "ERROR", spec_id, "id does not match GDT-<AREA>-<NNN>"))
        else:
            area_from_id = m.group(1)
            if area_from_id not in CANONICAL_OWNERS:
                findings.append(finding("V3", "ERROR", spec_id, "unknown area code '%s'" % area_from_id))
            declared = front.get("area")
            if declared and declared != area_from_id:
                findings.append(finding("V3", "ERROR", spec_id, "area '%s' differs from the id area '%s'" % (declared, area_from_id)))
            expected_name = spec_id + ".md"
            if base != expected_name and not base.startswith(spec_id):
                findings.append(finding("V3", "ERROR", rel, "filename should be %s" % expected_name))
            owner = front.get("owner")
            expected_owner = CANONICAL_OWNERS.get(area_from_id)
            if owner and expected_owner and owner != expected_owner:
                findings.append(finding("V5", "ERROR", spec_id, "owner '%s' is not canonical for %s ('%s')" % (owner, area_from_id, expected_owner)))

    state = (front.get("state") or "").strip()
    if state and state not in STATES:
        findings.append(finding("V4", "ERROR", spec_id or rel, "state '%s' is not in the vocabulary" % state))

    sections = split_sections(body)
    present = [title for title, _lines in sections]
    by_title = {}
    for title, lines in sections:
        by_title.setdefault(title, []).extend(lines)

    for required in SECTIONS:
        if required not in by_title:
            findings.append(finding("V6", "ERROR", spec_id or rel, "missing section '%s'" % required))

    ordered_present = [t for t in present if t in SECTIONS]
    canonical_order = [t for t in SECTIONS if t in ordered_present]
    if ordered_present != canonical_order:
        findings.append(
            finding("V7", "WARN", spec_id or rel, "section order is %s, expected %s" % (" > ".join(ordered_present), " > ".join(canonical_order)))
        )

    # Acceptance criteria
    acceptance_lines = by_title.get("acceptance criteria", [])
    items = [m.group(1).strip() for m in (RE_NUMBERED.match(l) for l in acceptance_lines) if m]
    if not items:
        findings.append(finding("V8", "ERROR", spec_id or rel, "acceptance criteria section has no numbered items"))
    for i, item in enumerate(items, 1):
        if RE_MANUAL.match(item):
            continue
        if not RE_CHECKABLE.search(item):
            findings.append(
                finding("V9", "ERROR", "%s acceptance[%d]" % (spec_id or rel, i), "not checkable and not MANUAL: %r" % item[:70])
            )

    # Scope: Out
    scope_lines = by_title.get("scope", [])
    out_declared = False
    for line in scope_lines:
        m = RE_SCOPE_OUT.search(line)
        if m:
            tail = (m.group(1) or m.group(2) or "").strip()
            if tail and tail not in ("-", "none", "n/a"):
                out_declared = True
    if scope_lines and not out_declared:
        findings.append(finding("V10", "ERROR", spec_id or rel, "Scope does not declare a non-empty Out"))

    # Affected paths
    path_lines = by_title.get("affected paths", [])
    if path_lines and not any(RE_PATH_ENTRY.match(l) for l in path_lines):
        findings.append(finding("V11", "ERROR", spec_id or rel, "no create:/modify:/delete: entries"))

    # Verification commands
    verify_lines = by_title.get("verification commands", [])
    if verify_lines and not any(RE_FENCE.match(l) for l in verify_lines):
        findings.append(finding("V12", "ERROR", spec_id or rel, "no fenced command block"))

    # Exit conditions
    exit_text = "\n".join(by_title.get("exit conditions", [])).lower()
    if exit_text:
        missing = [
            name
            for name in ("max_iterations", "budget", "success_predicate")
            if name not in exit_text
        ]
        if "escalat" not in exit_text:
            missing.append("escalation target")
        if missing:
            findings.append(finding("V13", "WARN", spec_id or rel, "exit conditions omit: %s" % ", ".join(missing)))

    return findings, {
        "id": spec_id,
        "state": state,
        "area": front.get("area"),
        "owner": front.get("owner"),
        "plan_task": front.get("plan_task"),
        "milestone": front.get("milestone"),
        "sections_present": len([t for t in present if t in SECTIONS]),
        "acceptance_items": len(items),
        "manual_items": len([i for i in items if RE_MANUAL.match(i)]),
        "context_files": [
            m.group(1)
            for m in (re.match(r"^\s*[-*]\s+(\S+\.(?:md|gd|cs|json|tscn|cfg))\s*$", l) for l in by_title.get("context to read", []))
            if m
        ],
    }


def collect_specs(paths):
    out = []
    for p in paths:
        if os.path.isfile(p):
            out.append(p)
        elif os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if not d.startswith(".")]
                for f in sorted(files):
                    if f.endswith(".md") and f.upper().startswith("GDT-"):
                        out.append(os.path.join(root, f))
        else:
            raise IOError("path not found: %s" % p)
    return out


def print_report(report):
    print("=" * 76)
    print("SPEC VALIDATOR")
    print("=" * 76)
    print("Specs checked : %d" % report["specs_checked"])
    c = report["counts"]
    print("Findings      : %d ERROR / %d WARN" % (c["error"], c["warn"]))
    print("")
    if report["specs"]:
        print("%-16s %-12s %-24s %8s %7s" % ("id", "state", "owner", "criteria", "manual"))
        print("-" * 76)
        for s in report["specs"]:
            print(
                "%-16s %-12s %-24s %8d %7d"
                % (s["id"] or "-", s["state"] or "-", (s["owner"] or "-")[:24], s["acceptance_items"], s["manual_items"])
            )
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
        print("Every spec is executable: owned, scoped, checkable, and verifiable.")
        print("")
    print("=" * 76)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 76)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate work-item specs against the ecosystem contract (rules V1-V14).",
        epilog="Example: spec_validator.py specs/ --project-root . --json",
    )
    parser.add_argument("paths", nargs="+", help="Spec files or directories (files named GDT-*.md).")
    parser.add_argument("--project-root", help="Resolve 'Context to read' paths against this root (enables V14).")
    parser.add_argument(
        "--fail-on",
        choices=("error", "any", "never"),
        default="error",
        help="Exit 1 when findings reach this level (default: error).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    try:
        files = collect_specs(args.paths)
    except IOError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2
    if not files:
        sys.stderr.write("error: no spec files found (expected files named GDT-*.md)\n")
        return 2

    findings = []
    specs = []
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except IOError as exc:
            sys.stderr.write("error: cannot read %s (%s)\n" % (path, exc))
            return 2
        file_findings, summary = validate_spec(path, text)
        if args.project_root:
            for ref in summary["context_files"]:
                if not os.path.isfile(os.path.join(args.project_root, ref)):
                    file_findings.append(
                        finding("V14", "WARN", summary["id"] or path, "context file not found: %s" % ref)
                    )
        findings.extend(file_findings)
        specs.append(summary)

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
        "tool": "spec_validator",
        "version": "1.0.0",
        "specs_checked": len(files),
        "specs": specs,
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
