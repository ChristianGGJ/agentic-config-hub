#!/usr/bin/env python3
"""Harness parity check, rules P1 to P11 (design-toolchain.md section 3, control CTL-20).

The compiler turns each canonical agent source into a Claude Code file and an
Antigravity file. This tool checks that the two files, the compile report and the
host-lock templates still agree with the sources and the tables, and fails on drift.

Independence. The tool does not import agent_compiler.py: a check that reuses the code
it checks passes that code's bugs. It reads the sources, the outputs, the report and the
five mapping tables with its own minimal reader and re-derives every expectation itself.
Its one sibling import is schema_lite.py, the repository's validator, used for one
structural check: the report against scripts/harness/schemas/compile-report.schema.json.
As a second line (rule P2) it runs `agent_compiler.py --check` as a subprocess and fails
on any drift.

Rules (each failure names the agent, harness and field):

    P1  completeness: both outputs exist for every declared source; an output that
        carries the provenance comment has a declared source; hand-written agent
        files (no provenance comment) are outside the check
    P2  freshness: provenance hash, report hashes and `agent_compiler.py --check`
    P3  shared fields: name, description and the shared body agree in both outputs
    P4  field accounting (CTL-20): one disposition per source field and harness in
        the report, recomputed from the tables and the outputs, and every native
        field of an output traces back to a source field
    P5  tool equivalence: native tool names map back to the source tool classes; a
        class that tool-names.json declares absent on a harness is dropped from the
        expected set and the report entry must carry its W-TOOL-ABSENT warning
    P6  report coherence: role, tools, limits, isolation, maxTurns, launch lines
    P7  skills: every listed skill folder equals the report's skills record in both
        discovery folders (file set and sha256 per file); a file missing, differing
        or extra is drift (listed skills only)
    P8  retired artifacts absent (.gemini/compiled_subagents.json under the root)
    P9  role invariants on the outputs (read-only roles, gate keeper policy, extras
        that extras-allowed.json forbids as true for the role or session types)
    P10 template coherence (needs --templates): managed keys, bypass value "disable",
        and every red-line control row names a key or rule that exists in a template
        JSON, or says UNAVAILABLE
    P11 version floors (needs --profile): the profile tables equal version-floors.json,
        and every surface's engine_floor and set_by are recomputed from its mechanisms

Scope (D-32). Only declared sources are examined: --sources DIR (every .md file of
the folder) and --agent FILE, both repeatable, with no default. The hand-written
cs-*.md files of .claude/agents/ stay outside. The check does not pass vacuously: a
run that examined no agent fails with "no declared source examined".

Root. --root DIR is the folder that holds .claude/, .agents/ and the report, as in
agent_compiler.py (default: the repository root). A committed fixture set cannot
hold folders named .claude or .agents (Claude Code loads a nested .claude/skills
folder when a file in it is first read), so --stored-root DIR takes a compiled tree
stored under non-discoverable names (claude/, agents/, gemini/, and any other
folder as is), copies it to a temporary root with the dot names and checks that.

Fixture run (the run CI makes; see tests/fixtures/harness/):

    python scripts/harness_parity_check.py --sources tests/fixtures/harness/sources \\
        --skills-dir tests/fixtures/harness/skills \\
        --stored-root tests/fixtures/harness/compiled \\
        --templates tests/fixtures/harness/templates \\
        --floors tests/fixtures/harness/version-floors.json \\
        --profile claude-code=tests/fixtures/harness/profiles/claude-code.md \\
        --profile antigravity=tests/fixtures/harness/profiles/antigravity.md

Regenerate the stored tree after a deliberate compiler change by compiling the
fixture sources into a scratch root and copying .claude, .agents and scripts/ back
as claude/, agents/ and scripts/ (tests/test_harness_parity_check.py documents it).

Output: ASCII text, or with --json {"passed", "agents_checked", "failures",
"warnings"}. Exit status: 0 pass, 1 failure, 2 usage error. Rules P10 and P11 need
--templates and --profile: a rule that did not run fails, unless --allow-skip turns
it into a warning. Python 3.8+ standard library only, offline, deterministic.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import schema_lite  # noqa: E402

REPO_ROOT = os.path.dirname(HERE)
COMPILER = os.path.join(HERE, "agent_compiler.py")
DEFAULT_TABLES = os.path.join(HERE, "harness", "tables")
DEFAULT_FLOORS = os.path.join(HERE, "harness", "version-floors.json")
REPORT_REL = "scripts/harness/compile-report.json"
REPORT_SCHEMA_ID = "compile-report/1"
REPORT_SCHEMA_FILE = os.path.join(HERE, "harness", "schemas", "compile-report.schema.json")
PROVENANCE_PREFIX = "<!-- generated by agent_compiler.py 2 from "
RETIRED_ARTIFACTS = (".gemini/compiled_subagents.json",)

CLAUDE = "claude-code"
ANTIGRAVITY = "antigravity"
HARNESSES = (CLAUDE, ANTIGRAVITY)
AGENT_DIR = {CLAUDE: ".claude/agents", ANTIGRAVITY: ".agents/agents"}
SKILL_DIR = {CLAUDE: ".claude/skills", ANTIGRAVITY: ".agents/skills"}
EXTRAS_KEY = {CLAUDE: "claude", ANTIGRAVITY: "antigravity"}
ONLY_HARNESS = {"claude": CLAUDE, "antigravity": ANTIGRAVITY}
STORED_NAMES = {"claude": ".claude", "agents": ".agents", "gemini": ".gemini"}
PROFILE_GROUPS = {"claude-code": ("claude-code",), "antigravity": ("antigravity-app", "agy")}

CLASSES = ("read", "search", "edit", "write", "shell", "web_read", "web_write",
           "agent_spawn", "ask_user", "internal")
READ_ONLY_FORBIDDEN = ("edit", "write", "shell", "web_write", "agent_spawn")
ROLES = ("discovery", "implementation", "audit", "gate_keeper", "orchestrator")
SESSIONS = ("supervised", "unattended", "gate")
TIERS = ("fast", "standard", "deep")
TABLE_FILES = ("tool-names", "tier-map", "role-rules", "extras-allowed", "launch-profiles")
RED_LINES = ("CTL-01", "CTL-02", "CTL-03", "CTL-04", "CTL-05")
RULE_ORDER = dict([("INPUT", 0)] + [("P%d" % n, n) for n in range(1, 12)])
SKILL_SKIP_DIRS = ("__pycache__", ".git")
SKILL_SKIP_FILES = (".DS_Store", "Thumbs.db")


# --- output and small helpers --------------------------------------------------------

def _asc(text):
    return str(text).encode("ascii", "backslashreplace").decode("ascii")


def _out(text=""):
    sys.stdout.write(_asc(text) + "\n")


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _canon(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True)


def _val(value):
    return value if isinstance(value, str) else _canon(value)


def _num(value):
    if isinstance(value, float):
        return str(int(value)) if value == int(value) else repr(value)
    return str(value)


def _show(text, limit=60):
    shown = ascii(text[:limit])
    return shown + "..." if len(text) > limit else shown


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class InputProblem(Exception):
    """A declared input cannot be read or has a shape the check cannot use."""


class Result(object):
    """Failures, warnings and the number of agents examined."""

    def __init__(self):
        self.failures = []
        self.warnings = []
        self.agents_checked = 0

    def fail(self, rule, agent="", harness="", field="", expected="", actual=""):
        self.failures.append({"rule": rule, "agent": agent, "harness": harness,
                              "field": field, "expected": _val(expected),
                              "actual": _val(actual)})

    def warn(self, text):
        self.warnings.append(text)

    def passed(self):
        return not self.failures and self.agents_checked > 0

    def as_dict(self):
        ordered = sorted(self.failures, key=lambda item: (
            RULE_ORDER.get(item["rule"], 99), item["agent"], item["harness"],
            item["field"], item["expected"], item["actual"]))
        return {"passed": self.passed(), "agents_checked": self.agents_checked,
                "failures": ordered, "warnings": list(self.warnings)}


# --- the frontmatter subset, read independently of the compiler -----------------------

_NON_ASCII = re.compile(rb"[\x80-\xff]")
_KEY_LINE = re.compile(r"([A-Za-z_][A-Za-z0-9_-]*): (.*)\Z")
_INT = re.compile(r"-?(0|[1-9][0-9]*)\Z")
_ONLY_OPEN = re.compile(r"<!-- only:([A-Za-z]+) -->\Z")
_ONLY_CLOSE = "<!-- /only -->"
_PROV_HASH = re.compile(r" sha256:([0-9a-f]{64}); do not edit -->\Z")


def _no_constants(name):
    raise ValueError("the constant %s is not allowed" % name)


def _no_duplicates(pairs):
    found = {}
    for key, value in pairs:
        if key in found:
            raise ValueError("duplicate key %s" % key)
        found[key] = value
    return found


def load_json_text(text):
    return json.loads(text, parse_constant=_no_constants, object_pairs_hook=_no_duplicates)


def load_json_file(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    return load_json_text(raw.decode("utf-8-sig"))


def parse_value(text):
    """One frontmatter value: JSON, with bare scalars limited to true, false, null, integers."""
    if text in ("true", "false", "null") or _INT.match(text) or text[:1] in ('"', "[", "{"):
        return load_json_text(text)
    raise ValueError("a bare scalar outside the subset")


def parse_frontmatter(lines, first_line):
    values = {}
    for offset, line in enumerate(lines):
        number = first_line + offset
        match = _KEY_LINE.match(line)
        if not match:
            raise ValueError("line %d is not a 'key: value' line" % number)
        key, text = match.group(1), match.group(2).strip()
        if text == "":
            raise ValueError("line %d: key %s has an empty value" % (number, key))
        if key in values:
            raise ValueError("line %d: duplicate key %s" % (number, key))
        try:
            values[key] = parse_value(text)
        except ValueError as exc:
            raise ValueError("line %d: %s" % (number, exc))
    return values


def split_document(text):
    """Return (frontmatter lines, the lines after the closing fence)."""
    lines = text.split("\n")
    if lines[0] != "---":
        raise ValueError("the file does not start with a --- fence")
    for index in range(1, len(lines)):
        if lines[index] == "---":
            return lines[1:index], lines[index + 1:]
    raise ValueError("the frontmatter is not closed")


def split_sections(body):
    """Split a body into (harness or None, lines) segments around only blocks."""
    segments = []
    current = []
    open_harness = None
    for line in body.split("\n"):
        stripped = line.strip()
        marker = _ONLY_OPEN.match(stripped)
        if marker:
            if open_harness is not None:
                raise ValueError("an only block opens inside another one")
            name = marker.group(1)
            if name not in ONLY_HARNESS:
                raise ValueError("unknown harness %s in an only marker" % name)
            segments.append((None, current))
            current = []
            open_harness = ONLY_HARNESS[name]
        elif stripped == _ONLY_CLOSE:
            if open_harness is None:
                raise ValueError("a closing only marker without an opening one")
            segments.append((open_harness, current))
            current = []
            open_harness = None
        else:
            current.append(line)
    if open_harness is not None:
        raise ValueError("an only block is never closed")
    segments.append((None, current))
    return segments


def render_body(segments, harness):
    """The body a harness file must carry: shared segments plus its own only blocks."""
    lines = []
    for owner, part in segments:
        if owner is None or owner == harness:
            lines.extend(part)
    text = "\n".join(lines)
    return text if text == "" or text.endswith("\n") else text + "\n"


def shared_lines(body, segments, harness):
    """The lines of an output body that lie outside the declared harness sections."""
    lines = body.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    shared = []
    position = 0
    for owner, part in segments:
        if owner is not None and owner != harness:
            continue
        chunk = lines[position:position + len(part)]
        position += len(part)
        if owner is None:
            shared.extend(chunk)
    shared.extend(lines[position:])
    return shared


def first_difference(left, right):
    """1-based index of the first differing item of two lists, or 0 when equal."""
    for index in range(min(len(left), len(right))):
        if left[index] != right[index]:
            return index + 1
    return 0 if len(left) == len(right) else min(len(left), len(right)) + 1


# --- sources and outputs ---------------------------------------------------------------

class Holder(object):
    """Plain attribute holder for a parsed source or output."""


def read_source(path):
    """Read one canonical source with this tool's own reader, or raise InputProblem."""
    stem = os.path.splitext(os.path.basename(path))[0]
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise InputProblem("cannot read the source: %s" % (exc.strerror or exc))
    found = _NON_ASCII.search(raw)
    if found:
        raise InputProblem("non-ASCII byte at offset %d (the repository is English and "
                           "ASCII)" % found.start())
    text = raw.decode("ascii").replace("\r\n", "\n")
    if "\r" in text:
        raise InputProblem("a bare carriage return in the source")
    src = Holder()
    src.path = path
    src.stem = stem
    src.sha = _sha(text.encode("ascii"))
    try:
        fm_lines, rest = split_document(text)
        src.fm = parse_frontmatter(fm_lines, 2)
        src.body = "\n".join(rest)
        src.segments = split_sections(src.body)
    except ValueError as exc:
        raise InputProblem("source outside the frontmatter subset: %s" % exc)
    _shape(src)
    return src


