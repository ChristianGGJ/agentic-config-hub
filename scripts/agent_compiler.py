#!/usr/bin/env python3
"""Agent compiler, version 2 (design-toolchain.md sections 1 and 2, design-core.md section 7).

One canonical source per agent is a Markdown file whose frontmatter is a bounded
JSON-like subset (parsed here, without YAML, decision D-25). The compiler turns each
declared source into two harness files, plus a field accounting and the skills the
agent lists:

    <root>/.claude/agents/<name>.md          Claude Code
    <root>/.agents/agents/<name>.md          Antigravity
    <root>/.claude/skills/<skill>/...        copied from the skills folder
    <root>/.agents/skills/<skill>/...        copied from the skills folder
    <root>/scripts/harness/compile-report.json   field accounting (--report moves it)

Frontmatter subset. Each line is `key: value`. A value is one JSON value, a string
is always a double-quoted JSON string, and a bare scalar is only true, false, null
or a decimal integer. Block lists, block scalars, anchors, aliases, tags,
multi-line values, duplicate keys, tab indentation, comments, blank lines and every
other bare scalar are a parse error, never a guess. A source in a legacy form (bare
words, flow lists such as `tools: [Read, Write]`) is refused with E-SRC-PARSE;
--migrate reads it and prints the subset form, with W-LEGACY-LIST warnings.

Scope (D-32). Only the sources the caller declares are read: --sources DIR
(repeatable, no default) with --all, or --agent FILE. The hand-written agents of the
hub stay outside. --root DIR is the folder that stands in for the repository root, so
a source set compiles inside its own folder; the mapping tables and the schemas are
always read from scripts/harness/ next to this file. Without --root the root is the
repository root.

Run level. A run is all-or-nothing: if any agent of the run has an error, no agent file,
no registered skill file and no report is written. On success the entries of the run
are merged into the existing report: entries of agents outside the run, and the half of
an entry that a narrowed --target did not compile, are kept. The report also records
the sha256 of every registered skill file. A skill folder is overwritten only when its
files are the ones the report last recorded (a new folder is fine); an unrecorded file or
a hand edit there is E-OUTPUT-FOREIGN and is never touched.

Removal. What the report records and the run no longer produces is removed in the same
group as the writes: a recorded file that left a skill source, and, in an --all run only,
the outputs and report entry of an agent whose source is not in the --sources folders and
the registration of a skill no agent of the run lists. Nothing the report does not record
is removed, and empty folders left behind go too. --check reports each removal as drift
(state extra) and --dry-run lists it. A failure rolls back every write and every removal.

Skill files are copied byte for byte; line endings are normalised (CRLF read as LF, once
per side) only to hash and compare. A file with a NUL byte is binary and is never
normalised; a text file with a lone CR or a doubled CR before the LF keeps those bytes in
the copy. The NUL test is a heuristic: a binary file without a NUL byte is hashed as text. A link (folder, junction or file) inside a skill
source is named in W-SKILL-LINK and never copied; a skill folder that is itself a link is
E-SKILL-LINK.

Interrupted run. Before its first skill write a run records, next to the report
(<report>.pending), the sha256 of every skill file it is about to write. A run killed
mid-commit leaves that record; the next run accepts a file at one of those hashes as the
compiler's own and clears the record when it has settled the skill. A file at any other
hash is still a hand edit and is refused.

Options: --sources DIR, --all, --agent FILE, --target {claude,antigravity,all},
--root DIR, --skills-dir DIR (default <root>/skills), --tables DIR, --report FILE,
--check (write nothing, exit 1 on drift), --dry-run, --migrate, --strict-warnings,
--json. The option --output-antigravity-json is retired (E-RETIRED-FLAG).

Exit status: 0 clean (warnings allowed), 1 on any error or drift (or on a warning
with --strict-warnings), 2 on a usage error.

Errors (E-) stop the run; warnings (W-) go to the report. A tool class that
tool-names.json declares absent on a harness (empty names and absent true) compiles
without it and raises W-TOOL-ABSENT; an empty entry that is not declared absent is
E-TOOL-UNMAPPED and is never guessed; a native tool list that would be empty is
E-TOOLS-EMPTY. Output is deterministic, LF, ASCII. Python 3.8+ standard library only,
no network, no model call.
"""

import argparse
import copy
import hashlib
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import schema_lite  # noqa: E402

REPO_ROOT = os.path.dirname(HERE)
COMPILER_VERSION = 2
COMPILER_ID = "agent_compiler.py/2"
REPORT_SCHEMA_ID = "compile-report/1"
PENDING_SCHEMA_ID = "compile-pending/1"
PENDING_SUFFIX = ".pending"
PROVENANCE_PREFIX = "<!-- generated by agent_compiler.py 2 from "
DEFAULT_TABLES = os.path.join(HERE, "harness", "tables")
SCHEMAS_DIR = os.path.join(HERE, "harness", "schemas")
AGENT_SOURCE_SCHEMA_FILE = "agent-source.schema.json"
REPORT_SCHEMA_FILE = "compile-report.schema.json"
DEFAULT_REPORT = "scripts/harness/compile-report.json"

CLAUDE = "claude-code"
ANTIGRAVITY = "antigravity"
HARNESSES = (CLAUDE, ANTIGRAVITY)
TARGETS = {"claude": (CLAUDE,), "antigravity": (ANTIGRAVITY,), "all": HARNESSES}
EXTRAS_KEY = {CLAUDE: "claude", ANTIGRAVITY: "antigravity"}
AGENT_DIR = {CLAUDE: ".claude/agents", ANTIGRAVITY: ".agents/agents"}
SKILL_DIR = {CLAUDE: ".claude/skills", ANTIGRAVITY: ".agents/skills"}
MARKER_HARNESS = {"claude": CLAUDE, "antigravity": ANTIGRAVITY}

CLASSES = ("read", "search", "edit", "write", "shell", "web_read", "web_write",
           "agent_spawn", "ask_user", "internal")
ROLES = ("discovery", "implementation", "audit", "gate_keeper", "orchestrator")
SESSION_TYPES = ("supervised", "unattended", "gate")
TIERS = ("fast", "standard", "deep")
POLICIES = ("off", "auto", "eager", "sandbox")
READ_ONLY_FORBIDDEN = ("edit", "write", "shell", "web_write", "agent_spawn")
SKILL_SKIP_DIRS = ("__pycache__", ".git")
SKILL_SKIP_FILES = (".DS_Store", "Thumbs.db")


# --- errors ------------------------------------------------------------------------

class ParseError(ValueError):
    """A frontmatter or body construct outside the subset (E-SRC-PARSE)."""

    def __init__(self, line, message):
        ValueError.__init__(self, "line %d: %s" % (line, message))
        self.line = line
        self.detail = message


class TableError(Exception):
    """A table, schema or report file is unreadable or invalid (E-TABLE-INVALID)."""


class UsageError(Exception):
    """A bad command line (exit status 2)."""


class WriteFailure(Exception):
    """A file could not be written; every file of the run was rolled back."""


class Problem(Exception):
    """One error of the catalog of design-toolchain.md section 2.5."""

    def __init__(self, code, message, path="", harness=""):
        Exception.__init__(self, "%s: %s" % (code, message))
        self.code = code
        self.message = message
        self.path = path
        self.harness = harness

    def record(self, agent=""):
        item = {"code": self.code, "message": self.message, "path": self.path}
        if self.harness:
            item["harness"] = self.harness
        if agent:
            item["agent"] = agent
        return item


# --- output helpers ----------------------------------------------------------------

def _asc(text):
    return str(text).encode("ascii", "backslashreplace").decode("ascii")


def _out(text=""):
    sys.stdout.write(_asc(text) + "\n")


def _err(text):
    sys.stderr.write(_asc(text) + "\n")


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _show(text, limit=40):
    shown = ascii(text[:limit])
    return shown + "..." if len(text) > limit else shown


def _num(value):
    if isinstance(value, float):
        if value == int(value):
            return str(int(value))
        return repr(value)
    return str(value)


# --- source text and the frontmatter subset -----------------------------------------

_NON_ASCII = re.compile(rb"[\x80-\xff]")
_INT_RE = re.compile(r"-?(0|[1-9][0-9]*)\Z")
_KEY_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_-]*):(.*)\Z")
_BARE = {"true": True, "false": False, "null": None}
_ONLY_OPEN_RE = re.compile(r"<!-- only:([A-Za-z]+) -->\Z")
_ONLY_CLOSE = "<!-- /only -->"

_YAML11_WORDS = frozenset(("y Y yes Yes YES n N no No NO true True TRUE false False FALSE "
                           "on On ON off Off OFF null Null NULL ~").split())
_NUMERIC_RE = re.compile(
    r"[-+]?(0[xX][0-9a-fA-F_]+|0[oO]?[0-7_]+|[0-9][0-9_]*(\.[0-9_]*)?([eE][-+]?[0-9]+)?"
    r"|\.[0-9][0-9_]*([eE][-+]?[0-9]+)?|\.(inf|Inf|INF)|[1-9][0-9_]*(:[0-5]?[0-9])+)\Z")
_NAN_RE = re.compile(r"\.(nan|NaN|NAN)\Z")
_DATE_RE = re.compile(
    r"[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}"
    r"([Tt ][0-9]{1,2}:[0-9]{2}:[0-9]{2}(\.[0-9]*)?"
    r"([ \t]*(Z|[-+][0-9]{1,2}(:[0-9]{2})?))?)?\Z")
_PLAIN_FORBIDDEN_FIRST = frozenset("&*!|>%@`#?,[]{}\"'")


