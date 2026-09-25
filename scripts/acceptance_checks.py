#!/usr/bin/env python3
"""Typed acceptance checks: an approved inventory's criteria, made executable.

Why it exists. On the full live run the inventory (H1) declared fourteen
acceptance criteria. A human approved them at the gate, and nothing ever ran
them. The acceptance gate hard-coded its own bar, `loop_auditor >= 90`, and the
components closed green while failing ten of the fourteen. The criteria were
prose: four were shell one-liners, and ten described a check ("the file contains
a fenced json block whose ..."). Prose cannot be run.

A criterion is now data: a JSON object that names one check from a closed
vocabulary, the file it applies to, and its parameters.

    {"id": "AC1.4", "check": "json_pointer",
     "target": "agents/tools/cs-pr-reviewer.tools.json",
     "pointer": "/tools/1/parameters/properties/file_path",
     "op": "has_any_key", "keys": ["pattern", "enum"],
     "rationale": "brief decision 3: the path boundary lives in the schema"}

Three rules make the vocabulary safe to put in front of a model:

- Closed. An unknown check, an unknown parameter or a regex that does not
  compile makes the criterion invalid, and an invalid criterion fails. Nothing
  here executes text from a contract. There is deliberately no shell kind: the
  repository owner chose typed criteria over running the inventory's commands.
- Fail closed. A check whose target is absent fails, and says so. The old
  inventory's AC1.5 "passed" because it found no json block to search, and a
  search over nothing is not evidence of absence.
- Legible. Every result carries what was expected and what was observed, so a
  rejection names the real defect. A rejection that misnames its defect cannot
  be remediated: three retries once scored 0, 0, 0 against a false message.

Targets are paths relative to the ecosystem root, exactly as
`contract_verifier.materialise` lays a contract out. A tree is {path: text};
a path whose content cannot be read maps to None.

Python 3.8+ standard library only. No I/O. The loop-safety rubric, the one
check that needs a tool, is reached through a callable the caller supplies.
"""

import json
import re

#: Keys every criterion may carry, whatever its check.
COMMON_KEYS = ("id", "check", "rationale", "description")

REGEX_FLAGS = {"IGNORECASE": re.IGNORECASE, "MULTILINE": re.MULTILINE,
               "DOTALL": re.DOTALL}

JSON_TYPES = ("object", "array", "string", "number", "integer", "boolean", "null")

#: check -> (takes a target, {parameter: (kind, required)}).
KINDS = {
    "file_exists": (True, {}),
    "loop_auditor_min_score": (True, {"min_score": ("score", True)}),
    "text_contains": (True, {"text": ("text", True),
                             "normalize": ("enum:exact,whitespace,casefold", False)}),
    "regex_matches": (True, {"pattern": ("regex", True), "flags": ("flags", False),
                             "min_count": ("positive", False),
                             "join_lines": ("bool", False)}),
    "regex_absent": (True, {"pattern": ("regex", True), "flags": ("flags", False),
                            "join_lines": ("bool", False),
                            "source": ("enum:text,fenced_json_blocks", False)}),
    "terms_on_lines_with_digit": (True, {"terms": ("text_list", True)}),
    "json_pointer": (True, {
        "pointer": ("pointer", True),
        "op": ("enum:exists,type_is,equals,has_any_key,has_all_keys,keys_exactly,"
               "contains_all,contains_none", True),
        "value": ("any", False), "keys": ("text_list", False),
        "values": ("list", False), "type": ("enum:" + ",".join(JSON_TYPES), False),
        "source": ("enum:file,fenced_json_block", False),
        "block_index": ("index", False)}),
    "frontmatter_list": (True, {"key": ("text", True),
                                "op": ("enum:contains_all,contains_none,equals", True),
                                "values": ("list", True)}),
    "paths_within": (False, {"allowed": ("text_list", True)}),
}

