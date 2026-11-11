"""Tests for AI labs guide readability, analogies, responsive mobile safeguards explainer, and accessibility in labs.html."""

import os
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE_ROOT = HERE.parent
LABS_HTML = SITE_ROOT / "content" / "get-involved" / "labs.html"


class TestLabsGuideSafeguardsDiagram(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not LABS_HTML.is_file():
            raise FileNotFoundError(f"Missing {LABS_HTML}")
        cls.content = LABS_HTML.read_text(encoding="utf-8")

    def test_labs_guide_exists_and_loads(self):
        self.assertTrue(len(self.content) > 1000)
        self.assertIn("For people at AI labs", self.content)
        self.assertIn("Six practical steps a lab team can ship now", self.content)
        self.assertIn("How your organisation is evaluated in Shared Horizon", self.content)
        self.assertIn("What we can offer your team", self.content)

    def test_analogy_paragraphs_preserved(self):
        """All core grounding analogies must remain present in the guide."""
        # Aviation analogy
        self.assertIn("In the early days of aviation, every aircraft maker built its own cockpit gauges", self.content)
        # Ship load line analogy
        self.assertIn("When every ship paints the same load line on its hull", self.content)
        # Licence plate and receipt
        self.assertIn("Put a licence plate and a receipt on every outward agent action", self.content)
        # Quarantine desk analogy
        self.assertIn("Treat incoming text like mail arriving at a quarantine desk", self.content)
        # Country doctor analogy
        self.assertIn("Like a country doctor who orders a lab swab before prescribing", self.content)
        # Health inspector analogy
        self.assertIn("every kitchen smells its own cooking differently than a health inspector does", self.content)
        # Medical chart analogy
        self.assertIn("like taking your own medical chart when you change clinics", self.content)

    def test_desktop_and_mobile_svg_presence_and_accessibility(self):
        """Explainer must contain both desktop and mobile SVGs with accessible titles and descriptions."""
        match = re.search(r'<figure class="explainer" id="ex-lab-safeguards">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match, "Missing #ex-lab-safeguards explainer figure")
        fig = match.group(0)

        # Desktop SVG
        self.assertIn('class="diagram-desktop"', fig)
        self.assertIn('viewBox="0 0 720 440"', fig)
        self.assertIn('role="img"', fig)
        self.assertIn('aria-labelledby="ex-lab-safeguards-title ex-lab-safeguards-desc"', fig)
        self.assertIn('<title id="ex-lab-safeguards-title">', fig)
        self.assertIn('<desc id="ex-lab-safeguards-desc">', fig)

        # Mobile SVG
        self.assertIn('class="diagram-mobile"', fig)
        self.assertIn('aria-labelledby="ex-lab-safeguards-m-title ex-lab-safeguards-m-desc"', fig)
        self.assertIn('<title id="ex-lab-safeguards-m-title">', fig)
        self.assertIn('<desc id="ex-lab-safeguards-m-desc">', fig)

    def test_mobile_viewbox_width_bounds(self):
        """Mobile SVG viewBox width must be 330 or less."""
        match = re.search(r'<figure class="explainer" id="ex-lab-safeguards">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig = match.group(0)

        m_match = re.search(r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>', fig)
        self.assertIsNotNone(m_match, "Could not find mobile SVG tag")
        m_tag = m_match.group(0)

        vb_match = re.search(r'viewBox=["\']\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*["\']', m_tag)
        self.assertIsNotNone(vb_match, "Missing or invalid viewBox in mobile SVG")
        vb_width = float(vb_match.group(3))
        self.assertLessEqual(vb_width, 330.0, f"Mobile viewBox width {vb_width} exceeds 330")

    def test_no_inline_style_attributes_inside_figure(self):
        """No style='...' attributes may appear inside the figure; styling must be in <style> block."""
        match = re.search(r'<figure class="explainer" id="ex-lab-safeguards">(.*?)</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig_inner = match.group(1)

        # Remove the <style>...</style> block
        fig_without_style_tag = re.sub(r'<style>.*?</style>', '', fig_inner, flags=re.DOTALL)
        inline_styles = re.findall(r'\bstyle\s*=\s*["\'][^"\']*["\']', fig_without_style_tag, re.IGNORECASE)
        self.assertEqual(inline_styles, [], f"Found inline style attributes in figure: {inline_styles}")

    def test_no_forbidden_jargon_in_figure(self):
        """Diagram must use plain language and avoid internal buzzwords and overclaiming words."""
        match = re.search(r'<figure class="explainer" id="ex-lab-safeguards">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig = match.group(0)

        forbidden = [
            "epistemic",
            "control-data separation",
            "attested",
            "zero ambient",
            "guarantee",
            "prevent",
            "tamper-proof",
        ]
        for word in forbidden:
            self.assertNotIn(word.lower(), fig.lower(), f"Forbidden word '{word}' found in #ex-lab-safeguards")

    def test_svg_is_well_formed_xml(self):
        """Both inline SVGs must be valid XML."""
        match = re.search(r'<figure class="explainer" id="ex-lab-safeguards">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', match.group(0), re.DOTALL)
        self.assertGreaterEqual(len(svgs), 2, "Expected desktop and mobile SVGs in explainer")
        for svg_code in svgs:
            try:
                root = ET.fromstring(svg_code)
                self.assertTrue(root.tag.endswith("svg"))
            except ET.ParseError as e:
                self.fail(f"SVG is not valid XML: {e}")

    def test_responsive_media_query_and_layout_switching(self):
        """Explainer must define responsive media queries switching between desktop and mobile SVGs."""
        match = re.search(r'<figure class="explainer" id="ex-lab-safeguards">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig = match.group(0)
        self.assertIn("@media (max-width: 600px)", fig)
        self.assertIn(".diagram-desktop", fig)
        self.assertIn(".diagram-mobile", fig)

    def test_mobile_font_size_readability_at_343px(self):
        """At 375px screen width (343px rendered container), mobile SVG text must render >= 11px."""
        match = re.search(r'<figure class="explainer" id="ex-lab-safeguards">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig = match.group(0)

        # Locate mobile SVG
        m_match = re.search(r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>(.*?)</svg>', fig, re.DOTALL)
        self.assertIsNotNone(m_match, "Could not find mobile SVG in explainer")
        mobile_svg_inner = m_match.group(0)

        vb_match = re.search(r'viewBox=["\']\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*["\']', mobile_svg_inner)
        self.assertIsNotNone(vb_match)
        vb_width = float(vb_match.group(3))

        font_sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', mobile_svg_inner)]
        self.assertTrue(len(font_sizes) > 0, "No font-size attributes found in mobile SVG text elements")

        rendered_width = 343.0
        min_font_size = min(font_sizes)
        rendered_min_font = min_font_size * (rendered_width / vb_width)

        self.assertGreaterEqual(
            rendered_min_font,
            11.0,
            f"Smallest mobile SVG text renders at {rendered_min_font:.2f}px in 343px container (fails below 11px)",
        )

        # Verify desktop SVG fails if not switched
        d_match = re.search(r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-desktop\b[^"\']*["\'][^>]*>(.*?)</svg>', fig, re.DOTALL)
        self.assertIsNotNone(d_match)
        desktop_svg_inner = d_match.group(0)
        d_vb_match = re.search(r'viewBox=["\']\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*["\']', desktop_svg_inner)
        d_vb_width = float(d_vb_match.group(3))
        d_font_sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', desktop_svg_inner)]
        desktop_rendered_min_font = min(d_font_sizes) * (rendered_width / d_vb_width)

        self.assertLess(
            desktop_rendered_min_font,
            11.0,
            f"Desktop SVG unexpectedly passed mobile threshold: {desktop_rendered_min_font:.2f}px",
        )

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
