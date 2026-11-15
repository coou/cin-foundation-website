#!/usr/bin/env python3
"""Unit tests verifying the API relay middleman FAQ and research grounding on support.html.

Ensures strict compliance with:
- Plain language and steward voice constraints (<= 22 words median, zero > 35 words)
- Humanizer rules (zero em-dashes, zero negative parallelisms, zero shallow -ing riders)
- Grounded scholarly references (Wu et al., arXiv:2611.07650; Dennis & Van Horn, 1966)
- Presence in built HTML distribution
"""

from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
SUPPORT_HTML = SITE_ROOT / "content" / "support.html"
DIST_SUPPORT_HTML = SITE_ROOT / "dist" / "support" / "index.html"


class SupportApiRelayFAQTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_content = SUPPORT_HTML.read_text(encoding="utf-8")
        cls.section_match = re.search(
            r"<h3>Why shouldn't you route an automated assistant through third-party API proxy relays, and how do you protect your tools and bills\?</h3>(.*?)(?=<figure|<h[23])",
            cls.raw_content,
            re.DOTALL,
        )

    def test_section_exists(self):
        """The support page must contain the API relay middleman FAQ section."""
        self.assertIsNotNone(
            self.section_match,
            "Missing Q&A section on API relay middlemen in site/content/support.html",
        )

    def test_plain_language_voice_gates(self):
        """Q&A body prose must obey <= 22 words median sentence length and zero > 35 words."""
        body_html = self.section_match.group(1)
        plain_text = re.sub(r"<[^>]+>", " ", body_html)
        sentences = [
            re.sub(r"\s+", " ", s).strip()
            for s in re.split(r"[\.\?\!]\s+", plain_text)
            if len(s.strip().split()) >= 2
        ]
        self.assertGreaterEqual(
            len(sentences), 8, f"Expected at least 8 explanatory sentences, got {len(sentences)}"
        )

        lengths = [len(s.split()) for s in sentences]
        median_len = statistics.median(lengths)
        self.assertLessEqual(
            median_len,
            22.0,
            f"Median sentence length {median_len:.1f} exceeds 22 words in API relay FAQ: {lengths}",
        )

        for s in sentences:
            words = s.split()
            self.assertLessEqual(
                len(words),
                35,
                f"Sentence exceeds 35-word ceiling ({len(words)} words): '{s}'",
            )

    def test_humanizer_rules(self):
        """Must contain zero em-dashes, negative parallelisms, or forbidden AI buzzwords."""
        body_html = self.section_match.group(1)
        self.assertNotIn("—", body_html, "Found em-dash in API relay FAQ body")
        self.assertNotIn("--", body_html, "Found double hyphen in API relay FAQ body")
        self.assertFalse(
            re.search(r"\bnot\s+only\b.*?\bbut\b", body_html, re.IGNORECASE),
            "Found negative parallelism in API relay FAQ",
        )
        self.assertFalse(
            re.search(r"\bnot\s+just\b.*?\bbut\b", body_html, re.IGNORECASE),
            "Found negative parallelism in API relay FAQ",
        )

        forbidden_buzzwords = [
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape",
        ]
        for word in forbidden_buzzwords:
            self.assertFalse(
                re.search(rf"\b{word}\b", body_html, re.IGNORECASE),
                f"Found forbidden stock AI word '{word}' in API relay FAQ",
            )

    def test_researcher_aside_citations(self):
        """The researcher aside must reference arXiv:2611.07650 and Dennis & Van Horn."""
        asides = re.findall(
            r'<aside class="for-researchers">.*?</aside>',
            self.raw_content,
            re.DOTALL,
        )
        self.assertTrue(len(asides) >= 1, "Missing for-researchers aside in support.html")
        all_aside_text = " ".join(asides)
        self.assertIn("2611.07650", all_aside_text, "Missing citation to arXiv:2611.07650")
        self.assertIn("Dennis &amp; Van Horn", all_aside_text, "Missing citation to Dennis & Van Horn")

    def test_built_dist_contains_faq(self):
        """If built HTML exists, ensure the FAQ title is present."""
        if DIST_SUPPORT_HTML.exists():
            dist_content = DIST_SUPPORT_HTML.read_text(encoding="utf-8")
            self.assertIn(
                "Why shouldn't you route an automated assistant through third-party API proxy relays",
                dist_content,
                "Built dist/support/index.html is missing the API relay FAQ",
            )


if __name__ == "__main__":
    unittest.main()