#: The op of a json_pointer check decides which operand it needs.
POINTER_OPERANDS = {"type_is": "type", "equals": "value", "has_any_key": "keys",
                    "has_all_keys": "keys", "keys_exactly": "keys",
                    "contains_all": "values", "contains_none": "values"}

_FENCED_JSON = re.compile(r"```json[ \t]*\r?\n(.*?)```", re.S)
_FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)


def kind_names():
    return sorted(KINDS)


#: The shape of each parameter kind, as a producer has to write it.
PARAM_SHAPES = {
    "text": "string", "text_list": "list of strings", "list": "list",
    "bool": "true|false", "positive": "integer >= 1", "index": "integer >= 0",
    "score": "integer 0-100", "regex": "regular expression",
    "pointer": "JSON pointer, e.g. /tools/0/name", "any": "any JSON value",
    "flags": "list of " + "|".join(sorted(REGEX_FLAGS)),
}


def describe_vocabulary():
    """One line per check, generated from KINDS so a prompt cannot drift from it.

    `?` marks an optional parameter, and every parameter shows its shape. The
    first live inventory after typed criteria existed was rejected four times
    over `flags`, which this line showed only as a name: a producer told the
    field but not its shape gets the shape wrong.
    """
    lines = []
    for name in kind_names():
        takes_target, params = KINDS[name]
        parts = ["target (path in the ecosystem)"] if takes_target else []
        for param, (kind, required) in sorted(params.items()):
            shape = (kind[5:].replace(",", "|") if kind.startswith("enum:")
                     else PARAM_SHAPES.get(kind, kind))
            parts.append("%s%s (%s)" % (param, "" if required else "?", shape))
        lines.append("%s: %s" % (name, ", ".join(parts) or "(no parameters)"))
    return lines


def _ascii(value, limit=160):
    """Contract text quoted in a result, safe on any console."""
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=True)
    text = text.encode("ascii", "backslashreplace").decode("ascii")
    return text if len(text) <= limit else text[:limit] + "..."


def target_error(value):
    """Why a target path is malformed or unsafe, or None when it is usable."""
    if not isinstance(value, str) or not value.strip():
        return "target must be a non-empty path relative to the ecosystem root"
    path = value.replace("\\", "/")
    if path.startswith("/") or re.match(r"^[A-Za-z]:", path):
        return "target %r must be relative to the ecosystem root" % value
    if any(part in ("", "..") for part in path.split("/")):
        return "target %r may not contain '..' or empty segments" % value
    return None


def _param_error(name, kind, value):
    if kind == "any":
        return None
    if kind == "text":
        ok = isinstance(value, str) and value.strip() != ""
    elif kind == "text_list":
        ok = (isinstance(value, list) and bool(value)
              and all(isinstance(v, str) and v.strip() for v in value))
    elif kind == "list":
        ok = isinstance(value, list)
    elif kind == "bool":
        ok = isinstance(value, bool)
    elif kind in ("positive", "index", "score"):
        ok = isinstance(value, int) and not isinstance(value, bool)
        if ok and kind == "positive":
            ok = value >= 1
        elif ok and kind == "index":
            ok = value >= 0
        elif ok:
            ok = 0 <= value <= 100
    elif kind == "flags":
        ok = (isinstance(value, list)
              and all(isinstance(v, str) and v in REGEX_FLAGS for v in value))
        if not ok:
            return "%s must be a list drawn from %s" % (name, sorted(REGEX_FLAGS))
    elif kind == "regex":
        if not isinstance(value, str) or not value:
            return "%s must be a non-empty regular expression" % name
        try:
            re.compile(value)
        except re.error as exc:
            return "%s does not compile: %s" % (name, exc)
        return None
    elif kind == "pointer":
        ok = isinstance(value, str) and (value == "" or value.startswith("/"))
        if not ok:
            return "%s must be a JSON pointer: '' or a path starting with '/'" % name
    elif kind.startswith("enum:"):
        allowed = kind[5:].split(",")
        if value not in allowed:
            return "%s must be one of %s, got %r" % (name, allowed, value)
        return None
    else:
        return "%s has an unknown parameter kind %s" % (name, kind)
    return None if ok else "%s has the wrong type or value: %r" % (name, value)


