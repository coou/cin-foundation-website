"""Tests for policy maker guide readability, responsive mobile SVG explainer, and citation grounding in policy.html."""

import os
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE_ROOT = HERE.parent
POLICY_HTML = SITE_ROOT / "content" / "get-involved" / "policy.html"


class TestPolicyGuideReadabilityAndMobileSvg(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not POLICY_HTML.is_file():
            raise FileNotFoundError(f"Missing {POLICY_HTML}")
        cls.content = POLICY_HTML.read_text(encoding="utf-8")

    def test_policy_guide_exists_and_loads(self):
        self.assertTrue(len(self.content) > 1000)
        self.assertIn("Five practical safeguards worth adopting now", self.content)
        self.assertIn("Questions a councillor or committee staffer can ask", self.content)

    def test_desktop_and_mobile_svg_presence_and_accessibility(self):
        """Explainer must contain both desktop and mobile SVGs with accessible titles and descriptions."""
        match = re.search(r'<figure class="explainer" id="ex-policy-procurement-gates">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match, "Missing #ex-policy-procurement-gates explainer figure")
        fig = match.group(0)

        # Desktop SVG
        self.assertIn('class="diagram-desktop"', fig)
        self.assertIn('viewBox="0 0 720 370"', fig)
        self.assertIn('aria-labelledby="ex-policy-gates-title ex-policy-gates-desc"', fig)
        self.assertIn('<title id="ex-policy-gates-title">', fig)
        self.assertIn('<desc id="ex-policy-gates-desc">', fig)

        # Mobile SVG
        self.assertIn('class="diagram-mobile"', fig)
        self.assertIn('viewBox="0 0 330 770"', fig)
        self.assertIn('aria-labelledby="ex-policy-m-title ex-policy-m-desc"', fig)
        self.assertIn('<title id="ex-policy-m-title">', fig)
        self.assertIn('<desc id="ex-policy-m-desc">', fig)

    def test_svg_is_well_formed_xml(self):
        """All inline SVGs inside #ex-policy-procurement-gates must be valid XML."""
        match = re.search(r'<figure class="explainer" id="ex-policy-procurement-gates">.*?</figure>', self.content, re.DOTALL)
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
        match = re.search(r'<figure class="explainer" id="ex-policy-procurement-gates">.*?</figure>', self.content, re.DOTALL)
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
        """Primary sources and empirical studies must be properly cited."""
        self.assertIn("Booth", self.content)
        self.assertIn("Mantelero", self.content)
        self.assertIn("2608.17176", self.content)
        self.assertIn("2602.09678", self.content)
        self.assertIn("2604.04522", self.content)

    def test_voice_and_sentence_length_bounds(self):
        """Body prose must respect sentence length rules: median <= 22 words, zero > 35 words."""
        body = self.content
        if body.startswith("---"):
            _, _, body = body.split("---", 2)
        body = re.sub(r'<(aside|section|style|svg|figcaption).*?</\1>', '', body, flags=re.DOTALL)
        body = re.sub(r'</(h\d|p|li)>', '. ', body)
        body = re.sub(r'<[^>]+>', ' ', body)

        sentences = [s.strip() for s in re.split(r'[\.!?]\s+', body) if len(s.strip()) > 3]
        self.assertTrue(len(sentences) > 0)
        word_counts = [len(s.split()) for s in sentences]
        sorted_counts = sorted(word_counts)
        median_len = sorted_counts[len(sorted_counts) // 2]
        max_len = max(word_counts)

        self.assertLessEqual(median_len, 22, f"Median sentence length {median_len} exceeds 22 words")
        self.assertLessEqual(max_len, 35, f"Maximum sentence length {max_len} exceeds 35 words")

    def test_claim_first_lede_and_staged_contrast_elimination(self):
        """Lede must open with claim in first two sentences, and prose must avoid staged contrasts."""
        match = re.search(r"^lede:\s*(.+)$", self.content, re.MULTILINE)
        self.assertIsNotNone(match, "Missing frontmatter lede")
        lede = match.group(1).strip()
        self.assertTrue(
            lede.startswith("Public officials can govern AI with the same discipline they bring to roads and water systems"),
            f"Lede does not open with claim-first sentence: {lede[:80]}"
        )
        self.assertIn("clear procurement rules", lede)
        self.assertIn("five practical safeguards", lede)

        # Check absence of staged contrast
        self.assertNotIn("isn't an appeal at all", self.content)
        self.assertNotIn("In reality, software is plumbing", self.content)
        self.assertIn('href="/blog/power-on-loan-not-owned/">expiring permissions</a>', self.content)


if __name__ == "__main__":
    unittest.main()
