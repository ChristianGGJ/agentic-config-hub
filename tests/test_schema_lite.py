#!/usr/bin/env python3
"""Tests for scripts/schema_lite.py, the RS-1 validator (plan task t-2-2-1).

Covers TK-03 (an unsupported keyword is a schema error, never skipped) and
TK-04 (an oversize or deeply nested instance is rejected without a crash), plus
the keyword rules the contract check depends on: type-aware equality, the
end-of-string meaning of the dollar anchor, UTC date-time, and the path format.

Python 3.8+ standard library only. Temporary files live in tempfile folders.
"""

import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import schema_lite as S  # noqa: E402


def violations(instance, schema):
    return [(item.path, item.keyword) for item in S.validate(instance, schema)]


UNSUPPORTED = ("oneOf", "not", "if", "then", "else", "patternProperties",
               "propertyNames", "dependentRequired", "dependentSchemas",
               "prefixItems", "unevaluatedProperties", "unevaluatedItems",
               "contains", "$dynamicRef", "contentEncoding", "contentMediaType",
               "contentSchema")
BAD_PATTERNS = ("(?<=a)b", "(?<!a)b", "(?P<n>a)", "(?<n>a)", "(?i)a", "(?#note)",
                "[]a]", "[^]a]", "[abc", "(", "a\\", "\\Aa", "a\\Z", "*a")
GOOD_PATTERNS = ("^[0-9a-f]{64}$", "^([0-9a-f]{40}|[0-9a-f]{64})$", "(?:ab)+",
                 "a(?=b)", "a(?!b)", "^\\S[^\\r\\n]*$", "[$]", "\\$",
                 "^[0-9]+([.][0-9]+){2,3}$")


class TypeAndEqualityTests(unittest.TestCase):
    def test_bool_is_not_an_integer_or_a_number(self):
        self.assertEqual(violations(True, {"type": "integer"}), [("$", "type")])
        self.assertEqual(violations(False, {"type": "number"}), [("$", "type")])
        self.assertEqual(violations(1, {"type": "boolean"}), [("$", "type")])
        self.assertEqual(violations(True, {"type": "boolean"}), [])

    def test_integral_float_is_an_integer(self):
        self.assertEqual(violations(1.0, {"type": "integer"}), [])
        self.assertEqual(violations(1.5, {"type": "integer"}), [("$", "type")])
        self.assertEqual(violations("1", {"type": "number"}), [("$", "type")])

    def test_type_list_and_null(self):
        schema = {"type": ["string", "null"]}
        self.assertEqual(violations(None, schema), [])
        self.assertEqual(violations("x", schema), [])
        self.assertEqual(violations(3, schema), [("$", "type")])

    def test_enum_and_const_are_type_aware(self):
        self.assertEqual(violations(True, {"enum": [1]}), [("$", "enum")])
        self.assertEqual(violations(1, {"enum": [True]}), [("$", "enum")])
        self.assertEqual(violations(0, {"enum": [False]}), [("$", "enum")])
        self.assertEqual(violations(1.0, {"const": 1}), [])
        self.assertEqual(violations(1, {"const": 1.5}), [("$", "const")])
        nested = {"a": [1, {"b": True}]}
        self.assertEqual(violations({"a": [1, {"b": True}]}, {"const": nested}), [])
        self.assertEqual(violations({"a": [1, {"b": 1}]}, {"const": nested}),
                         [("$", "const")])


class ObjectKeywordTests(unittest.TestCase):
    def test_required_reports_the_path_of_the_missing_member(self):
        schema = {"type": "object", "required": ["a", "b"], "properties": {"a": {}, "b": {}}}
        self.assertEqual(violations({"a": 1}, schema), [("$.b", "required")])

    def test_additional_properties_false_reports_each_extra_member(self):
        schema = {"properties": {"a": {}}, "additionalProperties": False}
        self.assertEqual(violations({"a": 1, "z": 2, "y": 3}, schema),
                         [("$.y", "additionalProperties"), ("$.z", "additionalProperties")])

    def test_additional_properties_schema_applies_to_extra_members_only(self):
        schema = {"properties": {"a": {"type": "string"}},
                  "additionalProperties": {"type": "number"}}
        self.assertEqual(violations({"a": "x", "b": 1}, schema), [])
        self.assertEqual(violations({"a": "x", "b": "no"}, schema), [("$.b", "type")])

    def test_paths_use_dots_brackets_and_stay_ascii(self):
        schema = {"properties": {"CTL-01": {"type": "string"},
                                 "ok": {"items": {"type": "string"}}}}
        self.assertEqual(violations({"CTL-01": 1, "ok": ["a", 2]}, schema),
                         [("$['CTL-01']", "type"), ("$.ok[1]", "type")])
        odd = "na" + chr(239) + "ve"
        self.assertEqual(S.child_path("$", odd), "$['na\\xefve']")
        self.assertEqual(S.child_path("$.a", 3), "$.a[3]")


