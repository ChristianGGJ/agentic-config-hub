#!/usr/bin/env python3
"""2D shader linter for Godot 4 (.gdshader).

Checks canvas_item shaders for Godot 3 leftovers that no longer compile, screen
reads declared without the required hint, uniform hygiene, and the per-pixel cost
patterns that turn a nice effect into a fill-rate problem. Deterministic,
standard-library only, no network and no LLM calls. ASCII-only output.

Rules (id -> what it flags -> severity):

  H1  No `shader_type` declaration (it must be the first statement).   BLOCKING
  H2  Godot 3 construct that does not compile in Godot 4: hint_color,
      hint_albedo, hint_black, builtin SCREEN_TEXTURE / DEPTH_TEXTURE /
      NORMALMAP, hint_white, hint_aniso.                               BLOCKING
  H3  A screen-reading sampler declared without `hint_screen_texture`
      (Godot 4 removed the builtin; the uniform must carry the hint).  BLOCKING
  H4  shader_type is not canvas_item in a 2D-only project (use
      --allow-types to widen).                                        ADVISORY
  H5  float uniform without hint_range: no editor slider, no declared
      valid interval.                                                 ADVISORY
  H6  uniform without a default value: the effect looks broken until a
      designer guesses a value.                                       ADVISORY
  H7  uniform declared but never referenced in the shader body.       ADVISORY
  H8  Loop with a non-constant bound: the compiler cannot unroll it and
      per-pixel cost becomes unpredictable.                            BLOCKING
  H9  texture() read inside a loop: multiplies dependent texture reads. ADVISORY
  H10 More than --max-texture-reads texture() calls (default 4).        ADVISORY

Exit codes: 0 = clean (per --fail-on), 1 = findings at or above the fail level,
2 = usage/IO error.
"""

import argparse
import json
import os
import re
import sys

DEFAULT_EXTS = ".gdshader,.gdshaderinc"

RULES = {
    "H1": ("missing shader_type", "BLOCKING"),
    "H2": ("Godot 3 construct", "BLOCKING"),
    "H3": ("screen sampler without hint_screen_texture", "BLOCKING"),
    "H4": ("unexpected shader_type for a 2D project", "ADVISORY"),
    "H5": ("float uniform without hint_range", "ADVISORY"),
    "H6": ("uniform without a default value", "ADVISORY"),
    "H7": ("unused uniform", "ADVISORY"),
    "H8": ("loop with a non-constant bound", "BLOCKING"),
    "H9": ("texture read inside a loop", "ADVISORY"),
    "H10": ("many texture reads", "ADVISORY"),
}

FIX = {
    "H1": "Add `shader_type canvas_item;` as the first statement.",
    "H2": "Godot 4 equivalents: hint_color -> source_color; SCREEN_TEXTURE -> a uniform sampler2D with hint_screen_texture.",
    "H3": "Declare: uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_nearest;",
    "H4": "2D effects use `shader_type canvas_item;`. Widen with --allow-types if this is intentional.",
    "H5": "Add hint_range(min, max) so the value has an editor slider and a declared valid interval.",
    "H6": "Give the uniform a default (= 0.5) so the material works the moment it is assigned.",
    "H7": "Remove it, or use it. An unused uniform is a contract nobody honors.",
    "H8": "Use a constant bound (a const int or a literal) so the loop can be unrolled.",
    "H9": "Hoist the read out of the loop, or reduce the iteration count.",
    "H10": "Reduce dependent texture reads; combine channels into one texture where possible.",
}

GODOT3_CONSTRUCTS = {
    "hint_color": "source_color",
    "hint_albedo": "source_color",
    "hint_black": "hint_default_black",
    "hint_white": "hint_default_white",
    "hint_aniso": "hint_anisotropy",
    "SCREEN_TEXTURE": "uniform sampler2D with hint_screen_texture",
    "DEPTH_TEXTURE": "uniform sampler2D with hint_depth_texture",
    "NORMALMAP": "NORMAL_MAP",
}

RE_SHADER_TYPE = re.compile(r"^\s*shader_type\s+(\w+)\s*;")
RE_UNIFORM = re.compile(
    r"^\s*(?:global\s+|instance\s+)?uniform\s+([\w]+)\s+([A-Za-z_]\w*)\s*(?::\s*([^;=]+?))?\s*(?:=\s*([^;]+))?\s*;"
)
RE_FOR = re.compile(r"\bfor\s*\(([^;]*);([^;]*);([^)]*)\)")
RE_TEXTURE_CALL = re.compile(r"\btexture(?:Lod|Grad)?\s*\(")
RE_CONST_INT = re.compile(r"^\s*const\s+(?:int|uint)\s+([A-Za-z_]\w*)\s*=\s*(\d+)\s*;")


