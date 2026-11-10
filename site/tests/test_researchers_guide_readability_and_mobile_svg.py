"""Tests for researchers guide readability, responsive mobile SVG explainer, and citation grounding in researchers.html."""

import os
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE_ROOT = HERE.parent
RESEARCHERS_HTML = SITE_ROOT / "content" / "get-involved" / "researchers.html"


class TestResearchersGuideReadabilityAndMobileSvg(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not RESEARCHERS_HTML.is_file():
            raise FileNotFoundError(f"Missing {RESEARCHERS_HTML}")
        cls.content = RESEARCHERS_HTML.read_text(encoding="utf-8")

    def test_researchers_guide_exists_and_loads(self):
        self.assertTrue(len(self.content) > 1000)
        self.assertIn("For researchers", self.content)
        self.assertIn("Seven open problems where help matters most", self.content)
        self.assertIn("Four ways to stress-test our designs", self.content)

    def test_desktop_and_mobile_svg_presence_and_accessibility(self):
        """Explainer must contain both desktop and mobile SVGs with accessible titles and descriptions."""
        match = re.search(r'<figure class="explainer" id="ex-research-agenda">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match, "Missing #ex-research-agenda explainer figure")
        fig = match.group(0)

        # Desktop SVG
        self.assertIn('class="diagram-desktop"', fig)
        self.assertIn('viewBox="0 0 720 280"', fig)
        self.assertIn('aria-labelledby="ex-research-title ex-research-desc"', fig)
        self.assertIn('<title id="ex-research-title">', fig)
        self.assertIn('<desc id="ex-research-desc">', fig)

        # Mobile SVG
        self.assertIn('class="diagram-mobile"', fig)
        self.assertIn('viewBox="0 0 330 650"', fig)
        self.assertIn('aria-labelledby="ex-research-m-title ex-research-m-desc"', fig)
        self.assertIn('<title id="ex-research-m-title">', fig)
        self.assertIn('<desc id="ex-research-m-desc">', fig)

    def test_svg_is_well_formed_xml(self):
        """All inline SVGs inside #ex-research-agenda must be valid XML."""
        match = re.search(r'<figure class="explainer" id="ex-research-agenda">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', match.group(0), re.DOTALL)
        self.assertGreaterEqual(len(svgs), 2, "Expected at least desktop and mobile SVGs in explainer")
        for svg_code in svgs:
            try:
                root = ET.fromstring(svg_code)
                self.assertEqual(root.tag, "svg")
            except ET.ParseError as e:
                self.fail(f"SVG is not valid XML: {e}")

    def test_responsive_media_query_and_layout_switching(self):
        """Explainer must define responsive media queries switching between desktop and mobile SVGs."""
        self.assertIn("@media (max-width: 600px)", self.content)
        self.assertIn(".diagram-desktop", self.content)
        self.assertIn(".diagram-mobile", self.content)

    def test_mobile_font_size_readability_at_343px(self):
        """At 375px screen width (343px rendered container), the active mobile SVG text
        must compute min(font-size) * (rendered width / viewBox width) >= 11px."""
        match = re.search(r'<figure class="explainer" id="ex-research-agenda">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig = match.group(0)

        # Locate the mobile SVG
        m_match = re.search(r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>(.*?)</svg>', fig, re.DOTALL)
        self.assertIsNotNone(m_match, "Could not find mobile SVG in explainer")
        mobile_svg_inner = m_match.group(0)

        # Extract viewBox width
        vb_match = re.search(r'viewBox=["\']\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*["\']', mobile_svg_inner)
        self.assertIsNotNone(vb_match, "Missing or invalid viewBox in mobile SVG")
        vb_width = float(vb_match.group(3))

        # Extract font sizes declared on text elements
        font_sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', mobile_svg_inner)]
        self.assertTrue(len(font_sizes) > 0, "No explicit font-size attributes found in mobile SVG text elements")

        rendered_width = 343.0
        min_font_size = min(font_sizes)
        rendered_min_font = min_font_size * (rendered_width / vb_width)

        # Must render at 11px or more at 375px screen width
        self.assertGreaterEqual(
            rendered_min_font,
            11.0,
            f"Smallest mobile SVG text renders at {rendered_min_font:.2f}px in a 343px container (fails below 11px)"
        )

        # Verify that desktop SVG would fail this phone readability test if not switched
        d_match = re.search(r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-desktop\b[^"\']*["\'][^>]*>(.*?)</svg>', fig, re.DOTALL)
        self.assertIsNotNone(d_match, "Could not find desktop SVG in explainer")
        desktop_svg_inner = d_match.group(0)
        d_vb_match = re.search(r'viewBox=["\']\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*["\']', desktop_svg_inner)
        d_vb_width = float(d_vb_match.group(3))
        d_font_sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', desktop_svg_inner)]
        desktop_rendered_min_font = min(d_font_sizes) * (rendered_width / d_vb_width)

        self.assertLess(
            desktop_rendered_min_font,
            11.0,
            f"Desktop SVG unexpectedly passed mobile threshold: {desktop_rendered_min_font:.2f}px"
        )

    def test_citations_and_researcher_grounding(self):
        """Primary sources and open problems must be properly referenced."""
        self.assertIn("draft-cin-agent-network-00", self.content)
        self.assertIn("Shared Horizon", self.content)
        self.assertIn("Observatory", self.content)

    def test_voice_and_sentence_length_bounds(self):
        """Body prose must respect sentence length rules: median <= 22 words, zero > 35 words."""
        body = self.content
        if body.startswith("---"):
            _, _, body = body.split("---", 2)
        body = re.sub(r'<(aside|section|style|svg|figcaption).*?</\1>', '', body, flags=re.DOTALL)
        body = re.sub(r'</(h\d|p|li|ol|ul)>', '. ', body)
        body = re.sub(r'<[^>]+>', ' ', body)

        sentences = [s.strip() for s in re.split(r'[\.!?]\s+', body) if len(s.strip()) > 3]
        self.assertTrue(len(sentences) > 0)
        word_counts = [len(s.split()) for s in sentences]
        sorted_counts = sorted(word_counts)
        median_len = sorted_counts[len(sorted_counts) // 2]
        max_len = max(word_counts)

        self.assertLessEqual(median_len, 22, f"Median sentence length {median_len} exceeds 22 words")
        self.assertLessEqual(max_len, 35, f"Maximum sentence length {max_len} exceeds 35 words")


if __name__ == "__main__":
    unittest.main()
