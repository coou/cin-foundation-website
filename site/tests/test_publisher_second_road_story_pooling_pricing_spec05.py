#!/usr/bin/env python3
"""Deterministic verification suite for Publisher (D-1878) Spec 05 & Base Thesis upgrades.

Covers:
1. /blog/the-internet-needs-a-second-road/ (#ex-two-roads)
2. /blog/keeping-the-story-behind-what-we-build/ (#ex-cognitive-tours)
3. /blog/pooling-orders-without-showing-your-books/ (#ex-buyer-pool)
4. /blog/why-pricing-bots-learn-not-to-compete/ (#ex-pricing-loop)
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = Path(__file__).resolve().parent.parent
BLOG_DIR = SITE_DIR / "content" / "blog"


class TestPublisherSecondRoadStoryPoolingPricingSpec05(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.second_road_text = (BLOG_DIR / "the-internet-needs-a-second-road.html").read_text(encoding="utf-8")
        cls.story_text = (BLOG_DIR / "keeping-the-story-behind-what-we-build.html").read_text(encoding="utf-8")
        cls.pooling_text = (BLOG_DIR / "pooling-orders-without-showing-your-books.html").read_text(encoding="utf-8")
        cls.pricing_text = (BLOG_DIR / "why-pricing-bots-learn-not-to-compete.html").read_text(encoding="utf-8")

    def test_base_thesis_primary_source_citations_and_researcher_disclosures(self):
        """All four essays must ground researcher disclosures and footnotes in canonical Base Thesis primary sources."""
        for name, text in (
            ("the-internet-needs-a-second-road", self.second_road_text),
            ("keeping-the-story-behind-what-we-build", self.story_text),
            ("pooling-orders-without-showing-your-books", self.pooling_text),
            ("why-pricing-bots-learn-not-to-compete", self.pricing_text),
        ):
            self.assertIn('<aside class="for-researchers">', text, f"{name} missing researcher disclosure")
            self.assertIn("https://ssrn.com/abstract=2709580", text, f"{name} missing Balkin (2016) fiduciary citation")
            self.assertIn("https://www.rfc-editor.org/rfc/rfc9943", text, f"{name} missing IETF SCITT RFC 9943 citation")
            self.assertIn("/labs/shared-horizon/", text, f"{name} missing Shared Horizon lab cross-link")

        self.assertIn("https://doi.org/10.1098/rsif.2013.0475", self.second_road_text)
        self.assertIn("https://www.rfc-editor.org/rfc/rfc9334", self.second_road_text)
        self.assertIn("https://doi.org/10.1093/analys/58.1.7", self.story_text)
        self.assertIn("https://doi.org/10.1146/annurev.psych.53.100901.135114", self.story_text)
        self.assertIn("https://doi.org/10.1017/CBO9780511807763", self.pooling_text)
        self.assertIn("https://doi.org/10.1017/CBO9780511807763", self.pricing_text)

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens, dual desktop/mobile SVGs, and font-size >= 11px."""
        cases = (
            ("the-internet-needs-a-second-road", self.second_road_text, "ex-two-roads"),
            ("keeping-the-story-behind-what-we-build", self.story_text, "ex-cognitive-tours"),
            ("pooling-orders-without-showing-your-books", self.pooling_text, "ex-buyer-pool"),
            ("why-pricing-bots-learn-not-to-compete", self.pricing_text, "ex-pricing-loop"),
        )
        for name, text, fig_id in cases:
            fig_match = re.search(rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>', text, re.DOTALL)
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {name}")
            fig_content = fig_match.group(1)

            self.assertIn("--ex-paper:", fig_content, f"{name} #{fig_id} missing --ex-paper custom property")
            self.assertIn("@media (prefers-color-scheme: dark)", fig_content, f"{name} #{fig_id} missing dark-mode media query")
            self.assertIn("#8FD4B6", fig_content, f"{name} #{fig_id} missing #8FD4B6 sage dark-mode token")
            self.assertIn("#F09D82", fig_content, f"{name} #{fig_id} missing #F09D82 clay dark-mode token")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{name} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img", f"{name} #{fig_id} SVG role must be img")
                self.assertIsNotNone(root.find("title"), f"{name} #{fig_id} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{name} #{fig_id} SVG missing <desc>")
                sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str)]
                self.assertTrue(sizes, f"{name} #{fig_id} SVG missing explicit font-size attributes")
                for fs in sizes:
                    self.assertGreaterEqual(fs, 11.0, f"{name} #{fig_id} has SVG font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            self.assertIn("330", mobile_root.attrib.get("viewBox", ""))
            for text_el in mobile_root.iter("text"):
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_width = len(content) * (fs * 0.58)
                right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{name} #{fig_id} mobile SVG text '{content}' overflows card (right_edge={right_edge:.1f})",
                )

        # Preserve progressive enhancement hooks in keeping-the-story-behind-what-we-build and pooling-orders-without-showing-your-books
        for hook_id in ("ex-tour-inspect-btn", "ex-tour-status", "ex-tour-btn-text", "ex-tour-row-1", "ex-tour-row-2", "ex-tour-row-3", "ex-tour-row-4"):
            self.assertIn(f'id="{hook_id}"', self.story_text, f"Missing site.js hook #{hook_id} in keeping-the-story-behind-what-we-build")
        for hook_id in ("ex-pool-toggle", "ex-pool-status", "ex-pool-volume", "ex-pool-privacy", "ex-pool-supplier"):
            self.assertIn(f'id="{hook_id}"', self.pooling_text, f"Missing site.js hook #{hook_id} in pooling-orders-without-showing-your-books")

    def test_plain_language_and_humanizer_invariants(self):
        """All four essays must maintain median sentence <= 22 words, max <= 35 words, zero callout boxes, and zero em-dashes in body prose."""
        for name, text in (
            ("the-internet-needs-a-second-road", self.second_road_text),
            ("keeping-the-story-behind-what-we-build", self.story_text),
            ("pooling-orders-without-showing-your-books", self.pooling_text),
            ("why-pricing-bots-learn-not-to-compete", self.pricing_text),
        ):
            self.assertNotIn('<div class="callout">', text, f"{name} still contains a callout box")
            body = text.split("---\n", 2)[2]
            clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()

            self.assertNotIn("—", clean_text, f"{name} contains em-dash in body prose")
            for forbidden in ("Base Thesis", "Markov Blanket", "Exocortex", "MMCT"):
                self.assertNotIn(forbidden, clean_text, f"{name} leaks internal label '{forbidden}' in visible prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{name} median sentence length > 22")
            self.assertLessEqual(max(counts), 35, f"{name} max sentence length > 35")


if __name__ == "__main__":
    unittest.main()
