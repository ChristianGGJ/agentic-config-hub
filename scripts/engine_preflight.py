#!/usr/bin/env python3
"""Engine preflight: is every engine at or above its version floor?

Design: design-toolchain.md section 6.3, control CTL-19, decision D-07.

A person or CI runs it before a session. No hook calls it (D-27) and it keeps no
state. For each requested engine it discovers the installed version, compares it
numerically, component by component, with the floor in
scripts/harness/version-floors.json, and reports the version, the floor, the
mechanisms that set the floor and a verdict.

Engines and how each version is read (design 6.2, R4):

    claude-code-cli      '<binary> --version'. With no --claude-bin, every claude,
                         claude.cmd and claude.exe on PATH and at the known install
                         locations (~/.local/bin and the npm global folder, APPDATA/npm)
                         is read: one row per binary, none picked over another, so a
                         stale binary that is not on PATH is still seen (PC-03, F-02).
                         A relative PATH entry is skipped and a binary reached by two
                         routes is listed once. --claude-bin narrows the check to the
                         one binary named. No binary found is unknown.
    claude-code-desktop  the 'version' field of the newest session line whose
                         entrypoint is claude-desktop, searched in the session JSONL
                         files under CLAUDE_CONFIG_DIR/projects (default
                         ~/.claude/projects). A line of any other entrypoint never counts
                         as desktop and none found is unknown. --transcript names one
                         file instead.
    antigravity-app      ProductVersion of Antigravity.exe, read with PowerShell
                         without opening the app (default: the LOCALAPPDATA folder,
                         Programs/Antigravity/Antigravity.exe; --app-exe names one).
                         A four-part value is reduced to three.
    agy                  'agy --version' (default: LOCALAPPDATA/agy/bin/agy.exe on
                         Windows, ~/.local/bin/agy elsewhere; --agy-bin names one).
                         The output is parsed defensively and a failing command is
                         never trusted.

The floors file is checked against scripts/harness/schemas/version-floors.schema.json
through schema_lite when it is loaded; a file that fails the schema, or is not JSON,
is a usage error (exit 2) and no engine is read.

Verdicts:

    ok                      at or above the floor of the engine
    below-floor             below the floor; the mechanisms that set it are named
    below-documented-range  Claude Code only. Older than the lower bound of the
                            documented range of the managed keys: the min_version of
                            the M-CC-006 row of the floors file (CC-05; 2.1.283 today).
                            This is the one definition. key_honoured_from, the oldest
                            engine observed honouring the key, stays null until probes
                            set it and can only raise that bound, never replace it. An
                            engine at or above the bound but below the floor is
                            below-floor.
    unknown                 the version could not be discovered or parsed, or a table
                            value the verdict needs is unusable. Never ok.
    above-ceiling           above verified_ceiling. A notice; a failure only with
                            --ceiling refuse (OI-27). While the ceiling is null, an
                            engine above the reference is ok with a notice, and
                            --ceiling refuse has nothing to refuse.

A notice that re-verification is due (T1) is printed for an engine above the verified
ceiling, or above the reference while the ceiling is null.

Exit status: 0 when every verdict is ok or above-ceiling, 1 when any verdict is
below-floor, below-documented-range or unknown (or above-ceiling under --ceiling
refuse), 2 on a usage error or an unusable floors file. Every binary found counts: one
stale binary among several current ones fails the run.

Output: ASCII text, or with --json one stable document (sorted keys, no timestamps).
Python 3.8+ standard library only, offline, deterministic. The only processes it
starts are '<binary> --version' and one PowerShell read of a version resource.

Usage:

    python scripts/engine_preflight.py --json
    python scripts/engine_preflight.py check --harness agy
    python scripts/engine_preflight.py --claude-bin PATH_TO_CLAUDE --harness claude-code
"""

import argparse
import calendar
import collections
import datetime
import json
import os
import re
import subprocess
import sys

import schema_lite

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FLOORS = os.path.join(HERE, "harness", "version-floors.json")
DEFAULT_FLOORS_LABEL = "scripts/harness/version-floors.json"
FLOORS_SCHEMA_FILE = os.path.join(HERE, "harness", "schemas", "version-floors.schema.json")
REPORT_SCHEMA = "engine-preflight/1"

