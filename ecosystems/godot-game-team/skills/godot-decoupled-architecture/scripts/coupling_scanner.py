#!/usr/bin/env python3
"""Coupling scanner for Godot 4 projects (GDScript + C#).

Scans .gd and .cs sources and reports node-coupling defects: hardcoded node
paths, upward reaches, sibling reaches, per-frame tree searches, and absolute
paths to autoloads. Deterministic, standard-library only, no network and no LLM
calls. ASCII-only output.

Rules (rule id -> what it flags -> default severity):

  C1  Absolute node path to a NON-autoload node: get_node("/root/Foo/Bar"),
      $"/root/...", GetNode("/root/..."). Binds the caller to the whole tree
      shape.                                                        BLOCKING
  C2  Absolute node path to a DECLARED autoload: get_node("/root/EventBus").
      Works, but the global name (EventBus) is the stable access path. ADVISORY
  C3  Upward reach beyond the parent: get_parent().get_parent(), $"../..",
      get_node("../.."), GetParent().GetParent(). Breaks on reparenting.
                                                                    BLOCKING
  C4  Sibling reach through the parent: get_parent().get_node("Other"),
      GetParent().GetNode("Other"). The parent wires siblings; a child never
      reaches across.                                               BLOCKING
  C5  Hardcoded deep node path (3+ segments): get_node("A/B/C"), $A/B/C.
      Silent break on any rename.                                   BLOCKING
  C6  Hardcoded 2-segment node path: get_node("A/B"), $A/B. Prefer a
      scene-unique name (%Name) or an @export reference.             ADVISORY
  C7  Tree search: find_child(), find_children(), find_node() (Godot 3).
      BLOCKING inside a hot path, ADVISORY elsewhere.
  C8  Group query inside a hot path: get_tree().get_nodes_in_group(...) or
      GetTree().GetNodesInGroup(...) called per frame.               BLOCKING
  C9  Plain get_parent() / GetParent() used outside _ready-style setup.
      Often a hidden dependency on the parent's identity.            ADVISORY

Hot paths (heuristic, documented on purpose): _process, _physics_process,
_Process, _PhysicsProcess, _integrate_forces, _IntegrateForces, plus any
function whose name matches --extra-hot.

Suppression: append a reason on the same line, e.g.
    var n = get_node("/root/Debug")  # coupling-ok: debug-only overlay
An empty reason does not suppress.

Exit codes: 0 = clean (per --fail-on), 1 = findings at or above the fail level,
2 = usage/IO error.
"""

import argparse
import json
import os
import re
import sys

DEFAULT_AUTOLOADS = "EventBus,SaveService,PoolService,SceneRouter,GameSettings"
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
    "C1": ("absolute path to a non-autoload node", "BLOCKING"),
    "C2": ("absolute path to a declared autoload", "ADVISORY"),
    "C3": ("upward reach beyond the parent", "BLOCKING"),
    "C4": ("sibling reach through the parent", "BLOCKING"),
    "C5": ("hardcoded deep node path (3+ segments)", "BLOCKING"),
    "C6": ("hardcoded 2-segment node path", "ADVISORY"),
    "C7": ("tree search (find_child / find_children / find_node)", "ADVISORY"),
    "C8": ("group query inside a hot path", "BLOCKING"),
    "C9": ("plain get_parent() outside setup", "ADVISORY"),
}

FIX = {
    "C1": "Inject the dependency with @export, or use the declared autoload global name.",
    "C2": "Call the autoload by its global name (EventBus.foo) instead of a /root/ path.",
    "C3": "Have the parent pass the reference down (@export or a setter), or use a signal.",
    "C4": "Let the parent wire the two children, or make them talk through signals.",
    "C5": "Use a scene-unique name (%Name) or an @export reference resolved in _ready.",
    "C6": "Use a scene-unique name (%Name) or an @export reference resolved in _ready.",
    "C7": "Resolve the node once in _ready and cache it, or inject it with @export.",
    "C8": "Cache the group members on change (signal) instead of querying every frame.",
    "C9": "Depend on an injected reference instead of the parent's identity.",
}

# --- patterns ---------------------------------------------------------------

