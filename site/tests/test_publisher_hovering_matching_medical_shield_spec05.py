#!/usr/bin/env python3
"""Unit tests for Spec 05 dark-mode SVG parity and Base Thesis grounding across:
- site/content/blog/between-hovering-and-blind-trust.html
- site/content/blog/how-a-need-finds-an-answer.html
- site/content/blog/reading-the-fine-print-on-a-medical-bill.html
- site/content/blog/why-your-shopping-assistant-needs-a-bargaining-shield.html
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = Path(__file__).resolve().parents[1]
BLOG_DIR = SITE_DIR / "content" / "blog"


class TestPublisherHoveringMatchingMedicalShieldSpec05(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hovering_text = (BLOG_DIR / "between-hovering-and-blind-trust.html").read_text(encoding="utf-8")
        cls.need_text = (BLOG_DIR / "how-a-need-finds-an-answer.html").read_text(encoding="utf-8")
        cls.medical_text = (BLOG_DIR / "reading-the-fine-print-on-a-medical-bill.html").read_text(encoding="utf-8")
        cls.shield_text = (BLOG_DIR / "why-your-shopping-assistant-needs-a-bargaining-shield.html").read_text(encoding="utf-8")

    def test_base_thesis_foundations_in_researcher_asides_and_footnotes(self):
        """All four essays must ground their technical mechanisms in Base Thesis primary sources."""
        for name, text in (
            ("between-hovering-and-blind-trust", self.hovering_text),
            ("how-a-need-finds-an-answer", self.need_text),
            ("reading-the-fine-print-on-a-medical-bill", self.medical_text),
            ("why-your-shopping-assistant-needs-a-bargaining-shield", self.shield_text),
        ):
            self.assertIn("Balkin", text, f"{name} missing Balkin information fiduciary reference")
            self.assertIn("Friston", text, f"{name} missing Friston Markov blanket reference")
            self.assertIn("https://doi.org/10.1098/rsif.2013.0475", text, f"{name} missing Friston 2013 DOI")
            self.assertIn(
                "https://lawreview.law.ucdavis.edu/archives/49/4/information-fiduciaries-and-first-amendment",
                text,
                f"{name} missing Balkin 2016 URL",
            )

        self.assertIn("rfc9334", self.hovering_text)
        self.assertIn("rfc9943", self.hovering_text)
        self.assertIn("https://doi.org/10.1017/CBO9780511807763", self.need_text)
        self.assertIn("https://doi.org/10.1093/analys/58.1.7", self.medical_text)
        self.assertIn("https://doi.org/10.1017/CBO9780511807763", self.shield_text)

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens, dual desktop/mobile SVGs, and font-size >= 11px."""
        cases = (
            ("between-hovering-and-blind-trust", self.hovering_text, "ex-delegation-checkpoints"),
            ("how-a-need-finds-an-answer", self.need_text, "ex-need-finds-answer"),
            ("reading-the-fine-print-on-a-medical-bill", self.medical_text, "ex-medical-bill-audit"),
            ("why-your-shopping-assistant-needs-a-bargaining-shield", self.shield_text, "ex-bargaining-shield"),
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
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{name} #{fig_id} has SVG font-size={fs} < 11px")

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

        # Preserve progressive enhancement hooks in reading-the-fine-print-on-a-medical-bill
        for hook_id in ("ex-bill-toggle", "ex-bill-status", "ex-bill-code-row", "ex-bill-audit-row"):
            self.assertIn(f'id="{hook_id}"', self.medical_text, f"Missing site.js hook #{hook_id} in reading-the-fine-print-on-a-medical-bill")

    def test_plain_language_and_humanizer_invariants(self):
        """All four essays must maintain median sentence <= 22 words, max <= 35 words, zero callout boxes, and zero em-dashes in body prose."""
        for name, text in (
            ("between-hovering-and-blind-trust", self.hovering_text),
            ("how-a-need-finds-an-answer", self.need_text),
            ("reading-the-fine-print-on-a-medical-bill", self.medical_text),
            ("why-your-shopping-assistant-needs-a-bargaining-shield", self.shield_text),
        ):
            self.assertNotIn('<div class="callout">', text, f"{name} still contains a callout box")
            body = text.split("---\n", 2)[2]
            clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()

            self.assertNotIn("—", clean_text, f"{name} contains em-dash in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{name} median sentence length > 22")
            self.assertLessEqual(max(counts), 35, f"{name} max sentence length > 35")


if __name__ == "__main__":
    unittest.main()
