#!/usr/bin/env python3
"""Deterministic verification suite for four personal-assistant decision-fork, clean-room evaluation, trajectory-journey, and attention-waypoint essays and inline SVG explainers:
- site/content/blog/showing-the-roads-an-assistant-did-not-take.html (#ex-counterfactual-paths)
- site/content/blog/testing-an-assistant-on-unfamiliar-roads.html (#ex-clean-room-testing)
- site/content/blog/why-a-score-is-not-a-journey.html (#ex-journey-vs-score)
- site/content/blog/why-an-assistant-shouldnt-tap-your-shoulder-for-every-small-question.html (#ex-attention-scheduling)
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content" / "blog"


class CommsJourneyRoadsAttentionEssaysSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roads_path = CONTENT_DIR / "showing-the-roads-an-assistant-did-not-take.html"
        cls.unfamiliar_path = CONTENT_DIR / "testing-an-assistant-on-unfamiliar-roads.html"
        cls.journey_path = CONTENT_DIR / "why-a-score-is-not-a-journey.html"
        cls.attention_path = CONTENT_DIR / "why-an-assistant-shouldnt-tap-your-shoulder-for-every-small-question.html"

        cls.roads_text = cls.roads_path.read_text(encoding="utf-8")
        cls.unfamiliar_text = cls.unfamiliar_path.read_text(encoding="utf-8")
        cls.journey_text = cls.journey_path.read_text(encoding="utf-8")
        cls.attention_text = cls.attention_path.read_text(encoding="utf-8")

    def test_no_callout_boxes_mmct_or_leaked_internal_labels(self):
        """None of the four essays may use <div class='callout'>, MMCT acronyms, or leak internal labels."""
        for name, text in (
            ("showing-the-roads-an-assistant-did-not-take", self.roads_text),
            ("testing-an-assistant-on-unfamiliar-roads", self.unfamiliar_text),
            ("why-a-score-is-not-a-journey", self.journey_text),
            ("why-an-assistant-shouldnt-tap-your-shoulder-for-every-small-question", self.attention_text),
        ):
            self.assertNotIn('<div class="callout">', text, f"{name} contains forbidden <div class='callout'>")
            self.assertNotIn("MMCT", text, f"{name} contains forbidden MMCT acronym")
            body = text.split("---\n", 2)[2]
            body_no_aside = re.sub(r"<(aside|section|figure)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
            for forbidden in (
                "Embodied Markov-Blanket Sensorium",
                "Mutualistic Neuro-Symbiont",
                "Base Thesis",
                "Markov Blanket",
                "Exocortex",
                "Private Ledger",
                "Public Ledger",
                "Wide Network Ledger",
            ):
                self.assertNotIn(forbidden, body_no_aside, f"{name} contains leaked internal label {forbidden}")

    def test_base_thesis_foundations_in_researcher_disclosures(self):
        """All four essays must ground researcher disclosures and footnotes in canonical Base Thesis and primary sources."""
        common_anchors = (
            "https://doi.org/10.1098/rsif.2013.0475",
            "Information Fiduciaries and the First Amendment",
            "https://doi.org/10.1145/365230.365252",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "https://doi.org/10.1145/3176402",
            "https://doi.org/10.1017/CBO9780511807763",
        )
        for name, text in (
            ("showing-the-roads-an-assistant-did-not-take", self.roads_text),
            ("testing-an-assistant-on-unfamiliar-roads", self.unfamiliar_text),
            ("why-a-score-is-not-a-journey", self.journey_text),
            ("why-an-assistant-shouldnt-tap-your-shoulder-for-every-small-question", self.attention_text),
        ):
            for c in common_anchors:
                self.assertIn(c, text, f"{name} missing {c}")

        self.assertIn("https://arxiv.org/abs/2611.04183", self.roads_text)
        self.assertIn("https://arxiv.org/abs/2607.07946", self.unfamiliar_text)
        self.assertIn("https://arxiv.org/abs/2602.06841", self.journey_text)
        self.assertIn("https://arxiv.org/abs/2610.41129", self.attention_text)

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens, dual desktop/mobile SVGs, and font-size >= 11px."""
        cases = (
            ("showing-the-roads-an-assistant-did-not-take", self.roads_text, "ex-counterfactual-paths", ("img",)),
            ("testing-an-assistant-on-unfamiliar-roads", self.unfamiliar_text, "ex-clean-room-testing", ("img",)),
            ("why-a-score-is-not-a-journey", self.journey_text, "ex-journey-vs-score", ("group", "img")),
            ("why-an-assistant-shouldnt-tap-your-shoulder-for-every-small-question", self.attention_text, "ex-attention-scheduling", ("group", "img")),
        )
        for name, text, fig_id, allowed_roles in cases:
            fig_match = re.search(rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>', text, re.DOTALL)
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {name}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content, f"{name} #{fig_id} missing dark-mode media query")
            self.assertIn("#8FD4B6", fig_content, f"{name} #{fig_id} missing #8FD4B6 sage dark-mode token")
            self.assertIn("#F09D82", fig_content, f"{name} #{fig_id} missing #F09D82 clay dark-mode token")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{name} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), allowed_roles, f"{name} #{fig_id} SVG role invalid")
                self.assertIsNotNone(root.find("title"), f"{name} #{fig_id} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{name} #{fig_id} SVG missing <desc>")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{name} #{fig_id} has SVG font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            self.assertEqual(mobile_root.attrib.get("role"), "img", f"{name} #{fig_id} mobile SVG must have role='img'")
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

        # Preserve progressive enhancement hooks in site.js for #ex-journey-vs-score
        for hook_id in (
            "ex-journey-step-1",
            "ex-journey-step-2",
            "ex-journey-step-3",
            "ex-journey-step-3-box",
            "ex-journey-step-3-title",
            "ex-journey-step-3-desc",
            "ex-journey-step-4",
            "ex-journey-status",
            "ex-journey-toggle",
            "ex-journey-btn-text",
        ):
            self.assertIn(f'id="{hook_id}"', self.journey_text, f"Missing site.js hook #{hook_id} in why-a-score-is-not-a-journey")

    def test_plain_language_and_humanizer_invariants(self):
        """All four essays must maintain median sentence <= 22 words, max <= 35 words, and zero em-dashes in body prose."""
        for name, text in (
            ("showing-the-roads-an-assistant-did-not-take", self.roads_text),
            ("testing-an-assistant-on-unfamiliar-roads", self.unfamiliar_text),
            ("why-a-score-is-not-a-journey", self.journey_text),
            ("why-an-assistant-shouldnt-tap-your-shoulder-for-every-small-question", self.attention_text),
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
