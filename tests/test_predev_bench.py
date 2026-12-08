"""Tests for scripts/predev_bench.py: metrics, n/a handling, execution linkage, determinism."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT_CONTRACT_EXEMPT = {
    "C2": "unittest module, not a CLI tool",
    "C3": "unittest module, not a CLI tool",
}

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BENCH = os.path.join(ROOT, "scripts", "predev_bench.py")
REAL_ENGAGEMENT = os.path.join(ROOT, "planning", "upstream-ai-standard")

EXPECTED_METRIC_KEYS = [
    "aidor_first_pass_rate",
    "blocking_open_questions",
    "class_escalation_rate",
    "gate_review_rounds",
    "owner_questions",
    "post_handoff_design_defects",
    "scope_deviations",
    "spike_count",
    "spike_disposal_rate",
]


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-B", BENCH] + list(args),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=ROOT,
    )


def run_json(engagement_dir, *extra):
    proc = run_cli(engagement_dir, "--json", *extra)
    data = json.loads(proc.stdout.decode("ascii")) if proc.stdout else None
    return proc.returncode, data, proc.stderr.decode("ascii", "replace")


class PredevBenchTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.eng = os.path.join(self.root, "sample-eng")
        os.makedirs(self.eng)

    def tearDown(self):
        self._tmp.cleanup()

    def test_help_flag_exits_zero(self):
        proc = run_cli("--help")
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout.decode("ascii")
        self.assertIn("--design-report", out)
        self.assertIn("--execution-report", out)
        self.assertIn("--json", out)

    def test_missing_engagement_dir_exits_2(self):
        missing = os.path.join(self.root, "does-not-exist")
        proc = run_cli(missing, "--json")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("does-not-exist", proc.stderr.decode("ascii", "replace"))

    def test_invalid_execution_report_exits_2(self):
        missing_exec = os.path.join(self.root, "missing-exec.json")
        proc = run_cli(self.eng, "--execution-report", missing_exec, "--json")
        self.assertEqual(proc.returncode, 2)

        bad_exec = os.path.join(self.root, "bad-exec.json")
        write(bad_exec, "{broken json")
        proc_bad = run_cli(self.eng, "--execution-report", bad_exec, "--json")
        self.assertEqual(proc_bad.returncode, 2)

        wrong_shape = os.path.join(self.root, "wrong-shape.json")
        write(wrong_shape, json.dumps({"tool": "other"}))
        proc_shape = run_cli(self.eng, "--execution-report", wrong_shape, "--json")
        self.assertEqual(proc_shape.returncode, 2)

    def test_empty_engagement_reports_all_na_with_reasons(self):
        code, data, _ = run_json(self.eng)
        self.assertEqual(code, 0)
        self.assertEqual(data["tool"], "predev_bench")
        self.assertEqual(data["engagement_id"], "sample-eng")
        m = data["metrics"]
        self.assertEqual(sorted(m.keys()), EXPECTED_METRIC_KEYS)
        self.assertTrue(all(v == "n/a" for v in m.values()))
        for key in EXPECTED_METRIC_KEYS:
            meta = data["metric_sources"][key]
            self.assertEqual(meta["status"], "n/a")
            self.assertTrue(meta["detail"])

    def test_partial_engagement_only_scores_observed_metrics(self):
        write(
            os.path.join(self.eng, "design", "dp-partial.json"),
            json.dumps({
                "package_id": "DP-PART-01",
                "hot_spots": [
                    {
                        "id": "HS-001",
                        "question": "Which rounding mode applies?",
                        "owner": "Treasury",
                        "severity": "BLOCKING",
                        "status": "POR_DEFINIR",
                    },
                    {
                        "id": "HS-002",
                        "question": "Which tax code?",
                        "owner": "Finance",
                        "severity": "BLOCKING",
                        "status": "DEFERRED",
                    },
                    {
                        "id": "HS-003",
                        "question": "Optional export column order?",
                        "owner": "Ops",
                        "severity": "NON_BLOCKING",
                        "status": "POR_DEFINIR",
                    },
                    {
                        "id": "HS-004",
                        "question": "Confirmed currency?",
                        "owner": "Treasury",
                        "severity": "BLOCKING",
                        "status": "RESOLVED",
                    },
                ],
                "spikes": [
                    {
                        "exp_id": "EXP-001",
                        "obs_id": "OBS-001",
                        "mode": "read_only_probe",
                        "question": "Check index selectivity",
                        "budget": "5 queries",
                        "finding": "Index exists",
                        "code_discarded": True,
                    }
                ],
            }),
        )
        code, data, _ = run_json(self.eng)
        self.assertEqual(code, 0)
        m = data["metrics"]
        self.assertEqual(m["owner_questions"], 4)
        self.assertEqual(m["blocking_open_questions"], 2)
        self.assertEqual(m["spike_count"], 1)
        self.assertEqual(m["spike_disposal_rate"], "n/a")
        self.assertEqual(m["gate_review_rounds"], "n/a")
        self.assertEqual(m["class_escalation_rate"], "n/a")
        self.assertEqual(m["aidor_first_pass_rate"], "n/a")
        self.assertEqual(m["post_handoff_design_defects"], "n/a")
        self.assertEqual(m["scope_deviations"], "n/a")

    def test_full_synthetic_engagement_and_execution_correlation(self):
        write(
            os.path.join(self.eng, "manifest-w1.md"),
            "# Manifest\n\n"
            "| Field | Value |\n|---|---|\n"
            "| Gate G1 | APPROVED 2026-12-07 |\n"
            "| State | CLOSED_APPROVED (Final Gate approved 2026-12-07) |\n\n"
            "## Work Items\n"
            "| id | Owner | Work class | Scope |\n|---|---|---|---|\n"
            "| `HUB-TLG-1` | `cs-tooling-engineer` | `S` | `scripts/a.py` |\n"
            "| `HUB-TLG-2` | `cs-tooling-engineer` | `M` | `scripts/b.py` |\n\n"
            "## Questions for Gate G1\n"
            "1. **`Q-W1-1`:** First owner question?\n"
            "2. **`Q-W1-2`:** Second owner question?\n",
        )
        write(
            os.path.join(self.eng, "elicitation", "ledger.jsonl"),
            json.dumps({"seq": 1, "question": "What SLA applies?"}) + "\n"
            + json.dumps({"seq": 2, "question": "Which tenant policy applies?"}) + "\n",
        )
        write(
            os.path.join(self.eng, "specs", "HUB-TLG-1.md"),
            "# HUB-TLG-1\n\n| Field | Value |\n|---|---|\n"
            "| Work class | M |\n\n"
            "## 6. Revisions\n"
            "| Rev | Date | Change |\n|---|---|---|\n"
            "| r2 | 2026-12-07 | Escalated work class S -> M after recon |\n",
        )
        write(
            os.path.join(self.eng, "specs", "HUB-TLG-2.md"),
            "# HUB-TLG-2\n\n| Field | Value |\n|---|---|\n"
            "| Work class | M |\n",
        )
        write(
            os.path.join(self.eng, "design", "dp-main.json"),
            json.dumps({
                "package_id": "DP-MAIN-01",
                "hot_spots": [
                    {
                        "id": "HS-001",
                        "question": "Pending tax rounding rule?",
                        "owner": "CFO",
                        "severity": "BLOCKING",
                        "status": "POR_DEFINIR",
                    }
                ],
                "spikes": [
                    {
                        "exp_id": "EXP-001",
                        "obs_id": "OBS-001",
                        "mode": "throwaway_code_spike",
                        "question": "Test decimal precision",
                        "budget": "10 turns",
                        "finding": "Safe",
                        "code_discarded": True,
                        "gate_ref": "GATE-SPK-1",
                    },
                    {
                        "exp_id": "EXP-002",
                        "obs_id": "OBS-002",
                        "mode": "throwaway_code_spike",
                        "question": "Test lock contention",
                        "budget": "10 turns",
                        "finding": "Needs queue",
                        "code_discarded": False,
                        "gate_ref": "GATE-SPK-2",
                    },
                ],
            }),
        )
        write(
            os.path.join(self.eng, "audits", "HUB-SEC-1-verdict.md"),
            "# Verdict\nVERDICT: FAIL\n",
        )
        write(
            os.path.join(self.eng, "audits", "HUB-SEC-1-c2-verdict.md"),
            "# Verdict\nVERDICT: PASS\n",
        )
        write(
            os.path.join(self.eng, "audits", "HUB-TLG-1-report.md"),
            "# Report\n\n```json\n"
            + json.dumps({
                "envelope_version": "1.0",
                "work_item": "HUB-TLG-1",
                "deviations": ["touched extra helper"],
            })
            + "\n```\n",
        )
        write(
            os.path.join(self.eng, "handoff-w1.md"),
            "# Handoff\n\n"
            "- Post-handoff design defects: 2\n"
            "- Scope deviations: 1\n",
        )
        aidor_r1 = os.path.join(self.root, "aidor-r1.json")
        aidor_r2 = os.path.join(self.root, "aidor-r2.json")
        write(aidor_r1, json.dumps({"passed": False, "package_id": "DP-MAIN-01", "errors": [{"code": "X"}]}))
        write(aidor_r2, json.dumps({"passed": True, "package_id": "DP-MAIN-01", "errors": []}))

        exec_report = os.path.join(self.root, "friction.json")
        write(
            exec_report,
            json.dumps({
                "tool": "friction_bench",
                "planning": self.root,
                "engagements": [
                    {
                        "name": "sample-eng",
                        "metrics": {
                            "dispatches": 4,
                            "remediation_cycles": 1,
                            "child_turns": 22,
                            "cost_usd": 1.25,
                            "duration_s": 40.0,
                            "verdicts": {"PASS": 1, "PASS_WITH_RISKS": 0, "FAIL": 1},
                            "verdicts_unclassified": 0,
                            "items_without_verdict": 0,
                            "decisions": 2,
                            "escalations": 0,
                            "work_classes": {"S": 0, "M": 2, "L": 0, "IRREVERSIBLE": 0, "undeclared": 0},
                        },
                    }
                ],
                "skipped": [],
            }),
        )

        code, data, _ = run_json(
            self.eng,
            "--design-report", aidor_r1,
            "--design-report", aidor_r2,
            "--execution-report", exec_report,
        )
        self.assertEqual(code, 0)
        m = data["metrics"]
        self.assertEqual(m["owner_questions"], 5)
        self.assertEqual(m["gate_review_rounds"], 4)
        self.assertEqual(m["blocking_open_questions"], 1)
        self.assertEqual(m["class_escalation_rate"], 0.5)
        self.assertEqual(m["aidor_first_pass_rate"], 0.5)
        self.assertEqual(m["spike_count"], 2)
        self.assertEqual(m["spike_disposal_rate"], 0.5)
        self.assertEqual(m["post_handoff_design_defects"], 2)
        self.assertEqual(m["scope_deviations"], 1)

        comp = data["execution_comparison"]["sample-eng"]
        self.assertTrue(comp["matched"])
        self.assertEqual(comp["predev"], m)
        self.assertEqual(comp["execution"]["dispatches"], 4)
        self.assertEqual(comp["execution"]["remediation_cycles"], 1)

        text_lower = json.dumps(data).lower()
        for banned in ("score", "total", "composite", "index"):
            self.assertNotIn(banned, text_lower)

    def test_unmatched_execution_report_and_bad_design_report(self):
        write(os.path.join(self.eng, "manifest.md"), "## Questions\n1. Scope choice?\n")
        other_exec = os.path.join(self.root, "other-exec.json")
        write(
            other_exec,
            json.dumps({
                "tool": "friction_bench",
                "planning": self.root,
                "engagements": [{"name": "other-eng", "metrics": {"dispatches": 1}}],
                "skipped": [],
            }),
        )
        code, data, _ = run_json(self.eng, "--execution-report", other_exec)
        self.assertEqual(code, 0)
        comp = data["execution_comparison"]["sample-eng"]
        self.assertFalse(comp["matched"])
        self.assertEqual(comp["execution"], "n/a")
        self.assertEqual(comp["available_engagements"], ["other-eng"])

        missing_dr = os.path.join(self.root, "missing-aidor.json")
        proc = run_cli(self.eng, "--design-report", missing_dr, "--json")
        self.assertEqual(proc.returncode, 2)

    def test_no_composite_words_in_json_output(self):
        write(os.path.join(self.eng, "manifest.md"), "## Questions\n1. Scope choice?\n")
        code, data, _ = run_json(self.eng)
        self.assertEqual(code, 0)
        blob = json.dumps(data).lower()
        for word in ("score", "total", "index", "composite"):
            self.assertNotIn(word, blob)

    def test_malformed_json_inside_engagement_is_skipped_not_fatal(self):
        bad_dp = os.path.join(self.eng, "design", "broken.json")
        write(bad_dp, "{not valid json")
        code, data, _ = run_json(self.eng)
        self.assertEqual(code, 0)
        self.assertEqual(len(data["skipped"]), 1)
        self.assertEqual(data["skipped"][0]["path"], bad_dp)

    def test_table_output_without_json_is_ascii(self):
        proc = run_cli(self.eng)
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout.decode("ascii")
        self.assertIn("engagement |", out)
        self.assertIn("sample-eng |", out)

    def test_real_engagement_upstream_ai_standard_and_determinism(self):
        proc1 = run_cli(REAL_ENGAGEMENT, "--json")
        proc2 = run_cli(REAL_ENGAGEMENT, "--json")
        self.assertEqual(proc1.returncode, 0)
        self.assertEqual(proc1.stdout, proc2.stdout)
        data = json.loads(proc1.stdout.decode("ascii"))
        self.assertEqual(data["engagement_id"], "upstream-ai-standard")
        m = data["metrics"]
        self.assertEqual(sorted(m.keys()), EXPECTED_METRIC_KEYS)
        self.assertGreater(m["owner_questions"], 0)
        self.assertGreater(m["gate_review_rounds"], 0)
        self.assertEqual(m["blocking_open_questions"], "n/a")
        self.assertEqual(m["aidor_first_pass_rate"], "n/a")
        self.assertEqual(m["spike_count"], "n/a")
        self.assertEqual(m["spike_disposal_rate"], "n/a")
        self.assertEqual(m["class_escalation_rate"], 0.0)
        self.assertEqual(m["post_handoff_design_defects"], 0)
        self.assertEqual(m["scope_deviations"], 0)

    def test_deduplicates_owner_question_telemetry_by_hot_spot_id(self):
        write(
            os.path.join(self.eng, "design", "pkg.json"),
            json.dumps({
                "package_id": "DP-CONI-001",
                "hot_spots": [
                    {
                        "id": "HS-001",
                        "question": "First hot spot question?",
                        "owner": "Treasury Lead",
                        "severity": "NON_BLOCKING",
                        "status": "RESOLVED",
                        "resolution": "Resolved.",
                    },
                    {
                        "id": "HS-002",
                        "question": "Second hot spot question?",
                        "owner": "Treasury Lead",
                        "severity": "NON_BLOCKING",
                        "status": "RESOLVED",
                        "resolution": "Resolved.",
                    },
                ],
            }),
        )
        events = [
            {"event_type": "owner_question", "package_id": "DP-CONI-001", "hot_spot_id": "hs-001", "question": "Duplicate HS-001"},
            {"event_type": "owner_question", "package_id": "DP-CONI-001", "hs_id": "HS-002", "question": "Duplicate HS-002 via hs_id"},
            {"event_type": "owner_question", "hot_spot_id": "HS-001", "question": "Duplicate HS-001 without package_id"},
            {"event_type": "owner_question", "package_id": "DP-CONI-001", "hot_spot_id": "HS-003", "question": "Unique telemetry question"},
            {"event_type": "owner_question", "package_id": "DP-CONI-001", "hot_spot_id": "hs-003", "question": "Repeated HS-003 telemetry"},
            {"event_type": "owner_question", "package_id": "DP-OTHER-001", "hot_spot_id": "HS-001", "question": "Distinct package HS-001"},
            {"question": "Plain elicitation question without hot_spot_id"},
        ]
        write(
            os.path.join(self.eng, "design", "telemetry", "predev-events.jsonl"),
            "\n".join(json.dumps(ev) for ev in events) + "\n",
        )
        code, data, err = run_json(self.eng)
        self.assertEqual(code, 0, err)
        self.assertEqual(data["metrics"]["owner_questions"], 5)
        self.assertIn(
            "hot_spots=2 elicitation=3",
            data["metric_sources"]["owner_questions"]["detail"],
        )

    def test_deduplicates_mixed_scoped_and_unscoped_telemetry_both_orders(self):
        # Order A: scoped telemetry arrives first, then unscoped with same hot_spot_id.
        scoped_first_eng = os.path.join(self.root, "scoped-first")
        os.makedirs(scoped_first_eng)
        events_scoped_first = [
            {"event_type": "owner_question", "package_id": "DP-CONI-001", "hot_spot_id": "HS-010", "question": "Scoped DP-CONI HS-010"},
            {"event_type": "owner_question", "package_id": "DP-OTHER-001", "hot_spot_id": "HS-010", "question": "Scoped DP-OTHER HS-010"},
            {"event_type": "owner_question", "hot_spot_id": "hs-010", "question": "Unscoped HS-010 after scoped"},
        ]
        write(
            os.path.join(scoped_first_eng, "design", "telemetry", "events.jsonl"),
            "\n".join(json.dumps(ev) for ev in events_scoped_first) + "\n",
        )
        code_a, data_a, err_a = run_json(scoped_first_eng)
        self.assertEqual(code_a, 0, err_a)
        self.assertEqual(data_a["metrics"]["owner_questions"], 2)
        self.assertIn("elicitation=2", data_a["metric_sources"]["owner_questions"]["detail"])

        # Order B: unscoped telemetry arrives first, suppressing later scoped duplicates.
        unscoped_first_eng = os.path.join(self.root, "unscoped-first")
        os.makedirs(unscoped_first_eng)
        events_unscoped_first = [
            {"event_type": "owner_question", "hot_spot_id": "hs-010", "question": "Unscoped HS-010 first"},
            {"event_type": "owner_question", "hot_spot_id": "HS-010", "question": "Unscoped HS-010 repeat"},
            {"event_type": "owner_question", "package_id": "DP-CONI-001", "hot_spot_id": "HS-010", "question": "Scoped DP-CONI after unscoped"},
            {"event_type": "owner_question", "package_id": "DP-OTHER-001", "hot_spot_id": "HS-010", "question": "Scoped DP-OTHER after unscoped"},
        ]
        write(
            os.path.join(unscoped_first_eng, "design", "telemetry", "events.jsonl"),
            "\n".join(json.dumps(ev) for ev in events_unscoped_first) + "\n",
        )
        code_b, data_b, err_b = run_json(unscoped_first_eng)
        self.assertEqual(code_b, 0, err_b)
        self.assertEqual(data_b["metrics"]["owner_questions"], 1)
        self.assertIn("elicitation=1", data_b["metric_sources"]["owner_questions"]["detail"])

    def test_ignores_non_dict_and_deduplicates_hot_spots_across_packages(self):
        write(
            os.path.join(self.eng, "design", "dp-a.json"),
            json.dumps({
                "package_id": "DP-DUP-01",
                "hot_spots": [
                    {"id": "HS-001", "question": "Q1", "owner": "A", "severity": "NON_BLOCKING", "status": "RESOLVED"},
                    {"id": "hs-001", "question": "Q1 dup", "owner": "A", "severity": "NON_BLOCKING", "status": "RESOLVED"},
                    "not-a-dict",
                    42,
                    None,
                    {"id": "HS-002", "question": "Q2", "owner": "A", "severity": "NON_BLOCKING", "status": "RESOLVED"},
                ],
            }),
        )
        write(
            os.path.join(self.eng, "design", "dp-b.json"),
            json.dumps({
                "package_id": "dp-dup-01",
                "hot_spots": [
                    {"id": "HS-001", "question": "Q1 across file", "owner": "A", "severity": "NON_BLOCKING", "status": "RESOLVED"},
                    {"id": "HS-003", "question": "Q3", "owner": "A", "severity": "NON_BLOCKING", "status": "RESOLVED"},
                ],
            }),
        )
        write(
            os.path.join(self.eng, "design", "dp-c.json"),
            json.dumps({
                "package_id": "DP-OTHER-02",
                "hot_spots": [
                    {"id": "HS-001", "question": "Other package Q1", "owner": "B", "severity": "NON_BLOCKING", "status": "RESOLVED"},
                ],
            }),
        )
        code, data, err = run_json(self.eng)
        self.assertEqual(code, 0, err)
        self.assertEqual(data["metrics"]["owner_questions"], 4)
        self.assertIn("hot_spots=4", data["metric_sources"]["owner_questions"]["detail"])


if __name__ == "__main__":
    unittest.main()
