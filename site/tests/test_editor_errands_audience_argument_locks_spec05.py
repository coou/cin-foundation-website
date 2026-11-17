#!/usr/bin/env python3
"""Deterministic verification suite for Editor (D-1881) claim-first prose, Spec 05 dark-mode SVG parity, and Base Thesis foundations.

Covers:
1. /blog/how-long-errands-stay-on-track/ (#ex-errand-checkpoints)
2. /blog/why-an-assistant-needs-an-audience-boundary/ (#ex-audience-boundary)
3. /blog/why-civic-deliberation-needs-an-argument-map/ (#ex-argument-map)
4. /blog/why-parallel-agents-need-transaction-locks/ (#ex-transaction-locks)
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = Path(__file__).resolve().parent.parent
BLOG_DIR = SITE_DIR / "content" / "blog"


class TestEditorErrandsAudienceArgumentLocksSpec05(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.errands_text = (BLOG_DIR / "how-long-errands-stay-on-track.html").read_text(encoding="utf-8")
        cls.audience_text = (BLOG_DIR / "why-an-assistant-needs-an-audience-boundary.html").read_text(encoding="utf-8")
        cls.argument_text = (BLOG_DIR / "why-civic-deliberation-needs-an-argument-map.html").read_text(encoding="utf-8")
        cls.locks_text = (BLOG_DIR / "why-parallel-agents-need-transaction-locks.html").read_text(encoding="utf-8")

    def test_base_thesis_primary_source_citations_and_researcher_disclosures(self):
        """All four essays must ground researcher disclosures and footnotes in canonical Base Thesis primary sources."""
        for name, text in (
            ("how-long-errands-stay-on-track", self.errands_text),
            ("why-an-assistant-needs-an-audience-boundary", self.audience_text),
            ("why-civic-deliberation-needs-an-argument-map", self.argument_text),
            ("why-parallel-agents-need-transaction-locks", self.locks_text),
        ):
            self.assertIn('<aside class="for-researchers">', text, f"{name} missing researcher disclosure")
            self.assertIn("https://ssrn.com/abstract=2709580", text, f"{name} missing Balkin (2016) fiduciary citation")
            self.assertIn("https://www.rfc-editor.org/rfc/rfc9943", text, f"{name} missing IETF SCITT RFC 9943 citation")
            self.assertIn("https://doi.org/10.1098/rsif.2013.0475", text, f"{name} missing Friston (2013) Markov blanket citation")
            self.assertIn("/labs/shared-horizon/", text, f"{name} missing Shared Horizon lab cross-link")

        self.assertIn("https://doi.org/10.1145/365230.365252", self.errands_text)
        self.assertIn("https://doi.org/10.1145/365230.365252", self.audience_text)
        self.assertIn("https://doi.org/10.1017/CBO9780511807763", self.argument_text)
        self.assertIn("https://doi.org/10.1145/365230.365252", self.locks_text)
        self.assertIn("https://doi.org/10.1017/CBO9780511807763", self.locks_text)

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens, dual desktop/mobile SVGs, and font-size >= 11px."""
        cases = (
            ("how-long-errands-stay-on-track", self.errands_text, "ex-errand-checkpoints"),
            ("why-an-assistant-needs-an-audience-boundary", self.audience_text, "ex-audience-boundary"),
            ("why-civic-deliberation-needs-an-argument-map", self.argument_text, "ex-argument-map"),
            ("why-parallel-agents-need-transaction-locks", self.locks_text, "ex-transaction-locks"),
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

    def test_plain_language_claim_first_and_humanizer_invariants(self):
        """All four essays must maintain median sentence <= 20 words, max <= 35 words, zero callout boxes, and zero em-dashes in body prose."""
        for name, text in (
            ("how-long-errands-stay-on-track", self.errands_text),
            ("why-an-assistant-needs-an-audience-boundary", self.audience_text),
            ("why-civic-deliberation-needs-an-argument-map", self.argument_text),
            ("why-parallel-agents-need-transaction-locks", self.locks_text),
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
            self.assertLessEqual(statistics.median(counts), 20.0, f"{name} median sentence length > 20")
            self.assertLessEqual(max(counts), 35, f"{name} max sentence length > 35")


if __name__ == "__main__":
    unittest.main()
