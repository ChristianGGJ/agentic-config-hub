#!/usr/bin/env python3
"""Offline benchmark of what the hub's protocol costs, per recorded engagement.

Each direct subfolder of --planning is an engagement. Every metric is a number or the string
"n/a". "n/a" means "not recorded in this engagement", never "zero": formats differ between
engagements, so an absent artifact says nothing about the cost.

Sources of each metric (all under <engagement>/):
  dispatches           files audits/*-brief*.md; n/a when audits/ does not exist
  remediation_cycles   those brief files whose name has -c<digits> before .md; n/a as above
  child_turns          sum of num_turns over the last "type": "result" line of each
                       audits/*-run.jsonl; n/a when there is no such file
  cost_usd             same files, sum of total_cost_usd (4 decimals)
  duration_s           same files, sum of duration_ms / 1000 (4 decimals)
  verdicts             counts {PASS, PASS_WITH_RISKS, FAIL} of auditor verdicts only: one per
                       verdict item (<id>-SEC-<digits>) and cycle (-c<digits> or none), read from
                       audits/<id>[-cN]-verdict.md, else (file absent or no verdict line)
                       <id>[-cN]-report.md. A verdict line is the first line that, after leading
                       spaces and any leading *, backtick and > characters, starts with VERDICT:;
                       it is classified by the first token after it (surrounding *, backticks and
                       trailing punctuation removed). Plain, bold and backtick forms all count.
  work_classes         counts {S, M, L, IRREVERSIBLE, undeclared} of the specs/*.md files by the first
                       token of their "| Work class |" header row; n/a when specs/ does not exist
                       Evidence, attachment, brief, remarks and prompt-audit files never count.
                       n/a when no item has a verdict line
  verdicts_unclassified  verdict items whose first token is none of the three kinds; n/a when the
                       engagement has no verdict item
  items_without_verdict  verdict items with no verdict line in either file; n/a as above
  decisions            distinct ids matching D-[A-Z0-9][A-Z0-9-]* in manifest*.md; n/a when
                       there is no manifest
  escalations          occurrences of the word ESCALATED in manifest*.md and handoff.md; n/a
                       when there is no manifest

The parts are reported separately on purpose: no figure combines them. A broken JSON line, an
unreadable or undecodable file, a run file with no result line and a result line missing one of
num_turns, total_cost_usd or duration_ms are listed under "skipped" with path and reason; the run
continues. A requested --engagement that does not exist exits 2.
"""
import argparse
import glob
import json
import os
import re
import sys

NA = "n/a"
VERDICT_KEYS = ("PASS", "PASS_WITH_RISKS", "FAIL")
DECISION_RE = re.compile(r"\bD-[A-Z0-9][A-Z0-9-]*\b")
ESCALATED_RE = re.compile(r"\bESCALATED\b")
CYCLE_RE = re.compile(r"-c\d+\.md$")
ITEM_FILE_RE = re.compile(r"^(.*-SEC-\d+)(-c\d+)?-(verdict|report)\.md$")
VERDICT_RE = re.compile(r"^VERDICT:\s*[*`]*\s*([A-Za-z0-9_]+)")
LEAD_RE = re.compile(r"^[ *`>]+")
CLASS_KEYS = ("S", "M", "L", "IRREVERSIBLE", "undeclared")
CLASS_ROW_RE = re.compile(r"^\|\s*Work class\s*\|\s*`?(S|M|L|IRREVERSIBLE)\b", re.M)


def read_text(path, skipped):
    try:
        with open(path, "r", encoding="utf-8", errors="strict") as fh:
            return fh.read()
    except (OSError, IOError) as exc:
        skipped.append({"path": path, "reason": "unreadable: %s" % exc.__class__.__name__})
        return None
    except ValueError:
        skipped.append({"path": path, "reason": "undecodable bytes (not UTF-8)"})
        return None


def sorted_glob(folder, pattern):
    return sorted(p for p in glob.glob(os.path.join(folder, pattern)) if os.path.isfile(p))


def last_result(path, skipped):
    text = read_text(path, skipped)
    if text is None:
        return None
    last = None
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            skipped.append({"path": path, "reason": "broken JSON on line %d" % lineno})
            continue
        if isinstance(obj, dict) and obj.get("type") == "result":
            last = obj
    if last is None:
        skipped.append({"path": path, "reason": "no result line"})
        return None
    missing = [k for k in ("num_turns", "total_cost_usd", "duration_ms") if number(last.get(k)) is None]
    if missing:
        skipped.append({"path": path, "reason": "result line missing %s" % ", ".join(missing)})
        return None
    return last


def verdict_token(text):
    """Return None when there is no verdict line, else the first token ('' when empty)."""
    for line in text.splitlines():
        stripped = LEAD_RE.sub("", line)
        if stripped.startswith("VERDICT:"):
            found = VERDICT_RE.match(stripped)
            return found.group(1) if found else ""
    return None


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value


