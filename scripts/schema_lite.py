#!/usr/bin/env python3
"""Minimal JSON Schema validator for the repository subset RS-1.

One validator serves the contract check, the compile report, the floors table
and the compiler's source check. Python 3.8+ standard library only, no network,
deterministic. This is a library module: contract_check.py is the CLI on top.

RS-1 is the part of JSON Schema that means the same in draft-07 and in 2020-12:

    annotations  $schema $id $defs title description $comment default examples
    references   $ref to "#/$defs/<name>" only (a root-level definition)
    validation   type enum const properties required additionalProperties items
                 minItems maxItems uniqueItems minLength maxLength pattern
                 minimum maximum exclusiveMinimum exclusiveMaximum
                 format (date-time only) allOf anyOf

Rules this module keeps:

    * A keyword outside RS-1 is a SchemaError, never a skip. A validator that
      ignores a keyword it does not implement turns that rule into one that
      never fires. The whole schema is checked before any instance is.
    * bool is checked before int, so True is not an integer and not a number.
      enum, const and uniqueItems compare with the same type-aware rule.
    * pattern uses re.search. Python's dollar anchor also matches before a
      trailing newline and ECMA 262's does not, so every unescaped dollar outside
      a character class is read as the end-of-string anchor. A pattern with a
      lookbehind, a named group, an inline flag or an empty class is outside RS-1.
    * Strict loading: NaN, Infinity, a duplicate key, invalid UTF-8, input over
      4 MiB or nesting over 64 levels is a LoadError, never a crash.
    * Violations are (json_path, keyword, message), at most 20 per run.
"""

import datetime
import json
import math
import os
import re
from collections import namedtuple

MAX_DEPTH = 64
MAX_ERRORS = 20
MAX_BYTES = 4 * 1024 * 1024

ANNOTATION_KEYWORDS = frozenset([
    "$schema", "$id", "$defs", "title", "description", "$comment", "default",
    "examples"])
VALIDATION_KEYWORDS = frozenset([
    "$ref", "type", "enum", "const", "properties", "required",
    "additionalProperties", "items", "minItems", "maxItems", "uniqueItems",
    "minLength", "maxLength", "pattern", "minimum", "maximum",
    "exclusiveMinimum", "exclusiveMaximum", "format", "allOf", "anyOf"])
RS1_KEYWORDS = ANNOTATION_KEYWORDS | VALIDATION_KEYWORDS
TYPE_NAMES = ("null", "boolean", "object", "array", "string", "number", "integer")

Violation = namedtuple("Violation", ["path", "keyword", "message"])

_REF = re.compile(r"#/\$defs/([A-Za-z0-9_.-]+)\Z")
_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_DATE_TIME = re.compile(
    r"([0-9]{4})-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])"
    r"T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](\.[0-9]+)?Z")
_PATTERNS = {}


class LoadError(ValueError):
    """An instance or schema file could not be read as strict JSON."""


class SchemaError(ValueError):
    """The schema is outside RS-1 or cannot be applied."""

    def __init__(self, path, message):
        ValueError.__init__(self, "%s: %s" % (path, message))
        self.path = path
        self.message = message


class _Full(Exception):
    """Internal: the violation limit was reached."""


class _Collector(object):
    def __init__(self, limit):
        self.items = []
        self.limit = limit

    def add(self, path, keyword, message):
        self.items.append(Violation(path, keyword, message))
        if len(self.items) >= self.limit:
            raise _Full()


# --- loading -------------------------------------------------------------------

def _reject_constant(name):
    raise ValueError("non-finite number %s is not allowed" % name)


def _parse_float(text):
    value = float(text)
    if math.isinf(value) or math.isnan(value):
        raise ValueError("number out of range: %s" % text[:24])
    return value


def _no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key %s" % ascii(key))
        result[key] = value
    return result


def nesting_depth(value):
    """Number of nested containers, computed without recursion."""
    deepest = 0
    stack = [(value, 0)]
    while stack:
        node, depth = stack.pop()
        if isinstance(node, dict):
            children = list(node.values())
        elif isinstance(node, list):
            children = node
        else:
            continue
        depth += 1
        if depth > deepest:
            deepest = depth
        if deepest > MAX_DEPTH:
            return deepest
        for child in children:
            stack.append((child, depth))
    return deepest


