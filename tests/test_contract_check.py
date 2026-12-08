#!/usr/bin/env python3
"""Tests for scripts/contract_check.py (plan task t-2-2-1, test ids TK-01 to TK-08).

    TK-01 a valid sample of each of H1 to H7 is accepted
    TK-02 mutated samples are rejected with their JSON path
    TK-05 lint-schemas fails when an envelope differs or the H2 agent differs
    TK-06 semantic rules X1 to X5 each have a positive and a negative case
    TK-07 payload-schema output is object-rooted and self-contained
    TK-08 Windows path forms of --run-dir match; --json output is ASCII and stable

TK-03 and TK-04 (the validator itself) are in test_schema_lite.py. The samples and
the mutated samples are in tests/fixtures/contracts/. Every test that needs a
scratch file uses a tempfile folder, never the repository.

Python 3.8+ standard library only.
"""

import contextlib
import copy
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import contract_check as cc  # noqa: E402
import schema_lite  # noqa: E402

FIXTURES = os.path.join(REPO_ROOT, "tests", "fixtures", "contracts")
SCHEMAS = os.path.join(SCRIPTS_DIR, "harness", "schemas")
CLI = os.path.join(SCRIPTS_DIR, "contract_check.py")
MANIFEST = os.path.join(FIXTURES, "manifest.sample.md")
IDS = cc.CONTRACT_IDS
MISSING = object()
ENVELOPE_FIELDS = ("contract", "schema_version", "run_id", "producer", "created_at",
                   "manifest_hash", "status", "payload", "checks")
RUN_ID = "run-0001-fixture"


def read_json(path):
    with open(path, "rb") as handle:
        return json.loads(handle.read().decode("utf-8"))


def write_json(path, value):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, indent=2)
        handle.write("\n")


def sample(contract):
    return read_json(os.path.join(FIXTURES, "%s.valid.json" % contract))


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = cc.main(list(argv))
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def verdict(*argv):
    code, out, _ = run(*(list(argv) + ["--json"]))
    return code, json.loads(out)


def edit(doc, keys, value):
    node = doc
    for key in keys[:-1]:
        node = node[key]
    if value is MISSING:
        del node[keys[-1]]
    else:
        node[keys[-1]] = value
    return doc


def rules(result):
    return dict((item["rule"], item["result"]) for item in result["semantic"])


def cli(*argv, **options):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.update(options.get("env", {}))
    process = subprocess.run([sys.executable, CLI] + list(argv), stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, env=env)
    return process.returncode, process.stdout, process.stderr


