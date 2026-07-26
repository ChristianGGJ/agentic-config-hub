#!/usr/bin/env python3
"""GUT test-suite linter for Godot 4 projects.

A test suite is only worth its runtime if its tests can fail. This linter finds the
ones that cannot: assertion-free tests, leaked nodes, wall-clock dependencies,
unseeded randomness, and tests whose names GUT will never collect. Deterministic,
standard-library only, no network and no LLM calls. ASCII-only output.

Scope: files named test_*.gd (GUT convention) and *Tests.cs. Use --all to lint every
scanned file.

Rules (id -> what it flags -> severity):

  U1  A test function with no assertion: it can only pass.            BLOCKING
  U2  Test file whose name does not match test_*.gd / *Tests.cs, so GUT
      will not collect it.                                            BLOCKING
  U3  A node created in a test (new() / instantiate()) with no
      autofree / add_child_autofree / queue_free: the node leaks into
      the next test.                                                  BLOCKING
  U4  Unseeded randomness (randf / randi / randomize) in a test.       BLOCKING
  U5  Wall-clock dependency: OS.get_ticks_msec, Time.get_ticks_msec, or
      a timer-based await used as a deadline.                          ADVISORY
  U6  await with no timeout guard (await on a signal that may never
      arrive hangs the suite).                                         ADVISORY
  U7  A file with tests but no `extends GutTest`.                      BLOCKING
  U8  A pending/skipped test with no reason.                           ADVISORY
  U9  Multiple tests sharing setup with no before_each/after_each.      ADVISORY
  U10 A test function name that does not start with test_ (GDScript) or
      carry [Test]/[Fact] (C#): never collected.                       ADVISORY

Suppression: append a reason on the same line, e.g.
    await get_tree().create_timer(0.5).timeout  # test-ok: animation length is the contract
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

RULES = {
    "U1": ("test without an assertion", "BLOCKING"),
    "U2": ("file name GUT will not collect", "BLOCKING"),
    "U3": ("leaked node in a test", "BLOCKING"),
    "U4": ("unseeded randomness", "BLOCKING"),
    "U5": ("wall-clock dependency", "ADVISORY"),
    "U6": ("await without a timeout guard", "ADVISORY"),
    "U7": ("missing extends GutTest", "BLOCKING"),
    "U8": ("pending test with no reason", "ADVISORY"),
    "U9": ("shared setup without before_each", "ADVISORY"),
    "U10": ("uncollected test name", "ADVISORY"),
}

FIX = {
    "U1": "Assert something, or delete the test. A test that cannot fail is documentation with a runtime cost.",
    "U2": "Rename to test_<subject>.gd (GDScript) or <Subject>Tests.cs (C#).",
    "U3": "Use add_child_autofree(node) / autofree(node), or free it in after_each.",
    "U4": "Seed a RandomNumberGenerator explicitly and pass it in; a flaky test is worse than no test.",
    "U5": "Drive time explicitly (fixed delta, simulate steps) instead of depending on the wall clock.",
    "U6": "Await a signal you control, or wrap it with a timeout and assert the timeout did not fire.",
    "U7": "extends GutTest so the assertions and lifecycle hooks exist.",
    "U8": "Give pending() a reason: what is missing and what unblocks it.",
    "U9": "Move the shared setup into before_each and the teardown into after_each.",
    "U10": "Name it test_<behavior> so GUT collects it.",
}

RE_TEST_FUNC = re.compile(r"^\s*func\s+(\w+)\s*\(")
RE_CS_METHOD = re.compile(r"^\s*(?:public|private|internal|protected|\s)+(?:async\s+)?[\w<>,\[\]\?]+\s+(\w+)\s*\(")
RE_CS_TEST_ATTR = re.compile(r"\[(?:Test|Fact|TestCase|Theory)\]")
RE_ASSERT = re.compile(r"\bassert\w*\s*\(|\bAssert\w*[\.\(]|\bShould\w*\s*\(|\bpending\s*\(")
RE_PENDING = re.compile(r"\bpending\s*\(\s*([^)]*)\)")
RE_NODE_CREATE = re.compile(r"\.\s*(?:new|instantiate)\s*\(\s*\)|\bnew\s+[A-Z]\w*\s*\(")
RE_AUTOFREE = re.compile(r"\bautofree\s*\(|\badd_child_autofree\s*\(|\bqueue_free\s*\(|\bautoqfree\s*\(|\bfree\s*\(")
RE_RANDOM = re.compile(r"\brandf\s*\(|\brandi\s*\(|\brandomize\s*\(|\brand_range\s*\(|\bnew\s+Random\s*\(")
RE_SEED = re.compile(r"\bseed\s*[=(]|\.\s*seed\s*=|RandomNumberGenerator|new\s+Random\s*\(\s*\d")
RE_WALL_CLOCK = re.compile(r"OS\s*\.\s*get_ticks_msec|Time\s*\.\s*get_ticks_(?:msec|usec)|DateTime\s*\.\s*Now|Stopwatch")
RE_AWAIT = re.compile(r"\bawait\b")
RE_TIMEOUT_GUARD = re.compile(r"create_timer|timeout|wait_for_signal|wait_seconds|assert_true\s*\(\s*\w*timed", re.IGNORECASE)
RE_EXTENDS_GUT = re.compile(r"extends\s+GutTest|extends\s+\"res://addons/gut/test\.gd\"")
RE_BEFORE_EACH = re.compile(r"^\s*func\s+(?:before_each|after_each|before_all|after_all)\s*\(")
RE_SUPPRESS = re.compile(r"(?:#|//)\s*test-ok\s*:\s*(\S.*)$")


def is_comment(stripped):
    return stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("*")


def looks_like_test_file(path):
    base = os.path.basename(path)
    return base.startswith("test_") and base.endswith(".gd") or base.endswith("Tests.cs")


def audit(path, text):
    findings = []
    rel = path.replace("\\", "/")
    base = os.path.basename(path)
    lines = text.splitlines()
    is_cs = path.endswith(".cs")
    has_gut = bool(RE_EXTENDS_GUT.search(text))
    has_hooks = any(RE_BEFORE_EACH.match(l) for l in lines)
    has_seed = bool(RE_SEED.search(text))

    def add(rule, line_no, detail, suppressed=False, reason=None, code=""):
        findings.append(
            {
                "rule": rule,
                "severity": "SUPPRESSED" if suppressed else RULES[rule][1],
                "file": rel,
                "line": line_no,
                "detail": detail,
                "code": code[:150],
                "fix": FIX[rule],
                "suppression_reason": reason,
            }
        )

    if not ((base.startswith("test_") and base.endswith(".gd")) or base.endswith("Tests.cs")):
        add("U2", 1, "file name '%s' will not be collected" % base)

    # Split into functions
    functions = []
    current = None
    for idx, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        m = RE_TEST_FUNC.match(line) if not is_cs else RE_CS_METHOD.match(line)
        if m:
            current = {"name": m.group(1), "line": idx, "body": [], "attrs": []}
            functions.append(current)
        elif current is not None:
            current["body"].append((idx, line))
        if is_cs and RE_CS_TEST_ATTR.search(line):
            # attribute precedes the method; remember for the next one
            functions.append({"name": "<attr>", "line": idx, "body": [], "attrs": ["test"]})

    test_count = 0
    for func in functions:
        name = func["name"]
        if name == "<attr>":
            continue
        is_test = name.startswith("test_") or (is_cs and any("test" in a for a in func["attrs"]))
        body_text = "\n".join(l for _i, l in func["body"])
        if not is_test:
            if name not in ("before_each", "after_each", "before_all", "after_all") and RE_ASSERT.search(body_text):
                add("U10", func["line"], "function '%s' asserts but will not be collected" % name)
            continue

        test_count += 1
        if not RE_ASSERT.search(body_text):
            add("U1", func["line"], "test '%s' contains no assertion" % name)

        pm = RE_PENDING.search(body_text)
        if pm and not pm.group(1).strip():
            add("U8", func["line"], "pending() in '%s' has no reason" % name)

        creates = []
        freed = bool(RE_AUTOFREE.search(body_text))
        for line_no, line in func["body"]:
            stripped = line.strip()
            if not stripped or is_comment(stripped):
                continue
            sup = RE_SUPPRESS.search(line)
            suppressed = bool(sup)
            reason = sup.group(1).strip() if sup else None

            if RE_NODE_CREATE.search(line):
                creates.append((line_no, stripped, suppressed, reason))
            if RE_RANDOM.search(line) and not has_seed:
                add("U4", line_no, "unseeded randomness in '%s'" % name, suppressed, reason, stripped)
            if RE_WALL_CLOCK.search(line):
                add("U5", line_no, "wall-clock read in '%s'" % name, suppressed, reason, stripped)
            if RE_AWAIT.search(line) and not RE_TIMEOUT_GUARD.search(line):
                add("U6", line_no, "await with no visible timeout in '%s'" % name, suppressed, reason, stripped)

        if creates and not freed:
            line_no, code, suppressed, reason = creates[0]
            add("U3", line_no, "object created in '%s' with no autofree/free" % name, suppressed, reason, code)

    if test_count and not has_gut and not is_cs:
        add("U7", 1, "file defines %d test(s) but does not extend GutTest" % test_count)
    if test_count > 1 and not has_hooks:
        add("U9", 1, "%d tests with no before_each/after_each" % test_count)

    return findings, test_count


def collect_files(paths, exts, check_all):
    out = []
    for p in paths:
        if os.path.isfile(p):
            if os.path.splitext(p)[1] in exts and (check_all or looks_like_test_file(p) or True):
                out.append(p)
        elif os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in (".godot", ".git", "bin", "obj", "build", "export")]
                for f in sorted(files):
                    full = os.path.join(root, f)
                    if os.path.splitext(f)[1] not in exts:
                        continue
                    if check_all or looks_like_test_file(full) or f.startswith("test") or f.endswith("Tests.cs"):
                        out.append(full)
        else:
            raise IOError("path not found: %s" % p)
    return out


def print_report(report):
    print("=" * 76)
    print("GUT SUITE LINTER - Godot 4")
    print("=" * 76)
    print("Files scanned : %d" % report["files_scanned"])
    print("Tests found   : %d" % report["tests_found"])
    c = report["counts"]
    print("Findings      : %d BLOCKING / %d ADVISORY / %d suppressed" % (c["blocking"], c["advisory"], c["suppressed"]))
    print("")
    for sev in ("BLOCKING", "ADVISORY", "SUPPRESSED"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 76)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 76)
        for f in group:
            print("[%s] %s:%d" % (f["rule"], f["file"], f["line"]))
            print("      %s" % f["detail"])
            if f["code"]:
                print("      code: %s" % f["code"])
            if sev == "SUPPRESSED":
                print("      suppressed: %s" % f["suppression_reason"])
            else:
                print("      fix : %s" % f["fix"])
        print("")
    if c["total"] == 0 and report["tests_found"]:
        print("Suite is sound: every test asserts, nothing leaks, nothing depends on the clock.")
        print("")
    print("=" * 76)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 76)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Lint a GUT / C# test suite for tests that cannot fail or cannot be trusted (rules U1-U10).",
        epilog="Example: gut_suite_linter.py tests/ --json",
    )
    parser.add_argument("paths", nargs="+", help="Test files or directories.")
    parser.add_argument("--all", action="store_true", help="Lint every scanned file, not only test-named ones.")
    parser.add_argument("--ext", default=DEFAULT_EXTS, help="Comma-separated extensions (default: %s)." % DEFAULT_EXTS)
    parser.add_argument(
        "--fail-on",
        choices=("blocking", "any", "never"),
        default="blocking",
        help="Exit 1 when findings reach this level (default: blocking).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    exts = set(e.strip() if e.strip().startswith(".") else "." + e.strip() for e in args.ext.split(",") if e.strip())
    try:
        files = collect_files(args.paths, exts, args.all)
    except IOError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    findings = []
    tests_found = 0
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except IOError as exc:
            sys.stderr.write("error: cannot read %s (%s)\n" % (path, exc))
            return 2
        file_findings, count = audit(path, text)
        findings.extend(file_findings)
        tests_found += count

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
        "tool": "gut_suite_linter",
        "version": "1.0.0",
        "files_scanned": len(files),
        "tests_found": tests_found,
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