def loads(data, limit=MAX_BYTES):
    """Parse strict JSON from bytes or text; raise LoadError on any defect."""
    if len(data) > limit:
        raise LoadError("input is %d bytes, over the %d byte limit" % (len(data), limit))
    if isinstance(data, bytes):
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise LoadError("input is not valid UTF-8 (%s)" % exc.reason)
    else:
        text = data
    try:
        value = json.loads(text, parse_constant=_reject_constant,
                           parse_float=_parse_float,
                           object_pairs_hook=_no_duplicates)
    except (RecursionError, MemoryError):
        raise LoadError("input is nested too deeply to parse")
    except ValueError as exc:
        raise LoadError("invalid JSON: %s" % exc)
    if nesting_depth(value) > MAX_DEPTH:
        raise LoadError("input is nested deeper than %d levels" % MAX_DEPTH)
    return value


def load_file(path):
    """Read and parse one JSON file, checking its size before reading it."""
    try:
        size = os.path.getsize(path)
        if size > MAX_BYTES:
            raise LoadError("%s is %d bytes, over the %d byte limit"
                            % (ascii(path), size, MAX_BYTES))
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        raise LoadError("cannot read %s: %s" % (ascii(path), exc.strerror or exc))
    return loads(data)


# --- patterns and formats --------------------------------------------------------

def translate_pattern(pattern):
    """Translate an ECMA 262 style pattern to Python, or raise ValueError."""
    out = []
    in_class = False
    i = 0
    size = len(pattern)
    while i < size:
        char = pattern[i]
        if char == "\\":
            if i + 1 >= size:
                raise ValueError("pattern ends with a backslash")
            if pattern[i + 1] in "AZz":
                raise ValueError("escape %s is not an ECMA 262 escape" % pattern[i:i + 2])
            out.append(pattern[i:i + 2])
            i += 2
            continue
        if in_class:
            if char == "]":
                in_class = False
            out.append(char)
        elif char == "[":
            ahead = pattern[i + 1:i + 3]
            if ahead.startswith("]") or ahead == "^]":
                raise ValueError("an empty character class is not portable")
            in_class = True
            out.append(char)
        elif char == "(" and pattern[i + 1:i + 2] == "?" \
                and pattern[i + 2:i + 3] not in (":", "=", "!"):
            raise ValueError("lookbehind, named group, inline flag and comment "
                             "constructs are outside RS-1")
        elif char == "$":
            out.append("\\Z")
        else:
            out.append(char)
        i += 1
    if in_class:
        raise ValueError("unterminated character class")
    return "".join(out)


def compile_pattern(pattern):
    """Compile a pattern once; ValueError when it is outside RS-1 or invalid."""
    cached = _PATTERNS.get(pattern)
    if cached is None:
        try:
            cached = re.compile(translate_pattern(pattern), re.ASCII)
        except re.error as exc:
            raise ValueError("pattern does not compile: %s" % exc)
        _PATTERNS[pattern] = cached
    return cached


def is_utc_date_time(text):
    """True for YYYY-MM-DDTHH:MM:SS[.fff]Z with a real calendar date."""
    match = _DATE_TIME.fullmatch(text)
    if not match:
        return False
    try:
        datetime.date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
    except ValueError:
        return False
    return True


# --- the schema check -------------------------------------------------------------

def ref_name(ref):
    """The definition name of a local reference, or None."""
    match = _REF.match(ref) if isinstance(ref, str) else None
    return match.group(1) if match else None


def schema_problems(schema):
    """Every reason the schema is outside RS-1, as (path, message) pairs."""
    problems = []
    try:
        _lint(schema, schema, "#", 0, problems)
    except RecursionError:
        problems.append(("#", "schema is nested too deeply to check"))
    return problems


def check_schema(schema):
    """Raise SchemaError for the first problem of the schema."""
    problems = schema_problems(schema)
    if problems:
        raise SchemaError(problems[0][0], problems[0][1])