def read_source_text(path):
    """Return (text, sha256) of a source with LF endings, or raise a Problem."""
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise Problem("E-SRC-PARSE", "cannot read the source: %s" % (exc.strerror or exc))
    found = _NON_ASCII.search(raw)
    if found:
        line = raw.count(b"\n", 0, found.start()) + 1
        column = found.start() - (raw.rfind(b"\n", 0, found.start()) + 1) + 1
        raise Problem("E-ENCODING",
                      "non-ASCII byte 0x%02x at line %d, column %d (the repository is "
                      "English and ASCII)" % (raw[found.start()], line, column),
                      "line %d" % line)
    text = raw.decode("ascii").replace("\r\n", "\n")
    if "\r" in text:
        line = text[:text.index("\r")].count("\n") + 1
        raise Problem("E-SRC-PARSE", "a bare carriage return at line %d" % line,
                      "line %d" % line)
    return text, _sha(text.encode("ascii"))


def split_source(text):
    """Split source text into (frontmatter lines, body, first line number of the body)."""
    lines = text.split("\n")
    if lines[0] != "---":
        raise ParseError(1, "the file must start with a '---' frontmatter fence")
    for index in range(1, len(lines)):
        if lines[index] == "---":
            return lines[1:index], "\n".join(lines[index + 1:]), index + 2
    raise ParseError(len(lines), "the frontmatter is not closed by a '---' line")


def parse_value_strict(text):
    """One frontmatter value of the subset, or ValueError."""
    if text in _BARE:
        return _BARE[text]
    if _INT_RE.match(text):
        return int(text)
    if text[:1] in ('"', "[", "{"):
        try:
            return schema_lite.loads(text)
        except schema_lite.LoadError as exc:
            raise ValueError(str(exc))
    raise ValueError("bare scalar %s is outside the subset: quote strings, and write only "
                     "true, false, null or a decimal integer bare" % _show(text))


def _plain_scalar(text):
    if text in _YAML11_WORDS:
        raise ValueError("bare scalar %s would be read as a boolean or null by a YAML 1.1 "
                         "reader; write it as a quoted string" % _show(text))
    if _NUMERIC_RE.match(text) or _NAN_RE.match(text) or _DATE_RE.match(text):
        raise ValueError("bare scalar %s would be read as a number or a date by a YAML 1.1 "
                         "reader; write it as a quoted string" % _show(text))
    if " #" in text:
        raise ValueError("a comment after a value is outside the subset")
    return text


def parse_value_legacy(text):
    """A legacy value: a flow list of plain words or one plain scalar, or ValueError."""
    if text[:1] == "[" and text.endswith("]"):
        inner = text[1:-1].strip()
        if inner == "":
            return []
        items = []
        for part in inner.split(","):
            item = part.strip()
            if item == "":
                raise ValueError("empty item in a flow list")
            if item[0] in _PLAIN_FORBIDDEN_FIRST:
                raise ValueError("flow list item %s is not a plain word" % _show(item))
            items.append(_plain_scalar(item))
        return items
    if text[:1] in _PLAIN_FORBIDDEN_FIRST or text == "-" or text.startswith("- "):
        raise ValueError("%s cannot start a plain scalar" % _show(text))
    return _plain_scalar(text)


def parse_frontmatter_lines(lines, first_line=2, legacy=False):
    """Parse frontmatter lines into (values, legacy_hits); raise ParseError, read nothing partially."""
    values = {}
    hits = []
    for offset, line in enumerate(lines):
        number = first_line + offset
        if not line.strip():
            raise ParseError(number, "blank line inside the frontmatter (every line is "
                                     "'key: value')")
        if line[0] in " \t":
            raise ParseError(number, "indented line: block values, continuation lines and "
                                     "tab indentation are outside the subset")
        match = _KEY_RE.match(line)
        if not match:
            raise ParseError(number, "not a 'key: value' line (block list items, comments "
                                     "and quoted keys are outside the subset)")
        key, rest = match.group(1), match.group(2)
        if not rest.startswith(" "):
            raise ParseError(number, "key %s needs a space and a value after the colon (an "
                                     "empty value starts a block, which is outside the "
                                     "subset)" % key)
        text = rest.lstrip(" ").rstrip()
        if text == "":
            raise ParseError(number, "key %s has an empty value" % key)
        if key in values:
            raise ParseError(number, "duplicate key %s" % key)
        try:
            value = parse_value_strict(text)
        except ValueError as strict_error:
            if not legacy or text[:1] in ('"', "{"):
                raise ParseError(number, str(strict_error))
            try:
                value = parse_value_legacy(text)
            except ValueError as legacy_error:
                raise ParseError(number, str(legacy_error))
            hits.append((number, key))
        values[key] = value
    return values, hits


def parse_frontmatter_text(frontmatter, legacy=False):
    """Parse the text between the two fences (used by tests and --migrate)."""
    values, _ = parse_frontmatter_lines(frontmatter.split("\n") if frontmatter else [], 2,
                                        legacy)
    return values


def parse_source(text, legacy=False):
    """Return (values, body, body_line, legacy_hits); legacy forms only when asked for."""
    lines, body, body_line = split_source(text)
    values, hits = parse_frontmatter_lines(lines, 2, legacy)
    return values, body, body_line, hits


def _legacy_hint(lines):
    try:
        parse_frontmatter_lines(lines, 2, True)
    except ParseError:
        return ""
    return ("; the source uses legacy forms (bare words or flow lists): run --migrate to "
            "print the subset form")


def split_sections(body, first_line):
    """Split a body into (harness or None, lines) segments around only blocks."""
    segments = []
    current = []
    open_harness = None
    open_line = 0
    for offset, line in enumerate(body.split("\n")):
        number = first_line + offset
        stripped = line.strip()
        marker = _ONLY_OPEN_RE.match(stripped)
        if marker:
            if open_harness is not None:
                raise ParseError(number, "an only block opens inside another one (nesting "
                                         "is not supported)")
            name = marker.group(1)
            if name not in MARKER_HARNESS:
                raise ParseError(number, "unknown harness %s in an only marker (use claude "
                                         "or antigravity)" % name)
            segments.append((None, current))
            current = []
            open_harness = MARKER_HARNESS[name]
            open_line = number
        elif stripped == _ONLY_CLOSE:
            if open_harness is None:
                raise ParseError(number, "a closing only marker without an opening one")
            segments.append((open_harness, current))
            current = []
            open_harness = None
        else:
            current.append(line)
    if open_harness is not None:
        raise ParseError(open_line, "an only block is never closed")
    segments.append((None, current))
    return segments


def render_body(segments, harness):
    lines = []
    for owner, part in segments:
        if owner is None or owner == harness:
            lines.extend(part)
    return "\n".join(lines)


def _non_ascii_strings(value, path):
    if isinstance(value, str):
        if not value.isascii():
            yield path
    elif isinstance(value, list):
        for index, item in enumerate(value):
            for found in _non_ascii_strings(item, "%s[%d]" % (path, index)):
                yield found
    elif isinstance(value, dict):
        for key in sorted(value):
            for found in _non_ascii_strings(key, path + ".<key>"):
                yield found
            for found in _non_ascii_strings(value[key], "%s.%s" % (path, key)):
                yield found


# --- tables and schemas -------------------------------------------------------------

TABLE_FILES = (
    ("tool-names", "tool-names.json"),
    ("tier-map", "tier-map.json"),
    ("role-rules", "role-rules.json"),
    ("extras-allowed", "extras-allowed.json"),
    ("launch-profiles", "launch-profiles.json"),
)

#: Placeholders of the unattended launch line. The first four are filled by the
#: compiler; the last one stays in the printed line for whoever starts the run.
LAUNCH_FILLED = ("{name}", "{permission_mode}", "{max_turns}", "{usd}")
LAUNCH_OPEN = ("{manifest_rules}",)


def load_schema(filename):
    """Read one schema of scripts/harness/schemas/ and check it is inside RS-1."""
    try:
        schema = schema_lite.load_file(os.path.join(SCHEMAS_DIR, filename))
    except schema_lite.LoadError as exc:
        raise TableError("%s: %s" % (filename, exc))
    problems = schema_lite.schema_problems(schema)
    if problems:
        raise TableError("%s: %s %s" % (filename, problems[0][0], problems[0][1]))
    return schema


def load_tables(directory):
    """Read and check the five mapping tables; raise TableError (E-TABLE-INVALID)."""
    tables = {}
    for name, filename in TABLE_FILES:
        schema = load_schema(name + ".schema.json")
        try:
            doc = schema_lite.load_file(os.path.join(directory, filename))
        except schema_lite.LoadError as exc:
            raise TableError("%s: %s" % (filename, exc))
        violations = schema_lite.validate(doc, schema)
        if violations:
            raise TableError("%s: %s %s" % (filename, violations[0].path,
                                            violations[0].message))
        tables[name] = doc
    _cross_check(tables)
    return tables


