#!/usr/bin/env python3
"""Unit tests for Spec 05 mobile/dark-mode SVG parity and Base Thesis foundations
across collective attribution, software upkeep, build provenance, and Ostrom commons essays (D-1928)."""

import re
import statistics
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
BLOG_DIR = SITE_ROOT / "content" / "blog"

ESSAY_CASES = (
    ("giving-credit-when-many-hands-build.html", ("ex-counterfactual-credit",)),
    ("who-gets-credit-for-upkeep.html", ("ex-maintenance-receipts",)),
    ("keeping-the-story-behind-what-we-build.html", ("ex-cognitive-tours",)),
    ("how-groups-govern-a-shared-resource.html", ("ex-ostrom-commons", "ex-commons-governance")),
)


class MediaAttributionUpkeepStoryCommonsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {}
        for filename, _ in ESSAY_CASES:
            path = BLOG_DIR / filename
            assert path.exists(), f"Missing blog essay: {path}"
            cls.texts[filename] = path.read_text(encoding="utf-8")

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        """All five explainers across the four essays must define both prefers-color-scheme: dark
        and [data-theme='dark'] #8FD4B6/#F09D82 contrast tokens, unboxed transparent framing,
        dual .diagram-desktop + .diagram-mobile SVGs with role='img', <title>, <desc>,
        font-size >= 11px, and mobile text right_edge <= 310px."""
        for filename, fig_ids in ESSAY_CASES:
            text = self.texts[filename]
            for fig_id in fig_ids:
                fig_match = re.search(
                    rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>',
                    text,
                    re.DOTALL,
                )
                self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {filename}")
                fig_content = fig_match.group(1)

                self.assertIn(
                    "@media (prefers-color-scheme: dark)",
                    fig_content,
                    f"{filename} #{fig_id} missing prefers-color-scheme: dark",
                )
                self.assertIn(
                    '[data-theme="dark"]',
                    fig_content,
                    f"{filename} #{fig_id} missing [data-theme='dark'] selector",
                )
                self.assertIn("#8FD4B6", fig_content, f"{filename} #{fig_id} missing #8FD4B6 sage dark-mode token")
                self.assertIn("#F09D82", fig_content, f"{filename} #{fig_id} missing #F09D82 clay dark-mode token")
                self.assertIn(
                    "background: transparent",
                    fig_content,
                    f"{filename} #{fig_id} must be unboxed transparent",
                )
                self.assertIn('class="diagram-desktop"', fig_content, f"{filename} #{fig_id} missing .diagram-desktop SVG")
                self.assertIn('class="diagram-mobile"', fig_content, f"{filename} #{fig_id} missing .diagram-mobile SVG")
                self.assertIn("@media (max-width: 640px)", fig_content, f"{filename} #{fig_id} missing 640px media block")
                self.assertIn("@media (max-width: 600px)", fig_content, f"{filename} #{fig_id} missing 600px media block")

                svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
                self.assertEqual(len(svgs), 2, f"{filename} #{fig_id} must contain desktop and mobile SVGs")

                for svg_str in svgs:
                    root = ET.fromstring(svg_str)
                    self.assertEqual(root.attrib.get("role"), "img", f"{filename} #{fig_id} SVG must have role='img'")
                    self.assertIsNotNone(root.find("title"), f"{filename} #{fig_id} SVG missing <title>")
                    self.assertIsNotNone(root.find("desc"), f"{filename} #{fig_id} SVG missing <desc>")
                    for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                        self.assertGreaterEqual(
                            float(fs), 11.0, f"{filename} #{fig_id} has SVG font-size={fs} < 11px"
                        )

                mobile_root = ET.fromstring(svgs[1])
                vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
                self.assertLessEqual(float(vb_parts[2]), 330.0, f"{filename} #{fig_id} mobile viewBox width > 330")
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
                        f"{filename} #{fig_id} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                    )

    def test_interactive_cognitive_tour_hooks_preserved(self):
        """Interactive SVG hooks bound in site/assets/js/site.js for #ex-cognitive-tours must remain present."""
        text = self.texts["keeping-the-story-behind-what-we-build.html"]
        for hook_id in (
            "ex-cognitive-tours",
            "ex-tour-row-1",
            "ex-tour-row-2",
            "ex-tour-row-3",
            "ex-tour-row-4",
            "ex-tour-status",
            "ex-tour-inspect-btn",
            "ex-tour-btn-text",
        ):
            self.assertIn(f'id="{hook_id}"', text, f"Missing interactive JS hook #{hook_id}")

    def test_base_thesis_five_primitive_grounding_and_anti_leak_gate(self):
        """Each essay's <aside class='for-researchers'> must reference CIN's five-primitive Base Thesis
        foundations while keeping everyday body prose free of leaked internal architecture labels."""
        required_researcher_terms = (
            "Device Time",
            "C2PA",
            "1:1",
            "information fiduciary",
            "Markov blanket",
            "IETF SCITT",
        )
        forbidden_body_leaks = (
            "Base Thesis",
            "Markov Blanket",
            "Markov blanket",
            "Exocortex",
            "exocortex",
        )
        for filename, _ in ESSAY_CASES:
            text = self.texts[filename]
            aside_match = re.search(
                r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL
            )
            self.assertIsNotNone(aside_match, f"{filename} missing <aside class='for-researchers'>")
            aside_text = aside_match.group(1)
            for term in required_researcher_terms:
                if term == "information fiduciary":
                    self.assertTrue(
                        "information fiduciary" in aside_text or "information-fiduciary" in aside_text,
                        f"{filename} researcher aside missing '{term}'",
                    )
                else:
                    self.assertIn(term, aside_text, f"{filename} researcher aside missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{filename} leaked '{leak}' into everyday body prose")

    def test_voice_and_humanizer_sentence_invariants(self):
        """All four essays must pass median <= 22 words, max <= 35 words, zero em-dashes, and zero callouts."""
        for filename, _ in ESSAY_CASES:
            text = self.texts[filename]
            self.assertNotIn('<div class="callout">', text)
            body = text.split("---\n", 2)[2]
            clean = re.sub(
                r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.DOTALL,
            )
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()
            self.assertNotIn("—", clean_text, f"{filename} contains em-dash in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{filename} median sentence > 22")
            self.assertLessEqual(max(counts), 35, f"{filename} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
