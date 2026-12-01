#!/usr/bin/env python3
"""Deterministic regression suite for D-2553 (`gemini-value`):
Verifies:
1. Extended `blog/who-gets-credit-for-upkeep.html` (`#active-standing` section on
   separating permanent authorship honor from health-pinned active stewardship and
   rotated independent reviewer checks, grounded in Borah 2026, Kaushik & Chahal 2026,
   Linaker et al. 2024, Nakamura et al. 2026, and Cahyono 2026).
2. Upgraded `Value` SVG explainers (`#ex-maintenance-receipts` in
   `blog/who-gets-credit-for-upkeep.html` and `#ex-coop-press-loop` in
   `blog/when-the-cider-press-runs-itself.html`) for Spec 05 light-toggle resets,
   OS-dark WCAG AAA `>= 7.0:1` `#4D463D` `figcaption` contrast, sentence-case SVG
   headers, `< 28` text nodes, and `<= 310px` mobile bounds.
3. Updated `research.html` Theme 5 open-problems framing, primary citations (`Borah`,
   `Nakamura`, `Cahyono`), and anchor link `/blog/who-gets-credit-for-upkeep/#active-standing`.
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

REQUIRED_38_BASE_THESIS_TERMS = (
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diodes",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "1:1",
    "Bach",
    "Clark &amp; Chalmers",
    "information fiduciary",
    "Balkin",
    "Markov blanket",
    "Friston",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "mutual credit",
    "Meidner",
    "Ostrom",
    "Stodder",
    "Meluso",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

REQUIRED_14_FULL_NAME_TERMS = (
    "observation confidence",
    "biological person",
    "personal cognitive model",
    "cybernetic exocortex",
    "Joscha Bach",
    "Jack Balkin",
    "unassisted competence",
    "Karl Friston",
    "Endel Tulving",
    "Elinor Ostrom",
    "Rudolf Meidner",
    "James Stodder",
    "Jacob Meluso",
    "Andy Clark &amp; David Chalmers",
)

FORBIDDEN_BODY_LEAKS = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "Primitive 5",
    "SCITT",
    "IEC 61508",
    "MMCT",
)


def _srgb_channel(v: int) -> float:
    c = v / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def _rel_lum(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * _srgb_channel(r) + 0.7152 * _srgb_channel(g) + 0.0722 * _srgb_channel(b)


def _contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = sorted((_rel_lum(fg), _rel_lum(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


class ValueLivenessStandingAndTheme5Spec05Tests(unittest.TestCase):
    def test_both_value_svg_explainers_spec05_light_dark_and_mobile_bounds(self) -> None:
        cases = (
            ("blog/who-gets-credit-for-upkeep.html", "ex-maintenance-receipts"),
            ("blog/when-the-cider-press-runs-itself.html", "ex-coop-press-loop"),
        )
        self.assertGreaterEqual(_contrast_ratio("#4D463D", "#FAF3EA"), 7.0)
        self.assertGreaterEqual(_contrast_ratio("#C2B8AC", "#18161E"), 7.0)

        for rel_path, fig_id in cases:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            fig_m = re.search(rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw, flags=re.S)
            self.assertIsNotNone(fig_m, f"Missing #{fig_id} in {rel_path}")
            fig_html = fig_m.group(1)

            self.assertIn(f':root[data-theme="light"] #{fig_id}', fig_html)
            self.assertIn(f':root:not([data-theme="light"]) #{fig_id}', fig_html)
            self.assertIn(f':root:not([data-theme="light"]):not([data-theme="dark"]) #{fig_id} figcaption', fig_html)
            self.assertIn(f':root[data-theme="dark"] figure#{fig_id}', fig_html)
            self.assertIn(f'[data-theme="dark"] #{fig_id}', fig_html)
            if fig_id == "ex-maintenance-receipts":
                self.assertNotIn(f':root[data-theme="dark"] #{fig_id}', fig_html)
            else:
                self.assertIn(f':root[data-theme="dark"] #{fig_id}', fig_html)
            self.assertIn("#4D463D", fig_html)
            self.assertIn("background: transparent", fig_html)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img")
                self.assertNotIn("height", root.attrib)
                vb_w = float(root.attrib["viewBox"].split()[2])
                limit = 310.0 if idx == 1 else vb_w

                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{rel_path} svg[{idx}] exceeds 27 text nodes")
                for el in text_nodes:
                    txt = (el.text or "").strip()
                    alpha = [ch for ch in txt if ch.isalpha()]
                    if len(alpha) >= 6:
                        self.assertFalse(
                            all(ch.isupper() for ch in alpha),
                            f"{rel_path} svg[{idx}] retains ALL-CAPS text: {txt!r}",
                        )
                    if txt:
                        x = float(el.attrib.get("x", "0"))
                        fs = float(el.attrib.get("font-size", "11"))
                        self.assertGreaterEqual(fs, 11.0)
                        anchor = el.attrib.get("text-anchor", "start")
                        est_w = len(txt) * (fs * (0.58 if idx == 1 else 0.56))
                        right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                        self.assertLessEqual(
                            right_edge,
                            limit,
                            f"{rel_path} svg[{idx}] text {txt!r} overflows {limit}px ({right_edge:.1f})",
                        )

    def test_extended_upkeep_essay_citations_base_thesis_and_voice_invariants(self) -> None:
        essay_path = CONTENT_DIR / "blog" / "who-gets-credit-for-upkeep.html"
        raw = essay_path.read_text(encoding="utf-8")

        self.assertIn('id="active-standing"', raw)
        for cite in (
            "https://arxiv.org/abs/2605.29062",
            "https://arxiv.org/abs/2605.11844",
            "https://doi.org/10.1145/3674805.3686667",
            "https://arxiv.org/abs/2401.06889",
            "https://arxiv.org/abs/2602.15198",
            "https://arxiv.org/abs/2610.39660",
        ):
            self.assertIn(cite, raw)

        aside_m = re.search(r'<aside class="for-researchers">(.*?)</aside>', raw, flags=re.S)
        self.assertIsNotNone(aside_m)
        aside_html = aside_m.group(1)
        for term in REQUIRED_38_BASE_THESIS_TERMS:
            self.assertIn(term, aside_html, f"Missing Base Thesis term {term!r}")
        for name_term in REQUIRED_14_FULL_NAME_TERMS:
            self.assertIn(name_term, aside_html, f"Missing full-name term {name_term!r}")

        body = raw.split("---\n", 2)[2]
        clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", " ", body, flags=re.S)
        for leak in FORBIDDEN_BODY_LEAKS:
            self.assertNotIn(leak, clean, f"Leaked {leak!r} into everyday body prose")
        clean_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", clean)).strip()
        self.assertNotIn("—", clean_text)
        sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
        counts = [len(s.split()) for s in sentences]
        self.assertLessEqual(statistics.median(counts), 20.0)
        self.assertLessEqual(max(counts), 35)

    def test_research_theme5_integration(self) -> None:
        research = (CONTENT_DIR / "research.html").read_text(encoding="utf-8")
        self.assertIn("/blog/who-gets-credit-for-upkeep/#active-standing", research)
        self.assertIn("Borah, 2026", research)
        self.assertIn("Nakamura et al., 2026", research)
        self.assertIn("Cahyono, 2026", research)


if __name__ == "__main__":
    unittest.main()