class ArrayKeywordTests(unittest.TestCase):
    def test_item_count_and_item_schema(self):
        self.assertEqual(violations([], {"minItems": 1}), [("$", "minItems")])
        self.assertEqual(violations([1, 2], {"maxItems": 1}), [("$", "maxItems")])
        self.assertEqual(violations([1, "a", 2], {"items": {"type": "integer"}}),
                         [("$[1]", "type")])

    def test_unique_items_compares_canonical_json(self):
        schema = {"uniqueItems": True}
        self.assertEqual(violations([1, True, 1.5], schema), [])
        self.assertEqual(violations([{"a": 1, "b": 2}, {"b": 2, "a": 1}], schema),
                         [("$[1]", "uniqueItems")])
        self.assertEqual(violations([1, 1.0], schema), [("$[1]", "uniqueItems")])
        self.assertEqual(violations([[1], [1, 1]], schema), [])
        self.assertEqual(violations(["a", "a"], schema), [("$[1]", "uniqueItems")])


class StringAndNumberKeywordTests(unittest.TestCase):
    def test_length_counts_code_points(self):
        self.assertEqual(violations(chr(0x1F600), {"maxLength": 1}), [])
        self.assertEqual(violations("ab", {"minLength": 3}), [("$", "minLength")])
        self.assertEqual(violations("abc", {"maxLength": 2}), [("$", "maxLength")])

    def test_pattern_is_a_search_and_dollar_is_the_end_of_the_string(self):
        self.assertEqual(violations("xxabcxx", {"pattern": "abc"}), [])
        self.assertEqual(violations("abc", {"pattern": "^[a-z]+$"}), [])
        self.assertEqual(violations("abc\n", {"pattern": "^[a-z]+$"}), [("$", "pattern")])
        self.assertEqual(violations("a\nb", {"pattern": "^a$"}), [("$", "pattern")])
        self.assertEqual(violations("a$", {"pattern": "^a\\$$"}), [])
        self.assertEqual(violations("a$\n", {"pattern": "^a\\$$"}), [("$", "pattern")])

    def test_translate_pattern_rewrites_only_the_anchor(self):
        self.assertEqual(S.translate_pattern("^a$"), "^a\\Z")
        self.assertEqual(S.translate_pattern("[$]"), "[$]")
        self.assertEqual(S.translate_pattern("a\\$"), "a\\$")

    def test_date_time_is_a_utc_timestamp_with_a_real_date(self):
        schema = {"type": "string", "format": "date-time"}
        for good in ("2026-10-09T12:00:00Z", "2026-10-09T12:00:00.123Z",
                     "2028-02-29T00:00:00Z"):
            self.assertEqual(violations(good, schema), [], good)
        for bad in ("2026-10-09", "2026-10-09T12:00:00", "2026-10-09T12:00:00z",
                    "2026-10-09T12:00:00+00:00", "2026-13-01T00:00:00Z",
                    "2026-02-30T00:00:00Z", "2026-10-09T24:00:00Z",
                    "2026-10-09T12:00:00Z\n"):
            self.assertEqual(violations(bad, schema), [("$", "format")], bad)

    def test_number_bounds(self):
        self.assertEqual(violations(0.84, {"minimum": 0.85}), [("$", "minimum")])
        self.assertEqual(violations(0.85, {"minimum": 0.85}), [])
        self.assertEqual(violations(11, {"maximum": 10}), [("$", "maximum")])
        self.assertEqual(violations(0, {"exclusiveMinimum": 0}),
                         [("$", "exclusiveMinimum")])
        self.assertEqual(violations(10, {"exclusiveMaximum": 10}),
                         [("$", "exclusiveMaximum")])

    def test_bounds_ignore_values_that_are_not_numbers(self):
        self.assertEqual(violations(True, {"minimum": 5}), [])
        self.assertEqual(violations("x", {"minimum": 5}), [])


