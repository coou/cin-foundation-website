"""Unit tests for the capability lease visual explainer on power-on-loan-not-owned."""

import os
import re
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ARTICLE_PATH = os.path.join(SITE_DIR, "content", "blog", "power-on-loan-not-owned.html")


class TestPowerOnLoanExplainer(unittest.TestCase):
    def setUp(self):
        self.assertTrue(os.path.exists(ARTICLE_PATH), f"Missing article: {ARTICLE_PATH}")
        with open(ARTICLE_PATH, "r", encoding="utf-8") as f:
            self.content = f.read()

    def test_explainer_figure_exists(self):
        self.assertIn('<figure class="explainer" id="ex-power-lease">', self.content)
        self.assertIn("</figure>", self.content)

    def test_no_redundant_nested_prose_wrapper(self):
        # Body should not contain redundant <div class="prose wrap-narrow"> wrappers
        self.assertNotIn('<div class="prose wrap-narrow">', self.content)

    def test_svg_attributes_and_accessibility(self):
        match = re.search(r'<figure class="explainer" id="ex-power-lease">.*?(<svg[^>]*>.*?</svg>)', self.content, re.DOTALL)
        self.assertIsNotNone(match, "Could not find svg inside #ex-power-lease")
        svg_code = match.group(1)

        self.assertIn('viewBox="0 0 760 320"', svg_code)
        self.assertIn('role="img"', svg_code)
        self.assertIn('aria-labelledby="ex-power-lease-title ex-power-lease-desc"', svg_code)
        self.assertIn('<title id="ex-power-lease-title">', svg_code)
        self.assertIn('<desc id="ex-power-lease-desc">', svg_code)

    def test_svg_is_well_formed_xml(self):
        match = re.search(r'<figure class="explainer" id="ex-power-lease">.*?(<svg[^>]*>.*?</svg>)', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        svg_code = match.group(1)
        try:
            root = ET.fromstring(svg_code)
            self.assertEqual(root.tag, "svg")
        except ET.ParseError as e:
            self.fail(f"SVG is not valid XML: {e}")

    def test_contrasting_sections_and_cognitive_load(self):
        match = re.search(r'<figure class="explainer" id="ex-power-lease">.*?(<svg[^>]*>.*?</svg>)', self.content, re.DOTALL)
        svg_code = match.group(1)
        root = ET.fromstring(svg_code)

        # Ensure cognitive clarity: text elements should stay under 28 nodes
        texts = root.findall(".//text")
        self.assertLessEqual(len(texts), 28, f"Too many text nodes in diagram ({len(texts)} > 28)")
        self.assertGreaterEqual(len(texts), 12, "Diagram has too few text nodes")

        # Verify key architectural comparisons
        self.assertIn("Standing service account", svg_code)
        self.assertIn("Expiring capability lease", svg_code)
        self.assertIn("Broad ambient scope", svg_code)
        self.assertIn("Task-scoped valet pass", svg_code)
        self.assertIn("Automatic sunset clock", svg_code)
        self.assertIn("Monotonic narrowing at every hop", svg_code)

    def test_figcaption_and_no_banned_tells(self):
        match = re.search(r'<figure class="explainer" id="ex-power-lease">.*?<figcaption>(.*?)</figcaption>', self.content, re.DOTALL)
        self.assertIsNotNone(match, "Missing figcaption in explainer")
        caption = match.group(1)
        self.assertNotIn("—", caption, "Found em-dash in caption")
        for tell in ["delve", "tapestry", "seamless", "crucial", "landscape", "pivotal", "foster", "testament"]:
            self.assertNotIn(tell, caption.lower(), f"Found AI tell in caption: {tell}")


if __name__ == "__main__":
    unittest.main()
