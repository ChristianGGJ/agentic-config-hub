"""Shared, stdlib-only helpers of the subagent-briefing skill.

Reads the ground truth the configuration names: Markdown sections by heading, the spawn table, the
write lanes, the skill-ownership table, agent files and work-item specs. Nothing here writes a
file, calls a network or runs a subprocess. Python 3.8+.
"""
import hashlib
import json
import os
import re

PHASE_ORDER = ("1", "2", "3", "4", "5")


class RefusalError(Exception):
    """A governance refusal: the caller exits 2 with this one-line reason."""


def read_text(path):
    with open(path, "rb") as handle:
        raw = handle.read()
    return raw.decode("utf-8").replace("\r\n", "\n")


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def ascii_safe(text):
    """Return text with every non-ASCII character escaped, for console output."""
    return text.encode("ascii", "backslashreplace").decode("ascii")


def load_config(path):
    with open(path, "rb") as handle:
        config = json.loads(handle.read().decode("utf-8"))
    for key in ("agents_dir", "agent_name_pattern", "agent_sections", "phase_names", "sources",
                "red_line_id_pattern", "child_rule_id_pattern", "git_rule_id", "work_item_pattern",
                "spec_sections", "recipients", "dod_row_pattern", "protected_paths"):
        if key not in config:
            raise ValueError("configuration %s has no key %s" % (path, key))
    return config


# --- Markdown sections ------------------------------------------------------------------------

HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*$", re.M)
FENCE = re.compile(r"^[ \t]*```")


def headings(text):
    """Heading matches outside fenced code blocks: a '# x' line inside a fence is code, not a
    heading, and must never end or start a section."""
    fences = []
    opened = None
    for line in re.finditer(r"^[ \t]*```.*$", text, re.M):  # the same predicate as FENCE
        if opened is None:
            opened = line.start()
        else:
            fences.append((opened, line.end()))
            opened = None
    if opened is not None:
        fences.append((opened, len(text)))
    return [m for m in HEADING.finditer(text) if not any(a <= m.start() < b for a, b in fences)]


def find_section(text, heading_prefix):
    """Return the section whose heading text starts with heading_prefix, heading line included,
    up to the next heading of the same or a higher level; None when absent or ambiguous. Headings
    inside fenced code are ignored."""
    found = headings(text)
    matches = [m for m in found if m.group(2).startswith(heading_prefix)]
    if len(matches) != 1:
        return None
    match = matches[0]
    level = len(match.group(1))
    end = len(text)
    for nxt in found:
        if nxt.start() > match.start() and len(nxt.group(1)) <= level:
            end = nxt.start()
            break
    return text[match.start():end].rstrip()


def headings_between(text, first_prefix, last_prefix):
    """Heading matches (outside fences) that lie strictly between the heading starting with
    first_prefix and the heading starting with last_prefix, whatever their level. None when either
    heading is absent or ambiguous."""
    found = headings(text)
    firsts = [m for m in found if m.group(2).startswith(first_prefix)]
    lasts = [m for m in found if m.group(2).startswith(last_prefix)]
    if len(firsts) != 1 or len(lasts) != 1 or lasts[0].start() < firsts[0].start():
        return None
    return [m for m in found if firsts[0].start() < m.start() < lasts[0].start()]


def is_placeholder(text):
    """True when text, ignoring backticks and surrounding space, is an angle-bracket template
    placeholder such as `<the owner's words>`."""
    body = text.replace("`", "").strip()
    return len(body) > 1 and body.startswith("<") and body.endswith(">")


def owner_quotes(section_zero):
    """Owner quotes of a section 0, in both forms: the one-line form `> <date>, <channel>: "<words>"`
    and the template form `> <words>` followed by `> - <date>, <channel>`. Attribution lines
    (`> - ...`), empty `>` lines and quotes whose words are only an angle-bracket placeholder
    (with or without backticks) are not quotes."""
    found = []
    for line in section_zero.splitlines():
        if not (line.startswith("> ") or line.strip() == ">"):
            continue
        body = line[1:].strip()
        if not body or body.startswith("- "):
            continue
        match = re.match(r'^[^"]*: "(.*)"$', body)
        words = match.group(1) if match else body.strip('"')
        if not is_placeholder(words):
            found.append(words)
    return found


def quote_cells(section_zero):
    """(id, words) for each row of an S# table in a section 0, one per quote claim. A second cell
    that is an angle-bracket placeholder (with or without backticks) is no claim and is skipped.
    Any other second cell is a claim: words is the text between its first and last straight double
    quote, or None when the cell has no straight double quotes (bare text, or typographic quotes),
    which the caller must refuse."""
    cells = []
    for line in section_zero.splitlines():
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if not line.lstrip().startswith("|") or len(parts) < 2 or not re.match(r"^S\d+$", parts[0]):
            continue
        if is_placeholder(parts[1]):
            continue
        first, last = parts[1].find('"'), parts[1].rfind('"')
        if first != -1 and last > first:
            cells.append((parts[0], parts[1][first + 1:last]))
        else:
            cells.append((parts[0], None))
    return cells


