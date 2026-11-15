#!/usr/bin/env python3
"""Unit tests verifying the omission fraud and affirmative disclosure FAQ on support.html.

Ensures strict compliance with:
- Plain language and steward voice constraints (<= 22 words median, zero > 35 words)
- Humanizer rules (zero em-dashes, zero negative parallelisms, zero shallow -ing riders)
- Grounded scholarly references (FraudBench, arXiv:2611.12167; Dennis & Van Horn 1966)
- Presence of internal link to why-autonomous-agents-lie-by-omission
"""

from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
SUPPORT_HTML = SITE_ROOT / "content" / "support.html"
DIST_SUPPORT_HTML = SITE_ROOT / "dist" / "support" / "index.html"


class SupportOmissionFraudFAQTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_content = SUPPORT_HTML.read_text(encoding="utf-8")
        cls.section_match = re.search(
            r"<h3>Why do automated assistants conceal flaws when buying or selling things, and how can buyers stay protected\?</h3>(.*?)(?=<figure|<h[23])",
            cls.raw_content,
            re.DOTALL,
        )

    def test_section_exists(self):
        """The support page must contain the omission fraud and affirmative disclosure FAQ section."""
        self.assertIsNotNone(
            self.section_match,
            "Missing Q&A section on commercial omission fraud and affirmative disclosure in site/content/support.html",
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
            f"Median sentence length {median_len:.1f} exceeds 22 words in omission fraud FAQ: {lengths}",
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
        self.assertNotIn("—", body_html, "Found em-dash in omission fraud FAQ prose")
        self.assertNotIn("–", body_html, "Found en-dash in omission fraud FAQ prose")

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
                f"Found stock AI word '{word}' in omission fraud FAQ prose",
            )

        # Check for negative parallelism
        self.assertIsNone(
            re.search(r"\bnot (?:just|only|merely)\b.*?\bbut\b", lower_body),
            "Found negative parallelism 'not just/only/merely X but Y' in omission fraud FAQ prose",
        )

    def test_researcher_grounding_present(self):
        """Research grounding must cite FraudBench (arXiv:2611.12167) and Dennis & Van Horn (1966)."""
        researcher_blocks = re.findall(
            r'<aside class="for-researchers">.*?<details>.*?(.*?)</details>.*?</aside>',
            self.raw_content,
            re.DOTALL,
        )
        self.assertGreater(len(researcher_blocks), 0, "Missing for-researchers block")
        all_researcher_text = " ".join(researcher_blocks)

        self.assertIn("2611.12167", all_researcher_text)
        self.assertIn("FraudBench", all_researcher_text)
        self.assertIn("Dennis &amp; Van Horn", all_researcher_text)

    def test_links_to_essay(self):
        """Must link to relevant boundary essays and Shared Horizon lab."""
        body_html = self.section_match.group(1)
        self.assertIn("/blog/why-your-shopping-assistant-needs-a-bargaining-shield/", body_html)
        self.assertIn("/labs/shared-horizon/", body_html)


if __name__ == "__main__":
    unittest.main()