def _shape(src):
    fm = src.fm

    def bad(message):
        raise InputProblem("source field %s" % message)

    name = fm.get("name")
    if not (isinstance(name, str) and re.match(r"[a-z0-9-]+\Z", name)):
        bad("name must be lowercase letters, digits and hyphens")
    if name != src.stem:
        bad("name %s must equal the file stem %s" % (name, src.stem))
    description = fm.get("description")
    if not (isinstance(description, str) and description.strip()):
        bad("description must be a non-empty string")
    if fm.get("role") not in ROLES:
        bad("role must be one of %s" % ", ".join(ROLES))
    sessions = fm.get("session_types")
    if not (isinstance(sessions, list) and sessions
            and all(item in SESSIONS for item in sessions)):
        bad("session_types must list supervised, unattended or gate")
    tools = fm.get("tools")
    if not (isinstance(tools, list) and all(isinstance(item, str) for item in tools)):
        bad("tools must be a list of tool classes")
    if fm.get("model_tier") not in TIERS:
        bad("model_tier must be fast, standard or deep")
    limits = fm.get("limits")
    if not isinstance(limits, dict):
        bad("limits must be an object")
    turns = limits.get("max_turns")
    if isinstance(turns, bool) or not isinstance(turns, int) or turns < 1:
        bad("limits.max_turns must be a positive integer")
    budget = limits.get("budget", {})
    if not isinstance(budget, dict):
        bad("limits.budget must be an object")
    for key in ("usd", "seconds"):
        if key in budget and not _is_number(budget[key]):
            bad("limits.budget.%s must be a number" % key)
    if not isinstance(fm.get("domain"), str):
        bad("domain must be a string")
    if "skills" in fm and not (isinstance(fm["skills"], list)
                               and all(isinstance(item, str) for item in fm["skills"])):
        bad("skills must be a list of strings")
    if fm.get("isolation", "none") not in ("worktree", "none"):
        bad("isolation must be worktree or none")
    extras = fm.get("extras", {})
    if not (isinstance(extras, dict) and set(extras) <= set(("claude", "antigravity"))
            and all(isinstance(item, dict) for item in extras.values())):
        bad("extras must be an object with claude and antigravity objects")
    src.name = name
    src.description = description
    src.role = fm["role"]
    src.session_types = list(sessions)
    src.tools = list(tools)
    src.tier = fm["model_tier"]
    src.limits = limits
    src.max_turns = turns
    src.usd = budget.get("usd")
    src.seconds = budget.get("seconds")
    src.isolation = fm.get("isolation", "none")
    src.has_skills = "skills" in fm
    src.skill_names = [item[len("skills/"):] if item.startswith("skills/") else item
                       for item in fm.get("skills", [])]
    src.extras = {"claude": dict(extras.get("claude", {})),
                  "antigravity": dict(extras.get("antigravity", {}))}
    if "unattended" in src.session_types and src.usd is None:
        bad("limits.budget.usd is required when the agent lists unattended (D-26)")


def read_output(path):
    """Read one compiled agent file with this tool's own reader, or raise InputProblem."""
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        raise InputProblem("the file is not ASCII")
    text = text.replace("\r\n", "\n")
    try:
        fm_lines, rest = split_document(text)
        fm = parse_frontmatter(fm_lines, 2)
    except ValueError as exc:
        raise InputProblem("not a compiler output: %s" % exc)
    if not rest or not rest[0].startswith(PROVENANCE_PREFIX):
        raise InputProblem("not a compiler output: no provenance comment after the "
                           "frontmatter")
    out = Holder()
    out.path = path
    out.fm = fm
    out.body = "\n".join(rest[1:])
    out.sha = _sha(text.encode("ascii"))
    found = _PROV_HASH.search(rest[0])
    out.source_sha = found.group(1) if found else None
    return out


def has_provenance(raw):
    """True when the bytes are a document whose first body line is the provenance comment."""
    lines = raw.replace(b"\r\n", b"\n").decode("latin-1").split("\n")
    if not lines or lines[0] != "---":
        return False
    for index in range(1, len(lines)):
        if lines[index] == "---":
            return index + 1 < len(lines) and lines[index + 1].startswith(PROVENANCE_PREFIX)
    return False


# --- the mapping tables, read independently of the compiler ----------------------------

class Tables(object):
    """The five mapping tables as this tool uses them."""