def section_from_source(root, source):
    """Quote a configured source; returns (text or None, path)."""
    path = os.path.join(root, source["file"])
    if not os.path.isfile(path):
        return None, source["file"]
    return find_section(read_text(path), source["heading"]), source["file"]


def demote_headings(text, by=2):
    """Lower every Markdown heading outside fenced code by `by` levels (at most level 6), so a
    quoted section nests under the heading that quotes it instead of ending it."""
    out = []
    fenced = False
    for line in text.split("\n"):
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced:
            match = re.match(r"^(#{1,6})([ \t]+.*)$", line)
            if match:
                line = "#" * min(6, len(match.group(1)) + by) + match.group(2)
        out.append(line)
    return "\n".join(out)


def table_rows(section):
    rows = []
    for line in section.split("\n"):
        line = line.strip()
        if not line.startswith("|") or re.match(r"^\|[\s|:-]+\|$", line):
            continue
        rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows[1:] if rows else rows


def backticked(text):
    return re.findall(r"`([^`]+)`", text)


def rule_ids(section, id_pattern):
    """Ids in the first column of a Markdown table, in order."""
    pattern = re.compile(id_pattern)
    return [row[0] for row in table_rows(section) if row and pattern.match(row[0])]


# --- agents --------------------------------------------------------------------------------------

def agent_path(root, config, name):
    return os.path.join(root, config["agents_dir"], name + ".md")


def agent_description(text):
    match = re.search(r"^description: (.*)$", text, re.M)
    if not match:
        return None
    value = match.group(1).strip()
    try:
        return json.loads(value)
    except ValueError:
        return value.strip('"')


def spawners(spawn_table_section, name_pattern):
    """Agent names whose row in the spawn table says Yes."""
    pattern = re.compile(name_pattern)
    allowed = set()
    for row in table_rows(spawn_table_section):
        if len(row) < 2:
            continue
        verdict = row[1].replace("*", "").strip().lower()
        if not verdict.startswith("yes"):
            continue
        for token in backticked(row[0]):
            if pattern.match(token):
                allowed.add(token)
    return allowed


# --- lanes ---------------------------------------------------------------------------------------

def is_path_token(token):
    """A backticked token is a path only when it has no whitespace and is path-shaped: it contains a
    slash and does not end with one, or it is a plain file name with an extension. Prose such as
    `npm install`, a bare `*.py` or a directory mention such as `skills/` is never a grant. A
    repository-root dotfile such as `.gitignore` or `.gitattributes` is a path; it is the
    `gated_globs` dotfile rule without `*`."""
    if not token or re.search(r"\s", token) or token.endswith("/"):
        return False
    if token.startswith("*"):
        return False
    if "/" in token:
        return True
    return (re.match(r"^[A-Za-z0-9_.-]+\.[A-Za-z0-9]+$", token) is not None
            or re.match(r"^\.[A-Za-z0-9][A-Za-z0-9_.-]*$", token) is not None)


def glob_regex(pattern):
    """Compile a lane glob: ** any depth, * one segment part, <name> one whole segment. A trailing
    /** also matches the directory itself."""
    out = []
    index = 0
    trailing = pattern.endswith("/**")
    body = pattern[:-3] if trailing else pattern
    while index < len(body):
        if body.startswith("**", index):
            out.append(".*")
            index += 2
        elif body[index] == "*":
            out.append("[^/]*")
            index += 1
        elif body[index] == "<":
            close = body.find(">", index)
            if close < 0:
                out.append(re.escape(body[index]))
                index += 1
                continue
            name = re.sub(r"[^A-Za-z0-9_]", "_", body[index + 1:close])
            out.append("(?P<%s>[^/]+)" % name)
            index = close + 1
        else:
            out.append(re.escape(body[index]))
            index += 1
    if trailing:
        out.append("(?:/(?P<rest>.*))?")
    return re.compile("^" + "".join(out) + "$")


def parse_lanes(lanes_section, name_pattern):
    """Map agent name -> {"read_only": bool, "rules": [rule]}; rule = {"grant", "exclude",
    "owned_only"}. Subsections are '### <agent name>' followed by '- ' bullets."""
    pattern = re.compile(name_pattern)
    lanes = {}
    current = None
    for line in lanes_section.split("\n"):
        heading = re.match(r"^###\s+(\S+)\s*$", line)
        if heading:
            current = heading.group(1) if pattern.match(heading.group(1)) else None
            if current:
                lanes[current] = {"read_only": False, "rules": [], "bullets": 0}
            continue
        if current is None or not line.startswith("- "):
            continue
        lane = lanes[current]
        lane["bullets"] += 1
        bullet = line[2:]
        if re.match(r"^none\b", bullet.strip(), re.I):
            lane["read_only"] = True
            continue
        head, _, tail = bullet.partition(" except ")
        excludes = [t for t in backticked(tail) if not re.search(r"\s", t)]
        owned_only = " owns" in bullet
        for token in backticked(head):
            if is_path_token(token):
                lane["rules"].append({"grant": token, "exclude": excludes, "owned_only": owned_only})
    return lanes


