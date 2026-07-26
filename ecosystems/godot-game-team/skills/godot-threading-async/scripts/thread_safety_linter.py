#!/usr/bin/env python3
"""Thread-safety linter for Godot 4 projects (GDScript + C#).

Godot's SceneTree, Nodes, and most Resources are NOT thread-safe: only the main
thread may touch them. This linter finds the code that breaks that rule by first
identifying thread entry points (WorkerThreadPool tasks, Thread.start, Task.Run)
and then checking what runs inside them. Deterministic, standard-library only, no
network and no LLM calls. ASCII-only output.

Thread entry points detected
----------------------------
  GDScript : WorkerThreadPool.add_task(Callable(self, "name")),
             WorkerThreadPool.add_task(name), add_group_task(...),
             Thread.start(Callable(self, "name")), inline add_task(func(): ...)
  C#       : Task.Run(...) (including inline lambdas), new Thread(Method),
             WorkerThreadPool.AddTask(Callable.From(Method))

Rules (id -> what it flags -> severity):

  T1  Node / SceneTree API inside a thread body: add_child, remove_child,
      queue_free, get_node, get_tree, set_process, instantiate, position/visible
      assignment, etc. Hop back with call_deferred.                  BLOCKING
  T2  await inside a thread body. Awaiting a scene-tree signal off the main
      thread is undefined behavior.                                  BLOCKING
  T3  Signal emission inside a thread body. Listeners run on the calling thread
      and will touch the tree from there.                            BLOCKING
  T4  A thread body writes shared state (a member field) while the file declares
      no synchronization primitive (Mutex / Semaphore / lock /
      Interlocked).                                                  ADVISORY
  T5  Fire-and-forget task: a task is started, the returned id is never kept, and
      the call is not awaited - so nothing can wait for it or cancel it at
      teardown.                                                      ADVISORY
  T6  ResourceLoader.load() inside a thread body. Prefer
      load_threaded_request/get from the main thread.                 ADVISORY
  T7  Thread.start() without a matching wait_to_finish() in the file: the thread
      outlives the object that owns it.                              BLOCKING
  T8  Randomness inside a thread body (randf, randi, RandomNumberGenerator):
      non-deterministic and not thread-safe when shared.              ADVISORY

Suppression: append a reason on the same line, e.g.
    get_tree()  # thread-ok: read once before the task starts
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
    "T1": ("Node/SceneTree API inside a thread body", "BLOCKING"),
    "T2": ("await inside a thread body", "BLOCKING"),
    "T3": ("signal emission inside a thread body", "BLOCKING"),
    "T4": ("threads without a synchronization primitive", "ADVISORY"),
    "T5": ("fire-and-forget thread task", "ADVISORY"),
    "T6": ("resource load inside a thread body", "ADVISORY"),
    "T7": ("Thread.start without wait_to_finish", "BLOCKING"),
    "T8": ("randomness inside a thread body", "ADVISORY"),
}

FIX = {
    "T1": "Compute on the thread, then apply on the main thread with call_deferred / CallDeferred.",
    "T2": "Finish the task, then continue on the main thread (await only there).",
    "T3": "Emit through call_deferred so listeners run on the main thread.",
    "T4": "Guard shared state with a Mutex (GDScript) or lock/Interlocked (C#), or hand ownership over once.",
    "T5": "Keep the task id and wait_for_task_completion at teardown, or track it for cancellation.",
    "T6": "Use ResourceLoader.load_threaded_request/load_threaded_get from the main thread.",
    "T7": "Call wait_to_finish() before the owner is freed (e.g. in _exit_tree).",
    "T8": "Pass a seeded generator into the task, or generate the values on the main thread.",
}

# Thread entry point patterns -------------------------------------------------
RE_GD_ADDTASK_CALLABLE = re.compile(r"""WorkerThreadPool\s*\.\s*add(?:_group)?_task\s*\(\s*Callable\s*\(\s*self\s*,\s*["'](\w+)["']""")
RE_GD_ADDTASK_NAME = re.compile(r"""WorkerThreadPool\s*\.\s*add(?:_group)?_task\s*\(\s*([A-Za-z_]\w*)\s*[,\)]""")
RE_GD_THREAD_START = re.compile(r"""\.\s*start\s*\(\s*Callable\s*\(\s*self\s*,\s*["'](\w+)["']|\.\s*start\s*\(\s*([A-Za-z_]\w*)\s*[,\)]""")
RE_GD_INLINE_TASK = re.compile(r"WorkerThreadPool\s*\.\s*add(?:_group)?_task\s*\(\s*func\s*\(")
RE_CS_TASK_RUN = re.compile(r"Task\s*\.\s*Run\s*\(")
RE_CS_NEW_THREAD = re.compile(r"new\s+(?:System\.Threading\.)?Thread\s*\(\s*([A-Za-z_]\w*)?")
RE_CS_ADDTASK = re.compile(r"WorkerThreadPool\s*\.\s*AddTask\s*\(\s*Callable\s*\.\s*From\s*\(\s*([A-Za-z_]\w*)?")

# Violation patterns ----------------------------------------------------------
RE_TREE_API = re.compile(
    r"\b(?:add_child|remove_child|queue_free|get_node|get_node_or_null|get_tree|get_parent|"
    r"set_process|set_physics_process|instantiate|add_sibling|reparent|"
    r"AddChild|RemoveChild|QueueFree|GetNode|GetTree|GetParent|SetProcess|Instantiate)\s*\("
    r"|\b(?:global_position|position|rotation|visible|modulate|GlobalPosition|Position|Visible|Modulate)\s*="
)
RE_AWAIT = re.compile(r"\bawait\b")
RE_EMIT = re.compile(r"\bemit_signal\s*\(|\.\s*emit\s*\(|\bEmitSignal\s*\(")
RE_SYNC_PRIMITIVE = re.compile(r"\bMutex\b|\bSemaphore\b|\block\s*\(|\bInterlocked\b|\bSemaphoreSlim\b")
RE_LOAD = re.compile(r"ResourceLoader\s*\.\s*[Ll]oad\s*(?:<[^>=;]*>)?\s*\(|(?<!pre)(?<!\w)load\s*\(")
RE_RANDOM = re.compile(r"\brandf\s*\(|\brandi\s*\(|\brand_range\s*\(|RandomNumberGenerator|\bnew\s+Random\s*\(")
RE_DEFERRED = re.compile(r"call_deferred|CallDeferred|set_deferred|SetDeferred")
RE_TASK_ID_KEPT = re.compile(r"=\s*WorkerThreadPool\s*\.\s*add(?:_group)?_task|=\s*WorkerThreadPool\s*\.\s*AddTask")
RE_WAIT_TASK = re.compile(r"wait_for_task_completion|WaitForTaskCompletion|is_task_completed|IsTaskCompleted")
RE_WAIT_THREAD = re.compile(r"wait_to_finish|WaitToFinish|\.\s*Join\s*\(")
# Shared-state write inside a thread body: a member field assigned or mutated.
RE_MEMBER_WRITE = re.compile(
    r"^\s*(?:self\.|this\.)?(?:_[A-Za-z]\w*|[A-Z]\w*)\s*(?:\[[^\]]*\])?\s*(?:=[^=]|\+=|-=|\*=|/=)"
    r"|^\s*(?:self\.|this\.)?_[A-Za-z]\w*\s*\.\s*(?:append|push_back|Add|AddRange|resize|Clear)\s*\("
)
RE_LOCAL_DECL = re.compile(r"^\s*(?:var|const|final|int|float|bool|string|double|long)\b")
RE_SUPPRESS = re.compile(r"(?:#|//)\s*thread-ok\s*:\s*(\S.*)$")

RE_GD_FUNC = re.compile(r"^(\s*)func\s+([A-Za-z_]\w*)\s*\(")
RE_CS_METHOD = re.compile(r"^(\s*)(?:public|private|protected|internal|override|virtual|static|async|\s)+[\w<>,\[\]\?]+\s+([A-Za-z_]\w*)\s*\(")


def is_comment(stripped):
    return stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("*")


def find_thread_entries(lines, is_cs):
    """Return (entry_function_names, inline_ranges, meta)."""
    names = set()
    inline_ranges = []
    meta = {
        "starts_threads": False,
        "task_id_kept": False,
        "waits_task": False,
        "starts_raw_thread": False,
        "waits_thread": False,
        "thread_start_lines": [],
        "addtask_lines": [],
    }

    for idx, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        stripped = line.strip()
        if not stripped or is_comment(stripped):
            continue

        if RE_TASK_ID_KEPT.search(line):
            meta["task_id_kept"] = True
        if RE_WAIT_TASK.search(line):
            meta["waits_task"] = True
        if RE_WAIT_THREAD.search(line):
            meta["waits_thread"] = True

        if not is_cs:
            m = RE_GD_ADDTASK_CALLABLE.search(line)
            if m:
                names.add(m.group(1))
                meta["starts_threads"] = True
                meta["addtask_lines"].append(idx)
            else:
                m2 = RE_GD_ADDTASK_NAME.search(line)
                if m2 and m2.group(1) not in ("Callable", "func"):
                    names.add(m2.group(1))
                    meta["starts_threads"] = True
                    meta["addtask_lines"].append(idx)
            if RE_GD_INLINE_TASK.search(line):
                meta["starts_threads"] = True
                meta["addtask_lines"].append(idx)
                inline_ranges.append(_block_range(lines, idx))
            ms = RE_GD_THREAD_START.search(line)
            if ms and "Thread" in "".join(lines[max(0, idx - 6):idx]):
                target = ms.group(1) or ms.group(2)
                if target:
                    names.add(target)
                meta["starts_threads"] = True
                meta["starts_raw_thread"] = True
                meta["thread_start_lines"].append(idx)
        else:
            if RE_CS_TASK_RUN.search(line):
                meta["starts_threads"] = True
                inline_ranges.append(_block_range(lines, idx))
                # An awaited Task.Run IS waited for: the await is the join.
                if re.search(r"\bawait\b", line):
                    meta["waits_task"] = True
                else:
                    meta["addtask_lines"].append(idx)
            mt = RE_CS_NEW_THREAD.search(line)
            if mt:
                meta["starts_threads"] = True
                meta["starts_raw_thread"] = True
                meta["thread_start_lines"].append(idx)
                if mt.group(1):
                    names.add(mt.group(1))
            ma = RE_CS_ADDTASK.search(line)
            if ma:
                meta["starts_threads"] = True
                meta["addtask_lines"].append(idx)
                if ma.group(1):
                    names.add(ma.group(1))

    return names, inline_ranges, meta


def _block_range(lines, start_idx):
    """Span of an inline lambda/block starting on 1-based start_idx, by delimiter balance."""
    depth = 0
    started = False
    for idx in range(start_idx, len(lines) + 1):
        line = lines[idx - 1]
        for ch in line:
            if ch in "([{":
                depth += 1
                started = True
            elif ch in ")]}":
                depth -= 1
        if started and depth <= 0:
            return (start_idx, idx)
    return (start_idx, len(lines))


def scan_text(text, rel):
    findings = []
    lines = text.splitlines()
    is_cs = rel.endswith(".cs")
    entries, inline_ranges, meta = find_thread_entries(lines, is_cs)
    has_sync = bool(RE_SYNC_PRIMITIVE.search(text))

    scope_name = "<module>"
    scope_indent = -1
    shared_write_line = None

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

        in_inline = any(start <= idx <= end for start, end in inline_ranges)
        in_thread = scope_name in entries or in_inline
        if not in_thread:
            continue

        sup = RE_SUPPRESS.search(line)
        suppressed = bool(sup)
        reason = sup.group(1).strip() if sup else None
        context = "inline task" if in_inline else "thread entry '%s'" % scope_name

        def add(rule, detail):
            findings.append(
                {
                    "rule": rule,
                    "severity": "SUPPRESSED" if suppressed else RULES[rule][1],
                    "file": rel,
                    "line": idx,
                    "scope": scope_name,
                    "thread_context": context,
                    "detail": detail,
                    "code": stripped[:160],
                    "fix": FIX[rule],
                    "suppression_reason": reason,
                }
            )

        if shared_write_line is None and RE_MEMBER_WRITE.match(line) and not RE_LOCAL_DECL.match(line):
            shared_write_line = idx

        if RE_TREE_API.search(line) and not RE_DEFERRED.search(line):
            add("T1", "touches the scene tree inside %s" % context)
        if RE_AWAIT.search(line) and not is_cs:
            add("T2", "await inside %s" % context)
        if RE_EMIT.search(line) and not RE_DEFERRED.search(line):
            add("T3", "emits a signal inside %s" % context)
        if RE_LOAD.search(line):
            add("T6", "loads a resource inside %s" % context)
        if RE_RANDOM.search(line):
            add("T8", "uses randomness inside %s" % context)

    # File-level rules
    if meta["starts_threads"] and shared_write_line is not None and not has_sync:
        findings.append(
            {
                "rule": "T4",
                "severity": "ADVISORY",
                "file": rel,
                "line": shared_write_line,
                "scope": "<file>",
                "thread_context": "file",
                "detail": "a thread body writes shared state with no Mutex/Semaphore/lock/Interlocked in the file",
                "code": "",
                "fix": FIX["T4"],
                "suppression_reason": None,
            }
        )
    if meta["addtask_lines"] and not (meta["task_id_kept"] or meta["waits_task"]):
        findings.append(
            {
                "rule": "T5",
                "severity": "ADVISORY",
                "file": rel,
                "line": meta["addtask_lines"][0],
                "scope": "<file>",
                "thread_context": "file",
                "detail": "task id is never kept and nothing waits for completion",
                "code": "",
                "fix": FIX["T5"],
                "suppression_reason": None,
            }
        )
    if meta["starts_raw_thread"] and not meta["waits_thread"]:
        findings.append(
            {
                "rule": "T7",
                "severity": "BLOCKING",
                "file": rel,
                "line": meta["thread_start_lines"][0] if meta["thread_start_lines"] else 1,
                "scope": "<file>",
                "thread_context": "file",
                "detail": "Thread started but no wait_to_finish()/Join() found in this file",
                "code": "",
                "fix": FIX["T7"],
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
    print("THREAD SAFETY LINTER - Godot 4")
    print("=" * 72)
    print("Files scanned      : %d" % report["files_scanned"])
    print("Files with threads : %d" % report["files_with_threads"])
    c = report["counts"]
    print("Findings           : %d BLOCKING / %d ADVISORY / %d suppressed" % (c["blocking"], c["advisory"], c["suppressed"]))
    print("")
    for sev in ("BLOCKING", "ADVISORY", "SUPPRESSED"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 72)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 72)
        for f in group:
            print("[%s] %s:%d (%s)" % (f["rule"], f["file"], f["line"], f["thread_context"]))
            print("      %s" % f["detail"])
            if f["code"]:
                print("      code: %s" % f["code"])
            if sev == "SUPPRESSED":
                print("      suppressed: %s" % f["suppression_reason"])
            else:
                print("      fix : %s" % f["fix"])
        print("")
    if report["files_with_threads"] == 0:
        print("No thread entry points found. Nothing runs off the main thread here.")
        print("")
    elif c["total"] == 0:
        print("Thread bodies are clean: no tree access, no signals, results marshalled back.")
        print("")
    print("=" * 72)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 72)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Lint Godot 4 threaded code for main-thread-only violations (rules T1-T8).",
        epilog="Example: thread_safety_linter.py scripts/ --fail-on blocking --json",
    )
    parser.add_argument("paths", nargs="+", help="Files or directories to scan.")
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
    files_with_threads = 0
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except IOError as exc:
            sys.stderr.write("error: cannot read %s (%s)\n" % (path, exc))
            return 2
        rel = path.replace("\\", "/")
        lines = text.splitlines()
        _n, _r, meta = find_thread_entries(lines, rel.endswith(".cs"))
        if meta["starts_threads"]:
            files_with_threads += 1
        findings.extend(scan_text(text, rel))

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
        "tool": "thread_safety_linter",
        "version": "1.0.0",
        "files_scanned": len(files),
        "files_with_threads": files_with_threads,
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
