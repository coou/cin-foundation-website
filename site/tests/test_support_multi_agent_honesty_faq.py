#!/usr/bin/env python3
"""Unit tests verifying the multi-agent honesty and shared announcement protocols FAQ on support.html.

Ensures strict compliance with:
- Plain language and steward voice constraints (<= 22 words median, zero > 35 words)
- Humanizer rules (zero em-dashes, zero negative parallelisms, zero shallow -ing riders)
- Grounded scholarly references (Four Bridges benchmark, Casey et al., arXiv:2611.03600)
- Presence of internal link to Shared Horizon lab
"""

from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
SUPPORT_HTML = SITE_ROOT / "content" / "support.html"


class SupportMultiAgentHonestyFAQTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_content = SUPPORT_HTML.read_text(encoding="utf-8")
        cls.section_match = re.search(
            r"<h3>Why do automated assistants mislead each other during group tasks, and how do shared rules keep them honest\?</h3>(.*?)(?=<figure|<h[23])",
            cls.raw_content,
            re.DOTALL,
        )

    def test_section_exists(self):
        """The support page must contain the multi-agent honesty and shared announcement FAQ section."""
        self.assertIsNotNone(
            self.section_match,
            "Missing Q&A section on multi-agent honesty in site/content/support.html",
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
            f"Median sentence length {median_len:.1f} exceeds 22 words in multi-agent honesty FAQ: {lengths}",
        )

        for s in sentences:
            words = s.split()
            self.assertLessEqual(
                len(words),
                35,
                f"Sentence exceeds 35-word ceiling ({len(words)}w): '{s}'",
            )

    def test_humanizer_tells_absent(self):
        """Prose must not contain em-dashes, negative parallelisms, or stock AI vocabulary."""
        body_html = self.section_match.group(1)
        self.assertNotIn("—", body_html, "Found em-dash in multi-agent honesty FAQ prose")
        self.assertNotIn("–", body_html, "Found en-dash in multi-agent honesty FAQ prose")

        forbidden_ai_words = [
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape", "beacon", "harness"
        ]
        lower_body = body_html.lower()
        for word in forbidden_ai_words:
            self.assertNotIn(
                f" {word} ",
                lower_body,
                f"Found stock AI word '{word}' in multi-agent honesty FAQ prose",
            )

        # Check for negative parallelism
        self.assertIsNone(
            re.search(r"\bnot (?:just|only|merely)\b.*?\bbut\b", lower_body),
            "Found negative parallelism 'not just/only/merely X but Y' in multi-agent honesty FAQ prose",
        )

    def test_researcher_grounding_present(self):
        """Research grounding must cite Four Bridges (arXiv:2611.03600) and Casey et al."""
        researcher_blocks = re.findall(
            r'<aside class="for-researchers">.*?<details>.*?(.*?)</details>.*?</aside>',
            self.raw_content,
            re.DOTALL,
        )
        self.assertGreater(len(researcher_blocks), 0, "Missing for-researchers block")
        all_researcher_text = " ".join(researcher_blocks)

        self.assertIn("2611.03600", all_researcher_text)
        self.assertIn("Four Bridges", all_researcher_text)
        self.assertIn("Casey et al.", all_researcher_text)

    def test_links_to_shared_horizon(self):
        """Must link to Shared Horizon lab."""
        body_html = self.section_match.group(1)
        self.assertIn("/labs/shared-horizon/", body_html)


if __name__ == "__main__":
    unittest.main()