def _cross_check(tables):
    names = tables["tool-names"]
    if names["classes"] != list(CLASSES):
        raise TableError("tool-names.json: classes must be exactly %s" % ", ".join(CLASSES))
    for harness in HARNESSES:
        seen = {}
        for cls in CLASSES:
            for native in names["harnesses"][harness][cls]["names"]:
                if native in seen:
                    raise TableError("tool-names.json: %s maps %s to both %s and %s"
                                     % (harness, native, seen[native], cls))
                seen[native] = cls
        for cls in CLASSES:
            for native in names["harnesses"][harness][cls].get("denied_extra", []):
                if native in seen:
                    raise TableError("tool-names.json: %s lists %s as denied_extra of %s and "
                                     "as a granted name of %s" % (harness, native, cls,
                                                                 seen[native]))
        for cls in CLASSES:
            entry = names["harnesses"][harness][cls]
            if entry.get("absent") and entry["names"]:
                raise TableError("tool-names.json: %s declares %s absent and also lists "
                                 "names for it" % (harness, cls))
        fmt = names["mcp"][harness]["name_format"]
        if fmt is not None and ("{server}" not in fmt or "{tool}" not in fmt):
            raise TableError("tool-names.json: mcp name_format of %s needs {server} and "
                             "{tool}" % harness)
    tiers = tables["tier-map"]
    if tiers["tiers"] != list(TIERS):
        raise TableError("tier-map.json: tiers must be exactly %s" % ", ".join(TIERS))
    for harness in HARNESSES:
        for tier in tiers["harnesses"][harness]:
            if tier not in TIERS:
                raise TableError("tier-map.json: %s names the unknown tier %s"
                                 % (harness, tier))
    for role, rule in tables["role-rules"]["roles"].items():
        if rule["command_policy"] not in rule["command_policy_allowed"]:
            raise TableError("role-rules.json: %s default policy %s is not in its allowed "
                             "list" % (role, rule["command_policy"]))
    for harness in HARNESSES:
        spec = tables["launch-profiles"]["harnesses"][harness]["unattended"]
        if spec["offered"]:
            line = spec.get("line", "")
            for token in LAUNCH_FILLED + LAUNCH_OPEN:
                if token not in line:
                    raise TableError("launch-profiles.json: the %s unattended line needs %s"
                                     % (harness, token))
            modes = spec.get("permission_mode_by_role", {})
            for role in modes:
                if role not in ROLES:
                    raise TableError("launch-profiles.json: unknown role %s" % role)
            for role, rule in tables["role-rules"]["roles"].items():
                if "unattended" not in rule["forbidden_session_types"] and role not in modes:
                    raise TableError("launch-profiles.json: role %s may run unattended and "
                                     "has no permission mode on %s" % (role, harness))
        elif "reason" not in spec:
            raise TableError("launch-profiles.json: the %s entry that is not offered needs "
                             "a reason" % harness)


# --- jobs: one declared source -----------------------------------------------------

class Job(object):
    """State of one declared source from parse to output."""

    def __init__(self, path):
        self.path = os.path.abspath(path)
        base = os.path.basename(self.path)
        self.stem = os.path.splitext(base)[0]
        label = os.path.basename(os.path.dirname(self.path)) + "/" + base
        self.label = re.sub(r"-{2,}", "-", label)
        self.errors = []
        self.fm = None
        self.body = ""
        self.sha = ""
        self.segments = []
        self.ctx = None
        self.files = {}
        self.ops = []
        self.entry = None
        self.skill_plans = []
        self.skill_records = {}
        self.skill_warnings = []
        self.extra_files = []

    @property
    def agent(self):
        if self.fm is not None and isinstance(self.fm.get("name"), str):
            return self.fm["name"]
        return self.stem


def load_job(path):
    job = Job(path)
    try:
        text, job.sha = read_source_text(path)
        lines, body, body_line = split_source(text)
        try:
            values, _ = parse_frontmatter_lines(lines, 2, False)
        except ParseError as exc:
            raise ParseError(exc.line, exc.detail + _legacy_hint(lines))
        job.fm, job.body = values, body
        job.segments = split_sections(body, body_line)
    except Problem as exc:
        job.errors.append(exc)
        return job
    except ParseError as exc:
        job.errors.append(Problem("E-SRC-PARSE", exc.detail, "line %d" % exc.line))
        return job
    for found in _non_ascii_strings(job.fm, "$"):
        job.errors.append(Problem("E-ENCODING", "a non-ASCII character in a frontmatter "
                                  "string (the repository is English and ASCII)", found))
    return job


def validate_job(job, schema):
    if job.fm is None:
        return
    violations = schema_lite.validate(job.fm, schema)
    for item in violations:
        job.errors.append(Problem("E-SRC-SCHEMA", item.message, item.path))
    if not violations and job.fm["name"] != job.stem:
        job.errors.append(Problem("E-SRC-SCHEMA", "name %s must equal the source file stem "
                                  "%s" % (ascii(job.fm["name"]), ascii(job.stem)),
                                  "$.name"))


def find_collisions(jobs):
    by_name = {}
    for job in jobs:
        if job.fm is not None and isinstance(job.fm.get("name"), str):
            by_name.setdefault(job.fm["name"], []).append(job)
    for name in sorted(by_name):
        group = by_name[name]
        if len(group) > 1:
            where = ", ".join(sorted(item.label for item in group))
            for job in group:
                job.errors.append(Problem("E-NAME-COLLISION", "name %s is declared by %d "
                                          "sources: %s" % (name, len(group), where),
                                          "$.name"))


# --- rules and mapping --------------------------------------------------------------

def build_context(fm):
    limits = fm.get("limits", {})
    budget = limits.get("budget", {})
    extras = fm.get("extras", {})
    return {
        "name": fm["name"], "description": fm["description"], "role": fm["role"],
        "session_types": list(fm["session_types"]), "tools": list(fm["tools"]),
        "tier": fm["model_tier"], "max_turns": limits.get("max_turns"),
        "usd": budget.get("usd"), "seconds": budget.get("seconds"),
        "isolation": fm.get("isolation", "none"), "domain": fm["domain"],
        "has_skills": "skills" in fm,
        "skill_names": [item[len("skills/"):] for item in fm.get("skills", [])],
        "extras": {"claude": dict(extras.get("claude", {})),
                   "antigravity": dict(extras.get("antigravity", {}))},
    }


def _extra_value_problem(spec, value):
    kind = spec["type"]
    if kind == "string":
        ok = isinstance(value, str)
    elif kind == "boolean":
        ok = isinstance(value, bool)
    else:
        ok = isinstance(value, int) and not isinstance(value, bool)
    if not ok:
        return "the value must be of type %s" % kind
    if "enum" in spec and value not in spec["enum"]:
        return "the value must be one of %s" % ", ".join(spec["enum"])
    return None


def _forbidden_true(spec, ctx):
    if ctx["role"] in spec.get("forbidden_true_for_roles", []):
        return "role %s" % ctx["role"]
    for session in ctx["session_types"]:
        if session in spec.get("forbidden_true_for_session_types", []):
            return "the session type %s" % session
    return None


def rule_errors(ctx, tables):
    errors = []
    rule = tables["role-rules"]["roles"][ctx["role"]]
    unattended = "unattended" in ctx["session_types"]
    if ctx["max_turns"] is None:
        errors.append(Problem("E-LIMITS-MISSING", "a declared source needs limits.max_turns",
                              "$.limits.max_turns"))
    if unattended and ctx["usd"] is None:
        errors.append(Problem("E-LIMITS-MISSING", "a source that lists unattended needs "
                              "limits.budget.usd (D-26)", "$.limits.budget.usd"))
    for index, session in enumerate(ctx["session_types"]):
        if session in rule["forbidden_session_types"]:
            errors.append(Problem("E-ROLE-SESSION", "role %s may not list the session type "
                                  "%s" % (ctx["role"], session),
                                  "$.session_types[%d]" % index))
    if rule["writer"] and ctx["isolation"] == "none" and unattended:
        errors.append(Problem("E-ISOLATION", "a writer role with isolation none may not "
                              "run unattended (CTL-16); isolation is %s, the default when "
                              "the field is absent" % ctx["isolation"], "$.isolation"))
    read_only_mcp = tables["tool-names"]["mcp_read_only"]
    if rule["read_only"]:
        for index, cls in enumerate(ctx["tools"]):
            if cls in READ_ONLY_FORBIDDEN or (cls.startswith("mcp:")
                                              and cls not in read_only_mcp):
                errors.append(Problem("E-ROLE-TOOLS", "role %s is read-only (CTL-08) and may "
                                      "not list the tool class %s" % (ctx["role"], cls),
                                      "$.tools[%d]" % index))
    allowed_extras = tables["extras-allowed"]["harnesses"]
    for key in ("claude", "antigravity"):
        for name in sorted(ctx["extras"][key]):
            value = ctx["extras"][key][name]
            path = "$.extras.%s.%s" % (key, name)
            if name == "hooks":
                errors.append(Problem("E-HOOKS-UNDER-LOCK", "extras declare hooks; the "
                                      "standard installs none (D-27)", path))
                continue
            spec = allowed_extras[key].get(name)
            if spec is None:
                errors.append(Problem("E-EXTRA-UNDOCUMENTED", "%s is not listed in "
                                      "extras-allowed.json for %s" % (name, key), path))
                continue
            problem = _extra_value_problem(spec, value)
            if problem is None and key == "antigravity" and name == "commandExecutionPolicy":
                if value not in rule["command_policy_allowed"]:
                    problem = "the role %s allows only %s" % (
                        ctx["role"], ", ".join(rule["command_policy_allowed"]))
            if problem:
                errors.append(Problem("E-EXTRA-UNDOCUMENTED", "%s: %s" % (name, problem),
                                      path))
                continue
            if value is True:
                clash = _forbidden_true(spec, ctx)
                if clash:
                    errors.append(Problem("E-ROLE-SESSION", "%s true is not allowed for %s "
                                          "(%s)" % (name, clash, spec["evidence"]), path))
    return errors


def native_tools(classes, harness, tables):
    """Return (native names in a fixed order, problems) for the tool classes."""
    entries = tables["tool-names"]["harnesses"][harness]
    fmt = tables["tool-names"]["mcp"][harness]["name_format"]
    problems = []
    mapped = {}
    mcp_names = []
    for index, cls in enumerate(classes):
        if cls.startswith("mcp:"):
            _, server, tool = cls.split(":", 2)
            if fmt is None:
                problems.append(Problem("E-TOOL-UNMAPPED", "no verified %s name format for "
                                        "MCP tools; %s is never guessed" % (harness, cls),
                                        "$.tools[%d]" % index, harness))
            else:
                mcp_names.append(fmt.replace("{server}", server).replace("{tool}", tool))
            continue
        names = entries[cls]["names"]
        if names:
            mapped[cls] = list(names)
        elif not entries[cls].get("absent"):
            problems.append(Problem("E-TOOL-UNMAPPED", "tool class %s has no verified %s "
                                    "name and is never guessed" % (cls, harness),
                                    "$.tools[%d]" % index, harness))
    result = []
    for cls in CLASSES:
        result.extend(mapped.get(cls, []))
    result.extend(sorted(mcp_names))
    return result, problems


