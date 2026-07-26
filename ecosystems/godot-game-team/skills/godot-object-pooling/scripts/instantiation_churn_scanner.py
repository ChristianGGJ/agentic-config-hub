#!/usr/bin/env python3
"""Instantiation / allocation churn scanner for Godot 4 projects (GDScript + C#).

Finds the allocation churn that produces frame spikes: creating and freeing nodes
inside hot paths, loading resources per frame, and the C#-specific per-frame
allocation sources that feed the garbage collector. Deterministic,
standard-library only, no network and no LLM calls. ASCII-only output.

Rules (id -> what it flags -> severity):

  P1  instantiate() / PackedScene.Instantiate() inside a hot path.   BLOCKING
  P2  queue_free() / free() / QueueFree() inside a hot path.         BLOCKING
  P3  Object allocation inside a hot path: X.new() (GDScript) or
      new X(...) on a reference type (C#).                           BLOCKING
  P4  load() / ResourceLoader.load() inside a hot path (disk or cache
      lookup per frame; preload() is parse-time and is fine).        BLOCKING
  P5  duplicate() inside a hot path (deep copies a Resource/Node).   ADVISORY
  P6  LINQ inside a hot path (C#): Where/Select/OrderBy/ToList/Any/
      First - allocates enumerators and closures.                    ADVISORY
  P7  Per-frame string building or logging inside a hot path:
      interpolation, concatenation, print()/GD.Print().              ADVISORY
  P8  Churn pair: the same file both instantiates and frees the same
      kind of thing outside hot paths - a pooling candidate.         ADVISORY

Hot paths: _process, _physics_process, _Process, _PhysicsProcess,
_integrate_forces, _IntegrateForces, plus --extra-hot names.

Suppression: append a reason on the same line, e.g.
    var n = scene.instantiate()  # pool-ok: level load only, not steady state
An empty reason does not suppress.

Exit codes: 0 = clean (per --fail-on), 1 = findings at or above the fail level,
2 = usage/IO error.
"""

import argparse
import json
import os
import re
import sys

DEFAULT_EXTS = ".gd,.cs"
HOT_FUNCS = (
    "_process",
    "_physics_process",
    "_Process",
    "_PhysicsProcess",
    "_integrate_forces",
    "_IntegrateForces",
)

RULES = {
    "P1": ("instantiate in a hot path", "BLOCKING"),
    "P2": ("free in a hot path", "BLOCKING"),
    "P3": ("object allocation in a hot path", "BLOCKING"),
    "P4": ("resource load in a hot path", "BLOCKING"),
    "P5": ("duplicate in a hot path", "ADVISORY"),
    "P6": ("LINQ in a hot path", "ADVISORY"),
    "P7": ("string building / logging in a hot path", "ADVISORY"),
    "P8": ("instantiate+free churn pair (pooling candidate)", "ADVISORY"),
}

FIX = {
    "P1": "Acquire from a pool prewarmed at load time (see assets/node_pool.gd).",
    "P2": "Release to the pool (deactivate) instead of freeing.",
    "P3": "Reuse a preallocated object, or use a value type / struct.",
    "P4": "preload() at parse time, or load once in _ready and cache the reference.",
    "P5": "Duplicate once at setup; per-frame duplication copies the whole resource.",
    "P6": "Replace with an explicit for loop over a cached list.",
    "P7": "Build strings outside the loop; rate-limit debug output or strip it from release builds.",
    "P8": "Route both sides through a pool: acquire instead of instantiate, release instead of free.",
}

RE_INSTANTIATE = re.compile(r"\.\s*(?:instantiate|Instantiate)\s*\(")
RE_FREE = re.compile(r"\b(?:queue_free|QueueFree)\s*\(|\.\s*free\s*\(\s*\)")
RE_GD_NEW = re.compile(r"\b([A-Z]\w*)\s*\.\s*new\s*\(")
RE_CS_NEW = re.compile(r"\bnew\s+([A-Z]\w*)(?:\s*<[^>=;]*>)?\s*[\(\{]")
RE_LOAD = re.compile(r"(?<!pre)\bload\s*\(|ResourceLoader\s*\.\s*[Ll]oad(?:_\w+)?\s*(?:<[^>=;]*>)?\s*\(")
RE_DUPLICATE = re.compile(r"\.\s*(?:duplicate|Duplicate)\s*\(")
RE_LINQ = re.compile(r"\.\s*(?:Where|Select|OrderBy|OrderByDescending|ToList|ToArray|Any|All|First|FirstOrDefault|Sum|GroupBy)\s*\(")
RE_STRING_BUILD = re.compile(r"""\$"|\bstring\.Format\s*\(|\bGD\.Print\w*\s*\(|\bprint\s*\(|\bprint_debug\s*\(|"\s*\+|%\s*\[""")
RE_SUPPRESS = re.compile(r"(?:#|//)\s*pool-ok\s*:\s*(\S.*)$")