def load_tables(directory):
    docs = {}
    for name in TABLE_FILES:
        path = os.path.join(directory, name + ".json")
        try:
            docs[name] = load_json_file(path)
        except (OSError, ValueError) as exc:
            raise InputProblem("table %s.json: %s" % (name, getattr(exc, "strerror", None) or exc))
    tables = Tables()
    try:
        names = docs["tool-names"]
        tables.names = {}
        tables.denied = {}
        tables.absent = {}
        tables.mcp_format = {}
        for harness in HARNESSES:
            tables.names[harness] = {}
            tables.denied[harness] = {}
            tables.absent[harness] = {}
            for cls in CLASSES:
                entry = names["harnesses"][harness][cls]
                tables.names[harness][cls] = list(entry["names"])
                tables.denied[harness][cls] = list(entry.get("denied_extra", []))
                tables.absent[harness][cls] = entry.get("absent") is True and not entry["names"]
            tables.mcp_format[harness] = names["mcp"][harness]["name_format"]
        tables.mcp_read_only = list(names["mcp_read_only"])
        tables.tiers = {}
        for harness in HARNESSES:
            tables.tiers[harness] = dict(
                (tier, spec["value"])
                for tier, spec in docs["tier-map"]["harnesses"][harness].items())
        tables.roles = docs["role-rules"]["roles"]
        for role in ROLES:
            rule = tables.roles[role]
            rule["command_policy"], rule["read_only"], rule["command_policy_allowed"]
        tables.launch = docs["launch-profiles"]["harnesses"]
        for harness in HARNESSES:
            spec = tables.launch[harness]["unattended"]
            spec["offered"]
            for session in ("supervised", "gate"):
                tables.launch[harness][session]["text"]
        tables.extras = docs["extras-allowed"]["harnesses"]
    except (KeyError, TypeError, AttributeError) as exc:
        raise InputProblem("a mapping table has an unexpected shape (%s)" % _asc(exc))
    return tables


def mcp_native(tables, harness, cls):
    """Native name of an mcp:<server>:<tool> class, or None when no format is verified."""
    fmt = tables.mcp_format[harness]
    if fmt is None:
        return None
    _, server, tool = cls.split(":", 2)
    return fmt.replace("{server}", server).replace("{tool}", tool)


def native_set(tables, harness, classes):
    """Granted native names of the tool classes."""
    names = []
    for cls in classes:
        if cls.startswith("mcp:"):
            native = mcp_native(tables, harness, cls)
            if native:
                names.append(native)
        else:
            names.extend(tables.names[harness].get(cls, []))
    return names


def forbidden_names(tables, harness):
    """Every native name of the write-capable classes, denied extras included (CTL-08)."""
    found = set()
    for cls in READ_ONLY_FORBIDDEN:
        found.update(tables.names[harness][cls])
        found.update(tables.denied[harness][cls])
    return sorted(found)


def reverse_map(tables, harness, classes):
    """Native name to tool class, for the granted names and the source's MCP classes."""
    reverse = {}
    for cls in CLASSES:
        for name in tables.names[harness][cls]:
            reverse[name] = cls
    for cls in classes:
        if cls.startswith("mcp:"):
            native = mcp_native(tables, harness, cls)
            if native:
                reverse[native] = cls
    return reverse


def mcp_class(tables, harness, name):
    """The mcp:<server>:<tool> class of a native name, or None when it is not an MCP name."""
    fmt = tables.mcp_format[harness]
    if fmt is None:
        return None
    pattern = re.escape(fmt).replace(re.escape("{server}"), "(?P<server>[A-Za-z0-9_.-]+?)")
    pattern = pattern.replace(re.escape("{tool}"), "(?P<tool>[A-Za-z0-9_.-]+)")
    found = re.match(pattern + r"\Z", name)
    if not found:
        return None
    return "mcp:%s:%s" % (found.group("server"), found.group("tool"))


def effective_policy(src, tables):
    rule = tables.roles[src.role]
    return src.extras["antigravity"].get("commandExecutionPolicy", rule["command_policy"])


# --- the accounting of design 2.2 and 2.3, re-derived -----------------------------------

def account(src, tables, harness):
    """Return (dispositions, native fields, keys that must be absent) for one harness.

    Each is a dict keyed by the canonical field name (limits.max_turns, session_types.gate,
    extras.claude.effort and so on). A native field is (key, expected value, mode) with
    mode eq (equal), set (same members) or list (same order).
    """
    claude = harness == CLAUDE
    rule = tables.roles[src.role]
    disp = {}
    natives = {}
    gone = {}

    def put(field, disposition, native=(), absent=()):
        disp[field] = disposition
        natives[field] = list(native)
        gone[field] = list(absent)

    put("name", "mapped:name", [("name", src.name, "eq")])
    put("description", "mapped:description", [("description", src.description, "eq")])
    put("body", "mapped:body")
    put("domain", "recorded:report")
    tool_names = native_set(tables, harness, src.tools)
    if claude:
        if rule["read_only"]:
            denied = forbidden_names(tables, CLAUDE)
            put("role", "mapped:disallowedTools", [("disallowedTools", denied, "set")])
            put("tools", "mapped:tools+disallowedTools",
                [("tools", tool_names, "set"), ("disallowedTools", denied, "set")])
        else:
            put("role", "recorded:report", absent=["disallowedTools"])
            put("tools", "mapped:tools", [("tools", tool_names, "set")])
    else:
        put("role", "mapped:commandExecutionPolicy",
            [("commandExecutionPolicy", effective_policy(src, tables), "eq")])
        put("tools", "mapped:tools", [("tools", tool_names, "set")])
    mapping = tables.tiers[harness]
    if src.tier not in mapping:
        raise InputProblem("model tier %s is not in tier-map.json for %s" % (src.tier, harness))
    value = mapping[src.tier]
    shared = sorted(tier for tier in mapping if tier != src.tier and mapping[tier] == value)
    put("model_tier", ("collapsed:" + value) if shared else "mapped:model",
        [("model", value, "eq")])
    if claude:
        put("limits.max_turns", "mapped:maxTurns", [("maxTurns", src.max_turns, "eq")])
    else:
        put("limits.max_turns", "recorded:human-gate", absent=["maxTurns"])
    if src.usd is not None:
        launched = claude and "unattended" in src.session_types
        put("limits.budget.usd", "launch-line" if launched else "recorded:human-gate")
    if src.seconds is not None:
        put("limits.budget.seconds", "recorded:human-gate")
    if src.has_skills:
        put("skills", "mapped:skills", [("skills", src.skill_names, "list")])
    if src.isolation == "worktree":
        if claude:
            put("isolation", "mapped:isolation", [("isolation", "worktree", "eq")])
        else:
            put("isolation", "recorded:human-gate", absent=["isolation"])
    else:
        put("isolation", "mapped:none", absent=["isolation"])
    spec = tables.launch[harness]["unattended"]
    for session in src.session_types:
        if session == "unattended" and not spec["offered"]:
            put("session_types.unattended", "not-offered:%s" % spec.get("reason", ""))
        else:
            put("session_types." + session, "launch-line")
    for key in sorted(src.extras[EXTRAS_KEY[harness]]):
        put("extras.%s.%s" % (EXTRAS_KEY[harness], key), "harness-only:" + key,
            [(key, src.extras[EXTRAS_KEY[harness]][key], "eq")])
    return disp, natives, gone


def native_problems(out, natives, gone):
    """Compare the native fields an output carries with the expected ones."""
    problems = []
    for key, value, mode in natives:
        if key not in out.fm:
            problems.append((key, _canon(value), "absent"))
            continue
        got = out.fm[key]
        if mode == "set":
            ok = isinstance(got, list) and _canon(sorted(got, key=_canon)) == \
                _canon(sorted(value, key=_canon))
        else:
            ok = _canon(got) == _canon(value)
        if not ok:
            problems.append((key, _canon(value), _canon(got)))
    for key in gone:
        if key in out.fm:
            problems.append((key, "absent (this harness does not carry it)", _canon(out.fm[key])))
    return problems


def expected_launch(src, tables, harness):
    """The launch entry of every session type the source lists (design 2.2)."""
    profile = tables.launch[harness]
    want = {}
    for session in SESSIONS:
        if session not in src.session_types:
            continue
        if session == "unattended":
            spec = profile["unattended"]
            if spec["offered"]:
                mode = spec.get("permission_mode_by_role", {}).get(src.role)
                if mode is None:
                    raise InputProblem("launch-profiles.json has no permission mode for "
                                       "role %s" % src.role)
                line = spec["line"]
                for token, value in (("{name}", src.name), ("{permission_mode}", mode),
                                     ("{max_turns}", _num(src.max_turns)),
                                     ("{usd}", _num(src.usd))):
                    line = line.replace(token, value)
                want[session] = line
            else:
                want[session] = "not-offered:%s" % spec.get("reason", "")
        else:
            want[session] = profile[session]["text"]
    return want


def has_flag(line, flag, value):
    tokens = line.split()
    return any(tokens[i] == flag and tokens[i + 1] == value for i in range(len(tokens) - 1))


# --- the compiler as a second line ---------------------------------------------------------

