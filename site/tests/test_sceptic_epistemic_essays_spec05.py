#!/usr/bin/env python3
"""Deterministic verification suite for four epistemic-limits and adversarial red-teaming essays and inline SVG explainers:
- site/content/blog/what-would-count-as-oversight.html (#ex-oversight-levels)
- site/content/blog/when-every-assistant-agrees.html (#ex-deliberation-diversity)
- site/content/blog/why-thinking-longer-does-not-make-an-assistant-more-honest.html (#ex-epistemic-calibration)
- site/content/blog/when-an-ai-pretends-to-be-simpler-than-it-is.html (#ex-eval-evasion)
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content" / "blog"


class ScepticEpistemicEssaysSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oversight_path = CONTENT_DIR / "what-would-count-as-oversight.html"
        cls.agrees_path = CONTENT_DIR / "when-every-assistant-agrees.html"
        cls.thinking_path = CONTENT_DIR / "why-thinking-longer-does-not-make-an-assistant-more-honest.html"
        cls.pretends_path = CONTENT_DIR / "when-an-ai-pretends-to-be-simpler-than-it-is.html"

        cls.oversight_text = cls.oversight_path.read_text(encoding="utf-8")
        cls.agrees_text = cls.agrees_path.read_text(encoding="utf-8")
        cls.thinking_text = cls.thinking_path.read_text(encoding="utf-8")
        cls.pretends_text = cls.pretends_path.read_text(encoding="utf-8")

    def test_no_callout_boxes_mmct_or_leaked_internal_labels(self):
        """None of the four epistemic-limits essays may use <div class='callout'>, MMCT acronyms, or leak internal labels."""
        for name, text in (
            ("what-would-count-as-oversight", self.oversight_text),
            ("when-every-assistant-agrees", self.agrees_text),
            ("why-thinking-longer-does-not-make-an-assistant-more-honest", self.thinking_text),
            ("when-an-ai-pretends-to-be-simpler-than-it-is", self.pretends_text),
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

    def test_base_thesis_and_epistemic_limits_in_researcher_disclosures(self):
        """All four essays must ground researcher disclosures and footnotes in canonical Base Thesis and red-team sources."""
        for c in (
            "https://arxiv.org/abs/2610.11351",
            "https://doi.org/10.1145/365230.365252",
            "https://doi.org/10.1098/rsif.2013.0475",
            "Information Fiduciaries and the First Amendment",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "https://doi.org/10.1145/3176402",
        ):
            self.assertIn(c, self.oversight_text, f"what-would-count-as-oversight missing {c}")

        for c in (
            "https://arxiv.org/abs/1912.13445",
            "https://doi.org/10.1098/rsif.2013.0475",
            "Information Fiduciaries and the First Amendment",
            "https://doi.org/10.1017/CBO9780511807763",
        ):
            self.assertIn(c, self.agrees_text, f"when-every-assistant-agrees missing {c}")

        for c in (
            "https://doi.org/10.1007/978-3-642-35506-6_2",
            "https://doi.org/10.1098/rsif.2013.0475",
            "Information Fiduciaries and the First Amendment",
            "https://doi.org/10.1145/3176402",
        ):
            self.assertIn(c, self.thinking_text, f"why-thinking-longer missing {c}")

        for c in (
            "https://doi.org/10.1145/365230.365252",
            "https://doi.org/10.1098/rsif.2013.0475",
            "Information Fiduciaries and the First Amendment",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "https://doi.org/10.1145/3176402",
        ):
            self.assertIn(c, self.pretends_text, f"when-an-ai-pretends missing {c}")

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens, dual desktop/mobile SVGs, and font-size >= 11px."""
        cases = (
            ("what-would-count-as-oversight", self.oversight_text, "ex-oversight-levels", ("img",)),
            ("when-every-assistant-agrees", self.agrees_text, "ex-deliberation-diversity", ("group", "img")),
            ("why-thinking-longer-does-not-make-an-assistant-more-honest", self.thinking_text, "ex-epistemic-calibration", ("img",)),
            ("when-an-ai-pretends-to-be-simpler-than-it-is", self.pretends_text, "ex-eval-evasion", ("img",)),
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

        # Preserve progressive enhancement hooks in site.js for #ex-deliberation-diversity
        for hook_id in (
            "ex-panel-toggle",
            "ex-panel-status",
            "ex-panel-arch",
            "ex-panel-spread",
            "ex-panel-coherence",
            "ex-panel-outcome",
            "ex-panel-btn-text",
        ):
            self.assertIn(f'id="{hook_id}"', self.agrees_text, f"Missing site.js hook #{hook_id} in when-every-assistant-agrees")

    def test_plain_language_and_humanizer_invariants(self):
        """All four essays must maintain median sentence <= 22 words, max <= 35 words, and zero em-dashes in body prose."""
        for name, text in (
            ("what-would-count-as-oversight", self.oversight_text),
            ("when-every-assistant-agrees", self.agrees_text),
            ("why-thinking-longer-does-not-make-an-assistant-more-honest", self.thinking_text),
            ("when-an-ai-pretends-to-be-simpler-than-it-is", self.pretends_text),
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