class TempCase(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.tmp = holder.name

    def put(self, doc, name="contract.json", folder=None):
        path = os.path.join(folder or self.tmp, name)
        write_json(path, doc)
        return path


class ValidSamplesTests(unittest.TestCase):
    def test_each_valid_sample_is_accepted(self):  # TK-01
        for contract in IDS:
            with self.subTest(contract=contract):
                path = os.path.join(FIXTURES, "%s.valid.json" % contract)
                code, result = verdict("validate", path, "--manifest", MANIFEST)
                self.assertEqual(code, 0)
                self.assertTrue(result["valid"])
                self.assertEqual(result["stage"], "ok")
                self.assertEqual(result["contract"], contract)
                self.assertEqual(result["errors"], [])
                code, out, _ = run("validate", path, "--manifest", MANIFEST)
                self.assertEqual(code, 0)
                self.assertIn("RESULT: VALID", out)

    def test_the_bound_samples_match_the_sample_manifest(self):
        for contract in IDS:
            with self.subTest(contract=contract):
                path = os.path.join(FIXTURES, "%s.valid.json" % contract)
                code, result = verdict("validate", path, "--manifest", MANIFEST)
                self.assertEqual(code, 0)
                expected = "skipped" if contract == "H1" else "pass"
                self.assertEqual(rules(result)["X1"], expected)

    def test_a_bound_sample_is_invalid_without_the_manifest(self):
        for contract in IDS[1:]:
            with self.subTest(contract=contract):
                path = os.path.join(FIXTURES, "%s.valid.json" % contract)
                code, result = verdict("validate", path)
                self.assertEqual(code, 1)
                self.assertEqual(result["stage"], "semantic")
                self.assertEqual(rules(result)["X1"], "fail")
        code, result = verdict("validate", os.path.join(FIXTURES, "H1.valid.json"))
        self.assertEqual((code, rules(result)["X1"]), (0, "skipped"))

    def test_the_contract_option_must_agree_with_the_file(self):
        path = os.path.join(FIXTURES, "H1.valid.json")
        code, result = verdict("validate", path, "--contract", "H1")
        self.assertEqual(code, 0)
        code, result = verdict("validate", path, "--contract", "H2")
        self.assertEqual(code, 1)
        self.assertEqual(result["errors"][0]["path"], "$.contract")
        self.assertEqual(result["errors"][0]["keyword"], "const")

    def test_an_unknown_or_missing_contract_id_cannot_select_a_schema(self):
        for change in ("H9", MISSING, 7, ["H1"]):
            with self.subTest(contract=change):
                doc = edit(sample("H1"), ("contract",), change)
                code, result = verdict("validate", self.write_temp(doc))
                self.assertEqual(code, 1)
                self.assertEqual(result["errors"][0]["path"], "$.contract")

    def write_temp(self, doc):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        path = os.path.join(holder.name, "contract.json")
        write_json(path, doc)
        return path

    def test_a_non_object_root_is_invalid_not_a_crash(self):
        code, result = verdict("validate", self.write_temp([]), "--contract", "H1")
        self.assertEqual(code, 1)
        self.assertEqual(result["errors"][0]["path"], "$")
        self.assertEqual(result["errors"][0]["keyword"], "type")


def envelope_cases():
    cases = [("missing %s" % field, (field,), MISSING, "$." + field, "required")
             for field in ENVELOPE_FIELDS]
    return cases + [
        ("bad status", ("status",), "done", "$.status", "enum"),
        ("extra member", ("extra",), True, "$.extra", "additionalProperties"),
        ("schema_version as text", ("schema_version",), "1", "$.schema_version", "type"),
        ("schema_version zero", ("schema_version",), 0, "$.schema_version", "minimum"),
        ("run_id ending in a newline", ("run_id",), "run-1\n", "$.run_id", "pattern"),
        ("empty run_id", ("run_id",), "", "$.run_id", "pattern"),
        ("long run_id", ("run_id",), "r" * 129, "$.run_id", "pattern"),
        ("date-only created_at", ("created_at",), "2026-10-09", "$.created_at", "format"),
        ("uppercase manifest_hash", ("manifest_hash",), "A" * 64, "$.manifest_hash", "pattern"),
        ("unknown surface", ("producer", "surface"), "terminal",
         "$.producer.surface", "enum"),
        ("short engine version", ("producer", "engine_version"), "2.1",
         "$.producer.engine_version", "pattern"),
        ("bad check result", ("checks", 0, "result"), "maybe", "$.checks[0].result", "enum"),
        ("payload as a list", ("payload",), [], "$.payload", "type"),
    ]


PAYLOAD_CASES = (
    ("H1", "component without owner", ("payload", "components", 0, "owner"), MISSING,
     "$.payload.components[0].owner", "required"),
    ("H1", "criteria as text", ("payload", "components", 0, "acceptance_criteria"), "x",
     "$.payload.components[0].acceptance_criteria", "type"),
    ("H2", "unknown role", ("payload", "agent", "role"), "boss",
     "$.payload.agent.role", "enum"),
    ("H2", "agent without domain", ("payload", "agent", "domain"), MISSING,
     "$.payload.agent.domain", "required"),
    ("H2", "unknown harness in extras", ("payload", "agent", "extras", "codex"), {},
     "$.payload.agent.extras.codex", "additionalProperties"),
    ("H2", "unknown tool class", ("payload", "agent", "tools"), ["read", "teleport"],
     "$.payload.agent.tools[1]", "pattern"),
    ("H2", "duplicate tool", ("payload", "agent", "tools"), ["read", "read"],
     "$.payload.agent.tools[1]", "uniqueItems"),
    ("H2", "no session type", ("payload", "agent", "session_types"), [],
     "$.payload.agent.session_types", "minItems"),
    ("H2", "zero turns", ("payload", "agent", "limits", "max_turns"), 0,
     "$.payload.agent.limits.max_turns", "minimum"),
    ("H2", "zero budget", ("payload", "agent", "limits", "budget", "usd"), 0,
     "$.payload.agent.limits.budget.usd", "exclusiveMinimum"),
    ("H2", "two-line description", ("payload", "agent", "description"), "a\nb",
     "$.payload.agent.description", "pattern"),
    ("H2", "uppercase name", ("payload", "agent", "name"), "Cs_Example",
     "$.payload.agent.name", "pattern"),
    ("H2", "skill outside skills", ("payload", "agent", "skills"), ["agents/x"],
     "$.payload.agent.skills[0]", "pattern"),
    ("H2", "unknown control id", ("payload", "target_r1", "CTL-99"), "ENFORCED",
     "$.payload.target_r1['CTL-99']", "additionalProperties"),
    ("H2", "unknown level", ("payload", "target_r1", "CTL-02"), "MAYBE",
     "$.payload.target_r1['CTL-02']", "enum"),
    ("H2", "missing exit condition", ("payload", "exit_conditions", "oscillation"), MISSING,
     "$.payload.exit_conditions.oscillation", "required"),
    ("H3", "score of 0.84", ("payload", "baseline_scores", 1, "score"), 0.84,
     "$.payload.baseline_scores[1].score", "minimum"),
    ("H3", "score as text", ("payload", "baseline_scores", 1, "score"), "0.9",
     "$.payload.baseline_scores[1].score", "type"),
    ("H3", "score without a metric name", ("payload", "baseline_scores", 0, "metric"),
     MISSING, "$.payload.baseline_scores[0].metric", "required"),
    ("H3", "scores as the old map", ("payload", "baseline_scores"), {"accuracy": 0.9},
     "$.payload.baseline_scores", "type"),
    ("H3", "no baseline scores", ("payload", "baseline_scores"), [],
     "$.payload.baseline_scores", "minItems"),
    ("H3", "short eval hash", ("payload", "eval_set", "sha256"), "abc",
     "$.payload.eval_set.sha256", "pattern"),
    ("H4", "unknown severity", ("payload", "findings", 0, "severity"), "SEVERE",
     "$.payload.findings[0].severity", "enum"),
    ("H4", "finding without evidence", ("payload", "findings", 0, "evidence"), MISSING,
     "$.payload.findings[0].evidence", "required"),
    ("H5", "bad exit state", ("payload", "exit_condition_status", "budget", "state"),
     "maybe", "$.payload.exit_condition_status.budget.state", "enum"),
    ("H5", "empty next step", ("payload", "next_step"), "", "$.payload.next_step",
     "minLength"),
    ("H6", "approval date", ("payload", "approvals", 0, "approved_at"), "yesterday",
     "$.payload.approvals[0].approved_at", "format"),
    ("H6", "file without hash", ("payload", "files", 0, "sha256"), MISSING,
     "$.payload.files[0].sha256", "required"),
    ("H7", "unknown verdict", ("payload", "verdict"), "PARTIAL", "$.payload.verdict", "enum"),
    ("H7", "short tree hash", ("payload", "tree_hash"), "abc", "$.payload.tree_hash",
     "pattern"),
    ("H7", "skipped criterion", ("payload", "criteria_results", 0, "result"), "skipped",
     "$.payload.criteria_results[0].result", "enum"),
    ("H7", "exit code as boolean", ("payload", "exit_code"), False, "$.payload.exit_code",
     "type"),
    ("H1", "no components", ("payload", "components"), [], "$.payload.components",
     "minItems"),
    ("H2", "no tools", ("payload", "agent", "tools"), [], "$.payload.agent.tools",
     "minItems"),
    ("H2", "no controls in target_r1", ("payload", "target_r1"), {}, "$.payload.target_r1",
     "anyOf"),
    ("H4", "no criteria", ("payload", "criteria"), [], "$.payload.criteria", "minItems"),
    ("H6", "no files", ("payload", "files"), [], "$.payload.files", "minItems"),
    ("H7", "no criterion results", ("payload", "criteria_results"), [],
     "$.payload.criteria_results", "minItems"),
)


class MutationTests(TempCase):  # TK-02
    def expect_failure(self, contract, doc, path, keyword):
        code, result = verdict("validate", self.put(doc), "--contract", contract)
        self.assertEqual(code, 1)
        self.assertEqual(result["stage"], "schema")
        self.assertEqual(len(result["errors"]), 1, result["errors"])
        self.assertEqual(result["errors"][0]["path"], path)
        self.assertEqual(result["errors"][0]["keyword"], keyword)
        self.assertEqual(result["semantic"], [])

    def test_committed_invalid_samples_fail_with_their_path(self):
        expected = read_json(os.path.join(FIXTURES, "expected-failures.json"))
        folder = os.path.join(FIXTURES, "invalid")
        self.assertEqual(sorted(os.listdir(folder)), sorted(expected))
        self.assertEqual(sorted(set(entry["contract"] for entry in expected.values())),
                         sorted(IDS))
        for name in sorted(expected):
            with self.subTest(sample=name):
                code, result = verdict("validate", os.path.join(folder, name))
                self.assertEqual(code, 1)
                self.assertEqual(result["stage"], "schema")
                self.assertEqual(result["contract"], expected[name]["contract"])
                self.assertEqual(len(result["errors"]), 1, result["errors"])
                self.assertEqual(result["errors"][0]["path"], expected[name]["path"])
                self.assertEqual(result["errors"][0]["keyword"], expected[name]["keyword"])

    def test_the_committed_samples_cover_the_listed_kinds_of_defect(self):
        expected = read_json(os.path.join(FIXTURES, "expected-failures.json"))
        keywords = set(entry["keyword"] for entry in expected.values())
        for keyword in ("required", "enum", "additionalProperties", "type", "pattern",
                        "minimum", "minItems", "anyOf"):
            self.assertIn(keyword, keywords)
        self.assertEqual(expected["H3.score-below-minimum.json"]["keyword"], "minimum")
        self.assertEqual(expected["H2.run-id-newline.json"]["path"], "$.run_id")
        for name in ("H1.no-components.json", "H2.empty-target-r1.json", "H2.no-tools.json",
                     "H3.empty-baseline-scores.json", "H4.no-criteria.json",
                     "H6.no-files.json", "H7.vacuous-pass.json"):
            self.assertIn(name, expected)
        vacuous = read_json(os.path.join(FIXTURES, "invalid", "H7.vacuous-pass.json"))
        self.assertEqual(vacuous["checks"], [])
        self.assertEqual(vacuous["payload"]["criteria_results"], [])
        self.assertEqual((vacuous["payload"]["verdict"], vacuous["payload"]["exit_code"]),
                         ("PASS", 0))

    def test_every_envelope_mutation_of_every_contract(self):
        for contract in IDS:
            for label, keys, value, path, keyword in envelope_cases():
                with self.subTest(contract=contract, mutation=label):
                    doc = edit(sample(contract), keys, value)
                    self.expect_failure(contract, doc, path, keyword)

    def test_payload_mutations(self):
        for contract, label, keys, value, path, keyword in PAYLOAD_CASES:
            with self.subTest(contract=contract, mutation=label):
                doc = edit(sample(contract), keys, value)
                self.expect_failure(contract, doc, path, keyword)

    def test_the_h3_minimum_is_inclusive(self):
        doc = edit(sample("H3"), ("payload", "baseline_scores", 1, "score"), 0.85)
        code, result = verdict("validate", self.put(doc), "--manifest", MANIFEST)
        self.assertEqual(code, 0, result)

    def test_one_entry_is_enough_where_an_array_may_not_be_empty(self):
        shutil.copytree(os.path.join(FIXTURES, "H6.files"), os.path.join(self.tmp, "H6.files"))
        cases = (("H1", ("payload", "components")), ("H3", ("payload", "baseline_scores")),
                 ("H4", ("payload", "criteria")), ("H6", ("payload", "files")),
                 ("H7", ("payload", "criteria_results")))
        for contract, keys in cases:
            with self.subTest(contract=contract):
                doc = sample(contract)
                node = doc
                for key in keys[:-1]:
                    node = node[key]
                node[keys[-1]] = node[keys[-1]][:1]
                code, result = verdict("validate", self.put(doc), "--manifest", MANIFEST)
                self.assertEqual(code, 0, result)
        doc = edit(sample("H2"), ("payload", "target_r1"), {"CTL-23": "UNAVAILABLE"})
        code, result = verdict("validate", self.put(doc), "--manifest", MANIFEST)
        self.assertEqual(code, 0, result)

    def test_semantic_rules_wait_for_a_valid_schema(self):
        doc = edit(sample("H7"), ("payload", "verdict"), "PARTIAL")
        code, result = verdict("validate", self.put(doc))
        self.assertEqual(code, 1)
        self.assertEqual(result["semantic"], [])

    def test_many_defects_stop_at_twenty_errors(self):
        doc = sample("H5")
        doc["payload"]["deviations"] = list(range(30))
        code, result = verdict("validate", self.put(doc))
        self.assertEqual(code, 1)
        self.assertEqual(len(result["errors"]), 20)
        self.assertTrue(result["truncated"])


class LintSchemasTests(TempCase):  # TK-05
    def schemas(self):
        self.copies = getattr(self, "copies", 0) + 1
        target = os.path.join(self.tmp, "schemas-%d" % self.copies)
        shutil.copytree(SCHEMAS, target)
        return target

    def change(self, folder, name, mutate):
        path = os.path.join(folder, name)
        doc = read_json(path)
        mutate(doc)
        write_json(path, doc)

    def lint(self, folder):
        code, result = verdict("lint-schemas", "--schemas-dir", folder)
        problems = dict((entry["file"], entry["problems"]) for entry in result["files"])
        return code, result, problems

    def test_the_committed_schemas_pass(self):
        code, result, problems = self.lint(SCHEMAS)
        self.assertEqual(code, 0, problems)
        self.assertTrue(result["passed"])
        self.assertEqual(result["problems"], 0)
        linted = [entry["file"] for entry in result["files"]]
        for name in [cc.CONTRACT_FILE[contract] for contract in IDS] + [cc.AGENT_SOURCE_FILE]:
            self.assertIn(name, linted)
        self.assertTrue(all(entry["passed"] for entry in result["files"]), problems)
        code, out, _ = run("lint-schemas")
        self.assertEqual(code, 0)
        self.assertIn("RESULT: PASS", out)

    def test_one_differing_envelope_member_fails(self):
        for contract in IDS[1:]:
            with self.subTest(contract=contract):
                folder = os.path.join(self.tmp, "copy-" + contract)
                shutil.copytree(SCHEMAS, folder)
                self.change(folder, cc.CONTRACT_FILE[contract],
                            lambda doc: doc["properties"]["status"]["enum"].remove("escalated"))
                code, result, problems = self.lint(folder)
                self.assertEqual(code, 1)
                found = problems[cc.CONTRACT_FILE[contract]]
                self.assertTrue(any("envelope differs from H1" in text and
                                    "properties.status" in text for text in found), found)
                others = [name for name in problems if problems[name]]
                self.assertEqual(others, [cc.CONTRACT_FILE[contract]])

    def test_a_differing_reference_envelope_fails_the_others(self):
        folder = self.schemas()
        self.change(folder, cc.CONTRACT_FILE["H1"],
                    lambda doc: doc["required"].remove("checks"))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        failing = sorted(name for name in problems if problems[name])
        self.assertEqual(failing, sorted(cc.CONTRACT_FILE[c] for c in IDS))
        for contract in IDS[1:]:
            self.assertTrue(any("envelope differs from H1" in text
                                for text in problems[cc.CONTRACT_FILE[contract]]))

    def test_an_envelope_weakened_in_all_seven_schemas_is_still_caught(self):
        folder = self.schemas()
        for contract in IDS:
            self.change(folder, cc.CONTRACT_FILE[contract],
                        lambda doc: doc["required"].remove("run_id"))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        for contract in IDS:
            found = problems[cc.CONTRACT_FILE[contract]]
            self.assertTrue(any("nine envelope members" in text for text in found), found)
            self.assertFalse(any("envelope differs" in text for text in found), found)
        folder = self.schemas()
        for contract in IDS:
            self.change(folder, cc.CONTRACT_FILE[contract],
                        lambda doc: doc.update({"additionalProperties": True}))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        self.assertTrue(all(any("additionalProperties to false" in text for text in
                                problems[cc.CONTRACT_FILE[c]]) for c in IDS))

    def test_the_check_definition_and_the_required_list_are_part_of_the_envelope(self):
        folder = self.schemas()
        self.change(folder, cc.CONTRACT_FILE["H3"],
                    lambda doc: doc["$defs"]["check"]["properties"]["result"]["enum"].append("x"))
        self.change(folder, cc.CONTRACT_FILE["H5"],
                    lambda doc: doc["required"].remove("manifest_hash"))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        self.assertTrue(any("$defs.check" in t for t in problems[cc.CONTRACT_FILE["H3"]]))
        self.assertTrue(any("envelope.required" in t for t in problems[cc.CONTRACT_FILE["H5"]]))

    def test_payload_and_title_may_differ(self):
        folder = self.schemas()
        self.change(folder, cc.CONTRACT_FILE["H3"],
                    lambda doc: doc.update(title="A different title"))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 0, problems)

    def test_the_h2_agent_definition_must_equal_the_agent_source(self):
        folder = self.schemas()
        self.change(folder, cc.CONTRACT_FILE["H2"],
                    lambda doc: doc["$defs"]["agent"]["properties"]["role"]["enum"].append("x"))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        found = problems[cc.CONTRACT_FILE["H2"]]
        self.assertTrue(any("agent definition differs" in t and "agent.properties.role.enum"
                            in t for t in found), found)

    def test_changing_only_the_agent_source_also_fails(self):
        folder = self.schemas()
        self.change(folder, cc.AGENT_SOURCE_FILE,
                    lambda doc: doc["properties"]["model_tier"]["enum"].append("x"))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        self.assertTrue(any("agent definition differs" in t
                            for t in problems[cc.CONTRACT_FILE["H2"]]))

    def test_root_identity_keys_of_the_agent_source_are_not_compared(self):
        folder = self.schemas()
        self.change(folder, cc.AGENT_SOURCE_FILE, lambda doc: doc.update({"$id": "other/id"}))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 0, problems)

    def test_the_h2_payload_must_use_the_shared_agent_definition(self):
        folder = self.schemas()
        self.change(folder, cc.CONTRACT_FILE["H2"],
                    lambda doc: doc["properties"]["payload"]["properties"].update(
                        {"agent": {"type": "object"}}))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        self.assertTrue(any("must be a $ref" in t for t in problems[cc.CONTRACT_FILE["H2"]]))

    def test_missing_files_are_reported(self):
        folder = self.schemas()
        os.remove(os.path.join(folder, cc.CONTRACT_FILE["H6"]))
        os.remove(os.path.join(folder, cc.AGENT_SOURCE_FILE))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        self.assertEqual(problems[cc.CONTRACT_FILE["H6"]], ["file is missing"])
        self.assertEqual(problems[cc.AGENT_SOURCE_FILE], ["file is missing"])

    def test_an_unsupported_keyword_is_a_lint_problem(self):
        folder = self.schemas()
        self.change(folder, cc.CONTRACT_FILE["H4"],
                    lambda doc: doc["properties"]["payload"]["properties"]["findings"]
                    .update({"contains": {}}))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        self.assertTrue(any("contains" in t for t in problems[cc.CONTRACT_FILE["H4"]]))

    def test_identity_checks_of_each_contract_schema(self):
        folder = self.schemas()
        name = cc.CONTRACT_FILE["H3"]
        self.change(folder, name, lambda doc: doc.update({"$schema": "draft-07"}))
        self.change(folder, name, lambda doc: doc["properties"].update({"contract": {"const": "H4"}}))
        self.change(folder, name, lambda doc: doc["properties"]["payload"].update({"type": "array"}))
        self.change(folder, name, lambda doc: doc.update({"type": "array"}))
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        joined = " | ".join(problems[name])
        for text in ("$schema must be", "must have type object", "properties.contract",
                     "properties.payload"):
            self.assertIn(text, joined)

    def test_an_unreadable_schema_file_is_a_problem(self):
        folder = self.schemas()
        with open(os.path.join(folder, cc.CONTRACT_FILE["H5"]), "w") as handle:
            handle.write("{not json")
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        self.assertTrue(any("invalid JSON" in t for t in problems[cc.CONTRACT_FILE["H5"]]))

    def test_other_schema_files_in_the_folder_are_linted_too(self):
        folder = self.schemas()
        write_json(os.path.join(folder, "tier-map.schema.json"), {"type": "object"})
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 0, problems)
        write_json(os.path.join(folder, "tier-map.schema.json"), {"oneOf": []})
        code, result, problems = self.lint(folder)
        self.assertEqual(code, 1)
        self.assertTrue(problems["tier-map.schema.json"])

    def test_a_missing_folder_is_a_usage_error(self):
        code, out, err = run("lint-schemas", "--schemas-dir", os.path.join(self.tmp, "none"))
        self.assertEqual(code, 2)
        self.assertIn("no such directory", err)

    def test_a_broken_schema_makes_every_verdict_for_it_invalid(self):
        sample_path = os.path.join(FIXTURES, "H5.valid.json")
        name = cc.CONTRACT_FILE["H5"]
        breakers = (
            lambda doc: doc["properties"]["payload"]["properties"]["next_step"].update(
                {"oneOf": []}),
            lambda doc: doc["properties"]["payload"]["properties"]["next_step"].update(
                {"pattern": "(?<=a)b"}),
            lambda doc: doc["properties"]["payload"]["properties"]["next_step"].update(
                {"format": "email"}),
        )
        for index, breaker in enumerate(breakers):
            with self.subTest(breaker=index):
                folder = os.path.join(self.tmp, "broken-%d" % index)
                shutil.copytree(SCHEMAS, folder)
                self.change(folder, name, breaker)
                code, result = verdict("validate", sample_path, "--schemas-dir", folder)
                self.assertEqual(code, 1)
                self.assertEqual(result["stage"], "schema-file")
                self.assertFalse(result["valid"])
        folder = os.path.join(self.tmp, "gone")
        shutil.copytree(SCHEMAS, folder)
        os.remove(os.path.join(folder, name))
        code, result = verdict("validate", sample_path, "--schemas-dir", folder)
        self.assertEqual((code, result["stage"]), (1, "schema-file"))
        with open(os.path.join(folder, name), "w") as handle:
            handle.write("{not json")
        code, result = verdict("validate", sample_path, "--schemas-dir", folder)
        self.assertEqual((code, result["stage"]), (1, "schema-file"))