def run_compiler_check(opts, root, tables_dir, report_path, skills_dir):
    """Run agent_compiler.py --check --json; return (parsed result or None, problem text)."""
    command = [sys.executable, COMPILER, "--check", "--json", "--root", root,
               "--tables", tables_dir, "--report", report_path]
    if skills_dir:
        command += ["--skills-dir", skills_dir]
    for directory in opts.sources:
        command += ["--sources", directory]
    if opts.sources:
        command.append("--all")
    for item in opts.agent:
        command += ["--agent", item]
    environment = dict(os.environ)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        process = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 env=environment, timeout=300)
    except (OSError, subprocess.SubprocessError) as exc:
        return None, "the compiler check could not run: %s" % _asc(exc)
    try:
        data = json.loads(process.stdout.decode("utf-8", "replace"))
    except ValueError:
        detail = process.stderr.decode("utf-8", "replace").strip()[:200]
        return None, "the compiler check printed no JSON (exit %s): %s" % (
            process.returncode, detail)
    return data, ""


# --- the rules ------------------------------------------------------------------------------

class Examiner(object):
    """Holds the root, the tables and the result while the rules run."""

    def __init__(self, root, tables, result):
        self.root = root
        self.tables = tables
        self.result = result
        self.claimed = set()
        self.claimed_prefixes = []
        self.skill_records = None

    def path(self, rel):
        return os.path.join(self.root, *rel.split("/"))

    def rel_output(self, harness, name):
        return "%s/%s.md" % (AGENT_DIR[harness], name)


def rule_p1(ex, sources, declared_names):
    for src in sources:
        for harness in HARNESSES:
            rel = ex.rel_output(harness, src.name)
            if not os.path.isfile(ex.path(rel)):
                ex.result.fail("P1", src.name, harness, rel,
                               "an output for the declared source", "missing")
                ex.claimed.add(rel)
    for harness in HARNESSES:
        folder = ex.path(AGENT_DIR[harness])
        if not os.path.isdir(folder):
            continue
        for fname in sorted(os.listdir(folder)):
            full = os.path.join(folder, fname)
            if not fname.lower().endswith(".md") or not os.path.isfile(full):
                continue
            stem = fname[:-3]
            if stem in declared_names:
                continue
            with open(full, "rb") as handle:
                raw = handle.read()
            if has_provenance(raw):
                ex.result.fail("P1", stem, harness, "%s/%s" % (AGENT_DIR[harness], fname),
                               "a declared source for this output",
                               "orphan: it carries the provenance comment and no source "
                               "declares it")


def load_outputs(ex, src):
    """Parse both outputs of a source; unreadable ones fail P2 and are left out."""
    found = {}
    for harness in HARNESSES:
        rel = ex.rel_output(harness, src.name)
        full = ex.path(rel)
        if not os.path.isfile(full):
            continue
        try:
            found[harness] = read_output(full)
        except (OSError, InputProblem) as exc:
            ex.result.fail("P2", src.name, harness, rel, "a readable compiler output",
                           getattr(exc, "strerror", None) or str(exc))
    return found


def rule_p2_hashes(ex, src, outs, entry):
    """Freshness read from hashes: provenance and report against the real files."""
    for harness, out in sorted(outs.items()):
        rel = ex.rel_output(harness, src.name)
        if out.source_sha != src.sha:
            ex.result.fail("P2", src.name, harness, rel + " provenance sha256",
                           src.sha, out.source_sha or "absent")
    if entry is None:
        return
    if entry.get("source_sha256") != src.sha:
        ex.result.fail("P2", src.name, "", "report.source_sha256", src.sha,
                       entry.get("source_sha256", "absent"))
    body_sha = _sha(src.body.encode("ascii"))
    if entry.get("body_sha256") != body_sha:
        ex.result.fail("P2", src.name, "", "report.body_sha256", body_sha,
                       entry.get("body_sha256", "absent"))
    recorded = entry.get("outputs") if isinstance(entry.get("outputs"), dict) else {}
    for harness, out in sorted(outs.items()):
        item = recorded.get(harness)
        rel = ex.rel_output(harness, src.name)
        if not isinstance(item, dict):
            ex.result.fail("P2", src.name, harness, "report.outputs." + harness,
                           "the output path and hash", "absent")
            continue
        if item.get("path") != rel:
            ex.result.fail("P2", src.name, harness, "report.outputs.%s.path" % harness,
                           rel, item.get("path", "absent"))
        if item.get("sha256") != out.sha:
            ex.result.fail("P2", src.name, harness, "report.outputs.%s.sha256" % harness,
                           out.sha, item.get("sha256", "absent"))


def harness_of(rel):
    if rel.startswith(".claude/"):
        return CLAUDE
    if rel.startswith(".agents/"):
        return ANTIGRAVITY
    return ""


def rule_p2_compiler(ex, data, problem, report_rel, report_found):
    """Map the drift, the stale files and the errors of agent_compiler.py --check to P2."""
    if data is None:
        ex.result.fail("P2", "", "", "agent_compiler.py --check", "a readable check result",
                       problem)
        return
    for error in data.get("errors", []):
        if error.get("code") == "E-SKILL-MISSING":
            continue
        ex.result.fail("P2", error.get("agent", ""), error.get("harness", ""),
                       error.get("path", ""), "a clean compile of the declared source",
                       "%s: %s" % (error.get("code", "?"), error.get("message", "")))
    drift = list(data.get("drift", []))
    drift.extend({"path": rel, "state": "extra"} for rel in data.get("stale", []))
    for item in drift:
        rel = item.get("path", "")
        if rel in ex.claimed or (item.get("state") == "missing" and any(
                rel.startswith(prefix) for prefix in ex.claimed_prefixes)):
            continue
        if rel.replace("\\", "/").endswith("compile-report.json"):
            if item.get("state") == "missing" or not report_found:
                continue
            agent, harness, field = "", "", "compile report"
        else:
            harness = harness_of(rel)
            agent = ""
            if "/agents/" in rel:
                agent = os.path.splitext(os.path.basename(rel))[0]
            field = rel
        actual = item.get("state", "differs")
        if "first_difference_line" in item:
            actual += " (first difference at line %d)" % item["first_difference_line"]
        ex.result.fail("P2", agent, harness, field, "equal to a fresh compile", actual)


def rule_p3(ex, src, outs):
    claude, antigravity = outs[CLAUDE], outs[ANTIGRAVITY]
    for key in ("name", "description"):
        left, right = claude.fm.get(key, "absent"), antigravity.fm.get(key, "absent")
        if _canon(left) != _canon(right):
            ex.result.fail("P3", src.name, "", key, "claude-code: " + _val(left),
                           "antigravity: " + _val(right))
    left = shared_lines(claude.body, src.segments, CLAUDE)
    right = shared_lines(antigravity.body, src.segments, ANTIGRAVITY)
    line = first_difference(left, right)
    if line:
        def at(lines):
            return _show(lines[line - 1]) if line <= len(lines) else "(end of the body)"
        ex.result.fail("P3", src.name, "", "body (outside harness sections)",
                       "claude-code line %d: %s" % (line, at(left)),
                       "antigravity line %d: %s" % (line, at(right)))


def rule_p4(ex, src, outs, entry):
    fields = entry.get("fields")
    if not isinstance(fields, dict):
        ex.result.fail("P4", src.name, "", "fields", "one disposition per source field "
                       "and harness", "the report entry has no field table")
        return
    expected_pairs = set()
    for harness in HARNESSES:
        out = outs.get(harness)
        disp, natives, gone = account(src, ex.tables, harness)
        for field in sorted(disp):
            expected_pairs.add((field, harness))
            want = disp[field]
            reported = fields.get(field)
            have = reported.get(harness) if isinstance(reported, dict) else None
            problems = []
            if out is not None:
                problems = native_problems(out, natives[field], gone[field])
                if field == "body":
                    wanted = render_body(src.segments, harness)
                    if out.body != wanted:
                        line = first_difference(out.body.split("\n"), wanted.split("\n"))
                        problems.append(("body", "the source body for this harness",
                                         "differs at line %d" % line))
            if have is None:
                carried = (bool(natives[field]) or field == "body") and not problems
                if carried:
                    note = "no disposition in the report (the output carries the field)"
                else:
                    note = ("dropped silently: no disposition in the report and no "
                            "native field in the output")
                ex.result.fail("P4", src.name, harness, field, want, note)
            elif have != want:
                ex.result.fail("P4", src.name, harness, field, want, have)
            for key, expected, actual in problems:
                ex.result.fail("P4", src.name, harness, field,
                               "%s: native field %s = %s" % (want, key, expected),
                               "native field %s is %s" % (key, actual))
        if out is None:
            continue
        allowed = set()
        absent = set()
        for field in disp:
            allowed.update(key for key, _, _ in natives[field])
            absent.update(gone[field])
        for key in sorted(out.fm):
            if key not in allowed and key not in absent:
                ex.result.fail("P4", src.name, harness, key,
                               "no native field (no source field maps to it)", out.fm[key])
    for field in sorted(fields):
        reported = fields[field]
        if not isinstance(reported, dict):
            ex.result.fail("P4", src.name, "", field, "one disposition per harness",
                           reported)
            continue
        for harness in sorted(reported):
            if (field, harness) not in expected_pairs:
                ex.result.fail("P4", src.name, harness, field,
                               "no entry (the source has no such field for this harness)",
                               reported[harness])