def _is_count(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _lint(node, root, path, depth, problems):
    if depth > MAX_DEPTH:
        problems.append((path, "schema is nested deeper than %d levels" % MAX_DEPTH))
        return
    if isinstance(node, bool):
        return
    if not isinstance(node, dict):
        problems.append((path, "a schema must be an object or a boolean"))
        return

    def note(keyword, message):
        problems.append(("%s/%s" % (path, keyword), message))

    for keyword in sorted(node):
        if keyword not in RS1_KEYWORDS:
            note(keyword, "keyword %s is outside the RS-1 subset and is never skipped"
                 % ascii(keyword))
    if "$ref" in node:
        name = ref_name(node["$ref"])
        defs = root.get("$defs") if isinstance(root, dict) else None
        if name is None:
            note("$ref", "only references of the form #/$defs/<name> are allowed")
        elif not isinstance(defs, dict) or name not in defs:
            note("$ref", "reference target %s does not exist" % ascii(node["$ref"]))
        extra = sorted(k for k in node if k != "$ref" and k not in ANNOTATION_KEYWORDS)
        if extra:
            note("$ref", "keywords next to $ref are not allowed: %s" % ", ".join(extra))
    if "$defs" in node:
        if node is not root:
            note("$defs", "$defs is allowed at the schema root only")
        elif not isinstance(node["$defs"], dict):
            note("$defs", "$defs must be an object")
        else:
            for name in sorted(node["$defs"]):
                if _REF.match("#/$defs/%s" % name) is None:
                    note("$defs", "definition name %s is not allowed" % ascii(name))
                _lint(node["$defs"][name], root, "%s/$defs/%s" % (path, name),
                      depth + 1, problems)
    if "type" in node:
        kinds = node["type"] if isinstance(node["type"], list) else [node["type"]]
        if (not kinds or not all(isinstance(k, str) and k in TYPE_NAMES for k in kinds)
                or len(set(kinds)) != len(kinds)):
            note("type", "type must be one of %s or a non-empty list of them"
                 % ", ".join(TYPE_NAMES))
    if "enum" in node and (not isinstance(node["enum"], list) or not node["enum"]):
        note("enum", "enum must be a non-empty list")
    if "required" in node:
        names = node["required"]
        if (not isinstance(names, list) or not all(isinstance(n, str) for n in names)
                or len(set(names)) != len(names)):
            note("required", "required must be a list of unique strings")
        elif node.get("additionalProperties") is False:
            declared = node.get("properties")
            declared = declared if isinstance(declared, dict) else {}
            missing = [n for n in names if n not in declared]
            if missing:
                note("required", "required %s is not declared in properties while "
                     "additionalProperties is false, so no instance can pass"
                     % ascii(missing))
    if "properties" in node:
        if not isinstance(node["properties"], dict):
            note("properties", "properties must be an object")
        else:
            for name in node["properties"]:
                _lint(node["properties"][name], root,
                      "%s/properties/%s" % (path, name), depth + 1, problems)
    if "additionalProperties" in node:
        _lint(node["additionalProperties"], root, "%s/additionalProperties" % path,
              depth + 1, problems)
    if "items" in node:
        _lint(node["items"], root, "%s/items" % path, depth + 1, problems)
    for keyword in ("minItems", "maxItems", "minLength", "maxLength"):
        if keyword in node and not _is_count(node[keyword]):
            note(keyword, "%s must be a non-negative integer" % keyword)
    if "uniqueItems" in node and not isinstance(node["uniqueItems"], bool):
        note("uniqueItems", "uniqueItems must be a boolean")
    if "pattern" in node:
        if not isinstance(node["pattern"], str):
            note("pattern", "pattern must be a string")
        else:
            try:
                compile_pattern(node["pattern"])
            except ValueError as exc:
                note("pattern", str(exc))
    for keyword in ("minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum"):
        if keyword in node and not _is_number(node[keyword]):
            note(keyword, "%s must be a number" % keyword)
    if "format" in node and node["format"] != "date-time":
        note("format", "only the date-time format is supported")
    for keyword in ("allOf", "anyOf"):
        if keyword in node:
            branches = node[keyword]
            if not isinstance(branches, list) or not branches:
                note(keyword, "%s must be a non-empty list of schemas" % keyword)
            else:
                for index, branch in enumerate(branches):
                    _lint(branch, root, "%s/%s/%d" % (path, keyword, index),
                          depth + 1, problems)
    for keyword in ("$schema", "$id", "title", "description", "$comment"):
        if keyword in node and not isinstance(node[keyword], str):
            note(keyword, "%s must be a string" % keyword)
    if "examples" in node and not isinstance(node["examples"], list):
        note("examples", "examples must be a list")


# --- validation -------------------------------------------------------------------

def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_integer(value):
    if isinstance(value, bool):
        return False
    return isinstance(value, int) or (isinstance(value, float) and value.is_integer())


def _is_type(value, name):
    if name == "null":
        return value is None
    if name == "boolean":
        return isinstance(value, bool)
    if name == "object":
        return isinstance(value, dict)
    if name == "array":
        return isinstance(value, list)
    if name == "string":
        return isinstance(value, str)
    if name == "number":
        return _is_number(value)
    return _is_integer(value)


def _type_name(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, str):
        return "string"
    return "integer" if _is_integer(value) else "number"


def _equal(left, right):
    """JSON equality: True is not 1, 1 equals 1.0, 1 is not 1.5."""
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left == right
    if _is_number(left) and _is_number(right):
        return left == right
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(_equal(left[k], right[k]) for k in left)
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(_equal(a, b) for a, b in zip(left, right))
    return type(left) is type(right) and left == right


def _normalize(value):
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, list):
        return [_normalize(item) for item in value]
    if isinstance(value, dict):
        return dict((key, _normalize(item)) for key, item in value.items())
    return value


