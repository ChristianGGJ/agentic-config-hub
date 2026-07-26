#!/usr/bin/env python3
"""@tool script and EditorPlugin safety linter for Godot 4.

Editor code runs against the developer's unsaved work. A bug here does not crash a
game session - it deletes authored content, leaves an unundoable change, or freezes
the editor. This linter checks the guards that make editor code safe.
Deterministic, standard-library only, no network and no LLM calls. ASCII-only
output.

Scope: files containing `@tool` (GDScript) or `[Tool]` (C#), files extending
EditorPlugin / EditorInspectorPlugin, and `plugin.cfg` files. Use --all to check
every scanned file.

Rules (id -> what it flags -> severity):

  O1  A @tool script that mutates state with no Engine.is_editor_hint() guard
      anywhere: gameplay logic then runs while authoring.             BLOCKING
  O2  Disk write at editor time (FileAccess WRITE / DirAccess mutation)
      inside a @tool script.                                          BLOCKING
  O3  An EditorPlugin that mutates nodes or properties without
      EditorUndoRedoManager (get_undo_redo + create_action).           BLOCKING
  O4  queue_free() / free() inside a @tool script: deletes authored
      content from the edited scene.                                   BLOCKING
  O5  Registration in _enter_tree() with no matching remove_* call
      (add_custom_type, add_control_to_dock, add_inspector_plugin,
      add_autoload_singleton, add_tool_menu_item).                     BLOCKING
  O6  _process / _physics_process in a @tool script: the editor pays for
      it on every editor frame.                                        ADVISORY
  O7  while loop in a @tool script: an unbounded loop freezes the editor
      with no watchdog.                                                ADVISORY
  O8  plugin.cfg missing a required key (name, description, author,
      version, script).                                                BLOCKING
  O9  A @tool script with required @export references and no
      _get_configuration_warnings().                                   ADVISORY
  O10 EditorInterface / get_editor_interface() used in a script that is
      not @tool: the API does not exist in an exported game.           BLOCKING

Suppression: append a reason on the same line, e.g.
    queue_free()  # tool-ok: only removes preview nodes this script created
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
PLUGIN_CFG_KEYS = ("name", "description", "author", "version", "script")

RULES = {
    "O1": ("@tool script without an editor guard", "BLOCKING"),
    "O2": ("disk write at editor time", "BLOCKING"),
    "O3": ("editor mutation without UndoRedo", "BLOCKING"),
    "O4": ("free() in a @tool script", "BLOCKING"),
    "O5": ("registration without removal", "BLOCKING"),
    "O6": ("_process in a @tool script", "ADVISORY"),
    "O7": ("while loop in a @tool script", "ADVISORY"),
    "O8": ("plugin.cfg missing a required key", "BLOCKING"),
    "O9": ("no configuration warnings", "ADVISORY"),
    "O10": ("EditorInterface outside a @tool script", "BLOCKING"),
}

FIX = {
    "O1": "Wrap runtime-only behavior: if Engine.is_editor_hint(): return (or its inverse).",
    "O2": "Do not write files at edit time. If the tool must export data, do it on an explicit button press, gated.",
    "O3": "Mutate through get_undo_redo(): create_action -> add_do_* / add_undo_* -> commit_action.",
    "O4": "Never free edited-scene nodes at edit time; if the node is yours, guard it and say so.",
    "O5": "Every add_* in _enter_tree() gets its remove_* in _exit_tree(), or the editor session leaks.",
    "O6": "Avoid per-frame work in the editor; react to property changes instead.",
    "O7": "Bound the loop with a constant, and assert the bound - a freeze has no watchdog.",
    "O8": "Add the key. Godot will not load a plugin whose plugin.cfg is incomplete.",
    "O9": "Implement _get_configuration_warnings() so a missing reference is an editor warning.",
    "O10": "Guard it behind @tool, or move it out of shipped code entirely.",
}

RE_TOOL = re.compile(r"^\s*@tool\b|^\s*\[Tool\]")
RE_EDITOR_HINT = re.compile(r"is_editor_hint\s*\(|IsEditorHint\s*\(")
RE_PLUGIN = re.compile(r"extends\s+EditorPlugin|:\s*EditorPlugin\b|extends\s+EditorInspectorPlugin|:\s*EditorInspectorPlugin\b")
RE_DISK_WRITE = re.compile(
    r"FileAccess\s*\.\s*open\w*\s*\([^)]*(?:WRITE|Write)"
    r"|DirAccess\s*\.\s*(?:make_dir\w*|remove\w*|rename\w*|copy\w*|MakeDir\w*|Remove\w*|Rename\w*|Copy\w*)\s*\("
    r"|ResourceSaver\s*\.\s*[Ss]ave\s*\("
)
RE_FREE = re.compile(r"\bqueue_free\s*\(|\bQueueFree\s*\(|\.\s*free\s*\(\s*\)")
RE_MUTATION = re.compile(
    r"\badd_child\s*\(|\bAddChild\s*\(|\bremove_child\s*\(|\bRemoveChild\s*\("
    r"|\bset\s*\(\s*[\"']|\bset_\w+\s*\(|\.\s*position\s*=|\.\s*global_position\s*=|\.\s*rotation\s*="
)
RE_UNDO = re.compile(r"get_undo_redo\s*\(|GetUndoRedo\s*\(|create_action\s*\(|CreateAction\s*\(|EditorUndoRedoManager")
RE_REGISTER = re.compile(r"\b(add_(?:custom_type|control_to_dock|control_to_container|inspector_plugin|autoload_singleton|tool_menu_item|control_to_bottom_panel))\s*\(")
RE_UNREGISTER = re.compile(r"\b(remove_(?:custom_type|control_from_docks|control_from_container|inspector_plugin|autoload_singleton|tool_menu_item|control_from_bottom_panel))\s*\(")
RE_PROCESS = re.compile(r"^\s*func\s+_(?:physics_)?process\s*\(|_Process\s*\(|_PhysicsProcess\s*\(")
RE_WHILE = re.compile(r"^\s*while\b")
RE_EXPORT = re.compile(r"^\s*@export|\[Export\]")
RE_CONFIG_WARN = re.compile(r"_get_configuration_warnings|_GetConfigurationWarnings")
RE_EDITOR_INTERFACE = re.compile(r"\bEditorInterface\b|get_editor_interface\s*\(")
RE_SUPPRESS = re.compile(r"(?:#|//)\s*tool-ok\s*:\s*(\S.*)$")

REGISTER_PAIRS = {
    "add_custom_type": "remove_custom_type",
    "add_control_to_dock": "remove_control_from_docks",
    "add_control_to_container": "remove_control_from_container",
    "add_inspector_plugin": "remove_inspector_plugin",
    "add_autoload_singleton": "remove_autoload_singleton",
    "add_tool_menu_item": "remove_tool_menu_item",
    "add_control_to_bottom_panel": "remove_control_from_bottom_panel",
}


def is_comment(stripped):
    return stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("*")


def audit_plugin_cfg(path):
    findings = []
    rel = path.replace("\\", "/")
    present = set()
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = re.match(r"^\s*(\w+)\s*=", line)
                if m:
                    present.add(m.group(1))
    except IOError as exc:
        return [
            {
                "rule": "O8",
                "severity": "BLOCKING",
                "file": rel,
                "line": 1,
                "detail": "cannot read plugin.cfg (%s)" % exc,
                "code": "",
                "fix": FIX["O8"],
                "suppression_reason": None,
            }
        ]
    for key in PLUGIN_CFG_KEYS:
        if key not in present:
            findings.append(
                {
                    "rule": "O8",
                    "severity": "BLOCKING",
                    "file": rel,
                    "line": 1,
                    "detail": "missing required key '%s'" % key,
                    "code": "",
                    "fix": FIX["O8"],
                    "suppression_reason": None,
                }
            )
    return findings


def audit_script(path, text):
    findings = []
    rel = path.replace("\\", "/")
    lines = text.splitlines()
    is_tool = bool(RE_TOOL.search(text))
    is_plugin = bool(RE_PLUGIN.search(text))
    has_guard = bool(RE_EDITOR_HINT.search(text))
    has_undo = bool(RE_UNDO.search(text))
    has_exports = bool(RE_EXPORT.search(text))
    has_config_warn = bool(RE_CONFIG_WARN.search(text))
    mutation_line = None
    registered = {}
    unregistered = set()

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

    for idx, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        stripped = line.strip()
        if not stripped or is_comment(stripped):
            continue
        sup = RE_SUPPRESS.search(line)
        suppressed = bool(sup)
        reason = sup.group(1).strip() if sup else None

        for m in RE_REGISTER.finditer(line):
            registered.setdefault(m.group(1), idx)
        for m in RE_UNREGISTER.finditer(line):
            unregistered.add(m.group(1))

        if RE_MUTATION.search(line) and mutation_line is None:
            mutation_line = idx

        if is_tool:
            if RE_DISK_WRITE.search(line):
                add("O2", idx, "disk write inside a @tool script", suppressed, reason, stripped)
            if RE_FREE.search(line):
                add("O4", idx, "frees a node inside a @tool script", suppressed, reason, stripped)
            if RE_PROCESS.search(line):
                add("O6", idx, "per-frame callback in a @tool script", suppressed, reason, stripped)
            if RE_WHILE.match(line):
                add("O7", idx, "while loop in a @tool script", suppressed, reason, stripped)
        elif RE_EDITOR_INTERFACE.search(line):
            add("O10", idx, "EditorInterface used outside a @tool script", suppressed, reason, stripped)

    if is_tool and mutation_line and not has_guard:
        add("O1", mutation_line, "mutates state with no Engine.is_editor_hint() guard in the file")
    if is_plugin and mutation_line and not has_undo:
        add("O3", mutation_line, "EditorPlugin mutates without EditorUndoRedoManager")
    for name, line_no in sorted(registered.items()):
        expected = REGISTER_PAIRS.get(name)
        if expected and expected not in unregistered:
            add("O5", line_no, "%s() has no matching %s()" % (name, expected))
    if is_tool and has_exports and not has_config_warn:
        add("O9", 1, "exported references but no _get_configuration_warnings()")

    return findings, {"tool": is_tool, "plugin": is_plugin, "guarded": has_guard, "undo": has_undo}


def collect_files(paths, exts):
    scripts = []
    cfgs = []
    for p in paths:
        if os.path.isfile(p):
            if os.path.basename(p) == "plugin.cfg":
                cfgs.append(p)
            elif os.path.splitext(p)[1] in exts:
                scripts.append(p)
        elif os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in (".godot", ".git", "bin", "obj", "build", "export")]
                for f in sorted(files):
                    full = os.path.join(root, f)
                    if f == "plugin.cfg":
                        cfgs.append(full)
                    elif os.path.splitext(f)[1] in exts:
                        scripts.append(full)
        else:
            raise IOError("path not found: %s" % p)
    return scripts, cfgs


def print_report(report):
    print("=" * 76)
    print("TOOL SCRIPT SAFETY LINTER - Godot 4 editor code")
    print("=" * 76)
    print("Scripts scanned : %d (%d @tool, %d plugins)" % (report["scripts_scanned"], report["tool_scripts"], report["plugins"]))
    print("plugin.cfg      : %d" % report["plugin_cfgs"])
    c = report["counts"]
    print("Findings        : %d BLOCKING / %d ADVISORY / %d suppressed" % (c["blocking"], c["advisory"], c["suppressed"]))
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
    if c["total"] == 0:
        print("Editor code is guarded: undoable mutations, no edit-time writes, clean teardown.")
        print("")
    print("=" * 76)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 76)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Lint Godot 4 @tool scripts, EditorPlugins and plugin.cfg for editor-time safety (rules O1-O10).",
        epilog="Example: tool_script_safety_linter.py addons/ tools/ --json",
    )
    parser.add_argument("paths", nargs="+", help="Files or directories to scan.")
    parser.add_argument("--all", action="store_true", help="Check every scanned script, not only @tool/plugin files.")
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
        scripts, cfgs = collect_files(args.paths, exts)
    except IOError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    findings = []
    tool_scripts = 0
    plugins = 0
    checked = 0
    for path in scripts:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except IOError as exc:
            sys.stderr.write("error: cannot read %s (%s)\n" % (path, exc))
            return 2
        relevant = bool(RE_TOOL.search(text)) or bool(RE_PLUGIN.search(text)) or bool(RE_EDITOR_INTERFACE.search(text))
        if not (args.all or relevant):
            continue
        checked += 1
        file_findings, info = audit_script(path, text)
        if info["tool"]:
            tool_scripts += 1
        if info["plugin"]:
            plugins += 1
        findings.extend(file_findings)

    for cfg in cfgs:
        findings.extend(audit_plugin_cfg(cfg))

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
        "tool": "tool_script_safety_linter",
        "version": "1.0.0",
        "scripts_scanned": checked,
        "tool_scripts": tool_scripts,
        "plugins": plugins,
        "plugin_cfgs": len(cfgs),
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