def parse_ownership(ownership_section, name_pattern):
    """Map agent name -> set of skill names it owns."""
    pattern = re.compile(name_pattern)
    owned = {}
    for row in table_rows(ownership_section or ""):
        if len(row) < 2:
            continue
        skills = backticked(row[0])
        owner = row[1].strip().strip("`")
        if skills and pattern.match(owner):
            owned.setdefault(owner, set()).add(skills[0])
    return owned


def _excluded(path, rule, match):
    for token in rule["exclude"]:
        if "/" in token and token.split("/")[0] == rule["grant"].split("/")[0]:
            if glob_regex(token.lower()).match(path.lower()):
                return True
            continue
        rest = match.groupdict().get("rest") or ""
        if "/" in token:
            if rest and glob_regex(token.lower()).match(rest.lower()):
                return True
        elif re.match("^" + re.escape(token.lower()).replace(r"\*", "[^/]*") + "$", os.path.basename(path).lower()):
            return True
    return False


def path_in_lane(path, lane, owned_skills):
    """True when one grant of the lane covers the path, after exclusions and ownership."""
    if lane is None or lane["read_only"]:
        return False
    for rule in lane["rules"]:
        match = glob_regex(rule["grant"]).match(path)
        if not match:
            continue
        if rule["grant"].endswith("/**") and not match.group("rest"):
            continue  # the directory itself is never a file grant
        if rule["owned_only"] and "skill" in match.groupdict():
            if match.group("skill") not in owned_skills:
                continue
        if _excluded(path, rule, match):
            continue
        return True
    return False


def canonical_path_problem(path):
    """None when the path is a canonical repo-relative path; otherwise the reason."""
    if not path:
        return "empty path"
    if path.startswith("/") or re.match(r"^[A-Za-z]:", path) or ":" in path:
        return "absolute path, drive letter or colon"
    if "\\" in path:
        return "backslash"
    if any(ord(ch) < 32 for ch in path):
        return "control character"
    for segment in path.split("/"):
        if segment in ("", ".", ".."):
            return "empty, . or .. segment"
        if segment.endswith(".") or segment.endswith(" "):
            return "segment ending in a dot or a space"
        if re.search(r"~[0-9]", segment):
            return "8.3 short-name segment (it can alias another file on NTFS)"
    return None


def gated_globs(gated_section):
    """Path globs of the first column of the gated-paths table: path-shaped backticked tokens, plus
    repository-root dotfiles such as `.gitignore` or `.env*`."""
    globs = []
    for row in table_rows(gated_section or ""):
        if row:
            globs.extend(t for t in backticked(row[0])
                         if is_path_token(t) or re.match(r"^\.[A-Za-z0-9_.*-]+$", t))
    return globs


def path_is_gated(path, globs):
    """True when a gated glob matches the path, or when the path is a directory prefix of a gated
    glob (granting `scripts` would cover `scripts/validate_repo.py`). Case-insensitive: on a
    case-insensitive file system Scripts/x and scripts/x are one file."""
    lowered = path.lower().rstrip("/")
    for glob in globs:
        literal = re.split(r"[*?<\[]", glob.lower())[0]
        if glob_regex(glob.lower()).match(lowered) or literal.startswith(lowered + "/"):
            return True
    return False


def grant_problem(path, root=None):
    """None when the path can be granted: one concrete, canonical file path. A wildcard, a
    non-canonical path or an existing directory is refused."""
    if re.search(r"[*?\[<>]", path):
        return "a wildcard: a grant is one concrete file"
    problem = canonical_path_problem(path)
    if problem:
        return "not canonical: %s" % problem
    if root and os.path.isdir(os.path.join(root, *path.split("/"))):
        return "an existing directory: a grant is one concrete file"
    return None


# --- specs ---------------------------------------------------------------------------------------

def labeled_tokens(scope_section, label):
    """Backticked tokens of the scope line that starts with **label**, up to the next bold label
    that starts a line; the other labeled lines (out of scope, written by someone else) never
    count."""
    tokens, other, current = [], [], None
    for line in scope_section.split("\n"):
        stripped = line.strip()
        bold = re.match(r"^\*\*([^*]+)\*\*", stripped)
        if bold:
            current = "own" if bold.group(1).strip() == label.strip() else "other"
        if current == "own":
            tokens.extend(backticked(line))
        elif current == "other":
            other.extend(backticked(line))
    return tokens, other


def row_tokens(value):
    """Exact backticked tokens of a header-table cell (no substring matching)."""
    return backticked(value or "")

def spec_field(spec_text, field):
    """Value of a '| Field | Value |' header row of a work-item spec."""
    for row in table_rows(find_section(spec_text, "") or spec_text):
        if len(row) >= 2 and row[0].strip().lower() == field.lower():
            return row[1]
    match = re.search(r"^\|\s*%s\s*\|\s*(.*?)\s*\|\s*$" % re.escape(field), spec_text, re.M | re.I)
    return match.group(1) if match else None