def _canonical(value):
    return json.dumps(_normalize(value), sort_keys=True, separators=(",", ":"))


def child_path(path, key):
    """Extend a JSON path with an object key or an array index."""
    if isinstance(key, int):
        return "%s[%d]" % (path, key)
    if _IDENT.match(key):
        return "%s.%s" % (path, key)
    return "%s[%s]" % (path, ascii(key))


def _describe(value, limit=80):
    text = ascii(value)
    return text if len(text) <= limit else text[:limit - 3] + "..."


def _resolve(root, ref, path):
    name = ref_name(ref)
    defs = root.get("$defs") if isinstance(root, dict) else None
    if name is None or not isinstance(defs, dict) or name not in defs:
        raise SchemaError(path, "unresolved reference %s" % _describe(ref))
    return defs[name]


def validate(instance, schema):
    """Violations of the instance against the schema (at most MAX_ERRORS).

    Raises SchemaError when the schema is outside RS-1; that is never a skip.
    """
    check_schema(schema)
    out = _Collector(MAX_ERRORS)
    try:
        _check(instance, schema, schema, "$", 0, out)
    except _Full:
        pass
    return out.items


def is_valid(instance, schema):
    return not validate(instance, schema)


def _check(instance, schema, root, path, depth, out):
    if depth > MAX_DEPTH:
        out.add(path, "limit", "nesting is deeper than %d levels" % MAX_DEPTH)
        return
    if schema is True:
        return
    if schema is False:
        out.add(path, "false", "no value is allowed here")
        return
    if "$ref" in schema:
        _check(instance, _resolve(root, schema["$ref"], path), root, path, depth + 1, out)
        return
    if "type" in schema:
        kinds = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_is_type(instance, kind) for kind in kinds):
            out.add(path, "type", "expected %s, got %s"
                    % (" or ".join(kinds), _type_name(instance)))
    if "enum" in schema and not any(_equal(instance, option) for option in schema["enum"]):
        out.add(path, "enum", "value %s is not one of %s"
                % (_describe(instance), _describe(schema["enum"])))
    if "const" in schema and not _equal(instance, schema["const"]):
        out.add(path, "const", "value %s must equal %s"
                % (_describe(instance), _describe(schema["const"])))
    if isinstance(instance, dict):
        _check_object(instance, schema, root, path, depth, out)
    elif isinstance(instance, list):
        _check_array(instance, schema, root, path, depth, out)
    elif isinstance(instance, str):
        _check_string(instance, schema, path, out)
    elif _is_number(instance):
        _check_number(instance, schema, path, out)
    for branch in schema.get("allOf", ()):
        _check(instance, branch, root, path, depth + 1, out)
    if "anyOf" in schema:
        summaries = []
        for index, branch in enumerate(schema["anyOf"]):
            trial = _Collector(MAX_ERRORS)
            try:
                _check(instance, branch, root, path, depth + 1, trial)
            except _Full:
                pass
            if not trial.items:
                break
            summaries.append("[%d] %s %s" % (index, trial.items[0].path,
                                             trial.items[0].message))
        else:
            text = "no branch matched: " + "; ".join(summaries)
            out.add(path, "anyOf", text if len(text) <= 300 else text[:297] + "...")


