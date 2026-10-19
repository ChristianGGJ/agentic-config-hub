#!/usr/bin/env python3
"""Script contract linter for agentic-config-hub.

Enforces the five script rules stated in CLAUDE.md ("Python Scripts"):

    C1 STDLIB   Python 3.8+ standard library only - no third-party imports
    C2 HELP     argparse-based CLI (so --help works)
    C3 JSON     a --json output flag
    C4 ASCII    ASCII-safe output - no non-ASCII reaching stdout/stderr
    C5 OFFLINE  no outbound network calls and no LLM SDK usage
    C6 PY38     no syntax newer than Python 3.8
    C7 ASCII-SRC  (warning) any other non-ASCII literal in a console-writing module

C4 is an error: a demonstrated crash path. Running `workflow_monitor.py --web` through
a pipe raised UnicodeEncodeError on a cp1252 console before this rule existed. C7 is a
warning: real normalization debt under the English-and-ASCII ruling, but with no
demonstrated crash path. The gate fails on errors only, so a green gate is earned
rather than obtained by lowering the bar; `--strict-warnings` fails on both.

What C4 actually prevents, stated precisely: under cp1252, characters OUTSIDE that
codepage (emoji, most symbols) raise UnicodeEncodeError and kill the process, while
characters INSIDE it (accented Latin, U+2022) encode without error and render as
mojibake. Both are defects in tool output; only the first is a crash.

Two known limits, both found by dogfooding rather than by reasoning about the code:

  1. Implicitly concatenated multi-line f-strings: Python's AST attributes the constant
     to the first segment, so a C4 line number can point a line or two above the
     offending character. Detection is correct; the line hint is approximate.

  2. Cross-function buffer flow is NOT traced. A function that builds a list of
     strings internally, returns it, and has its caller join and print it will not be
     flagged by C4 - the buffer name never appears inside a console-write call. This
     is a real false negative: workflow_runner's to_claude_code() emitted non-ASCII to
     stdout while C4 reported clean. C7 catches such strings as warnings, which is why
     C7 exists rather than being folded into C4. Treat a module's C7 warnings as
     unreviewed until someone has run its output through a cp1252 pipe.

Before this tool existed, none of these rules was checked anywhere in the repository.
`validate_repo.py` ran `py_compile` only, so a script could violate every rule above
and still report PASS. Phase 3 audit finding F1.

Detection is AST-based, not regex-based: C4 in particular needs to know whether a
string literal actually reaches an output call, which a line-oriented regex cannot
determine.

This linter is subject to its own rules and lints itself. Deterministic, offline,
standard library only.

Usage:
    python scripts/script_contract_linter.py scripts/ mcp_servers/
    python scripts/script_contract_linter.py --json scripts/workflow_runner.py
    python scripts/script_contract_linter.py --strict scripts/   # exit 1 on violations
"""

import argparse
import ast
import glob
import json
import os
import re
import sys

# Rules a file must satisfy only if it is a CLI entry point (has a main guard).
CLI_ONLY_RULES = ("C2", "C3")

# Rules reported as warnings: real debt, but no demonstrated failure. The gate does
# not fail on these unless --strict-warnings is passed. Keeping them visible but
# non-blocking is what lets a gate be green on an earned basis rather than by
# lowering the bar.
WARNING_RULES = ("C7", "C8")
KNOWN_RULES = ("C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8")