class CombinatorAndReferenceTests(unittest.TestCase):
    def test_all_of_adds_the_errors_of_every_branch(self):
        schema = {"allOf": [{"type": "integer"}, {"minimum": 3}]}
        self.assertEqual(violations(5, schema), [])
        self.assertEqual(violations(2, schema), [("$", "minimum")])

    def test_any_of_needs_one_branch_and_summarizes_the_rest(self):
        schema = {"anyOf": [{"type": "integer"}, {"type": "null"}]}
        self.assertEqual(violations(None, schema), [])
        self.assertEqual(violations("x", schema), [("$", "anyOf")])
        message = S.validate("x", schema)[0].message
        self.assertIn("[0]", message)
        self.assertIn("[1]", message)

    def test_local_references_resolve(self):
        schema = {"$defs": {"n": {"type": "integer"}},
                  "properties": {"a": {"$ref": "#/$defs/n"}}}
        self.assertEqual(violations({"a": "x"}, schema), [("$.a", "type")])
        self.assertEqual(violations({"a": 1}, schema), [])

    def test_a_reference_cycle_is_a_limit_violation_not_a_crash(self):
        schema = {"$defs": {"a": {"$ref": "#/$defs/a"}}, "$ref": "#/$defs/a"}
        self.assertEqual([keyword for _, keyword in violations(1, schema)], ["limit"])

    def test_boolean_schemas(self):
        self.assertEqual(violations(1, True), [])
        self.assertEqual(violations(1, False), [("$", "false")])

    def test_violations_stop_at_twenty(self):
        found = S.validate(list(range(50)), {"items": {"type": "string"}})
        self.assertEqual(len(found), S.MAX_ERRORS)
        self.assertEqual(S.MAX_ERRORS, 20)


class SchemaErrorTests(unittest.TestCase):
    """TK-03: a keyword outside RS-1 stops the run; it is never skipped."""

    def test_each_unsupported_keyword_is_a_schema_error(self):
        for keyword in UNSUPPORTED:
            with self.subTest(keyword=keyword):
                with self.assertRaises(S.SchemaError) as context:
                    S.validate({}, {keyword: {}})
                self.assertIn(keyword, str(context.exception))

    def test_unknown_keywords_are_errors_too(self):
        for keyword in ("foo", "deprecated", "$anchor", "readOnly"):
            with self.subTest(keyword=keyword):
                with self.assertRaises(S.SchemaError):
                    S.validate({}, {keyword: True})

    def test_the_whole_schema_is_checked_even_where_the_instance_never_looks(self):
        schema = {"properties": {"later": {"anyOf": [{"oneOf": []}]}}}
        with self.assertRaises(S.SchemaError) as context:
            S.validate({}, schema)
        self.assertIn("oneOf", str(context.exception))

    def test_reference_rules(self):
        cases = (
            {"$ref": "https://example.com/x.json"},
            {"$ref": "other.json#/$defs/a"},
            {"$ref": "#/properties/a", "properties": {"a": {}}},
            {"$defs": {"a": {}}, "$ref": "#/$defs/missing"},
            {"$defs": {"a": {}}, "$ref": "#/$defs/a", "minimum": 1},
            {"$defs": {"a": {}}, "properties": {"p": {"$defs": {"b": {}}}}},
        )
        for schema in cases:
            with self.subTest(schema=schema):
                self.assertTrue(S.schema_problems(schema))
                with self.assertRaises(S.SchemaError):
                    S.validate({}, schema)

    def test_a_reference_may_carry_annotations_only(self):
        schema = {"$defs": {"a": {"type": "integer"}},
                  "$ref": "#/$defs/a", "description": "an annotation"}
        self.assertEqual(S.schema_problems(schema), [])

    def test_other_schema_defects(self):
        cases = (
            {"type": "str"}, {"type": []}, {"type": ["string", "string"]},
            {"enum": []}, {"enum": "a"}, {"required": ["a", "a"]},
            {"required": "a"}, {"minLength": -1}, {"minItems": True},
            {"uniqueItems": "yes"}, {"format": "email"}, {"minimum": "1"},
            {"properties": []}, {"items": [{"type": "string"}]},
            {"allOf": []}, {"anyOf": {}}, {"examples": {}}, {"title": 3},
            [], "text", 3,
        )
        for schema in cases:
            with self.subTest(schema=schema):
                self.assertTrue(S.schema_problems(schema))

    def test_an_unsatisfiable_object_schema_is_reported(self):
        schema = {"type": "object", "additionalProperties": False,
                  "required": ["a"], "properties": {}}
        problems = S.schema_problems(schema)
        self.assertEqual(len(problems), 1)
        self.assertIn("no instance can pass", problems[0][1])

    def test_patterns_outside_the_subset_are_schema_errors(self):
        for pattern in BAD_PATTERNS:
            with self.subTest(pattern=pattern):
                self.assertTrue(S.schema_problems({"pattern": pattern}))
                with self.assertRaises(S.SchemaError):
                    S.validate("a", {"pattern": pattern})

    def test_patterns_inside_the_subset_are_accepted(self):
        for pattern in GOOD_PATTERNS:
            with self.subTest(pattern=pattern):
                self.assertEqual(S.schema_problems({"pattern": pattern}), [])

    def test_every_problem_is_listed(self):
        problems = S.schema_problems({"oneOf": [], "not": {}})
        self.assertEqual(len(problems), 2)

    def test_a_very_deep_schema_is_reported_not_a_crash(self):
        schema = {}
        node = schema
        for _ in range(80):
            node["items"] = {}
            node = node["items"]
        problems = S.schema_problems(schema)
        self.assertEqual(len(problems), 1)
        self.assertIn("deeper", problems[0][1])