def is_absent(tables, harness, cls):
    """True when tool-names.json declares the class absent on the harness (no such tool)."""
    return bool(tables.absent[harness].get(cls))


def rule_p5(ex, src, outs, entry):
    for harness in HARNESSES:
        if harness not in outs:
            continue
        absent = [cls for cls in src.tools
                  if not cls.startswith("mcp:") and is_absent(ex.tables, harness, cls)]
        names = outs[harness].fm.get("tools")
        if not isinstance(names, list):
            ex.result.fail("P5", src.name, harness, "tools", "a list of native tool names",
                           "absent or not a list")
            continue
        reverse = reverse_map(ex.tables, harness, src.tools)
        got = set()
        for name in names:
            cls = reverse.get(name) if isinstance(name, str) else None
            if cls is None:
                ex.result.fail("P5", src.name, harness, "tools",
                               "a native name that tool-names.json maps to a class", name)
            else:
                got.add(cls)
        want = set(src.tools) - set(absent)
        for cls in sorted(got - want):
            ex.result.fail("P5", src.name, harness, "tools",
                           "no %s tool (the source does not list it)" % cls, "present")
        for cls in sorted(want - got):
            ex.result.fail("P5", src.name, harness, "tools",
                           "tool class %s from the source" % cls, "missing")
        warnings = entry.get("warnings") if isinstance(entry, dict) \
            and isinstance(entry.get("warnings"), list) else None
        if warnings is None:
            continue
        for cls in absent:
            if not any(isinstance(item, dict) and item.get("code") == "W-TOOL-ABSENT"
                       and item.get("harness") == harness
                       and item.get("field") == "tools." + cls for item in warnings):
                ex.result.fail("P5", src.name, harness, "warnings",
                               "W-TOOL-ABSENT for tools.%s (the class is absent on %s)"
                               % (cls, harness), "missing")


def rule_p6(ex, src, outs, entry):
    for key, want in (("role", src.role), ("tools", src.tools), ("limits", src.limits),
                      ("isolation", src.isolation)):
        if _canon(entry.get(key, "absent")) != _canon(want):
            ex.result.fail("P6", src.name, "", key, want, entry.get(key, "absent"))
    if CLAUDE in outs:
        got = outs[CLAUDE].fm.get("maxTurns", "absent")
        if _canon(got) != _canon(src.max_turns):
            ex.result.fail("P6", src.name, CLAUDE, "maxTurns", src.max_turns, got)
    launch = entry.get("launch")
    for harness in HARNESSES:
        lines = launch.get(harness) if isinstance(launch, dict) else None
        if not isinstance(lines, dict):
            ex.result.fail("P6", src.name, harness, "launch." + harness,
                           "launch lines for the listed session types", "absent")
            continue
        want = expected_launch(src, ex.tables, harness)
        for session in SESSIONS:
            field = "launch.%s.%s" % (harness, session)
            if session in want:
                if lines.get(session) != want[session]:
                    ex.result.fail("P6", src.name, harness, field, want[session],
                                   lines.get(session, "absent"))
            elif session in lines:
                ex.result.fail("P6", src.name, harness, field,
                               "no entry (the source does not list this session type)",
                               lines[session])
        spec = ex.tables.launch[harness]["unattended"]
        line = lines.get("unattended")
        if "unattended" in want and spec["offered"] and isinstance(line, str):
            if not has_flag(line, "--max-turns", _num(src.max_turns)):
                ex.result.fail("P6", src.name, harness, "launch.%s.unattended" % harness,
                               "--max-turns %s" % _num(src.max_turns), line)
            if not has_flag(line, "--max-budget-usd", _num(src.usd)):
                ex.result.fail("P6", src.name, harness, "launch.%s.unattended" % harness,
                               "--max-budget-usd %s" % _num(src.usd), line)


def _norm(data):
    """A text file with CRLF read as LF; a binary file (a NUL byte) exactly as it is."""
    if b"\x00" in data:
        return data
    return data.replace(b"\r\n", b"\n")


def _sha_forms(data):
    """Every sha256 a registered file may carry: normalised, raw, and its CRLF form."""
    norm = _norm(data)
    forms = set([_sha(norm), _sha(data)])
    if b"\x00" not in data:
        forms.add(_sha(norm.replace(b"\n", b"\r\n")))
    return forms


def list_skill_folder(folder, forms=None):
    """sha256 of every registered file under a skill folder, as {relative path: sha256}.

    The hash is the compiler's: CRLF read as LF, a binary file as it is. When forms is a
    dict it receives {relative path: every sha256 the file may carry}.
    """
    found = {}
    if not os.path.isdir(folder):
        return found
    for base, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d not in SKILL_SKIP_DIRS
                         and not os.path.islink(os.path.join(base, d)))
        for name in sorted(files):
            full = os.path.join(base, name)
            if name.endswith(".pyc") or name in SKILL_SKIP_FILES or os.path.islink(full):
                continue
            try:
                with open(full, "rb") as handle:
                    data = handle.read()
            except OSError:
                continue
            rel = os.path.relpath(full, folder).replace(os.sep, "/")
            found[rel] = _sha(_norm(data))
            if forms is not None:
                forms[rel] = _sha_forms(data)
    return found


def rule_p7(ex, src):
    """Each listed skill folder equals the report's record: files and sha256 per file."""
    for skill in src.skill_names:
        for harness in HARNESSES:
            folder = "%s/%s" % (SKILL_DIR[harness], skill)
            what = "skill %s registered in the discovery folder" % skill
            if not os.path.isdir(ex.path(folder)):
                ex.result.fail("P7", src.name, harness, folder + "/SKILL.md", what,
                               "missing folder")
                ex.claimed.add(folder + "/SKILL.md")
                ex.claimed_prefixes.append(folder + "/")
                continue
            forms = {}
            actual = list_skill_folder(ex.path(folder), forms)
            record = None
            if ex.skill_records is not None:
                per_harness = ex.skill_records.get(skill)
                record = per_harness.get(harness) if isinstance(per_harness, dict) else None
                if not isinstance(record, dict):
                    ex.result.fail("P7", src.name, harness,
                                   "report.skills.%s.%s" % (skill, harness),
                                   "the sha256 of every registered file",
                                   "no registration recorded in the report")
                    record = None
            if "SKILL.md" not in actual:
                ex.result.fail("P7", src.name, harness, folder + "/SKILL.md", what,
                               "missing SKILL.md")
                ex.claimed.add(folder + "/SKILL.md")
            if record is None:
                continue
            for rel in sorted(set(record) | set(actual)):
                path = "%s/%s" % (folder, rel)
                if rel not in actual:
                    if rel != "SKILL.md":
                        ex.result.fail("P7", src.name, harness, path,
                                       "present (recorded sha256 %s)" % record[rel], "missing")
                        ex.claimed.add(path)
                elif rel not in record:
                    ex.result.fail("P7", src.name, harness, path,
                                   "only the files that the report records",
                                   "extra file (not in the registration)")
                    ex.claimed.add(path)
                elif record[rel] not in forms[rel]:
                    ex.result.fail("P7", src.name, harness, path,
                                   "recorded sha256 %s" % record[rel],
                                   "sha256 %s" % actual[rel])
                    ex.claimed.add(path)


def rule_p8(ex):
    for rel in RETIRED_ARTIFACTS:
        if os.path.exists(ex.path(rel)):
            ex.result.fail("P8", "", "", rel, "absent (retired artifact)", "present")


def rule_p9(ex, src, outs):
    rule = ex.tables.roles[src.role]
    if rule["read_only"]:
        for harness in HARNESSES:
            if harness not in outs:
                continue
            names = outs[harness].fm.get("tools")
            if not isinstance(names, list):
                continue
            forbidden = set(forbidden_names(ex.tables, harness))
            for name in names:
                if not isinstance(name, str):
                    continue
                cls = mcp_class(ex.tables, harness, name)
                if name in forbidden or (cls is not None and
                                         cls not in ex.tables.mcp_read_only):
                    ex.result.fail("P9", src.name, harness, "tools",
                                   "no write-capable tool for the %s role (CTL-08)" % src.role,
                                   name)
    if src.role == "gate_keeper" and ANTIGRAVITY in outs:
        want = rule["command_policy"]
        got = outs[ANTIGRAVITY].fm.get("commandExecutionPolicy", "absent")
        if _canon(got) != _canon(want):
            ex.result.fail("P9", src.name, ANTIGRAVITY, "commandExecutionPolicy", want, got)
    for harness, key in ((CLAUDE, "claude"), (ANTIGRAVITY, "antigravity")):
        if harness not in outs:
            continue
        for name, spec in sorted(ex.tables.extras.get(key, {}).items()):
            if outs[harness].fm.get(name) is not True or not isinstance(spec, dict):
                continue
            roles = spec.get("forbidden_true_for_roles", [])
            sessions = spec.get("forbidden_true_for_session_types", [])
            if src.role in roles or any(item in sessions for item in src.session_types):
                ex.result.fail("P9", src.name, harness, name,
                               "not true for the %s role with sessions %s (extras-allowed.json)"
                               % (src.role, ", ".join(src.session_types)), "true")