RE_GD_FUNC = re.compile(r"^(\s*)func\s+([A-Za-z_]\w*)\s*\(")
RE_CS_METHOD = re.compile(r"^(\s*)(?:public|private|protected|internal|override|virtual|static|async|\s)+[\w<>,\[\]\?]+\s+([A-Za-z_]\w*)\s*\(")

# C# value types and engine structs whose allocation is free (stack) - not churn.
VALUE_TYPES = {
    "Vector2",
    "Vector2I",
    "Vector3",
    "Rect2",
    "Rect2I",
    "Color",
    "Transform2D",
    "Basis",
    "Quaternion",
    "Aabb",
    "Plane",
    "StringName",
    "NodePath",
    "Rid",
    "Callable",
    "Variant",
    "Span",
    "ReadOnlySpan",
}


def is_comment(stripped):
    return stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("*")


def scan_text(text, rel, extra_hot):
    findings = []
    lines = text.splitlines()
    is_cs = rel.endswith(".cs")
    scope_name = "<module>"
    scope_indent = -1
    saw_instantiate = None
    saw_free = None

    for idx, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        stripped = line.strip()

        m = RE_GD_FUNC.match(line)
        if m and not is_cs:
            scope_indent = len(m.group(1))
            scope_name = m.group(2)
        elif is_cs:
            mc = RE_CS_METHOD.match(line)
            if mc and "=" not in line.split("(")[0]:
                scope_indent = len(mc.group(1))
                scope_name = mc.group(2)
            elif stripped == "}" and scope_indent >= 0 and len(line) - len(line.lstrip()) <= scope_indent:
                scope_name = "<class>"
                scope_indent = -1

        if not stripped or is_comment(stripped):
            continue

        hot = scope_name in HOT_FUNCS or scope_name in extra_hot
        sup = RE_SUPPRESS.search(line)
        suppressed = bool(sup)
        reason = sup.group(1).strip() if sup else None

        def add(rule, detail):
            findings.append(
                {
                    "rule": rule,
                    "severity": "SUPPRESSED" if suppressed else RULES[rule][1],
                    "file": rel,
                    "line": idx,
                    "scope": scope_name,
                    "hot_path": hot,
                    "detail": detail,
                    "code": stripped[:160],
                    "fix": FIX[rule],
                    "suppression_reason": reason,
                }
            )

        has_instantiate = bool(RE_INSTANTIATE.search(line))
        has_free = bool(RE_FREE.search(line))
        if has_instantiate and not suppressed and saw_instantiate is None:
            saw_instantiate = idx
        if has_free and not suppressed and saw_free is None:
            saw_free = idx

        if hot:
            if has_instantiate:
                add("P1", "instantiates a scene inside '%s'" % scope_name)
            if has_free:
                add("P2", "frees a node inside '%s'" % scope_name)
            if RE_LOAD.search(line):
                add("P4", "loads a resource inside '%s'" % scope_name)
            if RE_DUPLICATE.search(line):
                add("P5", "duplicates inside '%s'" % scope_name)
            if is_cs:
                for mm in RE_CS_NEW.finditer(line):
                    type_name = mm.group(1)
                    if type_name not in VALUE_TYPES:
                        add("P3", "allocates '%s' every frame" % type_name)
                if RE_LINQ.search(line):
                    add("P6", "LINQ inside '%s'" % scope_name)
            else:
                for mm in RE_GD_NEW.finditer(line):
                    type_name = mm.group(1)
                    if type_name not in VALUE_TYPES:
                        add("P3", "allocates '%s' every frame" % type_name)
            if RE_STRING_BUILD.search(line):
                add("P7", "builds a string or logs inside '%s'" % scope_name)

    if saw_instantiate is not None and saw_free is not None:
        findings.append(
            {
                "rule": "P8",
                "severity": "ADVISORY",
                "file": rel,
                "line": saw_instantiate,
                "scope": "<file>",
                "hot_path": False,
                "detail": "file instantiates (line %d) and frees (line %d): pooling candidate"
                % (saw_instantiate, saw_free),
                "code": "",
                "fix": FIX["P8"],
                "suppression_reason": None,
            }
        )

    return findings


