"""Guard of the clauses W1 (paradigm-convergence) introduced and the rules they replaced.

Run: python -m unittest discover -s tests
Stdlib unittest only. This module proves text, not compliance: it guards the presence of the
clauses in the files that carry them and the absence of the rules they replaced, never that any
agent obeys them.

REQUIRED lists (file, literal) pairs that must be present (whitespace-collapsed, so a clause wrapped
across lines still matches); HTML comments are stripped first and table rows of a `## Change Log`
section are not counted, so a clause kept only in a comment or a Change Log row is missing.
FORBIDDEN lists (literal, file globs, reason) rows that must not appear; only a table row
(a line starting with a pipe) inside a `## Change Log` section is exempt from FORBIDDEN. A FORBIDDEN
glob that matches no file is itself a finding.
"""
import glob
import os
import re
import shutil
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED = [
    ("context/spawn-contract.md", "| S9 |"),
    ("context/spawn-contract.md", "The list is closed"),
    ("context/spawn-contract.md", "**Checking order.**"),
    ("AGENTS.md", "S1-S9"),
    ("templates/work-item-spec.md", "## 0. Original request"),
    ("templates/work-item-spec.md", "| # | Proves | Criterion (machine-checkable) | Check |"),
    ("skills/subagent-briefing/assets/briefing-config.hub.json", "0. Original request"),
    ("agents/cs-agentic-system-architect.md", "never summarized, reordered, merged or omitted"),
    ("agents/cs-agent-security-auditor.md", "Audited files"),
    ("context/spawn-contract.md", "A finding never widens a grant"),
    ("context/spawn-contract.md", "under `open_risks`"),
    ("context/spawn-contract.md", "belongs to the list too"),
    ("context/spawn-contract.md", "the threshold that fires first wins"),
    ("context/spawn-contract.md", "declares the exit condition that"),
    ("context/spawn-contract.md", "observation of it running on real input"),
    ("agents/cs-agent-security-auditor.md", "A verdict without this table is malformed"),
    ("templates/work-item-spec.md", "## 7. Closure"),
    ("context/spawn-contract.md", "D-OBS-1"),
    ("context/spawn-contract.md", "D-HASH-1"),
    ("standards/spec-lifecycle.md", "D-CLOSE-1"),
    ("agents/cs-agent-security-auditor.md", "D-HASH-1"),
    ("agents/cs-agent-security-auditor.md", "D-CLOSE-1"),
    ("agents/cs-tooling-engineer.md", "D-OBS-1"),
    # clause text, not labels (Q-4, SEC823-02)
    ("context/spawn-contract.md", "names the child as its runner"),
    ("context/spawn-contract.md", "never into the stored verdict"),
    ("context/spawn-contract.md", "When unclear, the higher class"),
    ("context/spawn-contract.md", "An S item never closes without the second party"),
    ("standards/spec-lifecycle.md", "before the wave's final verdict, so that verdict can read it"),
]

FORBIDDEN = [
    ("S1-S8",
     ["AGENTS.md", "CLAUDE.md", "context/*.md", "agents/cs-*.md", "templates/work-item-spec.md",
      "skills/**/*.md", "skills/**/*.json", "workflows/*.md"],
     "replaced by S1-S9"),
    ("no other cases",
     ["templates/work-item-spec.md", "skills/spec-driven-workflow/SKILL.md"],
     "replaced by the reasoned cardinality rule"),
    ("spec_quotes[0]",
     ["skills/subagent-briefing/scripts/spawn_brief_builder.py"],
     "scope located by position (HUB-SEC-811 F1)"),
    ("Filled when the item closes",
     ["templates/work-item-spec.md"],
     "replaced by the D-CLOSE-1 wording"),
]


def _read(path):
    with open(path, "rb") as handle:
        return handle.read().decode("utf-8").replace("\r\n", "\n")


_COMMENT = re.compile(r"<!--.*?-->", re.S)


def _strip_comments(text):
    return _COMMENT.sub("", text)


def _checked_lines(text):
    """Return the lines to check against FORBIDDEN.

    Only a table row inside a `## Change Log` section is exempt. Headings inside fenced code
    blocks are ignored; any other heading (including a `###` inside the log) ends the exemption.
    """
    kept = []
    in_log = False
    in_fence = False
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
        elif not in_fence and line.startswith("#"):
            in_log = stripped.lower() == "## change log"
        if in_log and line.startswith("|"):
            continue
        kept.append(line)
    return kept


def _expand(root, pattern):
    return sorted(glob.glob(os.path.join(root, *pattern.split("/")), recursive=True))


