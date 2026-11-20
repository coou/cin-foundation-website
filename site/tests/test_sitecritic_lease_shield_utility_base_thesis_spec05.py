#!/usr/bin/env python3
"""Deterministic Spec 05 SVG, zero-contrast prose, and 16-term Base Thesis verification tests
for capability-lease, bargaining-shield, and utility pages (D-1994)."""

from __future__ import annotations

import html
import pathlib
import re
import statistics
import unittest
from xml.etree import ElementTree as ET

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

PAGE_CASES = (
    ("blog/power-on-loan-not-owned.html", "ex-power-lease"),
    ("blog/why-your-shopping-assistant-needs-a-bargaining-shield.html", "ex-bargaining-shield"),
    ("contact.html", "ex-daylight-intake-and-errata"),
    ("cookies.html", "ex-zero-cookie-storage"),
    ("terms.html", "ex-open-terms-boundary"),
)

SIXTEEN_BASE_THESIS_TERMS = (
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IEC 61508",
    "RFC 9334",
    "C2PA",
    "Fu & Xu",
    "Clark & Chalmers",
    "Balkin",
    "Friston",
    "RFC 9943",
    "3f + 1",
    "Ostrom",
    "Meidner",
    "Stodder",
)

FORBIDDEN_BODY_LEAKS = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "MMCT",
)

FORBIDDEN_HUMANIZER_WORDS = (
    "delve",
    "tapestry",
    "testament",
    "underscore",
    "showcase",
    "foster",
    "pivotal",
    "intricate",
    "realm",
    "vibrant",
    "seamless",
    "crucial",
    "landscape",
)


def _extract_visible_prose(raw: str) -> str:
    body = re.sub(r"^---.*?---\s*", "", raw, flags=re.DOTALL)
    body = re.sub(
        r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>.*?</section>',
        " ",
        body,
        flags=re.DOTALL,
    )
    body = re.sub(
        r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>",
        " ",
        body,
        flags=re.DOTALL,
    )
    body = re.sub(r"</(h[1-6]|p|li|div)>", ". ", body)
    text = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", text).strip()


class SitecriticLeaseShieldUtilityBaseThesisSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_base_thesis_sixteen_term_grounding_and_anti_leak_gate(self) -> None:
        """All five pages must reference all 16 canonical five-primitive Base Thesis terms
        inside <aside class='for-researchers'> without leaking internal architecture labels."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            aside_m = re.search(
                r'<aside class="for-researchers">(.*?)</aside>',
                raw,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(aside_m, f"{rel_path} missing <aside class='for-researchers'>")
            aside_html = html.unescape(aside_m.group(1))
            for term in SIXTEEN_BASE_THESIS_TERMS:
                self.assertIn(
                    term,
                    aside_html,
                    f"{rel_path} <aside class='for-researchers'> missing Base Thesis term '{term}'",
                )

            prose = _extract_visible_prose(raw)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(
                    leak,
                    prose,
                    f"{rel_path} leaked internal architecture label '{leak}' into everyday prose",
                )

    def test_zero_contrast_prose_and_sentence_length_invariants(self) -> None:
        """All five pages must eliminate instead-of and rather-than contrast constructions,
        contain zero em-dashes or stock AI words, and maintain median <= 20w and max <= 35w."""
        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely)\b", re.IGNORECASE)
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            self.assertIsNone(
                contrast_re.search(raw),
                f"{rel_path} still contains negative contrast phrasing: {contrast_re.findall(raw)}",
            )

            prose = _extract_visible_prose(raw)
            self.assertNotIn("—", prose, f"{rel_path} contains em-dash in body prose")
            lower = prose.lower()
            for word in FORBIDDEN_HUMANIZER_WORDS:
                self.assertIsNone(
                    re.search(rf"\b{word}\b", lower),
                    f"{rel_path} body prose contains forbidden humanizer word '{word}'",
                )

            sentences = [
                s.strip()
                for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', prose)
                if len(s.strip().split()) > 2
            ]
            self.assertGreaterEqual(len(sentences), 8, f"{rel_path} has too few sentences")
            lengths = [len(s.split()) for s in sentences]
            self.assertLessEqual(
                statistics.median(lengths),
                20.0,
                f"{rel_path} median sentence length {statistics.median(lengths)} > 20.0 words",
            )
            self.assertLessEqual(
                max(lengths),
                35,
                f"{rel_path} max sentence length {max(lengths)} > 35 words",
            )

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self) -> None:
        """All five explainers must define prefers-color-scheme: dark and [data-theme='dark']
        with #8FD4B6/#F09D82, dual desktop/mobile SVGs, >=11px text, and <=310px mobile bounds."""
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(fig_m, f"Missing figure #{fig_id} in {rel_path}")
            fig_html = fig_m.group(0)

            for token in (
                "background: transparent",
                "border-top: 1px solid",
                "border-bottom: 1px solid",
                "@media (prefers-color-scheme: dark)",
                '[data-theme="dark"]',
                "diagram-desktop",
                "diagram-mobile",
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(token, fig_html, f"{rel_path} (#{fig_id}) missing Spec 05 token: {token}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} (#{fig_id}) must contain desktop + mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), ("img", "group"))
                for elem in root.iter():
                    if elem.tag.split("}")[-1] == "text":
                        fs = elem.attrib.get("font-size")
                        if fs is not None:
                            self.assertGreaterEqual(
                                float(fs.replace("px", "")),
                                11.0,
                                f"{rel_path} has SVG <text> below 11px: {fs}",
                            )

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")
            for text_el in mobile_root.iter():
                if text_el.tag.split("}")[-1] != "text":
                    continue
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11").replace("px", ""))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = (
                    x + (est_w / 2)
                    if anchor == "middle"
                    else (x if anchor == "end" else x + est_w)
                )
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{rel_path} mobile SVG text '{content}' overflows 310px bound ({right_edge:.1f})",
                )


if __name__ == "__main__":
    unittest.main()
