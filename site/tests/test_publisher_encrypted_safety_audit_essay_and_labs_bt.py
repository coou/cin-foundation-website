#!/usr/bin/env python3
"""Deterministic verification suite for D-1966:
- New claim-first illustrated ORG essay:
  site/content/blog/why-safety-checks-should-not-read-your-diary.html
  with < 300 KB Spec 05 pastel watercolor vignette JPEG
  (site/assets/img/post-why-safety-checks-should-not-read-your-diary.jpg)
  and unboxed Spec 05 dark-mode/mobile SVG explainer (#ex-encrypted-safety-audit).
- Five-primitive Base Thesis grounding in <aside class='for-researchers'> across:
  - blog/why-safety-checks-should-not-read-your-diary.html
  - blog/an-assistant-that-works-only-for-you.html
  - labs/index.html
  - labs/shared-horizon.html
"""
from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
IMG_DIR = SITE_DIR / "assets" / "img"

ESSAY_REL = "blog/why-safety-checks-should-not-read-your-diary.html"
BASE_THESIS_PAGES: tuple[str, ...] = (
    "blog/why-safety-checks-should-not-read-your-diary.html",
    "blog/an-assistant-that-works-only-for-you.html",
    "labs/index.html",
    "labs/shared-horizon.html",
)


class PublisherEncryptedSafetyAuditEssayAndLabsBTTests(unittest.TestCase):
    """Verify the privacy-preserving safety auditing essay, Spec 05 artwork & SVG,
    and five-primitive Base Thesis grounding across personal-agent and labs hubs.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel: (CONTENT_DIR / rel).read_text(encoding="utf-8")
            for rel in BASE_THESIS_PAGES
        }
        cls.essay_html = cls.texts[ESSAY_REL]

    def test_blog_illustration_exists_and_under_300kb(self) -> None:
        """The new essay's pastel watercolor vignette JPEG must exist and be < 300 KB."""
        img_path = IMG_DIR / "post-why-safety-checks-should-not-read-your-diary.jpg"
        self.assertTrue(img_path.is_file(), f"Missing blog illustration {img_path}")
        size_bytes = img_path.stat().st_size
        self.assertGreater(size_bytes, 10_000, "Illustration JPEG is unexpectedly tiny")
        self.assertLess(size_bytes, 300_000, f"Illustration JPEG exceeds 300 KB ({size_bytes} bytes)")
        self.assertIn("image: post-why-safety-checks-should-not-read-your-diary.jpg", self.essay_html)

    def test_primary_source_citations_and_crosslinks(self) -> None:
        """The essay must cite verified primary sources (2310.17884, 2610.41401,
        2606.04193, 2608.17176, 10.1145/365230.365252) and link Shared Horizon.
        """
        for expected in (
            "https://arxiv.org/abs/2310.17884",
            "https://arxiv.org/abs/2610.41401",
            "https://arxiv.org/abs/2606.04193",
            "https://arxiv.org/abs/2608.17176",
            "https://doi.org/10.1145/365230.365252",
            "1,252",
            "0.840",
            "0.176",
            "/labs/shared-horizon/",
        ):
            self.assertIn(expected, self.essay_html, f"Essay missing expected source or metric '{expected}'")

        self.assertIn(
            "/blog/why-safety-checks-should-not-read-your-diary/",
            self.texts["blog/an-assistant-that-works-only-for-you.html"],
            "an-assistant-that-works-only-for-you.html must cross-link the new essay",
        )

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svg(self) -> None:
        """#ex-encrypted-safety-audit must be unboxed, support prefers-color-scheme: dark
        and [data-theme='dark'] with #8FD4B6/#F09D82, and provide desktop + mobile SVGs
        with role='img', >= 11px text, < 28 text nodes, and <= 310px mobile text bounds.
        """
        match = re.search(
            r'<figure\b[^>]*\bid=["\']ex-encrypted-safety-audit["\'][^>]*>(.*?)</figure>',
            self.essay_html,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "Missing #ex-encrypted-safety-audit figure")
        fig_html = match.group(0)

        self.assertIn("background: transparent", fig_html)
        self.assertIn("border-radius: 0", fig_html)
        self.assertIn("@media (prefers-color-scheme: dark)", fig_html)
        self.assertIn('[data-theme="dark"] #ex-encrypted-safety-audit', fig_html)
        self.assertIn("#8FD4B6", fig_html)
        self.assertIn("#F09D82", fig_html)
        self.assertIn("diagram-desktop", fig_html)
        self.assertIn("diagram-mobile", fig_html)

        svg_blocks = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, re.DOTALL)
        self.assertEqual(len(svg_blocks), 2, "#ex-encrypted-safety-audit must contain desktop + mobile SVGs")

        roots: list[ET.Element] = []
        for svg_raw in svg_blocks:
            xml_src = (
                svg_raw
                if "xmlns=" in svg_raw
                else svg_raw.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            )
            root = ET.fromstring(xml_src)
            roots.append(root)
            self.assertEqual(root.attrib.get("role"), "img")
            text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
            self.assertLess(len(text_nodes), 28)
            for elem in text_nodes:
                fs = elem.attrib.get("font-size")
                if fs is not None:
                    self.assertGreaterEqual(float(fs.replace("px", "")), 11.0)

        _, mobile_root = roots
        vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
        self.assertLessEqual(float(vb_parts[2]), 330.0)
        for text_el in mobile_root.iter():
            if text_el.tag.split("}")[-1] != "text":
                continue
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_w = len(content) * (fs * 0.58)
            right_edge = (
                x + (est_w / 2.0)
                if anchor == "middle"
                else (x if anchor == "end" else x + est_w)
            )
            self.assertLessEqual(
                right_edge,
                310.0,
                f"Mobile SVG text '{content}' overflows 310px bound ({right_edge:.1f})",
            )

    def test_five_primitive_base_thesis_grounding_and_anti_leak_gate(self) -> None:
        """All four pages must disclose CIN's five Base Thesis primitives inside
        <aside class='for-researchers'> with zero internal leaks in everyday body prose.
        """
        required_primitives = (
            "Device Time",
            "C2PA",
            "1:1",
            "information fiduciary",
            "Markov blanket",
            "SCITT",
        )
        forbidden_leaks = (
            "Base Thesis",
            "Markov Blanket",
            "Markov blanket",
            "Exocortex",
            "exocortex",
            "MMCT",
        )
        for rel in BASE_THESIS_PAGES:
            html = self.texts[rel]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', html, re.DOTALL)
            self.assertTrue(len(asides) >= 1, f"{rel} missing <aside class='for-researchers'>")
            combined_aside = " ".join(asides)
            for prim in required_primitives:
                self.assertIn(prim, combined_aside, f"{rel} researcher aside missing '{prim}'")

            body_only = html.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_leaks:
                self.assertNotIn(leak, body_only, f"{rel} leaked '{leak}' into everyday body prose")

    def test_voice_and_humanizer_invariants_on_new_essay(self) -> None:
        """The new essay must obey <= 20 median sentence length, <= 35 max sentence
        length, and zero em-dashes in body prose.
        """
        body = self.essay_html.split("---\n", 2)[2]
        clean = re.sub(
            r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>",
            " ",
            body,
            flags=re.DOTALL,
        )
        clean = re.sub(r"</(p|li|h2|h3)>", ". ", clean)
        clean_text = re.sub(r"<[^>]+>", " ", clean)
        clean_text = re.sub(r"\s+", " ", clean_text).strip()
        self.assertNotIn("—", clean_text)
        sentences = [s.strip() for s in re.split(r"(?<!\d)[.!?]+(?!\d)", clean_text) if len(s.strip().split()) > 3]
        counts = [len(s.split()) for s in sentences]
        self.assertLessEqual(statistics.median(counts), 20.0)
        self.assertLessEqual(max(counts), 35)


if __name__ == "__main__":
    unittest.main()