def _class_names(tables, harness, classes):
    """Granted and denied-extra native names of the classes, for disallowedTools."""
    entries = tables["tool-names"]["harnesses"][harness]
    names = set()
    for cls in classes:
        names.update(entries[cls]["names"])
        names.update(entries[cls].get("denied_extra", []))
    return sorted(names)


# --- emitters -----------------------------------------------------------------------

def _json_text(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True)


def frontmatter_block(pairs):
    lines = ["---"]
    for key, value in pairs:
        lines.append("%s: %s" % (key, _json_text(value)))
    lines.append("---")
    return "\n".join(lines) + "\n"


def provenance_line(label, sha):
    return "%s%s sha256:%s; do not edit -->" % (PROVENANCE_PREFIX, label, sha)


def assemble(pairs, label, sha, body):
    text = frontmatter_block(pairs) + provenance_line(label, sha) + "\n" + body
    if not text.endswith("\n"):
        text += "\n"
    return text


def has_provenance(data):
    lines = data.replace(b"\r\n", b"\n").decode("latin-1").split("\n")
    if not lines or lines[0] != "---":
        return False
    for index in range(1, len(lines)):
        if lines[index] == "---":
            return index + 1 < len(lines) and lines[index + 1].startswith(PROVENANCE_PREFIX)
    return False


def effective_policy(ctx, tables):
    rule = tables["role-rules"]["roles"][ctx["role"]]
    return ctx["extras"]["antigravity"].get("commandExecutionPolicy", rule["command_policy"])


def emit_claude(job, ctx, natives, tables):
    pairs = [("name", ctx["name"]), ("description", ctx["description"]),
             ("tools", natives[CLAUDE][0])]
    if tables["role-rules"]["roles"][ctx["role"]]["read_only"]:
        denied = _class_names(tables, CLAUDE, READ_ONLY_FORBIDDEN)
        if denied:
            pairs.append(("disallowedTools", denied))
    pairs.append(("model", natives[CLAUDE][1]))
    pairs.append(("maxTurns", ctx["max_turns"]))
    if ctx["has_skills"]:
        pairs.append(("skills", ctx["skill_names"]))
    if ctx["isolation"] == "worktree":
        pairs.append(("isolation", "worktree"))
    for key in sorted(ctx["extras"]["claude"]):
        pairs.append((key, ctx["extras"]["claude"][key]))
    body = render_body(job.segments, CLAUDE)
    return assemble(pairs, job.label, job.sha, body)


def emit_antigravity(job, ctx, natives, tables):
    pairs = [("name", ctx["name"]), ("description", ctx["description"]),
             ("tools", natives[ANTIGRAVITY][0]), ("model", natives[ANTIGRAVITY][1]),
             ("commandExecutionPolicy", effective_policy(ctx, tables))]
    if ctx["has_skills"]:
        pairs.append(("skills", ctx["skill_names"]))
    for key in sorted(ctx["extras"]["antigravity"]):
        if key != "commandExecutionPolicy":
            pairs.append((key, ctx["extras"]["antigravity"][key]))
    body = render_body(job.segments, ANTIGRAVITY)
    return assemble(pairs, job.label, job.sha, body)


# --- field accounting, launch lines, report entry -----------------------------------

def account(ctx, tables, harnesses):
    """Return (fields, warnings): one disposition per canonical field and harness."""
    fields = {}
    warnings = []

    def put(field, harness, disposition):
        fields.setdefault(field, {})[harness] = disposition

    def warn(code, harness, field, message):
        warnings.append({"code": code, "harness": harness, "field": field,
                         "message": message})

    rule = tables["role-rules"]["roles"][ctx["role"]]
    unattended = "unattended" in ctx["session_types"]
    gate_text = "the human gate covers it (D-27)"
    for harness in harnesses:
        claude = harness == CLAUDE
        for field in ("name", "description", "body"):
            put(field, harness, "mapped:" + field)
        put("domain", harness, "recorded:report")
        if claude:
            put("role", harness, "mapped:disallowedTools" if rule["read_only"]
                else "recorded:report")
            put("tools", harness, "mapped:tools+disallowedTools" if rule["read_only"]
                else "mapped:tools")
        else:
            put("role", harness, "mapped:commandExecutionPolicy")
            put("tools", harness, "mapped:tools")
        entries = tables["tool-names"]["harnesses"][harness]
        for cls in ctx["tools"]:
            if (not cls.startswith("mcp:") and not entries[cls]["names"]
                    and entries[cls].get("absent")):
                warn("W-TOOL-ABSENT", harness, "tools." + cls,
                     "tool class %s is declared absent on %s (tool-names.json): the output "
                     "carries no tool for it" % (cls, harness))
        mapping = tables["tier-map"]["harnesses"][harness]
        value = mapping[ctx["tier"]]["value"]
        shared = sorted(t for t in mapping if t != ctx["tier"] and mapping[t]["value"] == value)
        if shared:
            put("model_tier", harness, "collapsed:" + value)
            warn("W-COLLAPSE", harness, "model_tier",
                 "tiers %s and %s map to the one native value %s"
                 % (ctx["tier"], ", ".join(shared), value))
        else:
            put("model_tier", harness, "mapped:model")
        if claude:
            put("limits.max_turns", harness, "mapped:maxTurns")
        else:
            put("limits.max_turns", harness, "recorded:human-gate")
            warn("W-RESIDUAL", harness, "limits.max_turns",
                 "Antigravity has no per-agent turn cap (AG-13); %s" % gate_text)
        if ctx["usd"] is not None:
            if claude and unattended:
                put("limits.budget.usd", harness, "launch-line")
            else:
                put("limits.budget.usd", harness, "recorded:human-gate")
                if claude:
                    why = ("the cost ceiling binds only on an unattended launch line "
                           "(CC-45, print mode only) and this agent lists no unattended "
                           "session")
                else:
                    why = "Antigravity has no native cost cap (AG-46)"
                warn("W-RESIDUAL", harness, "limits.budget.usd", "%s; %s" % (why, gate_text))
        if ctx["seconds"] is not None:
            put("limits.budget.seconds", harness, "recorded:human-gate")
            if claude:
                why = "Claude Code measures no time ceiling (CC-45 offers only --max-budget-usd)"
            else:
                why = ("an agy time ceiling (AG-41, --print-timeout) needs a headless line "
                       "that D-24 does not offer")
            warn("W-RESIDUAL", harness, "limits.budget.seconds", "%s; %s" % (why, gate_text))
        if ctx["has_skills"]:
            put("skills", harness, "mapped:skills")
        if ctx["isolation"] == "worktree":
            if claude:
                put("isolation", harness, "mapped:isolation")
            else:
                put("isolation", harness, "recorded:human-gate")
                warn("W-RESIDUAL", harness, "isolation",
                     "Antigravity takes the workspace mode from the parent (AG-15); %s"
                     % gate_text)
        else:
            put("isolation", harness, "mapped:none")
        profile = tables["launch-profiles"]["harnesses"][harness]
        for session in ctx["session_types"]:
            if session == "unattended" and not profile["unattended"]["offered"]:
                put("session_types.unattended", harness,
                    "not-offered:" + profile["unattended"]["reason"])
            else:
                put("session_types." + session, harness, "launch-line")
        for name in sorted(ctx["extras"][EXTRAS_KEY[harness]]):
            put("extras.%s.%s" % (EXTRAS_KEY[harness], name), harness, "harness-only:" + name)
            warn("W-HARNESS-ONLY", harness, "extras.%s.%s" % (EXTRAS_KEY[harness], name),
                 "%s exists for %s only" % (name, harness))
        if not claude and effective_policy(ctx, tables) in ("auto", "eager"):
            warn("W-EAGER", harness, "extras.antigravity.commandExecutionPolicy",
                 "commandExecutionPolicy %s runs commands without asking"
                 % effective_policy(ctx, tables))
    return fields, warnings


def verify_accounted(fm, fields, harnesses):
    """Every source field has a disposition on every compiled harness (design 2.3)."""
    for key in sorted(fm):
        for harness in harnesses:
            if key == "extras" and not fm["extras"].get(EXTRAS_KEY[harness]):
                continue
            covered = any(harness in fields[field] and (field == key
                                                        or field.startswith(key + "."))
                          for field in fields)
            if not covered:
                raise Problem("E-FIELD-UNACCOUNTED", "field %s has no disposition on %s"
                              % (key, harness), "$." + key, harness)


def launch_lines(ctx, tables, harnesses):
    """The launch text per session type; {manifest_rules} stays open in the printed line."""
    result = {}
    for harness in harnesses:
        profile = tables["launch-profiles"]["harnesses"][harness]
        entry = {}
        for session in SESSION_TYPES:
            if session not in ctx["session_types"]:
                continue
            if session == "unattended":
                spec = profile["unattended"]
                if spec["offered"]:
                    line = spec["line"]
                    for token, value in (
                            ("{name}", ctx["name"]),
                            ("{permission_mode}", spec["permission_mode_by_role"][ctx["role"]]),
                            ("{max_turns}", _num(ctx["max_turns"])),
                            ("{usd}", _num(ctx["usd"]))):
                        line = line.replace(token, value)
                    entry[session] = line
                else:
                    entry[session] = "not-offered:" + spec["reason"]
            else:
                entry[session] = profile[session]["text"]
        result[harness] = entry
    return result


def build_entry(job, ctx, tables, harnesses):
    fields, warnings = account(ctx, tables, harnesses)
    verify_accounted(job.fm, fields, harnesses)
    sections = [{"harness": owner, "lines": len(part)}
                for owner, part in job.segments if owner is not None]
    outputs = {}
    for harness in harnesses:
        rel, text = job.files[harness]
        outputs[harness] = {"path": rel, "sha256": _sha(text.encode("ascii"))}
    return {
        "name": ctx["name"], "source": job.label, "source_sha256": job.sha,
        "body_sha256": _sha(job.body.encode("ascii")), "role": ctx["role"],
        "session_types": list(ctx["session_types"]), "tools": list(ctx["tools"]),
        "model_tier": ctx["tier"], "limits": job.fm.get("limits", {}),
        "isolation": ctx["isolation"], "domain": ctx["domain"],
        "skills": list(job.fm.get("skills", [])), "extras": job.fm.get("extras", {}),
        "outputs": outputs, "fields": fields, "launch": launch_lines(ctx, tables, harnesses),
        "harness_sections": sections, "warnings": warnings,
    }


