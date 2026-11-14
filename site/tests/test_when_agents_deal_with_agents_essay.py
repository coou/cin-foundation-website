#!/usr/bin/env python3
"""Deterministic verification suite for 'When agents deal with agents' essay.

Verifies:
1. Essay metadata, citations, and frontmatter integrity.
2. Image asset properties (<300 KB, valid format and alt text).
3. Responsive dual-SVG explainer (#ex-agent-to-agent) with role="img", <title>, and <desc>.
4. Phone-width mobile SVG boundary containment (zero overflow beyond 315px width in 330px viewBox).
5. Plain language voice rules: median sentence <= 22 words, zero > 35 words, zero em-dashes.
6. Primary sources and empirical citations.
"""

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
BLOG_PATH = SITE_ROOT / "content" / "blog" / "when-agents-deal-with-agents.html"
IMAGE_PATH = SITE_ROOT / "assets" / "img" / "post-when-agents-deal-with-agents.jpg"


class WhenAgentsDealWithAgentsEssayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assertTrue(BLOG_PATH.exists(), f"Missing blog post: {BLOG_PATH}")
        cls.assertTrue(IMAGE_PATH.exists(), f"Missing image file: {IMAGE_PATH}")
        cls.html_text = BLOG_PATH.read_text(encoding="utf-8")

    def test_frontmatter_and_metadata(self):
        """Frontmatter must have required keys and valid values."""
        self.assertTrue(self.html_text.startswith("---"))
        fm_match = re.match(r"^---\n(.*?)\n---", self.html_text, re.DOTALL)
        self.assertIsNotNone(fm_match, "Valid YAML frontmatter required")
        fm = fm_match.group(1)

        self.assertIn("title: When agents deal with agents", fm)
        self.assertIn("template: article", fm)
        self.assertIn("category: Governing", fm)
        self.assertIn("image: post-when-agents-deal-with-agents.jpg", fm)
        self.assertIn("takeaway:", fm)

    def test_image_asset_properties(self):
        """Image must exist, be under 300 KB, and have descriptive alt text."""
        size_kb = IMAGE_PATH.stat().st_size / 1024
        self.assertLess(size_kb, 300.0, f"Image {IMAGE_PATH.name} ({size_kb:.1f} KB) exceeds 300 KB limit")
        fm_match = re.search(r"image_alt:\s*([^\r\n]+)", self.html_text)
        self.assertIsNotNone(fm_match, "image_alt must be present")
        alt = fm_match.group(1).strip().strip("\"'")
        self.assertGreaterEqual(len(alt), 15, f"image_alt must be >= 15 chars: '{alt}'")

    def test_citations_valid(self):
        """Footnotes must reference primary empirical papers and reports."""
        self.assertIn('id="fn1"', self.html_text)
        self.assertIn('id="fn2"', self.html_text)
        self.assertIn('id="fn3"', self.html_text)
        self.assertIn('id="fn4"', self.html_text)
        self.assertIn('id="fn5"', self.html_text)
        self.assertIn("2502.14143", self.html_text)
        self.assertIn("marketevents-report.pdf", self.html_text)
        self.assertIn("10.1257/aer.20190623", self.html_text)
        self.assertIn("2302.12173", self.html_text)
        self.assertIn("2402.07510", self.html_text)

    def test_explainer_presence_and_structure(self):
        """Figure #ex-agent-to-agent must contain both desktop and mobile SVGs with responsive CSS."""
        fig_match = re.search(r'<figure\b[^>]*\bid=["\']ex-agent-to-agent["\'][^>]*>(.*?)</figure>', self.html_text, re.DOTALL)
        self.assertIsNotNone(fig_match, "Figure #ex-agent-to-agent must be present")
        fig_content = fig_match.group(1)

        self.assertIn(".diagram-desktop {", fig_content)
        self.assertIn(".diagram-mobile {", fig_content)
        self.assertIn("@media (max-width: 640px)", fig_content)

        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, "Expected exactly two SVGs (desktop and mobile) inside #ex-agent-to-agent")

    def test_svg_xml_and_accessibility(self):
        """Both desktop and mobile SVGs must be valid XML with role='img', title, and desc."""
        fig_match = re.search(r'<figure\b[^>]*\bid=["\']ex-agent-to-agent["\'][^>]*>(.*?)</figure>', self.html_text, re.DOTALL)
        fig_content = fig_match.group(1)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)

        for svg_str in svgs:
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)
            self.assertTrue(desc.text and len(desc.text.strip()) > 10)

    def test_mobile_svg_boundary_containment(self):
        """Mobile SVG text elements must not overflow 330px viewBox or 315px inner width."""
        fig_match = re.search(r'<figure\b[^>]*\bid=["\']ex-agent-to-agent["\'][^>]*>(.*?)</figure>', self.html_text, re.DOTALL)
        fig_content = fig_match.group(1)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
        mobile_svg = svgs[1]

        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 315.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 315)")

        self.assertEqual(overflows, [], "Mobile SVG text elements overflow card boundaries:\n" + "\n".join(overflows))

    def test_plain_language_voice_and_length(self):
        """Prose must adhere to voice guidelines: median sentence <= 22 words, max <= 35, zero em-dashes."""
        body = re.sub(r"^---.*?---\s*", "", self.html_text, flags=re.DOTALL)
        clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", "", body, flags=re.DOTALL)
        clean_text = re.sub(r"<[^>]+>", " ", clean)

        sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if s.strip()]
        words_per_sentence = [len(s.split()) for s in sentences if len(s.split()) > 3]

        median_len = sorted(words_per_sentence)[len(words_per_sentence) // 2]
        max_len = max(words_per_sentence)

        self.assertLessEqual(median_len, 22, f"Median sentence length {median_len} > 22")
        self.assertLessEqual(max_len, 35, f"Max sentence length {max_len} > 35")
        self.assertNotIn("—", clean_text, "Found forbidden em-dash in body prose")


if __name__ == "__main__":
    unittest.main()