# C8 - Spanish prose detection.
#
# The repository standard is English and ASCII. C7 measures only the ASCII half, and
# that gap is not theoretical: de-accenting Spanish text satisfies C7 while leaving
# the text in Spanish, so a repo could reach zero C7 warnings with 56 Spanish
# docstrings still in place. A gate that cannot see what the rule requires will not
# hold the rule.
#
# Detection is by Spanish function-word frequency. Tokens that are also English
# words, or routine identifiers, are deliberately absent and must stay absent: a
# false positive on English prose trains people to ignore the rule. The excluded
# set is listed in EXCLUDED_MARKERS below, which is checked against the vocabulary
# at import time so the two cannot drift apart.
#
# An earlier revision of this comment claimed the standalone article was excluded
# on the same grounds. It is not an English word, and measuring it showed zero
# false positives across the English corpus, so it is included; what is excluded
# is recorded once, in code, rather than twice in prose.
SPANISH_MARKERS = frozenset("""
el la lo los las un del al su sus para con por que una unos unas sobre entre
de en desde hacia segun cada ser sea hay como pero muy mas
todos todas mediante ante tras donde cuando esta este estos estas tiene tienen
debe deben puede pueden genera crea retorna devuelve obtiene valida calcula
escribe ejecuta aplica permite garantiza gestiona construye compila despacha
archivo archivos datos tarea tareas salida entrada ejecucion implementacion
sistema nivel estado ruta nombre valor errores usuario contra siempre nunca
tambien ademas aunque porque sino cualquier mismo misma segundo bucle paso pasos
contrato contratos componente componentes defecto defectos objeto campo motor
grafo dirigido aciclico topologico abstraccion canonico canonicos atomica atomico
superpaso invocacion remediacion quirurgico quirurgica parche fachada
desatendida desatendido concluido exitosamente promover promovidos diccionario
estrictamente desconocido requerido ausente resumen frontera registradas
ejecuciones identificador opcional huerfanos remueve detecta inspecciona
cambios simula guardar catalogo compilado inyectar directiva lanzar proceso
propio intervalo aislamiento concurrente robusto unificada retrocompatible
adaptadores estancamiento cognitivo detectado consecutivos mejora repetido
identificados abortando completado
""".split())

#: Spanish words held out of the vocabulary because they are English words or
#: routine identifiers. `son` is the clearest case and was in the list at one
#: point: it is an ordinary English noun, so it would flag English prose.
EXCLUDED_MARKERS = frozenset("no o y a si es sin son".split())

# Checked here rather than trusted to review: the exclusion list and the
# vocabulary were previously documented in two places and had already drifted.
_OVERLAP = SPANISH_MARKERS & EXCLUDED_MARKERS
if _OVERLAP:                                    # pragma: no cover - import guard
    raise AssertionError(
        "SPANISH_MARKERS contains excluded tokens: %s" % sorted(_OVERLAP))

# Minimum distinct Spanish markers before a string is reported, and the minimum
# length worth inspecting. Measured against files authored end-to-end in English:
# both 2 and 3 produce zero false positives, and 2 additionally catches short
# docstrings ("Consulta PRAGMA data_version...") that 3 missed. Recall was the
# binding constraint, not precision, so the threshold is 2.
#
# The threshold alone was not enough. With the original vocabulary - which omitted
# `de`, `la`, `en`, `un` and most content words - 38 Spanish lines sat below two
# markers and the gate reported zero warnings while operator-facing escalation
# strings, MCP tool descriptions and a whole TUI dashboard were in Spanish. The
# vocabulary above was widened until it caught them, and re-measured against the
# English corpus: still zero false positives. A threshold cannot compensate for a
# dictionary that does not contain the language.
SPANISH_MIN_MARKERS = 2
SPANISH_MIN_LENGTH = 25

#: Guard so this module's own vocabulary literal is not reported as a violation
#: of the rule it defines. It was a ratio alone, on the reasoning that prose runs
#: 10-20% function words and a word list runs near 100%. Widening the vocabulary
#: broke that: with content words included, genuine Spanish prose reaches 0.6-1.0
#: too, and short sentences were being discarded as "word lists" - the guard had
#: turned into a source of false negatives, which is the direction that matters.
#: Length is what actually separates the two cases. The vocabulary literal holds
#: 169 distinct words; a sentence holds eight. Both conditions must hold now.
VOCABULARY_MIN_WORDS = 20
VOCABULARY_RATIO = 0.8

_WORD_RE = re.compile(r"[a-zA-Z]+")


_QUOTED_RE = re.compile(r"\"[^\"]*\"|'[^']*'|`[^`]*`")