OK = "ok"
BELOW_FLOOR = "below-floor"
BELOW_RANGE = "below-documented-range"
UNKNOWN = "unknown"
ABOVE_CEILING = "above-ceiling"
VERDICTS = (OK, BELOW_FLOOR, BELOW_RANGE, UNKNOWN, ABOVE_CEILING)
FAILING = (BELOW_FLOOR, BELOW_RANGE, UNKNOWN)

CLAUDE = "claude-code"
APP = "antigravity-app"
AGY = "agy"
HARNESSES = (CLAUDE, APP, AGY)

# The floors-file row whose min_version is the lower bound of the documented range of
# the managed keys (CC-05). The definition of below-documented-range rests on it.
RANGE_MECHANISM = "M-CC-006"

# The names searched in every folder, and the entrypoint that marks a desktop line.
CLAUDE_NAMES = ("claude", "claude.cmd", "claude.exe")
DESKTOP_ENTRYPOINT = "claude-desktop"
DESKTOP_METHOD = "version field of the session JSONL"

COMMAND_TIMEOUT = 30
POWERSHELL_TIMEOUT = 60
TAIL_START = 256 * 1024
TAIL_LIMIT = 8 * 1024 * 1024
# At most this many of the newest session files are scanned for a desktop line, and a
# file whose last write is this many seconds older than the best line found is skipped:
# a file cannot hold a line newer than its own last write.
SCAN_FILES = 40
SKEW_SECONDS = 60
PATH_VARIABLE = "ENGINE_PREFLIGHT_EXE"
POWERSHELL_COMMAND = "(Get-Item -LiteralPath $env:ENGINE_PREFLIGHT_EXE).VersionInfo.ProductVersion"

# One engine per kind of row in the report. 'surfaces' are the surface names of the
# floors file that the engine serves (its floor is the highest of them); 'reduce' allows
# a four-part version to be reduced to three (the Antigravity products only). The CLI
# engine yields one row per binary found.
EngineSpec = collections.namedtuple("EngineSpec", "id harness label surfaces reduce")
ENGINES = (
    EngineSpec("claude-code-cli", CLAUDE, "Claude Code CLI", ("cli-native",), False),
    EngineSpec("claude-code-desktop", CLAUDE, "Claude Code desktop", ("desktop",), False),
    EngineSpec("antigravity-app", APP, "Antigravity app", ("app",), True),
    EngineSpec("agy", AGY, "agy", ("tui", "headless"), True),
)

# What discovery found: the raw text, how it was read, from where, a note, and the
# reason it failed (None when it did not).
Reading = collections.namedtuple("Reading", "text method source detail error")

# A version token: three or four dot-separated numbers that are not part of a longer
# word, number or pre-release tag. Anything else is not a reading.
_TOKEN = re.compile(r"(?<![\w.-])v?(\d+(?:\.\d+){2,3})(?![\w-]|\.\d)")
_STRICT = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+\Z")


class FloorsError(Exception):
    """The floors file cannot be used at all (a usage error, exit 2)."""


# --- small helpers ---------------------------------------------------------------

def _asc(text):
    return str(text).encode("ascii", "backslashreplace").decode("ascii")


def _out(text=""):
    sys.stdout.write(_asc(text) + "\n")


def _show(text, limit=60):
    shown = ascii(text[:limit])
    return shown + "..." if len(text) > limit else shown


def _dedupe(items):
    seen = set()
    kept = []
    for item in items:
        if item not in seen:
            seen.add(item)
            kept.append(item)
    return kept


def fmt(parts):
    return ".".join(str(part) for part in parts)


def _tuple(text):
    """A strict x.y.z string as a tuple of integers, else None."""
    if isinstance(text, str) and _STRICT.match(text.strip()):
        return tuple(int(part) for part in text.strip().split("."))
    return None


def _failed(method, source, error):
    return Reading(None, method, source or "", "", error)


# --- version parsing -------------------------------------------------------------

def parse_version(text, reduce=False):
    """Return (version_tuple, None) or (None, reason).

    The version is the one distinct x.y.z token of the text. Several different tokens
    are ambiguous and no token is no reading. A four-part token is reduced to three
    when 'reduce' is set (Antigravity) and refused otherwise.
    """
    if text is None or not text.strip():
        return None, "the reading is empty"
    found = []
    for match in _TOKEN.finditer(text):
        parts = tuple(int(part) for part in match.group(1).split("."))
        if reduce and len(parts) == 4:
            parts = parts[:3]
        if parts not in found:
            found.append(parts)
    if not found:
        return None, "no version number in %s" % _show(text)
    if len(found) > 1:
        return None, "ambiguous reading, several versions: %s" % ", ".join(fmt(p) for p in found)
    if len(found[0]) == 4:
        return None, "four-part version %s is not a version of this engine" % fmt(found[0])
    return found[0], None


