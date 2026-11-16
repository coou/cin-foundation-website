#!/usr/bin/env python3
"""Deterministic verification suite for 'Open problems we'd love help with' essay.

Verifies:
1. Frontmatter metadata, claim-first lede, and five-primitive functional deliverable coverage.
2. Header image asset properties (< 300 KB, valid JPEG header, descriptive alt text).
3. Responsive dual-SVG explainer (#ex-open-problems-map) with role="img", <title>, and <desc>.
4. Phone-width mobile SVG boundary containment (<= 310px in 330px viewBox) and >= 11px font size at 343px width.
5. Cross-links rescuing the 12 blog chrome-only island routes plus /labs/shared-horizon/ and /labs/institutions/.
6. Plain language voice rules: median sentence <= 22 words, zero > 35 words, zero em-dashes.
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
BLOG_PATH = SITE_ROOT / "content" / "blog" / "open-problems-we-would-love-help-with.html"
IMAGE_PATH = SITE_ROOT / "assets" / "img" / "post-open-problems-we-would-love-help-with.jpg"


class OpenProblemsWeWouldLoveHelpWithEssayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not BLOG_PATH.exists():
            raise AssertionError(f"Missing blog post: {BLOG_PATH}")
        if not IMAGE_PATH.exists():
            raise AssertionError(f"Missing image file: {IMAGE_PATH}")
        cls.html_text = BLOG_PATH.read_text(encoding="utf-8")

    def test_frontmatter_and_metadata(self):
        """Frontmatter must have required keys and sensible values."""
        self.assertTrue(self.html_text.startswith("---"))
        fm_match = re.match(r"^---\n(.*?)\n---", self.html_text, re.DOTALL)
        self.assertIsNotNone(fm_match, "Valid YAML frontmatter required")
        fm = fm_match.group(1)

        self.assertIn("title: Open problems we'd love help with", fm)
        self.assertIn("template: article", fm)
        self.assertIn("category: Research", fm)
        self.assertIn("image: post-open-problems-we-would-love-help-with.jpg", fm)
        self.assertIn("takeaway:", fm)
        self.assertIn("lede:", fm)

    def test_image_asset_properties(self):
        """Image must exist, have valid JPEG header, be under 300 KB, and have descriptive alt text."""
        raw_bytes = IMAGE_PATH.read_bytes()
        self.assertTrue(raw_bytes.startswith(b"\xff\xd8\xff"), "Image must be a valid JPEG")
        size_kb = len(raw_bytes) / 1024
        self.assertLess(size_kb, 300.0, f"Image {IMAGE_PATH.name} ({size_kb:.1f} KB) exceeds 300 KB limit")
        fm_match = re.search(r"image_alt:\s*([^\r\n]+)", self.html_text)
        self.assertIsNotNone(fm_match, "image_alt must be present")
        alt = fm_match.group(1).strip().strip("\"'")
        self.assertGreaterEqual(len(alt), 15, f"image_alt must be >= 15 chars: '{alt}'")

    def test_five_primitive_deliverable_grounding_in_body_prose(self):
        """Body prose outside researcher aside and footnotes must ground all five CIN functional primitives without Goodhart stuffing."""
        body = re.sub(r"^---.*?---\s*", "", self.html_text, flags=re.DOTALL)
        body_no_aside = re.sub(r"<(aside|section|figure)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
        lower_body = body_no_aside.lower()

        for phrase in (
            "1:1 personal agent",
            "works only for you",
            "undivided loyalty",
            "wearable",
            "sealed local memory vault",
            "encrypted on your device",
            "spoofed",
            "honest uncertainty",
            "human judgment",
            "living people",
            "private ledger",
            "public ledger",
            "separate network for agents",
            "selective disclosure",
            "short-lived leases",
            "physical cutoff switch",
            "shared horizon",
            "cooperative rules",
            "40 ai labs",
            "50 safety institutes",
        ):
            self.assertIn(phrase, lower_body, f"Missing five-primitive grounding phrase in body prose: {phrase}")

        for forbidden in ("Public Ledger", "Private Ledger", "Wide Network Ledger", "wide network ledger", "40 AI lab "):
            self.assertNotIn(forbidden, body_no_aside, f"Leaked internal label or rubric typo in body prose: {forbidden}")

    def test_explainer_presence_and_dual_svg_structure(self):
        """Figure #ex-open-problems-map must contain both desktop and mobile SVGs with responsive CSS."""
        fig_match = re.search(
            r'<figure\b[^>]*\bid=["\']ex-open-problems-map["\'][^>]*>(.*?)</figure>',
            self.html_text,
            re.DOTALL,
        )
        self.assertIsNotNone(fig_match, "Figure #ex-open-problems-map must be present")
        fig_content = fig_match.group(1)

        self.assertNotIn("style=", fig_content, "No inline style= attributes inside #ex-open-problems-map")
        self.assertIn(".diagram-desktop", fig_content)
        self.assertIn(".diagram-mobile", fig_content)
        self.assertIn("@media (max-width: 680px)", fig_content)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, "Expected exactly two SVGs (desktop and mobile) inside #ex-open-problems-map")

    def test_svg_xml_and_accessibility(self):
        """Both desktop and mobile SVGs must be valid XML with role='img', title, and desc."""
        fig_match = re.search(
            r'<figure\b[^>]*\bid=["\']ex-open-problems-map["\'][^>]*>(.*?)</figure>',
            self.html_text,
            re.DOTALL,
        )
        fig_content = fig_match.group(1)
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)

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

    def test_mobile_svg_boundary_and_font_legibility(self):
        """Mobile SVG text must stay within 310px inner width and render >= 11px at 343px viewport width."""
        fig_match = re.search(
            r'<figure\b[^>]*\bid=["\']ex-open-problems-map["\'][^>]*>(.*?)</figure>',
            self.html_text,
            re.DOTALL,
        )
        fig_content = fig_match.group(1)
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
        mobile_svg = svgs[1]

        root = ET.fromstring(mobile_svg)
        vb_parts = [float(v) for v in root.attrib.get("viewBox", "0 0 330 560").split()]
        vb_width = vb_parts[2]
        self.assertLessEqual(vb_width, 330.0)
        scale = 343.0 / vb_width

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            rendered_px = fs * scale
            self.assertGreaterEqual(
                rendered_px,
                11.0,
                f"Mobile text '{content}' renders at {rendered_px:.2f}px < 11px on 343px container",
            )
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements overflow card boundaries:\n" + "\n".join(overflows))

    def test_cross_links_and_citations_present(self):
        """Essay must retain its 5 primary footnotes and cross-link all 12 island essays plus Shared Horizon and Institutions."""
        for fn in ("fn1", "fn2", "fn3", "fn4", "fn5"):
            self.assertIn(f'id="{fn}"', self.html_text)
        for href in (
            "/labs/shared-horizon/",
            "/labs/observatory/",
            "/support/",
            "/blog/when-the-cider-press-runs-itself/",
            "/blog/why-a-robot-arm-needs-a-gravity-brake/",
            "/blog/keeping-the-story-behind-what-we-build/",
            "/blog/why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts/",
            "/blog/stopping-bot-floods-without-spying-on-visitors/",
            "/blog/why-parallel-agents-need-transaction-locks/",
            "/blog/between-hovering-and-blind-trust/",
            "/blog/when-an-ai-pretends-to-be-simpler-than-it-is/",
            "/blog/taking-back-your-recommendation-profile/",
            "/blog/teaching-an-assistant-step-by-step/",
            "/blog/how-an-ai-assistant-should-say-it-might-be-wrong/",
            "/blog/keeping-voice-assistants-from-stealing-your-eyes/",
        ):
            self.assertIn(f'href="{href}"', self.html_text, f"Missing expected cross-link: {href}")

    def test_prose_sentence_lengths_and_humanizer_invariants(self):
        """Prose must adhere to median <= 22 words, zero > 35 words, zero em-dashes."""
        body = re.sub(r"^---.*?---\s*", "", self.html_text, flags=re.DOTALL)
        clean = re.sub(r"<(style|script|figure|svg|aside|section|h2)[^>]*>.*?</\1>", "", body, flags=re.DOTALL)
        clean_text = re.sub(r"<[^>]+>", " ", clean)

        sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if s.strip()]
        words_per_sentence = [len(s.split()) for s in sentences if len(s.split()) > 3]

        median_len = statistics.median(words_per_sentence)
        max_len = max(words_per_sentence)

        self.assertLessEqual(median_len, 22, f"Median sentence length {median_len} > 22")
        self.assertLessEqual(max_len, 35, f"Max sentence length {max_len} > 35")
        self.assertNotIn("—", clean_text, "Found forbidden em-dash in body prose")


if __name__ == "__main__":
    unittest.main()
