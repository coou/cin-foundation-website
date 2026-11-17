#!/usr/bin/env python3
"""Deterministic verification suite for four provenance-compaction, relay-auditing,
trust-scaling, and text-watermarking essays and inline SVG explainers:
- site/content/blog/when-an-agent-forgets-who-said-what.html (#ex-compaction-laundering)
- site/content/blog/when-the-middleman-pads-the-meter.html (#ex-middleman-relay-audit)
- site/content/blog/why-trust-multiplies.html (#ex-trust-arithmetic)
- site/content/blog/why-watermarking-breaks-the-words.html (#ex-watermarking-vs-provenance)
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content" / "blog"


class MediaProvenanceRelayTrustWatermarkSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.forgets_path = CONTENT_DIR / "when-an-agent-forgets-who-said-what.html"
        cls.middleman_path = CONTENT_DIR / "when-the-middleman-pads-the-meter.html"
        cls.trust_path = CONTENT_DIR / "why-trust-multiplies.html"
        cls.watermark_path = CONTENT_DIR / "why-watermarking-breaks-the-words.html"

        cls.forgets_text = cls.forgets_path.read_text(encoding="utf-8")
        cls.middleman_text = cls.middleman_path.read_text(encoding="utf-8")
        cls.trust_text = cls.trust_path.read_text(encoding="utf-8")
        cls.watermark_text = cls.watermark_path.read_text(encoding="utf-8")

    def test_no_callout_boxes_mmct_or_leaked_internal_labels(self):
        """None of the four provenance essays may use <div class='callout'>, MMCT acronyms, or leak internal labels."""
        for name, text in (
            ("when-an-agent-forgets-who-said-what", self.forgets_text),
            ("when-the-middleman-pads-the-meter", self.middleman_text),
            ("why-trust-multiplies", self.trust_text),
            ("why-watermarking-breaks-the-words", self.watermark_text),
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

    def test_base_thesis_and_provenance_sources_in_researcher_disclosures(self):
        """All four essays must ground researcher disclosures and footnotes in canonical Base Thesis and primary sources."""
        common_base_thesis = (
            "https://doi.org/10.1098/rsif.2013.0475",
            "Information Fiduciaries and the First Amendment",
            "https://doi.org/10.1145/365230.365252",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "https://doi.org/10.1145/3176402",
        )
        for c in ("https://arxiv.org/abs/2610.29869", "https://arxiv.org/abs/2511.19727", *common_base_thesis):
            self.assertIn(c, self.forgets_text, f"when-an-agent-forgets-who-said-what missing {c}")

        for c in ("https://arxiv.org/abs/2611.07650", "https://www.rfc-editor.org/rfc/rfc9421", *common_base_thesis):
            self.assertIn(c, self.middleman_text, f"when-the-middleman-pads-the-meter missing {c}")

        for c in ("https://doi.org/10.1257/aer.100.3.641", "https://doi.org/10.1126/science.1193147", *common_base_thesis):
            self.assertIn(c, self.trust_text, f"why-trust-multiplies missing {c}")

        for c in (
            "https://arxiv.org/abs/2301.10226",
            "https://c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
            *common_base_thesis,
        ):
            self.assertIn(c, self.watermark_text, f"why-watermarking-breaks-the-words missing {c}")

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens, dual desktop/mobile SVGs, and font-size >= 11px."""
        cases = (
            ("when-an-agent-forgets-who-said-what", self.forgets_text, "ex-compaction-laundering"),
            ("when-the-middleman-pads-the-meter", self.middleman_text, "ex-middleman-relay-audit"),
            ("why-trust-multiplies", self.trust_text, "ex-trust-arithmetic"),
            ("why-watermarking-breaks-the-words", self.watermark_text, "ex-watermarking-vs-provenance"),
        )
        for name, text, fig_id in cases:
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

        # Preserve progressive enhancement hooks in site.js for #ex-trust-arithmetic
        for hook_id in (
            "ex-trust-marker-line",
            "ex-trust-dot-record",
            "ex-trust-dot-pairs",
            "ex-trust-readout-n",
            "ex-trust-readout-record",
            "ex-trust-readout-pairs",
        ):
            self.assertIn(f'id="{hook_id}"', self.trust_text, f"Missing site.js hook #{hook_id} in why-trust-multiplies")

    def test_plain_language_and_humanizer_invariants(self):
        """All four essays must maintain median sentence <= 22 words, max <= 35 words, and zero em-dashes in body prose."""
        for name, text in (
            ("when-an-agent-forgets-who-said-what", self.forgets_text),
            ("when-the-middleman-pads-the-meter", self.middleman_text),
            ("why-trust-multiplies", self.trust_text),
            ("why-watermarking-breaks-the-words", self.watermark_text),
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