RE_ABS = re.compile(r"""(?:get_node|GetNode(?:<[^>]*>)?|get_node_or_null|GetNodeOrNull)\s*\(\s*["'](/root/[^"']*)["']""")
RE_ABS_DOLLAR = re.compile(r"""\$["'](/root/[^"']*)["']""")
RE_UP_CHAIN = re.compile(r"(?:get_parent\s*\(\s*\)\s*\.\s*get_parent|GetParent\s*\(\s*\)\s*\.\s*GetParent)")
RE_UP_PATH = re.compile(r"""(?:get_node|GetNode(?:<[^>]*>)?|get_node_or_null)\s*\(\s*["'][^"']*\.\./\.\.""")
RE_UP_DOLLAR = re.compile(r"""\$["']?\.\./\.\.""")
RE_SIBLING = re.compile(r"(?:get_parent\s*\(\s*\)\s*\.\s*get_node|GetParent\s*\(\s*\)\s*\.\s*GetNode)")
RE_PATH_CALL = re.compile(r"""(?:get_node|GetNode(?:<[^>]*>)?|get_node_or_null|GetNodeOrNull)\s*\(\s*["']([^"']+)["']""")
RE_PATH_DOLLAR = re.compile(r"""\$(?!["']?/root/)["']?([A-Za-z_%][\w%]*(?:/[\w%]+)+)""")
RE_FIND = re.compile(r"\b(?:find_child|find_children|find_node|FindChild|FindChildren)\s*\(")
RE_GROUP = re.compile(r"(?:get_tree\s*\(\s*\)\s*\.\s*get_nodes_in_group|GetTree\s*\(\s*\)\s*\.\s*GetNodesInGroup)")
RE_PARENT = re.compile(r"\b(?:get_parent|GetParent)\s*\(\s*\)")
RE_SUPPRESS = re.compile(r"(?:#|//)\s*coupling-ok\s*:\s*(\S.*)$")

RE_GD_FUNC = re.compile(r"^(\s*)func\s+([A-Za-z_]\w*)\s*\(")
RE_CS_METHOD = re.compile(r"^(\s*)(?:public|private|protected|internal|override|virtual|static|\s)+[\w<>,\[\]\?]+\s+([A-Za-z_]\w*)\s*\(")

SETUP_FUNCS = ("_ready", "_Ready", "_enter_tree", "_EnterTree", "_init", "setup", "Setup", "initialize", "Initialize")


def is_comment(stripped):
    return stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("*")


def segments(path):
    parts = [p for p in path.split("/") if p not in ("", ".")]
    return parts


def scan_text(text, rel_path, autoloads, extra_hot, hot_only_rules):
    """Return a list of finding dicts for one file."""
    findings = []
    lines = text.splitlines()
    scope_name = "<module>"
    scope_indent = -1
    is_cs = rel_path.endswith(".cs")

    for idx, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        stripped = line.strip()

        # --- scope tracking (for hot-path detection) ---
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

        def add(rule, detail, severity=None):
            sev = severity or RULES[rule][1]
            if rule in hot_only_rules and hot:
                sev = "BLOCKING"
            findings.append(
                {
                    "rule": rule,
                    "severity": "SUPPRESSED" if suppressed else sev,
                    "file": rel_path,
                    "line": idx,
                    "scope": scope_name,
                    "hot_path": hot,
                    "detail": detail,
                    "code": stripped[:160],
                    "fix": FIX[rule],
                    "suppression_reason": sup.group(1).strip() if sup else None,
                }
            )

        # --- C1 / C2: absolute paths ---
        for rex in (RE_ABS, RE_ABS_DOLLAR):
            for path in rex.findall(line):
                parts = segments(path)
                if parts and parts[0] == "root":
                    parts = parts[1:]
                target = parts[0] if parts else ""
                if target in autoloads and len(parts) == 1:
                    add("C2", "absolute path to autoload '%s'" % target)
                else:
                    add("C1", "absolute path '%s'" % path)

        # --- C3: upward reach ---
        if RE_UP_CHAIN.search(line) or RE_UP_PATH.search(line) or RE_UP_DOLLAR.search(line):
            add("C3", "reaches two or more levels up")

        # --- C4: sibling reach through parent ---
        if RE_SIBLING.search(line):
            add("C4", "fetches a sibling through get_parent()")

        # --- C5 / C6: hardcoded multi-segment paths ---
        seen_paths = set()
        for path in RE_PATH_CALL.findall(line):
            if path.startswith("/root/") or ".." in path:
                continue
            seen_paths.add(path)
        for path in RE_PATH_DOLLAR.findall(line):
            if ".." in path:
                continue
            seen_paths.add(path)
        for path in sorted(seen_paths):
            n = len(segments(path))
            if n >= 3:
                add("C5", "hardcoded path '%s' (%d segments)" % (path, n))
            elif n == 2:
                add("C6", "hardcoded path '%s' (2 segments)" % path)

        # --- C7: tree search ---
        if RE_FIND.search(line):
            add("C7", "tree search in scope '%s'" % scope_name)

        # --- C8: group query in hot path ---
        if RE_GROUP.search(line) and hot:
            add("C8", "group query inside hot path '%s'" % scope_name)

        # --- C9: plain get_parent() outside setup ---
        if RE_PARENT.search(line) and not RE_UP_CHAIN.search(line) and not RE_SIBLING.search(line):
            if scope_name not in SETUP_FUNCS:
                add("C9", "get_parent() in scope '%s'" % scope_name)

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