class SemanticRuleTests(TempCase):  # TK-06
    def check(self, doc, *extra, **options):
        name = options.get("name", "contract.json")
        path = self.put(doc, name=name, folder=options.get("folder"))
        arguments = list(extra)
        if options.get("bound", True) and "--manifest" not in arguments:
            arguments += ["--manifest", MANIFEST]
        return verdict("validate", path, *arguments)

    def test_x1_manifest_hash_equals_the_manifest_digest(self):
        doc = sample("H5")
        code, result = self.check(doc, "--manifest", MANIFEST)
        self.assertEqual((code, rules(result)["X1"]), (0, "pass"))
        with open(MANIFEST, "rb") as handle:
            data = handle.read().replace(b"\r\n", b"\n")
        crlf = os.path.join(self.tmp, "manifest-crlf.md")
        with open(crlf, "wb") as handle:
            handle.write(data.replace(b"\n", b"\r\n"))
        code, result = self.check(doc, "--manifest", crlf)
        self.assertEqual((code, rules(result)["X1"]), (0, "pass"))
        changed = os.path.join(self.tmp, "manifest-changed.md")
        with open(changed, "wb") as handle:
            handle.write(data + b"one more line\n")
        code, result = self.check(doc, "--manifest", changed)
        self.assertEqual(code, 1)
        self.assertEqual(result["stage"], "semantic")
        self.assertEqual(rules(result)["X1"], "fail")
        code, result = self.check(doc, "--manifest", os.path.join(self.tmp, "none.md"))
        self.assertEqual((code, rules(result)["X1"]), (1, "fail"))

    def test_x1_needs_the_manifest_when_the_hash_is_set(self):
        code, result = self.check(sample("H5"), bound=False)
        self.assertEqual(code, 1)
        self.assertEqual(result["stage"], "semantic")
        self.assertEqual(rules(result)["X1"], "fail")
        message = [item for item in result["semantic"] if item["rule"] == "X1"][0]["message"]
        self.assertIn("--manifest", message)
        code, out, _ = run("validate", self.put(sample("H5")))
        self.assertEqual(code, 1)
        self.assertIn("X1 fail", out)
        self.assertIn("RESULT: INVALID", out)

    def test_x1_is_skipped_only_when_the_hash_is_null(self):
        for extra in ((), ("--manifest", MANIFEST)):
            with self.subTest(extra=extra):
                code, result = self.check(sample("H1"), *extra, bound=False)
                self.assertEqual((code, rules(result)["X1"]), (0, "skipped"))
        code, out, _ = run("validate", self.put(sample("H1")))
        self.assertIn("X1 skipped", out)

    def h7(self, verdict_value, results, exit_code):
        doc = sample("H7")
        doc["payload"]["verdict"] = verdict_value
        doc["payload"]["criteria_results"] = [
            {"id": "C%d" % number, "result": result, "evidence": "e"}
            for number, result in enumerate(results, 1)]
        doc["payload"]["exit_code"] = exit_code
        return doc

    def test_x2_verdict_results_and_exit_code_agree(self):
        good = (("PASS", ["pass", "pass"], 0), ("FAIL", ["pass", "fail"], 1),
                ("FAIL", ["fail"], 2))
        for args in good:
            with self.subTest(args=args):
                code, result = self.check(self.h7(*args))
                self.assertEqual((code, rules(result)["X2"]), (0, "pass"))
        bad = (("PASS", ["pass", "fail"], 0), ("FAIL", ["pass", "pass"], 0),
               ("PASS", ["pass"], 2), ("FAIL", ["fail"], 0), ("FAIL", ["pass"], 1))
        for args in bad:
            with self.subTest(args=args):
                code, result = self.check(self.h7(*args))
                self.assertEqual(code, 1)
                self.assertEqual(rules(result)["X2"], "fail")
        self.assertNotIn("X2", rules(self.check(sample("H5"))[1]))

    def test_x2_a_verdict_over_zero_criteria_fails(self):
        for args in (("PASS", [], 0), ("FAIL", [], 1)):
            with self.subTest(args=args):
                code, result = self.check(self.h7(*args))
                self.assertEqual((code, result["stage"]), (1, "schema"))
                self.assertEqual(result["errors"][0]["path"], "$.payload.criteria_results")
        folder = os.path.join(self.tmp, "no-minimum")
        shutil.copytree(SCHEMAS, folder)
        path = os.path.join(folder, cc.CONTRACT_FILE["H7"])
        schema = read_json(path)
        del schema["properties"]["payload"]["properties"]["criteria_results"]["minItems"]
        write_json(path, schema)
        for args in (("PASS", [], 0), ("FAIL", [], 1)):
            with self.subTest(args=args, schema="without minItems"):
                code, result = self.check(self.h7(*args), "--schemas-dir", folder)
                self.assertEqual((code, rules(result)["X2"]), (1, "fail"))
        bare = {"payload": {"criteria_results": [], "verdict": "PASS", "exit_code": 0}}
        self.assertEqual(cc.rule_x2(bare)["result"], "fail")

    def h6_folder(self):
        folder = os.path.join(self.tmp, "package")
        shutil.copytree(os.path.join(FIXTURES, "H6.files"), os.path.join(folder, "H6.files"))
        return folder

    def test_x3_files_are_rehashed_from_disk(self):
        code, result = verdict("validate", os.path.join(FIXTURES, "H6.valid.json"),
                               "--manifest", MANIFEST)
        self.assertEqual((code, rules(result)["X3"]), (0, "pass"))
        folder = self.h6_folder()
        code, result = self.check(sample("H6"), folder=folder)
        self.assertEqual((code, rules(result)["X3"]), (0, "pass"))
        with open(os.path.join(folder, "H6.files", "artifact.txt"), "ab") as handle:
            handle.write(b"x")
        code, result = self.check(sample("H6"), folder=folder)
        self.assertEqual((code, rules(result)["X3"]), (1, "fail"))
        os.remove(os.path.join(folder, "H6.files", "artifact.txt"))
        code, result = self.check(sample("H6"), folder=folder)
        self.assertEqual((code, rules(result)["X3"]), (1, "fail"))
        self.assertNotIn("X3", rules(self.check(sample("H7"))[1]))

    def test_x3_a_path_may_not_leave_the_contract_folder(self):
        folder = self.h6_folder()
        for path in ("../outside.txt", "H6.files/../../x", "/abs/file.txt",
                     "C:/Windows/win.ini", "C:file.txt", "\\\\server\\share\\f",
                     "sub\\D:x", "sub/D:x", "a/b:c/d", "H6.files/artifact.txt:stream"):
            with self.subTest(path=path):
                doc = edit(sample("H6"), ("payload", "files", 0, "path"), path)
                code, result = self.check(doc, folder=folder)
                self.assertEqual((code, rules(result)["X3"]), (1, "fail"))
        doc = edit(sample("H6"), ("payload", "files", 0, "path"), "H6.files\\artifact.txt")
        code, result = self.check(doc, folder=folder)
        self.assertEqual((code, rules(result)["X3"]), (0, "pass"))

    def test_x3_a_colon_in_any_part_is_refused(self):
        for relative in ("sub\\D:x", "sub/D:x", "a/b:c/d", "H6.files/artifact.txt:stream",
                         "D:x"):
            with self.subTest(relative=relative):
                self.assertIsNone(cc._path_in_folder(self.tmp, relative))
        inside = cc._path_in_folder(self.tmp, "sub/dir\\file.txt")
        self.assertEqual(os.path.normcase(inside),
                         os.path.normcase(os.path.join(self.tmp, "sub", "dir", "file.txt")))

    def run_dir(self, name=RUN_ID):
        folder = os.path.join(self.tmp, name)
        os.makedirs(folder, exist_ok=True)
        return folder

    def test_x4_run_id_equals_the_run_directory_name(self):
        folder = self.run_dir()
        code, result = self.check(sample("H5"), "--run-dir", folder, folder=folder)
        self.assertEqual((code, rules(result)["X4"]), (0, "pass"))
        other = self.run_dir("run-0002-other")
        code, result = self.check(sample("H5"), "--run-dir", other, folder=other)
        self.assertEqual((code, rules(result)["X4"]), (1, "fail"))
        self.assertIn("does not equal", result["semantic"][-2]["message"])

    def test_x4_the_file_must_sit_inside_the_run_directory(self):
        folder = self.run_dir()
        elsewhere = os.path.join(self.tmp, "elsewhere")
        os.makedirs(elsewhere)
        code, result = self.check(sample("H5"), "--run-dir", folder, folder=elsewhere)
        self.assertEqual((code, rules(result)["X4"]), (1, "fail"))
        nested = os.path.join(folder, "contracts")
        os.makedirs(nested)
        code, result = self.check(sample("H5"), "--run-dir", folder, folder=nested)
        self.assertEqual((code, rules(result)["X4"]), (0, "pass"))

    def test_x4_is_skipped_visibly_without_a_run_dir(self):
        code, result = self.check(sample("H5"))
        self.assertEqual((code, rules(result)["X4"]), (0, "skipped"))

    def test_x5_status_and_checks_agree(self):
        ok_checks = [{"name": "c", "result": "pass", "evidence": ""}]
        failed = [{"name": "c", "result": "fail", "evidence": ""}]
        evidenced = [{"name": "c", "result": "pass", "evidence": "stopped at the turn cap"}]
        silent = [{"name": "c", "result": "skipped", "evidence": "   "}]
        cases = (
            ("ok", ok_checks, "pass"), ("ok", [], "pass"),
            ("ok", [{"name": "c", "result": "skipped", "evidence": ""}], "pass"),
            ("failed", failed, "pass"), ("capped", evidenced, "pass"),
            ("escalated", failed, "pass"),
            ("ok", failed, "fail"), ("ok", ok_checks + failed, "fail"),
            ("capped", [], "fail"), ("refused", ok_checks, "fail"),
            ("escalated", silent, "fail"),
        )
        for status, checks, expected in cases:
            with self.subTest(status=status, checks=checks):
                doc = sample("H5")
                doc["status"] = status
                doc["checks"] = checks
                code, result = self.check(doc)
                self.assertEqual(rules(result)["X5"], expected)
                self.assertEqual(code, 0 if expected == "pass" else 1)

    def test_a_weakened_schema_cannot_crash_a_rule(self):
        folder = os.path.join(self.tmp, "weak")
        shutil.copytree(SCHEMAS, folder)
        path = os.path.join(folder, cc.CONTRACT_FILE["H7"])
        schema = read_json(path)
        schema["properties"]["payload"]["required"].remove("criteria_results")
        write_json(path, schema)
        doc = sample("H7")
        del doc["payload"]["criteria_results"]
        code, result = verdict("validate", self.put(doc), "--schemas-dir", folder)
        self.assertEqual(code, 1)
        self.assertEqual(rules(result)["X2"], "fail")
        code, out, err = run("validate", self.put(doc), "--schemas-dir", folder)
        self.assertEqual((code, err), (1, ""))

    def test_every_contract_is_subject_to_x5(self):
        for contract in IDS:
            with self.subTest(contract=contract):
                doc = sample(contract)
                doc["checks"][0]["result"] = "fail"
                code, result = self.check(doc, "--manifest", MANIFEST,
                                          folder=self.run_dir(), name=contract + ".json")
                self.assertEqual((code, rules(result)["X5"]), (1, "fail"))