def scan(root):
    """Return finding strings; empty when REQUIRED all hold and no FORBIDDEN literal appears."""
    findings = []
    for rel, literal in REQUIRED:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            findings.append("%s: missing file (required literal %r)" % (rel, literal))
        elif " ".join(literal.split()) not in " ".join("\n".join(_checked_lines(_strip_comments(_read(path)))).split()):
            findings.append("%s: required literal absent: %r" % (rel, literal))
    for literal, patterns, reason in FORBIDDEN:
        for pattern in patterns:
            paths = [p for p in _expand(root, pattern) if os.path.isfile(p)]
            if not paths:
                findings.append("%s: glob matches no file (forbidden literal %r)" % (pattern, literal))
            for path in paths:
                for line in _checked_lines(_read(path)):
                    if literal in line:
                        rel = os.path.relpath(path, root).replace(os.sep, "/")
                        findings.append("%s: forbidden literal present: %r (%s)" % (rel, literal, reason))
                        break
    return findings


def _mirror(tmp):
    rels = set(r[0] for r in REQUIRED)
    for _literal, patterns, _reason in FORBIDDEN:
        for pattern in patterns:
            for path in _expand(ROOT, pattern):
                if os.path.isfile(path):
                    rels.add(os.path.relpath(path, ROOT).replace(os.sep, "/"))
    for rel in rels:
        dst = os.path.join(tmp, *rel.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, *rel.split("/")), dst)


def _write(path, text):
    with open(path, "wb") as handle:
        handle.write(text.encode("utf-8"))


class StaleRulesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="stale-rules-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        _mirror(self.tmp)

    def test_repo_is_clean(self):
        self.assertEqual(scan(ROOT), [])

    def test_forbidden_literal_is_reported(self):
        path = os.path.join(self.tmp, "AGENTS.md")
        _write(path, _read(path) + "\nS1-S8\n")
        self.assertTrue(any("S1-S8" in f for f in scan(self.tmp)))

    def test_missing_required_literal_is_reported(self):
        path = os.path.join(self.tmp, "AGENTS.md")
        _write(path, _read(path).replace("S1-S9", ""))
        self.assertTrue(any("S1-S9" in f for f in scan(self.tmp)))

    def test_change_log_table_row_is_exempt(self):
        path = os.path.join(self.tmp, "AGENTS.md")
        _write(path, _read(path) + "\n## Change Log\n\n| v1 | S1-S8 became S1-S9 |\n")
        self.assertEqual(scan(self.tmp), [])

    def test_stale_prose_in_or_after_change_log_is_reported(self):
        path = os.path.join(self.tmp, "AGENTS.md")
        base = _read(path)
        cases = [
            "\n## Change Log\n\nS1-S8 prose under the log\n",
            "\n## Change Log\n\n| v1 | ok |\n\nS1-S8 after the table\n",
            "\n## Change Log\n\n### Detail\n| v1 | S1-S8 |\n",
        ]
        for extra in cases:
            _write(path, base + extra)
            self.assertTrue(any("S1-S8" in f for f in scan(self.tmp)), extra)

    def test_heading_in_fence_does_not_end_the_log(self):
        path = os.path.join(self.tmp, "AGENTS.md")
        extra = "\n## Change Log\n\n```\n## sample\n```\n| v1 | S1-S8 |\n"
        _write(path, _read(path) + extra)
        self.assertEqual(scan(self.tmp), [])

    def test_required_clause_only_in_change_log_row_is_reported(self):
        path = os.path.join(self.tmp, "AGENTS.md")
        text = _read(path)
        self.assertIn("S1-S9", text)
        _write(path, text.replace("S1-S9", "S1-S0") + "\n## Change Log\n\n| v1 | S1-S9 added |\n")
        self.assertTrue(any("S1-S9" in f for f in scan(self.tmp)))

    def test_required_clause_only_in_comment_is_reported(self):
        path = os.path.join(self.tmp, "context", "spawn-contract.md")
        lit = "A finding never widens a grant"
        _write(path, _read(path).replace(lit, "<!-- " + lit + " -->", 1))
        self.assertTrue(any(lit in f for f in scan(self.tmp)))

    def test_stale_literal_in_skill_and_workflow_is_reported(self):
        for rel in ("skills/subagent-briefing/SKILL.md", "workflows/team-development.md"):
            path = os.path.join(self.tmp, *rel.split("/"))
            original = _read(path)
            _write(path, original + "\nchild rules S1-S8\n")
            self.assertTrue(any(rel in f and "S1-S8" in f for f in scan(self.tmp)), rel)
            _write(path, original)

    def test_zero_match_glob_is_reported(self):
        saved = list(FORBIDDEN)
        self.addCleanup(FORBIDDEN.__setitem__, slice(None), saved)
        FORBIDDEN.append(("NEVER-PRESENT-LITERAL", ["no-such-dir/*.md"], "probe"))
        self.assertTrue(any("no-such-dir" in f for f in scan(ROOT)))


if __name__ == "__main__":
    unittest.main()