# --- the report: read, merge, render ------------------------------------------------

def read_report(path, schema):
    """The existing report, None when there is none; TableError when it is invalid."""
    data = _read_bytes(path)
    if data is None:
        return None
    try:
        doc = schema_lite.loads(data)
    except schema_lite.LoadError as exc:
        raise TableError("the existing compile report is not valid JSON (%s); fix or "
                         "remove it" % exc)
    violations = schema_lite.validate(doc, schema)
    if violations:
        raise TableError("the existing compile report fails %s: %s %s; fix or remove it"
                         % (REPORT_SCHEMA_FILE, violations[0].path, violations[0].message))
    return doc


def merge_entry(old, new, harnesses):
    """The new entry, keeping the half of the old one that this run did not compile."""
    if old is None or len(harnesses) == len(HARNESSES):
        return new
    merged = copy.deepcopy(new)
    for harness in HARNESSES:
        if harness in harnesses:
            continue
        if harness in old["outputs"]:
            merged["outputs"][harness] = old["outputs"][harness]
        for field, per_harness in old["fields"].items():
            if harness in per_harness:
                merged["fields"].setdefault(field, {})[harness] = per_harness[harness]
        if harness in old["launch"]:
            merged["launch"][harness] = old["launch"][harness]
        merged["warnings"].extend(item for item in old["warnings"]
                                  if item["harness"] == harness)
    return merged