def refs_in(node, found):
    if isinstance(node, dict):
        if "$ref" in node:
            found.append(node["$ref"])
        for value in node.values():
            refs_in(value, found)
    elif isinstance(node, list):
        for value in node:
            refs_in(value, found)
    return found


class PayloadSchemaTests(unittest.TestCase):  # TK-07
    def payload_schema(self, contract):
        code, out, err = run("payload-schema", contract)
        self.assertEqual((code, err), (0, ""))
        return json.loads(out)

    def test_each_payload_schema_is_object_rooted_and_self_contained(self):
        for contract in IDS:
            with self.subTest(contract=contract):
                built = self.payload_schema(contract)
                self.assertEqual(built["type"], "object")
                self.assertEqual(built["$schema"], cc.SCHEMA_URI)
                self.assertEqual(schema_lite.schema_problems(built), [])
                definitions = built.get("$defs", {})
                for ref in refs_in(built, []):
                    self.assertTrue(ref.startswith("#/$defs/"), ref)
                    self.assertIn(ref[len("#/$defs/"):], definitions)
                self.assertNotIn("contract", built["properties"])
                self.assertNotIn("run_id", built["properties"])
                self.assertEqual(sorted(definitions), sorted(set(
                    ref[len("#/$defs/"):] for ref in refs_in(built, []))
                    | set(self.closure(built))))

    def closure(self, built):
        names = set()
        pending = [ref[len("#/$defs/"):] for ref in refs_in(built["properties"], [])]
        while pending:
            name = pending.pop()
            if name not in names:
                names.add(name)
                pending.extend(ref[len("#/$defs/"):]
                               for ref in refs_in(built["$defs"][name], []))
        return names

    def test_the_sample_payload_passes_its_payload_schema(self):
        for contract in IDS:
            with self.subTest(contract=contract):
                built = self.payload_schema(contract)
                payload = sample(contract)["payload"]
                self.assertEqual(schema_lite.validate(payload, built), [])
                broken = copy.deepcopy(payload)
                broken["unexpected_member"] = 1
                found = schema_lite.validate(broken, built)
                self.assertEqual([item.path for item in found], ["$.unexpected_member"])

    def test_h2_carries_the_agent_definition_it_references(self):
        built = self.payload_schema("H2")
        source = read_json(os.path.join(SCHEMAS, cc.AGENT_SOURCE_FILE))
        expected = dict((k, v) for k, v in source.items() if k not in ("$schema", "$id"))
        self.assertEqual(built["$defs"]["agent"], expected)

    def test_the_json_flag_prints_one_compact_line(self):
        code, pretty, _ = run("payload-schema", "H5")
        code, compact, _ = run("payload-schema", "H5", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(len(compact.strip().splitlines()), 1)
        self.assertGreater(len(pretty.strip().splitlines()), 1)
        self.assertEqual(json.loads(compact), json.loads(pretty))

    def test_the_headless_flag_schema_only_covers_the_payload(self):
        built = self.payload_schema("H5")
        self.assertEqual(sorted(built["properties"]), [
            "deviations", "exit_condition_status", "next_step", "open_risks",
            "validator_results"])

    def test_a_broken_schema_or_contract_name_is_not_printed(self):
        code, out, err = run("payload-schema", "H9")
        self.assertEqual(code, 2)
        with tempfile.TemporaryDirectory() as folder:
            code, out, err = run("payload-schema", "H5", "--schemas-dir", folder)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("payload-schema", err)


class RunDirAndOutputTests(TempCase):  # TK-08
    def test_run_dir_name_reads_windows_and_posix_forms(self):
        for form in ("C:\\runs\\run-7", "C:\\runs\\run-7\\", "C:/runs/run-7",
                     "C:/runs/run-7/", "c:\\runs/run-7", "\\\\server\\share\\runs\\run-7",
                     "/var/runs/run-7/"):
            with self.subTest(form=form):
                self.assertEqual(cc.run_dir_name(form), "run-7")

    def test_run_dir_forms_match(self):
        folder = os.path.join(self.tmp, RUN_ID)
        os.mkdir(folder)
        path = self.put(sample("H5"), name="H5.json", folder=folder)
        forms = [folder, folder + os.sep, folder.replace("\\", "/"),
                 folder.replace("\\", "/") + "/", os.path.join(folder, ".")]
        if os.name == "nt":
            forms.append(folder[:1].swapcase() + folder[1:])
            forms.append(folder + "\\")
        for form in forms:
            with self.subTest(form=form):
                code, result = verdict("validate", path, "--run-dir", form,
                                       "--manifest", MANIFEST)
                self.assertEqual((code, rules(result)["X4"]), (0, "pass"), result)

    def test_a_wrong_run_dir_form_still_fails(self):
        folder = os.path.join(self.tmp, RUN_ID)
        os.mkdir(folder)
        path = self.put(sample("H5"), name="H5.json", folder=folder)
        for form in (os.path.join(self.tmp, "run-0002"), self.tmp, folder.upper() + "-x"):
            with self.subTest(form=form):
                code, result = verdict("validate", path, "--run-dir", form,
                                       "--manifest", MANIFEST)
                self.assertEqual((code, rules(result)["X4"]), (1, "fail"))

    def test_json_output_is_ascii_and_stable(self):
        path = os.path.join(FIXTURES, "H5.valid.json")
        first = cli("validate", path, "--manifest", MANIFEST, "--json")
        second = cli("validate", path, "--manifest", MANIFEST, "--json")
        self.assertEqual(first[0], 0)
        self.assertEqual(first, second)
        first[1].decode("ascii")
        self.assertEqual(json.loads(first[1].decode("ascii"))["stage"], "ok")
        for command in (("lint-schemas", "--json"), ("payload-schema", "H3", "--json")):
            once, twice = cli(*command), cli(*command)
            self.assertEqual(once[0], 0)
            self.assertEqual(once, twice)
            once[1].decode("ascii")

    def test_output_stays_ascii_for_non_ascii_content_and_paths(self):
        doc = sample("H5")
        doc["status"] = "caf" + chr(233) + chr(0x1F600)
        doc["na" + chr(239) + "ve"] = {"k" + chr(0x4E2D): 1}
        doc["payload"]["next_step"] = chr(0x1F600) * 3
        name = "h5-" + chr(233) + ".json"
        path = self.put(doc, name=name)
        for flag in ("--json", None):
            command = ["validate", path] + ([flag] if flag else [])
            for options in ({}, {"env": {"PYTHONIOENCODING": "cp1252"}}):
                with self.subTest(flag=flag, options=options):
                    code, out, err = cli(*command, **options)
                    self.assertEqual(code, 1)
                    out.decode("ascii")
                    err.decode("ascii")
                    self.assertNotIn(b"Traceback", err)
        code, out, err = cli("validate", path, "--json")
        result = json.loads(out.decode("ascii"))
        paths = [error["path"] for error in result["errors"]]
        self.assertIn("$['na\\xefve']", paths)
        self.assertIn("$.status", paths)

    def test_help_is_ascii_for_every_command(self):
        for command in ([], ["validate"], ["lint-schemas"], ["payload-schema"]):
            with self.subTest(command=command):
                code, out, err = cli(*(command + ["--help"]))
                self.assertEqual(code, 0)
                out.decode("ascii")
                if command:
                    self.assertIn(b"--json", out)

    def test_usage_errors_exit_2(self):
        self.assertEqual(run("validate", os.path.join(self.tmp, "none.json"))[0], 2)
        self.assertEqual(run()[0], 2)
        self.assertEqual(run("bogus")[0], 2)
        self.assertEqual(run("validate", self.put(sample("H1")), "--contract", "H9")[0], 2)
        self.assertEqual(run("payload-schema")[0], 2)
        code, out, err = run("validate", os.path.join(self.tmp, "none.json"))
        self.assertIn("no such file", err)

    def test_unreadable_oversize_and_deep_files_are_invalid_not_a_crash(self):
        cases = {
            "broken.json": b"{not json", "empty.json": b"", "nan.json": b"[NaN]",
            "duplicate.json": b'{"contract": "H1", "contract": "H1"}',
            "deep.json": b"[" * 100000 + b"]" * 100000,
            "big.json": b" " * (schema_lite.MAX_BYTES + 1),
            "binary.json": b"\xff\xfe\x00\x01",
        }
        for name, data in cases.items():
            with self.subTest(name=name):
                path = os.path.join(self.tmp, name)
                with open(path, "wb") as handle:
                    handle.write(data)
                code, result = verdict("validate", path, "--contract", "H1")
                self.assertEqual(code, 1)
                self.assertEqual(result["stage"], "load")
                self.assertFalse(result["valid"])
                code, out, _ = run("validate", path, "--contract", "H1")
                self.assertEqual(code, 1)
                self.assertIn("RESULT: INVALID", out)

    def test_exit_status_over_a_real_process(self):
        good = os.path.join(FIXTURES, "H1.valid.json")
        bad = os.path.join(FIXTURES, "invalid", "H1.extra-property.json")
        self.assertEqual(cli("validate", good)[0], 0)
        self.assertEqual(cli("validate", bad)[0], 1)
        self.assertEqual(cli("validate", os.path.join(self.tmp, "none.json"))[0], 2)
        self.assertEqual(cli("lint-schemas")[0], 0)


if __name__ == "__main__":
    unittest.main()