class LoadTests(unittest.TestCase):
    """TK-04: strict loading and limits, rejected without a crash."""

    def test_strict_json_is_parsed(self):
        self.assertEqual(S.loads(b'{"a": [1, 2.5, null, true]}'),
                         {"a": [1, 2.5, None, True]})
        self.assertEqual(S.loads('{"a": 1}'), {"a": 1})

    def test_a_byte_order_mark_is_accepted(self):
        self.assertEqual(S.loads(b'\xef\xbb\xbf{"a": 1}'), {"a": 1})

    def test_defects_are_load_errors(self):
        cases = (b'{"a": 1, "a": 2}', b"[NaN]", b"[Infinity]", b"[-Infinity]",
                 b"[1e999]", b"{", b"", b"\xff\xfe\x00", b'{"a": 1} trailing')
        for data in cases:
            with self.subTest(data=data):
                with self.assertRaises(S.LoadError):
                    S.loads(data)

    def test_size_limit(self):
        with self.assertRaises(S.LoadError) as context:
            S.loads(b" " * (S.MAX_BYTES + 1))
        self.assertIn("byte limit", str(context.exception))
        with self.assertRaises(S.LoadError):
            S.loads(b"[1, 2, 3]", limit=5)
        self.assertEqual(S.loads(b"[1]", limit=3), [1])

    def test_nesting_limit(self):
        self.assertEqual(S.nesting_depth(S.loads("[" * 64 + "]" * 64)), 64)
        with self.assertRaises(S.LoadError):
            S.loads("[" * 65 + "]" * 65)
        with self.assertRaises(S.LoadError):
            S.loads("[" * 100000 + "]" * 100000)
        with self.assertRaises(S.LoadError):
            S.loads('{"a":' * 100000)

    def test_nesting_depth_counts_containers(self):
        self.assertEqual(S.nesting_depth(5), 0)
        self.assertEqual(S.nesting_depth([]), 1)
        self.assertEqual(S.nesting_depth({"a": [1, {}]}), 3)

    def test_validation_limits_the_depth_of_a_python_structure(self):
        deep = []
        for _ in range(70):
            deep = [deep]
        schema = {"$defs": {"n": {"items": {"$ref": "#/$defs/n"}}}, "$ref": "#/$defs/n"}
        self.assertEqual([keyword for _, keyword in violations(deep, schema)], ["limit"])

    def test_files_are_checked_before_they_are_parsed(self):
        with tempfile.TemporaryDirectory() as folder:
            good = os.path.join(folder, "good.json")
            with open(good, "wb") as handle:
                handle.write(b'{"a": 1}')
            self.assertEqual(S.load_file(good), {"a": 1})
            big = os.path.join(folder, "big.json")
            with open(big, "wb") as handle:
                handle.write(b" " * (S.MAX_BYTES + 1))
            with self.assertRaises(S.LoadError) as context:
                S.load_file(big)
            self.assertIn("byte limit", str(context.exception))
            with self.assertRaises(S.LoadError):
                S.load_file(os.path.join(folder, "missing.json"))


if __name__ == "__main__":
    unittest.main()
