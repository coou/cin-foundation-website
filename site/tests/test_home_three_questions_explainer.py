#!/usr/bin/env python3
"""Tests for the home page responsive Three Questions explainer (Ticket D-1379).

Verifies that the home page provides an accessible, mobile-responsive HTML/CSS
explainer for Seeing, Owning, and Acting without redundant duplicate cards.
"""

from pathlib import Path
import re
import sys
import unittest

SITE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SITE_ROOT))
import build


class HomePageThreeQuestionsExplainerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home_path = SITE_ROOT / "content" / "index.html"
        cls.assertTrue(cls.home_path.exists(), f"Missing index.html at {cls.home_path}")
        cls.home_html = cls.home_path.read_text(encoding="utf-8")

    def test_explainer_structure_and_build_checks(self):
        """Explainer must conform to build.check_explainers with title, desc, and figcaption."""
        self.assertIn('id="ex-three-questions"', self.home_html)
        self.assertIn('id="ex-questions-title"', self.home_html)
        self.assertIn('id="ex-questions-desc"', self.home_html)
        errs = build.check_explainers("index.html", self.home_html)
        self.assertEqual(errs, [], f"check_explainers failed on index.html: {errs}")

    def test_three_core_pillars_and_essay_links(self):
        """All three core questions (Seeing, Owning, Acting) must be present with links."""
        self.assertIn("01 · Seeing", self.home_html)
        self.assertIn("02 · Owning", self.home_html)
        self.assertIn("03 · Acting", self.home_html)
        self.assertIn("Who is actually acting?", self.home_html)
        self.assertIn("Who owns the intelligence?", self.home_html)
        self.assertIn("What can one person do?", self.home_html)
        self.assertIn("/blog/who-is-actually-acting/", self.home_html)
        self.assertIn("/blog/who-should-own-intelligence/", self.home_html)
        self.assertIn("/get-involved/", self.home_html)

    def test_responsive_mobile_stacking_css(self):
        """Explainer must define mobile responsive media queries stacking cards on phones."""
        self.assertIn("@media (max-width: 640px)", self.home_html)
        self.assertIn("grid-template-columns: 1fr;", self.home_html)

    def test_no_duplicate_stories_cards(self):
        """Explainer must replace the redundant .stories block to avoid duplicating cards."""
        self.assertNotIn('<div class="stories">', self.home_html)

    def test_home_built_page_contains_explainer(self):
        """Built dist/index.html must contain the three questions explainer and valid markup."""
        dest = SITE_ROOT / "dist" / "index.html"
        if not dest.exists():
            build.build()
        self.assertTrue(dest.exists(), f"Expected {dest} to exist")
        html = dest.read_text(encoding="utf-8")
        self.assertIn('id="ex-three-questions"', html)
        self.assertIn("01 · Seeing", html)
        self.assertIn("02 · Owning", html)
        self.assertIn("03 · Acting", html)
        self.assertNotIn('<div class="stories">', html)


if __name__ == "__main__":
    unittest.main()