def strip_quoted(text):
    """Remove quoted spans from a comment.

    A comment that *cites* a Spanish term is English prose about Spanish, not
    Spanish. Documenting this rule's own vocabulary tripped it three times -
    which is the same dogfooding failure the ratio guard already fixed for the
    word list, reappearing wherever the rule is discussed rather than applied.
    """
    return _QUOTED_RE.sub(" ", text)


def spanish_markers(text):
    """Distinct Spanish function words found in `text`, if it reads as prose.

    A word list is not prose. Found by dogfooding: this module's own
    SPANISH_MARKERS literal was reported as Spanish, which it is, but flagging a
    detector's dictionary as a violation of the thing it detects is noise.
    Prose runs roughly 10-20% function words; a vocabulary list runs near 100%,
    so the ratio separates them without needing a special case for this file.
    """
    if len(text) < SPANISH_MIN_LENGTH:
        return set()
    words = [w.lower() for w in _WORD_RE.findall(text)]
    if not words:
        return set()
    unique = set(words)
    found = {w for w in words if w in SPANISH_MARKERS}
    if len(unique) >= VOCABULARY_MIN_WORDS and \
            len(found) / float(len(unique)) > VOCABULARY_RATIO:
        return set()
    return found

# Modules that are standard library on 3.8 but missing from older introspection.
_EXTRA_STDLIB = {
    "argparse", "ast", "collections", "copy", "ctypes", "dataclasses", "datetime",
    "difflib", "enum", "functools", "glob", "hashlib", "http", "importlib", "io",
    "itertools", "json", "logging", "math", "os", "pathlib", "platform", "queue",
    "random", "re", "shutil", "signal", "socket", "socketserver", "sqlite3", "stat",
    "string", "subprocess", "sys", "tempfile", "textwrap", "threading", "time",
    "traceback", "types", "typing", "unittest", "urllib", "uuid", "warnings", "xml",
}

# Outbound network / LLM surfaces. A local server bind is handled separately.
_NETWORK_CALLS = {
    ("urllib", "request", "urlopen"),
    ("requests", "get"), ("requests", "post"), ("requests", "put"),
    ("requests", "delete"), ("requests", "request"),
    ("httpx", "get"), ("httpx", "post"),
    ("socket", "create_connection"),
}
_LLM_MODULES = {"anthropic", "openai", "google", "cohere", "mistralai", "ollama",
                "langchain", "litellm", "transformers"}
# Local-bind modules: a listen is not an outbound call. Reported as a note, not a
# violation, pending the F10 ruling in Wave 6.
_LOCAL_BIND_MODULES = {"http.server", "socketserver", "wsgiref"}


def stdlib_names():
    names = set(getattr(sys, "stdlib_module_names", ()))
    return names | _EXTRA_STDLIB


class Finding(object):
    def __init__(self, rule, line, message):
        self.rule = rule
        self.line = line
        self.message = message

    def as_dict(self):
        return {"rule": self.rule, "line": self.line, "message": self.message}


def _local_module_names(path, repo_root):
    """Module names that resolve to something inside this repository.

    A module shipped in this repo is not a third-party dependency, so C1 must not
    flag it. Scripts legitimately reach across directories via sys.path manipulation
    (tests/ importing from scripts/, for instance), so the search covers the file's
    own directory plus every immediate subdirectory of the repo root.

    Found by dogfooding: tests/test_gate_conformance.py imports workflow_runner after
    inserting scripts/ into sys.path, and an own-directory-only search flagged it as
    a non-stdlib import.
    """
    names = set()
    search_dirs = [os.path.dirname(os.path.abspath(path)), repo_root]
    if os.path.isdir(repo_root):
        for entry in os.listdir(repo_root):
            full = os.path.join(repo_root, entry)
            if os.path.isdir(full) and not entry.startswith(("." , "__")):
                search_dirs.append(full)
    # Skill packages keep their tools one level deeper, at
    # skills/<name>/scripts/. A test importing loop_auditor from there was
    # flagged as a third-party dependency, which it plainly is not.
    skills_root = os.path.join(repo_root, "skills")
    if os.path.isdir(skills_root):
        for entry in os.listdir(skills_root):
            candidate = os.path.join(skills_root, entry, "scripts")
            if os.path.isdir(candidate):
                search_dirs.append(candidate)
    for d in search_dirs:
        if not d or not os.path.isdir(d):
            continue
        for entry in os.listdir(d):
            if entry.endswith(".py"):
                names.add(entry[:-3])
            elif os.path.isdir(os.path.join(d, entry)):
                names.add(entry)
    return names


