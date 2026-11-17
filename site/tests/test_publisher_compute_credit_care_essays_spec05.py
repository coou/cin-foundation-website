#!/usr/bin/env python3
"""Deterministic verification suite for public-compute, shared-ownership, counterfactual-credit,
and deliberative-care essays and inline SVG explainers:
- site/content/blog/public-computing-explained.html (#ex-public-computing-layers)
- site/content/blog/who-should-own-intelligence.html (#ex-public-compute)
- site/content/blog/giving-credit-when-many-hands-build.html (#ex-counterfactual-credit)
- site/content/blog/hearing-care-not-just-volume.html (#ex-care-vs-volume)
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content" / "blog"


class PublisherComputeCreditCareEssaysSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.compute_path = CONTENT_DIR / "public-computing-explained.html"
        cls.ownership_path = CONTENT_DIR / "who-should-own-intelligence.html"
        cls.credit_path = CONTENT_DIR / "giving-credit-when-many-hands-build.html"
        cls.care_path = CONTENT_DIR / "hearing-care-not-just-volume.html"

        cls.compute_text = cls.compute_path.read_text(encoding="utf-8")
        cls.ownership_text = cls.ownership_path.read_text(encoding="utf-8")
        cls.credit_text = cls.credit_path.read_text(encoding="utf-8")
        cls.care_text = cls.care_path.read_text(encoding="utf-8")

    def test_no_callout_boxes_mmct_or_leaked_internal_labels(self):
        """None of the four essays may use <div class='callout'>, boxed border-radius, MMCT acronyms, or leak internal labels."""
        for name, text in (
            ("public-computing-explained", self.compute_text),
            ("who-should-own-intelligence", self.ownership_text),
            ("giving-credit-when-many-hands-build", self.credit_text),
            ("hearing-care-not-just-volume", self.care_text),
        ):
            self.assertNotIn('<div class="callout">', text, f"{name} contains forbidden <div class='callout'>")
            self.assertNotIn("border-radius: 20px", text, f"{name} contains legacy boxed border-radius: 20px")
            self.assertNotIn("border-radius: 18px", text, f"{name} contains legacy boxed border-radius: 18px")
            self.assertNotIn("MMCT", text, f"{name} contains forbidden MMCT acronym")
            for forbidden in ("Embodied Markov-Blanket Sensorium", "Mutualistic Neuro-Symbiont", "Base Thesis"):
                self.assertNotIn(forbidden, text, f"{name} contains leaked internal label {forbidden}")

    def test_base_thesis_foundations_in_researcher_disclosures(self):
        """All four essays must ground their researcher disclosures and footnotes in canonical Base Thesis sources."""
        for c in (
            "https://arxiv.org/abs/2405.21015",
            "https://doi.org/10.1098/rsif.2013.0475",
            "Information Fiduciaries and the First Amendment",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "https://doi.org/10.1017/CBO9780511807763",
            "employeeinvestme0000meid",
        ):
            self.assertIn(c, self.compute_text, f"public-computing-explained missing {c}")

        for c in (
            "https://doi.org/10.1017/CBO9780511807763",
            "employeeinvestme0000meid",
            "Information Fiduciaries and the First Amendment",
            "https://doi.org/10.1098/rsif.2013.0475",
            "https://doi.org/10.1093/analys/58.1.7",
        ):
            self.assertIn(c, self.ownership_text, f"who-should-own-intelligence missing {c}")

        for c in (
            "https://doi.org/10.1098/rsif.2013.0475",
            "Information Fiduciaries and the First Amendment",
            "https://doi.org/10.1017/CBO9780511807763",
            "employeeinvestme0000meid",
        ):
            self.assertIn(c, self.credit_text, f"giving-credit-when-many-hands-build missing {c}")

        for c in (
            "https://doi.org/10.1017/CBO9780511807763",
            "https://doi.org/10.3389/fpsyg.2019.02688",
            "https://doi.org/10.1098/rsif.2013.0475",
            "Information Fiduciaries and the First Amendment",
        ):
            self.assertIn(c, self.care_text, f"hearing-care-not-just-volume missing {c}")

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens, dual desktop/mobile SVGs with role='img', and font-size >= 11px."""
        cases = (
            ("public-computing-explained", self.compute_text, "ex-public-computing-layers"),
            ("who-should-own-intelligence", self.ownership_text, "ex-public-compute"),
            ("giving-credit-when-many-hands-build", self.credit_text, "ex-counterfactual-credit"),
            ("hearing-care-not-just-volume", self.care_text, "ex-care-vs-volume"),
        )
        for name, text, fig_id in cases:
            fig_match = re.search(rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>', text, re.DOTALL)
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {name}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content, f"{name} #{fig_id} missing dark-mode media query")
            self.assertIn("#8FD4B6", fig_content, f"{name} #{fig_id} missing #8FD4B6 sage dark-mode token")
            self.assertIn("#F09D82", fig_content, f"{name} #{fig_id} missing #F09D82 clay dark-mode token")

            svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{name} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img", f"{name} #{fig_id} SVG must have role='img'")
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

    def test_plain_language_and_humanizer_invariants(self):
        """All four essays must maintain median sentence <= 22 words, max <= 35 words, and zero em-dashes in body prose."""
        for name, text in (
            ("public-computing-explained", self.compute_text),
            ("who-should-own-intelligence", self.ownership_text),
            ("giving-credit-when-many-hands-build", self.credit_text),
            ("hearing-care-not-just-volume", self.care_text),
        ):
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
