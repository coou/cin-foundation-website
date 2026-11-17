"""Tests for public guide readability, responsive mobile SVG explainer, and citation grounding in everyone.html."""

import os
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE_ROOT = HERE.parent
EVERYONE_HTML = SITE_ROOT / "content" / "get-involved" / "everyone.html"


class TestEveryoneGuideReadabilityAndMobileSvg(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not EVERYONE_HTML.is_file():
            raise FileNotFoundError(f"Missing {EVERYONE_HTML}")
        cls.content = EVERYONE_HTML.read_text(encoding="utf-8")

    def test_everyone_guide_exists_and_loads(self):
        self.assertTrue(len(self.content) > 1000)
        self.assertIn("Six things one person or household can do this week", self.content)

    def test_desktop_and_mobile_svg_presence_and_accessibility(self):
        """Explainer must contain both desktop and mobile SVGs with accessible titles and descriptions."""
        match = re.search(r'<figure class="explainer" id="ex-everyday-checks">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match, "Missing #ex-everyday-checks explainer figure")
        fig = match.group(0)

        # Desktop SVG
        self.assertIn('class="diagram-desktop"', fig)
        self.assertIn('viewBox="0 0 680 340"', fig)
        self.assertIn('aria-labelledby="ex-everyday-checks-title ex-everyday-checks-desc"', fig)
        self.assertIn('<title id="ex-everyday-checks-title">', fig)
        self.assertIn('<desc id="ex-everyday-checks-desc">', fig)

        # Mobile SVG
        self.assertIn('class="diagram-mobile"', fig)
        self.assertIn('viewBox="0 0 330 570"', fig)
        self.assertIn('aria-labelledby="ex-everyday-checks-m-title ex-everyday-checks-m-desc"', fig)
        self.assertIn('<title id="ex-everyday-checks-m-title">', fig)
        self.assertIn('<desc id="ex-everyday-checks-m-desc">', fig)

    def test_svg_is_well_formed_xml(self):
        """All inline SVGs inside #ex-everyday-checks must be valid XML."""
        match = re.search(r'<figure class="explainer" id="ex-everyday-checks">.*?</figure>', self.content, re.DOTALL)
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
        match = re.search(r'<figure class="explainer" id="ex-everyday-checks">.*?</figure>', self.content, re.DOTALL)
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

    def test_dialogue_verification_citations_present(self):
        """Verified citations for Zheng et al. (arXiv:2611.01087), Islam et al. (arXiv:2609.22248), Naveed & Fain (arXiv:2611.16722), and Base Thesis sources must be present."""
        self.assertIn("2611.01087", self.content)
        self.assertIn("2609.22248", self.content)
        self.assertIn("2611.16722", self.content)
        self.assertIn("Chengbo Zheng", self.content)
        self.assertIn("MD Aidul Islam", self.content)
        self.assertIn("Wajiha Naveed", self.content)
        for base_src in (
            "information-fiduciaries-and-first-amendment",
            "10.1145/3176402",
            "rfc9334",
            "10.1098/rsif.2013.0475",
            "10.1145/365230.365252",
            "10.1017/CBO9780511807763",
            "employeeinvestme0000meid",
        ):
            self.assertIn(base_src, self.content, f"Missing Base Thesis source in everyone.html: {base_src}")

    def test_spec05_dark_mode_tokens_and_11px_floor_across_get_involved(self):
        """All 7 /get-involved/*.html pages must define Spec 05 #8FD4B6/#F09D82 dark-mode tokens and >= 11px SVG text."""
        match = re.search(r'<figure class="explainer" id="ex-everyday-checks">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig = match.group(0)
        for token in ("--ex-signal: #8FD4B6", "--ex-warn: #F09D82", "var(--ex-paper)", "var(--ex-slip)", "var(--ex-signal)", "var(--ex-warn)"):
            self.assertIn(token, fig)

        gi_dir = SITE_ROOT / "content" / "get-involved"
        for html_path in sorted(gi_dir.glob("*.html")):
            text = html_path.read_text(encoding="utf-8")
            self.assertIn("--ex-signal: #8FD4B6", text, f"{html_path.name} missing --ex-signal: #8FD4B6")
            self.assertIn("--ex-warn: #F09D82", text, f"{html_path.name} missing --ex-warn: #F09D82")
            font_sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', text)]
            self.assertTrue(len(font_sizes) > 0, f"{html_path.name} has no SVG font-size attributes")
            self.assertGreaterEqual(min(font_sizes), 11.0, f"{html_path.name} has SVG font-size < 11px: {min(font_sizes)}")


if __name__ == "__main__":
    unittest.main()
