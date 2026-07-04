"""Smoke + unit tests for claude-context-audit. Stdlib unittest, no deps.

Run: python -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cca.tokens import estimate_tokens
from cca.tree import resolve
from cca.duplicates import normalize, find_duplicates
from cca.audit import audit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.join(ROOT, "fixtures", "claude_home")
CLAUDE_MD = os.path.join(HOME, "CLAUDE.md")


class TestTokens(unittest.TestCase):
    def test_estimate(self):
        self.assertEqual(estimate_tokens(""), 0)
        self.assertEqual(estimate_tokens("abcd"), 1)      # 4 chars / 4
        self.assertEqual(estimate_tokens("a" * 40), 10)


class TestTree(unittest.TestCase):
    def test_resolves_root_imports_and_skills(self):
        tree = resolve(HOME)
        kinds = [d.kind for d in tree.docs]
        self.assertEqual(kinds.count("root"), 1)
        self.assertEqual(kinds.count("import"), 3)   # a, b, and the missing one
        self.assertEqual(kinds.count("skill"), 2)    # greeter, summarizer

    def test_missing_import_flagged_not_fatal(self):
        tree = resolve(HOME)
        self.assertIn("missing-file.md", tree.missing_imports)
        missing = next(d for d in tree.docs if d.label == "missing-file.md")
        self.assertFalse(missing.exists)
        self.assertEqual(missing.tokens, 0)

    def test_total_excludes_missing(self):
        tree = resolve(HOME)
        # total is sum of existing docs, all > 0
        self.assertGreater(tree.total_tokens, 0)

    def test_accepts_file_or_dir(self):
        self.assertEqual(resolve(CLAUDE_MD).root_path, resolve(HOME).root_path)


class TestDuplicates(unittest.TestCase):
    def test_normalize_strips_markers_and_punct(self):
        self.assertEqual(normalize("- Prefer small, focused commits."), normalize("Prefer small focused commits"))

    def test_finds_cross_file_duplicate(self):
        tree = resolve(HOME)
        groups = find_duplicates(tree.docs)
        # "Always write tests before shipping..." appears in CLAUDE.md and doctrine-a
        tests_group = [g for g in groups if "write tests before shipping" in g.normalized]
        self.assertTrue(tests_group)
        self.assertGreaterEqual(tests_group[0].count, 2)
        self.assertGreaterEqual(len(tests_group[0].files), 2)

    def test_short_lines_ignored(self):
        # a heading like "# Doctrine A" must not become a duplicate group
        tree = resolve(HOME)
        groups = find_duplicates(tree.docs)
        for g in groups:
            self.assertGreaterEqual(len(g.normalized.split()), 6)


class TestAudit(unittest.TestCase):
    def test_audit_builds_trim_list(self):
        result = audit(HOME)
        self.assertGreater(result.total_tokens, 0)
        self.assertTrue(result.trim)
        # at least one duplicate group surfaced
        self.assertTrue(result.duplicates)

    def test_heaviest_file_first_in_weight(self):
        result = audit(HOME)
        present = [d for d in result.tree.docs if d.exists]
        heaviest = max(present, key=lambda d: d.tokens)
        # doctrine-a is intentionally the heaviest import
        self.assertEqual(heaviest.label, "doctrine-a.md")


if __name__ == "__main__":
    unittest.main(verbosity=2)