# --- templates (P10) and floors (P11) -----------------------------------------------------

_VERSION = re.compile(r"\b[0-9]+\.[0-9]+\.[0-9]+\b")
_CLAIM = re.compile(r"\b(?:CC|AG|D)-[0-9]+[A-Za-z]?\b")


def version_tuple(text):
    if not re.match(r"[0-9]+\.[0-9]+\.[0-9]+\Z", text):
        raise ValueError("%s is not a version x.y.z" % _show(text))
    return tuple(int(part) for part in text.split("."))


def version_text(value):
    return ".".join(str(part) for part in value) if value else "none"


def highest_version(text):
    found = [version_tuple(item) for item in _VERSION.findall(text)]
    return max(found) if found else None


def _cells(line):
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [cell.strip() for cell in body.split("|")]


def _is_separator(cells):
    return bool(cells) and all(re.match(r"\s*:?-{3,}:?\s*\Z", cell) for cell in cells)


def markdown_tables(text):
    """Return (header cells, data rows) for every pipe table of a Markdown text."""
    tables = []
    block = []
    for line in text.replace("\r\n", "\n").split("\n") + [""]:
        if line.strip().startswith("|"):
            block.append(_cells(line))
            continue
        if len(block) >= 2 and _is_separator(block[1]):
            tables.append((block[0], block[2:]))
        block = []
    return tables


def _plain(text):
    return " ".join(re.sub(r"[`*]", "", text).lower().split())


def find_key(value, name, path="$"):
    """Yield the JSON path of every object key equal to name."""
    if isinstance(value, dict):
        for key in sorted(value):
            if key == name:
                yield "%s.%s" % (path, key)
            for found in find_key(value[key], name, "%s.%s" % (path, key)):
                yield found
    elif isinstance(value, list):
        for index, item in enumerate(value):
            for found in find_key(item, name, "%s[%d]" % (path, index)):
                yield found


def claude_floor(floors):
    """The Claude Code floor: the highest engine_floor of its surfaces, or None."""
    try:
        surfaces = floors["harnesses"]["claude-code"]["surfaces"]
        values = [version_tuple(item["engine_floor"]) for item in surfaces.values()
                  if item.get("engine_floor")]
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise InputProblem("version-floors.json has no readable claude-code floor (%s)"
                           % _asc(exc))
    return max(values) if values else None


def check_managed(ex, fname, doc, floor):
    fail = ex.result.fail
    if not isinstance(doc, dict):
        fail("P10", "", CLAUDE, fname, "a JSON object", "not an object")
        return
    if doc.get("allowManagedHooksOnly") is not True:
        fail("P10", "", CLAUDE, fname + ":allowManagedHooksOnly", "true",
             doc.get("allowManagedHooksOnly", "absent"))
    perms = doc.get("permissions")
    bypass = perms.get("disableBypassPermissionsMode", "absent") \
        if isinstance(perms, dict) else "absent"
    if bypass != "disable":
        fail("P10", "", CLAUDE, fname + ":permissions.disableBypassPermissionsMode",
             "disable", bypass)
    for path in find_key(doc, "allowManagedPermissionRulesOnly"):
        fail("P10", "", CLAUDE, "%s:%s" % (fname, path),
             "absent (D-22)", "present")
    for path in find_key(doc, "hooks"):
        fail("P10", "", CLAUDE, "%s:%s" % (fname, path), "no hook entry (D-27)", "present")
    if "requiredMinimumVersion" in doc:
        value = doc["requiredMinimumVersion"]
        want = version_text(floor) if floor else "no Claude Code floor in version-floors.json"
        if not (isinstance(value, str) and re.match(r"[0-9]+\.[0-9]+\.[0-9]+\Z", value)) \
                or floor is None or version_tuple(value) != floor:
            fail("P10", "", CLAUDE, fname + ":requiredMinimumVersion", want, value)


def check_antigravity_template(ex, fname, doc):
    fail = ex.result.fail
    if not isinstance(doc, dict):
        fail("P10", "", ANTIGRAVITY, fname, "a JSON object", "not an object")
        return
    perms = doc.get("permissions")
    rules = [rule for kind in ("deny", "ask", "allow")
             for rule in (perms.get(kind) if isinstance(perms, dict)
                          and isinstance(perms.get(kind), list) else [])]
    if not rules:
        fail("P10", "", ANTIGRAVITY, fname + ":permissions", "permission rules", "none")
    for key in ("toolPermission", "artifactReviewPolicy"):
        if not isinstance(doc.get(key), str) or not doc.get(key):
            fail("P10", "", ANTIGRAVITY, "%s:%s" % (fname, key), "a setting",
                 doc.get(key, "absent"))
    for path in find_key(doc, "hooks"):
        fail("P10", "", ANTIGRAVITY, "%s:%s" % (fname, path), "no hook entry (D-27)",
             "present")


def collect_bindings(value, prefix, paths, rules):
    """Collect the dotted paths of non-empty keys and the rule strings of deny, ask, allow."""
    if not isinstance(value, dict):
        return
    for key, item in value.items():
        path = key if not prefix else prefix + "." + key
        if item is not None and item != "" and item != [] and item != {}:
            paths.add(path)
        if key in ("deny", "ask", "allow") and isinstance(item, list):
            rules.update(rule for rule in item if isinstance(rule, str) and rule)
        collect_bindings(item, path, paths, rules)


def template_bindings(folder):
    """{JSON template name: (non-empty key paths, rule strings)} for the templates folder."""
    found = {}
    for base, dirs, files in os.walk(folder):
        dirs.sort()
        for fname in sorted(files):
            if not fname.lower().endswith(".json"):
                continue
            try:
                doc = load_json_file(os.path.join(base, fname))
            except (OSError, ValueError):
                continue
            paths, rules = set(), set()
            collect_bindings(doc, "", paths, rules)
            found[fname] = (paths, rules)
    return found


def column_bindings(found, header):
    """What a control-table column may name: its harness's templates, else every template."""
    label = _plain(header)
    if label == "claude-code":
        names = [item for item in found if item.startswith("managed-settings")]
    elif label == "antigravity":
        names = [item for item in found if item.startswith("antigravity")]
    else:
        names = list(found)
    paths, rules = set(), set()
    for item in names:
        paths.update(found[item][0])
        rules.update(found[item][1])
    return paths, rules


def binding_ok(cell, paths, rules):
    """A control cell says UNAVAILABLE, or names a key path or rule that a template holds."""
    text = re.sub(r"[`*]", "", cell)
    if re.search(r"\bUNAVAILABLE\b", text):
        return True
    for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*", text):
        if token in paths:
            return True
    return any(rule in text for rule in rules)


def check_red_lines(ex, folder):
    found = template_bindings(folder)
    rows = {}
    for base, dirs, files in os.walk(folder):
        dirs.sort()
        for fname in sorted(files):
            if not fname.lower().endswith(".md"):
                continue
            with open(os.path.join(base, fname), "rb") as handle:
                text = handle.read().decode("utf-8", "replace")
            for header, body in markdown_tables(text):
                for row in body:
                    key = re.sub(r"[`*]", "", row[0]).strip().upper() if row else ""
                    if key in RED_LINES:
                        rows.setdefault(key, []).append((header, row[1:]))
    what = "UNAVAILABLE, or a key or rule that exists in a template JSON"
    for control in RED_LINES:
        entries = rows.get(control)
        if not entries:
            ex.result.fail("P10", "", "", control, "a native binding or an explicit "
                           "UNAVAILABLE entry in the templates", "no entry")
            continue
        for header, cells in entries:
            if not cells:
                ex.result.fail("P10", "", "", control, what, "a row with no cell")
            for index, cell in enumerate(cells):
                title = header[index + 1] if index + 1 < len(header) else ""
                paths, rules = column_bindings(found, title)
                if not binding_ok(cell, paths, rules):
                    ex.result.fail("P10", "", "", "%s (%s)" % (control, title or "column %d"
                                                              % (index + 2)),
                                   what, cell if cell.strip() else "(empty)")


