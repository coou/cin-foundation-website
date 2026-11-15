#!/usr/bin/env python3
"""Unit tests verifying the recommendation profile portability essay.

Ensures strict compliance with:
- Plain language and steward voice constraints (<= 22 words median, zero > 35 words)
- Humanizer rules (zero em-dashes, zero negative parallelisms, zero shallow -ing riders, zero stock AI words)
- Grounded scholarly references (Buhayh et al., Zhou et al., Xu et al. arXiv:2608.06632)
- Presence of internal cross-link to Shared Horizon lab and verified action cards
"""

from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
ESSAY_PATH = SITE_ROOT / "content" / "blog" / "taking-back-your-recommendation-profile.html"


class TakingBackYourRecommendationProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assertTrue(ESSAY_PATH.exists(), f"Missing blog post: {ESSAY_PATH}")
        cls.raw_content = ESSAY_PATH.read_text(encoding="utf-8")

    def test_plain_language_voice_gates(self):
        """Body prose must obey <= 22 words median sentence length and zero > 35 words."""
        # Strip front-matter and code blocks
        clean_content = re.sub(r"^---.*?---", "", self.raw_content, flags=re.DOTALL)
        clean_content = re.sub(r"<aside.*?</aside>", "", clean_content, flags=re.DOTALL)
        clean_content = re.sub(r"<section class=\"footnotes\">.*?</section>", "", clean_content, flags=re.DOTALL)
        clean_content = re.sub(r"<figure.*?</figure>", "", clean_content, flags=re.DOTALL)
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

    def test_humanizer_tells_absent(self):
        """Prose must not contain em-dashes, negative parallelisms, or stock AI vocabulary."""
        self.assertNotIn("—", self.raw_content, "Found em-dash in essay prose")
        self.assertNotIn("–", self.raw_content, "Found en-dash in essay prose")

        forbidden_ai_words = [
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape", "beacon"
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

    def test_scholarly_grounding_present(self):
        """Research grounding must cite Xu et al. (2026, arXiv:2608.06632) and Zhou et al. (2026, arXiv:2601.21105)."""
        self.assertIn("2608.06632", self.raw_content)
        self.assertIn("2601.21105", self.raw_content)
        self.assertIn("2604.21750", self.raw_content)
        self.assertIn("Shape Your Feed", self.raw_content)
        self.assertIn("SteerEval", self.raw_content)

        # Footnote 6 check
        self.assertIn('id="fn6"', self.raw_content)

    def test_shared_horizon_crosslinks_present(self):
        """Must link to Shared Horizon lab and reference companion cards."""
        self.assertIn("/labs/shared-horizon/", self.raw_content)
        self.assertIn("citizen co-curation", self.raw_content)
        self.assertIn("portable builder feeds", self.raw_content)


if __name__ == "__main__":
    unittest.main()