def _is_test_file(path):
    """Test modules are not CLIs; unittest.main() is their entry point.

    Holding them to the --help/--json contract is a category error. Found by
    dogfooding against tests/.
    """
    norm = os.path.abspath(path).replace("\\", "/")
    base = os.path.basename(norm)
    return "/tests/" in norm or base.startswith("test_") or base.endswith("_test.py")


def _string_constants(node):
    """Yield every string constant inside a node, including f-string parts."""
    for sub in ast.walk(node):
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            yield sub


def _is_output_call(node):
    """True if this Call writes to stdout or stderr."""
    func = node.func
    if isinstance(func, ast.Name) and func.id == "print":
        return True
    if isinstance(func, ast.Attribute) and func.attr == "write":
        value = func.value
        if isinstance(value, ast.Attribute) and value.attr in ("stdout", "stderr"):
            return True
    return False


def _dotted(node):
    """Return ('a','b','c') for an a.b.c attribute chain, else ()."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return tuple(reversed(parts))
    return ()


def _parser_class_names(tree):
    """Names of classes in this module that derive from argparse.ArgumentParser.

    A tool that builds its parser as `class P(argparse.ArgumentParser)` and calls
    `P(...)` has an argparse CLI. Resolution is by name within one module, at any
    nesting depth, directly or through another such class. Nothing is imported or run.
    """
    module_aliases = set()   # names bound to the argparse module
    parser_aliases = set()   # names bound to argparse.ArgumentParser itself
    classes = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "argparse":
                    module_aliases.add(alias.asname or "argparse")
        elif isinstance(node, ast.ImportFrom):
            if node.module == "argparse" and not node.level:
                for alias in node.names:
                    if alias.name == "ArgumentParser":
                        parser_aliases.add(alias.asname or "ArgumentParser")
        elif isinstance(node, ast.ClassDef):
            classes.append(node)

    def is_parser_base(base, known):
        dotted = _dotted(base)
        if len(dotted) == 1:
            return dotted[0] in parser_aliases or dotted[0] in known
        return (len(dotted) == 2 and dotted[0] in module_aliases
                and dotted[1] == "ArgumentParser")

    known = set()
    changed = True
    while changed:
        changed = False
        for cls in classes:
            if cls.name not in known and any(is_parser_base(b, known) for b in cls.bases):
                known.add(cls.name)
                changed = True
    return known


def check_file(path, repo_root):
    """Return (findings, notes, meta) for one Python file."""
    findings = []
    notes = []
    with open(path, "rb") as fh:
        raw = fh.read()
    try:
        source = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return [Finding("C6", 0, "file is not valid UTF-8: %s" % exc)], [], {}

    try:
        tree = ast.parse(source, filename=path)
    except SyntaxError as exc:
        return [Finding("C6", exc.lineno or 0, "syntax error: %s" % exc.msg)], [], {}

    local = _local_module_names(path, repo_root)
    stdlib = stdlib_names()

    parser_classes = _parser_class_names(tree)
    has_argparse = False
    has_json_flag = False
    has_main_guard = False

    for node in ast.walk(tree):
        # --- C1 STDLIB -----------------------------------------------------
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if alias.name in _LOCAL_BIND_MODULES or top in _LOCAL_BIND_MODULES:
                    notes.append("local-bind module imported: %s (line %d)"
                                 % (alias.name, node.lineno))
                if top in _LLM_MODULES:
                    findings.append(Finding("C5", node.lineno,
                                            "LLM SDK import: %s" % alias.name))
                elif top not in stdlib and top not in local:
                    findings.append(Finding("C1", node.lineno,
                                            "non-stdlib import: %s" % alias.name))
        elif isinstance(node, ast.ImportFrom):
            if node.level:  # relative import, always local
                continue
            top = (node.module or "").split(".")[0]
            if not top:
                continue
            if node.module in _LOCAL_BIND_MODULES or top in _LOCAL_BIND_MODULES:
                notes.append("local-bind module imported: %s (line %d)"
                             % (node.module, node.lineno))
            if top in _LLM_MODULES:
                findings.append(Finding("C5", node.lineno,
                                        "LLM SDK import: %s" % node.module))
            elif top not in stdlib and top not in local:
                findings.append(Finding("C1", node.lineno,
                                        "non-stdlib import: %s" % node.module))

        # --- C2 / C3 / C5 on calls ------------------------------------------
        elif isinstance(node, ast.Call):
            dotted = _dotted(node.func)
            if dotted and (dotted[-1] == "ArgumentParser"
                           or (len(dotted) == 1 and dotted[0] in parser_classes)):
                has_argparse = True
            if dotted and dotted[-1] == "add_argument":
                for arg in node.args:
                    if isinstance(arg, ast.Constant) and arg.value == "--json":
                        has_json_flag = True
            if dotted in _NETWORK_CALLS:
                findings.append(Finding("C5", node.lineno,
                                        "outbound network call: %s" % ".".join(dotted)))

            # --- C4 ASCII: string literals that actually reach output -------
            targets = []
            if _is_output_call(node):
                targets.extend(node.args)
            for kw in node.keywords:
                if kw.arg in ("description", "help", "epilog", "usage"):
                    targets.append(kw.value)
            for target in targets:
                for const in _string_constants(target):
                    bad = sorted({c for c in const.value if ord(c) > 127})
                    if bad:
                        findings.append(Finding(
                            "C4", getattr(const, "lineno", node.lineno),
                            # Report codepoints only. Echoing the offending character
                            # would make this linter emit the very thing it flags, and
                            # crash it on a cp1252 pipe. Found by dogfooding: the AST
                            # check cannot see it, because the character comes from the
                            # scanned file rather than from a literal in this source.
                            "non-ASCII reaching output: %s" % " ".join(
                                "U+%04X" % ord(c) for c in bad[:6])))

        # --- C6 PY38 --------------------------------------------------------
        elif node.__class__.__name__ == "Match":  # ast.Match, Python 3.10+
            findings.append(Finding("C6", node.lineno,
                                    "match statement requires Python 3.10+"))

    # Module docstring also reaches stdout through --help in many CLIs.
    doc = ast.get_docstring(tree)
    if doc:
        bad = sorted({c for c in doc if ord(c) > 127})
        if bad:
            findings.append(Finding("C4", 1,
                                    "non-ASCII in module docstring (reaches --help "
                                    "when used as argparse description): %s"
                                    % " ".join("U+%04X" % ord(c) for c in bad[:6])))

    # --- C4, indirect output paths ------------------------------------------
    #
    # Direct-argument scanning above is not sufficient. Text frequently reaches
    # stdout indirectly: built into a list, joined, and written later
    # (`lines.append(f"...")` then `write("\n".join(lines))`). Tracing that flow
    # properly needs data-flow analysis a stdlib linter should not attempt.
    #
    # So: if a module writes to stdout or stderr at all, every non-ASCII string
    # literal in it is treated as a crash risk. This over-reports by design - it is
    # the safe direction of error, and a genuine exception can opt out explicitly
    # via SCRIPT_CONTRACT_EXEMPT with a stated reason.
    #
    # Found by dogfooding: workflow_monitor.py passed the direct-path check while
    # still emitting U+1F4CA and accented text from its dashboard renderer, which is
    # exactly the crash the rule exists to prevent.
    writes_to_console = any(
        isinstance(n, ast.Call) and _is_output_call(n) for n in ast.walk(tree))
    seen = set((f.rule, f.line) for f in findings)

    # Which buffer variables actually reach the console? A module often builds both
    # console output and file content with the same .append() idiom - a Marp deck or
    # an HTML page accumulated in a list and written to disk is not a stdout crash
    # risk, and deaccenting it would silently alter a deliverable's content.
    #
    # So collect the names that appear inside a console write (including through
    # "\n".join(buf)) and flag .append() only on those. Found by dogfooding:
    # deliverable_compiler.py builds `deck` for a .marp.md file, and flagging it as
    # console output would have rewritten the deliverable.
    console_buffers = set()
    if writes_to_console:
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and _is_output_call(node):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Name):
                        console_buffers.add(sub.id)

    if writes_to_console:
        # C4 (ERROR): literals accumulated into a buffer that is later written to
        # the console. This is the realistic indirect path and the one that crashes.
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            dotted_attr = node.func.attr if isinstance(node.func, ast.Attribute) else ""
            if dotted_attr not in ("append", "extend", "join", "writelines"):
                continue
            buf = node.func.value
            if isinstance(buf, ast.Name) and buf.id not in console_buffers:
                continue  # buffer never reaches the console; C7 will still see it
            for arg in node.args:
                for const in _string_constants(arg):
                    bad = sorted({c for c in const.value if ord(c) > 127})
                    line = getattr(const, "lineno", node.lineno)
                    if bad and ("C4", line) not in seen:
                        seen.add(("C4", line))
                        findings.append(Finding(
                            "C4", line,
                            "non-ASCII buffered for console output via .%s(): %s"
                            % (dotted_attr,
                               " ".join("U+%04X" % ord(c) for c in bad[:6]))))

        pass
    # C7 (WARNING): every other non-ASCII literal, in every module.
    # No demonstrated crash path, but it is F9 debt ("English and ASCII everywhere")
    # and a latent risk if the string is ever routed to stdout. Scoping this to
    # console-writing modules was a Wave 4 heuristic from when C7 was about crashes;
    # under the English-and-ASCII ruling a module that never prints still owes ASCII.
    # Found by dogfooding: MCP server docstrings escaped both C7 and C8 entirely.
    if True:
        for const in _string_constants(tree):
            bad = sorted({c for c in const.value if ord(c) > 127})
            if not bad:
                continue
            line = getattr(const, "lineno", 0)
            if ("C4", line) in seen or ("C7", line) in seen:
                continue
            seen.add(("C7", line))
            findings.append(Finding(
                "C7", line,
                "non-ASCII string literal (F9 normalization debt): %s"
                % " ".join("U+%04X" % ord(c) for c in bad[:6])))

        # Comments too. C7 read only string constants, so accented section
        # headers - "CONTRATOS CANONICOS", "GRAFO ACICLICO DIRIGIDO" - sat in the
        # largest module in the repository while the gate reported clean. The
        # ruling is "English and ASCII everywhere"; a comment is everywhere.
        for i, raw in enumerate(source.splitlines(), 1):
            stripped = raw.strip()
            if not stripped.startswith("#"):
                continue
            bad = sorted({c for c in stripped if ord(c) > 127})
            if not bad or ("C4", i) in seen or ("C7", i) in seen:
                continue
            seen.add(("C7", i))
            findings.append(Finding(
                "C7", i,
                "non-ASCII comment (F9 normalization debt): %s"
                % " ".join("U+%04X" % ord(c) for c in bad[:6])))

    # --- C8 SPANISH PROSE ---------------------------------------------------
    # Applies to every module, not only console-writing ones: the standard is
    # about the repository's language, not about what reaches stdout.
    for const in _string_constants(tree):
        markers = spanish_markers(const.value)
        if len(markers) >= SPANISH_MIN_MARKERS:
            line = getattr(const, "lineno", 0)
            if ("C8", line) in seen:
                continue
            seen.add(("C8", line))
            findings.append(Finding(
                "C8", line,
                "Spanish prose (repo standard is English): %s"
                % ", ".join(sorted(markers)[:6])))
    for i, raw in enumerate(source.splitlines(), 1):
        stripped = raw.strip()
        if not stripped.startswith("#"):
            continue
        markers = spanish_markers(strip_quoted(stripped.lstrip("# ")))
        if len(markers) >= SPANISH_MIN_MARKERS and ("C8", i) not in seen:
            seen.add(("C8", i))
            findings.append(Finding(
                "C8", i, "Spanish comment (repo standard is English): %s"
                % ", ".join(sorted(markers)[:6])))

    # Annotations using PEP 585 / PEP 604 syntax.
    for node in ast.walk(tree):
        ann = getattr(node, "annotation", None) or getattr(node, "returns", None)
        if ann is None:
            continue
        for sub in ast.walk(ann):
            if isinstance(sub, ast.Subscript) and isinstance(sub.value, ast.Name) \
                    and sub.value.id in ("list", "dict", "tuple", "set", "type"):
                findings.append(Finding("C6", sub.lineno,
                                        "builtin generic %s[...] requires Python 3.9+"
                                        % sub.value.id))
            if isinstance(sub, ast.BinOp) and isinstance(sub.op, ast.BitOr):
                findings.append(Finding("C6", sub.lineno,
                                        "X | Y union syntax requires Python 3.10+"))

    for node in tree.body:
        if isinstance(node, ast.If):
            test = node.test
            if isinstance(test, ast.Compare) and isinstance(test.left, ast.Name) \
                    and test.left.id == "__name__":
                has_main_guard = True

    # Declared exemptions. A module may opt out of specific rules by defining
    #     SCRIPT_CONTRACT_EXEMPT = {"C3": "reason stated here"}
    # at module level. A reason is mandatory: an exemption without one is itself a
    # violation. Declared exemptions are preferred over special-casing inside this
    # linter, because they are visible in the file they apply to and reviewable in a
    # diff, rather than hidden in linter heuristics.
    exempt = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == "SCRIPT_CONTRACT_EXEMPT":
                try:
                    value = ast.literal_eval(node.value)
                except (ValueError, SyntaxError):
                    findings.append(Finding("C0", node.lineno,
                                            "SCRIPT_CONTRACT_EXEMPT must be a literal "
                                            "dict of {rule: reason}"))
                    continue
                if not isinstance(value, dict):
                    findings.append(Finding("C0", node.lineno,
                                            "SCRIPT_CONTRACT_EXEMPT must be a dict of "
                                            "{rule: reason}"))
                    continue
                for rule, reason in value.items():
                    if not isinstance(reason, str) or not reason.strip():
                        findings.append(Finding("C0", node.lineno,
                                                "exemption for %s has no stated reason"
                                                % rule))
                    else:
                        exempt[rule] = reason

    is_test = _is_test_file(path)
    meta = {"is_cli": has_main_guard and has_argparse and not is_test,
            "has_argparse": has_argparse,
            "has_main_guard": has_main_guard,
            "is_test": is_test,
            "exemptions": exempt}

    # C2/C3 apply to CLI entry points only. A test module's entry point is
    # unittest.main(), not argparse, so the CLI contract does not apply to it.
    if has_main_guard and not is_test:
        if not has_argparse:
            findings.append(Finding("C2", 0, "CLI entry point without argparse - "
                                             "--help is not available"))
        elif not has_json_flag:
            findings.append(Finding("C3", 0, "CLI entry point without a --json flag"))

    if exempt:
        kept = []
        for f in findings:
            if f.rule in exempt:
                notes.append("exempt %s: %s" % (f.rule, exempt[f.rule]))
            else:
                kept.append(f)
        findings = kept

    return findings, notes, meta


def expand_targets(targets):
    """Expand glob targets and reject missing ones.

    Returns (expanded, error). Under cmd and PowerShell the shell does not expand
    a glob, so the linter does it; a target that matches nothing is an error, not
    a silent zero-file run.
    """
    expanded = []
    for target in targets:
        if any(ch in target for ch in "*?["):
            matches = sorted(glob.glob(target))
            if not matches:
                return [], "target pattern matches nothing: %s" % target
            expanded.extend(matches)
        elif not os.path.exists(target):
            return [], "target does not exist: %s" % target
        else:
            expanded.append(target)
    return expanded, ""


def collect_files(targets):
    files = []
    for target in targets:
        if os.path.isdir(target):
            for root, dirs, names in os.walk(target):
                dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
                for name in sorted(names):
                    if name.endswith(".py"):
                        files.append(os.path.join(root, name))
        elif target.endswith(".py"):
            files.append(target)
    return sorted(set(files))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Lint Python scripts against the agentic-config-hub script "
                    "contract (stdlib-only, --help, --json, ASCII output, offline, "
                    "Python 3.8 syntax).")
    parser.add_argument("targets", nargs="+",
                        help="Files or directories to lint.")
    parser.add_argument("--json", action="store_true",
                        help="Emit machine-readable JSON instead of text.")
    parser.add_argument("--strict", action="store_true",
                        help="Exit 1 if any error-severity violation is found "
                             "(for CI gates).")
    parser.add_argument("--strict-warnings", action="store_true",
                        help="Also fail on warning-severity findings (C7).")
    parser.add_argument("--rule", action="append", metavar="ID",
                        help="Only report these rules (repeatable), e.g. --rule C4.")
    args = parser.parse_args(argv)

    for rule_id in args.rule or []:
        if rule_id not in KNOWN_RULES:
            sys.stderr.write("error: unknown rule id %r; known ids: %s\n"
                             % (rule_id, ", ".join(KNOWN_RULES)))
            return 2

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    targets, target_error = expand_targets(args.targets)
    if target_error:
        sys.stderr.write("error: %s\n" % target_error)
        return 2
    files = collect_files(targets)
    if not files:
        sys.stderr.write("error: no .py file found in the targets; "
                         "a run that checked nothing is not a pass\n")
        return 2
    empty_targets = [t for t in targets if not collect_files([t])]
    for target in empty_targets:
        sys.stderr.write("warning: target yields no .py file: %s\n" % target)

    results = []
    total = 0
    errors = 0
    warnings = 0
    by_rule = {}
    for path in files:
        findings, notes, meta = check_file(path, repo_root)
        if args.rule:
            findings = [f for f in findings if f.rule in args.rule]
        total += len(findings)
        file_errors = [f for f in findings if f.rule not in WARNING_RULES]
        errors += len(file_errors)
        warnings += len(findings) - len(file_errors)
        for f in findings:
            by_rule[f.rule] = by_rule.get(f.rule, 0) + 1
        rel = os.path.relpath(path, repo_root).replace("\\", "/")
        results.append({
            "file": rel,
            "passed": not file_errors,
            "errors": len(file_errors),
            "warnings": len(findings) - len(file_errors),
            "is_cli": meta.get("is_cli", False),
            "findings": [dict(f.as_dict(),
                              severity=("warning" if f.rule in WARNING_RULES
                                        else "error"))
                         for f in findings],
            "notes": notes,
        })

    passed = errors == 0 and not (args.strict_warnings
                                  and (warnings or empty_targets))
    if args.json:
        sys.stdout.write(json.dumps({
            "passed": passed,
            "files_checked": len(files),
            "empty_targets": empty_targets,
            "violations": total,
            "errors": errors,
            "warnings": warnings,
            "by_rule": by_rule,
            "results": results,
        }, indent=2) + "\n")
    else:
        sys.stdout.write("SCRIPT CONTRACT LINTER\n")
        sys.stdout.write("=" * 70 + "\n")
        for entry in results:
            if not entry["findings"]:
                sys.stdout.write("[PASS] %s\n" % entry["file"])
                continue
            tag = "[FAIL]" if entry["errors"] else "[WARN]"
            sys.stdout.write("%s %s\n" % (tag, entry["file"]))
            for f in entry["findings"]:
                where = (":%d" % f["line"]) if f["line"] else ""
                sys.stdout.write("       %-5s %s%s  %s\n" % (
                    f["severity"].upper()[:5], f["rule"], where, f["message"]))
        sys.stdout.write("=" * 70 + "\n")
        sys.stdout.write("Files: %d   Errors: %d   Warnings: %d\n"
                         % (len(files), errors, warnings))
        if by_rule:
            sys.stdout.write("By rule: %s\n" % ", ".join(
                "%s=%d" % (k, by_rule[k]) for k in sorted(by_rule)))
        sys.stdout.write("RESULT: %s\n" % ("PASS" if passed else "FAIL"))

    if (args.strict or args.strict_warnings) and not passed:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
