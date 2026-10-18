"""Regression tests for the script contract of the autoresearch-agent and rag-architect CLI tools.

C3: each tool has a --json flag whose stdout is exactly one JSON value.
C4: --help and the normal output are pure ASCII even under a cp1252 stdout.

The skills root comes from HUB_SKILLS_DIR (default: <repository>/skills). The scripts are never
imported: each runs as a subprocess with sys.executable, PYTHONDONTWRITEBYTECODE=1, a fresh temporary
directory as working directory and as HOME, and every input it needs is created in that directory.
Run: py -B tests/test_skill_cli_research_rag.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKILLS = os.environ.get("HUB_SKILLS_DIR") or os.path.join(REPO, "skills")

LOG_RESULTS = "autoresearch-agent/scripts/log_results.py"
RUN_EXPERIMENT = "autoresearch-agent/scripts/run_experiment.py"
SETUP_EXPERIMENT = "autoresearch-agent/scripts/setup_experiment.py"
CHUNKING_OPTIMIZER = "rag-architect/scripts/chunking_optimizer.py"
RAG_PIPELINE_DESIGNER = "rag-architect/scripts/rag_pipeline_designer.py"
RETRIEVAL_EVALUATOR = "rag-architect/scripts/retrieval_evaluator.py"

# The C3 list: tools that gained a --json flag.
C3_TOOLS = [LOG_RESULTS, RUN_EXPERIMENT, SETUP_EXPERIMENT, CHUNKING_OPTIMIZER,
            RAG_PIPELINE_DESIGNER, RETRIEVAL_EVALUATOR]


def script_path(rel):
    return os.path.join(SKILLS, *rel.split("/"))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


class CliCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hub-cli-research-rag-")
        self.home = os.path.join(self.tmp, "home")
        self.work = os.path.join(self.tmp, "work")
        os.makedirs(self.home)
        os.makedirs(self.work)
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def run_tool(self, rel, args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="cp1252",
                   HOME=self.home, USERPROFILE=self.home)
        proc = subprocess.run([sys.executable, script_path(rel)] + list(args), stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, env=env, cwd=self.work, timeout=120)
        return proc.returncode, proc.stdout, proc.stderr

    def assert_ascii(self, rel, out, err):
        for stream in (out, err):
            bad = [b for b in stream if b > 127]
            self.assertFalse(bad, "%s wrote non-ASCII bytes" % rel)

    def run_json(self, rel, args, code=0):
        got, out, err = self.run_tool(rel, list(args) + ["--json"])
        self.assertEqual(got, code, "%s exit %d, stderr %r" % (rel, got, err[-300:]))
        self.assert_ascii(rel, out, err)
        value = json.loads(out.decode("ascii"))  # the whole of stdout is one JSON value
        return value

    # fixtures, all inside the temporary directory
    def make_experiment(self):
        base = os.path.join(self.work, ".autoresearch", "engineering", "demo")
        write(os.path.join(base, "config.cfg"),
              "target: src/app.py\nevaluate_cmd: python evaluate.py\nmetric: latency\n"
              "metric_direction: lower\nmetric_grep: ^latency:\ntime_budget_minutes: 1\n")
        write(os.path.join(base, "results.tsv"),
              "commit\tmetric\tstatus\tdescription\n"
              "a1b2c3d\t10.000000\tkeep\tbaseline\n"
              "b2c3d4e\t8.500000\tkeep\tadded cache\n"
              "c3d4e5f\t9.000000\tdiscard\tworse\n")

    def make_docs(self):
        docs = os.path.join(self.work, "docs")
        write(os.path.join(docs, "a.md"),
              "# Alpha\n\nAlpha is about retrieval. It covers indexing and search.\n\n"
              "## Details\n\nChunks should keep sentences whole. Overlap helps recall.\n")
        write(os.path.join(docs, "b.txt"),
              "Beta describes caching. Caches reduce latency.\n\nA second paragraph talks about "
              "eviction policies and time to live.\n")
        return docs

    def make_requirements(self):
        path = os.path.join(self.work, "requirements.json")
        write(path, json.dumps({
            "document_types": ["markdown"], "document_count": 1000, "avg_document_size": 3000,
            "queries_per_day": 500, "query_patterns": ["factual"], "latency_requirement": "medium",
            "budget_monthly": 200.0, "accuracy_priority": 0.7, "cost_priority": 0.5,
            "maintenance_complexity": "low"}))
        return path

    def make_eval_inputs(self):
        docs = self.make_docs()
        queries = os.path.join(self.work, "queries.json")
        truth = os.path.join(self.work, "truth.json")
        write(queries, json.dumps({"queries": [{"id": "q1", "query": "caching latency"},
                                               {"id": "q2", "query": "overlap recall chunks"}]}))
        write(truth, json.dumps({"q1": ["b"], "q2": ["a"]}))
        return queries, docs, truth


class HelpAscii(CliCase):
    def test_help_is_ascii_under_cp1252(self):
        for rel in C3_TOOLS:
            with self.subTest(tool=rel):
                code, out, err = self.run_tool(rel, ["--help"])
                self.assertEqual(code, 0, "%s --help exit %d: %r" % (rel, code, err[-300:]))
                self.assert_ascii(rel, out, err)

    def test_every_c3_tool_lists_json(self):
        for rel in C3_TOOLS:
            with self.subTest(tool=rel):
                code, out, err = self.run_tool(rel, ["--help"])
                self.assertEqual(code, 0)
                self.assertIn(b"--json", out)


class AutoresearchJson(CliCase):
    def test_log_results_dashboard(self):
        self.make_experiment()
        value = self.run_json(LOG_RESULTS, ["--dashboard"])
        self.assertEqual(value["experiments"][0]["experiment"], "engineering/demo")
        self.assertEqual(value["experiments"][0]["stats"]["keeps"], 2)

    def test_log_results_single_experiment(self):
        self.make_experiment()
        value = self.run_json(LOG_RESULTS, ["--experiment", "engineering/demo"])
        self.assertEqual(len(value["results"]), 3)

    def test_log_results_without_root_is_an_error(self):
        value = self.run_json(LOG_RESULTS, ["--dashboard"], code=1)
        self.assertIn("error", value)

    def test_log_results_text_is_ascii(self):
        self.make_experiment()
        for args in (["--dashboard"], ["--experiment", "engineering/demo"],
                     ["--dashboard", "--format", "markdown"]):
            with self.subTest(args=args):
                code, out, err = self.run_tool(LOG_RESULTS, args)
                self.assertEqual(code, 0, err[-300:])
                self.assert_ascii(LOG_RESULTS, out, err)

    def test_run_experiment_dry_run(self):
        self.make_experiment()
        value = self.run_json(RUN_EXPERIMENT, ["--experiment", "engineering/demo", "--dry-run",
                                               "--path", self.work])
        self.assertEqual(value["status"], "dry_run")

    def test_run_experiment_unknown_experiment_is_an_error(self):
        self.make_experiment()
        value = self.run_json(RUN_EXPERIMENT, ["--experiment", "engineering/nope", "--dry-run",
                                               "--path", self.work], code=1)
        self.assertIn("error", value)

    def test_run_experiment_text_is_ascii(self):
        self.make_experiment()
        code, out, err = self.run_tool(RUN_EXPERIMENT, ["--experiment", "engineering/demo", "--dry-run",
                                                        "--path", self.work])
        self.assertEqual(code, 0, err[-300:])
        self.assert_ascii(RUN_EXPERIMENT, out, err)

    def test_setup_experiment_list(self):
        self.make_experiment()
        value = self.run_json(SETUP_EXPERIMENT, ["--list", "--skip-branch", "--path", self.work])
        self.assertTrue(value["ok"])

    def test_setup_experiment_missing_arguments_is_an_error(self):
        value = self.run_json(SETUP_EXPERIMENT, ["--skip-branch", "--path", self.work], code=2)
        self.assertIn("error", value)


class RagJson(CliCase):
    def test_chunking_optimizer(self):
        docs = self.make_docs()
        value = self.run_json(CHUNKING_OPTIMIZER, [docs])
        self.assertIn("recommendation", value)

    def test_chunking_optimizer_missing_directory_is_an_error(self):
        value = self.run_json(CHUNKING_OPTIMIZER, [os.path.join(self.work, "absent")], code=1)
        self.assertIn("error", value)

    def test_rag_pipeline_designer(self):
        value = self.run_json(RAG_PIPELINE_DESIGNER, [self.make_requirements()])
        self.assertIn("total_cost", value)

    def test_rag_pipeline_designer_missing_file_is_an_error(self):
        value = self.run_json(RAG_PIPELINE_DESIGNER, [os.path.join(self.work, "absent.json")], code=1)
        self.assertIn("error", value)

    def test_rag_pipeline_designer_text_is_ascii(self):
        code, out, err = self.run_tool(RAG_PIPELINE_DESIGNER, [self.make_requirements(), "--verbose"])
        self.assertEqual(code, 0, err[-300:])
        self.assert_ascii(RAG_PIPELINE_DESIGNER, out, err)

    def test_retrieval_evaluator(self):
        queries, docs, truth = self.make_eval_inputs()
        value = self.run_json(RETRIEVAL_EVALUATOR, [queries, docs, truth])
        self.assertIn("aggregate_metrics", value)

    def test_retrieval_evaluator_missing_file_is_an_error(self):
        queries, docs, truth = self.make_eval_inputs()
        value = self.run_json(RETRIEVAL_EVALUATOR, [os.path.join(self.work, "absent.json"), docs, truth],
                              code=1)
        self.assertIn("error", value)

    def test_retrieval_evaluator_text_is_ascii(self):
        queries, docs, truth = self.make_eval_inputs()
        code, out, err = self.run_tool(RETRIEVAL_EVALUATOR, [queries, docs, truth, "--verbose"])
        self.assertEqual(code, 0, err[-300:])
        self.assert_ascii(RETRIEVAL_EVALUATOR, out, err)


if __name__ == "__main__":
    unittest.main()
