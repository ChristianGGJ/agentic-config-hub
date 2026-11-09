"""Tests for scripts/friction_bench.py: each metric against known values, n/a, skips, no composite."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BENCH = os.path.join(ROOT, "scripts", "friction_bench.py")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def result(turns, cost, ms):
    return json.dumps({"type": "result", "num_turns": turns, "total_cost_usd": cost, "duration_ms": ms})


def bench(planning, *extra):
    p = subprocess.run([sys.executable, "-B", BENCH, "--planning", planning, "--json"] + list(extra),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT)
    return p.returncode, json.loads(p.stdout.decode("ascii")) if p.stdout else None


class FrictionBenchTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.eng = os.path.join(self.root, "eng")
        os.makedirs(self.eng)

    def tearDown(self):
        self._tmp.cleanup()

    def metrics(self, name="eng"):
        code, data = bench(self.root)
        self.assertEqual(code, 0)
        return [e for e in data["engagements"] if e["name"] == name][0]["metrics"]

    def audit(self, name, text):
        write(os.path.join(self.eng, "audits", name), text)

    def test_dispatches_and_remediation_cycles(self):
        for n in ("A-brief.md", "A-brief-c2.md", "B-brief-c10.md", "A-verdict.md"):
            self.audit(n, "x\n")
        m = self.metrics()
        self.assertEqual(m["dispatches"], 3)
        self.assertEqual(m["remediation_cycles"], 2)

    def test_turns_cost_duration_use_last_result_line(self):
        self.audit("A-run.jsonl", result(99, 9.0, 9000) + "\n" + result(10, 1.0, 1000) + "\n")
        self.audit("B-run.jsonl", result(5, 0.5, 2000) + "\n")
        m = self.metrics()
        self.assertEqual(m["child_turns"], 15)
        self.assertEqual(m["cost_usd"], 1.5)
        self.assertEqual(m["duration_s"], 3.0)

    def test_verdicts_classified_by_first_token(self):
        self.audit("X-SEC-1-verdict.md", "not VERDICT: FAIL\nVERDICT: PASS_WITH_RISKS\nVERDICT: PASS\n")
        self.audit("X-SEC-2-verdict.md", "VERDICT: FAIL (2 findings)\n")
        self.audit("X-SEC-3-verdict.md", "VERDICT: PASS\n")
        self.assertEqual(self.metrics()["verdicts"], {"PASS": 1, "PASS_WITH_RISKS": 1, "FAIL": 1})

    def test_verdicts_count_auditor_items_once_per_cycle(self):
        self.audit("X-SEC-1-report.md", "VERDICT: PASS\n")
        self.audit("X-SEC-1-verdict.md", "VERDICT: PASS\n")
        self.audit("X-SEC-1-c2-report.md", "VERDICT: FAIL\n")
        self.audit("X-SEC-1-evidence.md", "VERDICT: PASS\n")
        self.audit("X-SEC-1-attach.md", "VERDICT: FAIL\n")
        self.audit("X-TLG-1-brief.md", "VERDICT: PASS\n")
        self.audit("X-TLG-1-prompt-audit.md", "VERDICT: PASS\n")
        self.assertEqual(self.metrics()["verdicts"], {"PASS": 1, "PASS_WITH_RISKS": 0, "FAIL": 1})

    def test_verdict_forms_plain_bold_backtick_quoted(self):
        self.audit("X-SEC-1-verdict.md", "VERDICT: PASS\n")
        self.audit("X-SEC-2-verdict.md", "## h\n**VERDICT: FAIL.**\n")
        self.audit("X-SEC-3-verdict.md", "`VERDICT: PASS_WITH_RISKS`\n")
        self.audit("X-SEC-4-verdict.md", "  > VERDICT: **PASS**\n")
        self.assertEqual(self.metrics()["verdicts"], {"PASS": 2, "PASS_WITH_RISKS": 1, "FAIL": 1})

    def test_verdict_falls_back_to_report_when_file_has_no_line(self):
        self.audit("X-SEC-1-verdict.md", "no line here\n")
        self.audit("X-SEC-1-report.md", "VERDICT: FAIL\n")
        self.audit("X-SEC-2-report.md", "**VERDICT: PASS**\n")
        self.assertEqual(self.metrics()["verdicts"], {"PASS": 1, "PASS_WITH_RISKS": 0, "FAIL": 1})

    def test_unclassified_and_items_without_verdict(self):
        self.audit("X-SEC-1-report.md", "VERDICT: INCONCLUSIVE\n")
        self.audit("X-SEC-2-report.md", "nothing\n")
        self.audit("X-SEC-3-report.md", "VERDICT: PASS\n")
        m = self.metrics()
        self.assertEqual(m["verdicts_unclassified"], 1)
        self.assertEqual(m["items_without_verdict"], 1)
        self.assertEqual(m["verdicts"]["PASS"], 1)

    def test_partial_input_is_listed_as_skipped(self):
        self.audit("A-run.jsonl", '{"type": "system"}\n')
        self.audit("B-run.jsonl", json.dumps({"type": "result", "num_turns": 3}) + "\n")
        with open(os.path.join(self.eng, "audits", "X-SEC-1-report.md"), "wb") as fh:
            fh.write(b"VERDICT: PASS \xff\xfe\n")
        code, data = bench(self.root)
        self.assertEqual(code, 0)
        reasons = dict((os.path.basename(s["path"]), s["reason"]) for s in data["skipped"])
        self.assertEqual(reasons["A-run.jsonl"], "no result line")
        self.assertIn("missing", reasons["B-run.jsonl"])
        self.assertIn("undecodable", reasons["X-SEC-1-report.md"])

    def test_missing_engagement_exits_2_naming_it(self):
        p = subprocess.run([sys.executable, "-B", BENCH, "--planning", self.root, "--engagement", "ghost"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT)
        self.assertEqual(p.returncode, 2)
        self.assertIn(b"ghost", p.stderr)

    def test_decisions_distinct_and_escalations_counted(self):
        write(os.path.join(self.eng, "manifest.md"), "D-1 D-2 D-1 and D-A-3. ESCALATED here\n")
        write(os.path.join(self.eng, "manifest-extra.md"), "ESCALATED\n")
        write(os.path.join(self.eng, "handoff.md"), "D-9 ESCALATED\n")
        m = self.metrics()
        self.assertEqual(m["decisions"], 3)
        self.assertEqual(m["escalations"], 3)

    def test_empty_engagement_is_all_na(self):
        m = self.metrics()
        self.assertEqual(sorted(m), sorted(["dispatches", "remediation_cycles", "child_turns", "cost_usd",
                                            "duration_s", "verdicts", "verdicts_unclassified",
                                            "items_without_verdict", "decisions", "escalations",
                                            "work_classes"]))
        self.assertTrue(all(v == "n/a" for v in m.values()))

    def test_work_classes_count_each_declared_class(self):
        def spec(name, cell):
            row = "| Work class | %s |\n" % cell if cell else ""
            write(os.path.join(self.eng, "specs", name), "# x\n\n| Field | Value |\n|---|---|\n" + row)
        spec("a.md", "S (reversible)")
        spec("b.md", "S")
        spec("c.md", "M (one item)")
        spec("d.md", "L (several)")
        spec("e.md", "`IRREVERSIBLE` (1)")
        spec("f.md", "")
        spec("g.md", "XL")
        wc = self.metrics()["work_classes"]
        self.assertEqual(wc, {"S": 2, "M": 1, "L": 1, "IRREVERSIBLE": 1, "undeclared": 2})
        spec("h.md", "M")
        self.assertEqual(self.metrics()["work_classes"]["M"], 2)

    def test_work_classes_is_na_without_a_specs_folder(self):
        self.audit("A-brief.md", "x\n")
        self.assertEqual(self.metrics()["work_classes"], "n/a")

    def test_malformed_input_is_skipped_and_reported(self):
        bad = os.path.join(self.eng, "audits", "A-run.jsonl")
        self.audit("A-run.jsonl", "{not json\n" + result(4, 0.1, 500) + "\n")
        code, data = bench(self.root)
        self.assertEqual(code, 0)
        self.assertEqual(data["engagements"][0]["metrics"]["child_turns"], 4)
        self.assertEqual(len(data["skipped"]), 1)
        self.assertEqual(data["skipped"][0]["path"], bad)
        self.assertIn("broken JSON", data["skipped"][0]["reason"])

    def test_no_composite_field(self):
        self.audit("A-brief.md", "x\n")
        self.audit("A-run.jsonl", result(1, 0.1, 100) + "\n")
        text = json.dumps(bench(self.root)[1]).lower()
        for word in ("score", "total", "index", "composite"):
            self.assertNotIn(word, text)

    def test_engagement_filter_and_table_output(self):
        os.makedirs(os.path.join(self.root, "other"))
        code, data = bench(self.root, "--engagement", "eng")
        self.assertEqual([e["name"] for e in data["engagements"]], ["eng"])
        p = subprocess.run([sys.executable, "-B", BENCH, "--planning", self.root],
                           stdout=subprocess.PIPE, cwd=ROOT)
        self.assertEqual(p.returncode, 0)
        self.assertIn(b"engagement |", p.stdout)

    def test_missing_planning_folder_exits_2(self):
        p = subprocess.run([sys.executable, "-B", BENCH, "--planning", os.path.join(self.root, "nope")],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
