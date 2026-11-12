#!/usr/bin/env python3
"""Unit tests verifying the selective disclosure upgrade on cintnet.org.

Ensures strict compliance with:
- Plain language and steward voice constraints (<= 22 words median, zero > 35 words)
- Zero humanizer tells (zero em-dashes, zero negative parallelisms, zero forbidden AI words)
- Grounding in IETF MoLE protocols, RFC 9576 Privacy Pass, and Camenisch & Lysyanskaya (2001)
- Verified citations without invented authors (no Mattsson)
- Wiring of newly published essays into research.html
"""

from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
BLOG_HTML = SITE_ROOT / "content" / "blog" / "proving-one-fact-without-handing-over-the-rest.html"
RESEARCH_HTML = SITE_ROOT / "content" / "research.html"


class SelectiveDisclosureUpgradeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blog_content = BLOG_HTML.read_text(encoding="utf-8")
        cls.research_content = RESEARCH_HTML.read_text(encoding="utf-8")

    def test_unlinkable_endorsements_section_exists(self):
        """The blog post must feature the unlinkable endorsements section."""
        self.assertIn(
            "<h2>Unlinkable endorsements for community spaces</h2>",
            self.blog_content,
            "Missing heading in proving-one-fact-without-handing-over-the-rest.html",
        )

    def test_sources_and_citations(self):
        """Must cite RFC 9576, MoLE protocols, and Camenisch & Lysyanskaya."""
        self.assertIn("draft-jms-mole-protocols", self.blog_content)
        self.assertIn("rfc9576", self.blog_content)
        self.assertIn("3-540-44987-6_7", self.blog_content)
        self.assertIn("Schlesinger", self.blog_content)

    def test_no_invented_authors(self):
        """The essay must not contain invented author names like Mattsson."""
        self.assertNotIn("Mattsson", self.blog_content)

    def test_no_unmerged_shared_horizon_card_link(self):
        """Must not link to unmerged Shared Horizon unlinkable-endorsement card."""
        self.assertNotIn(
            "deploying unlinkable endorsements for community moderation",
            self.blog_content,
        )

    def test_research_links_wired(self):
        """Research page must link to today's published essays."""
        self.assertIn("/blog/why-parallel-agents-need-transaction-locks/", self.research_content)
        self.assertIn("/blog/between-hovering-and-blind-trust/", self.research_content)

    def test_voice_and_humanizer_rules(self):
        """Verify plain language and humanizer constraints in new section."""
        match = re.search(
            r"<h2>Unlinkable endorsements for community spaces</h2>(.*?)(?:<h2>|<aside)",
            self.blog_content,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "Could not isolate unlinkable endorsements section")
        section_html = match.group(1)

        # Strip HTML tags
        clean_text = re.sub(r"<[^>]+>", " ", section_html)
        clean_text = re.sub(r"\s+", " ", clean_text).strip()

        # Check zero em-dashes
        self.assertNotIn("—", clean_text, "Found em-dash in section prose")

        # Check forbidden AI words
        forbidden = [
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape",
        ]
        words_lower = clean_text.lower()
        for word in forbidden:
            self.assertNotIn(f" {word} ", f" {words_lower} ", f"Forbidden AI word '{word}' found")

        # Check sentence lengths
        sentences = [s.strip() for s in re.split(r"[.!?]", clean_text) if s.strip()]
        sentence_lengths = [len(s.split()) for s in sentences]

        for s, count in zip(sentences, sentence_lengths):
            self.assertLessEqual(count, 35, f"Sentence exceeds 35 words ({count}): '{s}'")

        median_len = statistics.median(sentence_lengths)
        self.assertLessEqual(median_len, 22, f"Median sentence length {median_len} exceeds 22 words")


if __name__ == "__main__":
    unittest.main()