def measure(eng_dir, skipped):
    audits = os.path.join(eng_dir, "audits")
    m = {}
    if os.path.isdir(audits):
        briefs = [p for p in sorted_glob(audits, "*-brief*.md")]
        m["dispatches"] = len(briefs)
        m["remediation_cycles"] = len([p for p in briefs if CYCLE_RE.search(os.path.basename(p))])
    else:
        m["dispatches"] = NA
        m["remediation_cycles"] = NA
    sums = {"num_turns": [], "total_cost_usd": [], "duration_ms": []}
    for path in sorted_glob(audits, "*-run.jsonl"):
        res = last_result(path, skipped)
        if res is None:
            continue
        for key in sums:
            val = number(res.get(key))
            if val is not None:
                sums[key].append(val)
    m["child_turns"] = sum(sums["num_turns"]) if sums["num_turns"] else NA
    m["cost_usd"] = round(sum(sums["total_cost_usd"]), 4) if sums["total_cost_usd"] else NA
    m["duration_s"] = round(sum(sums["duration_ms"]) / 1000.0, 4) if sums["duration_ms"] else NA
    counts = dict((k, 0) for k in VERDICT_KEYS)
    seen = False
    unclassified = 0
    without = 0
    items = {}
    for path in sorted_glob(audits, "*.md"):
        match = ITEM_FILE_RE.match(os.path.basename(path))
        if match:
            items.setdefault((match.group(1), match.group(2) or ""), {})[match.group(3)] = path
    for key in sorted(items):
        token = None
        for kind in ("verdict", "report"):
            if kind not in items[key]:
                continue
            text = read_text(items[key][kind], skipped)
            token = verdict_token(text) if text is not None else None
            if token is not None:
                break
        if token is None:
            without += 1
            continue
        seen = True
        if token in counts:
            counts[token] += 1
        else:
            unclassified += 1
    m["verdicts"] = counts if seen else NA
    m["verdicts_unclassified"] = unclassified if items else NA
    m["items_without_verdict"] = without if items else NA
    manifests = sorted_glob(eng_dir, "manifest*.md")
    if manifests:
        ids = set()
        esc = 0
        sources = manifests + [p for p in [os.path.join(eng_dir, "handoff.md")] if os.path.isfile(p)]
        for path in sources:
            text = read_text(path, skipped)
            if text is None:
                continue
            if path in manifests:
                ids.update(DECISION_RE.findall(text))
            esc += len(ESCALATED_RE.findall(text))
        m["decisions"] = len(ids)
        m["escalations"] = esc
    else:
        m["decisions"] = NA
        m["escalations"] = NA
    m["work_classes"] = work_classes(eng_dir, skipped)
    return m


def work_classes(eng_dir, skipped):
    """Count specs per declared work class; NA when the engagement has no specs folder."""
    specs = os.path.join(eng_dir, "specs")
    if not os.path.isdir(specs):
        return NA
    counts = dict((k, 0) for k in CLASS_KEYS)
    for path in sorted_glob(specs, "*.md"):
        text = read_text(path, skipped)
        if text is None:
            continue
        found = CLASS_ROW_RE.search(text)
        counts[found.group(1) if found else "undeclared"] += 1
    return counts


def run(planning, names):
    skipped = []
    engagements = []
    try:
        entries = sorted(os.listdir(planning))
    except OSError as exc:
        return None, "cannot list %s: %s" % (planning, exc.__class__.__name__)
    dirs = [n for n in entries if os.path.isdir(os.path.join(planning, n))]
    for wanted in names:
        if wanted not in dirs:
            return None, "engagement not found: %s" % wanted
    for name in entries:
        if names and name not in names:
            continue
        eng_dir = os.path.join(planning, name)
        if os.path.isdir(eng_dir):
            engagements.append({"name": name, "metrics": measure(eng_dir, skipped)})
    return {"tool": "friction_bench", "planning": planning, "engagements": engagements,
            "skipped": skipped}, None


def fmt(value):
    if isinstance(value, dict):
        keys = CLASS_KEYS if "undeclared" in value else VERDICT_KEYS
        return "/".join("%s=%s" % (k, value[k]) for k in keys)
    return str(value)


def render(report):
    cols = ["dispatches", "remediation_cycles", "child_turns", "cost_usd", "duration_s",
            "verdicts", "verdicts_unclassified", "items_without_verdict", "decisions",
            "escalations", "work_classes"]
    lines = ["engagement | " + " | ".join(cols)]
    for eng in report["engagements"]:
        lines.append(eng["name"] + " | " + " | ".join(fmt(eng["metrics"][c]) for c in cols))
    for item in report["skipped"]:
        lines.append("skipped: %s (%s)" % (item["path"], item["reason"]))
    return "\n".join(lines)


def emit(text):
    sys.stdout.write(text.encode("ascii", "backslashreplace").decode("ascii") + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Measure protocol cost per recorded engagement.")
    ap.add_argument("--planning", required=True, help="folder whose subfolders are engagements")
    ap.add_argument("--engagement", action="append", default=[], help="only this engagement (repeatable)")
    ap.add_argument("--json", action="store_true", help="print one JSON object")
    args = ap.parse_args(argv)
    report, err = run(args.planning, args.engagement)
    if report is None:
        sys.stderr.write(err.encode("ascii", "backslashreplace").decode("ascii") + "\n")
        return 2
    emit(json.dumps(report, indent=1, sort_keys=True) if args.json else render(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