def strip_comments(text):
    """Remove /* */ and // comments while preserving line count."""
    out = []
    in_block = False
    for line in text.splitlines():
        result = []
        i = 0
        while i < len(line):
            two = line[i:i + 2]
            if in_block:
                if two == "*/":
                    in_block = False
                    i += 2
                    continue
                i += 1
                continue
            if two == "/*":
                in_block = True
                i += 2
                continue
            if two == "//":
                break
            result.append(line[i])
            i += 1
        out.append("".join(result))
    return out


def scan_shader(path, text, allow_types, max_texture_reads):
    findings = []
    rel = path.replace("\\", "/")
    lines = strip_comments(text)
    body = "\n".join(lines)

    def add(rule, line_no, detail):
        findings.append(
            {
                "rule": rule,
                "severity": RULES[rule][1],
                "file": rel,
                "line": line_no,
                "detail": detail,
                "fix": FIX[rule],
            }
        )

    # H1 / H4: shader_type
    shader_type = None
    shader_type_line = 0
    for idx, line in enumerate(lines, 1):
        m = RE_SHADER_TYPE.match(line)
        if m:
            shader_type = m.group(1)
            shader_type_line = idx
            break
    if shader_type is None:
        add("H1", 1, "no shader_type declaration found")
    elif shader_type not in allow_types:
        add("H4", shader_type_line, "shader_type is '%s' (allowed: %s)" % (shader_type, ", ".join(sorted(allow_types))))

    # H2: Godot 3 constructs
    for idx, line in enumerate(lines, 1):
        for old, new in sorted(GODOT3_CONSTRUCTS.items()):
            if re.search(r"\b%s\b" % re.escape(old), line):
                add("H2", idx, "'%s' is Godot 3; use %s" % (old, new))

    # Uniforms: collect, then H3/H5/H6/H7
    const_ints = set()
    for line in lines:
        mc = RE_CONST_INT.match(line)
        if mc:
            const_ints.add(mc.group(1))

    uniforms = []
    for idx, line in enumerate(lines, 1):
        mu = RE_UNIFORM.match(line)
        if not mu:
            continue
        u_type, u_name, u_hints, u_default = mu.group(1), mu.group(2), mu.group(3) or "", mu.group(4)
        uniforms.append({"line": idx, "type": u_type, "name": u_name, "hints": u_hints, "default": u_default})

    for u in uniforms:
        hints = u["hints"].lower()
        if u["type"] == "sampler2D":
            looks_like_screen = "screen" in u["name"].lower()
            if looks_like_screen and "hint_screen_texture" not in hints:
                add("H3", u["line"], "sampler '%s' looks like a screen read but has no hint_screen_texture" % u["name"])
        elif u["type"] in ("float", "vec2", "vec3", "vec4") and u["type"] == "float":
            if "hint_range" not in hints:
                add("H5", u["line"], "float uniform '%s' has no hint_range" % u["name"])
        if u["default"] is None and u["type"] != "sampler2D":
            add("H6", u["line"], "uniform '%s' has no default value" % u["name"])

        # H7: referenced anywhere outside its own declaration line?
        occurrences = len(re.findall(r"\b%s\b" % re.escape(u["name"]), body))
        if occurrences <= 1:
            add("H7", u["line"], "uniform '%s' is never used" % u["name"])

    # H8 / H9: loops
    loop_lines = []
    for idx, line in enumerate(lines, 1):
        for mf in RE_FOR.finditer(line):
            condition = mf.group(2)
            bound_tokens = re.findall(r"[A-Za-z_]\w*", condition)
            dynamic = False
            for token in bound_tokens:
                if token in const_ints:
                    continue
                if re.match(r"^(i|j|k|n|idx|index)$", token):
                    continue
                # a uniform or a varying used as a bound cannot be unrolled
                if any(u["name"] == token for u in uniforms):
                    dynamic = True
                elif token in ("TIME", "UV", "SCREEN_UV", "COLOR", "FRAGCOORD"):
                    dynamic = True
            if not re.search(r"\d", condition) and not any(t in const_ints for t in bound_tokens):
                dynamic = True
            if dynamic:
                add("H8", idx, "loop bound '%s' is not a compile-time constant" % condition.strip())
            loop_lines.append(idx)

    if loop_lines:
        # crude but useful: a texture read within 6 lines after a for-loop header
        for start in loop_lines:
            for idx in range(start, min(start + 6, len(lines)) + 1):
                if RE_TEXTURE_CALL.search(lines[idx - 1]):
                    add("H9", idx, "texture read inside (or immediately after) a loop starting at line %d" % start)
                    break

    # H10: total texture reads
    total_reads = len(RE_TEXTURE_CALL.findall(body))
    if total_reads > max_texture_reads:
        add("H10", shader_type_line or 1, "%d texture reads exceed --max-texture-reads %d" % (total_reads, max_texture_reads))

    stats = {
        "shader_type": shader_type,
        "uniform_count": len(uniforms),
        "texture_reads": total_reads,
        "loops": len(loop_lines),
        "lines": len(lines),
    }
    return findings, stats


