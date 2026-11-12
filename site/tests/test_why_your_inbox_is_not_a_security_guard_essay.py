#!/usr/bin/env python3
"""Deterministic verification suite for 'Why your inbox is not a security guard' essay.

Verifies:
1. Essay metadata, citations, and frontmatter integrity.
2. Image asset properties (<300 KB, valid format and alt text).
3. Responsive dual-SVG explainer (#ex-out-of-band-approval) with role="img", <title>, and <desc>.
4. Phone-width mobile SVG boundary containment (zero overflow beyond 310px width in 330px viewBox).
5. Plain language voice rules: median sentence <= 22 words, zero > 35 words, zero em-dashes.
6. Primary sources and academic citations (arXiv:2512.11147, arXiv:2610.35835, CACM 1966).
"""

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
BLOG_PATH = SITE_ROOT / "content" / "blog" / "why-your-inbox-is-not-a-security-guard.html"
IMAGE_PATH = SITE_ROOT / "assets" / "img" / "post-why-your-inbox-is-not-a-security-guard.jpg"

FORBIDDEN_WORDS = {
    "delve", "tapestry", "testament", "underscore", "showcase",
    "foster", "pivotal", "intricate", "realm", "vibrant",
    "seamless", "crucial", "landscape",
}


class WhyYourInboxIsNotASecurityGuardEssayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assertTrue(BLOG_PATH.exists(), f"Missing blog post: {BLOG_PATH}")
        cls.assertTrue(IMAGE_PATH.exists(), f"Missing image file: {IMAGE_PATH}")
        cls.html_text = BLOG_PATH.read_text(encoding="utf-8")

    def test_frontmatter_and_metadata(self):
        """Frontmatter must have required keys and sensible values."""
        self.assertTrue(self.html_text.startswith("---"))
        fm_match = re.match(r"^---\n(.*?)\n---", self.html_text, re.DOTALL)
        self.assertIsNotNone(fm_match, "Valid YAML frontmatter required")
        fm = fm_match.group(1)

        self.assertIn("title: Why your inbox is not a security guard", fm)
        self.assertIn("template: article", fm)
        self.assertIn("category: Seeing", fm)
        self.assertIn("image: post-why-your-inbox-is-not-a-security-guard.jpg", fm)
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
        """Footnotes must reference primary empirical papers and classical capability work."""
        self.assertIn('id="fn1"', self.html_text)
        self.assertIn('id="fn2"', self.html_text)
        self.assertIn('id="fn3"', self.html_text)
        self.assertIn("2512.11147", self.html_text)
        self.assertIn("2610.35835", self.html_text)
        self.assertIn("10.1145/365230.365252", self.html_text)

    def test_explainer_presence_and_structure(self):
        """Figure #ex-out-of-band-approval must contain both desktop and mobile SVGs with responsive CSS."""
        fig_match = re.search(r'<figure\b[^>]*\bid=["\']ex-out-of-band-approval["\'][^>]*>(.*?)</figure>', self.html_text, re.DOTALL)
        self.assertIsNotNone(fig_match, "Figure #ex-out-of-band-approval must be present")
        fig_content = fig_match.group(1)

        self.assertIn(".diagram-desktop {", fig_content)
        self.assertIn(".diagram-mobile {", fig_content)
        self.assertIn("@media (max-width: 640px)", fig_content)

        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, "Expected exactly two SVGs (desktop and mobile) inside #ex-out-of-band-approval")

    def test_svg_xml_and_accessibility(self):
        """Both desktop and mobile SVGs must be valid XML with role='img', title, and desc."""
        fig_match = re.search(r'<figure\b[^>]*\bid=["\']ex-out-of-band-approval["\'][^>]*>(.*?)</figure>', self.html_text, re.DOTALL)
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

    def test_mobile_svg_dimensions_and_containment(self):
        """Mobile SVG must use viewBox width 330 and contain text within card margins."""
        fig_match = re.search(r'<figure\b[^>]*\bid=["\']ex-out-of-band-approval["\'][^>]*>(.*?)</figure>', self.html_text, re.DOTALL)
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
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text overflows card boundaries:\n" + "\n".join(overflows))

    def test_voice_and_plain_language_rules(self):
        """Prose must adhere to humanizer voice rules: median <= 22, max <= 35, zero em-dashes, no stock tells."""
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

        lower_text = clean_text.lower()
        for w in FORBIDDEN_WORDS:
            self.assertNotIn(f" {w} ", f" {lower_text} ", f"Found forbidden stock word '{w}' in body prose")


if __name__ == "__main__":
    unittest.main()
