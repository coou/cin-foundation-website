import re
import statistics
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


BLOG_DIR = Path(__file__).resolve().parents[1] / "content" / "blog"


class TestCommsOpenProblemsCluesRulesRepairSpec05(unittest.TestCase):
    """Verify Spec 05 dark-mode/mobile SVG parity and Base Thesis grounding for the four comms audience essays."""

    @classmethod
    def setUpClass(cls):
        cls.essays = {
            "open-problems-we-would-love-help-with": (
                (BLOG_DIR / "open-problems-we-would-love-help-with.html").read_text(encoding="utf-8"),
                "ex-open-problems-map",
            ),
            "instructions-are-clues-not-orders": (
                (BLOG_DIR / "instructions-are-clues-not-orders.html").read_text(encoding="utf-8"),
                "ex-clues-vs-orders",
            ),
            "when-an-assistant-reads-the-rules": (
                (BLOG_DIR / "when-an-assistant-reads-the-rules.html").read_text(encoding="utf-8"),
                "ex-statutory-vs-probabilistic",
            ),
            "paying-for-words-instead-of-the-repair": (
                (BLOG_DIR / "paying-for-words-instead-of-the-repair.html").read_text(encoding="utf-8"),
                "ex-verifiable-work",
            ),
        }

    def test_base_thesis_primary_source_citations_and_researcher_disclosures(self):
        """All four essays must ground researcher disclosures and footnotes in canonical Base Thesis primary sources."""
        for name, (text, _fig_id) in self.essays.items():
            self.assertIn('<aside class="for-researchers">', text, f"{name} missing researcher disclosure")
            self.assertIn('<section class="footnotes">', text, f"{name} missing footnotes section")
            for required in (
                "Balkin",
                "UC Davis Law Review",
                "Friston",
                "Dennis",
                "C2PA",
                "SCITT",
                "Ostrom",
                "10.1098/rsif.2013.0475",
                "10.1145/365230.365252",
                "10.1017/CBO9780511807763",
            ):
                self.assertIn(required, text, f"{name} missing Base Thesis primary source {required}")

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens, dual desktop/mobile SVGs, and font-size >= 11px."""
        for name, (text, fig_id) in self.essays.items():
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

    def test_plain_language_and_humanizer_invariants(self):
        """All four essays must maintain median sentence <= 22 words, max <= 35 words, zero callout boxes, and zero em-dashes in body prose."""
        for name, (text, _fig_id) in self.essays.items():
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