def collect_files(paths, exts):
    out = []
    for p in paths:
        if os.path.isfile(p):
            if os.path.splitext(p)[1] in exts:
                out.append(p)
        elif os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in (".godot", ".git", "bin", "obj", "build", "export", "addons")]
                for f in sorted(files):
                    if os.path.splitext(f)[1] in exts:
                        out.append(os.path.join(root, f))
        else:
            raise IOError("path not found: %s" % p)
    return out


def print_report(report):
    print("=" * 72)
    print("INSTANTIATION CHURN SCANNER - Godot 4")
    print("=" * 72)
    print("Files scanned : %d" % report["files_scanned"])
    c = report["counts"]
    print("Findings      : %d BLOCKING / %d ADVISORY / %d suppressed" % (c["blocking"], c["advisory"], c["suppressed"]))
    print("")
    for sev in ("BLOCKING", "ADVISORY", "SUPPRESSED"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 72)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 72)
        for f in group:
            hot = " [HOT PATH]" if f["hot_path"] else ""
            print("[%s] %s:%d (%s)%s" % (f["rule"], f["file"], f["line"], f["scope"], hot))
            print("      %s" % f["detail"])
            if f["code"]:
                print("      code: %s" % f["code"])
            if sev == "SUPPRESSED":
                print("      suppressed: %s" % f["suppression_reason"])
            else:
                print("      fix : %s" % f["fix"])
        print("")
    if c["total"] == 0:
        print("No churn findings. Steady-state gameplay allocates nothing per frame.")
        print("")
    print("=" * 72)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 72)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Scan Godot 4 sources for per-frame allocation churn (rules P1-P8).",
        epilog="Example: instantiation_churn_scanner.py scripts/ --fail-on blocking --json",
    )
    parser.add_argument("paths", nargs="+", help="Files or directories to scan.")
    parser.add_argument("--ext", default=DEFAULT_EXTS, help="Comma-separated extensions (default: %s)." % DEFAULT_EXTS)
    parser.add_argument("--extra-hot", default="", help="Comma-separated extra hot-path function names.")
    parser.add_argument(
        "--fail-on",
        choices=("blocking", "any", "never"),
        default="blocking",
        help="Exit 1 when findings reach this level (default: blocking).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    exts = set(e.strip() if e.strip().startswith(".") else "." + e.strip() for e in args.ext.split(",") if e.strip())
    extra_hot = set(h.strip() for h in args.extra_hot.split(",") if h.strip())
    try:
        files = collect_files(args.paths, exts)
    except IOError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    findings = []
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except IOError as exc:
            sys.stderr.write("error: cannot read %s (%s)\n" % (path, exc))
            return 2
        findings.extend(scan_text(text, path.replace("\\", "/"), extra_hot))

    blocking = [f for f in findings if f["severity"] == "BLOCKING"]
    advisory = [f for f in findings if f["severity"] == "ADVISORY"]
    suppressed = [f for f in findings if f["severity"] == "SUPPRESSED"]
    if args.fail_on == "never":
        verdict = "PASS"
    elif args.fail_on == "any":
        verdict = "FAIL" if (blocking or advisory) else "PASS"
    else:
        verdict = "FAIL" if blocking else "PASS"

    order = {"BLOCKING": 0, "ADVISORY": 1, "SUPPRESSED": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["file"], f["line"], f["rule"]))
    report = {
        "tool": "instantiation_churn_scanner",
        "version": "1.0.0",
        "files_scanned": len(files),
        "counts": {
            "blocking": len(blocking),
            "advisory": len(advisory),
            "suppressed": len(suppressed),
            "total": len(findings),
        },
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
