#!/usr/bin/env python3
"""Unit tests for the invoice boundary essay and its responsive mobile explainer."""

import os
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = Path(__file__).resolve().parents[1]
ARTICLE_PATH = SITE_DIR / "content" / "blog" / "when-an-invoice-gives-orders-to-your-assistant.html"


class TestInvoiceBoundaryEssay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assertTrue(ARTICLE_PATH.exists(), f"Missing article: {ARTICLE_PATH}")
        cls.content = ARTICLE_PATH.read_text(encoding="utf-8")

    def test_explainer_figure_exists(self):
        """The explainer figure #ex-invoice-boundary must exist with valid structure."""
        self.assertIn('<figure class="explainer" id="ex-invoice-boundary">', self.content)
        self.assertIn("</figure>", self.content)
        self.assertIn("<figcaption>", self.content)

    def test_desktop_svg_attributes_and_accessibility(self):
        """Desktop SVG must have valid attributes, viewBox, and accessibility metadata."""
        match = re.search(
            r'<figure class="explainer" id="ex-invoice-boundary">.*?(<svg\b[^>]*class=["\'][^"\']*\bdiagram-desktop\b[^"\']*["\'][^>]*>.*?</svg>)',
            self.content,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "Could not find desktop svg inside #ex-invoice-boundary")
        svg_code = match.group(1)

        self.assertIn('viewBox="0 0 920 460"', svg_code)
        self.assertIn('role="img"', svg_code)
        self.assertIn('aria-labelledby="ex-invoice-title ex-invoice-desc"', svg_code)
        self.assertIn('<title id="ex-invoice-title">', svg_code)
        self.assertIn('<desc id="ex-invoice-desc">', svg_code)

    def test_mobile_svg_attributes_and_accessibility(self):
        """Mobile SVG must be present with portrait viewBox, role=img, and unique accessible IDs."""
        match = re.search(
            r'<figure class="explainer" id="ex-invoice-boundary">.*?(<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>.*?</svg>)',
            self.content,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "Could not find mobile svg inside #ex-invoice-boundary")
        svg_code = match.group(1)

        self.assertIn('viewBox="0 0 330 680"', svg_code)
        self.assertIn('role="img"', svg_code)
        self.assertIn('aria-labelledby="ex-invoice-m-title ex-invoice-m-desc"', svg_code)
        self.assertIn('<title id="ex-invoice-m-title">', svg_code)
        self.assertIn('<desc id="ex-invoice-m-desc">', svg_code)

    def test_both_svgs_are_valid_xml(self):
        """Both desktop and mobile SVGs must be strictly well-formed XML."""
        desktop_match = re.search(
            r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-desktop\b[^"\']*["\'][^>]*>.*?</svg>',
            self.content,
            re.DOTALL,
        )
        self.assertIsNotNone(desktop_match, "Missing desktop SVG")
        ET.fromstring(desktop_match.group(0))

        mobile_match = re.search(
            r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>.*?</svg>',
            self.content,
            re.DOTALL,
        )
        self.assertIsNotNone(mobile_match, "Missing mobile SVG")
        ET.fromstring(mobile_match.group(0))

    def test_responsive_media_query_and_layout_switching(self):
        """CSS rules must cleanly switch between desktop and mobile SVGs at narrow breakpoints."""
        self.assertIn("@media (max-width: 640px)", self.content)
        self.assertIn("#ex-invoice-boundary .diagram-desktop {\n        display: none;", self.content)
        self.assertIn("#ex-invoice-boundary .diagram-mobile {\n        display: block;", self.content)

    def test_mobile_svg_font_readability_at_phone_width(self):
        """Mobile SVG text elements must compute to >= 11px font size in a 343px viewport."""
        mobile_match = re.search(
            r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>.*?</svg>',
            self.content,
            re.DOTALL,
        )
        self.assertIsNotNone(mobile_match)
        root = ET.fromstring(mobile_match.group(0))

        font_sizes = []
        for el in root.iter():
            if "font-size" in el.attrib:
                font_sizes.append(float(el.attrib["font-size"]))

        self.assertGreater(len(font_sizes), 0, "No font sizes found in mobile SVG")
        min_font = min(font_sizes)
        self.assertGreaterEqual(min_font, 11.0, f"Raw font size {min_font}px is under 11px floor")

        computed_min = min_font * (343.0 / 330.0)
        self.assertGreaterEqual(
            computed_min,
            11.0,
            f"Computed font size {computed_min:.2f}px at 343px width is below 11.0px legibility floor",
        )

    def test_shared_horizon_action_card_links(self):
        """Essay must cross-link to Shared Horizon and reference verified action cards."""
        self.assertIn(
            '<a href="/labs/shared-horizon/">Shared Horizon action library</a>',
            self.content,
        )
        self.assertIn("runtime tool boundary interception", self.content)
        self.assertIn("untrusted content masking", self.content)
        self.assertIn(
            '<a href="/labs/shared-horizon/">runtime tool boundary interception</a>',
            self.content,
        )
        self.assertIn(
            '<a href="/labs/shared-horizon/">untrusted content masking</a>',
            self.content,
        )

    def test_voice_and_humanizer_invariants(self):
        """Body prose must satisfy plain language (median <= 22, max <= 35) and humanizer rules."""
        body = re.sub(r"^---.*?---\s*", "", self.content, flags=re.DOTALL)
        clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", "", body, flags=re.DOTALL)
        clean_text = re.sub(r"<[^>]+>", " ", clean)

        sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if s.strip()]
        words_per_sentence = [len(s.split()) for s in sentences if len(s.split()) > 3]

        median_len = sorted(words_per_sentence)[len(words_per_sentence) // 2]
        max_len = max(words_per_sentence)

        self.assertLessEqual(median_len, 22, f"Median sentence length {median_len} exceeds 22 words")
        self.assertLessEqual(max_len, 35, f"Max sentence length {max_len} exceeds 35 words")
        self.assertNotIn("—", clean_text, "Found em-dash in body text")

        forbidden_ai_words = [
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape", "beacon"
        ]
        lower_body = clean_text.lower()
        for word in forbidden_ai_words:
            self.assertNotIn(
                f" {word} ",
                lower_body,
                f"Found forbidden stock AI word '{word}' in body text",
            )


if __name__ == "__main__":
    unittest.main()