def build_report(findings, files_scanned, fail_on):
    blocking = [f for f in findings if f["severity"] == "BLOCKING"]
    advisory = [f for f in findings if f["severity"] == "ADVISORY"]
    suppressed = [f for f in findings if f["severity"] == "SUPPRESSED"]
    if fail_on == "never":
        verdict = "PASS"
    elif fail_on == "any":
        verdict = "FAIL" if (blocking or advisory) else "PASS"
    else:
        verdict = "FAIL" if blocking else "PASS"
    return {
        "tool": "coupling_scanner",
        "version": "1.0.0",
        "files_scanned": files_scanned,
        "counts": {
            "blocking": len(blocking),
            "advisory": len(advisory),
            "suppressed": len(suppressed),
            "total": len(findings),
        },
        "verdict": verdict,
        "fail_on": fail_on,
        "findings": findings,
    }


def print_report(report):
    print("=" * 72)
    print("COUPLING SCANNER - Godot 4 (GDScript + C#)")
    print("=" * 72)
    print("Files scanned : %d" % report["files_scanned"])
    c = report["counts"]
    print("Findings      : %d BLOCKING / %d ADVISORY / %d suppressed" % (c["blocking"], c["advisory"], c["suppressed"]))
    print("Fail level    : %s" % report["fail_on"])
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
            print("      code: %s" % f["code"])
            if sev == "SUPPRESSED":
                print("      suppressed: %s" % f["suppression_reason"])
            else:
                print("      fix : %s" % f["fix"])
        print("")
    if c["total"] == 0:
        print("No coupling findings. Nodes are wired by injection or signals.")
        print("")
    print("=" * 72)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 72)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Scan Godot 4 sources (.gd/.cs) for node-coupling defects (rules C1-C9).",
        epilog="Example: coupling_scanner.py scripts/ scenes/ --autoloads EventBus,SaveService --json",
    )
    parser.add_argument("paths", nargs="+", help="Files or directories to scan.")
    parser.add_argument(
        "--autoloads",
        default=DEFAULT_AUTOLOADS,
        help="Comma-separated declared autoload global names (default: %s)." % DEFAULT_AUTOLOADS,
    )
    parser.add_argument(
        "--ext",
        default=DEFAULT_EXTS,
        help="Comma-separated file extensions to scan (default: %s)." % DEFAULT_EXTS,
    )
    parser.add_argument(
        "--extra-hot",
        default="",
        help="Comma-separated extra function names treated as hot paths.",
    )
    parser.add_argument(
        "--fail-on",
        choices=("blocking", "any", "never"),
        default="blocking",
        help="Exit 1 when findings reach this level (default: blocking).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    autoloads = set(a.strip() for a in args.autoloads.split(",") if a.strip())
    exts = set(e.strip() if e.strip().startswith(".") else "." + e.strip() for e in args.ext.split(",") if e.strip())
    extra_hot = set(h.strip() for h in args.extra_hot.split(",") if h.strip())
    hot_only_rules = {"C7"}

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
        rel = path.replace("\\", "/")
        findings.extend(scan_text(text, rel, autoloads, extra_hot, hot_only_rules))

    order = {"BLOCKING": 0, "ADVISORY": 1, "SUPPRESSED": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["file"], f["line"], f["rule"]))
    report = build_report(findings, len(files), args.fail_on)

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print_report(report)
    return 1 if report["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