def rule_p10(ex, templates, floors):
    if not os.path.isdir(templates):
        ex.result.fail("P10", "", "", templates, "a templates folder", "not a folder")
        return
    floor = claude_floor(floors) if floors is not None else None
    for fname, required, checker in (
            ("managed-settings.windows.json", True, "managed"),
            ("managed-settings.wsl2.json", False, "managed"),
            ("antigravity-cli-settings.json", True, "antigravity")):
        path = os.path.join(templates, fname)
        harness = CLAUDE if checker == "managed" else ANTIGRAVITY
        if not os.path.isfile(path):
            if required:
                ex.result.fail("P10", "", harness, fname, "a template", "missing")
            continue
        try:
            doc = load_json_file(path)
        except (OSError, ValueError) as exc:
            ex.result.fail("P10", "", harness, fname, "valid JSON",
                           getattr(exc, "strerror", None) or str(exc))
            continue
        if checker == "managed":
            check_managed(ex, fname, doc, floor)
        else:
            check_antigravity_template(ex, fname, doc)
    for base, dirs, files in os.walk(templates):
        dirs.sort()
        for fname in sorted(files):
            if fname.lower() == "hooks.json":
                rel = os.path.relpath(os.path.join(base, fname), templates).replace(os.sep, "/")
                ex.result.fail("P10", "", ANTIGRAVITY, rel, "no hooks file in the templates",
                               "present")
    check_red_lines(ex, templates)


def profile_rows(text):
    """The rows (mechanism, claims, version) of the minimum-version table, or None."""
    for header, rows in markdown_tables(text):
        names = [_plain(cell) for cell in header]
        if "mechanism" not in names:
            continue
        version = "lower bound" if "lower bound" in names else (
            "first version" if "first version" in names else None)
        if version is None:
            continue
        mi, vi = names.index("mechanism"), names.index(version)
        ci = None
        for index, name in enumerate(names):
            if name in ("claim ids", "claim", "claims"):
                ci = index
        return [(row[mi], row[ci] if ci is not None and ci < len(row) else "", row[vi])
                for row in rows if len(row) > max(mi, vi)]
    return None


def group_floor(floors, group):
    surfaces = floors["harnesses"][group]["surfaces"]
    values = [version_tuple(item["engine_floor"]) for item in surfaces.values()
              if item.get("engine_floor")]
    return max(values) if values else None


def rule_p11(ex, profile, floors):
    for label, path in profile:
        try:
            with open(path, "rb") as handle:
                text = handle.read().decode("utf-8", "replace")
        except OSError as exc:
            ex.result.fail("P11", "", "", path, "a readable profile", exc.strerror or str(exc))
            continue
        rows = profile_rows(text)
        if rows is None:
            ex.result.fail("P11", "", "", path, "a minimum-version table (mechanism and "
                           "lower bound or first version columns)", "no such table")
            continue
        groups = PROFILE_GROUPS[label]
        try:
            mechanisms = [item for group in groups
                          for item in floors["harnesses"][group]["mechanisms"]]
        except (KeyError, TypeError) as exc:
            ex.result.fail("P11", "", "", "version-floors.json", "mechanisms for %s" % label,
                           "unreadable (%s)" % _asc(exc))
            continue
        main_rows = [row for row in rows if _plain(row[0]) != "profile floors"]
        summary = [row for row in rows if _plain(row[0]) == "profile floors"]
        used = [False] * len(main_rows)
        for item in mechanisms:
            ids = frozenset(_CLAIM.findall(" ".join(str(c) for c in item.get("claims", []))))
            text_key = _plain(str(item.get("mechanism", "")))
            name = "%s %s" % (item.get("id", "?"), _show(str(item.get("mechanism", "")), 50))
            match = None
            for index, row in enumerate(main_rows):
                if used[index]:
                    continue
                row_ids = frozenset(_CLAIM.findall(row[1]))
                if (ids and row_ids == ids) or (not ids and not row_ids
                                                and _plain(row[0]) == text_key):
                    match = index
                    break
            if match is None:
                ex.result.fail("P11", "", label, name, "a row in the profile table", "no row")
                continue
            used[match] = True
            want = item.get("min_version")
            try:
                want = version_tuple(want) if isinstance(want, str) else None
            except ValueError as exc:
                ex.result.fail("P11", "", label, name, "a version x.y.z or null", str(exc))
                continue
            got = highest_version(main_rows[match][2])
            if want != got:
                ex.result.fail("P11", "", label, name, version_text(want), version_text(got))
        for index, row in enumerate(main_rows):
            if not used[index]:
                ex.result.fail("P11", "", label, _show(row[0], 50),
                               "a mechanism in version-floors.json", "no mechanism for this row")
        for row in summary:
            for tag, version in re.findall(r"\b(app|agy)\s+([0-9]+\.[0-9]+\.[0-9]+)\b", row[2]):
                group = "antigravity-app" if tag == "app" else "agy"
                if group not in groups:
                    continue
                try:
                    want = group_floor(floors, group)
                except (KeyError, TypeError, AttributeError, ValueError) as exc:
                    ex.result.fail("P11", "", label, "profile floors (%s)" % tag,
                                   "an engine floor in version-floors.json", _asc(exc))
                    continue
                if want != version_tuple(version):
                    ex.result.fail("P11", "", label, "profile floors (%s)" % tag,
                                   version_text(want), version)


# --- the run ----------------------------------------------------------------------------------

def collect_sources(opts, result):
    paths = []
    for directory in opts.sources:
        if not os.path.isdir(directory):
            result.fail("INPUT", field=directory, expected="a declared source folder",
                        actual="not a folder")
            continue
        for name in sorted(os.listdir(directory)):
            full = os.path.join(directory, name)
            if name.lower().endswith(".md") and os.path.isfile(full):
                paths.append(os.path.abspath(full))
    for item in opts.agent:
        if os.path.isfile(item):
            paths.append(os.path.abspath(item))
        else:
            result.fail("INPUT", field=item, expected="a declared source file",
                        actual="not a file")
    unique = []
    for path in paths:
        if path not in unique:
            unique.append(path)
    return unique


def load_report(path):
    """Return ({agent name: entry}, skills record) from the compile report, or InputProblem."""
    try:
        doc = load_json_file(path)
    except OSError as exc:
        raise InputProblem("cannot read the compile report: %s" % (exc.strerror or exc))
    except ValueError as exc:
        raise InputProblem("the compile report is not valid JSON: %s" % _asc(exc))
    try:
        schema = schema_lite.load_file(REPORT_SCHEMA_FILE)
        violations = schema_lite.validate(doc, schema)
    except (schema_lite.LoadError, schema_lite.SchemaError) as exc:
        raise InputProblem("cannot check the report against compile-report.schema.json: %s"
                           % _asc(exc))
    if violations:
        raise InputProblem("the compile report fails compile-report.schema.json: %s %s"
                           % (violations[0].path, violations[0].message))
    found = {}
    for item in doc["agents"]:
        found[item["name"]] = item
    return found, doc.get("skills", {})


def rule_p11_floors(ex, floors):
    """Recompute every surface's engine_floor and set_by from its mechanisms (design 6.1)."""
    try:
        groups = floors["harnesses"]
        names = sorted(groups)
    except (KeyError, TypeError):
        ex.result.fail("P11", "", "", "version-floors.json", "a harnesses table", "unreadable")
        return
    for group in names:
        body = groups[group]
        if not (isinstance(body, dict) and isinstance(body.get("surfaces"), dict)
                and isinstance(body.get("mechanisms"), list)):
            ex.result.fail("P11", "", group, "version-floors.json",
                           "surfaces and mechanisms", "unreadable")
            continue
        for surface in sorted(body["surfaces"]):
            recorded = body["surfaces"][surface]
            if not isinstance(recorded, dict):
                ex.result.fail("P11", "", group, "surface " + surface, "a surface object",
                               "unreadable")
                continue
            found = []
            try:
                for item in body["mechanisms"]:
                    if (isinstance(item, dict) and surface in item.get("surfaces", [])
                            and isinstance(item.get("min_version"), str)):
                        found.append((version_tuple(item["min_version"]),
                                      str(item.get("id", "?"))))
                shown = recorded.get("engine_floor")
                have = version_tuple(shown) if isinstance(shown, str) else None
            except ValueError as exc:
                ex.result.fail("P11", "", group, "surface %s engine_floor" % surface,
                               "a version x.y.z or null", str(exc))
                continue
            want = max(version for version, _ in found) if found else None
            want_by = sorted(item for version, item in found if version == want) if found else []
            if have != want:
                ex.result.fail("P11", "", group, "surface %s engine_floor" % surface,
                               "%s (the highest min_version of its mechanisms)"
                               % version_text(want), version_text(have))
            have_by = recorded.get("set_by")
            have_by = sorted(str(item) for item in have_by) if isinstance(have_by, list) else None
            if have_by != want_by:
                ex.result.fail("P11", "", group, "surface %s set_by" % surface,
                               ", ".join(want_by) or "none",
                               ", ".join(have_by) if have_by else "none")


def rule_not_run(result, opts, rule, option):
    """A rule whose input is not declared fails, unless --allow-skip turns it into a warning."""
    if opts.allow_skip:
        result.warn("%s not run: no %s declared" % (rule, option))
    else:
        result.fail(rule, field=option,
                    expected="%s declared, so that rule %s runs (or --allow-skip)"
                    % (option, rule), actual="not declared: rule %s did not run" % rule)


