#!/usr/bin/env python3
"""Deterministic verification suite for twins flagship essays and inline SVG explainers:
- site/content/blog/taking-back-your-recommendation-profile.html (#ex-profile-portability)
- site/content/blog/quests-not-feeds.html (#ex-quests-not-feeds)
- site/content/blog/why-practicing-without-an-assistant-protects-your-judgment.html (#ex-cognitive-autonomy)
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content" / "blog"
IMG_DIR = SITE_ROOT / "assets" / "img"


class TwinsFlagshipEssaysAndExplainersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile_path = CONTENT_DIR / "taking-back-your-recommendation-profile.html"
        cls.quests_path = CONTENT_DIR / "quests-not-feeds.html"
        cls.practice_path = CONTENT_DIR / "why-practicing-without-an-assistant-protects-your-judgment.html"
        cls.profile_text = cls.profile_path.read_text(encoding="utf-8")
        cls.quests_text = cls.quests_path.read_text(encoding="utf-8")
        cls.practice_text = cls.practice_path.read_text(encoding="utf-8")

    def test_no_callout_boxes_or_legacy_coined_labels(self):
        """None of the three twins flagship essays may use <div class='callout'> or legacy coined labels."""
        for name, text in (
            ("taking-back-your-recommendation-profile", self.profile_text),
            ("quests-not-feeds", self.quests_text),
            ("why-practicing-without-an-assistant-protects-your-judgment", self.practice_text),
        ):
            self.assertNotIn('<div class="callout">', text, f"{name} contains forbidden <div class='callout'>")
            for legacy in ("Embodied Markov-Blanket Sensorium", "Mutualistic Neuro-Symbiont", "Base Thesis"):
                self.assertNotIn(legacy, text, f"{name} contains legacy/internal label {legacy}")

    def test_base_thesis_foundations_and_citations(self):
        """All three essays must ground their researcher disclosures and footnotes in canonical Base Thesis sources."""
        for c in (
            "https://doi.org/10.1145/3632297",
            "https://arxiv.org/abs/2604.21750",
            "https://arxiv.org/abs/2601.21105",
            "https://arxiv.org/abs/2608.06632",
            "https://doi.org/10.1093/analys/58.1.7",
            "https://doi.org/10.1146/annurev.psych.53.100901.135114",
            "https://doi.org/10.1098/rsif.2013.0475",
            "https://doi.org/10.1007/978-3-642-35506-6_2",
            "Information Fiduciaries and the First Amendment",
        ):
            self.assertIn(c, self.profile_text, f"taking-back-your-recommendation-profile missing {c}")

        for c in (
            "https://doi.org/10.1145/1357054.1357072",
            "https://doi.org/10.1037/0003-066X.55.1.68",
            "https://doi.org/10.1207/s15516709cog1202_4",
            "https://doi.org/10.1007/978-3-642-35506-6_2",
            "https://doi.org/10.1098/rsif.2013.0475",
            "https://doi.org/10.1093/analys/58.1.7",
            "https://doi.org/10.1146/annurev.psych.53.100901.135114",
            "https://doi.org/10.1145/365230.365252",
            "Information Fiduciaries and the First Amendment",
        ):
            self.assertIn(c, self.quests_text, f"quests-not-feeds missing {c}")

        for c in (
            "https://arxiv.org/abs/2604.03501",
            "https://arxiv.org/abs/2610.38167",
            "https://doi.org/10.1016/0005-1098(83)90046-8",
            "https://doi.org/10.1007/978-3-642-35506-6_2",
            "https://doi.org/10.1093/analys/58.1.7",
        ):
            self.assertIn(c, self.practice_text, f"why-practicing-without-an-assistant-protects-your-judgment missing {c}")

    def test_spec05_dark_mode_and_11px_svg_legibility(self):
        """All three explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens, dual desktop/mobile SVGs with role='img', and font-size >= 11px."""
        cases = (
            ("taking-back-your-recommendation-profile", self.profile_text, "ex-profile-portability"),
            ("quests-not-feeds", self.quests_text, "ex-quests-not-feeds"),
            ("why-practicing-without-an-assistant-protects-your-judgment", self.practice_text, "ex-cognitive-autonomy"),
        )
        for name, text, fig_id in cases:
            fig_match = re.search(rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>', text, re.DOTALL)
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {name}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content, f"{name} missing dark-mode media query")
            self.assertIn("#8FD4B6", fig_content, f"{name} missing #8FD4B6 sage dark-mode token")
            self.assertIn("#F09D82", fig_content, f"{name} missing #F09D82 clay dark-mode token")

            svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{name} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img", f"{name} #{fig_id} SVG must have role='img'")
                self.assertIsNotNone(root.find("title"), f"{name} #{fig_id} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{name} #{fig_id} SVG missing <desc>")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{name} #{fig_id} has SVG font-size={fs} < 11px")

            # Verify 330px mobile viewBox text boundary containment
            mobile_root = ET.fromstring(svgs[1])
            self.assertIn("330", mobile_root.attrib.get("viewBox", ""))
            for text_el in mobile_root.iter("text"):
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                est_right = x + len(content) * (fs * 0.58)
                self.assertLessEqual(est_right, 315.0, f"{name} mobile SVG text '{content}' overflows card (est_right={est_right:.1f})")

    def test_plain_language_and_humanizer_invariants(self):
        """All three essays must maintain median sentence <= 22 words, max <= 35 words, and zero em-dashes."""
        for name, text in (
            ("taking-back-your-recommendation-profile", self.profile_text),
            ("quests-not-feeds", self.quests_text),
            ("why-practicing-without-an-assistant-protects-your-judgment", self.practice_text),
        ):
            body = text.split("---\n", 2)[2]
            clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()

            self.assertNotIn("—", clean_text, f"{name} contains em-dash")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{name} median sentence length > 22")
            self.assertLessEqual(max(counts), 35, f"{name} max sentence length > 35")


if __name__ == "__main__":
    unittest.main()