def build_report(existing, entries, records, harnesses, schema, drop_agents=(),
                 drop_skills=()):
    """Merge the run into the existing report and render it (a TableError if invalid).

    The agents and skills named in drop_agents and drop_skills are the ones the run
    removed from disk (plan_orphans); their records leave the report with them.
    """
    agents = {}
    skills = {}
    if existing is not None:
        for item in existing["agents"]:
            if item["name"] not in drop_agents:
                agents[item["name"]] = item
        for name, per_harness in existing.get("skills", {}).items():
            if name not in drop_skills:
                skills[name] = dict(per_harness)
    for entry in entries:
        agents[entry["name"]] = merge_entry(agents.get(entry["name"]), entry, harnesses)
    for name, per_harness in records.items():
        skills.setdefault(name, {})
        for harness, files in per_harness.items():
            skills[name][harness] = files
    doc = {"schema": REPORT_SCHEMA_ID, "compiler": COMPILER_ID,
           "agents": [agents[name] for name in sorted(agents)], "skills": skills}
    violations = schema_lite.validate(doc, schema)
    if violations:
        raise TableError("the compile report fails %s: %s %s"
                         % (REPORT_SCHEMA_FILE, violations[0].path, violations[0].message))
    return (json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii")


# --- skills and file operations -----------------------------------------------------

def is_link(path):
    """True for a symbolic link, a junction, or any path whose real path is not its plain path.

    The last test needs no os.path.isjunction (Python 3.8-3.11 lack it) and also catches a
    link that points inside the same tree.
    """
    isjunction = getattr(os.path, "isjunction", None)
    if os.path.islink(path) or (isjunction is not None and isjunction(path)):
        return True
    parent, name = os.path.split(path)
    plain = os.path.join(os.path.realpath(parent), name)
    return os.path.normcase(os.path.realpath(path)) != os.path.normcase(plain)


def _norm(data):
    """A text file with CRLF read as LF; a binary file (a NUL byte) exactly as it is."""
    if b"\x00" in data:
        return data
    return data.replace(b"\r\n", b"\n")


def _sha_forms(data):
    """Every sha256 a registered file may carry: normalised, raw, and its CRLF form.

    A report written before line endings were normalised holds the raw hash of a file
    that had CRLF or LF; the CRLF form covers a checkout that has since flipped it.
    """
    norm = _norm(data)
    forms = set([_sha(norm), _sha(data)])
    if b"\x00" not in data:
        forms.add(_sha(norm.replace(b"\n", b"\r\n")))
    return forms


def skill_files(folder, links=None):
    """Regular files of a skill folder as (relative path, full path), caches skipped.

    A subfolder that is a link or a junction is never entered; when links is a list its
    path relative to the folder is appended, so the caller can refuse it.
    """
    found = []
    for base, dirs, files in os.walk(folder):
        kept = []
        for d in sorted(dirs):
            if is_link(os.path.join(base, d)):
                if links is not None:
                    links.append(os.path.relpath(os.path.join(base, d), folder).replace(os.sep, "/"))
            elif d not in SKILL_SKIP_DIRS:
                kept.append(d)
        dirs[:] = kept
        for name in sorted(files):
            full = os.path.join(base, name)
            if name.endswith(".pyc") or name in SKILL_SKIP_FILES:
                continue
            if os.path.islink(full):
                if links is not None:
                    links.append(os.path.relpath(full, folder).replace(os.sep, "/"))
                continue
            found.append((os.path.relpath(full, folder).replace(os.sep, "/"), full))
    return found


def list_folder(folder, links=None, forms=None):
    """sha256 of every file under a folder, as {relative path: sha256}; {} if absent.

    The hash is of the content with CRLF read as LF (a binary file is hashed as it is).
    When forms is a dict it receives {relative path: every sha256 the file may carry}.
    """
    found = {}
    if os.path.isdir(folder):
        for rel, full in skill_files(folder, links):
            data = _read_bytes(full)
            if data is not None:
                found[rel] = _sha(_norm(data))
                if forms is not None:
                    forms[rel] = _sha_forms(data)
    return found


def plan_skills(ctx, root, skills_dir, harnesses):
    """Return (ops, records, plans, problems, warnings) for the skill folders the agent lists."""
    ops = []
    records = {}
    plans = []
    problems = []
    warnings = []
    for index, name in enumerate(ctx["skill_names"]):
        source = os.path.join(skills_dir, name)
        path = "$.skills[%d]" % index
        if os.path.isdir(source) and is_link(source):
            problems.append(Problem("E-SKILL-LINK", "skill folder %s is a symbolic link or a "
                                    "junction; the compiler does not read through it" % name,
                                    path))
            continue
        if os.path.isfile(os.path.join(source, "SKILL.md")):
            files = {}
            try:
                inner = []
                for rel, full in skill_files(source, inner):
                    with open(full, "rb") as handle:
                        files[rel] = handle.read()
                for rel in inner:
                    warnings.append({"code": "W-SKILL-LINK", "harness": "",
                                     "message": "%s/%s is a symbolic link or a junction in the "
                                     "skills folder; it is skipped and never copied"
                                     % (name, rel)})
            except OSError as exc:
                problems.append(Problem("E-SKILL-MISSING", "skill %s could not be read: %s"
                                        % (name, exc.strerror or exc), path))
                continue
            plans.append((name, files))
            for harness in harnesses:
                records.setdefault(name, {})[harness] = dict(
                    (rel, _sha(_norm(data))) for rel, data in files.items())
                for rel in sorted(files):
                    target = "%s/%s/%s" % (SKILL_DIR[harness], name, rel)
                    ops.append(("skill", target, os.path.join(root, *target.split("/")),
                                files[rel]))
            continue
        plans.append((name, None))
        missing = [h for h in harnesses
                   if not os.path.isfile(os.path.join(root, *(SKILL_DIR[h].split("/")
                                                              + [name, "SKILL.md"])))]
        if missing:
            problems.append(Problem(
                "E-SKILL-MISSING", "skill folder %s has no SKILL.md in the skills folder and "
                "is not registered under %s" % (name, ", ".join(SKILL_DIR[h] for h in missing)),
                path))
    return ops, records, plans, problems, warnings


def skill_overwrite_problem(actual, record, tolerated=None, prefix="", forms=None):
    """Why a skill folder may not be overwritten, or None (a new folder is fine).

    tolerated maps a path relative to the root to the sha256 values an interrupted run
    of the compiler was writing there (read_pending); prefix is the folder's path plus
    a slash. A file at one of those values is the compiler's own, not a hand edit.
    forms maps a path to every sha256 its content may carry (_sha_forms): a record made
    before line endings were normalised still matches the file it was made from.
    """
    if not actual:
        return None
    if record is None:
        return ("the folder exists and the compile report records no registration for it "
                "(a hand-written or foreign skill)")
    tolerated = tolerated or {}
    forms = forms or {}
    for rel in sorted(actual):
        listed = tolerated.get(prefix + rel, ())
        # the journal may hold any migration form of the file (raw, normalised, CRLF)
        own = actual[rel] in listed or any(f in listed for f in forms.get(rel, ()))
        if rel not in record and not own:
            return "%s is not in the registration that the compiler recorded" % rel
        if (rel in record and actual[rel] != record[rel] and not own
                and record[rel] not in forms.get(rel, ())):
            return "%s differs from what the compiler last recorded (edited by hand)" % rel
    return None


def guard_skills(job, root, harnesses, existing, mode, pending=None):
    """E-OUTPUT-FOREIGN for a skill folder that is not the compiler's; collect extra files."""
    recorded = existing.get("skills", {}) if existing else {}
    for name, files in job.skill_plans:
        if files is None:
            continue
        expected = dict((rel, _sha(_norm(data))) for rel, data in files.items())
        for harness in harnesses:
            folder = "%s/%s" % (SKILL_DIR[harness], name)
            linked = link_reason(root, folder)
            if linked:
                job.errors.append(Problem(
                    "E-OUTPUT-FOREIGN", "%s: %s; the compiler does not read, write or remove "
                    "through it" % (folder, linked), folder, harness))
                continue
            inner = []
            forms = {}
            actual = list_folder(os.path.join(root, *folder.split("/")), inner, forms)
            if inner:
                job.errors.append(Problem(
                    "E-OUTPUT-FOREIGN", "%s/%s is a symbolic link or a junction; the compiler "
                    "does not read, write or remove through it" % (folder, inner[0]),
                    folder, harness))
                continue
            if mode != "check":
                reason = skill_overwrite_problem(actual, recorded.get(name, {}).get(harness),
                                                 pending, folder + "/", forms)
                if reason:
                    job.errors.append(Problem(
                        "E-OUTPUT-FOREIGN", "%s: %s; the compiler does not overwrite it"
                        % (folder, reason), folder, harness))
                    continue
            for rel in sorted(actual):
                if rel not in expected:
                    job.extra_files.append("%s/%s" % (folder, rel))


def _read_bytes(path):
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError:
        return None


def _same(kind, old, new):
    if old is None:
        return False
    return _norm(old) == _norm(new)


def _first_difference(old, new):
    left = old.replace(b"\r\n", b"\n").split(b"\n")
    right = new.split(b"\n")
    for index in range(min(len(left), len(right))):
        if left[index] != right[index]:
            return index + 1
    return min(len(left), len(right)) + 1


def pending_changes(ops):
    """Operations whose target differs: (kind, relative path, path, data, old bytes)."""
    result = []
    seen = set()
    for kind, rel, path, data in ops:
        if path in seen:
            continue
        seen.add(path)
        old = _read_bytes(path)
        if not _same(kind, old, data):
            result.append((kind, rel, path, data, old))
    return result


def _write_atomic(path, data):
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    handle, temp = tempfile.mkstemp(prefix=".agent_compiler-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        os.replace(temp, path)
    except Exception:
        if os.path.exists(temp):
            os.remove(temp)
        raise


def read_pending(path):
    """The interrupted-run record: {path relative to the root: [sha256, ...]}; {} if none."""
    data = _read_bytes(path)
    if data is None:
        return {}
    try:
        doc = json.loads(data.decode("ascii"))
    except ValueError:
        return {}
    files = doc.get("files") if isinstance(doc, dict) else None
    if not isinstance(files, dict):
        return {}
    return dict((key, [item for item in value if isinstance(item, str)])
                for key, value in files.items() if isinstance(value, list))


def render_pending(files):
    """The bytes of the interrupted-run record, or None when it holds nothing."""
    if not files:
        return None
    doc = {"schema": PENDING_SCHEMA_ID, "files": files}
    return (json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii")


def _prune(path, stops):
    """Remove the folders a removal left empty, climbing to (never into) a stop folder."""
    folder = os.path.dirname(path)
    while folder not in stops and folder != os.path.dirname(folder):
        try:
            os.rmdir(folder)
        except OSError:
            return
        folder = os.path.dirname(folder)


def _restore(path, old):
    if old is None:
        if os.path.exists(path):
            os.remove(path)
    else:
        _write_atomic(path, old)


def _shown_path(path, root):
    """A path relative to the root with forward slashes (absolute when no root is given)."""
    if root:
        try:
            path = os.path.relpath(path, root)
        except ValueError:
            pass
    return path.replace(os.sep, "/")


def link_reason(root, rel):
    """Why a root-relative path may not be used, or None.

    A symbolic link or a junction at the path or at any parent under the root, or a real
    path that leaves the root, would let a read, write or removal land outside it.
    """
    current = root
    parts = rel.split("/")
    for index, part in enumerate(parts):
        current = os.path.join(current, part)
        if is_link(current):
            return "%s is a symbolic link or a junction" % "/".join(parts[:index + 1])
    real_root = os.path.normcase(os.path.realpath(root))
    real = os.path.normcase(os.path.realpath(current))
    try:
        inside = os.path.commonpath([real_root, real]) == real_root
    except ValueError:
        inside = False
    if not inside:
        return "it resolves outside the root"
    return None


def commit(changes, journal=None, stops=(), root=None):
    """Write and remove every change of the run as one group; undo all of them on failure.

    A change is (path, data, old); data None removes the file, old is what it held (None
    when it did not exist). journal is (path, start, end, old) for the interrupted-run
    record: start is written before the first change, end replaces it after the last
    one (None removes it), and old is restored on failure. A run killed in between
    leaves start, which the next run reads (read_pending) to tell its own half-written
    files from a hand edit.
    """
    done = []
    try:
        current = None if journal is None else journal[3]
        if journal is not None and journal[1] is not None and journal[1] != journal[3]:
            _write_atomic(journal[0], journal[1])
            current = journal[1]
        for path, data, old in changes:
            if data is None:
                os.remove(path)
            else:
                _write_atomic(path, data)
            done.append((path, old))
            if data is None and stops:
                _prune(path, stops)
        if journal is not None and journal[2] != current:
            if journal[2] is None:
                os.remove(journal[0])
            else:
                _write_atomic(journal[0], journal[2])
    except OSError as exc:
        failed = []
        for path, old in reversed(done):
            try:
                _restore(path, old)
            except OSError:
                failed.append(path)
        if journal is not None:
            try:
                _restore(journal[0], journal[3])
            except OSError:
                failed.append(journal[0])
        if failed:
            names = ", ".join(_shown_path(path, root) for path in failed)
            raise WriteFailure("write failed (%s); the rollback is incomplete, %d file(s) "
                               "could not be restored: %s"
                               % (exc.strerror or exc, len(failed), names))
        raise WriteFailure("write failed (%s); every file of this run was rolled back"
                           % (exc.strerror or exc))


_SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")


def plan_orphans(existing, good, root, mode, pending):
    """What an --all run removes: the report's records that the run no longer produces.

    Returns (removals, drop_agents, drop_skills, problems). removals is a sorted list of
    root-relative paths of files that exist; drop_agents and drop_skills are the names
    whose report records go with them. Only a path the report records is ever removed:
    an agent output at its canonical path with the recorded sha256, and the files of a
    recorded skill folder that the guard accepts. Anything else is E-OUTPUT-FOREIGN and
    stays. --check lists the removals and judges nothing.
    """
    removals = set()
    drop_agents = set()
    drop_skills = set()
    problems = []
    if existing is None:
        return [], drop_agents, drop_skills, problems
    names = set(job.agent for job in good)
    listed = set()
    for job in good:
        listed.update(job.ctx["skill_names"])
    for item in existing["agents"]:
        if item["name"] in names:
            continue
        drop_agents.add(item["name"])
        for harness in HARNESSES:
            output = item["outputs"].get(harness)
            if output is None:
                continue
            rel = output["path"]
            if (not _SAFE_NAME.match(item["name"])
                    or rel != "%s/%s.md" % (AGENT_DIR[harness], item["name"])):
                problems.append(Problem(
                    "E-OUTPUT-FOREIGN", "the compile report records %s for agent %s, which "
                    "is not its output path; the compiler does not remove it"
                    % (rel, item["name"]), rel, harness))
                continue
            linked = link_reason(root, rel)
            if linked:
                problems.append(Problem(
                    "E-OUTPUT-FOREIGN", "%s: %s; the compiler does not remove through it"
                    % (rel, linked), rel, harness))
                continue
            data = _read_bytes(os.path.join(root, *rel.split("/")))
            if data is None:
                continue
            if mode != "check" and _sha(data.replace(b"\r\n", b"\n")) != output["sha256"]:
                problems.append(Problem(
                    "E-OUTPUT-FOREIGN", "%s differs from what the compiler last recorded "
                    "(edited by hand); the compiler does not remove it" % rel, rel, harness))
                continue
            removals.add(rel)
    for name, per_harness in existing.get("skills", {}).items():
        if name in listed:
            continue
        drop_skills.add(name)
        for harness in HARNESSES:
            if harness not in per_harness:
                continue
            folder = "%s/%s" % (SKILL_DIR[harness], name)
            if not _SAFE_NAME.match(name):
                problems.append(Problem(
                    "E-OUTPUT-FOREIGN", "the compile report records the skill name %s, which "
                    "is not a folder name; the compiler does not remove it" % ascii(name),
                    folder, harness))
                continue
            linked = link_reason(root, folder)
            if linked:
                problems.append(Problem(
                    "E-OUTPUT-FOREIGN", "%s: %s; the compiler does not remove through it"
                    % (folder, linked), folder, harness))
                continue
            inner = []
            forms = {}
            actual = list_folder(os.path.join(root, *folder.split("/")), inner, forms)
            if inner:
                problems.append(Problem(
                    "E-OUTPUT-FOREIGN", "%s/%s is a symbolic link or a junction; the compiler "
                    "does not remove through it" % (folder, inner[0]), folder, harness))
                continue
            reason = None if mode == "check" else skill_overwrite_problem(
                actual, per_harness[harness], pending, folder + "/", forms)
            if reason:
                problems.append(Problem(
                    "E-OUTPUT-FOREIGN", "%s: %s; the compiler does not remove it"
                    % (folder, reason), folder, harness))
                continue
            removals.update("%s/%s" % (folder, rel) for rel in actual)
    return sorted(removals), drop_agents, drop_skills, problems


# --- compile one job ----------------------------------------------------------------

def compile_job(job, tables, harnesses, root, skills_dir):
    """Fill job.files, job.ops and job.entry, or append errors to the job."""
    ctx = build_context(job.fm)
    errors = rule_errors(ctx, tables)
    natives = {}
    for harness in harnesses:
        names, problems = native_tools(ctx["tools"], harness, tables)
        errors.extend(problems)
        if not names and not problems:
            errors.append(Problem("E-TOOLS-EMPTY", "every listed tool class is absent on %s, "
                                  "so its native tool list would be empty, and an empty or "
                                  "omitted list may read as unrestricted" % harness,
                                  "$.tools", harness))
        tier = tables["tier-map"]["harnesses"][harness].get(ctx["tier"])
        if tier is None:
            errors.append(Problem("E-TIER-UNMAPPED", "model tier %s is not in tier-map.json "
                                  "for %s" % (ctx["tier"], harness), "$.model_tier", harness))
        natives[harness] = (names, tier["value"] if tier else None)
    skill_ops, records, plans, skill_problems, skill_warnings = plan_skills(
        ctx, root, skills_dir, harnesses)
    errors.extend(skill_problems)
    if errors:
        job.errors.extend(errors)
        return
    texts = {}
    if CLAUDE in harnesses:
        texts[CLAUDE] = emit_claude(job, ctx, natives, tables)
    if ANTIGRAVITY in harnesses:
        texts[ANTIGRAVITY] = emit_antigravity(job, ctx, natives, tables)
    for harness in harnesses:
        if not texts[harness].isascii():
            job.errors.append(Problem("E-ENCODING", "the %s output is not ASCII" % harness,
                                      "", harness))
            return
        job.files[harness] = ("%s/%s.md" % (AGENT_DIR[harness], ctx["name"]), texts[harness])
    try:
        job.entry = build_entry(job, ctx, tables, harnesses)
    except Problem as exc:
        job.errors.append(exc)
        job.files = {}
        return
    job.ctx = ctx
    job.skill_plans = plans
    job.skill_records = records
    job.skill_warnings = skill_warnings
    job.ops = [("agent", rel, os.path.join(root, *rel.split("/")), text.encode("ascii"))
               for rel, text in (job.files[h] for h in harnesses)] + skill_ops


def guard_outputs(job, root, harnesses):
    """E-OUTPUT-FOREIGN: never overwrite a file that carries no provenance comment."""
    for harness in harnesses:
        rel = job.files[harness][0]
        path = os.path.join(root, *rel.split("/"))
        linked = link_reason(root, rel)
        if linked:
            job.errors.append(Problem("E-OUTPUT-FOREIGN", "%s: %s; the compiler does not read, "
                                      "write or remove through it" % (rel, linked), rel, harness))
            continue
        existing = _read_bytes(path)
        same_file = os.path.exists(path) and os.path.realpath(path) == os.path.realpath(job.path)
        if same_file or (existing is not None and not has_provenance(existing)):
            job.errors.append(Problem("E-OUTPUT-FOREIGN", "%s exists without the provenance "
                                      "comment (a hand-written file or the source itself); "
                                      "the compiler does not overwrite it" % rel, rel, harness))


# --- run ----------------------------------------------------------------------------

def select_sources(args):
    paths = []
    for item in args.agent:
        if not os.path.isfile(item):
            raise UsageError("--agent %s is not a file" % item)
        paths.append(os.path.abspath(item))
    if args.all:
        for directory in args.sources:
            if not os.path.isdir(directory):
                raise UsageError("--sources %s is not a folder" % directory)
            for name in sorted(os.listdir(directory)):
                full = os.path.join(directory, name)
                if name.lower().endswith(".md") and os.path.isfile(full):
                    paths.append(os.path.abspath(full))
    unique = []
    for path in paths:
        if path not in unique:
            unique.append(path)
    if not unique:
        raise UsageError("no canonical source found in the declared folders")
    return unique


def journal_for(pending, path, changes, records, dropped_skills):
    """The interrupted-run record of this commit: (path, start, end, old) for commit().

    start adds the skill files this run writes to what an earlier interrupted run left
    (a second kill must not forget the first); end keeps only the entries of skill
    folders this run did not settle, and is None when the run settled all of them.
    """
    merged = dict((key, list(value)) for key, value in pending.items())
    wrote = False
    for kind, rel, _, data, _ in changes:
        if kind == "skill":
            wrote = True
            known = merged.setdefault(rel, [])
            if _sha(_norm(data)) not in known:
                known.append(_sha(_norm(data)))
    settled = ["%s/%s/" % (SKILL_DIR[harness], name)
               for name, per_harness in records.items() for harness in per_harness]
    settled.extend("%s/%s/" % (folder, name) for name in dropped_skills
                   for folder in SKILL_DIR.values())
    remaining = dict((key, value) for key, value in pending.items()
                     if not any(key.startswith(prefix) for prefix in settled))
    return (path, render_pending(merged) if wrote else None, render_pending(remaining),
            _read_bytes(path))


def _new_result(mode, root, harnesses):
    # "stale" is kept for consumers of the result and is always empty: a file that left
    # the skill source is removed by a compile and listed under "removed", or under
    # "drift" (check) and "pending" (dry-run) with the state "extra".
    return {"tool": "agent_compiler", "version": COMPILER_VERSION, "mode": mode,
            "ok": True, "root": root, "targets": list(harnesses), "report": None,
            "agents": [], "errors": [], "warnings": [], "drift": [], "pending": [],
            "stale": [], "removed": []}


def _abort(result, exc):
    result["ok"] = False
    result["errors"].append({"code": "E-TABLE-INVALID", "message": str(exc), "path": ""})
    return 1, result


def _row(job, status, with_outputs=False):
    outputs = [job.files[h][0] for h in HARNESSES if h in job.files] if with_outputs else []
    return {"name": job.agent, "source": job.label, "status": status,
            "outputs": outputs, "skills": job.ctx["skill_names"] if job.ctx else []}


def _display_path(path, root):
    if os.path.splitdrive(path)[0] != os.path.splitdrive(root)[0]:
        return path
    return os.path.relpath(path, root).replace(os.sep, "/")


def _finish(args, result):
    result["agents"].sort(key=lambda item: (item["name"], item["source"]))
    result["ok"] = not result["errors"] and not result["drift"]
    code = 0 if result["ok"] else 1
    if args.strict_warnings and result["warnings"]:
        code = 1
        result["ok"] = False
    return code, result


def report_link_problems(root, report_path):
    """E-OUTPUT-FOREIGN for a report or journal path that runs through a link or junction.

    Under the root every component is checked (link_reason); outside it only the report's
    own folder and the two files can be tested.
    """
    problems = []
    for path in (report_path, report_path + PENDING_SUFFIX):
        shown = _display_path(path, root)
        try:
            inside = os.path.commonpath([os.path.normcase(root),
                                         os.path.normcase(path)]) == os.path.normcase(root)
        except ValueError:
            inside = False
        if inside:
            linked = link_reason(root, os.path.relpath(path, root).replace(os.sep, "/"))
        elif is_link(os.path.dirname(path)) or is_link(path):
            linked = "the report folder or file is a symbolic link or a junction"
        else:
            linked = None
        if linked:
            problems.append(Problem("E-OUTPUT-FOREIGN", "%s: %s; the compiler does not read or "
                                    "write the report through it" % (shown, linked), shown))
    return problems


def run(args):
    """Compile, check or dry-run the declared sources; return (exit code, result)."""
    root = os.path.abspath(args.root) if args.root else REPO_ROOT
    harnesses = TARGETS[args.target]
    mode = "check" if args.check else ("dry-run" if args.dry_run else "compile")
    result = _new_result(mode, root, harnesses)
    skills_dir = os.path.abspath(args.skills_dir) if args.skills_dir \
        else os.path.join(root, "skills")
    report_path = os.path.abspath(args.report) if args.report \
        else os.path.join(root, *DEFAULT_REPORT.split("/"))
    try:
        tables = load_tables(args.tables or DEFAULT_TABLES)
        source_schema = load_schema(AGENT_SOURCE_SCHEMA_FILE)
        report_schema = load_schema(REPORT_SCHEMA_FILE)
    except TableError as exc:
        return _abort(result, exc)
    unsafe = report_link_problems(root, report_path)
    if unsafe:
        result["report"] = _display_path(report_path, root)
        result["errors"].extend(problem.record() for problem in unsafe)
        return _finish(args, result)
    try:
        existing = read_report(report_path, report_schema)
    except TableError as exc:
        if mode != "check":
            return _abort(result, exc)
        existing = None     # --check reads an invalid report as drift and never merges into it
    pending_path = report_path + PENDING_SUFFIX
    pending = read_pending(pending_path)
    jobs = [load_job(path) for path in select_sources(args)]
    for job in jobs:
        validate_job(job, source_schema)
    find_collisions(jobs)
    for job in jobs:
        if not job.errors:
            compile_job(job, tables, harnesses, root, skills_dir)
        if not job.errors:
            guard_outputs(job, root, harnesses)
        if not job.errors:
            guard_skills(job, root, harnesses, existing, mode, pending)
    for job in jobs:
        for problem in job.errors:
            result["errors"].append(problem.record(job.agent))
    good = [job for job in jobs if not job.errors]
    for job in good:
        for warning in job.entry["warnings"]:
            result["warnings"].append(dict(warning, agent=job.agent))
        for warning in job.skill_warnings:
            result["warnings"].append(dict(warning, agent=job.agent))
    if result["errors"]:
        # A run is all-or-nothing: one failing agent means nothing is written.
        for job in jobs:
            result["agents"].append(_row(job, "error" if job.errors else "skipped"))
        return _finish(args, result)
    ops = []
    records = {}
    extra_files = set()
    for job in good:
        ops.extend(job.ops)
        extra_files.update(job.extra_files)
        for name, per_harness in job.skill_records.items():
            for harness, files in per_harness.items():
                records.setdefault(name, {})[harness] = files
    dropped_agents, dropped_skills = set(), set()
    if args.all:
        orphans, dropped_agents, dropped_skills, problems = plan_orphans(
            existing, good, root, mode, pending)
        extra_files.update(orphans)
        if problems:
            for problem in problems:
                result["errors"].append(problem.record())
            for job in jobs:
                result["agents"].append(_row(job, "skipped"))
            return _finish(args, result)
    try:
        report_bytes = build_report(existing, [job.entry for job in good], records,
                                    harnesses, report_schema, dropped_agents, dropped_skills)
    except TableError as exc:
        return _abort(result, exc)
    result["report"] = _display_path(report_path, root)
    # The report goes last: a run killed before it leaves a report that still records
    # the files already removed, which the next run reads as nothing left to do.
    changes = pending_changes(ops)
    report_changes = pending_changes([("report", result["report"], report_path,
                                       report_bytes)])
    changed = set(item[1] for item in changes + report_changes)
    removals = []
    for rel in sorted(extra_files):
        path = os.path.join(root, *rel.split("/"))
        old = _read_bytes(path)
        if old is not None:
            removals.append((rel, path, old))
    # Last line of defence: every target, and each folder between the root and it, is checked.
    unsafe = []
    for rel in sorted(set([item[1] for item in changes] + [item[0] for item in removals])):
        linked = link_reason(root, rel)
        if linked:
            unsafe.append(Problem("E-OUTPUT-FOREIGN", "%s: %s; the compiler does not write or "
                                  "remove through it" % (rel, linked), rel))
    if unsafe:
        for problem in unsafe:
            result["errors"].append(problem.record())
        for job in jobs:
            result["agents"].append(_row(job, "skipped"))
        return _finish(args, result)
    if mode == "compile":
        writes = [(path, data, old) for _, _, path, data, old in changes]
        steps = writes + [(path, None, old) for _, path, old in removals] \
            + [(path, data, old) for _, _, path, data, old in report_changes]
        try:
            commit(steps, journal_for(pending, pending_path, changes, records, dropped_skills),
                   tuple(os.path.join(root, *d.split("/"))
                         for d in list(SKILL_DIR.values()) + list(AGENT_DIR.values())), root)
        except WriteFailure as exc:
            result["errors"].append({"code": "E-WRITE-FAILED", "message": str(exc),
                                     "path": result["report"]})
            for job in good:
                result["agents"].append(_row(job, "error"))
            return _finish(args, result)
        result["removed"] = [rel for rel, _, _ in removals]
    else:
        key = "drift" if mode == "check" else "pending"
        for kind, rel, path, data, old in changes + report_changes:
            item = {"path": rel, "state": "missing" if old is None else "differs"}
            if old is not None and kind != "skill":
                item["first_difference_line"] = _first_difference(old, data)
            result[key].append(item)
        for rel, _, _ in removals:
            result[key].append({"path": rel, "state": "extra"})
    status_word = {"compile": "written", "dry-run": "would-write", "check": "drift"}[mode]
    for job in good:
        touched = any(op[1] in changed for op in job.ops) or bool(job.extra_files)
        status = status_word if touched else ("ok" if mode == "check" else "unchanged")
        result["agents"].append(_row(job, status, True))
    return _finish(args, result)


def run_migrate(args):
    """Print each declared source in the subset form (a legacy source is rewritten)."""
    root = os.path.abspath(args.root) if args.root else REPO_ROOT
    result = _new_result("migrate", root, TARGETS[args.target])
    result["migrate"] = []
    for path in select_sources(args):
        job = Job(path)
        try:
            text, job.sha = read_source_text(path)
            lines, body, _ = split_source(text)
            values, hits = parse_frontmatter_lines(lines, 2, True)
        except Problem as exc:
            result["errors"].append(exc.record(job.stem))
            continue
        except ParseError as exc:
            result["errors"].append(Problem("E-SRC-PARSE", exc.detail,
                                            "line %d" % exc.line).record(job.stem))
            continue
        for number, key in hits:
            result["warnings"].append({
                "code": "W-LEGACY-LIST", "harness": "", "field": key, "agent": job.stem,
                "message": "line %d: key %s was read in legacy mode (a bare word or a flow "
                           "list)" % (number, key)})
        head = ["---"] + ["%s: %s" % (key, _json_text(value)) for key, value in values.items()]
        head.append("---")
        result["migrate"].append({"source": job.label, "legacy_lines": [n for n, _ in hits],
                                  "text": "\n".join(head) + "\n" + body})
    result["ok"] = not result["errors"]
    return (0 if result["ok"] else 1), result


# --- command line -------------------------------------------------------------------

def print_result(result, as_json):
    if as_json:
        _out(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
        return
    mode = result["mode"]
    if mode == "migrate":
        many = len(result["migrate"]) > 1
        for item in result["migrate"]:
            if many:
                _out("# file: %s" % item["source"])
            sys.stdout.write(_asc(item["text"]))
        for error in result["errors"]:
            _err("[ERROR] %s %s %s: %s" % (error["code"], error.get("agent", ""),
                                          error["path"], error["message"]))
        for warning in result["warnings"]:
            _err("[WARN] %s %s %s: %s" % (warning["code"], warning.get("agent", ""),
                                         warning["field"], warning["message"]))
        return
    _out("[COMPILER] mode=%s root=%s targets=%s"
         % (mode, result["root"], ",".join(result["targets"])))
    for item in result["agents"]:
        if item["status"] == "skipped":
            _out("  [SKIPPED] %s (the run failed, nothing was written)" % item["name"])
        elif item["status"] != "error":
            _out("  [OK] %s -> %s (%s)" % (item["name"], ", ".join(item["outputs"]),
                                          item["status"]))
    for error in result["errors"]:
        where = " (%s)" % error["harness"] if error.get("harness") else ""
        _out("  [ERROR] %s %s %s%s: %s" % (error["code"], error.get("agent", ""),
                                          error["path"], where, error["message"]))
    for warning in result["warnings"]:
        where = " (%s)" % warning["harness"] if warning["harness"] else ""
        _out("  [WARN] %s %s %s%s: %s" % (warning["code"], warning.get("agent", ""),
                                         warning["field"], where, warning["message"]))
    for tag, key in (("DRIFT", "drift"), ("WOULD-WRITE", "pending")):
        for item in result[key]:
            extra = ""
            if "first_difference_line" in item:
                extra = " (first difference at line %d)" % item["first_difference_line"]
            shown = "WOULD-REMOVE" if key == "pending" and item["state"] == "extra" else tag
            _out("  [%s] %s: %s%s" % (shown, item["path"], item["state"], extra))
    for path in result["removed"]:
        _out("  [REMOVED] %s (the compiler recorded it and no longer produces it)" % path)
    _out("[COMPILER] %d agent(s), %d error(s), %d warning(s), %d drift, %d pending write(s)"
         % (len(result["agents"]), len(result["errors"]), len(result["warnings"]),
            len(result["drift"]), len(result["pending"])))
    if result.get("report"):
        _out("[COMPILER] report: %s" % result["report"])
    bad = len([i for i in result["agents"] if i["status"] == "error"])
    if bad:
        _out("[COMPILER] %d agent(s) produced no output and the run wrote nothing" % bad)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="agent_compiler.py",
        description="Compile canonical agent sources (Markdown with a bounded JSON-like "
                    "frontmatter) to .claude/agents/<name>.md and .agents/agents/<name>.md, "
                    "with compile-report.json and the registration of the skills the agents "
                    "list. Only declared sources are read; a run is all-or-nothing.",
        epilog="Exit status: 0 clean, 1 error or drift, 2 usage error.")
    parser.add_argument("--sources", action="append", default=[], metavar="DIR",
                        help="folder of canonical sources (repeatable, no default); "
                             "used with --all")
    parser.add_argument("--all", action="store_true",
                        help="compile every .md file of the --sources folders")
    parser.add_argument("--agent", action="append", default=[], metavar="FILE",
                        help="compile one source file (repeatable)")
    parser.add_argument("--target", choices=["claude", "antigravity", "all"], default="all",
                        help="harness to compile for (default all)")
    parser.add_argument("--root", metavar="DIR", default=None,
                        help="folder that receives .claude/ and .agents/ and the report "
                             "(default: the repository root)")
    parser.add_argument("--skills-dir", metavar="DIR", default=None,
                        help="folder that holds the skill folders (default <root>/skills)")
    parser.add_argument("--tables", metavar="DIR", default=None,
                        help="folder of the five mapping tables "
                             "(default scripts/harness/tables)")
    parser.add_argument("--report", metavar="FILE", default=None,
                        help="report path (default <root>/scripts/harness/"
                             "compile-report.json); the entries of the run are merged into "
                             "it and the other entries are kept")
    parser.add_argument("--check", action="store_true",
                        help="write nothing; exit 1 on drift against a fresh compile")
    parser.add_argument("--dry-run", action="store_true",
                        help="compile in memory and write nothing")
    parser.add_argument("--migrate", action="store_true",
                        help="print each source in the frontmatter subset and write nothing")
    parser.add_argument("--strict-warnings", action="store_true",
                        help="exit 1 when there is any warning")
    parser.add_argument("--json", action="store_true",
                        help="print the result as JSON instead of text")
    parser.add_argument("--output-antigravity-json", metavar="PATH", default=None,
                        help="RETIRED: fails with E-RETIRED-FLAG (design-toolchain.md 2.4)")
    return parser


def check_usage(args):
    if args.sources and not args.all:
        raise UsageError("--sources needs --all")
    if args.all and not args.sources:
        raise UsageError("--all needs at least one --sources DIR (there is no default folder)")
    if not args.all and not args.agent:
        raise UsageError("declare what to compile: --all with --sources, or --agent FILE")
    if args.migrate and (args.check or args.dry_run):
        raise UsageError("--migrate cannot be combined with --check or --dry-run")


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.output_antigravity_json is not None:
        result = _new_result("retired-flag", "", ())
        result["ok"] = False
        result["errors"].append({
            "code": "E-RETIRED-FLAG", "path": "--output-antigravity-json",
            "message": "the flag is retired: Antigravity registers agents as files in "
                       ".agents/agents/ (design-toolchain.md section 2.4) and the catalog "
                       ".gemini/compiled_subagents.json is no longer written; use "
                       "--target antigravity"})
        if args.json:
            print_result(result, True)
        else:
            _err("[ERROR] E-RETIRED-FLAG: %s" % result["errors"][0]["message"])
        return 1
    try:
        check_usage(args)
        code, result = run_migrate(args) if args.migrate else run(args)
    except UsageError as exc:
        parser.error(str(exc))
        return 2
    except WriteFailure as exc:
        _err("[ERROR] %s" % exc)
        return 1
    print_result(result, args.json)
    return code


if __name__ == "__main__":
    sys.exit(main())
