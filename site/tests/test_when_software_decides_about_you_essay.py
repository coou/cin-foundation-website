#!/usr/bin/env python3
"""Unit tests verifying editorial polish and voice compliance for the contestable decisions essay.

Tests:
- Strict plain language and voice constraints (median sentence <= 22 words, zero > 35 words)
- Direct opening placement of the takeaway in the first two sentences
- Absence of humanizer tells (zero em-dashes, zero negative parallelisms, zero stock AI words)
- Grounded scholarly references (Wachter et al., Akhtar and Freeman arXiv:2610.31553)
- Presence of internal cross-link to Shared Horizon lab and verified action cards
"""

from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
ESSAY_PATH = SITE_ROOT / "content" / "blog" / "when-software-decides-about-you.html"


class WhenSoftwareDecidesAboutYouEssayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assertTrue(ESSAY_PATH.exists(), f"Missing blog post: {ESSAY_PATH}")
        cls.raw_content = ESSAY_PATH.read_text(encoding="utf-8")

    def test_voice_and_sentence_length_constraints(self):
        """Body prose must obey <= 22 words median sentence length and zero > 35 words."""
        clean_content = re.sub(r"^---.*?---", "", self.raw_content, flags=re.DOTALL)
        clean_content = re.sub(r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>", " ", clean_content, flags=re.DOTALL)
        clean_content = re.sub(r"<section class=\"footnotes\">.*?</section>", " ", clean_content, flags=re.DOTALL)
        plain_text = re.sub(r"<[^>]+>", " ", clean_content)

        sentences = [
            re.sub(r"\s+", " ", s).strip()
            for s in re.split(r"[\.\?\!]\s+", plain_text)
            if len(s.strip().split()) >= 2
        ]
        self.assertGreaterEqual(len(sentences), 20, f"Expected at least 20 sentences, got {len(sentences)}")

        lengths = [len(s.split()) for s in sentences]
        median_len = statistics.median(lengths)
        self.assertLessEqual(
            median_len,
            22.0,
            f"Median sentence length {median_len:.1f} exceeds 22 words: {lengths}",
        )

        for s in sentences:
            words = s.split()
            self.assertLessEqual(
                len(words),
                35,
                f"Sentence exceeds 35-word ceiling ({len(words)}w): '{s}'",
            )

    def test_opening_point_placement(self):
        """The opening two sentences must state the core takeaway directly without throat-clearing."""
        clean_content = re.sub(r"^---.*?---", "", self.raw_content, flags=re.DOTALL)
        opening_p = re.search(r"<p>(.*?)</p>", clean_content, flags=re.DOTALL)
        self.assertIsNotNone(opening_p, "Missing opening paragraph")
        opening_text = re.sub(r"<[^>]+>", " ", opening_p.group(1)).strip()
        opening_sentences = [
            re.sub(r"\s+", " ", s).strip()
            for s in re.split(r"[\.\?\!]\s+", opening_text)
            if len(s.strip().split()) >= 2
        ]
        self.assertGreaterEqual(len(opening_sentences), 2)
        # Verify first two sentences state that four facts must stay visible
        first_two = " ".join(opening_sentences[:2]).lower()
        self.assertIn("software", first_two)
        self.assertIn("four facts", first_two)
        self.assertIn("records used", first_two)

    def test_humanizer_tells_absent(self):
        """Prose must not contain em-dashes, negative parallelisms, or stock AI vocabulary."""
        self.assertNotIn("—", self.raw_content, "Found em-dash in essay prose")
        self.assertNotIn("–", self.raw_content, "Found en-dash in essay prose")

        forbidden_ai_words = [
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape", "boast"
        ]
        lower_body = self.raw_content.lower()
        for word in forbidden_ai_words:
            self.assertNotIn(
                f" {word} ",
                lower_body,
                f"Found stock AI word '{word}' in essay prose",
            )

        self.assertIsNone(
            re.search(r"\bnot (?:just|only|merely)\b.*?\bbut\b", lower_body),
            "Found negative parallelism 'not just/only/merely X but Y' in essay prose",
        )

    def test_scholarly_grounding_and_shared_horizon(self):
        """Research grounding must cite Wachter et al. (2018) and Akhtar & Freeman (arXiv:2610.31553), and link to Shared Horizon."""
        self.assertIn("1711.00399", self.raw_content)
        self.assertIn("2610.31553", self.raw_content)
        self.assertIn("/labs/shared-horizon/", self.raw_content)
        self.assertIn("human stewardship logs", self.raw_content)
        self.assertIn('id="fn6"', self.raw_content)


if __name__ == "__main__":
    unittest.main()
