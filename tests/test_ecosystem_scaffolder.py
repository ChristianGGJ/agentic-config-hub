"""Tests for ecosystem_scaffolder.py: the four standard files, rendered from the skill assets."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "agentic-system-architect"
SCAF = SKILL / "scripts" / "ecosystem_scaffolder.py"
LOOP = SKILL / "scripts" / "loop_auditor.py"
HITL = SKILL / "scripts" / "hitl_gate_validator.py"
NEW4 = {
    "MANIFEST.md": "ecosystem-manifest-template.md",
    "HANDOFF.md": "ecosystem-handoff-template.md",
    "context/operating-envelope.md": "operating-envelope-template.md",
    "context/work-classes.md": "work-classes-pack-template.md",
}
OLD8 = {
    "README.md", "context/README.md", "context/architecture.md", "context/boundaries.md",
    "context/glossary.md", "skills/example-skill/SKILL.md", "agents/example-agent.md",
    "workflows/example-workflow.md",
}
NAME = "test-eco"


def run(script, *args):
    p = subprocess.run([sys.executable, "-I", "-B", str(script)] + [str(a) for a in args],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def lf(path):
    return Path(path).read_bytes().decode("utf-8").replace("\r\n", "\n")


def files_under(root):
    return {p.relative_to(root).as_posix() for p in Path(root).rglob("*") if p.is_file()}


class ScaffolderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="scaf-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def scaffold(self, *extra):
        code, out, err = run(SCAF, NAME, "--output", self.tmp, *extra)
        return code, out, err, Path(self.tmp) / NAME

    def test_dry_run_lists_twelve_files(self):
        code, out, _, root = self.scaffold("--dry-run", "--json")
        self.assertEqual(code, 0)
        listed = set(json.loads(out)["created"])
        self.assertEqual(listed, OLD8 | set(NEW4))
        self.assertEqual(len(listed), 12)
        self.assertFalse(root.exists())

    def test_real_run_writes_twelve_files(self):
        code, _, _, root = self.scaffold()
        self.assertEqual(code, 0)
        self.assertEqual(files_under(root), OLD8 | set(NEW4))

    def test_four_files_equal_templates_with_name_replaced(self):
        _, _, _, root = self.scaffold()
        for rel, asset in NEW4.items():
            expected = lf(SKILL / "assets" / asset).replace("__NAME__", NAME)
            self.assertEqual(lf(root / rel), expected, rel)

    def test_no_placeholder_or_parent_path_leaks(self):
        _, _, _, root = self.scaffold()
        for rel in files_under(root):
            text = lf(root / rel)
            self.assertNotIn("__NAME__", text, rel)
            self.assertNotIn("../../", text, rel)

    def test_pillars_agents_writes_root_files_and_agent_only(self):
        code, _, _, root = self.scaffold("--pillars", "agents")
        self.assertEqual(code, 0)
        self.assertEqual(files_under(root),
                         {"README.md", "MANIFEST.md", "HANDOFF.md", "agents/example-agent.md"})

    def test_generated_agent_and_workflow_pass_hub_gates(self):
        _, _, _, root = self.scaffold()
        code, out, _ = run(LOOP, root / "agents" / "example-agent.md", "--min-score", "90")
        self.assertEqual(code, 0, out)
        _, out, _ = run(HITL, root / "workflows" / "example-workflow.md", "--json")
        self.assertEqual(json.loads(out).get("result"), "PASS")

    def test_existing_target_without_force_exits_1_and_changes_nothing(self):
        _, _, _, root = self.scaffold()
        before = {rel: (root / rel).read_bytes() for rel in files_under(root)}
        code, _, err, _ = self.scaffold()
        self.assertEqual(code, 1)
        self.assertIn("--force", err)
        after = {rel: (root / rel).read_bytes() for rel in files_under(root)}
        self.assertEqual(before, after)

    def test_force_keeps_manifest_and_handoff_byte_for_byte(self):
        _, _, _, root = self.scaffold()
        owner = b"OWNER WORDS OF RECORD\r\nline two\n"
        for rel in ("MANIFEST.md", "HANDOFF.md"):
            (root / rel).write_bytes(owner)
        (root / "README.md").write_bytes(b"edited\n")
        code, out, _, _ = self.scaffold("--force", "--json")
        self.assertEqual(code, 0)
        for rel in ("MANIFEST.md", "HANDOFF.md"):
            self.assertEqual((root / rel).read_bytes(), owner, rel)
        self.assertNotEqual((root / "README.md").read_bytes(), b"edited\n")
        created = json.loads(out)["created"]
        self.assertNotIn("MANIFEST.md", created)
        self.assertNotIn("HANDOFF.md", created)
        self.assertEqual(len(created), 10)

    def test_force_names_kept_files_in_text_output(self):
        self.scaffold()
        code, out, _, _ = self.scaffold("--force")
        self.assertEqual(code, 0)
        self.assertIn("Kept", out)
        self.assertIn("MANIFEST.md", out)

    def test_force_on_first_run_writes_both_files(self):
        code, _, _, root = self.scaffold("--force")
        self.assertEqual(code, 0)
        self.assertEqual(files_under(root), OLD8 | set(NEW4))

    def test_no_hub_or_layout_path_in_generated_output(self):
        _, _, _, root = self.scaffold()
        for rel in files_under(root):
            text = lf(root / rel)
            for bad in ("../", "spawn-contract", "ecosystems/", "agentic/"):
                self.assertNotIn(bad, text, "%s contains %s" % (rel, bad))

    def test_generated_files_name_both_packs(self):
        _, _, _, root = self.scaffold()
        for rel in ("context/README.md", "agents/example-agent.md", "workflows/example-workflow.md"):
            text = " ".join(lf(root / rel).split())
            for pack in ("work-classes.md", "operating-envelope.md"):
                self.assertIn(pack, text, "%s lacks %s" % (rel, pack))

    def test_no_git_command_in_generated_agent_or_workflow(self):
        _, _, _, root = self.scaffold()
        for rel in ("agents/example-agent.md", "workflows/example-workflow.md"):
            self.assertNotIn("git ", lf(root / rel).lower(), rel)

    def test_missing_template_exits_1_and_writes_nothing(self):
        fake = Path(self.tmp) / "skill"
        (fake / "scripts").mkdir(parents=True)
        (fake / "assets").mkdir()
        shutil.copy(str(SCAF), str(fake / "scripts" / "ecosystem_scaffolder.py"))
        for asset in list(NEW4.values())[:-1]:
            shutil.copy(str(SKILL / "assets" / asset), str(fake / "assets" / asset))
        out_dir = Path(self.tmp) / "out"
        code, _, err = run(fake / "scripts" / "ecosystem_scaffolder.py", NAME, "--output", out_dir)
        self.assertEqual(code, 1)
        self.assertIn("work-classes-pack-template.md", err)
        self.assertFalse((out_dir / NAME).exists())


    def test_standard_mode_json_includes_mode_and_matches_default(self):
        code, out, _, root = self.scaffold("--dry-run", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["mode"], "standard")
        self.assertEqual(set(payload["created"]), OLD8 | set(NEW4))
        self.assertEqual(len(payload["created"]), 12)
        self.assertFalse(root.exists())

        code2, out2, _, _ = self.scaffold("--mode", "standard", "--dry-run", "--json")
        self.assertEqual(code2, 0)
        self.assertEqual(json.loads(out2), payload)

    def test_invalid_mode_exits_1(self):
        code, _, err, root = self.scaffold("--mode", "nonexistent-mode")
        self.assertEqual(code, 1)
        self.assertIn("--mode", err)
        self.assertFalse(root.exists())

    def test_predev_studio_dry_run_and_real_scaffold(self):
        studio_extra = {
            "context/predev-charter.md": "predev-charter-template.md",
            "agents/solution-designer.md": "predev-solution-designer-template.md",
            "workflows/idea-to-design-package.md": "predev-workflow-template.md",
            "design/README.md": "predev-design-readme-template.md",
        }
        expected = OLD8 | set(NEW4) | set(studio_extra)
        code, out, _, root = self.scaffold("--mode", "pre-dev-studio", "--dry-run", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["mode"], "pre-dev-studio")
        self.assertEqual(set(payload["created"]), expected)
        self.assertEqual(len(payload["created"]), 16)
        self.assertFalse(root.exists())

        code, _, err, root = self.scaffold("--mode", "pre-dev-studio", "--json")
        self.assertEqual(code, 0, err)
        self.assertEqual(files_under(root), expected)
        for rel, asset in dict(NEW4, **studio_extra).items():
            tpl = lf(SKILL / "assets" / asset).replace("__NAME__", NAME)
            self.assertEqual(lf(root / rel), tpl, rel)
        for rel in files_under(root):
            text = lf(root / rel)
            self.assertTrue(all(ord(ch) < 128 for ch in text), "Non-ASCII in %s" % rel)
            self.assertNotIn("__NAME__", text, rel)
            self.assertNotIn("../../", text, rel)
            for bad in ("../", "spawn-contract", "ecosystems/", "agentic/"):
                self.assertNotIn(bad, text, "%s contains %s" % (rel, bad))

        code, out, err = run(LOOP, root / "agents" / "solution-designer.md", "--min-score", "90", "--json")
        self.assertEqual(code, 0, out + err)
        loop_payload = json.loads(out)
        self.assertGreaterEqual(loop_payload.get("score", 0), 90)
        code, out, err = run(HITL, root / "workflows" / "idea-to-design-package.md", "--json")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(json.loads(out).get("result"), "PASS")

    def test_predev_pack_dry_run_and_real_scaffold(self):
        pack_extra = {
            "context/predev-charter.md": "predev-charter-template.md",
            "agents/business-analyst-agent.md": "predev-business-analyst-template.md",
            "workflows/pre-us-design-loop.md": "predev-workflow-template.md",
            "design/README.md": "predev-design-readme-template.md",
        }
        expected = OLD8 | set(NEW4) | set(pack_extra)
        code, out, _, root = self.scaffold("--mode", "pre-dev-pack", "--dry-run", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["mode"], "pre-dev-pack")
        self.assertEqual(set(payload["created"]), expected)
        self.assertEqual(len(payload["created"]), 16)
        self.assertFalse(root.exists())

        code, _, err, root = self.scaffold("--mode", "pre-dev-pack", "--json")
        self.assertEqual(code, 0, err)
        self.assertEqual(files_under(root), expected)
        for rel, asset in dict(NEW4, **pack_extra).items():
            tpl = lf(SKILL / "assets" / asset).replace("__NAME__", NAME)
            self.assertEqual(lf(root / rel), tpl, rel)
        for rel in files_under(root):
            text = lf(root / rel)
            self.assertTrue(all(ord(ch) < 128 for ch in text), "Non-ASCII in %s" % rel)
            self.assertNotIn("__NAME__", text, rel)
            self.assertNotIn("../../", text, rel)
            for bad in ("../", "spawn-contract", "ecosystems/", "agentic/"):
                self.assertNotIn(bad, text, "%s contains %s" % (rel, bad))

        code, out, err = run(LOOP, root / "agents" / "business-analyst-agent.md", "--min-score", "90", "--json")
        self.assertEqual(code, 0, out + err)
        loop_payload = json.loads(out)
        self.assertGreaterEqual(loop_payload.get("score", 0), 90)
        code, out, err = run(HITL, root / "workflows" / "pre-us-design-loop.md", "--json")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(json.loads(out).get("result"), "PASS")

    def test_predev_pillars_and_force_preservation(self):
        code, _, err, root = self.scaffold("--mode", "pre-dev-studio", "--pillars", "design")
        self.assertEqual(code, 0, err)
        self.assertEqual(files_under(root), {"README.md", "MANIFEST.md", "HANDOFF.md", "design/README.md"})

        code_std, _, _, _ = self.scaffold("--mode", "standard", "--pillars", "design")
        self.assertEqual(code_std, 1)

        pack_root = Path(self.tmp) / "pack-only-agents"
        code_p, out_p, err_p = run(SCAF, "pack-only-agents", "--output", self.tmp, "--mode", "pre-dev-pack", "--pillars", "agents")
        self.assertEqual(code_p, 0, out_p + err_p)
        self.assertEqual(
            files_under(pack_root),
            {"README.md", "MANIFEST.md", "HANDOFF.md", "agents/example-agent.md", "agents/business-analyst-agent.md"},
        )

        # Force preservation on pre-dev-studio keeps MANIFEST.md and HANDOFF.md byte-for-byte.
        studio_name = "studio-force"
        code1, _, err1 = run(SCAF, studio_name, "--output", self.tmp, "--mode", "pre-dev-studio")
        self.assertEqual(code1, 0, err1)
        sroot = Path(self.tmp) / studio_name
        owner = b"OWNER WORDS\r\nkeep verbatim\n"
        for rel in ("MANIFEST.md", "HANDOFF.md"):
            (sroot / rel).write_bytes(owner)
        (sroot / "design" / "README.md").write_bytes(b"stale\n")
        code2, out2, err2 = run(SCAF, studio_name, "--output", self.tmp, "--mode", "pre-dev-studio", "--force", "--json")
        self.assertEqual(code2, 0, out2 + err2)
        for rel in ("MANIFEST.md", "HANDOFF.md"):
            self.assertEqual((sroot / rel).read_bytes(), owner, rel)
        self.assertNotEqual((sroot / "design" / "README.md").read_bytes(), b"stale\n")
        created = json.loads(out2)["created"]
        self.assertNotIn("MANIFEST.md", created)
        self.assertNotIn("HANDOFF.md", created)
        self.assertEqual(len(created), 14)


if __name__ == "__main__":
    unittest.main()