def collect_files(paths, exts):
    out = []
    for p in paths:
        if os.path.isfile(p):
            if os.path.splitext(p)[1] in exts:
                out.append(p)
        elif os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in (".godot", ".git", "bin", "obj", "build", "export")]
                for f in sorted(files):
                    if os.path.splitext(f)[1] in exts:
                        out.append(os.path.join(root, f))
        else:
            raise IOError("path not found: %s" % p)
    return out


def print_report(report):
    print("=" * 72)
    print("2D SHADER LINTER - Godot 4 (.gdshader)")
    print("=" * 72)
    print("Shaders scanned : %d" % report["files_scanned"])
    c = report["counts"]
    print("Findings        : %d BLOCKING / %d ADVISORY" % (c["blocking"], c["advisory"]))
    print("")
    if report["shaders"]:
        print("%-38s %-12s %8s %7s %6s" % ("shader", "type", "uniforms", "reads", "loops"))
        print("-" * 72)
        for s in report["shaders"]:
            print(
                "%-38s %-12s %8d %7d %6d"
                % (s["file"][-38:], s["stats"]["shader_type"] or "-", s["stats"]["uniform_count"], s["stats"]["texture_reads"], s["stats"]["loops"])
            )
        print("")
    for sev in ("BLOCKING", "ADVISORY"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 72)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 72)
        for f in group:
            print("[%s] %s:%d" % (f["rule"], f["file"], f["line"]))
            print("      %s" % f["detail"])
            print("      fix : %s" % f["fix"])
        print("")
    if c["total"] == 0:
        print("Shaders are clean: Godot 4 syntax, hinted uniforms, bounded loops.")
        print("")
    print("=" * 72)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 72)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Lint Godot 4 .gdshader files for 2D correctness and per-pixel cost (rules H1-H10).",
        epilog="Example: shader_linter.py shaders/ --max-texture-reads 4 --json",
    )
    parser.add_argument("paths", nargs="+", help="Shader files or directories to scan.")
    parser.add_argument("--ext", default=DEFAULT_EXTS, help="Comma-separated extensions (default: %s)." % DEFAULT_EXTS)
    parser.add_argument(
        "--allow-types",
        default="canvas_item",
        help="Comma-separated allowed shader_type values (default: canvas_item).",
    )
    parser.add_argument("--max-texture-reads", type=int, default=4, help="Texture-read warning threshold (default: 4).")
    parser.add_argument(
        "--fail-on",
        choices=("blocking", "any", "never"),
        default="blocking",
        help="Exit 1 when findings reach this level (default: blocking).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    exts = set(e.strip() if e.strip().startswith(".") else "." + e.strip() for e in args.ext.split(",") if e.strip())
    allow_types = set(t.strip() for t in args.allow_types.split(",") if t.strip())
    try:
        files = collect_files(args.paths, exts)
    except IOError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    findings = []
    shaders = []
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except IOError as exc:
            sys.stderr.write("error: cannot read %s (%s)\n" % (path, exc))
            return 2
        file_findings, stats = scan_shader(path, text, allow_types, args.max_texture_reads)
        findings.extend(file_findings)
        shaders.append({"file": path.replace("\\", "/"), "stats": stats})

    blocking = [f for f in findings if f["severity"] == "BLOCKING"]
    advisory = [f for f in findings if f["severity"] == "ADVISORY"]
    if args.fail_on == "never":
        verdict = "PASS"
    elif args.fail_on == "any":
        verdict = "FAIL" if findings else "PASS"
    else:
        verdict = "FAIL" if blocking else "PASS"

    order = {"BLOCKING": 0, "ADVISORY": 1}
    findings.sort(key=lambda f: (order[f["severity"]], f["file"], f["line"], f["rule"]))
    report = {
        "tool": "shader_linter",
        "version": "1.0.0",
        "files_scanned": len(files),
        "shaders": shaders,
        "counts": {"blocking": len(blocking), "advisory": len(advisory), "total": len(findings)},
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
