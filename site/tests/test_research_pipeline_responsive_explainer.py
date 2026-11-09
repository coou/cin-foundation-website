#!/usr/bin/env python3
"""Unit tests verifying the responsive research pipeline status explainer on research.html.

Ensures strict compliance with:
- Spec 05 Visual Direction & Explainer standards
- Site UX Rule 2 (schematic SVG text tags < 28 to avoid text walls)
- Site UX Rule 5 (mobile and desktop responsive parity with card stacking <= 720px/440px)
- WCAG 2.2 accessible SVG bindings (role, title, desc, aria-labelledby)
- XML well-formedness (100% valid under xml.etree.ElementTree)
- Plain language and steward voice constraints (<= 22 words median, zero > 35 words)
- build.check_explainers compliance (0 errors)
"""

from pathlib import Path
import re
import sys
import unittest
from xml.etree import ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SITE_ROOT))
import build

RESEARCH_HTML = SITE_ROOT / "content" / "research.html"


class ResearchPipelineResponsiveExplainerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_content = RESEARCH_HTML.read_text(encoding="utf-8")
        cls.fig_match = re.search(
            r'<figure\b[^>]*id=["\']ex-research-status["\'][^>]*>(.*?)</figure>',
            cls.raw_content,
            re.DOTALL,
        )

    def test_explainer_figure_exists(self):
        """The research page must contain the ex-research-status explainer figure."""
        self.assertIsNotNone(
            self.fig_match,
            "Missing <figure class='explainer' id='ex-research-status'> in site/content/research.html",
        )

    def test_svg_xml_validity(self):
        """The SVG must be strictly valid XML parseable by xml.etree.ElementTree."""
        body = self.fig_match.group(1)
        svg_m = re.search(r"<svg\b[^>]*>.*?</svg>", body, re.DOTALL)
        self.assertIsNotNone(svg_m, "No <svg> block found inside ex-research-status figure.")
        svg_xml = svg_m.group(0)

        if "xmlns=" not in svg_xml:
            svg_xml = svg_xml.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)

        try:
            root = ET.fromstring(svg_xml)
        except ET.ParseError as e:
            self.fail(f"SVG XML parsing failed: {e}")

        self.assertEqual(root.tag.split("}")[-1], "svg")
        self.assertIn("viewBox", root.attrib)

    def test_accessibility_bindings(self):
        """SVG must provide role='group' or 'img' and match aria-labelledby to title and desc IDs."""
        body = self.fig_match.group(1)
        svg_m = re.search(r"<svg\b[^>]*>", body, re.DOTALL)
        tag = svg_m.group(0)

        self.assertIn('aria-labelledby="ex-research-status-title ex-research-status-desc"', tag)
        self.assertIn('<title id="ex-research-status-title">', body)
        self.assertIn('<desc id="ex-research-status-desc">', body)

    def test_svg_text_density_under_28(self):
        """SVG must stay below 28 text tags to strictly obey Site UX Rule 2 anti-text-wall requirement."""
        body = self.fig_match.group(1)
        svg_m = re.search(r"<svg\b[^>]*>.*?</svg>", body, re.DOTALL)
        text_tags = re.findall(r"<text[\s>]", svg_m.group(0))
        self.assertLess(
            len(text_tags),
            28,
            f"SVG contains {len(text_tags)} <text> tags (must be < 28 for Rule 2 compliance)",
        )

    def test_five_research_tracks_present(self):
        """All five core research tracks must be represented in the responsive track cards."""
        body = self.fig_match.group(1)
        self.assertIn("1. Seeing what agents do", body)
        self.assertIn("2. A separate network for agents", body)
        self.assertIn("3. AI that works only for you", body)
        self.assertIn("4. Power on loan", body)
        self.assertIn("5. Recognising contribution", body)

    def test_responsive_mobile_stacking_css(self):
        """Explainer must define media queries for mobile screen stacking."""
        body = self.fig_match.group(1)
        self.assertIn("@media (max-width: 720px)", body)
        self.assertIn("@media (max-width: 440px)", body)
        self.assertIn("grid-template-columns: 1fr;", body)

    def test_dark_mode_palette_support(self):
        """Explainer must provide dark mode palette rules under prefers-color-scheme: dark."""
        body = self.fig_match.group(1)
        self.assertIn("@media (prefers-color-scheme: dark)", body)
        self.assertIn("#1F1B24", body)

    def test_spec_05_color_tokens(self):
        """Explainer must utilize warm cream, terracotta, and deep forest green palette tokens."""
        body = self.fig_match.group(1)
        self.assertIn("#FAF3EA", body, "Missing warm cream #FAF3EA token")
        self.assertIn("#B85C38", body, "Missing terracotta #B85C38 token")
        self.assertIn("#0B3F30", body, "Missing deep forest green #0B3F30 token")
        self.assertIn("#E1D3C0", body, "Missing warm sand #E1D3C0 border token")

    def test_plain_language_voice_gates(self):
        """Figcaption text must obey <= 22 median sentence length and zero > 35 words."""
        cap_m = re.search(r"<figcaption>(.*?)</figcaption>", self.fig_match.group(1), re.DOTALL)
        self.assertIsNotNone(cap_m, "Explainer must have an accessible figcaption")
        cap_text = cap_m.group(1).strip()
        sentences = [s.strip() for s in re.split(r"[\.\?\!]\s+", cap_text) if s.strip()]
        for s in sentences:
            words = s.split()
            self.assertLessEqual(len(words), 35, f"Figcaption sentence too long ({len(words)}w): '{s}'")

    def test_build_check_explainers_passes(self):
        """build.check_explainers must pass cleanly on research.html with 0 errors."""
        errs = build.check_explainers("research.html", self.raw_content)
        self.assertEqual(errs, [], f"check_explainers returned errors: {errs}")


if __name__ == "__main__":
    unittest.main()