# --- discovery: commands ---------------------------------------------------------

def run_command(argv, timeout=COMMAND_TIMEOUT, env=None):
    """Run argv with stdin closed; return (exit_code, stdout, stderr) as text."""
    proc = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=timeout, env=env)
    return (proc.returncode, proc.stdout.decode("utf-8", "replace"),
            proc.stderr.decode("utf-8", "replace"))


def _version_output(binary, runner):
    """Run '<binary> --version'; return (text, None) or (None, reason).

    The binary must be an existing file and is run by its absolute path, so PATH is
    never consulted. A non-zero exit means the output is not a version output.
    """
    if not binary or not os.path.isfile(binary):
        bare = not binary or (os.sep not in binary and "/" not in binary)
        return None, "binary not found: %s%s" % (
            _show(binary or "", 200), "; a bare name is never looked up on PATH" if bare else "")
    try:
        code, out, err = runner([os.path.abspath(binary), "--version"])
    except (OSError, subprocess.SubprocessError) as exc:
        return None, "could not run the binary: %s" % _show(str(exc), 200)
    if code != 0:
        return None, "'--version' exited with code %s" % code
    text = out if out.strip() else err
    if not text.strip():
        return None, "'--version' printed nothing"
    return text, None


def discover_claude_cli(binary, runner=None):
    """The reading of one named Claude Code binary."""
    method = "claude --version"
    if not binary:
        return _failed(method, "", "no binary was named")
    text, error = _version_output(binary, runner or run_command)
    if error:
        return _failed(method, binary, error)
    return Reading(text, method, binary, "", None)


def _runnable(path):
    """True for a file that the operating system can run directly."""
    if not os.path.isfile(path):
        return False
    if os.name == "nt":
        return os.path.splitext(path)[1].lower() in (".cmd", ".exe")
    return os.access(path, os.X_OK)


def claude_candidates(path_env, home, appdata):
    """Every Claude Code binary on PATH and at the known install locations.

    Order: the PATH folders as listed, then ~/.local/bin, then APPDATA/npm. Each folder
    is searched for claude, claude.cmd and claude.exe; a file the system cannot run
    directly (an extensionless shim on Windows) is skipped. A relative PATH entry is
    skipped, so the working folder is never searched, and a binary reached by two
    routes is listed once.
    """
    folders = []
    for entry in (path_env or "").split(os.pathsep):
        entry = entry.strip().strip('"')
        if entry and os.path.isabs(entry):
            folders.append(entry)
    folders.append(os.path.join(home, ".local", "bin"))
    if appdata:
        folders.append(os.path.join(appdata, "npm"))
    found = []
    seen = set()
    for folder in folders:
        for name in CLAUDE_NAMES:
            path = os.path.join(folder, name)
            if not _runnable(path):
                continue
            key = os.path.normcase(os.path.realpath(path))
            if key not in seen:
                seen.add(key)
                found.append(path)
    return found


def discover_claude_binaries(path_env=None, home=None, appdata=None, runner=None):
    """One reading per Claude Code binary found; none is picked over another."""
    found = claude_candidates(
        os.environ.get("PATH", "") if path_env is None else path_env,
        os.path.expanduser("~") if home is None else home,
        os.environ.get("APPDATA") if appdata is None else appdata)
    if not found:
        return [_failed("claude --version", "", "no claude binary was found on PATH or at the "
                        "known install locations (~/.local/bin and the npm global folder); "
                        "name one with --claude-bin")]
    return [discover_claude_cli(path, runner) for path in found]


def discover_agy(binary, runner=None):
    method = "agy --version"
    if not binary:
        return _failed(method, "", "no agy location is known on this system: pass --agy-bin")
    text, error = _version_output(binary, runner or run_command)
    if error:
        return _failed(method, binary, error)
    return Reading(text, method, binary, "", None)