def validate_criterion(criterion):
    """Every reason this criterion cannot be run. Empty means it can be run."""
    if not isinstance(criterion, dict):
        return ["a criterion must be a JSON object, got %s" % type(criterion).__name__]
    errors = []
    if not isinstance(criterion.get("id"), str) or not criterion["id"].strip():
        errors.append("a criterion needs an `id`, so a rejection can name it")
    check = criterion.get("check")
    if check not in KINDS:
        errors.append("`check` must be one of %s, got %r" % (kind_names(), check))
        return errors
    takes_target, params = KINDS[check]
    allowed = set(COMMON_KEYS) | set(params) | ({"target"} if takes_target else set())
    unknown = sorted(set(criterion) - allowed)
    if unknown:
        errors.append("%s does not take %s; it takes %s"
                      % (check, unknown, sorted(allowed - set(COMMON_KEYS))))
    if takes_target:
        problem = target_error(criterion.get("target"))
        if problem:
            errors.append(problem)
    for name, (kind, required) in sorted(params.items()):
        if name not in criterion:
            if required:
                errors.append("%s needs `%s`" % (check, name))
            continue
        problem = _param_error(name, kind, criterion[name])
        if problem:
            errors.append(problem)
    if check == "json_pointer" and criterion.get("op") in POINTER_OPERANDS:
        operand = POINTER_OPERANDS[criterion["op"]]
        if operand not in criterion:
            errors.append("json_pointer with op %s needs `%s`"
                          % (criterion["op"], operand))
    if (check == "frontmatter_list" and criterion.get("op") != "equals"
            and not criterion.get("values")):
        errors.append("frontmatter_list with op %s needs a non-empty `values`"
                      % criterion.get("op"))
    return errors


# -- execution ---------------------------------------------------------------

def _result(criterion, passed, expected, observed):
    return {"id": criterion.get("id", "?"), "check": criterion.get("check", "?"),
            "target": criterion.get("target", ""), "passed": bool(passed),
            "expected": expected, "observed": observed}


def _read(tree, target):
    """The text at `target`, or the reason there is none. Absent is a failure."""
    if target not in tree:
        present = sorted(tree)
        return None, ("%s is not among the files checked (%s)"
                      % (target, ", ".join(present[:8]) if present else "none"))
    if tree[target] is None:
        return None, "the content of %s is not available to the gate" % target
    return tree[target], None


def _flags(criterion):
    value = 0
    for name in criterion.get("flags") or []:
        value |= REGEX_FLAGS[name]
    return value


def _joined(text, criterion):
    return re.sub(r"\s+", " ", text) if criterion.get("join_lines") else text


def _normalized(text, mode):
    if mode in ("whitespace", "casefold"):
        text = re.sub(r"\s+", " ", text).strip()
    if mode == "casefold":
        text = text.casefold()
    return text


def resolve_pointer(document, pointer):
    """(found, value) for an RFC 6901 pointer."""
    if pointer == "":
        return True, document
    current = document
    for raw in pointer[1:].split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict):
            if token not in current:
                return False, None
            current = current[token]
        elif isinstance(current, list):
            if not token.isdigit() or int(token) >= len(current):
                return False, None
            current = current[int(token)]
        else:
            return False, None
    return True, current