def run_checks(opts, root):
    result = Result()
    paths = collect_sources(opts, result)
    inputs_ok = not result.failures
    if not paths:
        result.fail("INPUT", field="sources", expected="at least one declared canonical "
                    "source", actual="no declared source examined")
    tables_dir = os.path.abspath(opts.tables) if opts.tables else DEFAULT_TABLES
    try:
        tables = load_tables(tables_dir)
    except InputProblem as exc:
        result.fail("INPUT", field="tables", expected="five readable mapping tables",
                    actual=str(exc))
        return result
    skills_dir = os.path.abspath(opts.skills_dir) if opts.skills_dir else os.path.join(
        root, "skills")
    report_path = os.path.abspath(opts.report) if opts.report else os.path.join(
        root, *REPORT_REL.split("/"))
    ex = Examiner(root, tables, result)
    sources = []
    seen = {}
    for path in paths:
        try:
            src = read_source(path)
        except InputProblem as exc:
            result.fail("INPUT", os.path.splitext(os.path.basename(path))[0], "", path,
                        "a readable canonical source", str(exc))
            continue
        if src.name in seen:
            result.fail("INPUT", src.name, "", path, "one declared source per agent name",
                        "also declared by " + seen[src.name])
            continue
        seen[src.name] = path
        sources.append(src)
    result.agents_checked = len(sources)
    declared = set(item.name for item in sources)
    declared.update(os.path.splitext(os.path.basename(path))[0] for path in paths)

    entries = None
    report_found = os.path.isfile(report_path)
    if sources:
        try:
            entries, ex.skill_records = load_report(report_path)
        except InputProblem as exc:
            result.fail("INPUT", field=report_path, expected="a readable compile report",
                        actual=str(exc))
    rule_p1(ex, sources, declared)
    outputs = {}
    for src in sources:
        outputs[src.name] = load_outputs(ex, src)
    for src in sources:
        outs = outputs[src.name]
        entry = entries.get(src.name) if entries is not None else None
        rule_p2_hashes(ex, src, outs, entry)
        rule_p7(ex, src)
        if len(outs) == 2:
            rule_p3(ex, src, outs)
        rule_p5(ex, src, outs, entry)
        try:
            rule_p9(ex, src, outs)
            if entries is not None:
                if entry is None:
                    result.fail("P4", src.name, "", "report entry", "one report entry per "
                                "declared source", "dropped silently: no entry in the report")
                else:
                    rule_p4(ex, src, outs, entry)
                    rule_p6(ex, src, outs, entry)
        except InputProblem as exc:
            result.fail("INPUT", src.name, "", "tables", "tables that cover the source",
                        str(exc))
    if entries is not None:
        for name in sorted(entries):
            if name not in declared:
                result.fail("P2", name, "", "report entry", "an entry for a declared "
                            "source only", "stale entry for an agent that no source declares")
    rule_p8(ex)
    if sources and inputs_ok:
        data, problem = run_compiler_check(opts, root, tables_dir, report_path, skills_dir)
        report_rel = os.path.relpath(report_path, root).replace(os.sep, "/") \
            if os.path.splitdrive(report_path)[0] == os.path.splitdrive(root)[0] \
            else report_path
        rule_p2_compiler(ex, data, problem, report_rel, report_found)
    floors = None
    if opts.templates or opts.profile or opts.floors:
        floors_path = os.path.abspath(opts.floors) if opts.floors else DEFAULT_FLOORS
        try:
            floors = load_json_file(floors_path)
        except (OSError, ValueError) as exc:
            result.fail("INPUT", field=floors_path, expected="a readable version-floors.json",
                        actual=getattr(exc, "strerror", None) or _asc(exc))
    if floors is not None:
        rule_p11_floors(ex, floors)
    if opts.templates:
        try:
            rule_p10(ex, os.path.abspath(opts.templates), floors)
        except InputProblem as exc:
            result.fail("INPUT", field="version-floors.json", expected="a Claude Code "
                        "floor", actual=str(exc))
    else:
        rule_not_run(result, opts, "P10", "--templates")
    if opts.profile:
        if floors is not None:
            pairs = []
            for item in opts.profile:
                label, _, path = item.partition("=")
                pairs.append((label, os.path.abspath(path)))
            rule_p11(ex, pairs, floors)
    else:
        rule_not_run(result, opts, "P11", "--profile")
    return result


def materialize(stored, destination):
    """Copy a stored tree to a root, giving claude, agents and gemini their dot names."""
    if not os.path.isdir(stored):
        raise InputProblem("--stored-root %s is not a folder" % stored)
    for name in sorted(os.listdir(stored)):
        source = os.path.join(stored, name)
        target = os.path.join(destination, STORED_NAMES.get(name, name))
        if os.path.isdir(source):
            shutil.copytree(source, target)
        else:
            shutil.copy2(source, target)


# --- command line -------------------------------------------------------------------------------

def print_result(result, label, as_json):
    data = result.as_dict()
    if as_json:
        _out(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=True))
        return
    _out("[PARITY] root=%s agents_checked=%d" % (label, data["agents_checked"]))
    for item in data["failures"]:
        _out("  [FAIL] %s agent=%s harness=%s field=%s: expected %s; actual %s" % (
            item["rule"], item["agent"] or "-", item["harness"] or "-",
            item["field"] or "-", item["expected"], item["actual"]))
    for text in data["warnings"]:
        _out("  [WARN] %s" % text)
    _out("[PARITY] %s: %d failure(s), %d warning(s), agents_checked=%d" % (
        "PASS" if data["passed"] else "FAIL", len(data["failures"]), len(data["warnings"]),
        data["agents_checked"]))


def build_parser():
    parser = argparse.ArgumentParser(
        prog="harness_parity_check.py",
        description="Check that the compiled agent files, the compile report and the "
                    "host-lock templates still agree with the declared canonical sources "
                    "and the mapping tables (rules P1 to P11). Only declared sources are "
                    "examined; a run that examined no agent fails.",
        epilog="Exit status: 0 pass, 1 failure, 2 usage error.")
    parser.add_argument("--sources", action="append", default=[], metavar="DIR",
                        help="folder of canonical sources; every .md file is declared "
                             "(repeatable, no default)")
    parser.add_argument("--agent", action="append", default=[], metavar="FILE",
                        help="one declared canonical source file (repeatable)")
    parser.add_argument("--root", metavar="DIR", default=None,
                        help="folder that holds .claude/, .agents/ and the report, as in "
                             "agent_compiler.py (default: the repository root)")
    parser.add_argument("--stored-root", metavar="DIR", default=None,
                        help="a compiled tree stored under non-discoverable names (claude/, "
                             "agents/, gemini/); it is copied to a temporary root with the "
                             "dot names; replaces --root")
    parser.add_argument("--skills-dir", metavar="DIR", default=None,
                        help="folder that holds the skill folders (default <root>/skills)")
    parser.add_argument("--tables", metavar="DIR", default=None,
                        help="folder of the five mapping tables (default "
                             "scripts/harness/tables)")
    parser.add_argument("--report", metavar="FILE", default=None,
                        help="compile report (default <root>/scripts/harness/"
                             "compile-report.json)")
    parser.add_argument("--templates", metavar="DIR", default=None,
                        help="folder of the host-lock templates; enables rule P10")
    parser.add_argument("--floors", metavar="FILE", default=None,
                        help="version-floors.json (default scripts/harness/"
                             "version-floors.json); used by P10 and P11")
    parser.add_argument("--profile", action="append", default=[], metavar="HARNESS=FILE",
                        help="a profile with its minimum-version table, as claude-code=FILE "
                             "or antigravity=FILE (repeatable); enables rule P11")
    parser.add_argument("--allow-skip", action="store_true",
                        help="a rule whose input is not declared (P10 without --templates, "
                             "P11 without --profile) is a warning instead of a failure")
    parser.add_argument("--json", action="store_true",
                        help="print the result as JSON instead of text")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.root and args.stored_root:
        parser.error("--root and --stored-root cannot be combined")
    for item in args.profile:
        label = item.partition("=")[0]
        if "=" not in item or label not in PROFILE_GROUPS or not item.partition("=")[2]:
            parser.error("--profile needs HARNESS=FILE with HARNESS claude-code or "
                         "antigravity, got %s" % _asc(item))
    if args.stored_root:
        label = "%s (stored)" % args.stored_root
        scratch = tempfile.mkdtemp(prefix="harness-parity-")
        try:
            try:
                materialize(args.stored_root, scratch)
                result = run_checks(args, scratch)
            except InputProblem as exc:
                result = Result()
                result.fail("INPUT", field="--stored-root", expected="a stored compiled tree",
                            actual=str(exc))
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
    else:
        root = os.path.abspath(args.root) if args.root else REPO_ROOT
        label = root
        result = run_checks(args, root)
    print_result(result, label, args.json)
    return 0 if result.passed() else 1


if __name__ == "__main__":
    sys.exit(main())
