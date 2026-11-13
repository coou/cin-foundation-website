#!/usr/bin/env python3
"""Deterministic verification suite for governance and corrections SVG legibility and boundary containment.

Audits:
- site/content/about/governance.html (#ex-governance-stages)
- site/content/corrections.html (#ex-corrections-lifecycle)

Verifies:
1. Valid XML with role="img", <title>, and <desc> on both desktop and mobile SVGs.
2. Zero text overflow beyond viewBox width (330px on mobile) and inner card bounds.
3. Sentence length invariants (median <= 22 words, max <= 35 words) and zero em-dashes.
4. Clean humanizer voice (0 tells, no negative parallelism, no stock AI vocabulary).
"""

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"

STOCK_AI_WORDS = [
    "delve", "tapestry", "testament", "underscore", "showcase", "foster",
    "pivotal", "intricate", "realm", "vibrant", "seamless", "crucial",
    "landscape", "groundbreaking", "breathtaking"
]


class GovernanceCorrectionsSvgLegibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gov_path = CONTENT_DIR / "about" / "governance.html"
        cls.corr_path = CONTENT_DIR / "corrections.html"
        cls.assertTrue(cls.gov_path.exists(), f"Missing {cls.gov_path}")
        cls.assertTrue(cls.corr_path.exists(), f"Missing {cls.corr_path}")
        cls.gov_text = cls.gov_path.read_text(encoding="utf-8")
        cls.corr_text = cls.corr_path.read_text(encoding="utf-8")

    def _extract_svgs(self, html_text, figure_id):
        match = re.search(rf'<figure\b[^>]*\bid=["\']{figure_id}["\'][^>]*>(.*?)</figure>', html_text, re.DOTALL)
        self.assertIsNotNone(match, f"Figure with id '{figure_id}' not found")
        fig_content = match.group(1)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
        self.assertGreaterEqual(len(svgs), 2, f"Expected desktop and mobile SVGs in #{figure_id}")
        return svgs[0], svgs[1]

    def test_governance_stages_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in governance.html must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.gov_text, "ex-governance-stages")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)
            self.assertTrue(desc.text and len(desc.text.strip()) > 10)

    def test_corrections_lifecycle_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in corrections.html must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.corr_text, "ex-corrections-lifecycle")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)
            self.assertTrue(desc.text and len(desc.text.strip()) > 10)

    def test_governance_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in governance.html must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.gov_text, "ex-governance-stages")
        root = ET.fromstring(mobile_svg)
        self.assertEqual(root.attrib.get("viewBox"), "0 0 330 476")

        for text_el in root.iter("text"):
            anchor = text_el.attrib.get("text-anchor", "start")
            x = float(text_el.attrib.get("x", 0))
            text_content = "".join(text_el.itertext()).strip()

            if anchor == "middle":
                self.assertAlmostEqual(x, 165.0, delta=2.0, msg=f"Centered text not at x=165: '{text_content}'")
            else:
                self.assertGreaterEqual(x, 10.0, msg=f"Text x position too far left: '{text_content}'")
                self.assertLessEqual(x, 310.0, msg=f"Text x position too far right: '{text_content}'")
            self.assertLessEqual(len(text_content), 55, f"Text line exceeds width limit: '{text_content}'")

    def test_corrections_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in corrections.html must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.corr_text, "ex-corrections-lifecycle")
        root = ET.fromstring(mobile_svg)
        self.assertEqual(root.attrib.get("viewBox"), "0 0 330 476")

        for text_el in root.iter("text"):
            anchor = text_el.attrib.get("text-anchor", "start")
            x = float(text_el.attrib.get("x", 0))
            text_content = "".join(text_el.itertext()).strip()

            if anchor == "middle":
                self.assertAlmostEqual(x, 165.0, delta=2.0, msg=f"Centered text not at x=165: '{text_content}'")
            else:
                self.assertGreaterEqual(x, 10.0, msg=f"Text x position too far left: '{text_content}'")
                self.assertLessEqual(x, 310.0, msg=f"Text x position too far right: '{text_content}'")
            self.assertLessEqual(len(text_content), 55, f"Text line exceeds width limit: '{text_content}'")

    def test_steward_voice_and_humanizer_invariants(self):
        """Check sentence length, zero em-dashes, and clean humanizer voice."""
        for path, text in ((self.gov_path, self.gov_text), (self.corr_path, self.corr_text)):
            body = re.sub(r"^---.*?---\s*", "", text, flags=re.DOTALL)
            clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", "", body, flags=re.DOTALL)
            clean_text = re.sub(r"<[^>]+>", " ", clean)

            self.assertNotIn("—", clean_text, f"Em-dash forbidden in {path.name}")
            self.assertNotIn("not just", clean_text.lower(), f"Negative parallelism forbidden in {path.name}")
            self.assertNotIn("not only", clean_text.lower(), f"Negative parallelism forbidden in {path.name}")

            for word in STOCK_AI_WORDS:
                self.assertNotIn(f" {word} ", f" {clean_text.lower()} ", f"Stock AI word '{word}' forbidden in {path.name}")

            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if s.strip()]
            words_per_sentence = [len(s.split()) for s in sentences if len(s.split()) > 3]

            self.assertTrue(words_per_sentence, f"Must have sentences in {path.name}")
            median_len = sorted(words_per_sentence)[len(words_per_sentence) // 2]
            max_len = max(words_per_sentence)

            self.assertLessEqual(median_len, 22, f"Median sentence length > 22 in {path.name}: {median_len}")
            self.assertLessEqual(max_len, 35, f"Sentence > 35 words found in {path.name}: {max_len}")


if __name__ == "__main__":
    unittest.main()