def powershell_path():
    root = os.environ.get("SystemRoot") or os.environ.get("windir")
    if not root:
        return None
    path = os.path.join(root, "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
    return path if os.path.isfile(path) else None


def read_product_version(path, runner=None):
    """ProductVersion of an executable, read with PowerShell (R4)."""
    method = "ProductVersion of the executable"
    if not path:
        return _failed(method, "", "no location for the executable is known on this "
                                   "system: pass --app-exe")
    if not os.path.isfile(path):
        return _failed(method, path, "executable not found: %s" % _show(path, 200))
    shell = powershell_path()
    if shell is None:
        return _failed(method, path, "reading a version resource needs Windows PowerShell, "
                                     "which was not found")
    env = dict(os.environ)
    env[PATH_VARIABLE] = os.path.abspath(path)
    argv = [shell, "-NoProfile", "-NonInteractive", "-Command", POWERSHELL_COMMAND]
    try:
        code, out, err = (runner or run_command)(argv, timeout=POWERSHELL_TIMEOUT, env=env)
    except (OSError, subprocess.SubprocessError) as exc:
        return _failed(method, path, "could not run PowerShell: %s" % _show(str(exc), 200))
    if code != 0:
        return _failed(method, path, "PowerShell exited with code %s" % code)
    text = out.strip()
    if not text:
        return _failed(method, path, "the version resource has no ProductVersion")
    return Reading(text, method, path, "", None)


def discover_app(path, runner=None):
    return read_product_version(path, runner)


# --- discovery: the desktop engine (session JSONL) -------------------------------

def default_config_dir(environ=None):
    """The Claude Code configuration folder: CLAUDE_CONFIG_DIR when it is set."""
    environ = os.environ if environ is None else environ
    custom = environ.get("CLAUDE_CONFIG_DIR")
    if custom:
        return os.path.expanduser(custom)
    return os.path.join(os.path.expanduser("~"), ".claude")


def default_projects_dir(environ=None):
    return os.path.join(default_config_dir(environ), "projects")


def session_files(root):
    """(mtime, path) of every *.jsonl directly inside a project folder of root, newest first."""
    found = []
    try:
        projects = sorted(os.listdir(root))
    except OSError:
        return found
    for name in projects:
        folder = os.path.join(root, name)
        try:
            entries = sorted(os.listdir(folder))
        except OSError:
            continue
        for entry in entries:
            if not entry.endswith(".jsonl"):
                continue
            path = os.path.join(folder, entry)
            try:
                if os.path.isfile(path):
                    found.append((os.path.getmtime(path), path))
            except OSError:
                continue
    found.sort(reverse=True)
    return found


def _epoch(stamp):
    """Seconds since the epoch of a UTC ISO-8601 time such as 2026-10-10T06:26:27.843Z, or None."""
    if not isinstance(stamp, str):
        return None
    try:
        moment = datetime.datetime.strptime(stamp[:19], "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return None
    return calendar.timegm(moment.timetuple())


def _field(value):
    return _show(value, 40) if isinstance(value, str) else "none"


def _desktop_line(raw):
    """(version, note, time) of a JSONL line that has the desktop entrypoint and a version, else None."""
    raw = raw.strip()
    if not raw:
        return None
    try:
        obj = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(obj, dict) or obj.get("entrypoint") != DESKTOP_ENTRYPOINT:
        return None
    version = obj.get("version")
    if not isinstance(version, str) or not version.strip():
        return None
    stamp = obj.get("timestamp")
    note = "entrypoint %s, line time %s" % (_field(obj.get("entrypoint")), _field(stamp))
    return version, note, stamp if isinstance(stamp, str) else None


def _scan_tail(path, limit):
    """Scan the tail of a session JSONL backwards for its newest desktop line.

    Returns (found, scanned): found is (version, note, time) or None, and scanned is
    the size of the last window read (0 for an empty file). The window grows fourfold up
    to the limit, so one very long line cannot hide the version, and a partial last
    line (a session being written) is skipped. Raises OSError.
    """
    size = os.path.getsize(path)
    if size == 0:
        return None, 0
    window = min(TAIL_START, size)
    while True:
        with open(path, "rb") as handle:
            handle.seek(size - window)
            chunk = handle.read(window)
        lines = chunk.split(b"\n")
        if window < size:
            lines = lines[1:]
        for raw in reversed(lines):
            found = _desktop_line(raw)
            if found is not None:
                return found, window
        if window >= size or window >= limit:
            return None, window
        window = min(window * 4, size)


def read_transcript(path):
    """The newest desktop line of one named session JSONL (the --transcript reading)."""
    try:
        found, scanned = _scan_tail(path, TAIL_LIMIT)
    except OSError as exc:
        return _failed(DESKTOP_METHOD, path, "session JSONL not readable: %s"
                       % _show(str(exc), 200))
    if found is not None:
        return Reading(found[0], DESKTOP_METHOD, path, found[1], None)
    if scanned == 0:
        return _failed(DESKTOP_METHOD, path, "the session JSONL is empty")
    return _failed(DESKTOP_METHOD, path, "no line with entrypoint %s and a version field in "
                   "the last %d bytes of the session JSONL" % (DESKTOP_ENTRYPOINT, scanned))


def discover_claude_desktop(transcript, projects_dir):
    """The newest line with the desktop entrypoint, in a named file or across the sessions."""
    if transcript:
        return read_transcript(transcript)
    files = session_files(projects_dir) if projects_dir else []
    if not files:
        return _failed(DESKTOP_METHOD, projects_dir, "no session JSONL found under %s"
                       % _show(projects_dir or "", 200))
    best = None
    best_time = None
    examined = 0
    for mtime, path in files:
        if best_time is not None and mtime < best_time - SKEW_SECONDS:
            break
        if examined >= SCAN_FILES:
            break
        examined += 1
        try:
            found, _ = _scan_tail(path, TAIL_LIMIT)
        except OSError:
            continue
        if found is None:
            continue
        moment = _epoch(found[2])
        if best is None or (moment is not None and (best_time is None or moment > best_time)):
            best = (path, found)
            best_time = moment
    if best is None:
        return _failed(DESKTOP_METHOD, projects_dir, "no line with entrypoint %s in the newest "
                       "%d session files under %s"
                       % (DESKTOP_ENTRYPOINT, examined, _show(projects_dir, 200)))
    return Reading(best[1][0], DESKTOP_METHOD, best[0], best[1][1], None)


# --- discovery: defaults and dispatch --------------------------------------------

def default_app_path():
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        return None
    return os.path.join(base, "Programs", "Antigravity", "Antigravity.exe")


def default_agy_path():
    base = os.environ.get("LOCALAPPDATA")
    if base:
        return os.path.join(base, "agy", "bin", "agy.exe")
    return os.path.join(os.path.expanduser("~"), ".local", "bin", "agy")


def _expand(path):
    return os.path.expanduser(path) if path else path


def discover(spec, args):
    """The readings of one engine, as a list; the discovery functions are looked up at call time."""
    if spec.id == "claude-code-cli":
        if args.claude_bin:
            return [discover_claude_cli(_expand(args.claude_bin))]
        return discover_claude_binaries()
    if spec.id == "claude-code-desktop":
        return [discover_claude_desktop(_expand(args.transcript), default_projects_dir())]
    if spec.id == "antigravity-app":
        return [discover_app(_expand(args.app_exe) or default_app_path())]
    return [discover_agy(_expand(args.agy_bin) or default_agy_path())]


# --- the floors file -------------------------------------------------------------

def load_floors(path):
    """Load the floors file and check it against its schema; raise FloorsError if unusable."""
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise FloorsError("cannot read the floors file %s: %s" % (_show(path, 200), exc))
    try:
        data = schema_lite.loads(raw)
    except schema_lite.LoadError as exc:
        raise FloorsError("the floors file %s is not strict JSON: %s" % (_show(path, 200), exc))
    try:
        schema = schema_lite.load_file(FLOORS_SCHEMA_FILE)
    except schema_lite.LoadError as exc:
        raise FloorsError("cannot load the floors schema: %s" % exc)
    try:
        violations = schema_lite.validate(data, schema)
    except schema_lite.SchemaError as exc:
        raise FloorsError("the floors schema is outside the subset RS-1: %s" % exc)
    if violations:
        shown = "; ".join("%s %s: %s" % (item.path, item.keyword, item.message)
                          for item in violations[:5])
        more = len(violations) - 5
        raise FloorsError("the floors file %s does not match version-floors.schema.json: %s%s"
                          % (_show(path, 200), shown, " (and %d more)" % more if more > 0 else ""))
    return data


def _mechanisms(section):
    index = {}
    items = section.get("mechanisms")
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                index[item["id"]] = item
    return index


def engine_floor(section, spec):
    """(floor, mechanism_ids, None) for an engine, or (None, [], reason).

    The floor of an engine is the highest engine_floor of the surfaces it serves, and
    the mechanisms that set it are the set_by lists of the surfaces at that floor.
    """
    surfaces = section.get("surfaces")
    if not isinstance(surfaces, dict):
        return None, [], "the harness section has no surfaces object"
    best = None
    ids = []
    for name in spec.surfaces:
        entry = surfaces.get(name)
        if not isinstance(entry, dict):
            return None, [], "no surface %s in the floors file" % name
        floor = _tuple(entry.get("engine_floor"))
        if floor is None:
            return None, [], "surface %s has no engine_floor that is a version x.y.z" % name
        setters = entry.get("set_by")
        setters = [item for item in setters if isinstance(item, str)] \
            if isinstance(setters, list) else []
        if best is None or floor > best:
            best = floor
            ids = list(setters)
        elif floor == best:
            ids.extend(item for item in setters if item not in ids)
    return best, ids, None


def describe(section, ids):
    """The mechanisms that set a floor, resolved against the mechanisms list."""
    index = _mechanisms(section)
    items = []
    for ident in ids:
        row = index.get(ident) or {}
        text = row.get("mechanism")
        bound = row.get("min_version")
        items.append({"id": ident,
                      "mechanism": text if isinstance(text, str) else None,
                      "min_version": bound if isinstance(bound, str) else None})
    return items


def range_bound(section):
    """(bound, label, None) for the documented range of the managed keys, or (None, None, reason).

    The bound is the min_version of the M-CC-006 row. key_honoured_from, when set,
    can only raise it.
    """
    row = _mechanisms(section).get(RANGE_MECHANISM)
    bound = _tuple(row.get("min_version")) if row else None
    if bound is None:
        return None, None, ("the floors file has no %s row with a min_version, which "
                            "defines the documented range of the managed keys (CC-05)"
                            % RANGE_MECHANISM)
    label = ("the lower bound of the documented range of the managed keys (CC-05, %s)"
             % RANGE_MECHANISM)
    key = section.get("key_honoured_from")
    if key is not None:
        tightened = _tuple(key)
        if tightened is None:
            return None, None, ("key_honoured_from %s is neither null nor a version x.y.z"
                                % _show(str(key), 40))
        if tightened > bound:
            bound = tightened
            label = "key_honoured_from, the oldest engine observed honouring the key"
    return bound, label, None


def _block_version(section, block, field):
    """(tuple or None, problem or None) for section[block][field]; null is allowed."""
    entry = section.get(block)
    if entry is None:
        return None, None
    if not isinstance(entry, dict):
        return None, "%s is not an object" % block
    value = entry.get(field)
    if value is None:
        return None, None
    parsed = _tuple(value)
    if parsed is None:
        return None, "%s.%s %s is neither null nor a version x.y.z" % (
            block, field, _show(str(value), 40))
    return parsed, None


def _block_date(section, block, field):
    entry = section.get(block)
    value = entry.get(field) if isinstance(entry, dict) else None
    return value if isinstance(value, str) else None


# --- the verdict -----------------------------------------------------------------

def table_facts(spec, data):
    """What the floors file says about one engine, whatever its reading is.

    'problem' is the first table value that makes a verdict impossible (None when the
    table is usable); 'warnings' are table values that are ignored. The schema check at
    load time keeps these paths closed for a loaded file; they stay as a second line for
    a table that reaches this function by another way.
    """
    facts = {"section": None, "floor": None, "ids": [], "set_by": [], "reference": None,
             "ceiling": None, "bound": None, "label": None, "problem": None, "warnings": []}
    section = data["harnesses"].get(spec.harness)
    if not isinstance(section, dict):
        facts["problem"] = "the floors file has no section for %s" % spec.harness
        return facts
    facts["section"] = section
    floor, ids, problem = engine_floor(section, spec)
    facts["floor"] = floor
    facts["ids"] = ids
    facts["set_by"] = describe(section, ids)
    if floor is None:
        facts["problem"] = "no usable floor: %s" % problem
    reference, issue = _block_version(section, "reference", "version")
    if issue:
        facts["warnings"].append("%s: %s; the reference is ignored" % (spec.harness, issue))
    facts["reference"] = reference
    ceiling, issue = _block_version(section, "verified_ceiling", "version")
    facts["ceiling"] = ceiling
    if issue and facts["problem"] is None:
        facts["problem"] = "unusable ceiling: %s" % issue
    if spec.harness == CLAUDE:
        bound, label, issue = range_bound(section)
        facts["bound"] = bound
        facts["label"] = label
        if issue and facts["problem"] is None:
            facts["problem"] = "unusable documented range: %s" % issue
    return facts


def build_row(spec, reading, data, policy):
    """Judge one reading; return (row, notices, warnings). Every verdict has a reason."""
    notices = []
    warnings = []
    row = {
        "engine": spec.id,
        "harness": spec.harness,
        "label": spec.label,
        "surfaces": list(spec.surfaces),
        "reading": {
            "method": reading.method,
            "source": reading.source,
            "detail": reading.detail,
            "raw": "" if reading.text is None else reading.text.strip()[:200],
        },
        "version": None,
        "floor": None,
        "set_by": [],
        "reference": None,
        "ceiling": None,
        "range_lower_bound": None,
        "verdict": UNKNOWN,
        "reason": "",
    }

    def finish(verdict, reason):
        row["verdict"] = verdict
        row["reason"] = reason
        return row, notices, warnings

    facts = table_facts(spec, data)
    warnings.extend(facts["warnings"])
    floor = facts["floor"]
    reference = facts["reference"]
    ceiling = facts["ceiling"]
    bound = facts["bound"]
    ids = facts["ids"]
    section = facts["section"]
    row["set_by"] = facts["set_by"]
    row["floor"] = fmt(floor) if floor else None
    row["reference"] = fmt(reference) if reference else None
    row["ceiling"] = fmt(ceiling) if ceiling else None
    row["range_lower_bound"] = fmt(bound) if bound else None

    if reading.error:
        return finish(UNKNOWN, "discovery failed: %s" % reading.error)
    version, problem = parse_version(reading.text, spec.reduce)
    if version is None:
        return finish(UNKNOWN, "unusable reading: %s" % problem)
    shown = fmt(version)
    row["version"] = shown
    if facts["problem"]:
        return finish(UNKNOWN, facts["problem"])
    if bound is not None and version < bound:
        return finish(BELOW_RANGE, (
            "version %s is older than %s, %s; the managed requiredMinimumVersion "
            "floor (%s) is not known to stop it; remove or update this engine (PC-03)"
            % (shown, fmt(bound), facts["label"], row["floor"])))
    if version < floor:
        return finish(BELOW_FLOOR, "version %s is below the floor %s, set by %s; update the engine"
                      % (shown, row["floor"], ", ".join(ids) or "the floors file"))
    verdict = OK
    reason = "version %s is at or above the floor %s" % (shown, row["floor"])
    if ceiling is not None and version > ceiling:
        verdict = ABOVE_CEILING
        reason = "version %s is above the verified ceiling %s" % (shown, row["ceiling"])
        if policy == "refuse":
            reason += "; --ceiling refuse turns that into a failure"
        stamp = _block_date(section, "verified_ceiling", "observed_on")
        notices.append("%s %s is above the verified ceiling %s%s; re-verification is due "
                       "(T1, D-07)" % (spec.id, shown, row["ceiling"],
                                       " (observed on %s)" % stamp if stamp else ""))
    elif ceiling is None and reference is not None and version > reference:
        stamp = _block_date(section, "reference", "date")
        notices.append("%s %s is above the reference %s%s; the table sets no verified "
                       "ceiling, so this is a notice only; re-verification is due (T1, D-07)"
                       % (spec.id, shown, row["reference"], " (%s)" % stamp if stamp else ""))
    if policy == "refuse" and ceiling is None:
        warnings.append("%s: --ceiling refuse has no effect, the floors file sets no "
                        "verified ceiling" % spec.harness)
    return finish(verdict, reason)


def exit_code(rows, policy):
    for row in rows:
        if row["verdict"] in FAILING:
            return 1
        if row["verdict"] == ABOVE_CEILING and policy == "refuse":
            return 1
    return 0


def run_check(args):
    """Discover, judge and assemble the report. Raises FloorsError for an unusable file."""
    floors_path = _expand(args.floors) or DEFAULT_FLOORS
    data = load_floors(floors_path)
    rows = []
    notices = []
    warnings = []
    for spec in ENGINES:
        if args.harness != "all" and args.harness != spec.harness:
            continue
        for found in discover(spec, args):
            row, more_notices, more_warnings = build_row(spec, found, data, args.ceiling)
            rows.append(row)
            notices.extend(more_notices)
            warnings.extend(more_warnings)
    code = exit_code(rows, args.ceiling)
    return {
        "schema": REPORT_SCHEMA,
        "passed": code == 0,
        "exit_code": code,
        "floors_file": args.floors or DEFAULT_FLOORS_LABEL,
        "ceiling_policy": args.ceiling,
        "engines": rows,
        "notices": _dedupe(notices),
        "warnings": _dedupe(warnings),
    }


# --- output ----------------------------------------------------------------------

def _mechanism_line(item):
    text = item["mechanism"] or "mechanism not listed in the floors file"
    if len(text) > 90:
        text = text[:87] + "..."
    return "%s %s (min %s)" % (item["id"], text, item["min_version"] or "not stated")


def render_text(report):
    lines = ["ENGINE PREFLIGHT", "=" * 70,
             "floors file: %s" % report["floors_file"],
             "ceiling policy: %s" % report["ceiling_policy"], ""]
    for row in report["engines"]:
        reading = row["reading"]
        title = "%s (%s)" % (row["engine"], row["label"])
        if row["engine"] == "claude-code-cli" and reading["source"]:
            title += " " + reading["source"]
        lines.append("[%s] %s" % (row["verdict"], title))
        lines.append("    version: %s   floor: %s   reference: %s   ceiling: %s" % (
            row["version"] or "unknown", row["floor"] or "none",
            row["reference"] or "none", row["ceiling"] or "none"))
        for item in row["set_by"]:
            lines.append("    set by: %s" % _mechanism_line(item))
        lines.append("    read: %s from %s" % (reading["method"], reading["source"] or "no source"))
        if reading["raw"]:
            lines.append("    raw: %s" % ascii(reading["raw"]))
        if reading["detail"]:
            lines.append("    note: %s" % reading["detail"])
        lines.append("    %s" % row["reason"])
        lines.append("")
    for title, items in (("NOTICES", report["notices"]), ("WARNINGS", report["warnings"])):
        if items:
            lines.append(title)
            lines.extend("- %s" % item for item in items)
            lines.append("")
    lines.append("=" * 70)
    lines.append("RESULT: %s" % ("PASS" if report["passed"] else "FAIL"))
    return lines


def build_parser():
    parser = argparse.ArgumentParser(
        description=(__doc__ or "Engine preflight").split("\n\n")[0],
        epilog="Exit status: 0 pass, 1 an engine is below its floor or unknown, "
               "2 usage error or unusable floors file.")
    parser.add_argument("command", nargs="?", choices=["check"], default="check",
                        help="the only command; optional")
    parser.add_argument("--harness", choices=list(HARNESSES) + ["all"], default="all",
                        help="which harness to check (default: all)")
    parser.add_argument("--claude-bin", metavar="PATH",
                        help="read only this Claude Code CLI binary (default: every claude on "
                             "PATH and at the known install locations, one row each)")
    parser.add_argument("--agy-bin", metavar="PATH",
                        help="the agy binary to read (default: its install location)")
    parser.add_argument("--app-exe", metavar="PATH",
                        help="the Antigravity app executable to read (default: its install "
                             "location)")
    parser.add_argument("--transcript", metavar="FILE",
                        help="read the Claude Code desktop engine from this session JSONL "
                             "(default: the newest line whose entrypoint is claude-desktop "
                             "under CLAUDE_CONFIG_DIR/projects or ~/.claude/projects)")
    parser.add_argument("--floors", metavar="FILE",
                        help="the floors table (default: scripts/harness/version-floors.json); "
                             "it is checked against version-floors.schema.json")
    parser.add_argument("--ceiling", choices=["notice", "refuse"], default="notice",
                        help="what an engine above the verified ceiling does: print a "
                             "notice (default) or fail")
    parser.add_argument("--json", action="store_true",
                        help="emit the report as JSON instead of text")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = run_check(args)
    except FloorsError as exc:
        sys.stderr.write(_asc("engine_preflight: error: %s" % exc) + "\n")
        return 2
    if args.json:
        _out(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True))
    else:
        for line in render_text(report):
            _out(line)
    return report["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
