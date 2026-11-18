#!/usr/bin/env python3
"""Regression tests for Spec 05 mobile/dark-mode SVG parity and five-primitive
Base Thesis grounding across the researchers guide, vision briefing, and four
receipt, tactile-paving, multi-signal presence, and capability-lease essays."""

from pathlib import Path
import re
import statistics
import unittest
from xml.etree import ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parent.parent

COMMS_CASES = [
    ("content/get-involved/researchers.html", "ex-research-agenda"),
    ("content/vision.html", "ex-five-proposals"),
    (
        "content/blog/why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts.html",
        "ex-internal-probe-vs-boundary",
    ),
    (
        "content/blog/why-the-digital-sidewalk-needs-tactile-paving.html",
        "ex-tactile-paving",
    ),
    ("content/blog/who-is-really-there.html", "ex-multi-signal-detective"),
    ("content/blog/power-on-loan-not-owned.html", "ex-power-lease"),
]


class CommsResearchersVisionReceiptsPavingSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {}
        for rel_path, _ in COMMS_CASES:
            full_path = SITE_ROOT / rel_path
            if not full_path.exists():
                raise AssertionError(f"Missing target file: {full_path}")
            cls.texts[rel_path] = full_path.read_text(encoding="utf-8")

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        """All six explainers must define both prefers-color-scheme: dark and [data-theme='dark']
        with #8FD4B6 / #F09D82 tokens, and provide desktop + 330px mobile SVGs with >= 11px text."""
        for rel_path, fig_id in COMMS_CASES:
            text = self.texts[rel_path]
            fig_match = re.search(
                rf'<figure class="explainer" id="{re.escape(fig_id)}">(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"{rel_path} missing #{fig_id}")
            fig = fig_match.group(1)

            self.assertIn("prefers-color-scheme: dark", fig, f"{rel_path} #{fig_id} missing prefers-color-scheme: dark")
            self.assertIn('[data-theme="dark"]', fig, f"{rel_path} #{fig_id} missing [data-theme='dark']")
            self.assertIn("#8FD4B6", fig, f"{rel_path} #{fig_id} missing #8FD4B6 dark-mode signal token")
            self.assertIn("#F09D82", fig, f"{rel_path} #{fig_id} missing #F09D82 dark-mode warn token")
            self.assertIn("@media (max-width: 640px)", fig, f"{rel_path} #{fig_id} missing 640px mobile breakpoint")
            self.assertIn("@media (max-width: 600px)", fig, f"{rel_path} #{fig_id} missing 600px mobile breakpoint")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop + mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), ("img", "group"), f"{rel_path} #{fig_id} SVG missing valid role")
                self.assertIsNotNone(root.find("title"), f"{rel_path} #{fig_id} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{rel_path} #{fig_id} SVG missing <desc>")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(
                        float(fs), 11.0, f"{rel_path} #{fig_id} has SVG font-size={fs} < 11px"
                    )

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")
            for text_el in mobile_root.iter("text"):
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{rel_path} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                )

    def test_base_thesis_five_primitive_grounding_and_anti_leak_gate(self):
        """Each page/essay <aside class='for-researchers'> must reference CIN's five-primitive
        Base Thesis foundations while keeping everyday body prose free of leaked internal labels."""
        required_researcher_terms = (
            "Device Time",
            "C2PA",
            "1:1",
            "information fiduciary",
            "Markov blanket",
            "IETF SCITT",
            "Ostrom",
            "Meidner",
        )
        forbidden_body_leaks = (
            "Base Thesis",
            "Markov Blanket",
            "Markov blanket",
            "Exocortex",
            "exocortex",
        )
        for rel_path, _ in COMMS_CASES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertTrue(len(asides) >= 1, f"{rel_path} missing <aside class='for-researchers'>")
            aside_text = " ".join(asides)
            for term in required_researcher_terms:
                if term == "information fiduciary":
                    self.assertTrue(
                        "information fiduciary" in aside_text or "information-fiduciary" in aside_text,
                        f"{rel_path} researcher aside missing '{term}'",
                    )
                else:
                    self.assertIn(term, aside_text, f"{rel_path} researcher aside missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_voice_and_humanizer_sentence_invariants(self):
        """All six surfaces must pass median <= 22 words, max <= 35 words, zero em-dashes, and zero callouts."""
        for rel_path, _ in COMMS_CASES:
            text = self.texts[rel_path]
            self.assertNotIn('<div class="callout">', text, f"{rel_path} contains legacy callout box")
            body = text.split("---\n", 2)[2]
            clean = re.sub(
                r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.DOTALL,
            )
            clean = re.sub(r"</(h\d|p|li|div)>", ". ", clean)
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()
            self.assertNotIn("—", clean_text, f"{rel_path} contains em-dash in body prose")
            self.assertNotIn("rather than", clean_text.lower(), f"{rel_path} contains 'rather than' in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{rel_path} median sentence > 22")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