def _check_object(instance, schema, root, path, depth, out):
    for name in schema.get("required", ()):
        if name not in instance:
            out.add(child_path(path, name), "required", "required property is missing")
    properties = schema.get("properties", {})
    for name, sub in properties.items():
        if name in instance:
            _check(instance[name], sub, root, child_path(path, name), depth + 1, out)
    if "additionalProperties" in schema:
        extra = schema["additionalProperties"]
        for name in sorted(key for key in instance if key not in properties):
            if extra is False:
                out.add(child_path(path, name), "additionalProperties",
                        "additional property is not allowed")
            else:
                _check(instance[name], extra, root, child_path(path, name), depth + 1, out)


def _check_array(instance, schema, root, path, depth, out):
    count = len(instance)
    if "minItems" in schema and count < schema["minItems"]:
        out.add(path, "minItems", "array has %d items, the minimum is %d"
                % (count, schema["minItems"]))
    if "maxItems" in schema and count > schema["maxItems"]:
        out.add(path, "maxItems", "array has %d items, the maximum is %d"
                % (count, schema["maxItems"]))
    if schema.get("uniqueItems"):
        seen = {}
        for index, item in enumerate(instance):
            key = _canonical(item)
            if key in seen:
                out.add(child_path(path, index), "uniqueItems",
                        "item is equal to item %d" % seen[key])
                break
            seen[key] = index
    if "items" in schema:
        for index, item in enumerate(instance):
            _check(item, schema["items"], root, child_path(path, index), depth + 1, out)


def _check_string(instance, schema, path, out):
    length = len(instance)
    if "minLength" in schema and length < schema["minLength"]:
        out.add(path, "minLength", "string has %d characters, the minimum is %d"
                % (length, schema["minLength"]))
    if "maxLength" in schema and length > schema["maxLength"]:
        out.add(path, "maxLength", "string has %d characters, the maximum is %d"
                % (length, schema["maxLength"]))
    if "pattern" in schema and not compile_pattern(schema["pattern"]).search(instance):
        out.add(path, "pattern", "string does not match the pattern %s" % schema["pattern"])
    if "format" in schema and not is_utc_date_time(instance):
        out.add(path, "format", "string is not a UTC date-time such as 2026-01-31T09:30:00Z")


def _check_number(instance, schema, path, out):
    if "minimum" in schema and instance < schema["minimum"]:
        out.add(path, "minimum", "value %s is below the minimum %s"
                % (instance, schema["minimum"]))
    if "maximum" in schema and instance > schema["maximum"]:
        out.add(path, "maximum", "value %s is above the maximum %s"
                % (instance, schema["maximum"]))
    if "exclusiveMinimum" in schema and instance <= schema["exclusiveMinimum"]:
        out.add(path, "exclusiveMinimum", "value %s must be above %s"
                % (instance, schema["exclusiveMinimum"]))
    if "exclusiveMaximum" in schema and instance >= schema["exclusiveMaximum"]:
        out.add(path, "exclusiveMaximum", "value %s must be below %s"
                % (instance, schema["exclusiveMaximum"]))
