"""Unit tests for the need-to-skill matching visual explainer on how-a-need-finds-an-answer."""

import os
import re
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ARTICLE_PATH = os.path.join(SITE_DIR, "content", "blog", "how-a-need-finds-an-answer.html")


class TestHowANeedFindsAnAnswerExplainer(unittest.TestCase):
    def setUp(self):
        self.assertTrue(os.path.exists(ARTICLE_PATH), f"Missing article: {ARTICLE_PATH}")
        with open(ARTICLE_PATH, "r", encoding="utf-8") as f:
            self.content = f.read()

    def test_explainer_figure_exists(self):
        self.assertIn('<figure class="explainer" id="ex-need-finds-answer">', self.content)
        self.assertIn("</figure>", self.content)

    def test_no_redundant_nested_prose_wrapper(self):
        self.assertNotIn('<div class="prose wrap-narrow">', self.content)

    def test_desktop_svg_attributes_and_accessibility(self):
        match = re.search(r'<figure class="explainer" id="ex-need-finds-answer">.*?(<svg[^>]*class=["\'][^"\']*\bdiagram-desktop\b[^"\']*["\'][^>]*>.*?</svg>)', self.content, re.DOTALL)
        self.assertIsNotNone(match, "Could not find desktop svg inside #ex-need-finds-answer")
        svg_code = match.group(1)

        self.assertIn('viewBox="0 0 680 356"', svg_code)
        self.assertIn('role="img"', svg_code)
        self.assertIn('aria-labelledby="ex-need-title ex-need-desc"', svg_code)
        self.assertIn('<title id="ex-need-title">', svg_code)
        self.assertIn('<desc id="ex-need-desc">', svg_code)

    def test_mobile_svg_attributes_and_accessibility(self):
        """Mobile stacked SVG must have valid viewBox, role, and accessibility tags."""
        match = re.search(r'<figure class="explainer" id="ex-need-finds-answer">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig = match.group(0)

        self.assertIn('class="diagram-mobile"', fig)
        self.assertIn('viewBox="0 0 330 520"', fig)
        self.assertIn('aria-labelledby="ex-need-m-title ex-need-m-desc"', fig)
        self.assertIn('<title id="ex-need-m-title">', fig)
        self.assertIn('<desc id="ex-need-m-desc">', fig)

    def test_responsive_media_query_and_layout_switching(self):
        """Explainer must define responsive media queries switching between desktop and mobile SVGs."""
        self.assertIn("@media (max-width: 640px)", self.content)
        self.assertIn(".diagram-desktop", self.content)
        self.assertIn(".diagram-mobile", self.content)

    def test_svg_is_well_formed_xml(self):
        """All inline SVGs inside #ex-need-finds-answer must be valid XML."""
        match = re.search(r'<figure class="explainer" id="ex-need-finds-answer">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', match.group(0), re.DOTALL)
        self.assertGreaterEqual(len(svgs), 2, "Expected both desktop and mobile SVGs in explainer")
        for svg_code in svgs:
            try:
                root = ET.fromstring(svg_code)
                self.assertEqual(root.tag, "svg")
            except ET.ParseError as e:
                self.fail(f"SVG is not valid XML: {e}")

    def test_mobile_font_size_readability_at_343px(self):
        """At 375px screen width (343px rendered container), the active mobile SVG text
        must compute min(font-size) * (rendered width / viewBox width) >= 11px."""
        match = re.search(r'<figure class="explainer" id="ex-need-finds-answer">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig = match.group(0)

        m_match = re.search(r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>(.*?)</svg>', fig, re.DOTALL)
        self.assertIsNotNone(m_match, "Could not find mobile SVG in explainer")
        mobile_svg_inner = m_match.group(0)

        vb_match = re.search(r'viewBox=["\']\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*["\']', mobile_svg_inner)
        self.assertIsNotNone(vb_match, "Missing or invalid viewBox in mobile SVG")
        vb_width = float(vb_match.group(3))

        font_sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', mobile_svg_inner)]
        self.assertTrue(len(font_sizes) > 0, "No explicit font-size attributes found in mobile SVG text elements")

        rendered_width = 343.0
        min_font_size = min(font_sizes)
        rendered_min_font = min_font_size * (rendered_width / vb_width)

        self.assertGreaterEqual(
            rendered_min_font,
            11.0,
            f"Smallest mobile SVG text renders at {rendered_min_font:.2f}px in a 343px container (fails below 11px)"
        )

    def test_mobile_text_and_elements_within_bounds(self):
        """All rects, lines, and text elements in mobile SVG must be within viewBox width 330."""
        match = re.search(r'<figure class="explainer" id="ex-need-finds-answer">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        m_match = re.search(r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>(.*?)</svg>', match.group(0), re.DOTALL)
        self.assertIsNotNone(m_match)
        mobile_svg = m_match.group(0)

        # Check all x, x1, x2 attributes
        for m in re.finditer(r'\b(x|x1|x2)=["\']([0-9.]+)["\']', mobile_svg):
            attr_name = m.group(1)
            val = float(m.group(2))
            self.assertLessEqual(val, 330.0, f"Attribute {attr_name}={val} exceeds viewBox width 330")


if __name__ == "__main__":
    unittest.main()
