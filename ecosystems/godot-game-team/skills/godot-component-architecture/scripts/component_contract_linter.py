#!/usr/bin/env python3
"""Component contract linter for Godot 4 projects (GDScript + C#).

Checks that component nodes (HealthComponent, HitboxComponent, ...) honor the
composition contract: a component provides ONE capability, talks outward through
signals, never reaches siblings, never types its parent concretely, and never
mutates the actor behind its back. Deterministic, standard-library only, no
network and no LLM calls. ASCII-only output.

A file is treated as a component when its name ends with `_component.gd` /
`Component.cs`, or it declares a class_name / class ending in `Component`.
Use --all to check every scanned file as if it were a component.

Rules (id -> what it flags -> severity):

  K1  Sibling reach: get_parent().get_node(...), owner.get_node(...),
      get_parent().find_child(...). The parent wires siblings; a component never
      reaches across.                                                  BLOCKING
  K2  Concrete parent typing: `get_parent() as Player`, `owner as Player`,
      `get_parent() is Player`. Binds the component to one actor type and kills
      reuse.                                                           BLOCKING
  K3  Direct mutation of the parent/owner: `get_parent().speed = ...`,
      `owner.health = ...`. The component reports; the actor decides.   BLOCKING
  K4  No signal declared. A component with no outward signal can only be used by
      someone poking at its internals.                                 ADVISORY
  K5  Required @export / [Export] reference with no configuration warning
      (_get_configuration_warnings). A missing reference then fails at runtime
      instead of in the editor.                                        ADVISORY
  K6  Naming: component file without a class_name, or a class_name that does not
      end in Component.                                                ADVISORY
  K7  Size: more than --max-lines lines (default 150). One capability per
      component; size is the usual first sign of two.                  ADVISORY
  K8  Global tree access from a component: get_tree()... / GetTree()...
      Capability containers do not query the world.                    ADVISORY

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
    "K1": ("sibling reach through parent/owner", "BLOCKING"),
    "K2": ("concrete parent typing", "BLOCKING"),
    "K3": ("direct mutation of parent/owner", "BLOCKING"),
    "K4": ("no outward signal declared", "ADVISORY"),
    "K5": ("required export without a configuration warning", "ADVISORY"),
    "K6": ("naming / class_name", "ADVISORY"),
    "K7": ("component too large", "ADVISORY"),
    "K8": ("global tree access from a component", "ADVISORY"),
}

FIX = {
    "K1": "Let the actor wire the two components (a.target = b), or exchange signals.",
    "K2": "Depend on a signal or an injected interface-shaped reference, not on the actor's type.",
    "K3": "Emit a signal and let the actor apply the change it owns.",
    "K4": "Declare the outward signal(s) this capability reports (e.g. died, damaged, depleted).",
    "K5": "Implement _get_configuration_warnings() so a missing reference is an editor warning.",
    "K6": "Add `class_name <Thing>Component` so the capability is typed and reusable.",
    "K7": "Split: one capability per component. Size is the first symptom of two.",
    "K8": "Receive what you need through @export or a signal instead of querying the tree.",
}

RE_SIBLING = re.compile(
    r"(?:get_parent\s*\(\s*\)|owner)\s*\.\s*(?:get_node|find_child|find_children|GetNode|FindChild)"
    r"|(?:GetParent\s*\(\s*\)|Owner)\s*\.\s*(?:GetNode|FindChild|FindChildren)"
)
RE_PARENT_TYPING = re.compile(
    r"(?:get_parent\s*\(\s*\)|owner|GetParent\s*\(\s*\)|Owner)\s*(?:as|is)\s+([A-Z]\w+)"
    r"|(?:GetParent|GetOwner)\s*<\s*([A-Z]\w+)\s*>"
)
RE_PARENT_MUTATE = re.compile(
    r"(?:get_parent\s*\(\s*\)|owner|GetParent\s*\(\s*\)|Owner)\s*\.\s*([A-Za-z_]\w*)\s*(?:=[^=]|\+=|-=|\*=|/=)"
)
RE_SIGNAL_GD = re.compile(r"^\s*signal\s+([a-z_]\w*)")
RE_SIGNAL_CS = re.compile(r"\[Signal\]")
RE_EXPORT_GD = re.compile(r"^\s*@export(?:_\w+)?(?:\([^)]*\))?\s+var\s+(\w+)\s*:\s*([\w\.]+)")
RE_EXPORT_CS = re.compile(r"\[Export\]")
RE_CONFIG_WARN = re.compile(r"_get_configuration_warnings|_GetConfigurationWarnings")
RE_CLASS_NAME_GD = re.compile(r"^\s*class_name\s+(\w+)")
RE_CLASS_NAME_CS = re.compile(r"^\s*(?:public|internal)\s+(?:sealed\s+|abstract\s+)?partial\s+class\s+(\w+)")
RE_TREE = re.compile(r"\b(?:get_tree|GetTree)\s*\(\s*\)")
RE_SUPPRESS = re.compile(r"(?:#|//)\s*component-ok\s*:\s*(\S.*)$")

# Node types that are legitimately referenced by a component and are not "the parent's type".
NODE_TYPES_OK = {
    "Node",
    "Node2D",
    "Area2D",
    "Sprite2D",
    "AnimatedSprite2D",
    "CollisionShape2D",
    "Timer",
    "AudioStreamPlayer2D",
    "CharacterBody2D",
    "RigidBody2D",
    "StaticBody2D",
    "Resource",
}


def is_comment(stripped):
    return stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("*")


def looks_like_component(path, text):
    base = os.path.basename(path)
    # A test FOR a component is not a component: test_health_component.gd would
    # otherwise be linted against the component contract it verifies.
    if base.startswith("test_") or base.endswith("Tests.cs") or base.endswith("_test.gd"):
        return False
    if base.endswith("_component.gd") or base.endswith("Component.cs"):
        return True
    m = RE_CLASS_NAME_GD.search(text)
    if m and m.group(1).endswith("Component"):
        return True
    m = RE_CLASS_NAME_CS.search(text)
    if m and m.group(1).endswith("Component"):
        return True
    return False


def scan_component(path, text, max_lines):
    findings = []
    rel = path.replace("\\", "/")
    lines = text.splitlines()
    has_signal = False
    exports = []
    class_name = None

    def add(rule, line_no, detail, suppressed=False, reason=None):
        findings.append(
            {
                "rule": rule,
                "severity": "SUPPRESSED" if suppressed else RULES[rule][1],
                "file": rel,
                "line": line_no,
                "detail": detail,
                "fix": FIX[rule],
                "suppression_reason": reason,
            }
        )

    for idx, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        stripped = line.strip()
        if not stripped:
            continue

        m = RE_CLASS_NAME_GD.match(line) or RE_CLASS_NAME_CS.match(line)
        if m and class_name is None:
            class_name = m.group(1)

        if is_comment(stripped):
            continue

        if RE_SIGNAL_GD.match(line) or RE_SIGNAL_CS.search(line):
            has_signal = True
        me = RE_EXPORT_GD.match(line)
        if me:
            exports.append((idx, me.group(1), me.group(2)))
        elif RE_EXPORT_CS.search(line):
            exports.append((idx, "<csharp-export>", ""))

        sup = RE_SUPPRESS.search(line)
        suppressed = bool(sup)
        reason = sup.group(1).strip() if sup else None

        if RE_SIBLING.search(line):
            add("K1", idx, "reaches a sibling through parent/owner: %s" % stripped[:120], suppressed, reason)

        mt = RE_PARENT_TYPING.search(line)
        if mt:
            type_name = mt.group(1) or mt.group(2)
            if type_name and type_name not in NODE_TYPES_OK:
                add("K2", idx, "types the parent as '%s'" % type_name, suppressed, reason)

        mm = RE_PARENT_MUTATE.search(line)
        if mm:
            add("K3", idx, "assigns parent/owner property '%s'" % mm.group(1), suppressed, reason)

        if RE_TREE.search(line):
            add("K8", idx, "uses get_tree() inside a component", suppressed, reason)

    if not has_signal:
        add("K4", 1, "no signal declared in this component")

    if exports and not RE_CONFIG_WARN.search(text):
        add(
            "K5",
            exports[0][0],
            "%d exported reference(s) but no _get_configuration_warnings()" % len(exports),
        )

    if class_name is None:
        add("K6", 1, "no class_name declared")
    elif not class_name.endswith("Component"):
        add("K6", 1, "class_name '%s' does not end in 'Component'" % class_name)

    if len(lines) > max_lines:
        add("K7", len(lines), "%d lines exceeds --max-lines %d" % (len(lines), max_lines))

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
    print("COMPONENT CONTRACT LINTER - Godot 4")
    print("=" * 72)
    print("Files scanned    : %d" % report["files_scanned"])
    print("Components found : %d" % report["components_found"])
    c = report["counts"]
    print("Findings         : %d BLOCKING / %d ADVISORY / %d suppressed" % (c["blocking"], c["advisory"], c["suppressed"]))
    print("")
    for sev in ("BLOCKING", "ADVISORY", "SUPPRESSED"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 72)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 72)
        for f in group:
            print("[%s] %s:%d" % (f["rule"], f["file"], f["line"]))
            print("      %s" % f["detail"])
            if sev == "SUPPRESSED":
                print("      suppressed: %s" % f["suppression_reason"])
            else:
                print("      fix : %s" % f["fix"])
        print("")
    if report["components_found"] == 0:
        print("No component files matched. Use --all to lint every scanned file.")
        print("")
    elif c["total"] == 0:
        print("All components honor the contract: signals out, no sibling reach, no parent typing.")
        print("")
    print("=" * 72)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 72)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Lint Godot 4 component nodes against the composition contract (rules K1-K8).",
        epilog="Example: component_contract_linter.py scripts/gd/components --max-lines 150 --json",
    )
    parser.add_argument("paths", nargs="+", help="Files or directories to scan.")
    parser.add_argument("--all", action="store_true", help="Treat every scanned file as a component.")
    parser.add_argument("--max-lines", type=int, default=150, help="Size warning threshold (default: 150).")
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
        files = collect_files(args.paths, exts)
    except IOError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    findings = []
    components = 0
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except IOError as exc:
            sys.stderr.write("error: cannot read %s (%s)\n" % (path, exc))
            return 2
        if not (args.all or looks_like_component(path, text)):
            continue
        components += 1
        findings.extend(scan_component(path, text, args.max_lines))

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
        "tool": "component_contract_linter",
        "version": "1.0.0",
        "files_scanned": len(files),
        "components_found": components,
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