def json_type(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def _load_json_document(text, criterion):
    """The JSON document a json_pointer check reads, or why there is none."""
    if criterion.get("source", "file") == "fenced_json_block":
        blocks = _FENCED_JSON.findall(text)
        index = criterion.get("block_index", 0)
        if index >= len(blocks):
            return None, ("%s has %d fenced json block(s); block #%d does not exist"
                          % (criterion["target"], len(blocks), index))
        text = blocks[index]
    try:
        return json.loads(text), None
    except ValueError as exc:
        return None, "%s does not parse as JSON: %s" % (criterion["target"], exc)


def _check_json_pointer(criterion, text):
    document, problem = _load_json_document(text, criterion)
    if problem:
        return False, criterion["op"], problem
    pointer, op = criterion["pointer"], criterion["op"]
    found, value = resolve_pointer(document, pointer)
    if not found:
        return False, "%s at %s" % (op, pointer or "/"), "nothing at %s" % (pointer or "/")
    if op == "exists":
        return True, "a value at %s" % pointer, "present"
    if op == "type_is":
        actual = json_type(value)
        wanted = criterion["type"]
        ok = actual == wanted or (wanted == "number" and actual == "integer")
        return ok, "a %s at %s" % (wanted, pointer), "a %s" % actual
    if op == "equals":
        return (value == criterion["value"],
                "%s at %s" % (_ascii(criterion["value"]), pointer), _ascii(value))
    if op in ("has_any_key", "has_all_keys", "keys_exactly"):
        if not isinstance(value, dict):
            return False, "an object at %s" % pointer, "a %s" % json_type(value)
        keys, wanted = set(value), set(criterion["keys"])
        ok = {"has_any_key": bool(keys & wanted), "has_all_keys": wanted <= keys,
              "keys_exactly": keys == wanted}[op]
        label = {"has_any_key": "any of the keys", "has_all_keys": "all of the keys",
                 "keys_exactly": "exactly the keys"}[op]
        return ok, "%s %s at %s" % (label, sorted(wanted), pointer), "keys %s" % sorted(keys)
    # contains_all / contains_none
    if not isinstance(value, list):
        return False, "an array at %s" % pointer, "a %s" % json_type(value)
    wanted = criterion["values"]
    if op == "contains_all":
        missing = [v for v in wanted if v not in value]
        return not missing, "all of %s" % _ascii(wanted), (
            "missing %s" % _ascii(missing) if missing else _ascii(value))
    present = [v for v in wanted if v in value]
    return not present, "none of %s" % _ascii(wanted), (
        "contains %s" % _ascii(present) if present else _ascii(value))


def frontmatter_list(text, key):
    """The list a frontmatter key declares, or the reason there is none.

    Covers the two forms this repository writes: `tools: [Read, Grep]` and a
    block of `- item` lines under the key.
    """
    match = _FRONTMATTER.match(text)
    if not match:
        return None, "no frontmatter block"
    lines = match.group(1).splitlines()
    for index, line in enumerate(lines):
        found = re.match(r"^%s\s*:\s*(.*)$" % re.escape(key), line)
        if not found:
            continue
        rest = found.group(1).strip()
        if rest.startswith("[") and rest.endswith("]"):
            inner = rest[1:-1]
            return [v.strip().strip("'\"") for v in inner.split(",") if v.strip()], None
        if rest:
            return [v.strip().strip("'\"") for v in rest.split(",") if v.strip()], None
        items = []
        for follow in lines[index + 1:]:
            item = re.match(r"^\s*-\s*(.+?)\s*$", follow)
            if not item:
                break
            items.append(item.group(1).strip("'\""))
        return items, None
    return None, "the frontmatter declares no `%s`" % key


def run_criterion(criterion, tree, context=None):
    """Run one criterion over a tree. Never raises for a failed check.

    `context` may carry "loop_auditor": a callable taking spec text and
    returning (report, errors), which is how the rubric is reached without this
    module doing I/O.
    """
    errors = validate_criterion(criterion)
    if errors:
        criterion = criterion if isinstance(criterion, dict) else {}
        return _result(criterion, False, "a valid criterion",
                       "invalid criterion: %s" % "; ".join(errors))
    check = criterion["check"]

    if check == "paths_within":
        allowed = criterion["allowed"]
        offenders = [p for p in sorted(tree)
                     if not any(p == a or (a.endswith("/") and p.startswith(a))
                                for a in allowed)]
        return _result(criterion, not offenders, "every path within %s" % allowed,
                       "outside: %s" % offenders if offenders else
                       "%d path(s), all within" % len(tree))

    target = criterion["target"]
    if check == "file_exists":
        present = target in tree
        return _result(criterion, present, "%s exists" % target,
                       "present" if present else "absent")

    text, problem = _read(tree, target)
    if problem:
        return _result(criterion, False, "%s on %s" % (check, target), problem)

    if check == "loop_auditor_min_score":
        runner = (context or {}).get("loop_auditor")
        if runner is None:
            return _result(criterion, False, "a loop_auditor score",
                           "no loop-safety rubric was given to the gate")
        report, run_errors = runner(text)
        if report is None:
            return _result(criterion, False, "a loop_auditor score",
                           "; ".join(run_errors) or "the rubric produced no report")
        score = report.get("score")
        ok = isinstance(score, (int, float)) and score >= criterion["min_score"]
        return _result(criterion, ok, "score >= %d" % criterion["min_score"],
                       "score %s (%s)" % (score, report.get("grade", "?")))

    if check == "text_contains":
        mode = criterion.get("normalize", "exact")
        ok = _normalized(criterion["text"], mode) in _normalized(text, mode)
        return _result(criterion, ok, "text %s (%s)" % (_ascii(criterion["text"]), mode),
                       "present" if ok else "absent")

    if check == "regex_matches":
        count = len(re.findall(criterion["pattern"], _joined(text, criterion),
                               _flags(criterion)))
        wanted = criterion.get("min_count", 1)
        return _result(criterion, count >= wanted,
                       "at least %d match(es) of %s" % (wanted, _ascii(criterion["pattern"])),
                       "%d match(es)" % count)

    if check == "regex_absent":
        if criterion.get("source", "text") == "fenced_json_blocks":
            blocks = _FENCED_JSON.findall(text)
            if not blocks:
                return _result(criterion, False,
                               "no match of %s in the fenced json blocks"
                               % _ascii(criterion["pattern"]),
                               "%s has no fenced json block; an absence check over "
                               "nothing proves nothing" % target)
            text = "\n".join(blocks)
        hits = re.findall(criterion["pattern"], _joined(text, criterion),
                          _flags(criterion))
        return _result(criterion, not hits,
                       "no match of %s" % _ascii(criterion["pattern"]),
                       "matches: %s" % _ascii(hits[:5]) if hits else "none")

    if check == "terms_on_lines_with_digit":
        lines = text.splitlines()
        bare = [term for term in criterion["terms"]
                if not any(term in line and re.search(r"\d", line) for line in lines)]
        return _result(criterion, not bare,
                       "each term on a line carrying a digit",
                       "no digit on the line of: %s" % bare if bare else "all quantified")

    if check == "json_pointer":
        ok, expected, observed = _check_json_pointer(criterion, text)
        return _result(criterion, ok, expected, observed)

    # frontmatter_list
    items, problem = frontmatter_list(text, criterion["key"])
    if problem:
        return _result(criterion, False, "a `%s` list" % criterion["key"], problem)
    wanted, op = criterion["values"], criterion["op"]
    if op == "equals":
        ok = items == wanted
    elif op == "contains_all":
        ok = all(v in items for v in wanted)
    else:
        ok = not any(v in items for v in wanted)
    return _result(criterion, ok, "%s %s %s" % (criterion["key"], op, wanted),
                   "%s: %s" % (criterion["key"], items))


def run_criteria(criteria, tree, context=None):
    return [run_criterion(c, tree, context) for c in criteria or []]


def describe_failure(result):
    """One line that names the criterion, the file and the real defect."""
    where = " on %s" % result["target"] if result.get("target") else ""
    return ("criterion %s (%s%s): expected %s; observed %s"
            % (result["id"], result["check"], where, result["expected"],
               result["observed"]))
