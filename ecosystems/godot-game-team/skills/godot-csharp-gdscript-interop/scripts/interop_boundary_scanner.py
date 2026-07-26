#!/usr/bin/env python3
"""C# / GDScript interop boundary scanner for Godot 4 projects.

Finds places where the two languages meet in a way that costs performance or
type safety: string-based dynamic calls, per-frame marshalling, container
conversions in hot paths, sync-over-async, async void, and cross-language
inheritance (which the engine does not support). Deterministic, standard-library
only, no network and no LLM calls. ASCII-only output.

Rules (id -> what it flags -> severity):

  I1  String-based dynamic call on an object: obj.Call("method"),
      obj.call("method"), obj.callv(...). No compile-time checking, slowest
      bridge.                        ADVISORY, BLOCKING inside a hot path
  I2  String-literal signal emission: EmitSignal("died") / emit_signal("died").
      Use SignalName.Died (C#) or died.emit() (GDScript).            ADVISORY
  I3  Container conversion across the boundary: new Godot.Collections.Array(...),
      ToGodotArray(), ToArray() on an engine collection, new Array(list).
      Allocates and converts every element.
                                     ADVISORY, BLOCKING inside a hot path
  I4  new StringName(...) / new NodePath(...) inside a hot path. Cache them in a
      static readonly field instead.                                 BLOCKING
  I5  Variant conversion inside a hot path: .As<T>(), .AsInt32(), (Variant)
      casts. Marshalling per frame.                                  ADVISORY
  I6  async void method (C#). Exceptions are unobservable and the method cannot
      be awaited.                                                    BLOCKING
  I7  Sync-over-async: .Result, .Wait(), .GetAwaiter().GetResult(). Blocks the
      main thread and can deadlock.                                  BLOCKING
  I8  Cross-language inheritance: GDScript extending a .cs script (or a C# class
      by name). The engine does not support it.                      BLOCKING
  I9  [Signal] declared but never emitted in the same file: a dead contract other
      languages may still connect to.                                ADVISORY

Hot paths: _process, _physics_process, _Process, _PhysicsProcess,
_integrate_forces, _IntegrateForces, plus --extra-hot names.

Suppression: append a reason on the same line, e.g.
    bus.Call("emit_signal", "entity_died", id)  // interop-ok: single bridge file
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
    "I1": ("string-based dynamic call", "ADVISORY"),
    "I2": ("string-literal signal emission", "ADVISORY"),
    "I3": ("container conversion across the boundary", "ADVISORY"),
    "I4": ("StringName / NodePath allocation in a hot path", "BLOCKING"),
    "I5": ("Variant conversion in a hot path", "ADVISORY"),
    "I6": ("async void", "BLOCKING"),
    "I7": ("sync-over-async", "BLOCKING"),
    "I8": ("cross-language inheritance", "BLOCKING"),
    "I9": ("[Signal] declared but never emitted", "ADVISORY"),
}

FIX = {
    "I1": "Bridge with a signal, or hold a typed reference. Keep string calls to one bridge file.",
    "I2": "C#: EmitSignal(SignalName.X). GDScript: x.emit(). Typed emission is checked at build time.",
    "I3": "Convert once at setup, or keep engine-native collections on both sides of the boundary.",
    "I4": "Cache the StringName/NodePath in a static readonly field created once.",
    "I5": "Move the conversion out of the hot path; pass primitives across the boundary.",
    "I6": "Return Task instead of void, or wrap the body in try/catch and log.",
    "I7": "await the task, or move the work off the main thread and marshal back with CallDeferred.",
    "I8": "Composition + signals. Cross-language script inheritance is not supported by the engine.",
    "I9": "Emit it, or delete it. A declared-but-unused signal is a contract nobody honors.",
}

RE_CALL = re.compile(r"""\.\s*(?:Call|call|callv|CallDeferredThreadGroup)\s*\(\s*["'&]""")
RE_EMIT_STR = re.compile(r"""\b(?:EmitSignal|emit_signal)\s*\(\s*["']""")
RE_CONVERT = re.compile(
    r"new\s+Godot\.Collections\.(?:Array|Dictionary)\s*[<(]"
    r"|new\s+Array\s*\(\s*\w"
    r"|\bToGodotArray\s*\(|\bToGodotDictionary\s*\("
    r"|\bToArray\s*\(\s*\)|\bToList\s*\(\s*\)"
)
RE_NEW_STRINGNAME = re.compile(r"new\s+(?:StringName|NodePath)\s*\(")
RE_VARIANT = re.compile(r"\.\s*As<[^>]+>\s*\(|\.\s*As(?:Int32|Int64|Single|Double|Bool|String|GodotObject)\s*\(|\(\s*Variant\s*\)")
RE_ASYNC_VOID = re.compile(r"\basync\s+void\b")
RE_SYNC_OVER_ASYNC = re.compile(r"\.\s*Result\b|\.\s*Wait\s*\(\s*\)|GetAwaiter\s*\(\s*\)\s*\.\s*GetResult\s*\(")
RE_EXTENDS_CS = re.compile(r"""^\s*extends\s+["'][^"']*\.cs["']""")
RE_SIGNAL_DECL_CS = re.compile(r"\[Signal\]\s*(?:public\s+)?delegate\s+\w+\s+(\w+?)EventHandler")
RE_EMIT_TYPED_CS = re.compile(r"EmitSignal\s*\(\s*SignalName\s*\.\s*(\w+)")
RE_SUPPRESS = re.compile(r"(?:#|//)\s*interop-ok\s*:\s*(\S.*)$")

RE_GD_FUNC = re.compile(r"^(\s*)func\s+([A-Za-z_]\w*)\s*\(")
RE_CS_METHOD = re.compile(r"^(\s*)(?:public|private|protected|internal|override|virtual|static|async|\s)+[\w<>,\[\]\?]+\s+([A-Za-z_]\w*)\s*\(")


def is_comment(stripped):
    return stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("*")


def scan_text(text, rel, extra_hot):
    findings = []
    lines = text.splitlines()
    is_cs = rel.endswith(".cs")
    scope_name = "<module>"
    scope_indent = -1

    declared_signals = {}
    emitted_signals = set()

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

        def add(rule, detail, escalate_in_hot=False):
            sev = RULES[rule][1]
            if escalate_in_hot and hot:
                sev = "BLOCKING"
            findings.append(
                {
                    "rule": rule,
                    "severity": "SUPPRESSED" if suppressed else sev,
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

        for sm in RE_SIGNAL_DECL_CS.finditer(line):
            declared_signals[sm.group(1)] = idx
        for em in RE_EMIT_TYPED_CS.finditer(line):
            emitted_signals.add(em.group(1))

        if RE_CALL.search(line):
            add("I1", "dynamic call by string name in scope '%s'" % scope_name, escalate_in_hot=True)
        if RE_EMIT_STR.search(line):
            add("I2", "signal emitted by string literal")
            emitted_signals.add("<string-emit>")
        if RE_CONVERT.search(line):
            add("I3", "collection conversion in scope '%s'" % scope_name, escalate_in_hot=True)
        if hot and RE_NEW_STRINGNAME.search(line):
            add("I4", "allocates a StringName/NodePath every frame")
        if hot and RE_VARIANT.search(line):
            add("I5", "Variant conversion in hot path '%s'" % scope_name)
        if is_cs and RE_ASYNC_VOID.search(line):
            add("I6", "async void method")
        if RE_SYNC_OVER_ASYNC.search(line):
            add("I7", "blocking wait on a task")
        if not is_cs and RE_EXTENDS_CS.match(line):
            add("I8", "GDScript extends a C# script")

    if is_cs and "<string-emit>" not in emitted_signals:
        for name, line_no in sorted(declared_signals.items()):
            if name not in emitted_signals:
                findings.append(
                    {
                        "rule": "I9",
                        "severity": "ADVISORY",
                        "file": rel,
                        "line": line_no,
                        "scope": "<class>",
                        "hot_path": False,
                        "detail": "signal '%s' declared but never emitted in this file" % name,
                        "code": "[Signal] delegate void %sEventHandler(...)" % name,
                        "fix": FIX["I9"],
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
    print("INTEROP BOUNDARY SCANNER - C# / GDScript")
    print("=" * 72)
    print("Files scanned : %d (%d C#, %d GDScript)" % (report["files_scanned"], report["cs_files"], report["gd_files"]))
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
            print("      code: %s" % f["code"])
            if sev == "SUPPRESSED":
                print("      suppressed: %s" % f["suppression_reason"])
            else:
                print("      fix : %s" % f["fix"])
        print("")
    if c["total"] == 0:
        print("No interop findings. The boundary is typed and stays out of hot paths.")
        print("")
    print("=" * 72)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 72)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Scan a Godot 4 project for C#/GDScript interop defects (rules I1-I9).",
        epilog="Example: interop_boundary_scanner.py scripts/ --fail-on blocking --json",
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
    cs_files = 0
    gd_files = 0
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except IOError as exc:
            sys.stderr.write("error: cannot read %s (%s)\n" % (path, exc))
            return 2
        rel = path.replace("\\", "/")
        if rel.endswith(".cs"):
            cs_files += 1
        elif rel.endswith(".gd"):
            gd_files += 1
        findings.extend(scan_text(text, rel, extra_hot))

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
        "tool": "interop_boundary_scanner",
        "version": "1.0.0",
        "files_scanned": len(files),
        "cs_files": cs_files,
        "gd_files": gd_files,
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
