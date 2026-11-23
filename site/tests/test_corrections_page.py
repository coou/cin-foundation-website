#!/usr/bin/env python3
"""Deterministic verification suite for the Public Corrections and Errata page.

Verifies:
1. Page metadata, lede, takeaway, and frontmatter invariants.
2. Responsive dual-SVG explainer (#ex-corrections-lifecycle) with role="img", <title>, and <desc>.
3. Mobile SVG font-size floor (all text elements >= 11px) and boundary containment.
4. Valid XML structure for both desktop and mobile vector graphics.
5. Voice and plain language rules: median <= 22 words, zero > 35 words, zero em-dashes.
6. Scholarly citations to empirical calibration literature (Brier 1950, ForecastBench, KalshiBench, Hoarau).
7. Steward gate invariants: zero internal ticket IDs, token promises, or speculative claims.
"""

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_PATH = SITE_ROOT / "content" / "corrections.html"


class PublicCorrectionsPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assertTrue(CONTENT_PATH.exists(), f"Missing content file: {CONTENT_PATH}")
        cls.html_text = CONTENT_PATH.read_text(encoding="utf-8")

    def test_frontmatter_invariants(self):
        """Frontmatter must have required keys, clear lede, and proper section metadata."""
        self.assertTrue(self.html_text.startswith("---"))
        fm_match = re.match(r"^---\n(.*?)\n---", self.html_text, re.DOTALL)
        self.assertIsNotNone(fm_match, "Frontmatter not found or improperly formatted.")
        fm_text = fm_match.group(1)

        required_keys = ["title", "heading", "eyebrow", "description", "reader", "takeaway", "template", "section", "lede"]
        for key in required_keys:
            self.assertTrue(re.search(rf"^{key}:", fm_text, re.MULTILINE), f"Missing required frontmatter key: '{key}'")

        self.assertIn("section: about", fm_text)
        self.assertIn("template: page", fm_text)

    def test_explainer_presence_and_structure(self):
        """Figure #ex-corrections-lifecycle must contain both desktop and mobile SVGs with responsive CSS."""
        fig_match = re.search(r'<figure\b[^>]*\bid=["\']ex-corrections-lifecycle["\'][^>]*>(.*?)</figure>', self.html_text, re.DOTALL)
        self.assertIsNotNone(fig_match, "Missing figure with id='ex-corrections-lifecycle'")
        fig_content = fig_match.group(1)

        self.assertIn(".ex-desktop", fig_content)
        self.assertIn(".ex-mobile", fig_content)
        self.assertIn("@media (max-width: 640px)", fig_content)

        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, f"Expected 2 SVGs (desktop and mobile), found {len(svgs)}")

        desktop_classes = ET.fromstring(svgs[0]).attrib.get("class", "").split()
        mobile_classes = ET.fromstring(svgs[1]).attrib.get("class", "").split()
        self.assertIn("ex-desktop", desktop_classes)
        self.assertIn("ex-mobile", mobile_classes)

    def test_svg_xml_and_accessibility(self):
        """Both desktop and mobile SVGs must be well-formed XML with role='img' and accessible labels."""
        fig_match = re.search(r'<figure\b[^>]*\bid=["\']ex-corrections-lifecycle["\'][^>]*>(.*?)</figure>', self.html_text, re.DOTALL)
        fig_content = fig_match.group(1)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)

        for i, svg in enumerate(svgs):
            label = "desktop" if i == 0 else "mobile"
            try:
                root = ET.fromstring(svg)
            except ET.ParseError as e:
                self.fail(f"Invalid XML in {label} SVG: {e}")

            self.assertEqual(root.attrib.get("role"), "img", f"{label} SVG must have role='img'")
            title_el = root.find("{http://www.w3.org/2000/svg}title") or root.find("title")
            desc_el = root.find("{http://www.w3.org/2000/svg}desc") or root.find("desc")
            self.assertIsNotNone(title_el, f"{label} SVG must contain a <title> element")
            self.assertIsNotNone(desc_el, f"{label} SVG must contain a <desc> element")

    def test_mobile_svg_minimum_font_size(self):
        """All text elements in the mobile SVG must be at least 11px for small-screen readability."""
        fig_match = re.search(r'<figure\b[^>]*\bid=["\']ex-corrections-lifecycle["\'][^>]*>(.*?)</figure>', self.html_text, re.DOTALL)
        fig_content = fig_match.group(1)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
        mobile_svg = svgs[1]
        root = ET.fromstring(mobile_svg)

        small_texts = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            fs = float(text_el.attrib.get("font-size", "11"))
            if fs < 11.0:
                small_texts.append(f"'{content}' has font-size={fs} < 11px")

        self.assertEqual(small_texts, [], "Found mobile text elements below 11px:\n" + "\n".join(small_texts))

    def test_mobile_svg_boundary_containment(self):
        """Mobile SVG viewBox must be 330px wide and text elements must stay within card margins."""
        fig_match = re.search(r'<figure\b[^>]*\bid=["\']ex-corrections-lifecycle["\'][^>]*>(.*?)</figure>', self.html_text, re.DOTALL)
        fig_content = fig_match.group(1)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
        mobile_svg = svgs[1]
        root = ET.fromstring(mobile_svg)

        viewbox = root.attrib.get("viewBox", "")
        self.assertTrue(viewbox.startswith("0 0 330"), f"Mobile SVG viewBox should start with '0 0 330', got '{viewbox}'")

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            anchor = text_el.attrib.get("text-anchor", "start")
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            est_width = len(content) * (fs * 0.58)

            if anchor == "middle":
                left = x - (est_width / 2)
                right = x + (est_width / 2)
            elif anchor == "end":
                left = x - est_width
                right = x
            else:
                left = x
                right = x + est_width

            if left < 5 or right > 325:
                overflows.append(f"'{content}' (anchor={anchor}, x={x}) estimated [{left:.1f}, {right:.1f}] overflows bounds [5, 325]")

        self.assertEqual(overflows, [], "Mobile SVG text elements overflow card boundaries:\n" + "\n".join(overflows))

    def test_prose_sentence_lengths_and_humanizer_invariants(self):
        """Prose must adhere to median <= 22 words, zero > 35 words, zero em-dashes."""
        body = re.sub(r"^---.*?---\s*", "", self.html_text, flags=re.DOTALL)
        body = re.sub(r"<aside.*?</aside>", "", body, flags=re.DOTALL)
        body = re.sub(r'<section class=["\']footnotes["\'].*?</section>', "", body, flags=re.DOTALL)
        body = re.sub(r"<style.*?</style>", "", body, flags=re.DOTALL)
        body = re.sub(r"<svg.*?</svg>", "", body, flags=re.DOTALL)
        body = re.sub(r"<[^>]+>", " ", body)

        self.assertNotIn("—", body, "Em-dashes are forbidden in prose per humanizer rules.")

        sentences = [s.strip() for s in re.split(r"[\.\?\!]\s+", body) if s.strip()]
        self.assertTrue(len(sentences) >= 15, f"Expected substantive page prose, found {len(sentences)} sentences.")

        lengths = [len(s.split()) for s in sentences]
        median_len = sorted(lengths)[len(lengths) // 2]
        self.assertLessEqual(median_len, 22, f"Median sentence length {median_len} exceeds 22-word bound.")

        long_sentences = [f"({l} words) {s}" for l, s in zip(lengths, sentences) if l > 35]
        self.assertEqual(long_sentences, [], "Found sentences longer than 35 words:\n" + "\n".join(long_sentences))

    def test_scholarly_citations_intact(self):
        """Scholarly citations for epistemic calibration and proper scoring rules must remain intact."""
        self.assertIn("1520-0493(1950)078", self.html_text)  # Brier 1950 DOI
        self.assertIn("2409.19839", self.html_text)  # ForecastBench
        self.assertIn("2606.10777", self.html_text)  # Epistemic calibration Hoarau
        self.assertIn("2512.16030", self.html_text)  # KalshiBench

    def test_steward_gate_no_forbidden_strings(self):
        """No internal ticket IDs, speculative tokens, or savings promises."""
        self.assertNotRegex(self.html_text, r"\b[D|L]-\d{3,5}\b")
        self.assertNotRegex(self.html_text, r"\bMMCT\b")
        self.assertNotIn("guaranteed return", self.html_text.lower())
        self.assertNotIn("token reward", self.html_text.lower())


if __name__ == "__main__":
    unittest.main()
